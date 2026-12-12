// Under the writing room (zone 'gallery'): the set dressing that is not baked.
// Glass in the courtyard windows, paler patches where frames hung, Marta's
// map drawn in marker on the wall of her bay, her notebook and the battery she
// left, the light switch and pull chains in the cellar, the cassette recorder
// on the storage shelf, the flame in the furnace's window, and a kitchen chair
// waiting out of sight in the yellow rooms (it gets thrown).
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { rng } from '../core/util.js';
import { canvasTex } from './props.js';
import { loadHandFont } from '../game/handwriting.js';

const yawOf = (nx, nz) => Math.atan2(nx, nz);
const gauss = (R) => (R() + R() + R() - 1.5) / 1.5;

/** the printed sticker on top of a camcorder battery pack */
function batteryLabelTexture() {
  return canvasTex(256, 128, (g, w, h) => {
    g.fillStyle = '#a2a5aa';
    g.fillRect(0, 0, w, h);
    // a dark band with the capacity, the way these packs were printed
    g.fillStyle = '#1d1f24';
    g.fillRect(0, 44, w, 40);
    g.fillStyle = '#d8402a';
    g.fillRect(0, 84, w, 6);
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    // each line shrunk to fit the sticker's width
    const line = (text, px, weight, color, y) => {
      g.font = `${weight} ${px}px sans-serif`;
      const k = Math.min(1, (w - 16) / g.measureText(text).width);
      g.font = `${weight} ${Math.floor(px * k)}px sans-serif`;
      g.fillStyle = color;
      g.fillText(text, w / 2, y);
    };
    line('RECHARGEABLE BATTERY PACK', 22, 'bold', '#202226', 23);
    line('Ni-Cd 7.2V 1800mAh', 32, 'bold', '#f2f2ee', 65);
    line('CHARGE BEFORE USE - DO NOT SHORT', 15, 'normal', '#303236', 108);
  });
}

/** a camcorder battery pack built here (the model library has none): a dark
 *  plastic brick 10 x 3.8 x 5.5 cm with rounded edges, a label on top and two
 *  contact strips on its +x end. The group is the root a pickup hides. */
export function batteryPack(P) {
  const mats = P.mats;
  const W = 0.1, H = 0.038, D = 0.055;
  const bat = new THREE.Group();
  const bodyGeo = new RoundedBoxGeometry(W, H, D, 2, 0.004);
  bodyGeo.translate(0, H / 2, 0);
  const bodyMat = mats.dynamic(null, { rough: 0.45 });
  bodyMat.uniforms.uColor.value.setRGB(0.045, 0.045, 0.05);
  bat.add(new THREE.Mesh(bodyGeo, bodyMat));
  // the label sits in the flat part of the top (inside the rounded edges)
  const labelMat = mats.dynamic(null, { rough: 0.55 });
  labelMat.uniforms.uColor.value.setRGB(1, 1, 1);
  labelMat.uniforms.uMap.value = batteryLabelTexture();
  labelMat.uniforms.uHasMap.value = 1;
  labelMat.polygonOffset = true;
  labelMat.polygonOffsetFactor = -2;
  labelMat.polygonOffsetUnits = -2;
  const label = new THREE.Mesh(new THREE.PlaneGeometry(0.072, 0.036), labelMat);
  label.rotation.x = -Math.PI / 2;
  label.position.y = H + 0.0004;
  bat.add(label);
  // the contacts: two nickel strips standing out of the end face
  const metal = mats.dynamic(null, { rough: 0.3, metal: 0.8 });
  metal.uniforms.uColor.value.setRGB(0.6, 0.58, 0.52);
  const stripGeo = new THREE.BoxGeometry(0.0015, 0.009, 0.004);
  for (const z of [-0.01, 0.01]) {
    const s = new THREE.Mesh(stripGeo, metal);
    s.position.set(W / 2 + 0.0004, H * 0.4, z);
    bat.add(s);
  }
  return bat;
}

/** finger smears and dust on old glass (white on transparent) */
export function glassTexture(seed) {
  return canvasTex(256, 256, (g, w, h) => {
    const R = rng(seed);
    g.clearRect(0, 0, w, h);
    for (let i = 0; i < 26; i++) {
      const x = R() * w, y = h * (0.25 + R() * 0.7), r = 8 + R() * 26;
      const gr = g.createRadialGradient(x, y, 0, x, y, r);
      gr.addColorStop(0, `rgba(255,255,255,${0.10 + R() * 0.12})`);
      gr.addColorStop(1, 'rgba(255,255,255,0)');
      g.fillStyle = gr;
      g.beginPath();
      g.ellipse(x, y, r, r * (0.4 + R() * 0.5), R() * 3, 0, Math.PI * 2);
      g.fill();
    }
    // dust settled in the bottom corners
    const gd = g.createLinearGradient(0, h, 0, h * 0.82);
    gd.addColorStop(0, 'rgba(255,250,240,0.28)');
    gd.addColorStop(1, 'rgba(255,250,240,0)');
    g.fillStyle = gd;
    g.fillRect(0, h * 0.82, w, h * 0.18);
  });
}

/** where a frame hung for years: the paint under it stayed cleaner, a grey
 *  line of dust along the top, the nail hole (and sometimes the hook) */
function frameMarkTexture(seed, wm, hm) {
  const ppm = 160;
  const W = Math.round(wm * ppm) + 32, H = Math.round(hm * ppm) + 32;
  return canvasTex(W, H, (g, w, h) => {
    const R = rng(seed);
    g.clearRect(0, 0, w, h);
    const x0 = 16, y0 = 16, x1 = w - 16, y1 = h - 16;
    g.fillStyle = 'rgba(255,255,252,0.42)';
    g.fillRect(x0, y0, x1 - x0, y1 - y0);
    // a soft halo where the edge of the frame let a little grime in
    g.strokeStyle = 'rgba(150,146,136,0.16)';
    g.lineWidth = 5;
    g.strokeRect(x0 + 1, y0 + 1, x1 - x0 - 2, y1 - y0 - 2);
    g.strokeStyle = 'rgba(110,106,98,0.28)';
    g.lineWidth = 2;
    g.beginPath();
    g.moveTo(x0, y0 + 1);
    g.lineTo(x1, y0 + 1);
    g.stroke();
    // the nail, a hole or two
    const nx = w / 2 + gauss(R) * 6, ny = y0 + 10 + R() * 8;
    g.fillStyle = 'rgba(40,36,30,0.85)';
    g.beginPath();
    g.arc(nx, ny, 2.2, 0, Math.PI * 2);
    g.fill();
    if (R() < 0.5) {
      g.beginPath();
      g.arc(nx + 14 + R() * 10, ny + 4, 1.8, 0, Math.PI * 2);
      g.fill();
    }
    if (R() < 0.4) {
      // a brass hook still in the wall
      g.fillStyle = 'rgba(150,120,60,0.95)';
      g.fillRect(nx - 3, ny - 2, 6, 9);
      g.fillStyle = 'rgba(80,60,30,0.9)';
      g.fillRect(nx - 3, ny + 6, 6, 2);
    }
  });
}

/** panes of old glass in every 'glass' feature (a, b along the wall, y0..y1) */
export function addGlass(P, lv, opts = {}) {
  const glassMat = new THREE.MeshBasicMaterial({
    color: new THREE.Color(...(opts.color || [0.55, 0.6, 0.62])),
    map: glassTexture(opts.seed || 17),
    transparent: true,
    opacity: opts.opacity ?? 0.16,
    depthWrite: false,
    side: THREE.DoubleSide,
  });
  for (const f of lv.features('glass')) {
    const [ax, az] = f.a, [bx, bz] = f.b;
    const len = Math.hypot(bx - ax, bz - az);
    const m = new THREE.Mesh(new THREE.PlaneGeometry(len, f.y1 - f.y0), glassMat);
    // the pane faces across the wall (normal perpendicular to a->b)
    P.add(m, (ax + bx) / 2, (az + bz) / 2, (f.y0 + f.y1) / 2, yawOf(bz - az, -(bx - ax)));
  }
  return glassMat;
}

export const INK = [26, 28, 40];
/** text written with a fat marker, glyph by glyph */
export function marker(g, R, text, x, y, size, opts = {}) {
  const fam = opts.family || 'Caveat';
  const col = opts.color || INK;
  let cx = x;
  const slope = gauss(R) * 0.02 + (opts.rise || 0);
  const x0 = x;
  for (const ch of text) {
    const k = 1 + gauss(R) * 0.1;
    g.font = `${opts.weight || 600} ${Math.round(size * k)}px "${fam}", "Long Cang", cursive`;
    const w = g.measureText(ch).width;
    g.save();
    g.translate(cx, y + slope * (cx - x0) + gauss(R) * size * 0.06);
    g.rotate(gauss(R) * 0.08);
    const a = 0.82 + R() * 0.14;
    g.fillStyle = g.strokeStyle = `rgba(${col[0]},${col[1]},${col[2]},${a})`;
    g.lineWidth = size * 0.04;
    g.lineJoin = 'round';
    g.fillText(ch, 0, 0);
    g.strokeText(ch, 0, 0);
    g.restore();
    cx += w * (1 + gauss(R) * 0.05) + size * 0.03;
  }
  if (opts.under) {
    for (let k = 0; k < opts.under; k++) {
      line(g, R, [[x - 4, y + size * 0.18 + k * size * 0.14], [cx + 2, y + size * 0.2 + k * size * 0.14 + slope * (cx - x0)]],
        size * 0.06, col);
    }
  }
  return cx;
}

export function line(g, R, pts, width, col = INK) {
  g.strokeStyle = `rgba(${col[0]},${col[1]},${col[2]},0.88)`;
  g.lineWidth = width;
  g.lineCap = 'round';
  g.lineJoin = 'round';
  g.beginPath();
  pts.forEach(([x, y], i) => {
    const jx = gauss(R) * 1.6, jy = gauss(R) * 1.6;
    i ? g.lineTo(x + jx, y + jy) : g.moveTo(x + jx, y + jy);
  });
  g.stroke();
}

/** a wobbly freehand rectangle (corners overshoot) */
export function box(g, R, x0, y0, x1, y1, width) {
  const o = () => gauss(R) * 5;
  line(g, R, [[x0 - 6 + o(), y0 + o()], [x1 + 8 + o(), y0 + o()]], width);
  line(g, R, [[x1 + o(), y0 - 6 + o()], [x1 + o(), y1 + 8 + o()]], width);
  line(g, R, [[x1 + 6 + o(), y1 + o()], [x0 - 8 + o(), y1 + o()]], width);
  line(g, R, [[x0 + o(), y1 + 6 + o()], [x0 + o(), y0 - 8 + o()]], width);
}

/** Marta's map of this floor, in marker on the white wall of her bay: the
 *  halls round the yard, the stair down to the cellar, where she is, the
 *  fire exit and what she thinks of it */
function galleryMapTexture(L, lang) {
  const fam = lang === 'zh' ? 'Long Cang' : 'Caveat';
  return canvasTex(1100, 750, (g, w, h) => {
    const R = rng(4471);
    g.clearRect(0, 0, w, h);
    g.textBaseline = 'alphabetic';
    // the halls: an outer box with the yard inside
    box(g, R, 210, 110, 900, 640, 7);
    box(g, R, 400, 250, 720, 500, 6);
    // hatch the yard lightly (no way in)
    for (let i = 0; i < 11; i++) line(g, R, [[410 + i * 28, 490], [450 + i * 28, 440]], 3);
    marker(g, R, L.yard, 470, 330, 58, { family: fam });
    marker(g, R, L.noway, 455, 400, 40, { family: fam });
    // the bays on the west side, the vestibule and the stair down
    box(g, R, 120, 280, 210, 380, 5);
    box(g, R, 120, 420, 210, 520, 5);
    line(g, R, [[210, 190], [120, 190], [120, 250]], 5);
    line(g, R, [[110, 214], [40, 214]], 5);
    line(g, R, [[40, 214], [58, 200], [58, 228], [40, 214]], 4);
    marker(g, R, L.cellar, 22, 280, 40, { family: fam });
    marker(g, R, '(' + L.hole + ')', 30, 326, 32, { family: fam });
    // her camp
    line(g, R, [[140, 300], [186, 356]], 6);
    line(g, R, [[186, 300], [140, 356]], 6);
    marker(g, R, L.me, 132, 410, 40, { family: fam });
    // the fire exit, bottom right, a door in the south wall
    line(g, R, [[760, 640], [760, 690], [810, 690], [810, 640]], 6);
    marker(g, R, L.exit, 560, 730, 50, { family: fam });
    marker(g, R, L.up, 830, 700, 34, { family: fam });
    // and the arrow at it, with what she thinks
    line(g, R, [[930, 520], [800, 610]], 6);
    line(g, R, [[800, 610], [828, 586], [818, 612], [800, 610]], 5);
    marker(g, R, L.dont, 930, 510, 66, { family: fam, under: 2 });
  });
}

/** the split in the yellow wall: a hole somebody kicked and tore wider.
 *  Snapped plasterboard round the edge (grey-white core, a brown paper
 *  face), the wallpaper torn back in strips, a few tags hanging into the gap.
 *  Drawn over the clean opening (a plane w x h, hole in the middle). */
function splitTexture(seed, w, h, hole) {
  const ppm = 260;
  const W = Math.round(w * ppm), H = Math.round(h * ppm);
  return canvasTex(W, H, (g) => {
    const R = rng(seed);
    g.clearRect(0, 0, W, H);
    const cx = W / 2, hw = (hole / 2) * ppm;
    // the outline of the hole (jagged, a bit wider low down where it was kicked)
    const N = 46;
    const left = [], right = [];
    for (let i = 0; i <= N; i++) {
      const y = (i / N) * H;
      const v = i / N; // 0 top .. 1 floor
      const flare = 0.06 * ppm * Math.max(0, v - 0.55) / 0.45;
      const jag = () => (R() - 0.5) * 0.05 * ppm + (R() < 0.15 ? -(R() * 0.05 * ppm) : 0);
      left.push([cx - hw - flare + jag() * 0.6 - 0.012 * ppm, y]);
      right.push([cx + hw + flare + jag() * 0.6 + 0.012 * ppm, y]);
    }
    // torn wallpaper: a ragged band beyond the broken board, curling, lighter
    // on its torn edge (the backing), with a shadow under the lip
    const band = (pts, dir) => {
      g.beginPath();
      pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y)));
      for (let i = pts.length - 1; i >= 0; i--) {
        const [x, y] = pts[i];
        g.lineTo(x + dir * (0.035 + R() * 0.05) * ppm, y);
      }
      g.closePath();
      g.fillStyle = 'rgba(224,214,188,0.95)'; // the paper's backing
      g.fill();
      g.strokeStyle = 'rgba(70,58,30,0.35)';
      g.lineWidth = 2;
      g.stroke();
    };
    band(left.map(([x, y]) => [x - 0.03 * ppm, y]), -1);
    band(right.map(([x, y]) => [x + 0.03 * ppm, y]), 1);
    // the broken plasterboard: its gypsum core showing at the edge
    const core = (pts, dir) => {
      g.beginPath();
      pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y)));
      for (let i = pts.length - 1; i >= 0; i--) {
        const [x, y] = pts[i];
        g.lineTo(x - dir * (0.03 + R() * 0.012) * ppm, y);
      }
      g.closePath();
      g.fillStyle = 'rgba(206,204,196,1)';
      g.fill();
      // crumbs and grain in the gypsum
      for (let k = 0; k < 90; k++) {
        const [x, y] = pts[Math.floor(R() * pts.length)];
        g.fillStyle = `rgba(${150 + R() * 60},${148 + R() * 60},${140 + R() * 60},0.8)`;
        g.fillRect(x - dir * R() * 0.03 * ppm, y + (R() - 0.5) * 8, 2 + R() * 3, 2 + R() * 3);
      }
    };
    core(left.map(([x, y]) => [x - 0.03 * ppm, y]), -1);
    core(right.map(([x, y]) => [x + 0.03 * ppm, y]), 1);
    // where it snapped across the top
    g.beginPath();
    g.moveTo(cx - hw - 0.05 * ppm, 0);
    for (let i = 0; i <= 14; i++) {
      const x = cx - hw - 0.05 * ppm + (i / 14) * (2 * hw + 0.1 * ppm);
      g.lineTo(x, (0.015 + R() * 0.05) * ppm);
    }
    g.lineTo(cx + hw + 0.05 * ppm, 0);
    g.closePath();
    g.fillStyle = 'rgba(206,204,196,1)';
    g.fill();
    // strips of paper hanging into the gap
    for (let k = 0; k < 5; k++) {
      const onLeft = R() < 0.5;
      const pts = onLeft ? left : right;
      const i = 3 + Math.floor(R() * (N - 10));
      const [x, y] = pts[i];
      const len = (0.08 + R() * 0.18) * ppm, wid = (0.02 + R() * 0.03) * ppm;
      g.save();
      g.translate(x + (onLeft ? -6 : 6), y);
      g.rotate((onLeft ? -1 : 1) * (0.15 + R() * 0.5));
      g.fillStyle = 'rgba(196,184,104,0.97)'; // the yellow print side
      g.fillRect(onLeft ? 0 : -wid, 0, wid, len);
      g.fillStyle = 'rgba(120,104,50,0.5)';
      g.fillRect(onLeft ? 0 : -wid, len - 3, wid, 3);
      g.restore();
    }
    // grime and scuffs round the lower edge (shoulders and boots)
    for (let k = 0; k < 60; k++) {
      const x = cx + (R() < 0.5 ? -1 : 1) * (hw + 0.04 * ppm + R() * 0.12 * ppm);
      const y = H * (0.35 + R() * 0.6);
      g.fillStyle = `rgba(60,50,30,${0.05 + R() * 0.08})`;
      g.beginPath();
      g.ellipse(x, y, 4 + R() * 12, 2 + R() * 6, R() * 3, 0, Math.PI * 2);
      g.fill();
    }
  });
}

export async function buildGalleryProps(P) {
  const lv = P.level;
  const mats = P.mats;
  await Promise.all([loadHandFont('Caveat'), loadHandFont('Long Cang')]);
  const wallDecal = (tex, w, h, f, y, opts = {}) => {
    const [nx, nz] = f.normal;
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mats.decal(tex, null, { normal: [nx, 0, nz], gloss: 0, ...opts }));
    P.add(m, f.pos[0] + nx * 0.004, f.pos[1] + nz * 0.004, y, yawOf(nx, nz));
    return m;
  };

  // --- glass in the courtyard windows -----------------------------------------
  addGlass(P, lv);

  // --- where the frames were --------------------------------------------------
  for (const f of lv.features('frame_mark')) wallDecal(frameMarkTexture(f.seed, f.w, f.h), f.w + 0.2, f.h + 0.2, f, f.y);

  // --- Marta's camp: her notebook, the battery, her map on the wall ------------
  const ln = lv.feature('log_note');
  if (ln) {
    const sheet = P.addNote('marta_log', ln.pos[0], ln.pos[1], ln.y ?? 0.6, ln.yaw ?? 0);
    P.interactables.push({ id: 'marta_log', note: 'marta_log', x: ln.pos[0], z: ln.pos[1], y: ln.y ?? 0.6, r: 1.9, prompt: 'read', sheet });
  }
  const bf = lv.feature('battery');
  if (bf) {
    const bat = batteryPack(P);
    P.add(bat, bf.pos[0], bf.pos[1], bf.y ?? 0, 0.9);
    P.interactables.push({ id: 'battery', x: bf.pos[0], z: bf.pos[1], y: (bf.y ?? 0) + 0.05, r: 1.7, prompt: 'take', obj: bat });
  }
  const mf = lv.feature('wall_map');
  if (mf) {
    P.writeGalleryMap = (labels, lang) => {
      if (P.galleryMapMesh) {
        P.root.remove(P.galleryMapMesh);
        P.galleryMapMesh.material.uniforms.uMap.value.dispose();
        P.items = P.items.filter((it) => it.obj !== P.galleryMapMesh);
      }
      P.galleryMapMesh = wallDecal(galleryMapTexture(labels, lang), mf.w, mf.h, mf, mf.y);
    };
  }

  // --- the cellar: the switch, the pull chains, the recorder ------------------
  P.switches = [];
  for (const f of lv.features('switch')) {
    const [nx, nz] = f.normal;
    const obj = P.make('light_switch', [0.07, 0.115, 0.01, 0xd8d0b8]);
    const y = P.models.light_switch ? f.y : f.y - 0.0575;
    const it = P.add(obj, f.pos[0] + nx * 0.002, f.pos[1] + nz * 0.002, y, yawOf(nx, nz));
    const toggle = obj.getObjectByName('switch_toggle');
    const rec = { f, obj, toggle, on: false, it };
    P.switches.push(rec);
    P.interactables.push({ id: 'switch_' + f.id, sw: rec, circuit: f.circuit, x: f.pos[0] + nx * 0.25, z: f.pos[1] + nz * 0.25, y: f.y, r: 1.3, prompt: 'flip' });
  }
  for (const f of lv.features('pull')) {
    P.interactables.push({ id: 'pull_' + f.id, pull: f, circuit: f.circuit, x: f.pos[0], z: f.pos[1], y: f.y, r: 1.25, prompt: 'pull' });
  }
  const rf = lv.feature('recorder');
  if (rf) {
    const obj = P.make('recorder', [0.24, 0.06, 0.14, 0x262628]);
    P.add(obj, rf.pos[0], rf.pos[1], rf.y ?? 0, rf.yaw ?? 0);
    P.recorder = { obj, f: rf };
    P.interactables.push({ id: 'recorder', recorder: true, x: rf.pos[0], z: rf.pos[1], y: (rf.y ?? 0) + 0.04, r: 1.5, prompt: 'play' });
  }
  // the flame behind the furnace's sight glass
  P.flames = [];
  for (const it of P.items) {
    if (!it.zoneProp || it.zoneProp.model !== 'furnace') continue;
    it.obj.traverse((o) => {
      if (!o.isMesh || !o.material || !o.material.name) return;
      if (o.material.name.startsWith('dyn_flame') || o.material.name === 'flame') {
        const em = new THREE.Color(0, 0, 0);
        o.material = mats.dynamic(null, { emissive: em });
        o.material.uniforms.uColor.value.set(0x000000);
        P.flames.push(em);
      }
    });
  }

  // --- the split at the far end of the yellow rooms ----------------------------
  const gp = lv.feature('gap');
  if (gp) {
    // (from the top of the wall's baseboard up: the torn paper and board
    // stop where the skirting is nailed on, they are not drawn over it)
    const base = 0.14;
    const hole = 0.6, w = hole + 0.5, h = (gp.h ?? 2.1) - base;
    const [nx, nz] = gp.normal;
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mats.decal(splitTexture(91, w, h, hole), null, { normal: [nx, 0, nz], gloss: 0.1 }));
    m.material.side = THREE.DoubleSide;
    // (on the wall's room-side face: gp.pos is its centre line)
    const off = (gp.half ?? 0.1) + 0.006;
    P.add(m, gp.pos[0] + nx * off, gp.pos[1] + nz * off, gp.y + base + h / 2, yawOf(nx, nz));
  }

  // --- the chair that gets thrown (kept out of sight until then) --------------
  const ct = lv.feature('chair_throw');
  if (ct) {
    const chair = P.make('kitchen_chair', [0.45, 0.85, 0.5, 0x6a4020]);
    chair.visible = false;
    P.thrownChair = P.add(chair, ct.door[0], ct.door[1], lv.layout.meta && lv.layout.meta.levels ? lv.layout.meta.levels.yellow : 3, 0);
  }
}
