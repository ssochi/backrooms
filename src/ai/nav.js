// Navigation on the 1.2 m half-cell lattice (wraps around). Bits per cell:
// 1 east passable (entity), 2 south passable (entity), 4/8 the same for the
// player only (narrow wall gaps), 16 blocked cell.
import { mod } from '../core/util.js';

class Heap {
  constructor() {
    this.k = [];
    this.v = [];
  }
  push(key, val) {
    const k = this.k, v = this.v;
    let i = k.length;
    k.push(key);
    v.push(val);
    while (i > 0) {
      const p = (i - 1) >> 1;
      if (k[p] <= key) break;
      k[i] = k[p];
      v[i] = v[p];
      i = p;
    }
    k[i] = key;
    v[i] = val;
  }
  pop() {
    const k = this.k, v = this.v;
    const top = v[0];
    const lk = k.pop(), lv = v.pop();
    if (k.length) {
      let i = 0;
      const n = k.length;
      for (;;) {
        let c = 2 * i + 1;
        if (c >= n) break;
        if (c + 1 < n && k[c + 1] < k[c]) c++;
        if (k[c] >= lk) break;
        k[i] = k[c];
        v[i] = v[c];
        i = c;
      }
      k[i] = lk;
      v[i] = lv;
    }
    return top;
  }
  get size() {
    return this.k.length;
  }
}

export class Nav {
  constructor(imageData, layout, grid) {
    this.n = imageData.width;
    this.hc = layout.hc * layout.px; // metres per half-cell (1.2)
    this.wrap = layout.wrap;
    this.grid = grid;
    const n = this.n;
    this.bits = new Uint8Array(n * n);
    for (let i = 0; i < n * n; i++) this.bits[i] = imageData.data[i * 4];
    this.g = new Float32Array(n * n);
    this.from = new Int32Array(n * n);
    this.stamp = new Uint32Array(n * n);
    this.curStamp = 1;
  }

  idx(x, y) {
    return mod(y, this.n) * this.n + mod(x, this.n);
  }
  cellOf(px, pz) {
    return [Math.floor(px / this.hc), Math.floor(pz / this.hc)];
  }
  center(cx, cy) {
    return [(mod(cx, this.n) + 0.5) * this.hc, (mod(cy, this.n) + 0.5) * this.hc];
  }
  blocked(cx, cy) {
    return (this.bits[this.idx(cx, cy)] & 16) !== 0;
  }

  /** neighbours of cell i: returns array of [j, cost] */
  neighbours(cx, cy, player = false) {
    const out = [];
    const b = this.bits;
    const eMask = player ? 1 | 4 : 1;
    const sMask = player ? 2 | 8 : 2;
    const here = b[this.idx(cx, cy)];
    const east = (here & eMask) !== 0;
    const west = (b[this.idx(cx - 1, cy)] & eMask) !== 0;
    const south = (here & sMask) !== 0;
    const north = (b[this.idx(cx, cy - 1)] & sMask) !== 0;
    if (east) out.push(cx + 1, cy, 1);
    if (west) out.push(cx - 1, cy, 1);
    if (south) out.push(cx, cy + 1, 1);
    if (north) out.push(cx, cy - 1, 1);
    // diagonals only when both L-shaped routes are open
    const D = Math.SQRT2;
    if (east && south && (b[this.idx(cx + 1, cy)] & sMask) && (b[this.idx(cx, cy + 1)] & eMask)) out.push(cx + 1, cy + 1, D);
    if (west && south && (b[this.idx(cx - 1, cy)] & sMask) && (b[this.idx(cx - 1, cy + 1)] & eMask)) out.push(cx - 1, cy + 1, D);
    if (east && north && (b[this.idx(cx + 1, cy - 1)] & sMask) && (b[this.idx(cx, cy - 1)] & eMask)) out.push(cx + 1, cy - 1, D);
    if (west && north && (b[this.idx(cx - 1, cy - 1)] & sMask) && (b[this.idx(cx - 1, cy - 1)] & eMask)) out.push(cx - 1, cy - 1, D);
    return out;
  }

  _h(ax, ay, bx, by) {
    const n = this.n;
    let dx = Math.abs(ax - bx), dy = Math.abs(ay - by);
    if (this.wrap) {
      dx = Math.min(dx, n - dx);
      dy = Math.min(dy, n - dy);
    }
    return Math.max(dx, dy) + (Math.SQRT2 - 1) * Math.min(dx, dy);
  }

  /** A* from world points; returns list of world waypoints (unwrapped, continuous) or null */
  path(ax, az, bx, bz, opts = {}) {
    const n = this.n;
    const maxNodes = opts.maxNodes || 6000;
    const player = !!opts.player;
    let [sx, sy] = this.cellOf(ax, az);
    let [tx, ty] = this.cellOf(bx, bz);
    sx = mod(sx, n); sy = mod(sy, n); tx = mod(tx, n); ty = mod(ty, n);
    const stamp = ++this.curStamp;
    const start = sy * n + sx, goal = ty * n + tx;
    const heap = new Heap();
    this.g[start] = 0;
    this.from[start] = -1;
    this.stamp[start] = stamp;
    heap.push(this._h(sx, sy, tx, ty), start);
    let expanded = 0, found = false, best = start, bestH = 1e9;
    const closed = new Set();
    while (heap.size) {
      const cur = heap.pop();
      if (closed.has(cur)) continue;
      closed.add(cur);
      if (cur === goal) {
        found = true;
        break;
      }
      const cx = cur % n, cy = (cur / n) | 0;
      const hh = this._h(cx, cy, tx, ty);
      if (hh < bestH) {
        bestH = hh;
        best = cur;
      }
      if (++expanded > maxNodes) break;
      const nb = this.neighbours(cx, cy, player);
      for (let k = 0; k < nb.length; k += 3) {
        const nx = mod(nb[k], n), ny = mod(nb[k + 1], n);
        const j = ny * n + nx;
        if (closed.has(j)) continue;
        const ng = this.g[cur] + nb[k + 2];
        if (this.stamp[j] !== stamp || ng < this.g[j]) {
          this.stamp[j] = stamp;
          this.g[j] = ng;
          this.from[j] = cur;
          heap.push(ng + this._h(nx, ny, tx, ty), j);
        }
      }
    }
    const end = found ? goal : opts.partial ? best : -1;
    if (end < 0) return null;
    const cells = [];
    for (let c = end; c !== -1; c = this.from[c]) cells.push(c);
    cells.reverse();
    // convert to continuous world points starting at (ax,az)
    const pts = [];
    let px = ax, pz = az;
    let lcx = sx, lcy = sy;
    for (let k = 1; k < cells.length; k++) {
      const c = cells[k];
      let cx = c % n, cy = (c / n) | 0;
      // unwrap relative to last cell
      let dx = cx - lcx, dy = cy - lcy;
      if (dx > 1) dx -= n; else if (dx < -1) dx += n;
      if (dy > 1) dy -= n; else if (dy < -1) dy += n;
      px += dx * this.hc;
      pz += dy * this.hc;
      lcx = cx; lcy = cy;
      pts.push([Math.floor(px / this.hc) * this.hc + this.hc / 2, Math.floor(pz / this.hc) * this.hc + this.hc / 2]);
    }
    if (found) {
      // final point: the exact target (unwrapped near the last cell)
      const last = pts.length ? pts[pts.length - 1] : [ax, az];
      const S = n * this.hc;
      let ex = bx, ez = bz;
      if (this.wrap) {
        ex += Math.round((last[0] - ex) / S) * S;
        ez += Math.round((last[1] - ez) / S) * S;
      }
      pts.push([ex, ez]);
    }
    return { points: pts, cost: found ? this.g[goal] * this.hc : Infinity, found };
  }

  /** shortcut a waypoint list using line of sight on the dilated raster */
  smooth(points, ax, az, big = true) {
    if (!points || points.length < 2) return points;
    const out = [];
    let cx = ax, cz = az;
    let i = 0;
    while (i < points.length) {
      let j = points.length - 1;
      while (j > i && !this.grid.los(cx, cz, points[j][0], points[j][1], big)) j--;
      out.push(points[j]);
      cx = points[j][0];
      cz = points[j][1];
      i = j + 1;
    }
    return out;
  }
}
