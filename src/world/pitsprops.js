// The pits and the offices (zone 'pits'): the set dressing that is not baked.
// The expedition's glow sticks across the dark hall, their tape numbers by the
// pits, Marta's red rope over the edge of pit 12 and down the chute to the
// suitcase, the green light at the cracks of the far door, the phones, her
// map on the whiteboard, the office windows' glass, the street lamps' heads,
// the open front door across the street, the bulb on its long flex in the
// room that went wrong.
import * as THREE from 'three';
import { rng } from '../core/util.js';
import { canvasTex, faceYaw } from './props.js';
import { addGlass, marker, line, box } from './galleryprops.js';

const gauss = (R) => (R() + R() + R() - 1.5) / 1.5;
const RED = [0.55, 0.04, 0.03];

/** a length of rope through 3D points (slack between them) */
function ropeMesh(mats, pts, r = 0.006, seed = 1) {
  const R = rng(seed);
  const v = pts.map((p) => new THREE.Vector3(p[0], p[1], p[2]));
  const c = new THREE.Vector3();
  v.forEach((p) => c.add(p));
  c.multiplyScalar(1 / v.length);
  const curve = new THREE.CatmullRomCurve3(v.map((p) => p.clone().sub(c)));
  const n = Math.max(8, Math.round(curve.getLength() * 8));
  const dense = curve.getSpacedPoints(n).map((p, i) => {
    const w = Math.sin(i * 0.41 + R() * 0.3) * 0.006;
    return new THREE.Vector3(p.x + w, p.y, p.z - w);
  });
  const geo = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(dense), dense.length * 2, r, 6, false);
  const mat = mats.dynamic(null, { rough: 0.85 });
  mat.uniforms.uColor.value.setRGB(...RED);
  const m = new THREE.Mesh(geo, mat);
  return { mesh: m, centre: c };
}

/** a strip of grey duct tape with a number on it in black marker */
function tapeTexture(n, seed) {
  return canvasTex(256, 64, (g, w, h) => {
    const R = rng(seed);
    g.clearRect(0, 0, w, h);
    // torn ends
    g.fillStyle = 'rgba(150,150,146,0.96)';
    g.beginPath();
    g.moveTo(10, 6);
    for (let y = 6; y <= h - 6; y += 6) g.lineTo(10 + gauss(R) * 4, y);
    g.lineTo(w - 12, h - 6);
    for (let y = h - 6; y >= 6; y -= 6) g.lineTo(w - 12 + gauss(R) * 4, y);
    g.closePath();
    g.fill();
    // the weave and dirt
    for (let i = 0; i < 160; i++) {
      g.fillStyle = `rgba(${R() < 0.5 ? '90,90,86' : '200,200,196'},${0.05 + R() * 0.08})`;
      g.fillRect(12 + R() * (w - 24), 6 + R() * (h - 12), 2 + R() * 8, 1);
    }
    g.textBaseline = 'middle';
    marker(g, R, String(n), w * 0.5 - (String(n).length > 1 ? 30 : 15), h * 0.55, 44, { family: 'Caveat', weight: 700 });
  });
}

/** Marta's third map, in marker on the office whiteboard: the hall of pillars
 *  with her sticks, the pits and where the planks go, the chute down here,
 *  the offices, the street and the house across it */
function boardTexture(L, lang) {
  const fam = lang === 'zh' ? 'Long Cang' : 'Caveat';
  const BLUE = [24, 46, 120], RED_I = [150, 26, 24];
  return canvasTex(1440, 960, (g, w, h) => {
    const R = rng(5303);
    // the board itself: off-white with the ghosts of old wiped writing
    g.fillStyle = '#eeeeea';
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 40; i++) {
      g.strokeStyle = `rgba(120,124,140,${0.025 + R() * 0.04})`;
      g.lineWidth = 6 + R() * 14;
      g.beginPath();
      const x = R() * w, y = R() * h;
      g.moveTo(x, y);
      g.bezierCurveTo(x + gauss(R) * 120, y + gauss(R) * 60, x + gauss(R) * 160, y + gauss(R) * 80, x + gauss(R) * 220, y + gauss(R) * 40);
      g.stroke();
    }
    g.textBaseline = 'alphabetic';
    // upstairs: the pillar hall (dots), her sticks (a dashed line), the boards
    box(g, R, 70, 90, 560, 420, 7);
    for (let i = 0; i < 6; i++) for (let j = 0; j < 4; j++) {
      g.fillStyle = 'rgba(26,28,40,0.8)';
      g.fillRect(130 + i * 75 + gauss(R) * 4, 150 + j * 70 + gauss(R) * 4, 12, 12);
    }
    const sticks = [[90, 140], [170, 175], [250, 215], [330, 250], [410, 290], [490, 320], [550, 330]];
    for (let k = 0; k + 1 < sticks.length; k++) line(g, R, [sticks[k], [(sticks[k][0] + sticks[k + 1][0]) / 2, (sticks[k][1] + sticks[k + 1][1]) / 2]], 6, [40, 120, 50]);
    marker(g, R, L.sticks, 120, 470, 44, { family: fam, color: [40, 120, 50] });
    marker(g, R, L.hall, 220, 80, 48, { family: fam });
    // the pits: a grid of small squares, the plank route, the one that broke
    box(g, R, 560, 160, 900, 460, 7);
    for (let i = 0; i < 6; i++) for (let j = 0; j < 7; j++) {
      g.fillStyle = 'rgba(26,28,40,0.85)';
      g.fillRect(590 + i * 50 + gauss(R) * 2, 180 + j * 38 + gauss(R) * 2, 34, 26);
    }
    line(g, R, [[560, 330], [640, 330], [640, 260], [740, 260], [740, 330], [880, 330]], 8, BLUE);
    marker(g, R, '9', 770, 318, 46, { family: fam, color: RED_I, weight: 700 });
    line(g, R, [[760, 290], [800, 340]], 5, RED_I);
    line(g, R, [[800, 290], [760, 340]], 5, RED_I);
    marker(g, R, L.pits, 640, 150, 48, { family: fam });
    marker(g, R, L.door, 914, 348, 40, { family: fam, color: [40, 120, 50] });
    // the chute: a long arrow down the board
    line(g, R, [[760, 470], [780, 560], [820, 620]], 7);
    line(g, R, [[820, 620], [790, 612], [812, 590], [820, 620]], 5);
    marker(g, R, L.chute, 830, 560, 42, { family: fam });
    // down here: the offices, the window, the street, the house
    box(g, R, 360, 640, 1000, 820, 7);
    marker(g, R, L.offices, 400, 700, 46, { family: fam });
    marker(g, R, L.you, 900, 690, 40, { family: fam, color: RED_I });
    line(g, R, [[360, 830], [1000, 830]], 4);
    line(g, R, [[360, 900], [1000, 900]], 4);
    marker(g, R, L.street, 1020, 880, 44, { family: fam });
    box(g, R, 600, 905, 700, 950, 5);
    marker(g, R, L.house, 1040, 950, 52, { family: fam, color: RED_I, under: 2 });
    line(g, R, [[1030, 930], [710, 930]], 5, RED_I);
    // and in the corner, smaller, later
    marker(g, R, L.rope, 1070, 196, 38, { family: fam, color: BLUE });
    marker(g, R, L.rope2, 1070, 246, 38, { family: fam, color: BLUE });
  });
}

/** the zone's props: called from Props.build() */
export function buildPitsProps(P) {
  const lv = P.level, mats = P.mats;
  const R = rng(5303);

  // --- the glow sticks: one per 'glow' light, lying on the carpet ---------------
  P.sticks = [];
  for (const L of lv.layout.lights || []) {
    if (L.kind !== 'glow') continue;
    const f = lv.lights.fixtures[L.id];
    const emit = new THREE.Color(0, 0, 0);
    const m = mats.dynamic(null, { emissive: emit, rough: 0.3 });
    m.uniforms.uColor.value.setRGB(0.2, 0.55, 0.22);
    const g = new THREE.Group();
    const body = new THREE.Mesh(new THREE.CylinderGeometry(0.0075, 0.0075, 0.15, 8), m);
    body.rotation.z = Math.PI / 2;
    body.position.y = 0.008;
    const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.014, 8), mats.dynamic(null));
    cap.material.uniforms.uColor.value.setRGB(0.1, 0.1, 0.1);
    cap.rotation.z = Math.PI / 2;
    cap.position.set(0.081, 0.008, 0);
    g.add(body, cap);
    P.add(g, L.pos[0], L.pos[2], 0, R() * Math.PI * 2);
    // (their light is green and steady; older ones are dimmer)
    const b = L.power / 1.6;
    if (f) P.fixtures.push({ f, emit, color: [0.5 * b, 2.6 * b, 0.6 * b] });
    P.sticks.push({ x: L.pos[0], z: L.pos[2], b });
  }
  // the glove and the battery somebody dropped at the end of the short trail
  const df = lv.feature('dropped');
  if (df) {
    const gl = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.025, 0.2), mats.dynamic(null, { rough: 0.95 }));
    gl.material.uniforms.uColor.value.setRGB(0.18, 0.16, 0.13);
    gl.position.y = 0.0125;
    const gi = P.add(new THREE.Group().add(gl), df.glove[0], df.glove[1], 0, 0.7);
    const bat = P.make('case', [0.16, 0.06, 0.1, 0x222222]);
    bat.scale.setScalar(P.models.case ? 0.3 : 1);
    P.add(bat, df.battery[0], df.battery[1], 0, 2.1);
    P.interactables.push({ id: 'battery', x: df.battery[0], z: df.battery[1], y: 0.05, r: 1.7, prompt: 'take', obj: bat });
    P.glove = gi;
  }

  // --- tape numbers by the pits --------------------------------------------------
  const tf = lv.feature('pit_tape');
  if (tf) {
    for (const [x, z, n, rot] of tf.list) {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(0.22, 0.055), mats.decal(tapeTexture(n, 300 + n), new THREE.Color(1, 1, 1), { gloss: 0.4 }));
      m.rotation.x = -Math.PI / 2;
      m.rotation.z = Math.PI / 2 + rot * 0.3;
      P.add(m, x, z, 0.004, 0);
    }
  }

  // --- the walkway: pit 9's two boards --------------------------------------------
  const sf = lv.feature('snap_plank');
  if (sf) {
    const near = (x) => x.zoneProp && Math.hypot(x.x - sf.pos[0], x.z - sf.pos[1]) < 0.4;
    const snapIt = P.items.find((x) => near(x) && x.zoneProp.model === 'plank_snap');
    const other = P.items.find((x) => near(x) && x.zoneProp.model === 'plank');
    let a = null, b = null;
    if (snapIt) snapIt.obj.traverse((o) => {
      if (o.name === 'plank_a') a = o;
      if (o.name === 'plank_b') b = o;
    });
    P.snap = { f: sf, snapIt, other, a, b, t: -1 };
  }

  // --- Marta's rope over the edge of pit 12 ------------------------------------------
  const rf = lv.feature('marta_rope');
  if (rf) {
    const { mesh, centre } = ropeMesh(mats, rf.points, 0.006, 7);
    P.add(mesh, centre.x, centre.z, centre.y, 0);
  }

  // --- the suitcase at the chute's foot and the rope up into the dark -------------------
  const sc = lv.feature('suitcase');
  if (sc) {
    const it = P.items.find((x) => x.zoneProp && x.zoneProp.model === 'suitcase');
    // the rope leaves the knot at the handle (the model says where)
    let top = null;
    if (it) {
      it.obj.updateMatrixWorld(true);
      it.obj.traverse((o) => {
        if (o.name === 'rope_end') top = new THREE.Vector3().setFromMatrixPosition(o.matrixWorld);
      });
    }
    const pts = sc.rope.map((p) => p.slice());
    if (top) pts.push([top.x, top.y, top.z]);
    else pts.push([sc.pos[0], sc.y + 0.5, sc.pos[1]]);
    const { mesh, centre } = ropeMesh(mats, pts, 0.006, 11);   // (12 mm, as the suitcase's knotted end)
    P.add(mesh, centre.x, centre.z, centre.y, 0);
    P.interactables.push({ id: 'suitcase', suitcase: sc, x: sc.pos[0], z: sc.pos[1], y: sc.y + 0.35, r: 1.7, prompt: 'open' });
    const ch = lv.feature('chute');
    P.interactables.push({ id: 'chute_rope', rope: true, x: ch.mouth[0] - 0.25, z: ch.mouth[2], y: sc.y + 0.95, r: 1.8, prompt: 'grab' });
    P.suitcase = it;
  }

  // --- the green door: light at its cracks ----------------------------------------------
  const gf = lv.feature('green_door');
  if (gf) {
    const it = P.items.find((x) => x.zoneProp && x.zoneProp.model === 'interior_door' && Math.hypot(x.x - gf.pos[0], x.z - gf.pos[1]) < 0.6);
    let leaf = null;
    if (it) it.obj.traverse((o) => {
      if (o.name === 'door_leaf') leaf = o;
    });
    const emit = new THREE.Color(0, 0, 0);
    const m = mats.dynamic(null, { emissive: emit });
    m.uniforms.uColor.value.setRGB(0, 0, 0);
    const g = new THREE.Group();
    const w = gf.z[1] - gf.z[0];
    // under the door, up the latch side, along the top (as seen from the pits)
    const s1 = new THREE.Mesh(new THREE.PlaneGeometry(w - 0.04, 0.012), m);
    s1.position.set(0, 0.008, 0);
    const s2 = new THREE.Mesh(new THREE.PlaneGeometry(0.008, 1.96), m);
    s2.position.set(-w / 2 + 0.03, 1.0, 0);
    const s3 = new THREE.Mesh(new THREE.PlaneGeometry(w - 0.06, 0.006), m);
    s3.position.set(0, 2.0, 0);
    g.add(s1, s2, s3);
    P.add(g, gf.x - 0.115, (gf.z[0] + gf.z[1]) / 2, 0, faceYaw(gf.normal[0], gf.normal[1]));
    const L = (lv.layout.lights || []).find((l) => l.circuit === 'green');
    const f = L && lv.lights.fixtures[L.id];
    if (f) P.fixtures.push({ f, emit, color: [0.6, 3.2, 0.8] });
    else emit.setRGB(0.6, 3.2, 0.8);
    P.greenDoor = { f: gf, it, leaf, crack: g, open: 0, opening: false };
    P.interactables.push({ id: 'green_door', door: true, x: gf.x - 0.4, z: (gf.z[0] + gf.z[1]) / 2, y: 1.0, r: 1.6, prompt: 'open', disabled: true });
  }

  // --- the vent at the far end of the room that went wrong --------------------------------
  const vf = lv.feature('vent');
  if (vf) {
    const hole = new THREE.Mesh(new THREE.PlaneGeometry(vf.z[1] - vf.z[0], vf.h), mats.dynamic(null));
    hole.material.uniforms.uColor.value.setRGB(0.01, 0.01, 0.01);
    P.add(hole, vf.x - 0.08, vf.pos[1], vf.h / 2, -Math.PI / 2);
    P.interactables.push({ id: 'vent', vent: vf, x: vf.x - 0.3, z: vf.pos[1], y: 0.3, r: 1.6, prompt: 'crawl' });
  }

  // --- the whiteboard (written when the language is known) ---------------------------------
  const wb = lv.feature('whiteboard');
  if (wb) {
    const it = P.items.find((x) => x.zoneProp && x.zoneProp.model === 'whiteboard');
    let board = null;
    if (it) it.obj.traverse((o) => {
      if (o.isMesh && o.material && /board/.test(o.material.name || '')) board = o;
    });
    P.writeBoardMap = (L, lang) => {
      const tex = boardTexture(L, lang);
      if (board) {
        const m = mats.dynamic(null, { rough: 0.25 });
        m.uniforms.uMap.value = tex;
        m.uniforms.uHasMap.value = 1;
        m.uniforms.uColor.value.setRGB(1, 1, 1);
        board.material = m;
      } else {
        // no model: the drawing straight on the wall
        if (P.boardDecal) P.root.remove(P.boardDecal.obj);
        const [nx, nz] = wb.normal;
        const mesh = new THREE.Mesh(new THREE.PlaneGeometry(wb.w, wb.h), mats.decal(tex, null, { normal: [nx, 0, nz], gloss: 0.4 }));
        P.boardDecal = P.add(mesh, wb.pos[0] + nx * 0.01, wb.pos[1] + nz * 0.01, wb.y + wb.h / 2, faceYaw(nx, nz));
      }
    };
    P.interactables.push({ id: 'whiteboard', board: wb, x: wb.pos[0] + 0.3, z: wb.pos[1], y: wb.y + 0.6, r: 2.4, prompt: 'look' });
  }

  // --- the phones: a red lamp and a handset each ----------------------------------------------
  P.phones = [];
  const pf = lv.feature('phones');
  if (pf) {
    for (const ph of pf.list) {
      const it = P.items.find((x) => x.zoneProp && x.zoneProp.model === 'desk_phone' && Math.hypot(x.x - ph.pos[0], x.z - ph.pos[2]) < 0.3);
      const emit = new THREE.Color(0, 0, 0);
      let handset = null;
      if (it) it.obj.traverse((o) => {
        if (o.name === 'handset') handset = o;
        if (o.isMesh && o.material && /phone_led/.test(o.material.name || '')) {
          const m = mats.dynamic(null, { emissive: emit });
          m.uniforms.uColor.value.setRGB(0.25, 0.02, 0.02);
          o.material = m;
        }
      });
      P.phones.push({ n: ph.n, pos: ph.pos, it, emit, handset, ring: 0, h0: handset ? handset.position.y : 0 });
    }
  }

  // --- glass in the office windows ---------------------------------------------------------
  addGlass(P, lv, { seed: 23, opacity: 0.2, color: [0.5, 0.52, 0.56] });

  // --- the street lamps' heads, the windows across the street, the open door ---------------
  const sodium = (lv.layout.lights || []).filter((l) => l.kind === 'sodium');
  for (const it of P.items) {
    if (!it.zoneProp) continue;
    if (it.zoneProp.model === 'street_lamp') {
      const L = sodium.reduce((a, l) => (!a || Math.hypot(l.pos[0] - it.x, l.pos[2] - it.z) < Math.hypot(a.pos[0] - it.x, a.pos[2] - it.z) ? l : a), null);
      const f = L && lv.lights.fixtures[L.id];
      const emit = new THREE.Color(0, 0, 0);
      it.obj.traverse((o) => {
        if (o.isMesh && o.material && /lens/.test(o.material.name || '')) {
          const m = mats.dynamic(null, { emissive: emit });
          m.uniforms.uColor.value.setRGB(0.3, 0.1, 0.06);
          o.material = m;
        }
      });
      if (f) P.fixtures.push({ f, emit, color: [3.2, 0.9, 0.35] });
    }
    if (it.zoneProp.model === 'house_facade') {
      const hd = lv.feature('house_door');
      const open = hd && Math.abs(it.x - hd.pos[0]) < 1.0;
      it.obj.traverse((o) => {
        if (open && o.name === 'front_door') o.rotation.y = -1.35;
        // light the front by the street in front of it: the probe is a floor
        // map, and the floor under the porch roof and in the dark hall behind
        // the middle house's door would darken the whole front above them
        if (o.isMesh && o.material && o.material.uniforms && o.material.uniforms.uProbeOff) o.material.uniforms.uProbeOff.value = 1.6;
        if (o.isMesh && o.material && /window/.test(o.material.name || '')) {
          const m = mats.dynamic(null, { rough: 0.1 });
          m.uniforms.uColor.value.setRGB(0.02, 0.015, 0.015);
          o.material = m;
        }
      });
    }
  }

  // --- the bulb on its long flex, hanging out of the high fold ----------------------------
  for (const L of lv.layout.lights || []) {
    if (!L.flex) continue;
    const f = lv.lights.fixtures[L.id];
    const emit = new THREE.Color(0, 0, 0);
    const g = new THREE.Group();
    const cord = new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.004, L.flex, 5), mats.dynamic(null));
    cord.material.uniforms.uColor.value.setRGB(0.05, 0.05, 0.05);
    cord.position.y = L.flex / 2 + 0.06;
    const sock = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.02, 0.05, 10), mats.dynamic(null));
    sock.material.uniforms.uColor.value.setRGB(0.16, 0.15, 0.13);
    sock.position.y = 0.045;
    const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.03, 12, 10), mats.dynamic(null, { emissive: emit }));
    bulb.material.uniforms.uColor.value.setRGB(0.54, 0.52, 0.47);
    g.add(cord, sock, bulb);
    P.add(g, L.pos[0], L.pos[2], L.pos[1], 0);
    if (f) P.fixtures.push({ f, emit, color: [4, 3.4, 2.4] });
    P.flexBulb = { g, t: 0 };
  }

  P.zoneUpdate = (dt, t) => pitsUpdate(P, dt, t);
}

/** per frame: the phones' lamps and handsets, the bulb's slow swing, pit 9 */
function pitsUpdate(P, dt, t) {
  for (const ph of P.phones || []) {
    // a ringing phone's lamp blinks with the bell; the handset shivers
    const on = ph.ring > 0 && (t * 2.5) % 1 < 0.5;
    ph.emit.setRGB(on ? 3.0 : 0, on ? 0.2 : 0, on ? 0.15 : 0);
    if (ph.handset) ph.handset.position.y = ph.h0 + (ph.ring > 0 && (t * 20) % 1 < 0.5 && (t * 2.5) % 1 < 0.5 ? 0.0015 : 0);
  }
  if (P.flexBulb) P.flexBulb.g.rotation.z = Math.sin(t * 0.37) * 0.025;
  const sn = P.snap;
  if (sn && sn.t >= 0) {
    // the boards give: the broken one folds down in the middle, the other
    // one tips off its bearing and goes
    sn.t += dt;
    const k = Math.min(1, sn.t / 0.55);
    const e = k * k;
    if (sn.a) sn.a.rotation.z = -1.1 * e;
    if (sn.b) sn.b.rotation.z = 1.1 * e;
    if (!sn.a && sn.snapIt) sn.snapIt.obj.position.y = -3.0 * e;
    if (sn.other) {
      sn.other.obj.position.y = -2.4 * Math.max(0, (sn.t - 0.15) / 0.9) ** 2;
      sn.other.obj.rotation.z = 0.4 * Math.min(1, sn.t / 0.8);
    }
  }
  const gd = P.greenDoor;
  if (gd && gd.opening && gd.open < 1) {
    gd.open = Math.min(1, gd.open + dt * 0.6);
    const e = gd.open < 0.5 ? 2 * gd.open * gd.open : 1 - Math.pow(-2 * gd.open + 2, 2) / 2;
    // (pushed: it swings away from you, into the room beyond)
    if (gd.leaf) gd.leaf.rotation.y = e * 1.55;
    gd.crack.visible = gd.open < 0.05;
    // the doorway is passable once the leaf is out of the way
    const r = gd.f.rect;
    if (r && gd.open > 0.4 && !gd.cleared) {
      gd.cleared = true;
      const lv = P.level;
      lv.grid.setBlocked(r[0], r[1], r[2], r[3], false);
      if (lv.nav && lv.nav.refresh) lv.nav.refresh(r[0], r[1], r[2], r[3]);
    }
  }
}
