// The house (zone 'house'): the set dressing that is not baked. The water in
// the pool, the drag trail through the household, the keyhole in the brown
// door, Marta's pack and her headlamp on the floor of the nest, the screens of
// the televisions, the grandfather clock's pendulum and face, the portrait.
import * as THREE from 'three';
import { rng } from '../core/util.js';
import { canvasTex } from './props.js';
import { commonPars } from '../render/shaders.js';

const gauss = (R) => (R() + R() + R() - 1.5) / 1.5;

// --------------------------------------------------------------------------- water
const waterVert = /* glsl */ `
varying vec3 vWorld;
void main() {
  vec4 wp = modelMatrix * vec4(position, 1.0);
  vWorld = wp.xyz;
  gl_Position = projectionMatrix * viewMatrix * wp;
}
`;
const waterFrag = /* glsl */ `
uniform sampler2D uProbe;
uniform vec3 uDeep;           // the water's own colour (murky green), lit
uniform vec3 uGlint[24];      // the ceiling's downlights (their reflections)
uniform int uNG;
uniform vec3 uUW[8];          // lights in the basin walls, under water
uniform int uNU;
uniform float uStir;          // extra ripple (something fell in)
uniform vec2 uStirAt;
${commonPars}
varying vec3 vWorld;
void main() {
  vec3 P = vWorld;
  vec3 V = normalize(uCamPos - P);
  float t = uTime;
  vec2 q = P.xz;
  // slow wind-less ripples (the filter hums), plus rings where something went in
  vec2 g = vec2(0.0);
  g += vec2(cos(q.x * 1.7 + t * 0.55 + q.y * 0.3), cos(q.y * 1.3 - t * 0.45)) * 0.010;
  g += vec2(cos((q.x + q.y) * 3.3 + t * 1.1), cos((q.x - q.y) * 2.9 - t * 0.9)) * 0.006;
  g += vec2(cos(q.x * 8.1 - t * 1.9 + q.y * 1.7), cos(q.y * 7.3 + t * 1.6 - q.x * 0.8)) * 0.0025;
  if (uStir > 0.001) {
    vec2 d = q - uStirAt;
    float r = length(d) + 1e-3;
    float w = sin(r * 9.0 - t * 7.0) * exp(-r * 0.45) * uStir;
    g += d / r * w * 0.06;
  }
  vec3 N = normalize(vec3(-g.x, 1.0, -g.y));
  vec3 E = decodeLight(texture(uProbe, P.xz / uProbeSize).rgb) * fieldAt(P.xz);
  float ndv = max(dot(N, V), 0.0);
  float fres = 0.02 + 0.98 * pow(1.0 - ndv, 5.0);
  // the body of the water: murk, lit from above and by the lamps in its walls
  vec3 body = uDeep * (E * 0.55 + extraAt(P));
  vec3 uw = vec3(0.0);
  for (int i = 0; i < 8; i++) {
    if (i >= uNU) break;
    vec2 d = P.xz - uUW[i].xz;
    uw += exp(-dot(d, d) * 0.9) * vec3(0.10, 0.34, 0.24);
  }
  body += uw * (0.75 + 0.25 * sin(t * 0.7 + P.x));
  // what it reflects: the white ceiling (about as bright as the room) and
  // sharp glints of the downlights, broken up by the ripples
  vec3 refl = E * vec3(0.86, 0.92, 0.92) * 0.5;
  float glint = 0.0;
  for (int i = 0; i < 24; i++) {
    if (i >= uNG) break;
    vec3 L = normalize(uGlint[i] - P);
    vec3 H = normalize(L + V);
    glint += pow(max(dot(N, H), 0.0), 900.0);
  }
  refl += vec3(1.0, 0.97, 0.92) * glint * 9.0;
  // the camera light: a hot spot on the surface
  vec3 lamp = lampAt(P, N);
  vec3 col = mix(body, refl, fres) + lamp * (0.05 + 0.6 * pow(max(dot(N, normalize(V + normalize(uLampPos - P))), 0.0), 60.0));
  col = applyFog(col, P, E);
  gl_FragColor = vec4(col, mix(0.86, 0.985, fres));
}
`;

function waterMaterial(mats, lv) {
  const s = mats.shared;
  const glints = [], uws = [];
  for (const L of lv.layout.lights || []) {
    if (L.kind === 'recessed' && L.state !== 'off' && glints.length < 24) glints.push(new THREE.Vector3(L.pos[0], L.pos[1], L.pos[2]));
    if (L.kind === 'pool_light' && uws.length < 8) uws.push(new THREE.Vector3(L.pos[0], L.pos[1], L.pos[2]));
  }
  while (glints.length < 24) glints.push(new THREE.Vector3(0, -100, 0));
  while (uws.length < 8) uws.push(new THREE.Vector3(0, -100, 0));
  return new THREE.ShaderMaterial({
    name: 'water',
    vertexShader: waterVert,
    fragmentShader: waterFrag,
    transparent: true,
    depthWrite: false,
    uniforms: {
      ...mats.common(),
      uProbe: s.uProbe,
      uDeep: { value: new THREE.Color(0.075, 0.16, 0.115) },
      uGlint: { value: glints },
      uNG: { value: lv.layout.lights.filter((L) => L.kind === 'recessed' && L.state !== 'off').length },
      uUW: { value: uws },
      uNU: { value: Math.min(8, lv.layout.lights.filter((L) => L.kind === 'pool_light').length) },
      uStir: { value: 0 },
      uStirAt: { value: new THREE.Vector2() },
    },
  });
}

// --------------------------------------------------------------------------- textures
/** something heavy dragged over carpet and boards: the pile brushed flat and
 *  darker, grit, a few dark smears and skips (white on transparent: the
 *  decal's colour darkens it) */
function dragTexture(seed) {
  return canvasTex(128, 1024, (g, w, h) => {
    const R = rng(seed);
    g.clearRect(0, 0, w, h);
    // the main brushed band, wandering a little across the strip
    let cx = w / 2;
    for (let y = 0; y < h; y += 2) {
      cx += gauss(R) * 1.2;
      cx = Math.max(w * 0.35, Math.min(w * 0.65, cx));
      const bw = w * (0.22 + 0.1 * Math.sin(y * 0.013 + R() * 0.2));
      const a = 0.32 + 0.18 * Math.sin(y * 0.021) + gauss(R) * 0.06;
      const gr = g.createLinearGradient(cx - bw, 0, cx + bw, 0);
      gr.addColorStop(0, 'rgba(0,0,0,0)');
      gr.addColorStop(0.35, `rgba(0,0,0,${a})`);
      gr.addColorStop(0.65, `rgba(0,0,0,${a})`);
      gr.addColorStop(1, 'rgba(0,0,0,0)');
      g.fillStyle = gr;
      g.fillRect(cx - bw, y, bw * 2, 2);
    }
    // drag lines (a strap, a buckle)
    for (let k = 0; k < 5; k++) {
      let x = w * (0.3 + R() * 0.4);
      g.strokeStyle = `rgba(0,0,0,${0.15 + R() * 0.25})`;
      g.lineWidth = 1 + R() * 2;
      g.beginPath();
      g.moveTo(x, 0);
      for (let y = 0; y < h; y += 16) {
        x += gauss(R) * 2;
        g.lineTo(x, y);
      }
      g.stroke();
    }
    // dark smears where it was set down and picked up again
    for (let k = 0; k < 7; k++) {
      const y = R() * h, x = w * (0.35 + R() * 0.3), r = 10 + R() * 22;
      const gr = g.createRadialGradient(x, y, 0, x, y, r);
      gr.addColorStop(0, `rgba(0,0,0,${0.35 + R() * 0.25})`);
      gr.addColorStop(1, 'rgba(0,0,0,0)');
      g.fillStyle = gr;
      g.beginPath();
      g.ellipse(x, y, r * 0.6, r * 1.6, 0, 0, Math.PI * 2);
      g.fill();
    }
    // skips: where it was lifted clear
    for (let k = 0; k < 3; k++) {
      const y = R() * h;
      g.clearRect(0, y, w, 6 + R() * 18);
    }
  });
}

/** an old painted portrait: a couple in dark clothes, posed, against a brown
 *  ground; their faces have been rubbed off the canvas, down to the grey
 *  under-paint, in small circles */
function portraitTexture(seed) {
  return canvasTex(384, 480, (g, w, h) => {
    const R = rng(seed);
    // ground: warm brown, darker toward the edges, crackle
    const bg = g.createRadialGradient(w * 0.5, h * 0.42, 20, w * 0.5, h * 0.5, w * 0.75);
    bg.addColorStop(0, '#5a4630');
    bg.addColorStop(1, '#1c140d');
    g.fillStyle = bg;
    g.fillRect(0, 0, w, h);
    const fig = (x, y, s, col, coll) => {
      // shoulders and body
      g.fillStyle = col;
      g.beginPath();
      g.moveTo(x - 70 * s, h);
      g.bezierCurveTo(x - 72 * s, y + 120 * s, x - 60 * s, y + 70 * s, x - 22 * s, y + 58 * s);
      g.lineTo(x + 22 * s, y + 58 * s);
      g.bezierCurveTo(x + 60 * s, y + 70 * s, x + 72 * s, y + 120 * s, x + 70 * s, h);
      g.closePath();
      g.fill();
      // collar
      g.fillStyle = coll;
      g.beginPath();
      g.moveTo(x - 16 * s, y + 56 * s);
      g.lineTo(x, y + 84 * s);
      g.lineTo(x + 16 * s, y + 56 * s);
      g.closePath();
      g.fill();
      // neck and head (painted skin, then rubbed away)
      g.fillStyle = '#b08a68';
      g.fillRect(x - 10 * s, y + 36 * s, 20 * s, 24 * s);
      g.beginPath();
      g.ellipse(x, y + 14 * s, 25 * s, 32 * s, 0, 0, Math.PI * 2);
      g.fill();
      // hair
      g.fillStyle = '#2a1d14';
      g.beginPath();
      g.ellipse(x, y - 2 * s, 27 * s, 22 * s, 0, Math.PI, Math.PI * 2);
      g.fill();
      // the face rubbed out: grey ground in scrubbed circles, a smear down
      for (let k = 0; k < 60; k++) {
        const a = R() * Math.PI * 2, r = R() * 22 * s;
        const px = x + Math.cos(a) * r, py = y + 16 * s + Math.sin(a) * r * 1.2;
        g.strokeStyle = `rgba(${120 + R() * 30},${116 + R() * 30},${108 + R() * 26},${0.25 + R() * 0.3})`;
        g.lineWidth = 2 + R() * 3;
        g.beginPath();
        g.arc(px, py, 3 + R() * 8 * s, R() * 6, R() * 6 + 2 + R() * 3);
        g.stroke();
      }
      const sm = g.createLinearGradient(x, y + 10 * s, x, y + 90 * s);
      sm.addColorStop(0, 'rgba(110,104,96,0.55)');
      sm.addColorStop(1, 'rgba(110,104,96,0)');
      g.fillStyle = sm;
      g.fillRect(x - 12 * s, y + 10 * s, 24 * s, 80 * s);
    };
    fig(w * 0.36, h * 0.3, 1.25, '#171310', '#d8d0bc');
    fig(w * 0.64, h * 0.36, 1.1, '#2a1a22', '#c8b89a');
    // varnish gone yellow, and craquelure
    g.fillStyle = 'rgba(150,110,30,0.18)';
    g.fillRect(0, 0, w, h);
    g.strokeStyle = 'rgba(10,6,2,0.28)';
    g.lineWidth = 1;
    for (let k = 0; k < 220; k++) {
      let x = R() * w, y = R() * h;
      g.beginPath();
      g.moveTo(x, y);
      for (let j = 0; j < 4; j++) {
        x += gauss(R) * 14;
        y += gauss(R) * 14;
        g.lineTo(x, y);
      }
      g.stroke();
    }
  });
}

/** a clock face: cream enamel, black numerals, hands at a time that is right */
function clockFaceTexture(hh, mm) {
  return canvasTex(256, 256, (g, w, h) => {
    const c = w / 2;
    g.fillStyle = '#e8dfc6';
    g.fillRect(0, 0, w, h);
    const rim = g.createRadialGradient(c, c, c * 0.7, c, c, c);
    rim.addColorStop(0, 'rgba(0,0,0,0)');
    rim.addColorStop(1, 'rgba(80,60,30,0.35)');
    g.fillStyle = rim;
    g.fillRect(0, 0, w, h);
    g.strokeStyle = '#1a1410';
    g.lineWidth = 3;
    g.beginPath();
    g.arc(c, c, c * 0.92, 0, Math.PI * 2);
    g.stroke();
    g.fillStyle = '#1a1410';
    g.font = 'bold 26px serif';
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    const RN = ['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI'];
    for (let i = 0; i < 12; i++) {
      const a = (i / 12) * Math.PI * 2;
      g.save();
      g.translate(c + Math.sin(a) * c * 0.74, c - Math.cos(a) * c * 0.74);
      g.rotate(a);
      g.fillText(RN[i], 0, 0);
      g.restore();
    }
    for (let i = 0; i < 60; i++) {
      const a = (i / 60) * Math.PI * 2;
      const r0 = c * (i % 5 ? 0.88 : 0.85);
      g.lineWidth = i % 5 ? 1 : 2.5;
      g.beginPath();
      g.moveTo(c + Math.sin(a) * r0, c - Math.cos(a) * r0);
      g.lineTo(c + Math.sin(a) * c * 0.91, c - Math.cos(a) * c * 0.91);
      g.stroke();
    }
    const hand = (a, len, wd) => {
      g.lineWidth = wd;
      g.lineCap = 'round';
      g.beginPath();
      g.moveTo(c - Math.sin(a) * len * 0.15, c + Math.cos(a) * len * 0.15);
      g.lineTo(c + Math.sin(a) * len, c - Math.cos(a) * len);
      g.stroke();
    };
    hand(((hh % 12) + mm / 60) / 12 * Math.PI * 2, c * 0.48, 7);
    hand((mm / 60) * Math.PI * 2, c * 0.7, 4);
    g.beginPath();
    g.arc(c, c, 6, 0, Math.PI * 2);
    g.fill();
  });
}

/** television static (grey noise with a rolling bar), redrawn a few times a second */
function staticCanvas() {
  const c = document.createElement('canvas');
  c.width = 96;
  c.height = 72;
  return c;
}
function drawStatic(c, t) {
  const g = c.getContext('2d');
  const img = g.createImageData(c.width, c.height);
  const bar = ((t * 0.35) % 1) * c.height;
  for (let y = 0; y < c.height; y++) {
    const roll = Math.abs(y - bar) < 6 ? 0.65 : 1;
    for (let x = 0; x < c.width; x++) {
      const v = (Math.random() * 200 + 30) * roll;
      const i = (y * c.width + x) * 4;
      img.data[i] = v;
      img.data[i + 1] = v;
      img.data[i + 2] = v * 1.05;
      img.data[i + 3] = 255;
    }
  }
  g.putImageData(img, 0, 0);
}

// --------------------------------------------------------------------------- build
export async function buildHouseProps(P) {
  const lv = P.level;
  const mats = P.mats;

  // --- the pool's water ----------------------------------------------------------
  const wf = lv.feature('water');
  if (wf) {
    const [x0, z0, x1, z1] = wf.rect;
    const geo = new THREE.PlaneGeometry(x1 - x0, z1 - z0, 1, 1);
    geo.rotateX(-Math.PI / 2);
    const mat = waterMaterial(mats, lv);
    const m = new THREE.Mesh(geo, mat);
    m.renderOrder = 2;
    P.add(m, (x0 + x1) / 2, (z0 + z1) / 2, wf.y, 0);
    P.water = { mesh: m, mat, f: wf, stir: 0 };
  }

  // --- the drag trail --------------------------------------------------------------
  const tf = lv.feature('drag_trail');
  if (tf) {
    const pts = tf.points.map((p) => new THREE.Vector3(p[0], p[1] + 0.006, p[2]));
    const w = tf.w || 0.34;
    const tex = dragTexture(tf.seed || 5);
    tex.wrapT = THREE.RepeatWrapping;
    const mat = mats.decal(tex, new THREE.Color(0.42, 0.36, 0.3), { gloss: 0.05 });
    // one ribbon per run on the same floor (it does not float across the steps)
    let run = [pts[0]];
    const flush = () => {
      if (run.length < 2) return;
      const pos = [], uv = [], idx = [];
      let v = 0;
      for (let i = 0; i < run.length; i++) {
        const a = run[Math.max(0, i - 1)], b = run[Math.min(run.length - 1, i + 1)];
        const dx = b.x - a.x, dz = b.z - a.z, L = Math.hypot(dx, dz) || 1;
        const nx = -dz / L, nz = dx / L;
        if (i) v += run[i].distanceTo(run[i - 1]);
        pos.push(run[i].x + nx * w / 2, run[i].y, run[i].z + nz * w / 2, run[i].x - nx * w / 2, run[i].y, run[i].z - nz * w / 2);
        uv.push(0, v / 3.2, 1, v / 3.2);
        if (i) {
          const k = i * 2;
          idx.push(k - 2, k - 1, k, k - 1, k + 1, k);
        }
      }
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
      geo.setIndex(idx);
      const m = new THREE.Mesh(geo, mat);
      m.material.side = THREE.DoubleSide;
      P.root.add(m);
    };
    for (let i = 1; i < pts.length; i++) {
      if (Math.abs(pts[i].y - pts[i - 1].y) > 0.05) {
        flush();
        run = [pts[i]];
      } else run.push(pts[i]);
    }
    flush();
  }

  // --- the brown door's keyhole ---------------------------------------------------
  const kd = lv.feature('keyhole_door');
  if (kd) {
    const [kx, ky, kz] = kd.keyhole;
    P.keyhole = { f: kd };
    P.interactables.push({ id: 'keyhole', keyhole: kd, x: kx, z: kz - 0.12, y: ky, r: 1.35, prompt: 'look' });
  }

  // --- Marta's pack, her headlamp -------------------------------------------------
  const pk = lv.feature('pack');
  if (pk) {
    P.interactables.push({ id: 'marta_pack', pack: pk, x: pk.pos[0], z: pk.pos[1], y: (pk.y ?? 0) + 0.3, r: 2.0, prompt: 'search' });
    // the pack model carries a headlamp strapped to its rope; hers is the one
    // on the floor, still on, so that one comes off the pack
    const bp = P.items.find((x) => x.zoneProp && x.zoneProp.model === 'backpack');
    if (bp) {
      bp.obj.traverse((o) => {
        if (o.isMesh && o.material && /headlamp/.test(o.material.name || '')) o.visible = false;
      });
    }
  }
  const hf = lv.feature('headlamp');
  if (hf) {
    const g = new THREE.Group();
    const band = new THREE.Mesh(new THREE.TorusGeometry(0.085, 0.012, 6, 24), mats.dynamic(null, { rough: 0.9 }));
    band.material.uniforms.uColor.value.setRGB(0.04, 0.04, 0.045);
    band.rotation.x = Math.PI / 2;
    band.scale.set(1, 1.25, 1);
    band.position.y = 0.012;
    const body = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.04, 0.035), mats.dynamic(null, { rough: 0.5 }));
    body.material.uniforms.uColor.value.setRGB(0.12, 0.13, 0.12);
    body.position.set(0, 0.024, 0.1);
    const emit = new THREE.Color(0, 0, 0);
    const lens = new THREE.Mesh(new THREE.CircleGeometry(0.014, 16), mats.dynamic(null, { emissive: emit }));
    lens.material.uniforms.uColor.value.setRGB(0.3, 0.3, 0.3);
    lens.position.set(0, 0.026, 0.1185);
    g.add(band, body, lens);
    P.add(g, hf.pos[0], hf.pos[1], hf.y - 0.02, Math.atan2(hf.dir[0], hf.dir[1]));
    const L = (lv.layout.lights || []).find((l) => l.fixture === 'headlamp');
    const f = L && lv.lights.fixtures[L.id];
    if (f) P.fixtures.push({ f, emit, color: [9, 8.6, 7.8] });
    P.headlamp = { obj: g, f };
  }

  // --- the televisions: a screen that can come on by itself -----------------------
  P.tvs = {};
  for (const tf of lv.features('tv')) {
    const it = P.items.find((x) => x.zoneProp && x.zoneProp.model === 'tv_stand' && Math.hypot(x.x - tf.pos[0], x.z - tf.pos[1]) < 0.3);
    if (!it) continue;
    const cv = staticCanvas();
    drawStatic(cv, 0);
    const tex = new THREE.CanvasTexture(cv);
    tex.colorSpace = THREE.SRGBColorSpace;
    const emit = new THREE.Color(0, 0, 0);
    let screen = null;
    it.obj.traverse((o) => {
      if (o.isMesh && o.material && (o.material.name === 'dyn_screen' || o.material.name === 'screen' || /screen/.test(o.material.name))) screen = o;
    });
    if (screen) {
      const m = mats.dynamic(null, { emissive: emit, rough: 0.15 });
      m.uniforms.uColor.value.setRGB(0.04, 0.045, 0.05);
      m.uniforms.uEmMap.value = tex;
      m.uniforms.uHasEmMap.value = 1;
      m.uniforms.uEmFlipY.value = 1;
      screen.material = m;
    }
    const L = (lv.layout.lights || []).find((l) => l.circuit === 'tv_' + tf.id);
    P.tvs[tf.id] = { f: tf, it, tex, cv, emit, on: 0, t: 0, light: L ? lv.lights.fixtures[L.id] : null };
  }

  // --- the grandfather clock: its face, its pendulum -------------------------------
  const cf = lv.feature('grandfather_clock');
  if (cf) {
    const it = P.items.find((x) => x.zoneProp && x.zoneProp.model === 'grandfather_clock');
    if (it) {
      let pend = null, hands = false;
      it.obj.traverse((o) => {
        if (o.name === 'clock_pendulum') pend = o;
        if (o.isMesh && o.material && /clock_hands/.test(o.material.name || '')) hands = true;
      });
      // (a face without hands of its own gets a painted one)
      if (!hands) {
        it.obj.traverse((o) => {
          if (o.isMesh && o.material && /clock_face/.test(o.material.name || '')) {
            const m = mats.dynamic(null, { rough: 0.5 });
            m.uniforms.uMap.value = clockFaceTexture(4, 41);
            m.uniforms.uHasMap.value = 1;
            m.uniforms.uColor.value.setRGB(1, 1, 1);
            o.material = m;
          }
        });
      }
      P.clock = { it, pend, f: cf, a0: pend ? pend.rotation.z : 0 };
    }
  }

  // --- the portrait ------------------------------------------------------------------
  const pf = lv.feature('portrait');
  if (pf) {
    const it = P.items.find((x) => x.zoneProp && x.zoneProp.model === 'portrait');
    let done = false;
    if (it) {
      it.obj.traverse((o) => {
        if (o.isMesh && o.material && /portrait|canvas|painting/.test(o.material.name || '')) {
          // the model's own painting when it has one
          const u = o.material.uniforms;
          if ((u && u.uHasMap && u.uHasMap.value) || o.material.map) {
            done = true;
            return;
          }
          const m = mats.dynamic(null, { rough: 0.55 });
          m.uniforms.uMap.value = portraitTexture(29);
          m.uniforms.uHasMap.value = 1;
          m.uniforms.uColor.value.setRGB(1, 1, 1);
          o.material = m;
          done = true;
        }
      });
    }
    if (!done) {
      // no model: the canvas alone on the wall
      const [nx, nz] = pf.normal;
      const m = new THREE.Mesh(new THREE.PlaneGeometry(0.62, 0.78), mats.decal(portraitTexture(29), null, { normal: [nx, 0, nz], gloss: 0.2 }));
      P.add(m, pf.pos[0] + nx * 0.01, pf.pos[1] + nz * 0.01, pf.y, Math.atan2(nx, nz));
    }
  }

  // --- the split at the end of the service passage --------------------------------
  // yellow light beyond it: a lit wall a little way behind the slot (the
  // pits' vestibule is only swapped in when you go through)
  const pe = lv.feature('passage_end');
  if (pe) {
    const h = pe.h ?? 2.1;
    const tex = canvasTex(64, 256, (g, w, hh) => {
      const gr = g.createLinearGradient(0, 0, 0, hh);
      gr.addColorStop(0, '#5a4a20');
      gr.addColorStop(0.3, '#f6e3a0');
      gr.addColorStop(0.62, '#ffeeb0');
      gr.addColorStop(1, '#6e5a28');
      g.fillStyle = gr;
      g.fillRect(0, 0, w, hh);
      const gx = g.createLinearGradient(0, 0, w, 0);
      gx.addColorStop(0, 'rgba(0,0,0,0.6)');
      gx.addColorStop(0.5, 'rgba(0,0,0,0)');
      gx.addColorStop(1, 'rgba(0,0,0,0.6)');
      g.fillStyle = gx;
      g.fillRect(0, 0, w, hh);
    });
    const glow = new THREE.Mesh(new THREE.PlaneGeometry(1.3, h + 0.8), new THREE.MeshBasicMaterial({ map: tex, color: new THREE.Color(1.5, 1.3, 0.8) }));
    // facing back up the passage (-x), 0.3 m behind the end wall
    P.add(glow, pe.pos[0] + 0.3, pe.pos[1], pe.y + h / 2, -Math.PI / 2);
  }
  P.houseUpdate = (dt, t) => houseUpdate(P, dt, t);
}

/** per frame: the pendulum, the screens, the water's rings */
function houseUpdate(P, dt, t) {
  if (P.clock && P.clock.pend) P.clock.pend.rotation.z = P.clock.a0 + Math.sin(t * Math.PI) * 0.09;
  for (const id in P.tvs) {
    const tv = P.tvs[id];
    if (tv.on > 0) {
      tv.t += dt;
      if (tv.t > 0.06) {
        tv.t = 0;
        drawStatic(tv.cv, t);
        tv.tex.needsUpdate = true;
      }
      const k = tv.on * (0.85 + Math.random() * 0.3);
      tv.emit.setRGB(1.6 * k, 1.65 * k, 1.8 * k);
    } else tv.emit.setRGB(0, 0, 0);
  }
  if (P.water) {
    const w = P.water;
    w.stir = Math.max(0, w.stir - dt * 0.35);
    w.mat.uniforms.uStir.value = w.stir;
  }
}
