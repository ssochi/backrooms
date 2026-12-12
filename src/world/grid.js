// Collision raster (0.15 m pixels, wraps around) + queries: circle collision,
// line of sight, nearest free point.
import { mod } from '../core/util.js';

export class Grid {
  constructor(imageData, px, wrap = true) {
    this.n = imageData.width;
    this.px = px;
    this.size = this.n * px;
    this.wrap = wrap;
    const d = imageData.data;
    const n = this.n;
    this.solid = new Uint8Array(n * n);
    for (let i = 0; i < n * n; i++) this.solid[i] = d[i * 4] > 127 ? 1 : 0;
    // dilated copy (closes 0.45 m wall gaps) used by the large entity
    this.solidBig = new Uint8Array(n * n);
    for (let y = 0; y < n; y++) {
      for (let x = 0; x < n; x++) {
        let s = 0;
        for (let dy = -1; dy <= 1 && !s; dy++)
          for (let dx = -1; dx <= 1 && !s; dx++) s = this.solid[mod(y + dy, n) * n + mod(x + dx, n)];
        this.solidBig[y * n + x] = s;
      }
    }
  }

  cell(x, z) {
    const n = this.n;
    let cx = Math.floor(x / this.px);
    let cz = Math.floor(z / this.px);
    if (this.wrap) {
      cx = mod(cx, n);
      cz = mod(cz, n);
    } else if (cx < 0 || cz < 0 || cx >= n || cz >= n) return -1;
    return cz * n + cx;
  }

  isSolid(x, z, big = false) {
    const i = this.cell(x, z);
    if (i < 0) return true;
    return (big ? this.solidBig : this.solid)[i] === 1;
  }

  /** does a circle at (x,z) radius r overlap any solid pixel? */
  hitsCircle(x, z, r, big = false) {
    const p = this.px;
    const arr = big ? this.solidBig : this.solid;
    const n = this.n;
    const x0 = Math.floor((x - r) / p), x1 = Math.floor((x + r) / p);
    const z0 = Math.floor((z - r) / p), z1 = Math.floor((z + r) / p);
    const r2 = r * r;
    for (let cz = z0; cz <= z1; cz++) {
      for (let cx = x0; cx <= x1; cx++) {
        let ix = cx, iz = cz;
        if (this.wrap) {
          ix = mod(ix, n);
          iz = mod(iz, n);
        } else if (ix < 0 || iz < 0 || ix >= n || iz >= n) return true;
        if (!arr[iz * n + ix]) continue;
        // closest point of the pixel square to the circle centre
        const qx = Math.max(cx * p, Math.min(x, (cx + 1) * p));
        const qz = Math.max(cz * p, Math.min(z, (cz + 1) * p));
        const dx = x - qx, dz = z - qz;
        if (dx * dx + dz * dz < r2) return true;
      }
    }
    return false;
  }

  /** move a circle with axis-separated sliding; returns [x, z, hitX, hitZ] */
  move(x, z, dx, dz, r, big = false) {
    const steps = Math.max(1, Math.ceil(Math.max(Math.abs(dx), Math.abs(dz)) / (this.px * 0.5)));
    const sx = dx / steps, sz = dz / steps;
    let hitX = false, hitZ = false;
    for (let i = 0; i < steps; i++) {
      if (!hitX) {
        if (!this.hitsCircle(x + sx, z, r, big)) x += sx;
        else hitX = true;
      }
      if (!hitZ) {
        if (!this.hitsCircle(x, z + sz, r, big)) z += sz;
        else hitZ = true;
      }
    }
    return [x, z, hitX, hitZ];
  }

  /** 2D line of sight through the raster (walls are full height) */
  los(x0, z0, x1, z1, big = false) {
    const arr = big ? this.solidBig : this.solid;
    const dx = x1 - x0, dz = z1 - z0;
    const len = Math.hypot(dx, dz);
    const step = this.px * 0.5;
    const nSteps = Math.ceil(len / step);
    for (let i = 1; i < nSteps; i++) {
      const t = i / nSteps;
      const idx = this.cell(x0 + dx * t, z0 + dz * t);
      if (idx < 0 || arr[idx]) return false;
    }
    return true;
  }

  /** number of solid runs crossed between two points (rough wall count) */
  wallsBetween(x0, z0, x1, z1, maxWalls = 4) {
    const dx = x1 - x0, dz = z1 - z0;
    const len = Math.hypot(dx, dz);
    const step = this.px * 0.6;
    const nSteps = Math.ceil(len / step);
    let walls = 0, inside = false;
    for (let i = 1; i < nSteps; i++) {
      const t = i / nSteps;
      const idx = this.cell(x0 + dx * t, z0 + dz * t);
      const s = idx < 0 ? 1 : this.solid[idx];
      if (s && !inside) {
        walls++;
        if (walls >= maxWalls) return walls;
      }
      inside = !!s;
    }
    return walls;
  }

  /** distance to the first solid pixel along a ray (max dist if none) */
  ray(x, z, dirX, dirZ, maxDist) {
    const step = this.px * 0.5;
    for (let d = step; d < maxDist; d += step) {
      if (this.isSolid(x + dirX * d, z + dirZ * d)) return d;
    }
    return maxDist;
  }

  /** nearest position (spiral search) where a circle of radius r fits */
  nearestFree(x, z, r, big = false, maxR = 3) {
    if (!this.hitsCircle(x, z, r, big)) return [x, z];
    for (let rr = this.px; rr <= maxR; rr += this.px) {
      const k = Math.max(8, Math.ceil((2 * Math.PI * rr) / this.px));
      for (let i = 0; i < k; i++) {
        const a = (i / k) * Math.PI * 2;
        const px = x + Math.cos(a) * rr, pz = z + Math.sin(a) * rr;
        if (!this.hitsCircle(px, pz, r, big)) return [px, pz];
      }
    }
    return [x, z];
  }

  /** how open the space around a point is (0 = squeezed, 1 = open), used for wall gaps */
  /** narrowest passage width through (x,z) over 8 directions (each side capped at maxD) */
  clearance(x, z, maxD = 0.6) {
    let best = maxD * 2;
    for (let i = 0; i < 8; i++) {
      const a = (i / 8) * Math.PI;
      const c = Math.cos(a), s = Math.sin(a);
      const d = this.ray(x, z, c, s, maxD) + this.ray(x, z, -c, -s, maxD);
      best = Math.min(best, d);
    }
    return best;
  }
}
