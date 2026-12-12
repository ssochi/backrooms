// Handwritten pages drawn on a canvas, glyph by glyph, the way a hand writes:
// lines wander and slope, letters lean and change size, the pen presses
// harder on some strokes and skips on others, and mistakes get scratched out.
// The paper gets its rules, torn edge, fold creases, dirt and age here; its
// fibre and crumple come from scanned maps in the paper shader.
//
// Markup in note text:
//   ~~words~~   crossed out          **words**   pressed hard / bigger
//   __words__   underlined           >>text      pushed right (a signature)
//   leading spaces indent the line (about 1 em per 3 spaces)
import { rng } from '../core/util.js';
import { url } from '../core/assets.js';

export const HAND_FONTS = {
  'Reenie Beanie': 'fonts/hand/ReenieBeanie.woff2',
  Caveat: 'fonts/hand/Caveat.woff2',
  'Long Cang': 'fonts/hand/LongCang.woff2',
};

// Writers. em: font size as a fraction of the line pitch; track: extra
// letter spacing (em); slant: rightward lean; rise: average line slope;
// wobble scales all the jitter; press is the average ink density.
export const HANDS = {
  // M.: hurried blue ballpoint, big loose letters, lines drifting upward
  m: {
    font: { en: 'Reenie Beanie', zh: 'Long Cang' },
    em: { en: 1.22, zh: 0.8 },
    track: { en: -0.035, zh: 0.02 },
    ink: [22, 33, 96],
    press: 0.9,
    wobble: 1.0,
    slant: 0.06,
    rise: -0.012,
  },
  // Dan: black felt-tip, smaller, steadier, mostly level
  d: {
    font: { en: 'Caveat', zh: 'Long Cang' },
    em: { en: 1.0, zh: 0.72 },
    track: { en: 0.0, zh: 0.04 },
    ink: [18, 18, 20],
    press: 1.0,
    wobble: 0.6,
    slant: 0.0,
    rise: 0.002,
  },
  // Gerry, the store manager: cheap black-blue ballpoint, small, neat, leaning
  g: {
    font: { en: 'Caveat', zh: 'Long Cang' },
    em: { en: 0.9, zh: 0.66 },
    track: { en: 0.012, zh: 0.03 },
    ink: [28, 30, 52],
    press: 0.82,
    wobble: 0.42,
    slant: 0.14,
    rise: -0.004,
  },
};

// Paper stock, in metres. pitch is the writer's line spacing on that stock
// (people ignore the rules when they are scared and in a hurry).
export const PAPERS = {
  // college-ruled spiral notebook page, torn out along the spiral
  notebook: {
    w: 0.203,
    h: 0.267,
    px: 1100,
    color: [236, 233, 222],
    rule: 0.0071,
    ruleTop: 0.034,
    ruleColor: [96, 140, 205, 0.5],
    margin: 0.032,
    marginColor: [205, 84, 84, 0.55],
    edge: 'spiral',
    pitch: 0.0112,
    textTop: 0.026,
    textLeft: 0.036,
    textRight: 0.008,
    folds: 'quarter',
  },
  // 5x3 index card, lined, red header rule
  card: {
    w: 0.127,
    h: 0.0762,
    px: 1100,
    color: [242, 240, 232],
    rule: 0.0063,
    ruleTop: 0.0185,
    ruleColor: [110, 150, 210, 0.42],
    headColor: [210, 90, 90, 0.6],
    edge: 'clean',
    pitch: 0.0066,
    textTop: 0.0118,
    textLeft: 0.007,
    textRight: 0.005,
    folds: null,
    tape: true,
  },
  // a sheet of copier paper from an office, folded in four
  office: {
    w: 0.216,
    h: 0.279,
    px: 1100,
    color: [240, 240, 235],
    edge: 'clean',
    pitch: 0.0106,
    textTop: 0.024,
    textLeft: 0.022,
    textRight: 0.016,
    folds: 'quarter',
  },
  // the blank first page of a hardback, torn out along the binding: book
  // paper, no lines, cut clean on three sides
  flyleaf: {
    w: 0.152,
    h: 0.228,
    px: 1100,
    color: [233, 225, 204],
    edge: 'torn_left',
    pitch: 0.0094,
    textTop: 0.02,
    textLeft: 0.019,
    textRight: 0.011,
    folds: 'quarter',
  },
};

const loading = new Map();
/** load a handwriting font face (cached); resolves even if it fails */
export function loadHandFont(family) {
  if (!loading.has(family)) {
    const file = HAND_FONTS[family];
    const p = file
      ? new FontFace(family, `url(${url(file)})`)
          .load()
          .then((f) => {
            document.fonts.add(f);
            return true;
          })
          .catch((e) => {
            console.warn('hand font', family, e);
            return false;
          })
      : Promise.resolve(false);
    loading.set(family, p);
  }
  return loading.get(family);
}

export function loadHandsFor(lang, hands = Object.keys(HANDS)) {
  return Promise.all(hands.map((h) => loadHandFont(HANDS[h].font[lang] || HANDS[h].font.en)));
}

// ------------------------------------------------------------------ markup
function parseLine(raw) {
  let right = false;
  let s = raw;
  if (s.startsWith('>>')) {
    right = true;
    s = s.slice(2);
  }
  const lead = s.length - s.trimStart().length;
  s = s.trimStart();
  const segs = [];
  const re = /(~~(.+?)~~|\*\*(.+?)\*\*|__(.+?)__)/g;
  let last = 0;
  let m;
  while ((m = re.exec(s))) {
    if (m.index > last) segs.push({ t: s.slice(last, m.index) });
    if (m[2] !== undefined) segs.push({ t: m[2], strike: true });
    else if (m[3] !== undefined) segs.push({ t: m[3], bold: true });
    else segs.push({ t: m[4], under: true });
    last = re.lastIndex;
  }
  if (last < s.length) segs.push({ t: s.slice(last) });
  return { segs, indent: lead / 3, right };
}

// closing punctuation never starts a line: it squeezes in at the end instead
const CLOSING = /^[，。、；：？！）」』】》〉,.;:?!)\]]+$/;
const isCJK = (ch) => /[⺀-鿿豈-﫿＀-￯　-〿]/.test(ch);

// break a segment list into words/glyph runs that may wrap
function tokens(segs) {
  const out = [];
  for (const sg of segs) {
    const parts = sg.t.match(/[⺀-鿿豈-﫿＀-￯　-〿]|\s+|[^\s⺀-鿿豈-﫿＀-￯　-〿]+/g) || [];
    for (const p of parts) out.push({ t: p, seg: sg, space: /^\s+$/.test(p) });
  }
  return out;
}

// gaussian-ish random in about [-1, 1]
const gauss = (R) => (R() + R() + R() - 1.5) / 1.5;

// ------------------------------------------------------------------ paper
function drawPaper(g, P, W, H, ppm, R) {
  const [r0, g0, b0] = P.color;
  g.fillStyle = `rgb(${r0},${g0},${b0})`;
  g.fillRect(0, 0, W, H);
  // uneven tone: big faint blotches (sizing, age, handling)
  for (let i = 0; i < 26; i++) {
    const x = R() * W, y = R() * H, rad = (0.2 + R() * 0.5) * W;
    const dark = R() < 0.6;
    const a = 0.018 + R() * 0.03;
    const gr = g.createRadialGradient(x, y, 0, x, y, rad);
    gr.addColorStop(0, dark ? `rgba(120,100,60,${a})` : `rgba(255,255,250,${a})`);
    gr.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = gr;
    g.fillRect(0, 0, W, H);
  }
  // edges yellow and grey a little
  const eg = g.createRadialGradient(W / 2, H / 2, Math.min(W, H) * 0.35, W / 2, H / 2, Math.hypot(W, H) * 0.56);
  eg.addColorStop(0, 'rgba(0,0,0,0)');
  eg.addColorStop(1, 'rgba(150,120,70,0.10)');
  g.fillStyle = eg;
  g.fillRect(0, 0, W, H);
  // rules
  if (P.rule) {
    const [rr, rg, rb, ra] = P.ruleColor;
    for (let y = P.ruleTop; y < P.h - P.rule * 0.4; y += P.rule) {
      const py = y * ppm;
      g.strokeStyle = `rgba(${rr},${rg},${rb},${ra * (0.85 + R() * 0.15)})`;
      g.lineWidth = Math.max(1, ppm * 0.00022);
      g.beginPath();
      g.moveTo(0, py);
      g.lineTo(W, py + (R() - 0.5) * 0.6);
      g.stroke();
    }
  }
  if (P.margin) {
    const [mr, mg, mb, ma] = P.marginColor;
    g.strokeStyle = `rgba(${mr},${mg},${mb},${ma})`;
    g.lineWidth = Math.max(1, ppm * 0.00028);
    g.beginPath();
    g.moveTo(P.margin * ppm, 0);
    g.lineTo(P.margin * ppm + 0.6, H);
    g.stroke();
  }
  if (P.headColor) {
    const [hr, hg, hb, ha] = P.headColor;
    g.strokeStyle = `rgba(${hr},${hg},${hb},${ha})`;
    g.lineWidth = Math.max(1, ppm * 0.0003);
    g.beginPath();
    g.moveTo(0, (P.ruleTop - P.rule) * ppm);
    g.lineTo(W, (P.ruleTop - P.rule) * ppm);
    g.stroke();
  }
}

function drawFolds(g, P, W, H, ppm) {
  if (P.folds !== 'quarter') return;
  // a fold leaves a crushed fibre line: a light ridge with a soft dark side
  const crease = (x0, y0, x1, y1, nx, ny) => {
    for (const [o, c] of [
      [0, 'rgba(255,255,250,0.35)'],
      [1.6, 'rgba(90,80,60,0.10)'],
      [-1.4, 'rgba(90,80,60,0.05)'],
    ]) {
      g.strokeStyle = c;
      g.lineWidth = 1.4;
      g.beginPath();
      g.moveTo(x0 + nx * o, y0 + ny * o);
      g.lineTo(x1 + nx * o, y1 + ny * o);
      g.stroke();
    }
  };
  crease(W * 0.502, 0, W * 0.497, H, 1, 0);
  crease(0, H * 0.495, W, H * 0.505, 0, 1);
}

function drawDirt(g, P, W, H, ppm, R) {
  // thumb smudges near the edges where the page was held
  for (let i = 0; i < 5; i++) {
    const side = R() < 0.5;
    const x = side ? R() * W * 0.18 : W - R() * W * 0.18;
    const y = H * (0.55 + R() * 0.45);
    const rx = ppm * (0.006 + R() * 0.006);
    g.save();
    g.translate(x, y);
    g.rotate(R() * Math.PI);
    g.scale(1, 0.62);
    const gr = g.createRadialGradient(0, 0, 0, 0, 0, rx);
    gr.addColorStop(0, `rgba(70,62,50,${0.05 + R() * 0.05})`);
    gr.addColorStop(1, 'rgba(70,62,50,0)');
    g.fillStyle = gr;
    g.beginPath();
    g.arc(0, 0, rx, 0, Math.PI * 2);
    g.fill();
    g.restore();
  }
  // a dried cup ring, sometimes: a faint tinted disc with a darker tide
  // line at its edge that wobbles, thickens and thins, and breaks off
  if (R() < 0.45) {
    const x = W * (0.25 + R() * 0.6), y = H * (0.62 + R() * 0.3), rad = ppm * (0.03 + R() * 0.01);
    g.save();
    const gr = g.createRadialGradient(x, y, rad * 0.15, x, y, rad);
    gr.addColorStop(0, 'rgba(150,118,66,0)');
    gr.addColorStop(0.8, 'rgba(150,118,66,0.03)');
    gr.addColorStop(1, 'rgba(150,118,66,0)');
    g.fillStyle = gr;
    g.beginPath();
    g.arc(x, y, rad, 0, Math.PI * 2);
    g.fill();
    const p1 = R() * 6.28, p2 = R() * 6.28, gapA = R() * 6.28, gapW = 0.5 + R() * 1.1;
    const N = 260, dab = ppm * 0.0007;
    for (let i = 0; i < N; i++) {
      const a = (i / N) * Math.PI * 2;
      const wob = 1 + 0.03 * Math.sin(3 * a + p1) + 0.012 * Math.sin(8 * a + p2);
      const dg = Math.abs(((a - gapA + Math.PI * 3) % (Math.PI * 2)) - Math.PI);
      const al = (0.05 + 0.045 * Math.sin(2 * a + p2)) * Math.min(1, Math.max(0, (dg - gapW * 0.4) / (gapW * 0.6)));
      if (al <= 0.004) continue;
      g.fillStyle = `rgba(128,98,52,${al.toFixed(3)})`;
      g.beginPath();
      g.arc(x + Math.cos(a) * rad * wob, y + Math.sin(a) * rad * wob, dab * (0.7 + 0.6 * R()), 0, Math.PI * 2);
      g.fill();
    }
    g.restore();
  }
}

// paper outline (alpha): torn spiral edge on top, or a clean card
function paperMask(g, P, W, H, ppm, R) {
  g.save();
  g.globalCompositeOperation = 'destination-in';
  g.fillStyle = '#000';
  g.beginPath();
  if (P.edge === 'spiral') {
    // torn out along the perforation: a wandering, fibrous tear; between the
    // spiral holes little tabs of paper stayed on, some whole, some torn off
    const hole = 0.00635 * ppm;
    const base = 0.0052 * ppm;
    const tabs = [];
    for (let i = 0; i <= Math.ceil(W / hole); i++) tabs.push(R() < 0.6 ? (0.35 + R() * 0.65) * base * 0.75 : R() * base * 0.15);
    let wander = 0;
    g.moveTo(0, base + 6);
    for (let x = 0; x <= W; x += 1.5) {
      wander += (R() - 0.5) * 0.9;
      wander *= 0.985;
      const i = Math.floor(x / hole);
      const ph = (x % hole) / hole;
      const lip = ph > 0.18 && ph < 0.82 ? tabs[i] * Math.min(1, Math.min(ph - 0.18, 0.82 - ph) * 9) : 0;
      const fibre = (R() - 0.5) * 2.2 + (R() < 0.04 ? R() * 4 : 0);
      g.lineTo(x, base - lip + wander + fibre + Math.sin(x * 0.006) * 2.5);
    }
    g.lineTo(W, H);
    g.lineTo(0, H);
  } else if (P.edge === 'torn_left') {
    // torn out of a book along the gutter: a soft fibrous tear down the left
    // side that wanders in and out, a corner that went with it
    let wander = 0;
    const base = 0.004 * ppm;
    g.moveTo(base, 0);
    g.lineTo(W, 0);
    g.lineTo(W, H);
    for (let y = H; y >= 0; y -= 1.5) {
      wander += (R() - 0.5) * 1.1;
      wander *= 0.982;
      const fibre = (R() - 0.5) * 2.4 + (R() < 0.05 ? R() * 5 : 0);
      const bite = y > H * 0.86 ? (y - H * 0.86) / (H * 0.14) * 0.012 * ppm : 0;
      g.lineTo(base + wander + fibre + bite + Math.sin(y * 0.004) * 3, y);
    }
  } else {
    // card: square corners, slightly rounded by handling
    const r = 0.0012 * ppm;
    g.moveTo(r, 0);
    g.lineTo(W - r, 0);
    g.quadraticCurveTo(W, 0, W, r);
    g.lineTo(W, H - r);
    g.quadraticCurveTo(W, H, W - r, H);
    g.lineTo(r, H);
    g.quadraticCurveTo(0, H, 0, H - r);
    g.lineTo(0, r);
    g.quadraticCurveTo(0, 0, r, 0);
  }
  g.closePath();
  g.fill();
  g.restore();
}

function drawTape(g, P, W, H, ppm, R) {
  // two strips of blue painter's tape across the top corners, half on the
  // card, half on the floor (that half is cut away by the paper mask)
  for (const left of [true, false]) {
    const tw = (0.042 + R() * 0.008) * ppm, th = 0.0105 * ppm;
    g.save();
    g.translate(left ? 0.004 * ppm : W - 0.004 * ppm, 0.004 * ppm);
    g.rotate((left ? -1 : 1) * (0.72 + R() * 0.2));
    const path = () => {
      g.beginPath();
      g.moveTo(-tw / 2, -th / 2);
      for (let i = 0; i <= 8; i++) g.lineTo(-tw / 2 + (tw * i) / 8, -th / 2 + (R() - 0.5) * 1.6);
      for (let i = 0; i <= 5; i++) g.lineTo(tw / 2 + (R() - 0.5) * 3.5, -th / 2 + (th * i) / 5);
      for (let i = 8; i >= 0; i--) g.lineTo(-tw / 2 + (tw * i) / 8, th / 2 + (R() - 0.5) * 1.6);
      for (let i = 5; i >= 0; i--) g.lineTo(-tw / 2 + (R() - 0.5) * 3.5, -th / 2 + (th * i) / 5);
      g.closePath();
    };
    path();
    g.fillStyle = 'rgba(78,132,196,0.72)';
    g.fill();
    g.clip();
    // crepe: fine creases across the strip
    for (let x = -tw / 2; x < tw / 2; x += 2 + R() * 3) {
      g.strokeStyle = R() < 0.5 ? 'rgba(255,255,255,0.10)' : 'rgba(20,50,90,0.12)';
      g.lineWidth = 1;
      g.beginPath();
      g.moveTo(x, -th / 2);
      g.lineTo(x + (R() - 0.5) * 2, th / 2);
      g.stroke();
    }
    g.restore();
  }
}

// ------------------------------------------------------------------ writing
function writeText(ink, P, hand, lang, text, W, H, ppm, R, scale = 1) {
  const family = hand.font[lang] || hand.font.en;
  const cjk = lang === 'zh';
  const pitch = P.pitch * ppm * scale;
  const em = pitch * (hand.em[lang] ?? hand.em.en);
  const track = (hand.track[lang] ?? 0) * em;
  const left = P.textLeft * ppm, right = W - P.textRight * ppm;
  const wob = hand.wobble;
  const [ir, ig, ib] = hand.ink;
  ink.fillStyle = `rgb(${ir},${ig},${ib})`;
  ink.strokeStyle = `rgb(${ir},${ig},${ib})`;
  ink.textBaseline = 'alphabetic';
  const fontAt = (k) => `${Math.round(em * k)}px "${family}", ${cjk ? '"Long Cang", ' : ''}cursive`;
  ink.font = fontAt(1);
  const penW = Math.max(1.2, em * 0.055);

  let y = P.textTop * ppm + pitch * 0.85;
  let lineNo = 0;
  const lines = text.split('\n');
  // the hand drifts: margin creeps, lines climb, the writing gets bigger and
  // looser towards the end of the page
  let marginDrift = 0;
  for (const raw of lines) {
    lineNo++;
    if (!raw.trim()) {
      y += pitch * (0.62 + R() * 0.25);
      continue;
    }
    const { segs, indent, right: isRight } = parseLine(raw);
    marginDrift += gauss(R) * 0.0012 * ppm * wob;
    const tok = tokens(segs);
    // measure (for right-aligned signatures)
    let total = 0;
    for (const t of tok) total += ink.measureText(t.t).width + track * t.t.length;
    let x = isRight ? right - total - em * (0.6 + R() * 0.8) : left + marginDrift + indent * em * 0.9;
    const slope = (hand.rise + gauss(R) * 0.008) * wob;
    let lineY = y;
    const x0 = x;
    // a list dash: wrapped lines continue under the text, not under the dash
    const bullet = /^[-–•*]\s/.test(tok.length ? segs[0].t : '');
    const hang = bullet ? ink.measureText('- ').width * 1.1 : 0;
    const loose = 1 + (lineNo / Math.max(1, lines.length)) * 0.06;
    // per-segment geometry for strike/underline
    let segStart = null, segCur = null;
    const finishSeg = () => {
      if (!segCur || segStart === null) return;
      const xs = segStart.x, xe = segCur.x, yb = segCur.y;
      if (segCur.seg.strike) {
        // scratched out: a few hard zig-zag passes
        ink.save();
        ink.lineWidth = penW * 1.25;
        ink.lineJoin = 'round';
        ink.globalAlpha = 0.92;
        const passes = 2 + Math.floor(R() * 2);
        for (let k = 0; k < passes; k++) {
          ink.beginPath();
          const yc = yb - em * (0.24 + R() * 0.12);
          ink.moveTo(xs - em * 0.1, yc + gauss(R) * em * 0.06);
          const steps = Math.max(2, Math.round((xe - xs) / (em * 0.32)));
          for (let i = 1; i <= steps; i++) {
            ink.lineTo(xs + ((xe - xs) * i) / steps + gauss(R) * em * 0.05, yc + (i % 2 ? -1 : 1) * em * (0.07 + R() * 0.08));
          }
          ink.stroke();
        }
        ink.restore();
      } else if (segCur.seg.under) {
        ink.save();
        ink.lineWidth = penW * 1.1;
        ink.lineCap = 'round';
        ink.globalAlpha = 0.9;
        ink.beginPath();
        const yu = yb + em * 0.14;
        ink.moveTo(xs - em * 0.05, yu + gauss(R) * 2);
        ink.quadraticCurveTo((xs + xe) / 2, yu + em * (0.04 + R() * 0.05), xe + em * (0.1 + R() * 0.2), yu - em * 0.03 + gauss(R) * 2);
        ink.stroke();
        ink.restore();
      }
      segStart = null;
      segCur = null;
    };
    for (const t of tok) {
      if (t.seg !== (segCur && segCur.seg)) {
        finishSeg();
      }
      if (t.space) {
        x += ink.measureText(' ').width * (0.85 + R() * 0.5) * t.t.length * loose;
        continue;
      }
      const wordW = ink.measureText(t.t).width + track * t.t.length;
      if (x + wordW > right && x > x0 + em && !CLOSING.test(t.t)) {
        // wrap: the next line starts a little further left than intended
        finishSeg();
        y += pitch * (0.97 + gauss(R) * 0.04);
        lineY = y;
        x = x0 + hang + gauss(R) * em * 0.12;
      }
      if (segStart === null) segStart = { x, y: lineY + slope * (x - x0) };
      const bold = t.seg.bold;
      for (const ch of t.t) {
        const k = (bold ? 1.12 : 1) * (1 + gauss(R) * 0.05 * wob) * (isCJK(ch) ? 1 : loose);
        ink.font = fontAt(k);
        const w = ink.measureText(ch).width;
        const by = lineY + slope * (x - x0) + gauss(R) * pitch * 0.03 * wob + Math.sin(x * 0.011 + lineNo) * pitch * 0.025;
        const rot = gauss(R) * 0.045 * wob;
        ink.save();
        ink.translate(x, by);
        ink.rotate(rot);
        ink.transform(1, 0, -hand.slant - gauss(R) * 0.03 * wob, 1, 0, 0);
        ink.globalAlpha = Math.min(1, (bold ? 1.05 : hand.press) * (0.8 + R() * 0.2));
        ink.fillText(ch, 0, 0);
        if (bold) {
          // pressed hard: the pen went over it twice
          ink.globalAlpha *= 0.85;
          ink.fillText(ch, 0.9, 0.4);
        }
        ink.restore();
        x += w + track + gauss(R) * em * 0.035 * wob;
      }
      segCur = { x, y: lineY + slope * (x - x0), seg: t.seg };
    }
    finishSeg();
    y += pitch * (1 + gauss(R) * 0.05 * wob);
  }
  return y - pitch * 0.55;
}

// ballpoint: uneven flow, tiny skips, a slight bleed into the fibres
function inkTexture(ink, W, H, R) {
  ink.save();
  ink.globalCompositeOperation = 'destination-out';
  for (let i = 0; i < (W * H) / 900; i++) {
    ink.fillStyle = `rgba(0,0,0,${0.12 + R() * 0.3})`;
    const s = 0.6 + R() * 1.6;
    ink.fillRect(R() * W, R() * H, s, s * (0.5 + R()));
  }
  ink.restore();
}

/**
 * Render a note page.
 * spec: { paper: key of PAPERS, hand: key of HANDS, lang, text, seed }
 * returns { canvas, w, h } (metres)
 */
export function renderPage(spec) {
  const P = PAPERS[spec.paper] || PAPERS.notebook;
  const hand = HANDS[spec.hand] || HANDS.m;
  const W = P.px, H = Math.round((P.px * P.h) / P.w), ppm = W / P.w;
  const R = rng(spec.seed || 7);
  const c = document.createElement('canvas');
  c.width = W;
  c.height = H;
  const g = c.getContext('2d');
  drawPaper(g, P, W, H, ppm, R);
  drawFolds(g, P, W, H, ppm);
  drawDirt(g, P, W, H, ppm, R);
  // ink on its own layer, then multiplied into the paper
  const ic = document.createElement('canvas');
  ic.width = W;
  ic.height = H;
  const ink = ic.getContext('2d');
  // write smaller until it fits, like anyone running out of page
  const bottom = H - (P.textBottom ?? 0.006) * ppm;
  const seed = (spec.seed || 7) * 7919;
  for (const scale of [1, 0.93, 0.86, 0.8, 0.74, 0.69, 0.64, 0.6, 0.56]) {
    ink.setTransform(1, 0, 0, 1, 0, 0);
    ink.clearRect(0, 0, W, H);
    if (writeText(ink, P, hand, spec.lang || 'en', spec.text || '', W, H, ppm, rng(seed), scale) <= bottom) break;
  }
  inkTexture(ink, W, H, R);
  g.save();
  g.globalCompositeOperation = 'multiply';
  try {
    g.filter = 'blur(0.45px)';
  } catch (e) {
    /* no canvas filters */
  }
  g.drawImage(ic, 0, 0);
  g.filter = 'none';
  g.globalAlpha = 0.35; // the sharp core of the line on top of the bleed
  g.drawImage(ic, 0, 0);
  g.restore();
  if (P.tape) drawTape(g, P, W, H, ppm, R);
  paperMask(g, P, W, H, ppm, R);
  return { canvas: c, w: P.w, h: P.h, paper: P };
}
