// Rasters of a zone at 0.15 m pixels + queries: circle collision, line of
// sight, floor height, nearest free point.
//
//   move   bit flags (what stops whom): SOLID, NOENTITY (cracks: the player
//          fits, the tall one does not), WATER, PIT, CROUCH, NOSPAWN
//   sight  1 where line of sight is blocked (a waist-high wall does not)
//   height floor height in cm (stairs are ramps; split levels; the pool)
//
// The player collides with SOLID | PIT; the tall one with a dilated
// SOLID | NOENTITY | PIT (it is wider, and cracks are closed to it).
// Lobby zones wrap around (a torus); others treat outside as solid.
import { mod } from '../core/util.js';

export const SOLID = 1, NOENTITY = 2, WATER = 4, PIT = 8, CROUCH = 16, NOSPAWN = 32;

export class Grid {
  /** src: v1 collision ImageData, or zone rasters {w, h, px, move, sight, height} */
  constructor(src, px, wrap = true) {
    let nx, nz;
    if (src.move) {
      nx = src.w;
      nz = src.h;
      px = src.px;
      this.moveR = src.move;
      this.sightR = src.sight || null;
      this.heightR = src.height || null;
    } else {
      nx = nz = src.width;
      const d = src.data;
      this.moveR = new Uint8Array(nx * nz);
      for (let i = 0; i < nx * nz; i++) this.moveR[i] = d[i * 4] > 127 ? SOLID : 0;
      this.sightR = null;
      this.heightR = null;
    }
    this.nx = nx;
    this.nz = nz;
    this.n = nx; // (square lobby rasters)
    this.px = px;
    this.wrap = wrap;
    this.W = nx * px;
    this.D = nz * px;
    this.size = wrap ? this.W : Infinity;
    const N = nx * nz, mv = this.moveR;
    this.solid = new Uint8Array(N);
    for (let i = 0; i < N; i++) this.solid[i] = mv[i] & (SOLID | PIT) ? 1 : 0;
    this.blockSight = this.sightR ? this.sightR : this.solid;
    // dilated copy (closes gaps under 0.45 m) used by the large entity
    this.solidBig = new Uint8Array(N);
    for (let z = 0; z < nz; z++) {
      for (let x = 0; x < nx; x++) {
        let s = 0;
        for (let dz = -1; dz <= 1 && !s; dz++)
          for (let dx = -1; dx <= 1 && !s; dx++) {
            const i = this._idx(x + dx, z + dz);
            s = i < 0 ? 1 : mv[i] & (SOLID | NOENTITY | PIT);
          }
        this.solidBig[z * nx + x] = s ? 1 : 0;
      }
    }
  }

  /** open or shut a door: set or clear SOLID (and sight) over a rectangle,
   *  then refresh the derived masks around it */
  setBlocked(x0, z0, x1, z1, on, sight = true) {
    const p = this.px;
    const c0 = Math.floor(x0 / p + 1e-6), c1 = Math.ceil(x1 / p - 1e-6);
    const r0 = Math.floor(z0 / p + 1e-6), r1 = Math.ceil(z1 / p - 1e-6);
    const mv = this.moveR;
    for (let cz = r0; cz < r1; cz++) {
      for (let cx = c0; cx < c1; cx++) {
        const i = this._idx(cx, cz);
        if (i < 0) continue;
        mv[i] = on ? mv[i] | SOLID : mv[i] & ~SOLID;
        if (sight && this.sightR) this.sightR[i] = on ? 1 : 0;
      }
    }
    for (let cz = r0 - 1; cz <= r1; cz++) {
      for (let cx = c0 - 1; cx <= c1; cx++) {
        const i = this._idx(cx, cz);
        if (i < 0) continue;
        this.solid[i] = mv[i] & (SOLID | PIT) ? 1 : 0;
      }
    }
    for (let cz = r0 - 1; cz <= r1; cz++) {
      for (let cx = c0 - 1; cx <= c1; cx++) {
        const i = this._idx(cx, cz);
        if (i < 0) continue;
        let s = 0;
        for (let dz = -1; dz <= 1 && !s; dz++)
          for (let dx = -1; dx <= 1 && !s; dx++) {
            const j = this._idx(cx + dx, cz + dz);
            s = j < 0 ? 1 : mv[j] & (SOLID | NOENTITY | PIT);
          }
        this.solidBig[i] = s ? 1 : 0;
      }
    }
  }

  _idx(cx, cz) {
    if (this.wrap) return mod(cz, this.nz) * this.nx + mod(cx, this.nx);
    if (cx < 0 || cz < 0 || cx >= this.nx || cz >= this.nz) return -1;
    return cz * this.nx + cx;
  }

  cell(x, z) {
    return this._idx(Math.floor(x / this.px), Math.floor(z / this.px));
  }

  isSolid(x, z, big = false) {
    const i = this.cell(x, z);
    if (i < 0) return true;
    return (big ? this.solidBig : this.solid)[i] === 1;
  }

  /** move flags under a point (outside a closed zone: SOLID) */
  flagsAt(x, z) {
    const i = this.cell(x, z);
    return i < 0 ? SOLID : this.moveR[i];
  }

  /** floor height (m) under a point */
  heightAt(x, z) {
    if (!this.heightR) return 0;
    const i = this.cell(x, z);
    return i < 0 ? 0 : this.heightR[i] * 0.01;
  }

  /** does a circle at (x,z) radius r overlap any solid pixel? */
  hitsCircle(x, z, r, big = false) {
    const p = this.px;
    const arr = big ? this.solidBig : this.solid;
    const x0 = Math.floor((x - r) / p), x1 = Math.floor((x + r) / p);
    const z0 = Math.floor((z - r) / p), z1 = Math.floor((z + r) / p);
    const r2 = r * r;
    for (let cz = z0; cz <= z1; cz++) {
      for (let cx = x0; cx <= x1; cx++) {
        const i = this._idx(cx, cz);
        if (i < 0) return true;
        if (!arr[i]) continue;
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

  /** line of sight; big = can the tall one walk it straight instead,
   *  'walk' = can the player */
  los(x0, z0, x1, z1, big = false) {
    const arr = big === 'walk' ? this.solid : big ? this.solidBig : this.blockSight;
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

  /** number of sight-blocking runs crossed between two points (rough wall count) */
  wallsBetween(x0, z0, x1, z1, maxWalls = 4) {
    const dx = x1 - x0, dz = z1 - z0;
    const len = Math.hypot(dx, dz);
    const step = this.px * 0.6;
    const nSteps = Math.ceil(len / step);
    let walls = 0, inside = false;
    for (let i = 1; i < nSteps; i++) {
      const t = i / nSteps;
      const idx = this.cell(x0 + dx * t, z0 + dz * t);
      const s = idx < 0 ? 1 : this.blockSight[idx];
      if (s && !inside) {
        walls++;
        if (walls >= maxWalls) return walls;
      }
      inside = !!s;
    }
    return walls;
  }

  /** distance to the first blocking pixel along a ray (max dist if none);
   *  solid = what stops walking, else what stops the eye */
  ray(x, z, dirX, dirZ, maxDist, solid = false) {
    const step = this.px * 0.5;
    const arr = solid ? this.solid : this.blockSight;
    for (let d = step; d < maxDist; d += step) {
      const i = this.cell(x + dirX * d, z + dirZ * d);
      if (i < 0 || arr[i]) return d;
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

  /** narrowest passage width through (x,z) over 8 directions (each side capped at maxD) */
  clearance(x, z, maxD = 0.6) {
    let best = maxD * 2;
    for (let i = 0; i < 8; i++) {
      const a = (i / 8) * Math.PI;
      const c = Math.cos(a), s = Math.sin(a);
      const d = this.ray(x, z, c, s, maxD, true) + this.ray(x, z, -c, -s, maxD, true);
      best = Math.min(best, d);
    }
    return best;
  }
}
