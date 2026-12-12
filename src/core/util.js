// Small math / random helpers shared by every module.

export const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
export const lerp = (a, b, t) => a + (b - a) * t;
export const smoothstep = (a, b, v) => {
  const t = clamp((v - a) / (b - a), 0, 1);
  return t * t * (3 - 2 * t);
};
export const damp = (current, target, rate, dt) => lerp(current, target, 1 - Math.exp(-rate * dt));
export const mod = (a, n) => (Number.isFinite(n) ? ((a % n) + n) % n : a);
/** shortest signed difference b - a on a torus of size n (n = Infinity: a
 *  zone that does not wrap) */
export const wrapDelta = (a, b, n) => {
  if (!Number.isFinite(n)) return b - a;
  let d = (b - a) % n;
  if (d > n / 2) d -= n;
  else if (d < -n / 2) d += n;
  return d;
};
export const angleDelta = (a, b) => {
  let d = (b - a) % (Math.PI * 2);
  if (d > Math.PI) d -= Math.PI * 2;
  else if (d < -Math.PI) d += Math.PI * 2;
  return d;
};

/** mulberry32 seeded RNG */
export function rng(seed) {
  let a = seed >>> 0;
  const f = () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  f.range = (lo, hi) => lo + (hi - lo) * f();
  f.int = (lo, hi) => Math.floor(lo + (hi - lo + 1) * f());
  f.pick = (arr) => arr[Math.floor(f() * arr.length)];
  f.chance = (p) => f() < p;
  return f;
}

/** hash-based value noise in 1D, smooth, range [-1,1] */
function hash1(n) {
  const s = Math.sin(n * 127.1 + 311.7) * 43758.5453123;
  return (s - Math.floor(s)) * 2 - 1;
}
export function noise1(x) {
  const i = Math.floor(x);
  const f = x - i;
  const u = f * f * (3 - 2 * f);
  return lerp(hash1(i), hash1(i + 1), u);
}
/** fractal 1D noise (sum of octaves), roughly [-1,1] */
export function fbm1(x, oct = 3) {
  let a = 0.5, s = 0, n = 0;
  for (let o = 0; o < oct; o++) {
    s += a * noise1(x);
    n += a;
    x = x * 2.03 + 17.17;
    a *= 0.5;
  }
  return s / n;
}

export const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

/** critically damped spring (value + velocity) */
export class Spring {
  constructor(value = 0, omega = 20) {
    this.v = value;
    this.vel = 0;
    this.omega = omega;
  }
  update(target, dt) {
    const w = this.omega;
    const x = this.v - target;
    const exp = Math.exp(-w * dt);
    const tmp = (this.vel + w * x) * dt;
    this.vel = (this.vel - w * tmp) * exp;
    this.v = target + (x + tmp) * exp;
    return this.v;
  }
}
