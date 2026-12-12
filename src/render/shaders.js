// GLSL for world surfaces, dynamic objects (props, rope, entity) and decals.
// All scene shaders output linear HDR radiance into a half-float target; the
// camcorder chain (camcorder.js) turns that into the final tape image.

export const commonPars = /* glsl */ `
uniform sampler2D uField;      // per 0.6 m texel: r = light-state multiplier / 2,
                               // g / b = connects to the +x / +z neighbour
uniform vec2 uFieldRes;        // texels (x, z)
uniform float uFieldWrap;      // 1: the zone wraps around
uniform float uLmLog;          // lightmap encoding: 1 log, 0 sqrt (v1)
uniform float uLmA0;
uniform float uLmK;
uniform float uLmax;
uniform vec2 uProbeSize;       // metres covered by the probe map (x, z)
uniform vec3 uLampPos;
uniform vec3 uLampDir;
uniform vec4 uLamp;            // cosOuter, cosInner, intensity, unused
uniform vec3 uLampColor;
uniform vec3 uFogColor;
uniform float uFogDensity;
uniform vec3 uCamPos;
uniform float uTime;
uniform float uExtraLight;     // dev / accessibility brightness add

// baked light from an encoded lightmap / probe texel
vec3 decodeLight(vec3 s) {
  if (uLmLog > 0.5) return uLmA0 * (exp(s * uLmK) - 1.0);
  return s * s * uLmax;
}

vec4 fieldTexel(vec2 i) {
  vec2 r = uFieldRes;
  i = uFieldWrap > 0.5 ? mod(i, r) : clamp(i, vec2(0.0), r - 1.0);
  return texelFetch(uField, ivec2(i), 0);
}
// Light-state multiplier at a ground position. A bilinear blend of the four
// texels around the point, keeping only those connected to the texel the
// point is in (no wall between their sample points): the state of the next
// room never bleeds under a wall.
float fieldAt(vec2 xz) {
  vec2 t = xz / 0.6 - 0.5;
  vec2 i0 = floor(t);
  vec2 f = t - i0;
  vec2 h = floor(xz / 0.6) - i0;      // home texel: (0|1, 0|1)
  vec4 a = fieldTexel(i0);
  vec4 b = fieldTexel(i0 + vec2(1.0, 0.0));
  vec4 c = fieldTexel(i0 + vec2(0.0, 1.0));
  vec4 d = fieldTexel(i0 + vec2(1.0, 1.0));
  float ab = step(0.5, a.g), cd = step(0.5, c.g), ac = step(0.5, a.b), bd = step(0.5, b.b);
  float ra, rb, rc, rd;
  if (h.x < 0.5 && h.y < 0.5) { ra = 1.0; rb = ab; rc = ac; rd = max(ab * bd, ac * cd); }
  else if (h.y < 0.5) { rb = 1.0; ra = ab; rd = bd; rc = max(ab * ac, bd * cd); }
  else if (h.x < 0.5) { rc = 1.0; ra = ac; rd = cd; rb = max(ac * ab, cd * bd); }
  else { rd = 1.0; rb = bd; rc = cd; ra = max(bd * ab, cd * ac); }
  float wa = (1.0 - f.x) * (1.0 - f.y) * ra;
  float wb = f.x * (1.0 - f.y) * rb;
  float wc = (1.0 - f.x) * f.y * rc;
  float wd = f.x * f.y * rd;
  return (a.r * wa + b.r * wb + c.r * wc + d.r * wd) / max(wa + wb + wc + wd, 1e-4) * 2.0;
}
// camcorder video light: cone with a slightly uneven reflector pattern
vec3 lampAt(vec3 P, vec3 N) {
  if (uLamp.z <= 0.0) return vec3(0.0);
  vec3 L = uLampPos - P;
  float d2 = dot(L, L);
  float d = sqrt(d2);
  L /= d;
  float c = dot(-L, uLampDir);
  float cone = smoothstep(uLamp.x, uLamp.y, c);
  // faint, uneven reflector rings + hot centre
  float a = acos(clamp(c, -1.0, 1.0));
  float rings = 0.965 + 0.035 * sin(a * 75.0 + 2.0 * sin(a * 21.0)) + 0.28 * smoothstep(0.12, 0.0, a);
  float ndl = max(dot(N, L), 0.0);
  return uLampColor * (uLamp.z * cone * rings * ndl / (d2 + 0.25));
}
// fog is light scattered by the air, so it takes the light around it: half
// from where the camera stands (uFogColor), half from the surface's own
// surroundings. Unlit areas fade to black, not to grey.
vec3 applyFog(vec3 col, vec3 P, vec3 localLight) {
  float dist = length(P - uCamPos);
  float f = 1.0 - exp(-dist * uFogDensity);
  float l = clamp(dot(localLight, vec3(0.3333)), 0.0, 1.5);
  return mix(col, uFogColor * (0.45 + 0.55 * l), f);
}
// accessibility fill (brightness setting): only reaches a few metres, like
// eyes making out the nearest walls, so the dark stays dark
vec3 extraAt(vec3 P) {
  return vec3(uExtraLight * exp(-length(P - uCamPos) * 0.35));
}
`;

// ---------------------------------------------------------------------------
// World (baked) surfaces: floor, walls, ceiling
// ---------------------------------------------------------------------------
export const worldVert = /* glsl */ `
varying vec3 vWorld;
varying vec3 vN;
varying vec2 vUv;    // lightmap
varying vec2 vUv0;   // material (metres)
#ifdef LM_UV1
attribute vec2 uv1;
#endif
void main() {
  vec4 wp = modelMatrix * vec4(position, 1.0);
  vWorld = wp.xyz;
  vN = normalize(mat3(modelMatrix) * normal);
#ifdef LM_UV1
  vUv = uv1;
  vUv0 = uv;
#else
  vUv = uv;
  vUv0 = uv;
#endif
  gl_Position = projectionMatrix * viewMatrix * wp;
}
`;

export const worldFrag = /* glsl */ `
uniform sampler2D uLM;
uniform float uHasLM;
uniform sampler2D uAlbedo;
uniform sampler2D uNormal;
uniform float uHasNormal;
uniform sampler2D uGrime;
uniform sampler2D uFixtures;   // per 2.4 m cell: r intensity, g kind (0 none, .5 missing, 1 present), b tint
uniform float uCells;
uniform float uLensRadiance;
uniform float uWallH;
uniform vec3 uTint;            // albedo multiplier (district tone)
uniform float uTile;           // metres per texture repeat
uniform vec4 uBase;            // walls: baseboard colour (linear) and height (m)
uniform vec3 uDamp;            // walls: rising damp amount, tide-mark amount, tide height (m)
uniform float uGrimeAmt;       // generic: world-space grime (scuffs, dirt in the low band)
uniform vec3 uEmit;            // self-lit surfaces (an overcast sky): radiance added as is
uniform float uUvRot;          // generic: 1 = the texture's u runs along the model's v (floorboards along a hall)
${commonPars}
varying vec3 vWorld;
varying vec3 vN;
varying vec2 vUv;
varying vec2 vUv0;

vec3 decodeLM() {
  if (uHasLM < 0.5) return vec3(0.62, 0.60, 0.52);
  return decodeLight(texture(uLM, vUv).rgb);
}

void main() {
  vec3 P = vWorld;
  vec3 N = normalize(vN);
  vec3 light = decodeLM();
  vec3 alb;
  vec3 Nd = N;
  vec3 Ldom;
  vec3 emit = vec3(0.0);
  float detailAmt = 0.8;

#if defined(SURF_FLOOR)
  vec2 uv = vec2(P.x, -P.z) / uTile;
  alb = texture(uAlbedo, uv).rgb;
  // the reference carpet is a dull grey-brown, not tan
  alb = mix(vec3(dot(alb, vec3(0.2126, 0.7152, 0.0722))), alb, 0.68) * uTint;
  vec3 g = texture(uGrime, P.xz / 14.4).rgb;
  vec3 g2 = texture(uGrime, P.xz / 4.8 + 0.37).rgb;
  float wet = smoothstep(0.50, 0.85, g.b);
  alb *= mix(1.0, 0.78, wet);
  alb = mix(alb, alb * vec3(0.95, 0.92, 0.80), wet);
  alb *= 0.92 + 0.16 * g2.g;
  alb *= mix(1.0, 0.85, smoothstep(0.55, 0.9, g.r));
  vec3 nm = texture(uNormal, uv).xyz * 2.0 - 1.0;
  Nd = normalize(vec3(nm.x, nm.z, -nm.y));
  Ldom = vec3(0.0, 1.0, 0.0);
  detailAmt = 0.5;
#elif defined(SURF_WALL)
  // (a horizontal face, like the top of a low wall, uses x as its u)
  vec3 T = abs(N.y) > 0.7 ? vec3(1.0, 0.0, 0.0) : normalize(cross(vec3(0.0, 1.0, 0.0), N));
  float u = dot(P, T);
  // height above the floor this wall stands on (the material v; a wall on a
  // floor at y = 0 has v = y); horizontal faces (wall caps) sit at mid height
  // height above this wall's own floor: the zone writes it into uv.v, and the
  // glTF export flips v (v' = 1 - v), so undo that here
  float hy = abs(N.y) > 0.7 ? 1.0 : 1.0 - vUv0.y;
  vec2 uv = abs(N.y) > 0.7 ? P.xz / uTile : vec2(u, hy) / uTile;
  alb = texture(uAlbedo, uv).rgb * uTint;
  vec3 nm = texture(uNormal, uv).xyz * 2.0 - 1.0;
  nm.xy *= 0.55 * uHasNormal; // the paper's emboss reads only up close
  vec3 g = texture(uGrime, vec2(u, hy) / 9.6).rgb;
  vec3 g2 = texture(uGrime, vec2(u * 0.5, hy * 0.25) / 2.4 + 0.21).rgb;
  // rising damp near the floor and drips under the ceiling
  float damp = smoothstep(0.55, 0.0, hy + (g2.g - 0.5) * 0.35) * smoothstep(0.35, 0.75, g.b);
  float drip = smoothstep(uWallH - 0.7, uWallH, hy + (g2.r - 0.5) * 0.6) * smoothstep(0.62, 0.9, g.r);
  alb *= 0.94 + 0.10 * g.g;
  alb = mix(alb, alb * vec3(0.78, 0.72, 0.55), damp * 0.8 * uDamp.x);
  alb = mix(alb, alb * vec3(0.72, 0.66, 0.50), drip * 0.6);
  if (uDamp.y > 0.0) {
    // flood tide marks: a soaked band up to a wavy line, a darker crust at the line
    float th = uDamp.z + (g2.r - 0.5) * 0.10 + (g.g - 0.5) * 0.06;
    float soak = smoothstep(th + 0.02, th - 0.10, hy);
    float line = exp(-pow((hy - th) / 0.018, 2.0)) + 0.5 * exp(-pow((hy - th + 0.09) / 0.012, 2.0));
    alb = mix(alb, alb * vec3(0.80, 0.74, 0.58), soak * uDamp.y);
    alb = mix(alb, alb * vec3(0.55, 0.47, 0.33), clamp(line, 0.0, 1.0) * uDamp.y * (0.6 + 0.4 * g.b));
  }
  // baseboard: slightly glossier paint or wood with a lit top edge
  if (hy < uBase.w) {
    alb = uBase.rgb * (0.96 + 0.06 * g.g);
    nm = vec3(0.0, 0.0, 1.0);
    if (hy > uBase.w - 0.012) nm = normalize(vec3(0.0, 0.75, 0.66));
  }
  Nd = normalize(T * nm.x + vec3(0.0, 1.0, 0.0) * nm.y + N * nm.z);
  Ldom = normalize(N * 0.55 + vec3(0.0, 0.83, 0.0));
#elif defined(SURF_GENERIC)
  // any surface with its own material uv (metres) and texture
  vec2 uv = (uUvRot > 0.5 ? vUv0.yx : vUv0) / uTile;
  alb = texture(uAlbedo, uv).rgb * uTint;
  if (uHasNormal > 0.5) {
    vec3 nm = texture(uNormal, uv).xyz * 2.0 - 1.0;
    if (uUvRot > 0.5) nm.xy = nm.yx;
    vec3 T = abs(N.y) > 0.7 ? vec3(1.0, 0.0, 0.0) : normalize(cross(vec3(0.0, 1.0, 0.0), N));
    vec3 B = cross(N, T);
    Nd = normalize(T * nm.x * 0.6 + B * nm.y * 0.6 + N * nm.z);
  }
  if (uGrimeAmt > 0.0) {
    // world-space dirt so repeats do not read: mottling, darker patches, and
    // on walls a scuffed band low down
    vec2 gp = abs(N.y) > 0.7 ? P.xz : vec2(dot(P.xz, vec2(-N.z, N.x)), P.y);
    vec3 g = texture(uGrime, gp / 6.4 + 0.13).rgb;
    vec3 g2 = texture(uGrime, gp / 3.2 + 0.61).rgb;   // (periods divide 19.2 m: copies of a space match)
    alb *= mix(1.0, 0.90 + 0.16 * g.g, uGrimeAmt);
    alb = mix(alb, alb * vec3(0.78, 0.74, 0.66), smoothstep(0.58, 0.9, g.r) * 0.7 * uGrimeAmt);
    alb *= mix(1.0, 0.93 + 0.1 * g2.b, uGrimeAmt);
  }
  Ldom = abs(N.y) > 0.7 ? vec3(0.0, sign(N.y), 0.0) : normalize(N * 0.55 + vec3(0.0, 0.83, 0.0));
  detailAmt = uHasNormal > 0.5 ? 0.6 : 0.0;
#else // ceiling
  vec2 p = P.xz;
  vec2 uv = (p - 0.6) / 7.2;
  alb = texture(uAlbedo, uv).rgb;
  vec3 g = texture(uGrime, p / 9.6 + 0.5).rgb;
  alb *= 0.95 + 0.08 * g.g;
  Ldom = vec3(0.0, -1.0, 0.0);
  detailAmt = 0.0;
#ifdef FIXTURE_GRID
  // light fixture slot (one 1.2 m tile at each 2.4 m cell centre)
  vec2 cell = floor(p / 2.4);
  vec2 local = p - (cell + 0.5) * 2.4;
  vec2 al = abs(local);
  float m = max(al.x, al.y);
  if (m < 0.6) {
    vec4 fx = texture(uFixtures, (mod(cell, uCells) + 0.5) / uCells);
    if (fx.g > 0.75) {
      // present: 2.5 cm white frame flange, recessed prismatic lens with 4 tubes
      if (m > 0.575) {
        alb = vec3(0.80, 0.79, 0.74);
        // frame catches spill from its own lens
        light += vec3(1.0, 0.97, 0.9) * fx.r * 0.9;
      } else {
        float s = fx.r;
        float tubes = 0.0;
        for (int i = 0; i < 4; i++) {
          float tx = -0.45 + 0.30 * float(i);
          float d = (local.x - tx) / 0.075;
          tubes += exp(-d * d);
        }
        float ends = smoothstep(0.575, 0.50, al.y);
        float edge = smoothstep(0.575, 0.42, al.x);
        // prismatic mottling
        float prism = 0.94 + 0.06 * sin(local.x * 260.0) * sin(local.y * 260.0);
        float L = (0.55 + 0.75 * tubes * ends) * (0.72 + 0.28 * edge) * prism;
        vec3 tint = mix(vec3(1.0, 0.98, 0.90), vec3(0.93, 1.0, 0.94), fx.b);
        emit = tint * (L * s * uLensRadiance);
        alb = vec3(0.70, 0.70, 0.66);
        light *= 0.3;
      }
    } else if (fx.g > 0.25) {
      // missing fixture: open hole into the dark plenum
      alb = vec3(0.025, 0.022, 0.018);
      if (m > 0.585) alb = vec3(0.35, 0.34, 0.30);
    }
  }
#endif
#endif

  // (walls look the field up just in front of themselves, in their own room)
  float f = fieldAt(P.xz + N.xz * 0.12);
  float detail = (0.5 + 0.5 * dot(Nd, Ldom)) / max(0.5 + 0.5 * dot(N, Ldom), 0.05);
  light *= mix(1.0, detail, detailAmt);
  vec3 col = alb * (light * f + extraAt(P) + lampAt(P, Nd)) + emit + uEmit;
  col = applyFog(col, P, light * f + uEmit);
  gl_FragColor = vec4(col, 1.0);
}
`;

// ---------------------------------------------------------------------------
// Dynamic objects: lit by the floor irradiance probe + light field + lamp.
// Supports skinning (three.js injects USE_SKINNING for skinned meshes).
// ---------------------------------------------------------------------------
export const dynVert = /* glsl */ `
#include <common>
#include <skinning_pars_vertex>
varying vec3 vWorld;
varying vec3 vN;
varying vec2 vUv;
#if defined(USE_COLOR) || defined(USE_COLOR_ALPHA)
varying vec3 vColor;
#endif
void main() {
#if defined(USE_COLOR_ALPHA)
  vColor = color.rgb;
#elif defined(USE_COLOR)
  vColor = color;
#endif
  #include <skinbase_vertex>
  #include <begin_vertex>
  #include <beginnormal_vertex>
  #include <skinnormal_vertex>
  #include <skinning_vertex>
#ifdef USE_INSTANCING
  transformed = (instanceMatrix * vec4(transformed, 1.0)).xyz;
  objectNormal = mat3(instanceMatrix) * objectNormal;
#endif
  vec4 wp = modelMatrix * vec4(transformed, 1.0);
  vWorld = wp.xyz;
  vN = normalize(mat3(modelMatrix) * objectNormal);
  vUv = uv;
  gl_Position = projectionMatrix * viewMatrix * wp;
}
`;

export const dynFrag = /* glsl */ `
uniform sampler2D uProbe;
uniform sampler2D uMap;
uniform float uHasMap;
uniform sampler2D uAO;
uniform float uHasAO;
uniform vec3 uColor;
uniform float uRough;
uniform float uMetal;
uniform vec3 uEmissive;
uniform sampler2D uEmMap;
uniform float uHasEmMap;
uniform float uEmFlipY;       // 1: a picture made in the browser (a canvas, a render target) on a glTF model's UVs
uniform float uOpacity;
uniform float uBlend;         // < 1: a see-through material (glass, a bottle), blended
uniform float uProbeOff;      // > 0: read the light that far out in front of the surface (a facade with a dark room behind it)
uniform float uWallH;
${commonPars}
varying vec3 vWorld;
varying vec3 vN;
varying vec2 vUv;
#if defined(USE_COLOR) || defined(USE_COLOR_ALPHA)
varying vec3 vColor;
#endif
void main() {
  vec3 P = vWorld;
  vec3 N = normalize(vN);
  if (!gl_FrontFacing) N = -N;
  vec4 tex = uHasMap > 0.5 ? texture(uMap, vUv) : vec4(1.0);
  if (tex.a * uOpacity < 0.5) discard;
  vec3 alb = uColor * tex.rgb;
#if defined(USE_COLOR) || defined(USE_COLOR_ALPHA)
  alb *= vColor;
#endif
  float ao = uHasAO > 0.5 ? texture(uAO, vUv).r : 1.0;
  vec2 PQ = P.xz + N.xz * uProbeOff;
  vec3 s = texture(uProbe, PQ / uProbeSize).rgb;
  vec3 E = decodeLight(s) * fieldAt(PQ);
  float h = clamp(P.y / uWallH, 0.0, 1.0);
  // upward-facing surfaces see the fixtures; downward ones see the carpet bounce
  float up = N.y;
  vec3 irr = E * (0.62 + 0.38 * up + 0.30 * h * max(up, 0.0)) * mix(1.0, 0.55, max(-up, 0.0));
  vec3 V = normalize(uCamPos - P);
  vec3 R = reflect(-V, N);
  float shin = mix(80.0, 6.0, uRough);
  float spec = pow(max(R.y, 0.0), shin) * (1.0 - uRough) * (0.25 + 0.75 * uMetal) * 1.6;
  vec3 diffuse = alb * (1.0 - uMetal * 0.7);
  vec3 lamp = lampAt(P, N);
  vec3 lampSpec = vec3(0.0);
  if (uLamp.z > 0.0) {
    vec3 L = normalize(uLampPos - P);
    vec3 H = normalize(L + V);
    lampSpec = lamp * pow(max(dot(N, H), 0.0), shin) * (1.0 - uRough) * 0.5;
  }
  vec2 euv = uEmFlipY > 0.5 ? vec2(vUv.x, 1.0 - vUv.y) : vUv;
  vec3 em = uEmissive * (uHasEmMap > 0.5 ? texture(uEmMap, euv).rgb : vec3(1.0));
  vec3 col = diffuse * (irr * ao + extraAt(P) + lamp) + E * spec * mix(vec3(1.0), alb, uMetal) + lampSpec + em;
  col = applyFog(col, P, E);
  // see-through: the highlights stay bright on the glass
  float alpha = uBlend < 0.999 ? clamp(uBlend + dot(E * spec + lampSpec, vec3(0.333)), 0.0, 1.0) : 1.0;
  gl_FragColor = vec4(col, alpha);
}
`;

// ---------------------------------------------------------------------------
// Floor decals (tape arrows, stains, paper): alpha blended, lit like the floor.
// ---------------------------------------------------------------------------
export const decalVert = /* glsl */ `
varying vec3 vWorld;
varying vec2 vUv;
void main() {
  vec4 wp = modelMatrix * vec4(position, 1.0);
  vWorld = wp.xyz;
  vUv = uv;
  gl_Position = projectionMatrix * viewMatrix * wp;
}
`;
export const decalFrag = /* glsl */ `
uniform sampler2D uProbe;
uniform sampler2D uMap;
uniform vec3 uColor;
uniform float uOpacity;
uniform float uGloss;
uniform vec3 uDecalN;          // the surface the decal lies on (floor: +y)
uniform float uRetro;          // retroreflective gain in the camera light
${commonPars}
varying vec3 vWorld;
varying vec2 vUv;
void main() {
  vec4 t = texture(uMap, vUv);
  float a = t.a * uOpacity;
  if (a < 0.01) discard;
  vec3 P = vWorld;
  vec3 N = uDecalN;
  // floor decals read the floor probe; wall decals read it a little out from the wall
  vec2 pp = P.xz + N.xz * 0.3;
  vec3 s = texture(uProbe, pp / uProbeSize).rgb;
  vec3 E = decodeLight(s) * fieldAt(pp) * (N.y > 0.5 ? 1.0 : 0.8);
  vec3 V = normalize(uCamPos - P);
  float spec = N.y > 0.5 ? pow(max(reflect(-V, N).y, 0.0), 24.0) * uGloss : 0.0;
  vec3 lamp = lampAt(P, N);
  // retroreflective tape sends the camera light straight back at the lens
  vec3 col = uColor * t.rgb * (E + extraAt(P) + lamp * (1.0 + uRetro * 14.0)) + E * spec * 0.3;
  col = applyFog(col, P, E);
  gl_FragColor = vec4(col, a);
}
`;

// ---------------------------------------------------------------------------
// Paper (handwritten notes): the page canvas over scanned fibre and crumple
// maps, matte, lit like dynamic objects. The back of the sheet is blank stock
// with the writing faintly showing through. Vertex shader: dynVert.
// ---------------------------------------------------------------------------
export const paperFrag = /* glsl */ `
uniform sampler2D uProbe;
uniform float uWallH;
uniform sampler2D uMap;       // page, alpha = paper outline
uniform sampler2D uGrain;     // fibre luminance detail (tiled)
uniform sampler2D uGrainN;    // fibre normals (tiled)
uniform sampler2D uCreaseN;   // crumple normals
uniform sampler2D uCreaseAO;  // crumple shading
uniform vec4 uCreaseXf;       // crumple uv scale (xy) and offset (zw)
uniform float uCrease;        // crumple strength
uniform vec2 uGrainRep;       // fibre repeats across the page
uniform vec3 uBack;           // back of the stock (linear)
uniform float uLampScale;     // < 1 while held at the lens (the operator angles it out of the hotspot)
uniform float uProbeOff;      // > 0: read the light that far out in front of the sheet (one taped to a wall)
uniform float uLightGain;     // the room light on the sheet (not the lamp), to match a baked face it is taped to
${commonPars}
varying vec3 vWorld;
varying vec3 vN;
varying vec2 vUv;
vec3 perturb(vec3 N, vec3 P, vec2 uv, vec3 nt) {
  vec3 dp1 = dFdx(P), dp2 = dFdy(P);
  vec2 du1 = dFdx(uv), du2 = dFdy(uv);
  vec3 dp2perp = cross(dp2, N), dp1perp = cross(N, dp1);
  vec3 T = dp2perp * du1.x + dp1perp * du2.x;
  vec3 B = dp2perp * du1.y + dp1perp * du2.y;
  float invmax = inversesqrt(max(max(dot(T, T), dot(B, B)), 1e-12));
  return normalize(mat3(T * invmax, B * invmax, N) * nt);
}
void main() {
  vec4 page = texture(uMap, vUv);
  if (page.a < 0.5) discard;
  vec3 P = vWorld;
  vec3 N = normalize(vN);
  bool front = gl_FrontFacing;
  if (!front) N = -N;
  // (the flat sheet's own normal, before the crumple: the probe is read out in front of it)
  vec2 PQ = P.xz + N.xz * uProbeOff;
  vec2 cuv = vUv * uCreaseXf.xy + uCreaseXf.zw;
  vec3 cn = texture(uCreaseN, cuv).xyz * 2.0 - 1.0;
  vec3 gn = texture(uGrainN, vUv * uGrainRep).xyz * 2.0 - 1.0;
  vec3 nt = normalize(vec3(cn.xy * uCrease + gn.xy * 0.3, 1.0));
  N = perturb(N, P, vUv, nt);
  float grain = 1.0 + (texture(uGrain, vUv * uGrainRep).r - 0.5) * 0.3;
  float cao = mix(1.0, texture(uCreaseAO, cuv).r, uCrease * 0.6);
  vec3 alb;
  if (front) {
    alb = page.rgb;
  } else {
    float l = dot(page.rgb, vec3(0.299, 0.587, 0.114));
    float lb = dot(uBack, vec3(0.299, 0.587, 0.114));
    alb = uBack * mix(1.0, clamp(l / max(lb, 1e-3), 0.0, 1.0), 0.16);
  }
  alb *= grain * cao;
  vec3 s = texture(uProbe, PQ / uProbeSize).rgb;
  vec3 E = decodeLight(s) * fieldAt(PQ);
  float h = clamp(P.y / uWallH, 0.0, 1.0);
  float up = N.y;
  vec3 irr = E * (0.62 + 0.38 * up + 0.30 * h * max(up, 0.0)) * mix(1.0, 0.55, max(-up, 0.0)) * uLightGain;
  vec3 lamp = lampAt(P, N) * uLampScale;
  vec3 V = normalize(uCamPos - P);
  float sheen = pow(1.0 - max(dot(N, V), 0.0), 5.0) * 0.05;
  vec3 col = alb * (irr + extraAt(P) + lamp) + (irr + lamp) * sheen;
  col = applyFog(col, P, E);
  gl_FragColor = vec4(col, 1.0);
}
`;
