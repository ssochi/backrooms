// The store (prologue) set dressing that is not baked furniture: the
// manager's note on the office desk, the radio, the closing-down posters, a
// photocopied MISSING flyer from 1994 on the office wall, and the seam in the
// stockroom wall with the yellow showing through.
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

export function buildStoreProps(P) {
  const lv = P.level;
  const mats = P.mats;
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
