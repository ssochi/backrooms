// The copy (zone 'copy'): the set dressing that is not baked. The grille at
// the duct's mouth (you push it out), the loose sheet of drywall with the
// TV's light at its edges (you push it in), the TV on its cart playing the
// store's advert, Marta's radio and her last note, the glass in the
// storefront doors (brick behind), the broken board on the carpet at the
// crack, the TV in the room at the end.
import * as THREE from 'three';
import { rng } from '../core/util.js';
import { canvasTex, faceYaw } from './props.js';
import { addGlass } from './galleryprops.js';

const ease = (t) => (t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2);

/** the store's advert, as a local station ran it in its last weeks: a few
 *  cards in turn, a slow roll, a logo. Our own store and our own words. */
export class Advert {
  constructor(w = 160, h = 120) {
    this.c = document.createElement('canvas');
    this.c.width = w;
    this.c.height = h;
    this.g = this.c.getContext('2d');
    this.tex = new THREE.CanvasTexture(this.c);
    this.tex.colorSpace = THREE.SRGBColorSpace;
    this.t = 0;
    this.acc = 0;
    this.light = 0.5;
    this.lines = null; // localised text
  }

  /** text for the cards (strings[lang].advert) */
  setText(lines) {
    this.lines = lines;
  }

  update(dt) {
    this.t += dt;
    this.acc += dt;
    if (this.acc < 1 / 15) return;
    this.acc = 0;
    this._draw();
    this.tex.needsUpdate = true;
  }

  _draw() {
    const g = this.g, w = this.c.width, h = this.c.height;
    const L = this.lines || {
      name: 'HALVORSEN', sub: 'HOME FURNISHINGS', closing: 'CLOSING DOWN', must: 'EVERYTHING MUST GO',
      sofas: 'SOFAS FROM', price: '$199', was: '$449', off: '40-70% OFF', open: 'OPEN TILL 9 EVERY NIGHT', last: 'LAST DAYS',
    };
    const T = this.t % 30;
    const card = T < 5 ? 0 : T < 10 ? 1 : T < 15.5 ? 2 : T < 21 ? 3 : T < 25.5 ? 4 : 0;
    const k = (T % 5.5) / 5.5;
    let light = 0.5;
    g.save();
    if (card === 0) {
      // the logo: navy, a gold rule, the name
      const bg = g.createLinearGradient(0, 0, 0, h);
      bg.addColorStop(0, '#16224a');
      bg.addColorStop(1, '#0b1028');
      g.fillStyle = bg;
      g.fillRect(0, 0, w, h);
      g.fillStyle = '#d8b25a';
      g.fillRect(w * 0.12, h * 0.6, w * 0.76, 2);
      g.textAlign = 'center';
      g.fillStyle = '#f1e6c4';
      g.font = `bold ${Math.round(h * 0.2)}px Georgia, "Times New Roman", serif`;
      g.fillText(L.name, w / 2, h * 0.5);
      g.font = `${Math.round(h * 0.09)}px Georgia, "Times New Roman", serif`;
      g.fillStyle = '#d8b25a';
      g.fillText(L.sub, w / 2, h * 0.75);
      light = 0.35;
    } else if (card === 1) {
      // CLOSING DOWN: a red banner across yellow
      g.fillStyle = '#e8c838';
      g.fillRect(0, 0, w, h);
      g.save();
      g.translate(w / 2, h / 2);
      g.rotate(-0.12);
      g.fillStyle = '#c4161c';
      g.fillRect(-w * 0.7, -h * 0.17, w * 1.4, h * 0.34);
      g.fillStyle = '#ffffff';
      g.textAlign = 'center';
      g.font = `bold ${Math.round(h * 0.17)}px Impact, "Arial Black", sans-serif`;
      g.fillText(L.closing, 0, h * 0.06);
      g.restore();
      g.fillStyle = '#1a1a1a';
      g.textAlign = 'center';
      g.font = `bold ${Math.round(h * 0.09)}px Arial, sans-serif`;
      g.fillText(L.must, w / 2, h * 0.88 - Math.sin(this.t * 6) * 1.5);
      light = 0.9;
    } else if (card === 2) {
      // a sofa on a showroom floor (a shape, at this size), the price
      g.fillStyle = '#6a5a48';
      g.fillRect(0, 0, w, h);
      g.fillStyle = '#857160';
      g.fillRect(0, h * 0.62, w, h * 0.38);
      const sx = w * (0.18 + 0.05 * k);
      g.fillStyle = '#5c2f2a';
      g.fillRect(sx, h * 0.36, w * 0.5, h * 0.18);
      g.fillRect(sx - w * 0.04, h * 0.44, w * 0.58, h * 0.16);
      g.fillStyle = '#3a1c18';
      g.fillRect(sx, h * 0.6, w * 0.03, h * 0.05);
      g.fillRect(sx + w * 0.47, h * 0.6, w * 0.03, h * 0.05);
      g.textAlign = 'left';
      g.fillStyle = '#ffffff';
      g.font = `bold ${Math.round(h * 0.1)}px Arial, sans-serif`;
      g.fillText(L.sofas, w * 0.08, h * 0.18);
      g.fillStyle = '#ffe14a';
      g.font = `bold ${Math.round(h * 0.2)}px Impact, "Arial Black", sans-serif`;
      g.fillText(L.price, w * 0.56, h * 0.9);
      g.fillStyle = '#e0e0e0';
      g.font = `${Math.round(h * 0.09)}px Arial, sans-serif`;
      g.fillText(L.was, w * 0.6, h * 0.3);
      g.strokeStyle = '#d01818';
      g.lineWidth = 2;
      g.beginPath();
      g.moveTo(w * 0.58, h * 0.27);
      g.lineTo(w * 0.86, h * 0.25);
      g.stroke();
      light = 0.55;
    } else if (card === 3) {
      // the percentage, on a starburst
      g.fillStyle = '#0f3a8c';
      g.fillRect(0, 0, w, h);
      g.save();
      g.translate(w / 2, h / 2);
      g.rotate(this.t * 0.6);
      g.fillStyle = '#ffd21a';
      g.beginPath();
      for (let i = 0; i < 24; i++) {
        const a = (i / 24) * Math.PI * 2, r = i % 2 ? h * 0.3 : h * 0.46;
        g.lineTo(Math.cos(a) * r, Math.sin(a) * r);
      }
      g.closePath();
      g.fill();
      g.restore();
      g.fillStyle = '#c4161c';
      g.textAlign = 'center';
      g.font = `bold ${Math.round(h * 0.16)}px Impact, "Arial Black", sans-serif`;
      g.fillText(L.off, w / 2, h * 0.56);
      light = 0.8;
    } else {
      // the hours, white on black, LAST DAYS blinking
      g.fillStyle = '#080808';
      g.fillRect(0, 0, w, h);
      g.textAlign = 'center';
      g.fillStyle = '#ffffff';
      g.font = `bold ${Math.round(h * 0.1)}px Arial, sans-serif`;
      g.fillText(L.open, w / 2, h * 0.42);
      if ((this.t * 2) % 2 < 1.3) {
        g.fillStyle = '#ff3a2a';
        g.font = `bold ${Math.round(h * 0.15)}px Impact, "Arial Black", sans-serif`;
        g.fillText(L.last, w / 2, h * 0.7);
      }
      light = 0.25;
    }
    g.restore();
    // the station's picture: a slow roll bar, noise, soft
    const roll = ((this.t * 0.11) % 1) * h;
    g.fillStyle = 'rgba(255,255,255,0.06)';
    g.fillRect(0, roll, w, 6);
    g.fillStyle = 'rgba(0,0,0,0.18)';
    g.fillRect(0, roll + 6, w, 3);
    for (let i = 0; i < 90; i++) {
      g.fillStyle = `rgba(${Math.random() < 0.5 ? '0,0,0' : '255,255,255'},${Math.random() * 0.12})`;
      g.fillRect(Math.random() * w, Math.random() * h, 1 + Math.random() * 3, 1);
    }
    this.light = light;
  }
}

/** a sheet of drywall, taped at its edges, a corner pulled out */
function drywallTexture(seed) {
  return canvasTex(256, 512, (g, w, h) => {
    const R = rng(seed);
    g.fillStyle = 'rgb(214,212,204)';
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 500; i++) {
      g.fillStyle = `rgba(${R() < 0.5 ? '120,118,110' : '240,238,232'},${0.03 + R() * 0.05})`;
      g.fillRect(R() * w, R() * h, 1 + R() * 6, 1 + R() * 2);
    }
    // the joint tape at the edges, half torn away
    g.fillStyle = 'rgba(236,232,220,0.9)';
    for (const x of [6, w - 18]) g.fillRect(x, 0, 12, h * (0.4 + R() * 0.6));
    // screw heads, a pencil line, a dirty hand mark near the edge
    g.fillStyle = 'rgba(80,80,80,0.5)';
    for (let i = 0; i < 10; i++) {
      g.beginPath();
      g.arc(w * (R() < 0.5 ? 0.08 : 0.92), (i + 0.5) * (h / 10), 2.2, 0, Math.PI * 2);
      g.fill();
    }
    g.strokeStyle = 'rgba(70,70,70,0.35)';
    g.beginPath();
    g.moveTo(w * 0.2, h * 0.3);
    g.lineTo(w * 0.75, h * 0.31);
    g.stroke();
    g.fillStyle = 'rgba(60,52,40,0.18)';
    g.beginPath();
    g.ellipse(w * 0.86, h * 0.52, 14, 26, 0.2, 0, Math.PI * 2);
    g.fill();
  });
}

/** the room side of the loose sheet: the same flat white paint as the walls,
 *  the joint tape torn at the edges, screw pops, a grey hand mark where
 *  someone pulled at its corner */
function paintedSheetTexture(seed) {
  return canvasTex(256, 512, (g, w, h) => {
    const R = rng(seed);
    g.fillStyle = 'rgb(222,220,210)';
    g.fillRect(0, 0, w, h);
    // roller texture: faint vertical streaks and stipple
    for (let i = 0; i < 900; i++) {
      g.fillStyle = `rgba(${R() < 0.5 ? '170,168,158' : '246,244,236'},${0.025 + R() * 0.04})`;
      g.fillRect(R() * w, R() * h, 1 + R() * 2, 2 + R() * 14);
    }
    // the joint tape torn off along the edges: a ragged band of bare paper
    const torn = (x0, dir) => {
      g.fillStyle = 'rgba(196,190,174,0.85)';
      g.beginPath();
      g.moveTo(x0, 0);
      for (let y = 0; y <= h; y += 8) g.lineTo(x0 + dir * (4 + R() * 10 + (y % 64 < 8 ? R() * 8 : 0)), y);
      g.lineTo(x0, h);
      g.closePath();
      g.fill();
      g.strokeStyle = 'rgba(120,114,100,0.5)';
      g.lineWidth = 1;
      g.stroke();
    };
    torn(0, 1);
    torn(w, -1);
    g.fillStyle = 'rgba(196,190,174,0.8)';
    g.fillRect(0, 0, w, 6 + R() * 4);
    // screw pops along the studs
    for (let i = 0; i < 9; i++) {
      for (const x of [0.1, 0.9]) {
        g.fillStyle = 'rgba(150,146,136,0.55)';
        g.beginPath();
        g.arc(w * x + (R() - 0.5) * 3, (i + 0.5) * (h / 9), 2.6, 0, Math.PI * 2);
        g.fill();
      }
    }
    // scuffs low down, a grey hand mark at the top corner
    for (let i = 0; i < 14; i++) {
      g.fillStyle = `rgba(90,86,78,${0.05 + R() * 0.08})`;
      g.fillRect(R() * w, h * (0.86 + R() * 0.12), 6 + R() * 30, 1 + R() * 2);
    }
    g.fillStyle = 'rgba(70,66,58,0.16)';
    for (let i = 0; i < 4; i++) {
      g.beginPath();
      g.ellipse(w * (0.12 + i * 0.035), h * (0.07 + i * 0.012), 4, 13, -0.3, 0, Math.PI * 2);
      g.fill();
    }
  });
}

/** light coming round the sheet: a hot line in the gap at its top and its
 *  left edge (as seen from the room), less down the right, and the glow it
 *  throws on the wall next to it. White; the material colour is the light. */
function panelGlowTexture() {
  return canvasTex(128, 256, (g, w, h) => {
    const img = g.createImageData(w, h);
    // the sheet's outline in this picture (row 0 = the top): the plane is
    // 0.25 m wider each side than the sheet, 0.22 m taller above it and 0.1 m
    // below it
    const sx0 = w * (0.25 / 1.7), sx1 = w * (1 - 0.25 / 1.7);
    const sy0 = h * (0.22 / 2.72), sy1 = h * (1 - 0.1 / 2.72);
    const R = rng(77);
    const rough = new Float32Array(h + w);
    for (let i = 0; i < rough.length; i++) rough[i] = 0.6 + 0.4 * R();
    for (let y = 0; y < h; y++) {
      for (let x = 0; x < w; x++) {
        // the swung-out side is the picture's left: light all down it; along
        // the top and the bottom a wedge of it, thinning towards the hinge
        const inY = y >= sy0 && y <= sy1;
        const xf = Math.min(1, Math.max(0, (x - sx0) / (sx1 - sx0)));
        let L = 0;
        const dL = Math.hypot(x < sx0 ? sx0 - x : 0, inY ? 0 : Math.min(Math.abs(y - sy0), Math.abs(y - sy1)));
        if (x <= sx0 + 1) L += 1.0 * Math.exp(-dL / 2.6) + 0.34 * Math.exp(-dL / 16);
        const wedge = Math.pow(1 - xf, 1.4);
        const dT = Math.abs(y - sy0), dB = Math.abs(y - sy1);
        if (x >= sx0 - 2 && x <= sx1) {
          if (y <= sy0 + 1) L += wedge * (0.9 * Math.exp(-dT / 2.0) + 0.25 * Math.exp(-dT / 12));
          if (y >= sy1 - 1) L += wedge * (0.7 * Math.exp(-dB / 2.0) + 0.2 * Math.exp(-dB / 10));
        }
        L *= rough[(y + x) % rough.length] * 0.3 + 0.7;
        // fade out towards the plane's border, so the falloff has no edge
        const ex = Math.min(1, Math.min(x, w - 1 - x) / (w * 0.12)), ey = Math.min(1, Math.min(y, h - 1 - y) / (h * 0.06));
        L *= ex * ex * (3 - 2 * ex) * ey * ey * (3 - 2 * ey);
        const i = (y * w + x) * 4;
        img.data[i] = img.data[i + 1] = img.data[i + 2] = 255;
        img.data[i + 3] = Math.round(Math.min(1, L) * 255);
      }
    }
    g.putImageData(img, 0, 0);
  });
}

/** smooth 1D value noise on [0, 1] with `knots` random knots */
function noise1(R, knots) {
  const v = Array.from({ length: knots + 2 }, () => R());
  return (t) => {
    const x = Math.max(0, Math.min(0.9999, t)) * knots;
    const i = Math.floor(x), f = x - i, k = f * f * (3 - 2 * f);
    return v[i] * (1 - k) + v[i + 1] * k;
  };
}

/** the broken edge of a wall at the crack, to lie on the wall face: past
 *  the edge (into the gap) the board stands out raggedly, past it on the wall
 *  side the paint has flaked off the core. `side`: a strip down one side,
 *  the gap towards +u (dir 1) or -u (dir -1); `top`: across the top, the gap
 *  below. Colours: the face (paint or block) and the broken core. */
function crackEdgeTexture(seed, kind, dir, face, core) {
  const side = kind === 'side';
  const W = side ? 72 : 192, H = side ? 640 : 96;
  return canvasTex(W, H, (g) => {
    const R = rng(seed);
    const big = noise1(R, side ? 9 : 6), mid = noise1(R, side ? 40 : 22), fine = noise1(R, side ? 160 : 90);
    const img = g.createImageData(W, H);
    const mpx = side ? 0.24 / W : 0.64 / W;          // metres per pixel across the strip
    const L = side ? H : W;                           // pixels along the edge
    for (let a = 0; a < L; a++) {
      const t = a / L;
      // how far the board stands into the gap here (m)
      let d;
      if (side) {
        // (rows above the opening's top, y > 2.0 m: no edge)
        d = 0.014 + 0.05 * big(t) + 0.025 * mid(t) + 0.012 * fine(t) + (R() < 0.03 ? R() * 0.03 : 0);
      } else {
        const c = Math.abs(t - 0.5) * 2;
        d = 0.03 + 0.17 * Math.pow(c, 1.6) + 0.05 * big(t) + 0.025 * mid(t) + 0.01 * fine(t);
      }
      const flake = 0.01 + 0.035 * mid(1 - t) + 0.02 * fine(1 - t);
      for (let b = 0; b < (side ? W : H); b++) {
        // distance from the edge into the gap (m): side strips run across u,
        // the top strip down v (the edge 0.06 m below the top of the picture)
        let e;
        if (side) {
          const edgeU = dir > 0 ? 0.08 : 0.24 - 0.08;
          e = (b * mpx - edgeU) * dir;
        } else e = (b - 18) * (0.32 / H);
        const i = (side ? a * W + b : b * W + a) * 4;
        let A = 0, col = face;
        if (side && a < H * (0.1 / 2.1)) {
          A = 0;
        } else if (e >= 0 && e <= d) {
          // the board standing into the gap; a dark rim where it broke
          A = 1;
          const rim = d - e < 0.006 ? 0.55 : d - e < 0.014 ? 0.8 : 1;
          col = [face[0] * rim, face[1] * rim, face[2] * rim];
          if (fine((a * 0.37 + b * 0.11) % 1) > 0.8 && d - e < 0.02) col = core;
        } else if (e < 0 && -e < flake) {
          // paint flaked off the core along the wall side of the edge
          const n = fine((a * 0.13 + b * 0.29) % 1);
          A = -e < flake * 0.6 || n > 0.55 ? 0.95 : 0;
          col = core;
        }
        img.data[i] = col[0];
        img.data[i + 1] = col[1];
        img.data[i + 2] = col[2];
        img.data[i + 3] = Math.round(A * 255);
      }
    }
    g.putImageData(img, 0, 0);
  });
}

/** a hairline crack running up the wall from the top of the gap */
function hairlineTexture(seed) {
  return canvasTex(32, 320, (g, w, h) => {
    const R = rng(seed);
    g.strokeStyle = 'rgba(70,66,58,0.85)';
    g.lineCap = 'round';
    let x = w / 2, y = h;
    g.beginPath();
    g.moveTo(x, y);
    while (y > 0) {
      y -= 6 + R() * 14;
      x = Math.max(3, Math.min(w - 3, x + (R() - 0.5) * 7));
      g.lineWidth = 0.8 + (y / h) * 1.6;
      g.lineTo(x, y);
    }
    g.stroke();
    // a short branch
    g.lineWidth = 0.8;
    g.beginPath();
    g.moveTo(w / 2, h * 0.7);
    g.lineTo(w / 2 + 9, h * 0.62);
    g.lineTo(w / 2 + 12, h * 0.55);
    g.stroke();
  });
}

/** a broken edge: a star-shaped outline about r across, nicked and toothed
 *  along its sides, stretched by `long` (metres, in the shape's x, y) */
function shardOutline(R, r, long) {
  const n = 5 + Math.floor(R() * 4);
  const pts = [];
  for (let i = 0; i < n; i++) {
    const a = ((i + (R() - 0.5) * 0.7) / n) * Math.PI * 2;
    const d = r * (0.6 + R() * 0.4);
    pts.push([Math.cos(a) * d * long, (Math.sin(a) * d) / long]);
  }
  const out = [];
  for (let i = 0; i < n; i++) {
    const [x, y] = pts[i], [x2, y2] = pts[(i + 1) % n];
    out.push([x, y]);
    if (R() < 0.75) {
      const t = 0.3 + R() * 0.4, k = (R() - 0.6) * 0.3;
      out.push([x + (x2 - x) * t - (y2 - y) * k, y + (y2 - y) * t + (x2 - x) * k]);
    }
  }
  return out;
}

function shapeOf(pts) {
  const s = new THREE.Shape();
  pts.forEach(([x, y], i) => (i ? s.lineTo(x, y) : s.moveTo(x, y)));
  s.closePath();
  return s;
}

/** plaster grit: off-white with grey pores (tinted by the material colour) */
function gritTexture(seed) {
  const t = canvasTex(128, 128, (g, w, h) => {
    const R = rng(seed);
    g.fillStyle = 'rgb(232,231,226)';
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 1400; i++) {
      const v = 190 + Math.floor(R() * 60);
      g.fillStyle = `rgba(${v},${v - 2},${v - 6},0.55)`;
      g.fillRect(R() * w, R() * h, 1 + R() * 2, 1 + R() * 2);
    }
    for (let i = 0; i < 220; i++) {
      g.fillStyle = `rgba(110,104,94,${0.2 + R() * 0.35})`;
      g.fillRect(R() * w, R() * h, 1, 1);
    }
  });
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  return t;
}

/** the board that came down when the crack opened: broken pieces of
 *  plasterboard (a gypsum core between paper faces, 12.5 mm), some leaning
 *  on others, crumbs, torn facing paper and a pale dust patch on the carpet.
 *  (cx, wz): the gap's middle on the wall face, the rubble lies towards -z.
 *  Seeded, so it is the same pile every run. */
function buildRubble(P, cx, wz) {
  const mats = P.mats;
  const R = rng(4465);
  const grit = gritTexture(4466);
  const mat = (r, g, b, side = THREE.FrontSide) => {
    const m = mats.dynamic(null, { rough: 0.95, side });
    m.uniforms.uMap.value = grit;
    m.uniforms.uHasMap.value = 1;
    m.uniforms.uColor.value.setRGB(r, g, b);
    return m;
  };
  const core = mat(0.86, 0.85, 0.81);   // the gypsum where it broke (whiter than its faces)
  const paint = mat(0.68, 0.67, 0.62);  // the room face: paper, painted like the wall
  const back = mat(0.4, 0.38, 0.33);    // the back face: grey-brown paper
  const scrapMats = [mat(0.68, 0.67, 0.62, THREE.DoubleSide), mat(0.42, 0.4, 0.34, THREE.DoubleSide)];
  const TH = 0.0125;
  const prints = [];   // [x, z, r]: where something lies, for its contact shadow
  const scaleUV = (geo, k) => {
    const uv = geo.attributes.uv;
    for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * k, uv.getY(i) * k);
  };
  // a piece lying on the carpet (or `lift` above it); `tilt` raises its side
  // that points along `up` (a yaw), so it leans on whatever is there
  const piece = (r, long, th, faces, x, z, yaw, tilt = 0, up = 0, lift = 0) => {
    const geo = new THREE.ExtrudeGeometry(shapeOf(shardOutline(R, r, long)), { depth: th, bevelEnabled: false, curveSegments: 1 });
    scaleUV(geo, 4);
    geo.rotateX(-Math.PI / 2);   // flat, its thickness up
    geo.rotateY(yaw);
    if (tilt) {
      geo.rotateY(-up);
      geo.rotateZ(tilt);         // raises its +x side
      geo.rotateY(up);
    }
    geo.computeBoundingBox();
    geo.translate(0, -geo.boundingBox.min.y + 0.001 + lift, 0);
    P.add(new THREE.Mesh(geo, faces), x, z, 0, 0);
    prints.push([x, z, r * long]);
  };
  const faceUp = () => (R() < 0.6 ? [paint, core] : [back, core]);
  // (yaw for "points towards" (dx, dz) in the piece's own +x)
  const towards = (dx, dz) => Math.atan2(-dz, dx);

  // the big pieces fell straight down, at the foot of the gap
  const big = [
    [cx - 0.13, wz - 0.17, 0.13, 1.35],
    [cx + 0.17, wz - 0.13, 0.11, 1.2],
    [cx + 0.02, wz - 0.4, 0.09, 1.5],
  ];
  for (const [x, z, r, long] of big) piece(r, long, TH, faceUp(), x, z, R() * Math.PI * 2);
  // one stood against the wall beside the gap
  piece(0.15, 1.15, TH, [paint, core], cx - 0.42, wz - 0.06, R() * Math.PI * 2, 1.18, towards(0, 1));
  // smaller ones, a few leaning on the big ones, and chunks of bare gypsum
  for (let k = 0; k < 8; k++) {
    const lean = k < 3;
    let x, z, tilt = 0, up = 0;
    if (lean) {
      const [bx, bz, br] = big[k];
      const a = R() * Math.PI * 2;
      x = bx + Math.cos(a) * br * 1.1;
      z = Math.min(wz - 0.05, bz + Math.sin(a) * br * 0.9);
      tilt = 0.18 + R() * 0.2;
      up = towards(bx - x, bz - z);
    } else {
      x = cx + (R() - 0.5) * 0.9;
      z = wz - 0.08 - Math.pow(R(), 0.8) * 0.5;
    }
    const chunk = !lean && R() < 0.35;
    if (chunk) piece(0.018 + R() * 0.018, 1.1, 0.014 + R() * 0.014, [core, core], x, z, R() * Math.PI * 2, R() * 0.3, R() * 6);
    else piece(0.04 + R() * 0.045, 1 + R() * 0.5, TH, faceUp(), x, z, R() * Math.PI * 2, tilt, up);
  }
  // crumbs
  const pos = [], nor = [];
  const crumb = new THREE.DodecahedronGeometry(1, 0);
  const tmp = new THREE.Object3D();
  for (let k = 0; k < 40; k++) {
    const s = 0.003 + Math.pow(R(), 2) * 0.008;
    tmp.position.set(cx + (R() - 0.5) * 1.0, s * 0.5, wz - 0.03 - Math.pow(R(), 1.6) * 0.6);
    tmp.rotation.set(R() * 6, R() * 6, R() * 6);
    tmp.scale.set(s * (0.8 + R() * 0.5), s * (0.5 + R() * 0.4), s * (0.8 + R() * 0.5));
    tmp.updateMatrix();
    const g = crumb.clone().applyMatrix4(tmp.matrix);
    pos.push(...g.attributes.position.array);
    nor.push(...g.attributes.normal.array);
  }
  const cg = new THREE.BufferGeometry();
  cg.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  cg.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  cg.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array((pos.length / 3) * 2), 2));
  P.add(new THREE.Mesh(cg, core), 0, 0, 0, 0);
  // torn facing paper, curling a little
  for (let k = 0; k < 4; k++) {
    const geo = new THREE.ShapeGeometry(shapeOf(shardOutline(R, 0.035 + R() * 0.03, 1.6 + R() * 0.6)), 1);
    scaleUV(geo, 4);
    geo.rotateX(-Math.PI / 2);
    geo.rotateZ((R() - 0.5) * 0.25);
    geo.computeBoundingBox();
    geo.translate(0, -geo.boundingBox.min.y, 0);
    const m = new THREE.Mesh(geo, scrapMats[k % 2]);
    const x = cx + (R() - 0.5) * 0.8, z = wz - 0.1 - R() * 0.45;
    P.add(m, x, z, 0.003, R() * Math.PI * 2);
  }

  // the dust that came down with it, and the shadow round each piece
  const W = 1.6, H = 0.8;
  const tex = canvasTex(512, 256, (g, w, h) => {
    const px = (x) => ((x - (cx - W / 2)) / W) * w, py = (z) => ((z - (wz - H)) / H) * h;
    const D = rng(4467);
    g.clearRect(0, 0, w, h);
    // a pale fan from the foot of the gap
    for (let i = 0; i < 14; i++) {
      const x = px(cx + (D() - 0.5) * 0.7), y = py(wz - Math.pow(D(), 1.3) * 0.5), r = 30 + D() * 70;
      const gr = g.createRadialGradient(x, y, 0, x, y, r);
      gr.addColorStop(0, `rgba(236,234,226,${0.1 + D() * 0.1})`);
      gr.addColorStop(1, 'rgba(236,234,226,0)');
      g.fillStyle = gr;
      g.beginPath();
      g.ellipse(x, y, r * (1 + D() * 0.6), r * 0.6, D() * 3, 0, Math.PI * 2);
      g.fill();
    }
    // grit, thicker near the wall
    for (let i = 0; i < 900; i++) {
      const x = px(cx + (D() - 0.5) * (0.5 + D() * 0.6)), y = py(wz - Math.pow(D(), 2.2) * 0.6);
      g.fillStyle = `rgba(240,238,230,${0.06 + D() * 0.2})`;
      g.fillRect(x, y, 1 + D(), 1 + D());
    }
    // contact shadows
    for (const [x, z, r] of prints) {
      const gr = g.createRadialGradient(px(x), py(z), 0, px(x), py(z), (r * 1.15 * w) / W);
      gr.addColorStop(0, 'rgba(0,0,0,0.3)');
      gr.addColorStop(0.75, 'rgba(0,0,0,0.22)');
      gr.addColorStop(1, 'rgba(0,0,0,0)');
      g.fillStyle = gr;
      g.fillRect(0, 0, w, h);
    }
  });
  const dust = new THREE.Mesh(new THREE.PlaneGeometry(W, H), mats.decal(tex, null, { normal: [0, 1, 0], gloss: 0 }));
  dust.rotation.x = -Math.PI / 2;
  P.add(dust, cx, wz - H / 2, 0.002, 0);
}

/** the zone's props: called from Props.build() */
export function buildCopyProps(P) {
  const lv = P.level, mats = P.mats;
  const R = rng(1996);

  // --- the grille at the duct's mouth -----------------------------------------
  const gf = lv.feature('grille');
  if (gf) {
    const g = new THREE.Group();
    let model = null;
    if (P.models.vent_grille) {
      // (the model lies flat: stand it up in the mouth, its face to the room)
      model = P.make('vent_grille');
      model.rotation.x = Math.PI / 2;
      model.position.set(0, 0.3, 0);
      model.scale.set(1.15, 1, 1.3);
      g.add(model);
    } else {
      const m = mats.dynamic(null, { rough: 0.5 });
      m.uniforms.uColor.value.setRGB(0.5, 0.51, 0.5);
      const frame = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.6, 0.025), m);
      frame.position.set(0, 0.3, 0);
      g.add(frame);
      const slat = new THREE.BoxGeometry(0.66, 0.02, 0.04);
      const sm = mats.dynamic(null, { rough: 0.6 });
      sm.uniforms.uColor.value.setRGB(0.36, 0.37, 0.37);
      frame.visible = false;
      for (let i = 0; i < 9; i++) {
        const s = new THREE.Mesh(slat, sm);
        s.position.set(0, 0.05 + i * 0.062, 0);
        s.rotation.x = 0.6;
        g.add(s);
      }
      for (const x of [-0.34, 0.34]) {
        const side = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.6, 0.04), sm);
        side.position.set(x, 0.3, 0);
        g.add(side);
      }
    }
    // the group's local +z faces the room (the feature's normal); it tips
    // over about its bottom edge (local x, after the yaw)
    g.rotation.order = 'YXZ';
    const it = P.add(g, gf.pos[0] - 0.02, gf.pos[1], 0, faceYaw(gf.normal[0], gf.normal[1]));
    P.grille = { g, f: gf, it, t: -1 };
    P.interactables.push({ id: 'grille', grille: true, x: gf.pos[0] - 0.35, z: gf.pos[1], y: 0.3, r: 1.3, prompt: 'push' });
  }

  // --- the loose sheet in the wall, the TV's light at its edges ---------------------
  // A sheet of the room's own painted drywall, its joint tape torn, the top
  // pulled a few centimetres out of the wall: blue light flickers round its
  // top and its left edge. Pushed, it falls away flat into the dark.
  const pf = lv.feature('panel');
  if (pf) {
    const w = pf.z[1] - pf.z[0], h = pf.h;
    const front = mats.dynamic(null, { rough: 0.9 });
    front.uniforms.uMap.value = paintedSheetTexture(43);
    front.uniforms.uHasMap.value = 1;
    front.uniforms.uColor.value.setRGB(1.38, 1.37, 1.33);
    const back = mats.dynamic(null, { rough: 0.95 });
    back.uniforms.uMap.value = drywallTexture(41);
    back.uniforms.uHasMap.value = 1;
    back.uniforms.uColor.value.setRGB(1, 1, 1);
    const edge = mats.dynamic(null, { rough: 0.95 });
    edge.uniforms.uColor.value.setRGB(0.62, 0.6, 0.55);
    // BoxGeometry faces: +x, -x, +y, -y, +z (the store side), -z (the room's)
    const sheet = new THREE.Mesh(new THREE.BoxGeometry(w - 0.03, h - 0.02, 0.0125), [edge, edge, edge, edge, back, front]);
    // it has come away from the wall along one side (about 12 cm, swung on
    // the other side's screws); pushed, it swings back and falls away from
    // you, about its bottom edge
    sheet.position.set(w / 2 - 0.015, (h - 0.02) / 2, 0.006);
    const pivot = new THREE.Group();    // the bottom edge: the fall
    pivot.add(sheet);
    pivot.position.set(-w / 2 + 0.015, 0, 0);
    const swing = new THREE.Group();    // the screwed side: the swing
    swing.add(pivot);
    const open = 0.1;
    swing.rotation.y = open;
    const lean = -0.008;
    pivot.rotation.x = lean;
    const g = new THREE.Group();
    g.add(swing);
    // light through the gaps: a hot line in the gap and its glow on the wall
    // round it, both from the advert's own flicker
    const emit = new THREE.Color(0, 0, 0);
    const glowMat = new THREE.MeshBasicMaterial({
      map: panelGlowTexture(), color: emit, transparent: true, depthWrite: false,
      blending: THREE.AdditiveBlending, toneMapped: false,
    });
    const gw = w + 0.5, gh = h + 0.32;
    const glow = new THREE.Mesh(new THREE.PlaneGeometry(gw, gh), glowMat);
    // (the plane faces the sign room: the group's -z)
    glow.rotation.y = Math.PI;
    glow.position.set(0, h / 2 + 0.06, -0.03);
    glow.renderOrder = 3;
    g.add(glow);
    // the group's +z points into the store copy (away from you)
    const [nx, nz] = pf.normal;
    P.add(g, pf.x + nx * 0.07, pf.pos[1], 0, faceYaw(-nx, -nz));
    P.panel = { g, pivot, swing, open, sheet, f: pf, emit, glow, lean, t: -1 };
    P.interactables.push({ id: 'panel', panel: true, x: pf.x + nx * 0.35, z: pf.pos[1], y: 1.2, r: 1.5, prompt: 'push' });
  }

  // --- the crack: ragged board edges on both faces, a hairline up the wall ----------
  const kf = lv.feature('crack');
  if (kf) {
    const [cx0, cx1] = kf.x, wz = kf.pos[1], T2 = 0.075;
    const PAINT = [216, 214, 204], GYPS = [176, 172, 160], BLOCK = [168, 166, 158], BCORE = [118, 116, 108];
    const strip = (tex, w, h, x, y, z, faceN, normal) => {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mats.decal(tex, null, { normal, gloss: 0 }));
      m.material.uniforms.uDecalN.value.set(...normal);
      P.add(m, x, z, y, faceN);
      return m;
    };
    // store side (faces -z: picture +u runs to world -x)
    const zs = wz - T2 - 0.004;
    strip(crackEdgeTexture(501, 'side', 1, PAINT, GYPS), 0.24, 2.1, cx1 - 0.04, 1.05, zs, Math.PI, [0, 0, -1]);
    strip(crackEdgeTexture(502, 'side', -1, PAINT, GYPS), 0.24, 2.1, cx0 + 0.04, 1.05, zs, Math.PI, [0, 0, -1]);
    strip(crackEdgeTexture(503, 'top', 1, PAINT, GYPS), 0.64, 0.32, (cx0 + cx1) / 2, 1.9, zs, Math.PI, [0, 0, -1]);
    strip(hairlineTexture(504), 0.1, 1.0, (cx0 + cx1) / 2 + 0.03, 2.5, zs - 0.001, Math.PI, [0, 0, -1]);
    // corridor side (faces +z: +u runs to world +x)
    const zc = wz + T2 + 0.004;
    strip(crackEdgeTexture(505, 'side', 1, BLOCK, BCORE), 0.24, 2.1, cx0 + 0.04, 1.05, zc, 0, [0, 0, 1]);
    strip(crackEdgeTexture(506, 'side', -1, BLOCK, BCORE), 0.24, 2.1, cx1 - 0.04, 1.05, zc, 0, [0, 0, 1]);
    strip(crackEdgeTexture(507, 'top', 1, BLOCK, BCORE), 0.64, 0.32, (cx0 + cx1) / 2, 1.9, zc, 0, [0, 0, 1]);
    // the broken board on the carpet, store side
    buildRubble(P, (cx0 + cx1) / 2, wz - T2);
  }

  // --- the TV on its cart: the store's advert ---------------------------------------
  const tf = lv.feature('tv');
  if (tf) {
    const tv = P.make('tv', [0.6, 1.3, 0.46, 0x333333]);
    P.advert = new Advert();
    const emit = new THREE.Color(1, 1, 1);
    let screenMat = null;
    tv.traverse((o) => {
      if (o.isMesh && o.material && /screen/.test(o.material.name || '')) {
        screenMat = mats.dynamic(null, { rough: 0.1, emissive: emit });
        screenMat.uniforms.uColor.value.setRGB(0.02, 0.02, 0.02);
        screenMat.uniforms.uEmMap.value = P.advert.tex;
        screenMat.uniforms.uHasEmMap.value = 1;
        // (a canvas: v runs up, the model's v down)
        screenMat.uniforms.uEmFlipY.value = 1;
        o.material = screenMat;
      }
    });
    // (the model faces -Y in Blender = +Z here; this zone's feature yaw is the
    // model's own: its screen faces (sin yaw, cos yaw), towards the loose sheet)
    P.add(tv, tf.pos[0], tf.pos[1], 0, tf.yaw);
    const L = (lv.layout.lights || []).find((l) => l.kind === 'tv' && l.circuit === 'tv');
    const f = L && lv.lights.fixtures[L.id];
    P.tvCopy = { obj: tv, x: tf.pos[0], z: tf.pos[1], emit, f, on: 1 };
  }

  // --- Marta's radio, her last note beside it ---------------------------------------
  const rf = lv.feature('radio');
  if (rf) {
    const radio = P.make('radio_portable', [0.3, 0.18, 0.1, 0x9a9a9a]);
    const dial = new THREE.Color(0, 0, 0);
    radio.traverse((o) => {
      if (o.isMesh && o.material && /radio_dial/.test(o.material.name || '')) {
        const m = mats.dynamic(null, { emissive: dial });
        m.uniforms.uColor.value.setRGB(0.5, 0.42, 0.3);
        o.material = m;
      }
    });
    P.add(radio, rf.pos[0], rf.pos[1], rf.y ?? 0.78, rf.yaw ?? 0);
    P.radio = { obj: radio, x: rf.pos[0], z: rf.pos[1], y: (rf.y ?? 0.78) + 0.12, dial, on: 1 };
    P.interactables.push({ id: 'radio', radio: true, x: rf.pos[0], z: rf.pos[1], y: (rf.y ?? 0.78) + 0.1, r: 1.6, prompt: 'listen' });
    if (rf.note) {
      const nx = rf.pos[0] + 0.32, nz = rf.pos[1] + 0.18;
      const sheet = P.addNote(rf.note, nx, nz, (rf.y ?? 0.78) + 0.004, (rf.yaw ?? 0) + 0.3);
      P.interactables.push({ id: rf.note, note: rf.note, x: nx, z: nz, y: (rf.y ?? 0.78), r: 1.6, prompt: 'read', sheet });
    }
  }

  // --- the storefront doors' glass (brick right behind it) ---------------------------
  // (unlit glass: kept dim, or its smudges glow in the dark store)
  addGlass(P, lv, { seed: 61, opacity: 0.18, color: [0.16, 0.17, 0.18] });

  // --- the wall phone by the fire door --------------------------------------------
  const wp = lv.feature('wall_phone');
  if (wp) {
    P.wallPhone = { x: wp.pos[0], y: wp.pos[1], z: wp.pos[2] };
    P.interactables.push({ id: 'wall_phone', x: wp.pos[0], z: wp.pos[2], y: wp.pos[1], r: 1.5, prompt: 'answer' });
  }

  // --- the room at the end: its TV shows whatever the game gives it ------------------
  const ef = lv.feature('epilogue');
  if (ef) {
    const it = P.items.find((x) => x.zoneProp && x.zoneProp.model === 'tv_stand');
    const emit = new THREE.Color(0, 0, 0);
    let screen = null;
    if (it) it.obj.traverse((o) => {
      if (o.isMesh && o.material && /screen/.test(o.material.name || '')) screen = o;
    });
    if (screen) {
      const m = mats.dynamic(null, { rough: 0.08, emissive: emit });
      m.uniforms.uColor.value.setRGB(0.02, 0.02, 0.02);
      screen.material = m;
    }
    const L = (lv.layout.lights || []).find((l) => l.kind === 'tv' && l.circuit === 'ep_tv');
    const f = L && lv.lights.fixtures[L.id];
    P.endTv = {
      f: ef, screen, emit, fixture: f,
      show(tex, k = 1) {
        if (!screen) return;
        screen.material.uniforms.uEmMap.value = tex;
        screen.material.uniforms.uHasEmMap.value = tex ? 1 : 0;
        // (a render target or a canvas: v runs up, the model's v down)
        screen.material.uniforms.uEmFlipY.value = 1;
        emit.setRGB(1.4 * k, 1.45 * k, 1.5 * k);
      },
    };
  }

  // the advert's words (Props.writeNotes, strings[lang].advert)
  P.writeAdvert = (L) => P.advert && P.advert.setText(L);

  P.zoneUpdate = (dt, t) => copyUpdate(P, dt, t);
}

/** per frame: the grille and the sheet falling, the advert, the radio's dial */
function copyUpdate(P, dt, t) {
  const gr = P.grille;
  if (gr && gr.t >= 0 && gr.t < 1.5) {
    // pushed: it tips over outwards and lands flat on the carpet
    gr.t += dt;
    const k = Math.min(1, gr.t / 0.55);
    // (about its bottom edge, the top towards the room; a little bounce)
    const a = k * k * (Math.PI / 2);
    gr.g.rotation.x = a - (k >= 1 ? Math.max(0, Math.sin((gr.t - 0.55) * 18) * 0.06 * Math.exp(-(gr.t - 0.55) * 8)) : 0);
    gr.g.position.y = Math.sin(a) * 0.015;
  }
  const pn = P.panel;
  if (pn) {
    if (pn.t >= 0 && pn.t < 2) {
      // pushed: the sheet falls away into the dark, flat on its face
      pn.t += dt;
      const k = Math.min(1, pn.t / 0.9);
      // back flat into the wall first, then over
      pn.swing.rotation.y = pn.open * Math.max(0, 1 - pn.t / 0.22);
      const kf = Math.max(0, (pn.t - 0.12) / 0.85);
      const k2 = Math.min(1, kf);
      pn.pivot.rotation.x = pn.lean + (k2 * k2) * (Math.PI / 2 - 0.02 - pn.lean);
    }
    // the TV's light at its edges while it stands
    const tv = P.tvCopy;
    const b = tv && tv.on > 0 && P.advert ? P.advert.light * (0.7 + 0.3 * Math.sin(t * 13.0) * Math.sin(t * 3.1)) : 0;
    const s = pn.t < 0 ? 1 : Math.max(0, 1 - pn.t * 3);
    const k = 2.4 * b * s;
    pn.emit.setRGB(0.5 * k, 0.62 * k, 1.0 * k);
    // (a material copies its colour when made: set it on the material)
    pn.glow.material.color.copy(pn.emit);
    pn.glow.visible = s > 0.01;
  }
  if (P.advert && P.tvCopy && P.tvCopy.on > 0) {
    P.advert.update(dt);
    const k = P.tvCopy.on * (0.85 + P.advert.light * 0.4);
    P.tvCopy.emit.setRGB(1.3 * k, 1.35 * k, 1.45 * k);
    // its light on the room follows the picture (each card, the roll bar)
    if (P.tvCopy.f) P.level.lights.setFixture(P.tvCopy.f, P.tvCopy.on * (0.55 + 0.45 * P.advert.light));
  } else if (P.tvCopy) P.tvCopy.emit.setRGB(0, 0, 0);
  if (P.radio) {
    const on = P.radio.on;
    P.radio.dial.setRGB(0.9 * on, 0.55 * on, 0.18 * on);
  }
}
