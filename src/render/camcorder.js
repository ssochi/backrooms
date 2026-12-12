// The camcorder + VHS signal chain. Scene HDR (640x480 half float, MSAA) ->
// auto exposure / AGC -> bloom + CCD smear -> lens (motion blur, barrel, CA,
// vignette) -> camera DSP (knee, white balance, cast, sensor noise) ->
// VHS record/playback (YIQ, luma/chroma bandwidth, peaking, chroma delay and
// noise, line jitter, dropouts, head switching, tracking glitches) -> screen.
import * as THREE from 'three';

const W = 640, H = 480;

const quadVert = /* glsl */ `
varying vec2 vUv;
void main() { vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }
`;

const hashGLSL = /* glsl */ `
float hash12(vec2 p) {
  vec3 p3 = fract(vec3(p.xyx) * 0.1031);
  p3 += dot(p3, p3.yzx + 33.33);
  return fract((p3.x + p3.y) * p3.z);
}
float hash11(float p) {
  p = fract(p * 0.1031);
  p *= p + 33.33;
  p *= p + p;
  return fract(p);
}
float vnoise(float x) {
  float i = floor(x); float f = fract(x);
  float u = f * f * (3.0 - 2.0 * f);
  return mix(hash11(i), hash11(i + 1.0), u) * 2.0 - 1.0;
}
`;

// --- metering: 32x24 log + clipped linear luminance, centre weighted ------
// (the log average alone lets a lamp-lit wall in a black room blow out:
// a camcorder meters closer to the linear average of what it sees)
const meterFrag = /* glsl */ `
uniform sampler2D tScene;
varying vec2 vUv;
void main() {
  vec2 px = vec2(1.0 / 32.0, 1.0 / 24.0);
  float s = 0.0, l = 0.0;
  for (int y = 0; y < 4; y++)
    for (int x = 0; x < 4; x++) {
      vec2 o = (vec2(float(x), float(y)) - 1.5) / 4.0 * px;
      vec3 v = texture(tScene, vUv + o).rgb;
      float Y = dot(v, vec3(0.299, 0.587, 0.114));
      s += log(Y + 1e-3);
      l += min(Y, 2.0);
    }
  vec2 d = (vUv - 0.5) * vec2(1.0, 1.25);
  float w = mix(1.0, 0.3, smoothstep(0.0, 0.5, length(d)));
  gl_FragColor = vec4(s / 16.0, w, l / 16.0, 1.0);
}
`;

// 32x24 -> 4x3: weighted sums of 8x8 blocks (x = sum log*w, y = sum w)
const reduceFrag = /* glsl */ `
uniform sampler2D tMeter;
void main() {
  ivec2 o = ivec2(gl_FragCoord.xy) * 8;
  float s = 0.0, w = 0.0, l = 0.0;
  for (int y = 0; y < 8; y++)
    for (int x = 0; x < 8; x++) {
      vec4 m = texelFetch(tMeter, o + ivec2(x, y), 0);
      s += m.x * m.y;
      w += m.y;
      l += m.z * m.y;
    }
  gl_FragColor = vec4(s, w, l, 1.0);
}
`;

// collapse 4x3 to 1x1 + temporal adaptation (output: exposure, avgLum, wanted)
const adaptFrag = /* glsl */ `
uniform sampler2D tMeter;
uniform sampler2D tPrev;
uniform float uDt;
uniform float uTarget;
uniform float uMinExp;
uniform float uMaxExp;
uniform float uSpeed;
uniform float uReset;
varying vec2 vUv;
void main() {
  float sum = 0.0, wsum = 0.0, lsum = 0.0;
  for (int y = 0; y < 3; y++)
    for (int x = 0; x < 4; x++) {
      vec4 m = texelFetch(tMeter, ivec2(x, y), 0);
      sum += m.x;
      wsum += m.y;
      lsum += m.z;
    }
  // geometric mean of the log average and the (clipped) linear average
  float avg = exp(0.5 * (sum / wsum) + 0.5 * log(max(lsum / wsum, 1e-4)));
  float want = clamp(uTarget / max(avg, 1e-4), uMinExp, uMaxExp);
  vec4 prev = texelFetch(tPrev, ivec2(0, 0), 0);
  float cur = prev.x;
  if (uReset > 0.5 || cur <= 0.0) cur = want;
  // iris/AGC react faster when it gets brighter (protect highlights)
  float rate = (want < cur ? 2.2 : 1.0) * uSpeed;
  float e = mix(cur, want, 1.0 - exp(-rate * uDt));
  gl_FragColor = vec4(e, avg, want, 1.0);
}
`;

// --- bloom ------------------------------------------------------------------
const brightFrag = /* glsl */ `
uniform sampler2D tScene;
uniform sampler2D tExp;
uniform vec2 uTexel;
varying vec2 vUv;
void main() {
  float e = texelFetch(tExp, ivec2(0, 0), 0).x;
  vec3 c = vec3(0.0);
  c += texture(tScene, vUv + uTexel * vec2(-0.5, -0.5)).rgb;
  c += texture(tScene, vUv + uTexel * vec2(0.5, -0.5)).rgb;
  c += texture(tScene, vUv + uTexel * vec2(-0.5, 0.5)).rgb;
  c += texture(tScene, vUv + uTexel * vec2(0.5, 0.5)).rgb;
  c *= 0.25 * e;
  float l = max(max(c.r, c.g), c.b);
  float k = max(l - 0.9, 0.0) / max(l, 1e-4);
  gl_FragColor = vec4(min(c * k, vec3(40.0)), 1.0);
}
`;
const blurFrag = /* glsl */ `
uniform sampler2D tSrc;
uniform vec2 uDir;
varying vec2 vUv;
void main() {
  vec3 c = texture(tSrc, vUv).rgb * 0.227027;
  c += texture(tSrc, vUv + uDir * 1.3846153846).rgb * 0.3162162162;
  c += texture(tSrc, vUv - uDir * 1.3846153846).rgb * 0.3162162162;
  c += texture(tSrc, vUv + uDir * 3.2307692308).rgb * 0.0702702703;
  c += texture(tSrc, vUv - uDir * 3.2307692308).rgb * 0.0702702703;
  gl_FragColor = vec4(c, 1.0);
}
`;
// CCD vertical smear: column average of over-exposed energy
const smearFrag = /* glsl */ `
uniform sampler2D tSrc;
varying vec2 vUv;
void main() {
  vec3 c = vec3(0.0);
  for (int i = 0; i < 30; i++) {
    c += texture(tSrc, vec2(vUv.x, (float(i) + 0.5) / 30.0)).rgb;
  }
  gl_FragColor = vec4(c / 30.0, 1.0);
}
`;

// --- camera: lens + exposure + DSP --------------------------------------------
const cameraFrag = /* glsl */ `
uniform sampler2D tScene;
uniform sampler2D tBloom1;
uniform sampler2D tBloom2;
uniform sampler2D tSmear;
uniform sampler2D tExp;
uniform vec2 uBlur;        // motion blur vector in uv
uniform float uDistort;
uniform float uCA;
uniform float uVignette;
uniform vec3 uWB;           // white balance gains
uniform float uNoise;       // sensor noise scale
uniform float uFrame;
uniform float uDefocus;
uniform float uGainBoost;   // extra gain (dark scenes) for noise
uniform float uE0;          // exposure of a normally lit room (gain 1)
uniform float uFade;        // fade to black (0..1)
uniform float uMask;        // 0..1 looking through a keyhole
uniform float uMurk;        // 0..1 under green water
uniform vec2 uMaskOff;      // where the keyhole sits on the screen (4:3 units)
${hashGLSL}
varying vec2 vUv;

vec2 distortUV(vec2 uv, float k) {
  vec2 d = uv - 0.5;
  d.x *= 4.0 / 3.0;
  float r2 = dot(d, d);
  vec2 o = d * (1.0 + k * r2) / (1.0 + k * 0.52);
  o.x *= 3.0 / 4.0;
  return o + 0.5;
}

vec3 sampleScene(vec2 uv) {
  vec3 c = vec3(0.0);
  // 7-tap motion blur along the camera's screen-space motion (1/60 s shutter)
  for (int i = 0; i < 7; i++) {
    float t = float(i) / 6.0 - 0.5;
    c += texture(tScene, uv + uBlur * t).rgb;
  }
  c /= 7.0;
  if (uDefocus > 0.0) {
    vec2 r = vec2(uDefocus / 640.0, uDefocus / 480.0);
    vec3 d = texture(tScene, uv + r * vec2(1.0, 0.0)).rgb + texture(tScene, uv - r * vec2(1.0, 0.0)).rgb
           + texture(tScene, uv + r * vec2(0.0, 1.0)).rgb + texture(tScene, uv - r * vec2(0.0, 1.0)).rgb;
    c = mix(c, d * 0.25, clamp(uDefocus * 0.5, 0.0, 0.8));
  }
  return c;
}

void main() {
  float e = texelFetch(tExp, ivec2(0, 0), 0).x;
  // lens: barrel distortion with lateral chromatic aberration
  vec2 uvR = distortUV(vUv, uDistort + uCA);
  vec2 uvG = distortUV(vUv, uDistort);
  vec2 uvB = distortUV(vUv, uDistort - uCA);
  vec3 c;
  c.r = sampleScene(uvR).r;
  c.g = sampleScene(uvG).g;
  c.b = sampleScene(uvB).b;
  vec3 bloom = texture(tBloom1, uvG).rgb * 0.75 + texture(tBloom2, uvG).rgb * 0.45;
  vec3 smear = texture(tSmear, vec2(uvG.x, 0.5)).rgb;
  c = c * e + bloom * 0.22 + smear * vec3(0.012, 0.008, 0.006);
  // vignette (cos^4-ish)
  vec2 d = (vUv - 0.5) * vec2(1.333, 1.0);
  c *= 1.0 - uVignette * smoothstep(0.25, 0.95, dot(d, d) * 1.6);
  if (uMurk > 0.0) {
    // under the water: everything goes green and dim and soft
    float yv = dot(c, vec3(0.3, 0.5, 0.2));
    vec3 m = vec3(0.05, 0.16, 0.11) * e * (0.6 + 0.4 * sin(uFrame * 0.05 + vUv.y * 9.0)) + vec3(0.25, 0.75, 0.55) * yv * 0.5;
    c = mix(c, m, uMurk);
  }
  if (uMask > 0.0) {
    // a keyhole: a round top over a slot that flares a little toward the
    // bottom; the back of the door is black, its cut edge catches a little light
    vec2 q = d - uMaskOff;
    float circ = length(q - vec2(0.0, 0.07)) - 0.125;
    float slotW = mix(0.045, 0.075, clamp((0.07 - q.y) / 0.3, 0.0, 1.0));
    float slot = max(abs(q.x) - slotW, max(q.y - 0.07, -0.25 - q.y));
    float sd = min(circ, slot);
    float open = 1.0 - smoothstep(-0.018, 0.014, sd);
    float rim = exp(-abs(sd + 0.004) * 160.0) * 0.06;
    c = mix(c, c * open + vec3(rim * 0.9, rim * 0.75, rim * 0.55) * e, uMask);
  }
  // white balance (partial correction keeps the yellow)
  c *= uWB;
  c = max(c, 0.0);
  // camera transfer: gamma 0.45 with a highlight knee
  vec3 g = pow(c, vec3(0.45));
  vec3 k = 0.80 + (g - 0.80) * 0.38;
  g = mix(g, k, step(0.80, g));
  // sensor noise, after the gamma like the real thing: sigma about 0.5% of
  // full scale per unit of AGC gain (4% at +18 dB), a little chroma. The
  // black clip eats the negative half, so true black stays mostly black.
  float gain = clamp(e / uE0, 1.0, 8.0) * (1.0 + uGainBoost);
  float n1 = hash12(gl_FragCoord.xy + uFrame * 17.31) + hash12(gl_FragCoord.xy * 1.31 + uFrame * 5.71) - 1.0;
  float n2 = hash12(gl_FragCoord.xy * 1.7 + uFrame * 9.13) - 0.5;
  float n3 = hash12(gl_FragCoord.xy * 0.9 + uFrame * 3.77) - 0.5;
  float sig = uNoise * 0.005 * gain;
  g += (vec3(n1) * 2.45 + vec3(n2, n3, -n2) * 1.2) * sig;
  g = max(g, 0.0);
  // whites clip a touch warm, deep shadows lose saturation
  float y = dot(g, vec3(0.299, 0.587, 0.114));
  g = mix(vec3(y), g, smoothstep(0.02, 0.22, y) * 0.92 + 0.08);
  g = min(g, vec3(1.02, 1.01, 0.97));
  g *= 1.0 - uFade;
  gl_FragColor = vec4(g, 1.0);
}
`;

// --- VHS: chroma prep at 160 px ---------------------------------------------
const chromaFrag = /* glsl */ `
uniform sampler2D tCam;
uniform float uFrame;
uniform float uPhaseNoise;
uniform float uSat;
${hashGLSL}
varying vec2 vUv;
const mat3 toYIQ = mat3(0.299, 0.596, 0.211, 0.587, -0.274, -0.523, 0.114, -0.322, 0.312);
void main() {
  // (vUv.y = 0 is the bottom row: count video lines from the top)
  float line = floor((1.0 - vUv.y) * 480.0);
  vec2 iq = vec2(0.0);
  float wsum = 0.0;
  for (int i = -8; i <= 8; i++) {
    float o = float(i);
    float w = exp(-o * o / (2.0 * 4.2 * 4.2));
    vec3 rgb = texture(tCam, vec2(vUv.x + o / 640.0, vUv.y)).rgb;
    vec3 yiq = toYIQ * rgb;
    iq += yiq.yz * w;
    wsum += w;
  }
  iq /= wsum;
  // per-line hue jitter (chroma phase noise) + slow drift
  float field = floor(uFrame);
  float a = (hash12(vec2(line, field)) - 0.5) * uPhaseNoise + 0.02 * sin(uFrame * 0.031);
  float ca = cos(a), sa = sin(a);
  iq = vec2(iq.x * ca - iq.y * sa, iq.x * sa + iq.y * ca);
  // low-frequency chroma noise along the line
  float cn = vnoise(vUv.x * 32.0 + line * 7.13 + field * 13.7);
  iq += vec2(cn, vnoise(vUv.x * 27.0 + line * 3.1 + field * 5.3)) * 0.012;
  gl_FragColor = vec4(iq * uSat, 0.0, 1.0);
}
`;

// --- VHS: playback composite ----------------------------------------------------
const vhsFrag = /* glsl */ `
uniform sampler2D tCam;
uniform sampler2D tChroma;
uniform float uFrame;
uniform float uTime;
uniform float uGlitch;       // event "pedal" 0..1
uniform float uTracking;     // tracking band strength 0..1
uniform float uDropRate;     // dropouts per line probability
uniform float uLumaNoise;
uniform float uSharp;
uniform float uChromaDelay;
uniform float uRewind;       // rewind / ff visual (0..1)
uniform float uBlack;        // black lift
uniform float uNoSignal;     // 0..1 blue screen
${hashGLSL}
varying vec2 vUv;
const mat3 toRGB = mat3(1.0, 1.0, 1.0, 0.956, -0.272, -1.106, 0.621, -0.647, 1.703);

float lumaAt(vec2 uv) {
  vec3 c = texture(tCam, uv).rgb;
  return dot(c, vec3(0.299, 0.587, 0.114));
}

void main() {
  float field = floor(uFrame);
  // video lines count from the top of the picture (vUv.y = 0 is the bottom)
  float line = floor((1.0 - vUv.y) * 480.0);
  float lineN = line / 480.0;
  // --- timebase: per-line jitter (correlated), slow wobble, top flagging
  float j = vnoise(line * 0.05 + field * 3.7) * 0.6 + vnoise(line * 0.31 + field * 1.3) * 0.35;
  float wob = sin(uTime * 2.1 + lineN * 3.0) * 0.35;
  float dx = (j + wob) / 640.0;
  dx += smoothstep(0.03, 0.0, lineN) * (1.0 + 2.0 * uGlitch) * (hash11(field) * 2.0 - 0.5) / 640.0;
  // tracking band (event pedal): a rolling band of torn lines with snow
  float bandPos = fract(0.85 - uTime * 0.07 * (0.3 + uGlitch));
  float band = 0.0;
  if (uTracking > 0.0) {
    float bh = 0.03 + 0.10 * uTracking;
    float bd = abs(lineN - bandPos);
    band = smoothstep(bh, 0.0, bd) * uTracking;
    dx += band * (vnoise(line * 0.7 + field * 11.0) * 18.0 + 10.0) / 640.0;
  }
  // rewind: strong horizontal tearing & bands moving fast
  if (uRewind > 0.0) {
    float rb = fract(lineN * 3.0 + uTime * 2.7);
    dx += uRewind * (smoothstep(0.0, 0.06, rb) - smoothstep(0.06, 0.12, rb)) * 40.0 / 640.0;
    dx += uRewind * vnoise(line * 0.2 + field * 9.0) * 6.0 / 640.0;
  }
  // head switching at the very bottom (mostly in overscan)
  float hs = smoothstep(472.0, 476.0, line);
  dx += hs * (8.0 + 6.0 * hash11(field + line)) / 640.0 * step(vUv.x, 0.97 + 0.01 * hash11(field));

  vec2 uv = vec2(vUv.x + dx, vUv.y);
  // --- luma: tape bandwidth (gaussian ~1 px) + playback peaking
  float y0 = 0.0, y1 = 0.0, w0 = 0.0, w1 = 0.0;
  for (int i = -5; i <= 5; i++) {
    float o = float(i);
    float l = lumaAt(uv + vec2(o / 640.0, 0.0));
    float a = exp(-o * o / (2.0 * 0.95 * 0.95));
    float b = exp(-o * o / (2.0 * 2.4 * 2.4));
    y0 += l * a; w0 += a;
    y1 += l * b; w1 += b;
  }
  y0 /= w0; y1 /= w1;
  float Y = y0 + uSharp * (y0 - y1);
  // --- chroma: 160 px source, delayed, blended with previous line
  vec2 cuv = vec2(uv.x - uChromaDelay / 640.0, vUv.y);
  vec2 iq = texture(tChroma, cuv).rg * 0.6 + texture(tChroma, cuv + vec2(0.0, 1.0 / 480.0)).rg * 0.4; // + the line above
  // --- noise: streaky luma noise, stronger in the mids
  float streak = vnoise(uv.x * 640.0 / 2.7 + line * 91.7 + field * 37.0);
  float fine = hash12(vec2(floor(uv.x * 640.0), line + field * 480.0)) - 0.5;
  Y += (streak * 0.6 + fine * 0.5) * uLumaNoise * (0.4 + 0.6 * clamp(Y, 0.0, 1.0));
  // snow in the tracking band
  if (band > 0.0) {
    float sn = hash12(vec2(floor(uv.x * 320.0), line + field * 7.0));
    Y = mix(Y, 1.0, step(1.0 - 0.10 * band, sn));
    iq *= 1.0 - band * 0.7;
  }
  // dropouts: bright decaying streaks
  float dr = hash12(vec2(line * 1.37, field * 0.71));
  if (dr < uDropRate * (1.0 + uGlitch * 6.0)) {
    float x0 = hash12(vec2(line, field + 3.0));
    float len = 0.02 + 0.22 * hash12(vec2(field, line + 9.0));
    float t = (vUv.x - x0) / len;
    if (t > 0.0 && t < 1.0) {
      float k = (1.0 - t) * (1.0 - t);
      Y = mix(Y, 0.85 + 0.15 * hash11(line), k);
      iq *= 1.0 - k;
    }
  }
  // head switching noise
  Y = mix(Y, Y * 0.6 + 0.25 * hash12(vec2(uv.x * 200.0, line + field)), hs * 0.8);

  vec3 rgb = toRGB * vec3(Y, iq);
  // output: faded blacks, soft clipped whites
  rgb = uBlack + rgb * (1.0 - uBlack);
  // overscan: ragged left edge and bottom lines
  float edge = 2.0 + 2.0 * hash11(line * 0.13 + field);
  if (vUv.x * 640.0 < edge) rgb = vec3(0.02);
  if (line > 477.0) rgb = vec3(0.03 + 0.04 * hash12(vec2(uv.x * 300.0, field)));
  // VCR blue "NO SIGNAL" screen
  rgb = mix(rgb, vec3(0.06, 0.12, 0.85), uNoSignal);
  gl_FragColor = vec4(clamp(rgb, 0.0, 1.0), 1.0);
}
`;

// --- final: upscale into the 4:3 viewport -------------------------------------
const outFrag = /* glsl */ `
uniform sampler2D tSrc;
varying vec2 vUv;
void main() {
  gl_FragColor = vec4(texture(tSrc, vUv).rgb, 1.0);
}
`;

function rt(w, h, opts = {}) {
  const t = new THREE.WebGLRenderTarget(w, h, {
    type: opts.type ?? THREE.HalfFloatType,
    format: THREE.RGBAFormat,
    depthBuffer: !!opts.depth,
    stencilBuffer: false,
    samples: opts.samples || 0,
    minFilter: opts.nearest ? THREE.NearestFilter : THREE.LinearFilter,
    magFilter: opts.nearest ? THREE.NearestFilter : THREE.LinearFilter,
    generateMipmaps: false,
  });
  t.texture.colorSpace = THREE.NoColorSpace;
  return t;
}

export class Camcorder {
  constructor(renderer) {
    this.r = renderer;
    const q = new URLSearchParams(location.search).get('q');
    this.low = q === 'low';
    this.scene = rt(W, H, { depth: true, samples: this.low ? 0 : 4 });
    this.meter = rt(32, 24, { nearest: true });
    this.meter2 = rt(4, 3, { nearest: true, type: THREE.FloatType });
    this.exp = [rt(1, 1, { nearest: true, type: THREE.FloatType }), rt(1, 1, { nearest: true, type: THREE.FloatType })];
    this.expIdx = 0;
    this.bright = rt(W / 2, H / 2);
    this.b1a = rt(W / 2, H / 2);
    this.b1b = rt(W / 2, H / 2);
    this.b2a = rt(W / 8, H / 8);
    this.b2b = rt(W / 8, H / 8);
    this.smear = rt(W, 1);
    this.cam = rt(W, H, { type: THREE.UnsignedByteType });
    this.chroma = rt(160, H);
    this.vhs = rt(W, H, { type: THREE.UnsignedByteType });

    this.quadScene = new THREE.Scene();
    this.quadCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), null);
    this.quad.frustumCulled = false;
    this.quadScene.add(this.quad);

    const mk = (frag, uniforms) =>
      new THREE.ShaderMaterial({ vertexShader: quadVert, fragmentShader: frag, uniforms, depthTest: false, depthWrite: false });

    this.mMeter = mk(meterFrag, { tScene: { value: null } });
    this.mReduce = mk(reduceFrag, { tMeter: { value: this.meter.texture } });
    this.mAdapt = mk(adaptFrag, {
      tMeter: { value: this.meter2.texture },
      tPrev: { value: null },
      uDt: { value: 0.016 },
      uTarget: { value: 0.30 },
      uMinExp: { value: 0.35 },
      uMaxExp: { value: 2.8 }, // +18 dB over a lit room (0.35)
      uSpeed: { value: 1.6 },
      uReset: { value: 1 },
    });
    this.mBright = mk(brightFrag, { tScene: { value: null }, tExp: { value: null }, uTexel: { value: new THREE.Vector2(1 / W, 1 / H) } });
    this.mBlur = mk(blurFrag, { tSrc: { value: null }, uDir: { value: new THREE.Vector2() } });
    this.mSmear = mk(smearFrag, { tSrc: { value: null } });
    this.mCamera = mk(cameraFrag, {
      tScene: { value: null },
      tBloom1: { value: this.b1a.texture },
      tBloom2: { value: this.b2a.texture },
      tSmear: { value: this.smear.texture },
      tExp: { value: null },
      uBlur: { value: new THREE.Vector2() },
      uDistort: { value: 0.07 },
      uCA: { value: 0.004 },
      uVignette: { value: 0.32 },
      uWB: { value: new THREE.Vector3(1, 1, 1) },
      uNoise: { value: 1.0 },
      uFrame: { value: 0 },
      uDefocus: { value: 0 },
      uGainBoost: { value: 0 },
      uE0: { value: 0.35 },
      uFade: { value: 0 },
      uMask: { value: 0 },
      uMurk: { value: 0 },
      uMaskOff: { value: new THREE.Vector2(0, 0) },
    });
    this.mChroma = mk(chromaFrag, {
      tCam: { value: this.cam.texture },
      uFrame: { value: 0 },
      uPhaseNoise: { value: 0.035 },
      uSat: { value: 0.92 },
    });
    this.mVHS = mk(vhsFrag, {
      tCam: { value: this.cam.texture },
      tChroma: { value: this.chroma.texture },
      uFrame: { value: 0 },
      uTime: { value: 0 },
      uGlitch: { value: 0 },
      uTracking: { value: 0 },
      uDropRate: { value: 0.0007 },
      uLumaNoise: { value: 0.022 },
      uSharp: { value: 0.75 },
      uChromaDelay: { value: 3.5 },
      uRewind: { value: 0 },
      uBlack: { value: 0.045 },
      uNoSignal: { value: 0 },
    });
    this.mOut = mk(outFrag, { tSrc: { value: this.vhs.texture } });

    // state
    this.frame = 0;
    this.time = 0;
    // fluorescent tubes on a camcorder balanced for tungsten: walls go
    // green-yellow, not orange (matched against reference frames)
    this.wb = new THREE.Vector3(0.82, 1.0, 1.0);
    this.glitch = 0;
    this.glitchTarget = 0;
    this.tracking = 0;
    this.trackingTarget = 0;
    this.interference = 0; // 0..1 near-field interference (the tall one close by)
    this.interS = 0;
    this.blurVec = new THREE.Vector2();
    this.resetExposure = true;
  }

  /** debug: [exposure, metered average, wanted exposure] of the last frame */
  readExposure() {
    const out = new Float32Array(4);
    this.r.readRenderTargetPixels(this.exp[this.expIdx], 0, 0, 1, 1, out);
    return [out[0], out[1], out[2]];
  }

  pass(mat, target) {
    this.quad.material = mat;
    this.r.setRenderTarget(target);
    this.r.render(this.quadScene, this.quadCam);
  }

  /** render the 3D scene into the HDR target */
  renderScene(scene, camera, overlay = null) {
    this.r.setRenderTarget(this.scene);
    // (a zone that wraps draws each chunk once, so far enough down a long
    // hall there is nothing: there the clear is the haze, not a black hole)
    this.r.setClearColor(this.clearHaze || 0x000000, 1);
    this.r.clear(true, true, false);
    this.r.render(scene, camera);
    // things held in front of the lens (a note) draw over everything
    if (overlay && overlay.children.length) {
      this.r.clearDepth();
      this.r.render(overlay, camera);
    }
  }

  /** run the full chain; viewport = {x,y,w,h} of the 4:3 area in canvas pixels */
  process(dt, viewport, target = null) {
    this.frame++;
    this.time += dt;
    const sceneTex = this.scene.texture;
    // metering + adaptation
    this.mMeter.uniforms.tScene.value = sceneTex;
    this.pass(this.mMeter, this.meter);
    this.pass(this.mReduce, this.meter2);
    const prev = this.exp[this.expIdx];
    const next = this.exp[1 - this.expIdx];
    this.mAdapt.uniforms.tPrev.value = prev.texture;
    this.mAdapt.uniforms.uDt.value = Math.min(dt, 0.1);
    this.mAdapt.uniforms.uReset.value = this.resetExposure ? 1 : 0;
    this.resetExposure = false;
    this.pass(this.mAdapt, next);
    this.expIdx = 1 - this.expIdx;
    const expTex = next.texture;
    // bloom
    this.mBright.uniforms.tScene.value = sceneTex;
    this.mBright.uniforms.tExp.value = expTex;
    this.pass(this.mBright, this.bright);
    this.mBlur.uniforms.tSrc.value = this.bright.texture;
    this.mBlur.uniforms.uDir.value.set(1.2 / (W / 2), 0);
    this.pass(this.mBlur, this.b1b);
    this.mBlur.uniforms.tSrc.value = this.b1b.texture;
    this.mBlur.uniforms.uDir.value.set(0, 1.2 / (H / 2));
    this.pass(this.mBlur, this.b1a);
    this.mBlur.uniforms.tSrc.value = this.b1a.texture;
    this.mBlur.uniforms.uDir.value.set(1.5 / (W / 8), 0);
    this.pass(this.mBlur, this.b2b);
    this.mBlur.uniforms.tSrc.value = this.b2b.texture;
    this.mBlur.uniforms.uDir.value.set(0, 1.5 / (H / 8));
    this.pass(this.mBlur, this.b2a);
    // smear
    this.mSmear.uniforms.tSrc.value = this.b1a.texture;
    this.pass(this.mSmear, this.smear);
    // camera
    const mc = this.mCamera.uniforms;
    mc.tScene.value = sceneTex;
    mc.tExp.value = expTex;
    mc.uBlur.value.copy(this.blurVec);
    mc.uWB.value.copy(this.wb);
    mc.uFrame.value = this.frame % 4096;
    this.interS += (this.interference - this.interS) * (1 - Math.exp(-dt * 4));
    const itf = this.interS;
    mc.uNoise.value = 1.0 + itf * 1.6;
    this.pass(this.mCamera, this.cam);
    // VHS
    this.glitch += (this.glitchTarget - this.glitch) * (1 - Math.exp(-dt * 12));
    this.tracking += (this.trackingTarget - this.tracking) * (1 - Math.exp(-dt * 6));
    this.mChroma.uniforms.uFrame.value = this.frame % 4096;
    this.mChroma.uniforms.uPhaseNoise.value = 0.035 + this.glitch * 0.25;
    this.pass(this.mChroma, this.chroma);
    const mv = this.mVHS.uniforms;
    mv.uFrame.value = this.frame % 4096;
    mv.uTime.value = this.time;
    mv.uGlitch.value = this.glitch;
    mv.uTracking.value = Math.min(1, this.tracking + this.glitch * 0.6 + Math.max(0, itf - 0.5) * 0.3);
    mv.uDropRate.value = 0.0007 * (1 + itf * 4);
    mv.uLumaNoise.value = 0.022 * (1 + itf * 0.8);
    this.pass(this.mVHS, this.vhs);
    this.present(viewport, target);
  }

  /** draw the last processed picture into the 4:3 viewport (also used to
   *  redraw a frozen frame after the canvas was resized) */
  present(viewport, target = null) {
    const r = this.r;
    if (target) target.viewport.set(viewport.x, viewport.y, viewport.w, viewport.h);
    r.setRenderTarget(target);
    r.setClearColor(0x000000, 1);
    r.clear(true, true, false);
    if (!target) r.setViewport(viewport.x, viewport.y, viewport.w, viewport.h);
    this.quad.material = this.mOut;
    r.render(this.quadScene, this.quadCam);
    if (target) r.setRenderTarget(null);
    r.setViewport(0, 0, r.domElement.width, r.domElement.height);
  }
}

export const INTERNAL_W = W;
export const INTERNAL_H = H;
