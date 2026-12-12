// A2 set dressing: arrows someone scratched into the wallpaper through the
// lower rooms (a different hand from Dan's tape arrows: gouged with a key or
// a coin, not drawn), and the writing room, whose walls the same person
// covered in marker. Everything is drawn into canvases (no text is typeset
// straight: glyphs go down one at a time, the way a hand writes on a wall).
import * as THREE from 'three';
import { rng } from '../core/util.js';
import { canvasTex } from './props.js';
import { loadHandFont } from '../game/handwriting.js';

const yawOf = (nx, nz) => Math.atan2(nx, nz);
const gauss = (R) => (R() + R() + R() - 1.5) / 1.5;

// ------------------------------------------------------------------ scratches
/** one gouge: a jittery stroke where the top paper tore away (pale core,
 *  a dark lip on one side, a few frayed fibres) */
function gouge(g, R, x0, y0, x1, y1, width) {
  const n = Math.max(4, Math.round(Math.hypot(x1 - x0, y1 - y0) / 7));
  const nx = -(y1 - y0), ny = x1 - x0;
  const L = Math.hypot(nx, ny) || 1;
  const pts = [];
  let drift = 0;
  for (let i = 0; i <= n; i++) {
    const t = i / n;
    drift += gauss(R) * width * 0.35;
    drift *= 0.8;
    const j = drift + gauss(R) * width * 0.25;
    pts.push([x0 + (x1 - x0) * t + (nx / L) * j, y0 + (y1 - y0) * t + (ny / L) * j]);
  }
  // the key skipped: short breaks
  const skip = new Set();
  for (let i = 1; i < n; i++) if (R() < 0.08) skip.add(i);
  const path = (dx, dy) => {
    g.beginPath();
    let pen = false;
    pts.forEach((p, i) => {
      if (skip.has(i)) {
        pen = false;
        return;
      }
      if (!pen) g.moveTo(p[0] + dx, p[1] + dy);
      else g.lineTo(p[0] + dx, p[1] + dy);
      pen = true;
    });
    g.stroke();
  };
  g.lineCap = 'round';
  g.lineJoin = 'round';
  // the torn lip throws a little shadow
  g.strokeStyle = 'rgba(62,50,20,0.6)';
  g.lineWidth = width * 0.7;
  path(width * 0.38, width * 0.5);
  // the brown paper under the print, torn unevenly
  g.strokeStyle = 'rgba(150,136,104,0.92)';
  g.lineWidth = width;
  path(0, 0);
  // a pale torn edge catching the light on the upper side
  g.strokeStyle = 'rgba(214,204,176,0.7)';
  g.lineWidth = width * 0.3;
  path(-width * 0.3, -width * 0.32);
  // where the key bit deeper: grey gypsum, dirty
  g.strokeStyle = 'rgba(120,112,96,0.6)';
  g.lineWidth = width * 0.3;
  path(width * 0.08, width * 0.12);
  // fibres
  g.lineWidth = 1;
  g.strokeStyle = 'rgba(232,226,196,0.7)';
  for (let i = 0; i < n * 1.4; i++) {
    const p = pts[(R() * pts.length) | 0];
    const a = R() * Math.PI * 2, l = width * (0.6 + R() * 1.4);
    g.beginPath();
    g.moveTo(p[0], p[1]);
    g.lineTo(p[0] + Math.cos(a) * l, p[1] + Math.sin(a) * l);
    g.stroke();
  }
}

/** an arrow gouged into the paper; dir 'left' | 'right'; crossed = someone
 *  scratched it out later (it was wrong) */
function scratchArrowTexture(seed, dir, crossed) {
  return canvasTex(384, 224, (g, w, h) => {
    const R = rng(seed);
    g.clearRect(0, 0, w, h);
    const s = dir === 'left' ? -1 : 1;
    const cx = w / 2, cy = h / 2 + gauss(R) * 6;
    const half = w * (0.3 + R() * 0.06);
    const tip = [cx + s * half, cy + gauss(R) * 5];
    const tail = [cx - s * half, cy + gauss(R) * 8];
    const wd = 7 + R() * 3;
    // the shaft, gone over two or three times, never quite on the same line
    const passes = 2 + ((R() * 2) | 0);
    for (let k = 0; k < passes; k++) {
      gouge(g, R, tail[0] + gauss(R) * 10, tail[1] + gauss(R) * 7, tip[0] - s * (6 + R() * 14), tip[1] + gauss(R) * 6, wd * (0.6 + R() * 0.5));
    }
    // the head
    const hl = h * (0.26 + R() * 0.08);
    for (const side of [-1, 1]) {
      for (let k = 0; k < 2; k++) {
        gouge(g, R, tip[0] + gauss(R) * 3, tip[1] + gauss(R) * 3, tip[0] - s * hl * (0.85 + R() * 0.3), tip[1] + side * hl * (0.7 + R() * 0.3), wd * (0.7 + R() * 0.4));
      }
    }
    if (crossed) {
      // scratched out with hard back-and-forth strokes
      const x0 = cx - half * 0.9, x1 = cx + half * 0.9;
      for (let k = 0; k < 5; k++) {
        const t0 = k / 5, t1 = (k + 1) / 5;
        gouge(g, R, x0 + (x1 - x0) * t0, cy - h * 0.3 + gauss(R) * 6, x0 + (x1 - x0) * t1, cy + h * 0.3 + gauss(R) * 6, wd * 0.9);
      }
    }
  });
}

// ------------------------------------------------------------------ marker
const MARKER = { black: [24, 24, 30], red: [150, 22, 20], blue: [26, 38, 96] };

/** a line of marker writing, glyph by glyph, fitted to maxW; returns the x
 *  where it ended. ~~words~~ get scratched out. */
function markerLine(g, R, text, x, y, size, maxW, opts = {}) {
  const fam = opts.family || 'Caveat';
  const col = MARKER[opts.color || 'black'];
  const segs = [];
  text.split(/(~~.+?~~)/).forEach((p) => {
    if (!p) return;
    if (p.startsWith('~~')) segs.push({ t: p.slice(2, -2), strike: true });
    else segs.push({ t: p });
  });
  const font = (k) => `${opts.weight || 600} ${Math.round(size * k)}px "${fam}", "Long Cang", cursive`;
  g.font = font(1);
  let total = 0;
  for (const sg of segs) for (const ch of sg.t) total += g.measureText(ch).width * 1.08 + size * 0.05;
  const k = total > maxW ? maxW / total : 1;
  const em = size * k;
  const slope = gauss(R) * 0.025 + (opts.rise || 0);
  let cx = x;
  const x0 = x;
  g.textBaseline = 'alphabetic';
  for (const sg of segs) {
    const sx = cx;
    for (const ch of sg.t) {
      const kk = k * (1 + gauss(R) * 0.12);
      g.font = font(kk);
      const w = g.measureText(ch).width;
      const by = y + slope * (cx - x0) + gauss(R) * em * 0.07;
      g.save();
      g.translate(cx, by);
      g.rotate(gauss(R) * 0.1);
      g.transform(1, 0, -0.05 - gauss(R) * 0.06, 1, 0, 0);
      // a broad felt tip: the letter is drawn, then gone over (stroked)
      const a = 0.8 + R() * 0.16;
      g.fillStyle = g.strokeStyle = `rgba(${col[0]},${col[1]},${col[2]},${a})`;
      g.lineJoin = 'round';
      g.lineWidth = em * (opts.thin ? 0.02 : 0.045);
      g.shadowColor = `rgba(${col[0]},${col[1]},${col[2]},0.3)`;
      g.shadowBlur = em > 40 ? em * 0.02 : 0;
      g.fillText(ch, 0, 0);
      g.strokeText(ch, 0, 0);
      g.shadowBlur = 0;
      g.globalAlpha = 0.3;
      g.fillText(ch, em * 0.015, em * 0.012);
      g.restore();
      cx += w * (1.0 + gauss(R) * 0.07) + em * 0.035;
    }
    if (sg.strike) {
      g.save();
      g.strokeStyle = `rgba(${col[0]},${col[1]},${col[2]},0.9)`;
      g.lineWidth = em * 0.07;
      g.lineCap = 'round';
      for (let p = 0; p < 2; p++) {
        g.beginPath();
        const yy = y + slope * ((sx + cx) / 2 - x0) - em * (0.26 + R() * 0.1);
        g.moveTo(sx - em * 0.1, yy + gauss(R) * em * 0.05);
        g.lineTo(cx + em * 0.05, yy + gauss(R) * em * 0.08);
        g.stroke();
      }
      g.restore();
    }
  }
  return cx;
}

/** block of writing: lines (first one biggest unless flat) */
function dryStreaks(g, R, w, h, k = 1) {
  // a drying marker leaves streaks along its strokes
  g.save();
  g.globalCompositeOperation = 'destination-out';
  for (let i = 0; i < (w * h) / 1800 * k; i++) {
    g.strokeStyle = `rgba(0,0,0,${0.1 + R() * 0.35})`;
    g.lineWidth = 0.6 + R() * 1.4;
    const x = R() * w, y = R() * h, l = 6 + R() * 26, a = gauss(R) * 0.5;
    g.beginPath();
    g.moveTo(x, y);
    g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l);
    g.stroke();
  }
  g.restore();
}

function writingTexture(lines, opts) {
  const { wpx, hpx, seed } = opts;
  return canvasTex(wpx, hpx, (g, w, h) => {
    const R = rng(seed);
    g.clearRect(0, 0, w, h);
    if (lines.length === 1 && lines[0].includes('\n')) {
      lines = lines[0].split('\n');
      opts = { ...opts, flat: true };
    }
    const n = lines.length;
    const pitch = h / (n + 0.35);
    let y = pitch * 0.95;
    lines.forEach((ln, i) => {
      const big = opts.flat ? 1 : i === 0 ? 1 : 0.72;
      const size = pitch * 0.92 * big;
      const indent = (opts.flat ? R() * 0.06 : i === 0 ? 0.02 : 0.05 + R() * 0.12) * w;
      markerLine(g, R, ln, indent, y, size, w - indent - w * 0.03, opts);
      y += pitch * (0.98 + gauss(R) * 0.06);
    });
    if (opts.under) {
      // underlined twice, hard
      g.strokeStyle = 'rgba(24,24,30,0.85)';
      g.lineWidth = pitch * 0.05;
      g.lineCap = 'round';
      for (let p = 0; p < 2; p++) {
        g.beginPath();
        const yy = pitch * (1.12 + p * 0.1);
        g.moveTo(w * 0.04, yy + gauss(R) * 3);
        g.quadraticCurveTo(w * 0.5, yy + pitch * 0.06, w * (0.9 + R() * 0.07), yy - pitch * 0.04);
        g.stroke();
      }
    }
    dryStreaks(g, R, w, h);
  });
}

/** everything else on the walls: small words, numbers, circles, arrows,
 *  lines crossed out; dense, overlapping, at all angles */
function scribbleTexture(words, seed, lang, wpx, hpx) {
  return canvasTex(wpx, hpx, (g, w, h) => {
    const R = rng(seed);
    g.clearRect(0, 0, w, h);
    const fam = lang === 'zh' ? 'Long Cang' : R() < 0.5 ? 'Reenie Beanie' : 'Caveat';
    const n = 2 + ((R() * 3) | 0);
    for (let i = 0; i < n; i++) {
      const word = words[(R() * words.length) | 0];
      const size = h * (0.22 + R() * 0.2);
      const x = R() * w * 0.4, y = size + R() * (h - size * 1.2);
      g.save();
      g.translate(x, y);
      g.rotate(gauss(R) * 0.18);
      markerLine(g, R, word, 0, 0, size, w - x - 8, { family: fam, weight: 500, thin: true, color: R() < 0.12 ? 'red' : R() < 0.2 ? 'blue' : 'black' });
      g.restore();
    }
    // a circle round something, an arrow, a scribbled-out patch
    g.strokeStyle = 'rgba(24,24,30,0.8)';
    g.lineCap = 'round';
    if (R() < 0.5) {
      g.lineWidth = 2.5;
      g.beginPath();
      const cx = w * (0.2 + R() * 0.6), cy = h * (0.3 + R() * 0.4), rx = w * 0.12, ry = h * 0.16;
      for (let i = 0; i <= 22; i++) {
        const a = (i / 20) * Math.PI * 2;
        const px = cx + Math.cos(a) * rx * (1 + gauss(R) * 0.05), py = cy + Math.sin(a) * ry * (1 + gauss(R) * 0.05);
        if (i) g.lineTo(px, py);
        else g.moveTo(px, py);
      }
      g.stroke();
    }
    if (R() < 0.4) {
      g.lineWidth = 5;
      const x0 = w * (0.1 + R() * 0.6), y0 = h * (0.2 + R() * 0.6);
      g.beginPath();
      for (let i = 0; i < 9; i++) g.lineTo(x0 + i * 7 + gauss(R) * 3, y0 + (i % 2 ? -1 : 1) * h * 0.06);
      g.stroke();
    }
    dryStreaks(g, R, w, h, 0.6);
  });
}

/** a whole wall of smaller writing, round `holes` (wall-local metres: u from
 *  the viewer's left, v up from the floor) */
function coverTexture(words, f, lang) {
  const ppm = 150;
  const wpx = Math.min(4096, Math.round(f.w * ppm)), hpx = Math.min(1024, Math.round(f.h * ppm));
  const top = f.y - (f.base ?? 0) + f.h / 2; // v at the canvas top
  return canvasTex(wpx, hpx, (g, w, h) => {
    const R = rng(f.seed);
    g.clearRect(0, 0, w, h);
    const sx = w / f.w, sy = h / f.h;
    const holes = (f.holes || []).map(([u0, v0, u1, v1]) => [(u0 - f.uoff) * sx, (top - v1) * sy, (u1 - f.uoff) * sx, (top - v0) * sy]);
    const free = (x0, y0, x1, y1) => holes.every(([a, b, c, d]) => x1 < a - 6 || x0 > c + 6 || y1 < b - 6 || y0 > d + 6);
    const famA = lang === 'zh' ? 'Long Cang' : 'Reenie Beanie';
    const famB = lang === 'zh' ? 'Long Cang' : 'Caveat';
    const n = Math.round(f.w * f.h * 7);
    for (let i = 0; i < n; i++) {
      const r = R();
      const size = ppm * (r < 0.7 ? 0.06 + R() * 0.08 : 0.12 + R() * 0.12);
      let text = words[(R() * words.length) | 0];
      if (R() < 0.18) text += '  ' + words[(R() * words.length) | 0] + (R() < 0.5 ? '  ' + words[(R() * words.length) | 0] : '');
      if (R() < 0.08) text = '~~' + text + '~~';
      g.font = `600 ${Math.round(size)}px "${famB}", cursive`;
      const tw = Math.min(w * 0.5, g.measureText(text.replace(/~~/g, '')).width * 1.15 + size * 0.4);
      const x = R() * (w - tw), y = size * 1.1 + R() * (h - size * 1.3);
      if (!free(x, y - size, x + tw, y + size * 0.3)) continue;
      const col = R() < 0.1 ? 'red' : R() < 0.12 ? 'blue' : 'black';
      g.save();
      g.translate(x, y);
      g.rotate(gauss(R) * 0.1);
      markerLine(g, R, text, 0, 0, size, tw, { family: R() < 0.5 ? famA : famB, weight: 500, thin: size < ppm * 0.1, color: col });
      g.restore();
    }
    // tallies, circles, arrows here and there
    g.lineCap = 'round';
    for (let i = 0; i < f.w * 1.2; i++) {
      const x = R() * (w - 80), y = 20 + R() * (h - 60);
      if (!free(x, y, x + 80, y + 40)) continue;
      g.strokeStyle = `rgba(24,24,30,${0.65 + R() * 0.25})`;
      g.lineWidth = 2 + R() * 1.5;
      const kind = R();
      g.beginPath();
      if (kind < 0.5) {
        for (let k = 0; k < 4; k++) {
          g.moveTo(x + k * 9 + gauss(R), y);
          g.lineTo(x + k * 9 + gauss(R) * 2, y + 28);
        }
        if (R() < 0.7) {
          g.moveTo(x - 4, y + 22);
          g.lineTo(x + 34, y + 4);
        }
      } else if (kind < 0.75) {
        const cx = x + 30, cy = y + 18;
        for (let k = 0; k <= 20; k++) {
          const a = (k / 18) * Math.PI * 2;
          const px = cx + Math.cos(a) * 30 * (1 + gauss(R) * 0.06), py = cy + Math.sin(a) * 16 * (1 + gauss(R) * 0.06);
          if (k) g.lineTo(px, py);
          else g.moveTo(px, py);
        }
      } else {
        const s2 = R() < 0.5 ? 1 : -1;
        g.moveTo(x + 40 - s2 * 36, y + 20);
        g.lineTo(x + 40 + s2 * 36, y + 20 + gauss(R) * 4);
        g.moveTo(x + 40 + s2 * 22, y + 8);
        g.lineTo(x + 40 + s2 * 36, y + 20);
        g.lineTo(x + 40 + s2 * 22, y + 32);
      }
      g.stroke();
    }
    dryStreaks(g, R, w, h, 0.5);
  });
}

/** the broken edge round the hole: splintered boards and torn underlay
 *  overhanging the shaft, fading into the carpet */
function holeEdgeTexture(seed, hw, hh, pad) {
  // canvas covers the hole plus `pad` metres on each side
  const ppm = 260;
  const W = Math.round((hw + 2 * pad) * ppm), H = Math.round((hh + 2 * pad) * ppm);
  return canvasTex(W, H, (g, w, h) => {
    const R = rng(seed);
    g.clearRect(0, 0, w, h);
    const x0 = pad * ppm, y0 = pad * ppm, x1 = w - pad * ppm, y1 = h - pad * ppm;
    // the ragged outline of the opening, inside the rectangle (what hangs over it is edge)
    const pts = [];
    const N = 46;
    for (let i = 0; i < N; i++) {
      const t = i / N;
      let x, y;
      if (t < 0.25) [x, y] = [x0 + (x1 - x0) * (t / 0.25), y0];
      else if (t < 0.5) [x, y] = [x1, y0 + (y1 - y0) * ((t - 0.25) / 0.25)];
      else if (t < 0.75) [x, y] = [x1 - (x1 - x0) * ((t - 0.5) / 0.25), y1];
      else [x, y] = [x0, y1 - (y1 - y0) * ((t - 0.75) / 0.25)];
      const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
      const inset = (0.03 + R() * 0.12) * ppm;
      const d = Math.hypot(x - cx, y - cy) || 1;
      pts.push([x - ((x - cx) / d) * inset, y - ((y - cy) / d) * inset]);
    }
    // carpet torn back: a darker, matted band fading out
    const grad = (r0) => {
      g.save();
      g.beginPath();
      g.rect(0, 0, w, h);
      g.moveTo(pts[0][0], pts[0][1]);
      for (const p of pts) g.lineTo(p[0], p[1]);
      g.closePath();
      g.clip('evenodd');
      for (let i = 0; i < 40; i++) {
        const k = i / 40;
        g.strokeStyle = `rgba(60,48,26,${0.045 * (1 - k)})`;
        g.lineWidth = r0 * (1 - k) * 2;
        g.beginPath();
        g.moveTo(pts[0][0], pts[0][1]);
        for (const p of pts) g.lineTo(p[0], p[1]);
        g.closePath();
        g.stroke();
      }
      g.restore();
    };
    grad(pad * ppm * 0.9);
    // the broken board edge (pale, splintered) right at the opening
    g.lineJoin = 'miter';
    g.strokeStyle = 'rgba(150,122,80,0.95)';
    g.lineWidth = 0.035 * ppm;
    g.beginPath();
    g.moveTo(pts[0][0], pts[0][1]);
    for (const p of pts) g.lineTo(p[0] + gauss(R) * 2, p[1] + gauss(R) * 2);
    g.closePath();
    g.stroke();
    g.strokeStyle = 'rgba(40,30,18,0.9)';
    g.lineWidth = 0.012 * ppm;
    g.stroke();
    // splinters sticking out over the hole
    for (let i = 0; i < 26; i++) {
      const p = pts[(R() * pts.length) | 0];
      const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
      const a = Math.atan2(cy - p[1], cx - p[0]) + gauss(R) * 0.5;
      const l = (0.02 + R() * 0.07) * ppm;
      g.strokeStyle = `rgba(${160 + R() * 40},${130 + R() * 30},${88 + R() * 20},0.9)`;
      g.lineWidth = 1.5 + R() * 3;
      g.beginPath();
      g.moveTo(p[0], p[1]);
      g.lineTo(p[0] + Math.cos(a) * l, p[1] + Math.sin(a) * l);
      g.stroke();
    }
    // loose carpet fibres
    g.lineWidth = 1;
    for (let i = 0; i < 400; i++) {
      const p = pts[(R() * pts.length) | 0];
      const a = R() * Math.PI * 2, l = 3 + R() * 10;
      g.strokeStyle = `rgba(${120 + R() * 40},${105 + R() * 30},${60 + R() * 20},0.6)`;
      g.beginPath();
      g.moveTo(p[0] + gauss(R) * 6, p[1] + gauss(R) * 6);
      g.lineTo(p[0] + Math.cos(a) * l, p[1] + Math.sin(a) * l);
      g.stroke();
    }
  });
}

/** text gouged into the paper (no marker left: a key) */
function scratchTextTexture(text, seed, lang) {
  return canvasTex(768, 288, (g, w, h) => {
    const R = rng(seed);
    g.clearRect(0, 0, w, h);
    const fam = lang === 'zh' ? 'Long Cang' : 'Reenie Beanie';
    const size = h * 0.62;
    g.font = `${Math.round(size)}px "${fam}", cursive`;
    const total = g.measureText(text).width;
    const k = Math.min(1, (w * 0.92) / total);
    g.font = `${Math.round(size * k)}px "${fam}", cursive`;
    let x = w * 0.04;
    const y = h * 0.7;
    for (const ch of text) {
      const cw = g.measureText(ch).width;
      g.save();
      g.translate(x, y + gauss(R) * 5);
      g.rotate(gauss(R) * 0.06);
      // shadow lip, then the pale scratch, outlined hard (the key went round twice)
      g.lineJoin = 'round';
      g.strokeStyle = 'rgba(70,58,22,0.5)';
      g.lineWidth = 4;
      g.strokeText(ch, 2, 2.5);
      g.strokeStyle = 'rgba(236,230,204,0.9)';
      g.lineWidth = 3.2;
      g.strokeText(ch, 0, 0);
      g.strokeStyle = 'rgba(250,246,230,0.6)';
      g.lineWidth = 1.2;
      g.strokeText(ch, -0.6, -0.4);
      g.restore();
      x += cw * (1.02 + gauss(R) * 0.05);
    }
  });
}

/** a window, drawn on the wall in marker: four panes, a sun, a hill, a tree */
function windowTexture(seed) {
  return canvasTex(512, 448, (g, w, h) => {
    const R = rng(seed);
    g.clearRect(0, 0, w, h);
    g.lineCap = 'round';
    g.lineJoin = 'round';
    const line = (pts, width, col = 'rgba(24,24,30,0.86)', passes = 2) => {
      for (let p = 0; p < passes; p++) {
        g.strokeStyle = col;
        g.lineWidth = width * (0.85 + R() * 0.3);
        g.beginPath();
        pts.forEach(([x, y], i) => {
          const jx = x + gauss(R) * 2.5, jy = y + gauss(R) * 2.5;
          if (i) g.lineTo(jx, jy);
          else g.moveTo(jx, jy);
        });
        g.stroke();
      }
    };
    const x0 = 40, y0 = 30, x1 = w - 40, y1 = h - 70;
    // the frame, gone over again and again
    line([[x0, y0], [x1, y0], [x1, y1], [x0, y1], [x0, y0]], 7, undefined, 3);
    line([[(x0 + x1) / 2, y0], [(x0 + x1) / 2 + 3, y1]], 6);
    line([[x0, (y0 + y1) / 2], [x1, (y0 + y1) / 2 - 4]], 6);
    // the sill
    line([[x0 - 22, y1 + 18], [x1 + 22, y1 + 14]], 7);
    line([[x0 - 22, y1 + 18], [x0 - 18, y1 + 30], [x1 + 18, y1 + 27], [x1 + 22, y1 + 14]], 4, 'rgba(24,24,30,0.7)', 1);
    // the sun in the top left pane, rays
    const sx = x0 + (x1 - x0) * 0.25, sy = y0 + (y1 - y0) * 0.24, sr = 30;
    const circ = [];
    for (let i = 0; i <= 18; i++) circ.push([sx + Math.cos((i / 18) * Math.PI * 2) * sr, sy + Math.sin((i / 18) * Math.PI * 2) * sr]);
    line(circ, 5);
    for (let i = 0; i < 10; i++) {
      const a = (i / 10) * Math.PI * 2 + R() * 0.2;
      line([[sx + Math.cos(a) * (sr + 9), sy + Math.sin(a) * (sr + 9)], [sx + Math.cos(a) * (sr + 26 + R() * 10), sy + Math.sin(a) * (sr + 26 + R() * 10)]], 4, undefined, 1);
    }
    // a hill across the bottom panes, a tree, two birds
    const hy = y0 + (y1 - y0) * 0.78;
    line([[x0 + 4, hy + 10], [x0 + (x1 - x0) * 0.3, hy - 22], [x0 + (x1 - x0) * 0.62, hy - 6], [x1 - 4, hy - 26]], 5);
    const tx = x0 + (x1 - x0) * 0.72, ty = hy - 10;
    line([[tx, ty], [tx + 2, ty - 46]], 5);
    const crown = [];
    for (let i = 0; i <= 14; i++) crown.push([tx + Math.cos((i / 14) * Math.PI * 2) * 22, ty - 62 + Math.sin((i / 14) * Math.PI * 2) * 18]);
    line(crown, 4);
    for (const [bx, by] of [[x0 + (x1 - x0) * 0.66, y0 + 46], [x0 + (x1 - x0) * 0.8, y0 + 62]]) {
      line([[bx - 12, by - 6], [bx, by + 2], [bx + 12, by - 7]], 4, undefined, 1);
    }
  });
}

/** days, counted on the wall: rows of fives, a few crossed through */
function tallyWallTexture(seed, rows = 5) {
  return canvasTex(640, 300, (g, w, h) => {
    const R = rng(seed);
    g.clearRect(0, 0, w, h);
    g.lineCap = 'round';
    const rh = h / (rows + 0.4);
    let days = 0;
    for (let r = 0; r < rows; r++) {
      let x = 14 + R() * 10;
      const y = rh * (r + 0.25);
      const groups = r === rows - 1 ? 2 + ((R() * 4) | 0) : 8 + ((R() * 3) | 0);
      for (let k = 0; k < groups; k++) {
        const n = r === rows - 1 && k === groups - 1 ? 1 + ((R() * 4) | 0) : 5;
        g.strokeStyle = `rgba(24,24,30,${0.7 + R() * 0.2})`;
        for (let i = 0; i < Math.min(4, n); i++) {
          g.lineWidth = 3 + R() * 1.5;
          g.beginPath();
          g.moveTo(x + i * 11 + gauss(R) * 2, y + R() * 4);
          g.lineTo(x + i * 11 + gauss(R) * 3, y + rh * 0.72 + R() * 4);
          g.stroke();
        }
        if (n === 5) {
          g.beginPath();
          g.moveTo(x - 5, y + rh * 0.62 + gauss(R) * 3);
          g.lineTo(x + 42, y + rh * 0.12 + gauss(R) * 3);
          g.stroke();
        }
        days += n;
        x += 60 + gauss(R) * 4;
        if (x > w - 50) break;
      }
    }
  });
}

/** writing on the floor by the hole, with an arrow into it */
function floorTexture(lines, seed) {
  return canvasTex(640, 640, (g, w, h) => {
    const R = rng(seed);
    g.clearRect(0, 0, w, h);
    const pitch = h * 0.24;
    markerLine(g, R, lines[0] || '', w * 0.04, h * 0.22, pitch, w * 0.92, { color: 'black' });
    markerLine(g, R, lines[1] || '', w * 0.1, h * 0.22 + pitch * 1.02, pitch * 1.08, w * 0.86, { color: 'black' });
    dryStreaks(g, R, w, h * 0.5);
    // the arrow: down the canvas (towards the hole)
    g.strokeStyle = 'rgba(24,24,30,0.88)';
    g.lineCap = 'round';
    g.lineJoin = 'round';
    for (let p = 0; p < 2; p++) {
      g.lineWidth = 11 + R() * 3;
      g.beginPath();
      const ax = w * 0.5 + gauss(R) * 6;
      g.moveTo(ax, h * 0.56);
      g.lineTo(ax + gauss(R) * 8, h * 0.94);
      g.moveTo(ax - w * 0.12, h * 0.8 + gauss(R) * 5);
      g.lineTo(ax + gauss(R) * 4, h * 0.95);
      g.lineTo(ax + w * 0.12, h * 0.79 + gauss(R) * 5);
      g.stroke();
    }
  });
}

// ------------------------------------------------------------------ build
export async function buildA2Props(P) {
  const lv = P.level;
  const mats = P.mats;
  await Promise.all([loadHandFont('Caveat'), loadHandFont('Reenie Beanie'), loadHandFont('Long Cang')]);
  const wallDecal = (tex, w, h, f, y) => {
    const [nx, nz] = f.normal;
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mats.decal(tex, null, { normal: [nx, 0, nz], gloss: 0.05 }));
    P.add(m, f.pos[0] + nx * 0.004, f.pos[1] + nz * 0.004, y, yawOf(nx, nz));
    return m;
  };
  // the arrows
  for (const f of lv.features('scratch_arrow')) {
    wallDecal(scratchArrowTexture(f.seed, f.dir, f.crossed), 0.78, 0.45, f, f.y);
  }
  // his radio on the boxes
  const rf = lv.feature('radio');
  if (rf) P.add(P.make('radio_portable', [0.3, 0.18, 0.1, 0x8a8a88]), rf.pos[0], rf.pos[1], rf.y ?? 0, rf.yaw ?? 0);
  // the broken edge of the hole in the floor
  for (const f of lv.features('floor_hole')) {
    const [x0, z0, x1, z1] = f.rect;
    const pad = 0.32;
    const tex = holeEdgeTexture(4242, x1 - x0, z1 - z0, pad);
    const m = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0 + 2 * pad, z1 - z0 + 2 * pad), mats.decal(tex, null, { gloss: 0.05 }));
    m.rotation.order = 'YXZ';
    m.rotation.x = -Math.PI / 2;
    P.add(m, (x0 + x1) / 2, (z0 + z1) / 2, (f.y ?? 0) + 0.006);
  }
  // the writing room (drawn per language, see writeWallWriting)
  P.wallWriting = lv.features('wall_writing');
  P.wallMeshes = [];
  P.writeWallWriting = async (ww, lang) => {
    for (const m of P.wallMeshes) {
      P.root.remove(m);
      m.material.uniforms.uMap.value.dispose();
      m.material.dispose();
      m.geometry.dispose();
    }
    P.items = P.items.filter((it) => !P.wallMeshes.includes(it.obj));
    P.wallMeshes = [];
    if (!ww) return;
    const fam = lang === 'zh' ? 'Long Cang' : 'Caveat';
    const ppm = 200;
    for (const f of P.wallWriting) {
      const wpx = Math.min(1024, Math.round(f.w * ppm)), hpx = Math.min(1024, Math.round(f.h * ppm));
      let tex = null;
      if (f.kind === 'big') tex = writingTexture([ww.big[f.i] || ''], { wpx, hpx, seed: f.seed, family: fam, under: f.i === 0 });
      else if (f.kind === 'red') tex = writingTexture([ww.red[f.i] || ''], { wpx, hpx, seed: f.seed, family: fam, color: 'red' });
      else if (f.kind === 'scrawl') tex = writingTexture(ww.scrawl[f.i] || [], { wpx, hpx, seed: f.seed, family: fam, flat: true, weight: 500 });
      else if (f.kind === 'scratch') tex = scratchTextTexture(ww.scratch[f.i] || '', f.seed, lang);
      else if (f.kind === 'window') tex = windowTexture(f.seed);
      else if (f.kind === 'tally') tex = tallyWallTexture(f.seed);
      else if (f.kind === 'floor') tex = floorTexture(ww.floor || [], f.seed);
      else if (f.kind === 'scribble') tex = scribbleTexture(ww.words || ['?'], f.seed, lang, wpx, hpx);
      else if (f.kind === 'cover') tex = coverTexture(ww.words || ['?'], f, lang);
      if (!tex) continue;
      let m;
      if (f.kind === 'floor') {
        m = new THREE.Mesh(new THREE.PlaneGeometry(f.w, f.h), mats.decal(tex, null, { gloss: 0.1 }));
        m.rotation.order = 'YXZ';
        m.rotation.x = -Math.PI / 2;
        P.add(m, f.pos[0], f.pos[1], (f.y ?? 0) + 0.004);
        m.rotation.y = f.yaw;
      } else m = wallDecal(tex, f.w, f.h, f, f.y);
      P.wallMeshes.push(m);
    }
  };
}
