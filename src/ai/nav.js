// Navigation grid: the v1 1.2 m half-cell lattice, or a 0.6 m grid built
// from a zone's rasters. Bits per cell: 1 east passable (entity), 2 south
// passable (entity), 4/8 the same for the player only (cracks), 16 the
// entity cannot stand here, 32 the player cannot.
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
  /** src: the v1 nav.png ImageData (1.2 m lattice), or null to build a 0.6 m
   *  grid from the zone's rasters (any geometry) */
  constructor(src, layout, grid, opts = {}) {
    this.grid = grid;
    this.wrap = grid.wrap;
    if (src && src.data) {
      this.nx = this.nz = src.width;
      this.hc = layout.hc * layout.px; // metres per half-cell (1.2)
      this.bits = new Uint8Array(this.nx * this.nz);
      for (let i = 0; i < this.bits.length; i++) this.bits[i] = src.data[i * 4];
    } else {
      this.hc = 0.6;
      this.nx = Math.round(grid.W / this.hc);
      this.nz = Math.round(grid.D / this.hc);
      const N0 = this.nx * this.nz;
      this.bits = new Uint8Array(N0);
      // where to stand in each cell (its centre may be inside a wall)
      this.ptx = new Float32Array(N0);
      this.ptz = new Float32Array(N0);
      if (!opts.defer) for (const _ of this._steps());
    }
    this.n = this.nx;
    const N = this.nx * this.nz;
    this.g = new Float32Array(N);
    this.from = new Int32Array(N);
    this.stamp = new Uint32Array(N);
    this.curStamp = 1;
  }

  /** passability bits from the rasters: 1/2 east/south open for the tall
   *  one, 4/8 for the player (cracks), 16 the tall one cannot stand here,
   *  32 the player cannot */
  *_steps() {
    const { grid, hc, nx, nz, bits, ptx, ptz } = this;
    for (let j = 0; j < nz; j++) {
      if (j % 4 === 0) yield;
      for (let i = 0; i < nx; i++) Nav._point(grid, hc, nx, i, j, bits, ptx, ptz);
    }
    for (let j = 0; j < nz; j++) {
      if (j % 4 === 0) yield;
      for (let i = 0; i < nx; i++) Nav._edges(grid, nx, nz, i, j, bits, ptx, ptz);
    }
  }

  /** build in slices of ~budget ms (a zone loading while you play) */
  async buildAsync(pause, budget = 6) {
    let ts = performance.now();
    for (const _ of this._steps()) {
      if (performance.now() - ts > budget) {
        await pause();
        ts = performance.now();
      }
    }
  }

  /** can you walk from a to b over the height raster: no step on the way
   *  higher than a stair's (a raster pixel climbs ~0.1 m on a flight) */
  static _ramp(grid, ax, az, bx, bz) {
    const len = Math.hypot(bx - ax, bz - az);
    const n = Math.max(1, Math.ceil(len / (grid.px * 0.5)));
    let h0 = grid.heightAt(ax, az);
    for (let s = 1; s <= n; s++) {
      const t = s / n;
      const h = grid.heightAt(ax + (bx - ax) * t, az + (bz - az) * t);
      if (Math.abs(h - h0) > 0.25) return false;
      h0 = h;
    }
    return true;
  }

  /** where to stand in cell (i, j) and who can stand there: the cell centre,
   *  or the nearest free spot inside the cell, first for the tall one (0.3 m,
   *  dilated), else for the player (0.2 m, so cracks only it fits through
   *  still get a point) */
  static _point(grid, hc, nx, i, j, bits, cx, cz) {
    const k = j * nx + i;
    const ox = (i + 0.5) * hc, oz = (j + 0.5) * hc;
    let x = ox, z = oz;
    if (grid.hitsCircle(x, z, 0.3, true)) {
      let q = grid.nearestFree(ox, oz, 0.3, true, hc * 0.45);
      if (grid.hitsCircle(q[0], q[1], 0.3, true)) q = grid.nearestFree(ox, oz, 0.215, false, hc * 0.45);
      if (!grid.hitsCircle(q[0], q[1], 0.2, false)) [x, z] = q;
    }
    cx[k] = x;
    cz[k] = z;
    bits[k] &= ~(16 | 32);
    if (grid.hitsCircle(x, z, 0.3, true)) bits[k] |= 16;
    if (grid.hitsCircle(x, z, 0.22, false)) bits[k] |= 32;
  }

  /** the east and south passability bits of cell (i, j) */
  static _edges(grid, nx, nz, i, j, bits, cx, cz) {
    const k = j * nx + i;
    bits[k] &= ~(1 | 2 | 4 | 8);
    const fe = !(bits[k] & 16), fp = !(bits[k] & 32);
    for (const [di, dj, be, bp] of [[1, 0, 1, 4], [0, 1, 2, 8]]) {
      let m;
      if (grid.wrap) m = mod(j + dj, nz) * nx + mod(i + di, nx);
      else m = i + di >= nx || j + dj >= nz ? -1 : (j + dj) * nx + i + di;
      if (m < 0) continue;
      // the neighbour's point, unwrapped next to this one
      const mx = cx[k] + (cx[m] - cx[k] - (grid.wrap ? Math.round((cx[m] - cx[k]) / grid.W) * grid.W : 0));
      const mz = cz[k] + (cz[m] - cz[k] - (grid.wrap ? Math.round((cz[m] - cz[k]) / grid.D) * grid.D : 0));
      const dh = Math.abs(grid.heightAt(cx[k], cz[k]) - grid.heightAt(cx[m], cz[m]));
      // a stair is a ramp in the height raster: walk it (points nudged off a
      // wall can sit far apart on a steep flight); a drop is not a ramp
      if (dh > 0.3 && !Nav._ramp(grid, cx[k], cz[k], mx, mz)) continue;
      const feM = !(bits[m] & 16), fpM = !(bits[m] & 32);
      if (fe && feM && grid.los(cx[k], cz[k], mx, mz, true)) bits[k] |= be;
      if (fp && fpM && grid.los(cx[k], cz[k], mx, mz, 'walk')) bits[k] |= bp;
    }
  }

  /** the rasters changed inside a rectangle (a door opened or shut): rebuild
   *  the cells around it */
  refresh(x0, z0, x1, z1) {
    if (!this.ptx) return;
    const hc = this.hc, nx = this.nx, nz = this.nz, grid = this.grid;
    const i0 = Math.floor(x0 / hc) - 1, i1 = Math.floor(x1 / hc) + 1;
    const j0 = Math.floor(z0 / hc) - 1, j1 = Math.floor(z1 / hc) + 1;
    const cells = (a0, a1, b0, b1, fn) => {
      for (let j = b0; j <= b1; j++) {
        for (let i = a0; i <= a1; i++) {
          let ii = i, jj = j;
          if (grid.wrap) {
            ii = mod(i, nx);
            jj = mod(j, nz);
          } else if (i < 0 || j < 0 || i >= nx || j >= nz) continue;
          fn(ii, jj);
        }
      }
    };
    cells(i0, i1, j0, j1, (i, j) => Nav._point(grid, hc, nx, i, j, this.bits, this.ptx, this.ptz));
    cells(i0 - 1, i1, j0 - 1, j1, (i, j) => Nav._edges(grid, nx, nz, i, j, this.bits, this.ptx, this.ptz));
  }

  idx(x, y) {
    if (this.wrap) return mod(y, this.nz) * this.nx + mod(x, this.nx);
    return x < 0 || y < 0 || x >= this.nx || y >= this.nz ? -1 : y * this.nx + x;
  }
  cellOf(px, pz) {
    return [Math.floor(px / this.hc), Math.floor(pz / this.hc)];
  }
  center(cx, cy) {
    if (this.ptx) {
      const k = this.idx(cx, cy);
      if (k >= 0) return [this.ptx[k], this.ptz[k]];
    }
    return [(mod(cx, this.nx) + 0.5) * this.hc, (mod(cy, this.nz) + 0.5) * this.hc];
  }
  blocked(cx, cy, player = false) {
    const i = this.idx(cx, cy);
    return i < 0 || (this.bits[i] & (player ? 32 : 16)) !== 0;
  }
  _b(x, y) {
    const i = this.idx(x, y);
    return i < 0 ? 0 : this.bits[i];
  }

  /** neighbours of cell (cx, cy): flat array of [x, y, cost] triples */
  neighbours(cx, cy, player = false) {
    const out = [];
    const eMask = player ? 1 | 4 : 1;
    const sMask = player ? 2 | 8 : 2;
    const here = this._b(cx, cy);
    const east = (here & eMask) !== 0;
    const west = (this._b(cx - 1, cy) & eMask) !== 0;
    const south = (here & sMask) !== 0;
    const north = (this._b(cx, cy - 1) & sMask) !== 0;
    if (east) out.push(cx + 1, cy, 1);
    if (west) out.push(cx - 1, cy, 1);
    if (south) out.push(cx, cy + 1, 1);
    if (north) out.push(cx, cy - 1, 1);
    // diagonals only when both L-shaped routes are open
    const D = Math.SQRT2;
    if (east && south && this._b(cx + 1, cy) & sMask && this._b(cx, cy + 1) & eMask) out.push(cx + 1, cy + 1, D);
    if (west && south && this._b(cx - 1, cy) & sMask && this._b(cx - 1, cy + 1) & eMask) out.push(cx - 1, cy + 1, D);
    if (east && north && this._b(cx + 1, cy - 1) & sMask && this._b(cx, cy - 1) & eMask) out.push(cx + 1, cy - 1, D);
    if (west && north && this._b(cx - 1, cy - 1) & sMask && this._b(cx - 1, cy - 1) & eMask) out.push(cx - 1, cy - 1, D);
    return out;
  }

  _open(cx, cy, x, z, player) {
    if (!this.blocked(cx, cy, player)) return [cx, cy];
    let best = null, bd = 1e9;
    for (let r = 1; r <= 2 && !best; r++) {
      for (let dy = -r; dy <= r; dy++) {
        for (let dx = -r; dx <= r; dx++) {
          if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue;
          let ix = cx + dx, iy = cy + dy;
          if (this.wrap) {
            ix = mod(ix, this.nx);
            iy = mod(iy, this.nz);
          } else if (ix < 0 || iy < 0 || ix >= this.nx || iy >= this.nz) continue;
          if (this.blocked(ix, iy, player)) continue;
          const [px, pz] = this.center(ix, iy);
          const S = this.nx * this.hc;
          const ddx = this.wrap ? ((px - x + S / 2) % S + S) % S - S / 2 : px - x;
          const ddz = this.wrap ? ((pz - z + (this.nz * this.hc) / 2) % (this.nz * this.hc) + this.nz * this.hc) % (this.nz * this.hc) - (this.nz * this.hc) / 2 : pz - z;
          const d = ddx * ddx + ddz * ddz;
          if (d < bd) {
            bd = d;
            best = [ix, iy];
          }
        }
      }
    }
    return best || [cx, cy];
  }

  _h(ax, ay, bx, by) {
    let dx = Math.abs(ax - bx), dy = Math.abs(ay - by);
    if (this.wrap) {
      dx = Math.min(dx, this.nx - dx);
      dy = Math.min(dy, this.nz - dy);
    }
    return Math.max(dx, dy) + (Math.SQRT2 - 1) * Math.min(dx, dy);
  }

  /** A* from world points; returns list of world waypoints (unwrapped, continuous) or null */
  path(ax, az, bx, bz, opts = {}) {
    const n = this.nx, nz = this.nz;
    // (the 0.6 m grid has four times the cells of the old lattice)
    const maxNodes = (opts.maxNodes || 6000) * (this.hc < 1 ? 4 : 1);
    const player = !!opts.player;
    let [sx, sy] = this.cellOf(ax, az);
    let [tx, ty] = this.cellOf(bx, bz);
    if (this.wrap) {
      sx = mod(sx, n); sy = mod(sy, nz); tx = mod(tx, n); ty = mod(ty, nz);
    } else {
      sx = Math.min(n - 1, Math.max(0, sx)); sy = Math.min(nz - 1, Math.max(0, sy));
      tx = Math.min(n - 1, Math.max(0, tx)); ty = Math.min(nz - 1, Math.max(0, ty));
    }
    // standing in a cell whose stand point is blocked (hugging a wall, a
    // doorway edge): start / end at the nearest open cell instead
    [sx, sy] = this._open(sx, sy, ax, az, player);
    [tx, ty] = this._open(tx, ty, bx, bz, player);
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
        const nx = mod(nb[k], n), ny = mod(nb[k + 1], nz);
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
      if (dy > 1) dy -= nz; else if (dy < -1) dy += nz;
      px += dx * this.hc;
      pz += dy * this.hc;
      lcx = cx; lcy = cy;
      const ccx = Math.floor(px / this.hc) * this.hc + this.hc / 2, ccz = Math.floor(pz / this.hc) * this.hc + this.hc / 2;
      if (this.ptx) {
        // the cell's stand point, moved to the same wrap copy as its centre
        const sx = this.ptx[c], sz = this.ptz[c];
        const cxs = (cx + 0.5) * this.hc, czs = (cy + 0.5) * this.hc;
        pts.push([ccx + (sx - cxs), ccz + (sz - czs)]);
      } else pts.push([ccx, ccz]);
    }
    if (found) {
      // final point: the exact target (unwrapped near the last cell)
      const last = pts.length ? pts[pts.length - 1] : [ax, az];
      const SX = n * this.hc, SZ = nz * this.hc;
      let ex = bx, ez = bz;
      if (this.wrap) {
        ex += Math.round((last[0] - ex) / SX) * SX;
        ez += Math.round((last[1] - ez) / SZ) * SZ;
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
    // the tall one is wide: its straight runs must clear walls on both sides
    const grid = this.grid;
    const clear = (x0, z0, x1, z1) => {
      if (!grid.los(x0, z0, x1, z1, big)) return false;
      if (big !== true) return true;
      const dx = x1 - x0, dz = z1 - z0, L = Math.hypot(dx, dz) || 1;
      const ox = (-dz / L) * 0.32, oz = (dx / L) * 0.32;
      return grid.los(x0 + ox, z0 + oz, x1 + ox, z1 + oz, big) && grid.los(x0 - ox, z0 - oz, x1 - ox, z1 - oz, big);
    };
    while (i < points.length) {
      let j = points.length - 1;
      while (j > i && !clear(cx, cz, points[j][0], points[j][1])) j--;
      out.push(points[j]);
      cx = points[j][0];
      cz = points[j][1];
      i = j + 1;
    }
    return out;
  }
}
