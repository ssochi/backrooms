// The store (prologue) set dressing that is not baked furniture: the
// manager's note on the office desk, the radio, the closing-down posters, a
// photocopied MISSING flyer from 1994 on the office wall, the seam in the
// stockroom wall with the yellow showing through, and what makes the entrance
// doors read as glass at night (the street, the shop reflected, hand marks,
// the doors' rails and push bars).
import * as THREE from 'three';
import { rng } from '../core/util.js';
import { canvasTex } from './props.js';

const yawOf = (nx, nz) => Math.atan2(nx, nz);
const gauss = (R) => (R() + R() + R() - 1.5) / 1.5;

/** a photocopied flyer: toner, a bad photo, skewed text, sun-faded */
function missingTexture(lines, seed) {
  return canvasTex(600, 780, (g, w, h) => {
    const R = rng(seed);
    // paper, yellowed at the edges
    g.fillStyle = 'rgb(232,228,214)';
    g.fillRect(0, 0, w, h);
    const grad = g.createRadialGradient(w / 2, h / 2, w * 0.3, w / 2, h / 2, w * 0.8);
    grad.addColorStop(0, 'rgba(0,0,0,0)');
    grad.addColorStop(1, 'rgba(150,120,60,0.22)');
    g.fillStyle = grad;
    g.fillRect(0, 0, w, h);
    g.save();
    g.translate(w / 2, h / 2);
    g.rotate(gauss(R) * 0.012);
    g.translate(-w / 2, -h / 2);
    const ink = (a) => `rgba(28,26,24,${a})`;
    // MISSING
    g.fillStyle = ink(0.88);
    g.font = 'bold 92px "Arial Black", "Helvetica Neue", Arial, sans-serif';
    g.textAlign = 'center';
    g.fillText(lines[0] || '', w / 2, 104);
    // the photo: a photocopy of a photocopy (a dark head-and-shoulders shape)
    const px = w * 0.2, py = 136, pw = w * 0.6, ph = 300;
    g.fillStyle = 'rgb(120,116,110)';
    g.fillRect(px, py, pw, ph);
    g.fillStyle = 'rgba(40,38,36,0.85)';
    g.beginPath();
    g.ellipse(px + pw / 2, py + ph * 0.42, pw * 0.2, ph * 0.24, 0, 0, Math.PI * 2);
    g.fill();
    g.beginPath();
    g.ellipse(px + pw / 2, py + ph * 1.02, pw * 0.44, ph * 0.38, 0, Math.PI, Math.PI * 2);
    g.fill();
    for (let i = 0; i < 2600; i++) {
      g.fillStyle = R() < 0.5 ? 'rgba(20,20,20,0.25)' : 'rgba(230,228,220,0.2)';
      g.fillRect(px + R() * pw, py + R() * ph, 2, 2);
    }
    g.strokeStyle = ink(0.7);
    g.lineWidth = 3;
    g.strokeRect(px, py, pw, ph);
    // the name, the details
    g.fillStyle = ink(0.9);
    g.font = 'bold 46px Arial, "Helvetica Neue", sans-serif';
    g.fillText(lines[1] || '', w / 2, py + ph + 62);
    g.font = '28px Arial, "Helvetica Neue", sans-serif';
    let y = py + ph + 108;
    for (let i = 2; i < lines.length - 1; i++) {
      g.fillText(lines[i], w / 2, y);
      y += i === 2 ? 50 : 36;
    }
    g.font = 'bold 44px Arial, "Helvetica Neue", sans-serif';
    g.fillText(lines[lines.length - 1] || '', w / 2, y + 30);
    g.restore();
    // toner specks, streaks from the drum, fading
    for (let i = 0; i < 900; i++) {
      g.fillStyle = `rgba(30,28,26,${0.1 + R() * 0.35})`;
      g.fillRect(R() * w, R() * h, 1 + R() * 2, 1 + R() * 2);
    }
    g.fillStyle = 'rgba(30,28,26,0.06)';
    for (let i = 0; i < 3; i++) g.fillRect(R() * w, 0, 2 + R() * 4, h);
    g.fillStyle = 'rgba(240,236,220,0.18)';
    g.fillRect(0, 0, w, h);
    // tape at the top corners
    g.fillStyle = 'rgba(236,226,180,0.55)';
    for (const x of [20, w - 110]) {
      g.save();
      g.translate(x + 45, 18);
      g.rotate(gauss(R) * 0.2);
      g.fillRect(-45, -14, 90, 28);
      g.restore();
    }
  });
}

/** the closing-down poster, if its model is not there */
function posterTexture(seed) {
  return canvasTex(420, 594, (g, w, h) => {
    const R = rng(seed);
    g.fillStyle = 'rgb(246,226,90)';
    g.fillRect(0, 0, w, h);
    g.fillStyle = 'rgb(196,28,24)';
    g.textAlign = 'center';
    g.font = 'bold 74px "Arial Black", Arial, sans-serif';
    g.fillText('CLOSING', w / 2, 140);
    g.fillText('DOWN', w / 2, 226);
    g.fillStyle = 'rgb(24,24,24)';
    g.font = 'bold 34px Arial, sans-serif';
    g.fillText('LAST DAYS', w / 2, 320);
    g.font = 'bold 28px Arial, sans-serif';
    g.fillText('EVERYTHING MUST GO', w / 2, 370);
    g.font = '20px Arial, sans-serif';
    g.fillText('HALVORSEN HOME FURNISHINGS', w / 2, h - 40);
    // sun-faded, creased
    g.fillStyle = 'rgba(255,255,240,0.16)';
    g.fillRect(0, 0, w, h * 0.5);
    g.strokeStyle = 'rgba(0,0,0,0.08)';
    g.lineWidth = 2;
    g.beginPath();
    g.moveTo(0, h / 2 + gauss(R) * 4);
    g.lineTo(w, h / 2 + gauss(R) * 4);
    g.stroke();
  });
}

/** the seam: a crooked crack in the block wall with warm light coming through,
 *  thin at the ends, a little open in the middle, a haze round it */
function seamTexture() {
  return canvasTex(128, 1024, (g, w, h) => {
    const R = rng(1996);
    // the crack's path: a smoothed random walk down the wall, kinks at the joints
    const xs = new Float32Array(h);
    let x = 0, v = 0;
    for (let y = 0; y < h; y++) {
      v += (R() - 0.5) * 0.35;
      v *= 0.94;
      if (y % 64 === 0) v += (R() - 0.5) * 2.2; // a block course: it steps
      x += v * 0.12;
      xs[y] = x;
    }
    const mid = xs[h >> 1];
    const img = g.createImageData(w, h);
    for (let y = 0; y < h; y++) {
      const t = y / h;
      const open = Math.pow(Math.sin(Math.PI * t), 0.7);
      const cx = w / 2 + (xs[y] - mid) * 3.2;
      const wid = 0.6 + 2.4 * open * (0.7 + 0.3 * Math.sin(y * 0.05 + 1.3));
      for (let xx = 0; xx < w; xx++) {
        const d = xx - cx;
        const core = Math.exp(-(d * d) / (wid * wid));
        const halo = Math.exp(-(d * d) / (380 * open + 30)) * 0.28 * open;
        const a = Math.min(1, core * (0.75 + 0.25 * open) + halo);
        const i = (y * w + xx) * 4;
        img.data[i] = 255;
        img.data[i + 1] = 214 + 30 * core;
        img.data[i + 2] = 120 + 60 * core;
        img.data[i + 3] = Math.round(a * 255);
      }
    }
    g.putImageData(img, 0, 0);
  });
}

// the entrance in the storefront wall (tools/zones/store.py: EX0, EX1, SZ0):
// two glass doors between aluminium stiles at x0, the middle and x1, the
// glass baked as a flat dark quad at z, 2.4 m tall, the shop on its +z side
const ENTRANCE = { x0: 11.4, x1: 14.4, z: 1.25, head: 2.34 };

/** what the glass shows at night: the street through it (the pavement in
 *  front lit by the shop's spill and fading out by the kerb, the dark road,
 *  the buildings opposite with a couple of street lamps) and, faintly, the
 *  lit shop reflected in it. Seen from standing height about 1.5 m back; the
 *  picture spans both doors. Unlit: the camera light does not reach it. */
function streetTexture(seed) {
  return canvasTex(512, 400, (g, w, h) => {
    const R = rng(seed);
    const yOf = (m) => h * (1 - m / ENTRANCE.head);   // height on the glass (m) -> row
    // sky and the buildings opposite, the road, the pavement: one soft fall
    // from the shop's spill on the pavement near the door to the dark across
    // the road (no hard lines: the eye reads those as blinds)
    const gs = g.createLinearGradient(0, h, 0, 0);
    gs.addColorStop(0, 'rgb(44,43,40)');
    gs.addColorStop(0.5 / ENTRANCE.head, 'rgb(30,30,29)');
    gs.addColorStop(1.0 / ENTRANCE.head, 'rgb(17,17,18)');
    gs.addColorStop(1.1 / ENTRANCE.head, 'rgb(12,12,14)');
    gs.addColorStop(1.6 / ENTRANCE.head, 'rgb(7,7,9)');
    gs.addColorStop(1, 'rgb(9,10,13)');
    g.fillStyle = gs;
    g.fillRect(0, 0, w, h);
    // the kerb edge, catching a little light
    g.fillStyle = 'rgba(60,60,58,0.3)';
    g.fillRect(0, yOf(1.08), w, 2);
    // street lamps far off: sodium orange, haloed by the lens
    for (const [x, y, r] of [[0.2, 2.02, 30], [0.71, 1.96, 22], [0.93, 1.9, 14]]) {
      const cx = w * x, cy = yOf(y);
      const gr = g.createRadialGradient(cx, cy, 0, cx, cy, r);
      gr.addColorStop(0, 'rgba(255,190,110,0.55)');
      gr.addColorStop(0.15, 'rgba(230,150,70,0.25)');
      gr.addColorStop(1, 'rgba(200,120,50,0)');
      g.fillStyle = gr;
      g.fillRect(cx - r, cy - r, r * 2, r * 2);
    }
    // a lit window or two in the block opposite
    g.fillStyle = 'rgba(120,110,80,0.35)';
    g.fillRect(w * 0.44, yOf(1.86), 7, 5);
    g.fillRect(w * 0.83, yOf(1.74), 5, 4);
    // and over it, faintly, the shop reflected: the fittings overhead (cut
    // off by the head of the frame), the back of the shop at eye level
    for (const [x, y, rw, rh, a] of [[0.27, 2.3, 80, 28, 0.4], [0.76, 2.28, 72, 26, 0.36], [0.5, 1.98, 34, 11, 0.2], [0.12, 1.9, 24, 8, 0.16], [0.88, 1.88, 22, 8, 0.14]]) {
      const cx = w * x, cy = yOf(y);
      const gr = g.createRadialGradient(cx, cy, 0, cx, cy, rw);
      gr.addColorStop(0, `rgba(255,255,250,${a})`);
      gr.addColorStop(0.5, `rgba(255,255,250,${a * 0.45})`);
      gr.addColorStop(1, 'rgba(255,255,250,0)');
      g.save();
      g.translate(cx, cy);
      g.scale(1, rh / rw);
      g.translate(-cx, -cy);
      g.fillStyle = gr;
      g.fillRect(cx - rw, cy - rw, rw * 2, rw * 2);
      g.restore();
    }
    // the back of the shop at eye level, a pale band
    const gb = g.createLinearGradient(0, yOf(1.95), 0, yOf(1.2));
    gb.addColorStop(0, 'rgba(255,255,250,0)');
    gb.addColorStop(0.5, 'rgba(255,255,250,0.1)');
    gb.addColorStop(1, 'rgba(255,255,250,0)');
    g.fillStyle = gb;
    g.fillRect(0, yOf(1.95), w, yOf(1.2) - yOf(1.95));
    // grain, so it is not a flat fill
    for (let i = 0; i < 1500; i++) {
      g.fillStyle = `rgba(${R() < 0.5 ? '0,0,0' : '90,90,96'},${0.05 + R() * 0.08})`;
      g.fillRect(R() * w, R() * h, 1 + R() * 2, 1);
    }
  });
}

/** what is on the shop side of the glass: hand marks where people push,
 *  dust along the bottom. White on transparent; lit like the room in front
 *  of it (and the camera light picks the marks out). */
function glassSheenTexture(seed) {
  return canvasTex(512, 400, (g, w, h) => {
    const R = rng(seed);
    const yOf = (m) => h * (1 - m / ENTRANCE.head);
    const mid = w / 2;
    g.clearRect(0, 0, w, h);
    // hand marks by the meeting stiles and the ends of the push bars
    for (let i = 0; i < 16; i++) {
      const side = R() < 0.5 ? -1 : 1;
      const x = mid + side * (6 + Math.pow(R(), 2) * w * 0.36);
      const y = yOf(0.9 + R() * 0.5);
      const r = 3 + R() * 6;
      const gr = g.createRadialGradient(x, y, 0, x, y, r);
      gr.addColorStop(0, `rgba(255,255,255,${0.025 + R() * 0.035})`);
      gr.addColorStop(1, 'rgba(255,255,255,0)');
      g.fillStyle = gr;
      // (a smear: drawn down the glass as the hand came off it)
      g.save();
      g.translate(x, y);
      g.rotate((R() - 0.5) * 0.5);
      g.scale(0.55, 1.6);
      g.translate(-x, -y);
      g.beginPath();
      g.arc(x, y, r, 0, Math.PI * 2);
      g.fill();
      g.restore();
    }
    // dust and grit settled along the bottom
    const gd = g.createLinearGradient(0, h, 0, yOf(0.35));
    gd.addColorStop(0, 'rgba(250,246,236,0.16)');
    gd.addColorStop(1, 'rgba(250,246,236,0)');
    g.fillStyle = gd;
    g.fillRect(0, yOf(0.35), w, h - yOf(0.35));
  });
}

/** the entrance: what makes the flat baked panel read as glass at night,
 *  and the doors' rails and push bars */
function buildEntrance(P) {
  const mats = P.mats;
  const { x0, x1, z, head } = ENTRANCE;
  const W = x1 - x0, cx = (x0 + x1) / 2;
  // (the planes run into the stiles, which hide their edges)
  const plane = (mat, dz) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(W, head), mat);
    P.add(m, cx, z + dz, head / 2, 0);
    return m;
  };
  // the street beyond and the shop reflected, unlit
  plane(new THREE.MeshBasicMaterial({ map: streetTexture(1987), color: new THREE.Color(0.9, 0.9, 0.95) }), 0.004);
  // hand marks and dust on the glass, lit like the shop in front of it
  const sheen = mats.decal(glassSheenTexture(1988), null, { normal: [0, 0, 1], gloss: 0 });
  plane(sheen, 0.008);

  // the door leaves' aluminium: bottom and top rails, a push bar on standoffs
  const alu = mats.dynamic(null, { rough: 0.35, metal: 0.6 });
  alu.uniforms.uColor.value.setRGB(0.36, 0.37, 0.38);
  const box = (w, h, d, x, y, zz) => {
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), alu);
    P.add(m, x, zz, y, 0);
  };
  for (const [a, b] of [[x0 + 0.04, cx - 0.04], [cx + 0.04, x1 - 0.04]]) {
    const lw = b - a, lx = (a + b) / 2;
    // (flush with the stiles, just behind their faces)
    box(lw + 0.02, 0.2, 0.04, lx, 0.1, z + 0.025);              // kick rail
    box(lw + 0.02, 0.08, 0.04, lx, head - 0.04, z + 0.025);     // top rail
    // the push bar across the leaf, on two standoffs
    const bar = new THREE.Mesh(new THREE.CylinderGeometry(0.016, 0.016, lw - 0.28, 12), alu);
    bar.rotation.z = Math.PI / 2;
    P.add(bar, lx, z + 0.125, 1.02, 0);
    for (const s of [-1, 1]) {
      const st = new THREE.Mesh(new THREE.CylinderGeometry(0.011, 0.013, 0.12, 10), alu);
      st.rotation.x = Math.PI / 2;
      P.add(st, lx + s * (lw / 2 - 0.18), z + 0.07, 1.02, 0);
    }
  }
}

export function buildStoreProps(P) {
  const lv = P.level;
  const mats = P.mats;
  buildEntrance(P);
  // the manager's note on the desk
  const sn = lv.feature('store_note');
  if (sn) {
    const sheet = P.addNote('store_note', sn.pos[0], sn.pos[1], sn.y ?? 0.75, sn.yaw ?? 0);
    P.interactables.push({ id: 'store_note', note: 'store_note', x: sn.pos[0], z: sn.pos[1], y: sn.y ?? 0.75, r: 1.6, prompt: 'read', sheet });
  }
  // the radio on the desk
  const rf = lv.feature('radio');
  if (rf) P.add(P.make('radio_portable', [0.3, 0.18, 0.1, 0x9a9a9a]), rf.pos[0], rf.pos[1], rf.y ?? 0, rf.yaw ?? 0);
  // closing-down posters
  const posterMat = P.models.wall_poster_closing ? null : mats.decal(posterTexture(5), null, { gloss: 0.15 });
  for (const f of lv.features('poster')) {
    const [nx, nz] = f.normal;
    if (P.models.wall_poster_closing) {
      const o = P.make('wall_poster_closing');
      o.rotation.z = f.tilt || 0;
      P.add(o, f.pos[0] + nx * 0.002, f.pos[1] + nz * 0.002, f.y - 0.295, yawOf(nx, nz));
    } else {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.594), posterMat);
      m.material.uniforms.uDecalN.value.set(nx, 0, nz);
      m.rotation.z = f.tilt || 0;
      P.add(m, f.pos[0] + nx * 0.004, f.pos[1] + nz * 0.004, f.y, yawOf(nx, nz));
    }
  }
  // the seam in the stockroom wall
  const seam = lv.feature('seam');
  if (seam) {
    const [nx, nz] = seam.normal;
    const mat = new THREE.MeshBasicMaterial({
      map: seamTexture(),
      color: new THREE.Color(1.6, 1.25, 0.6),
      transparent: true,
      depthWrite: false,
      blending: THREE.AdditiveBlending,
    });
    const m = new THREE.Mesh(new THREE.PlaneGeometry(0.5, seam.h || 2.3), mat);
    P.add(m, seam.pos[0] + nx * 0.006, seam.pos[1] + nz * 0.006, (seam.y ?? 0) + (seam.h || 2.3) / 2, yawOf(nx, nz));
    P.seam = { mesh: m, mat, f: seam, base: 1 };
  }
  // the MISSING flyer (written per language, see writeMissing)
  const mf = lv.feature('missing');
  if (mf) {
    P.writeMissing = (lines) => {
      if (P.missingMesh) {
        P.root.remove(P.missingMesh);
        P.missingMesh.material.uniforms.uMap.value.dispose();
        P.items = P.items.filter((it) => it.obj !== P.missingMesh);
      }
      const [nx, nz] = mf.normal;
      const m = new THREE.Mesh(new THREE.PlaneGeometry(0.216, 0.281), mats.decal(missingTexture(lines, 1994), null, { normal: [nx, 0, nz], gloss: 0.1 }));
      m.rotation.z = 0.025;
      P.add(m, mf.pos[0] + nx * 0.004, mf.pos[1] + nz * 0.004, mf.y ?? 1.55, yawOf(nx, nz));
      P.missingMesh = m;
    };
  }
}
