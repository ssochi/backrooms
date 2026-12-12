// Runtime light states on top of the baked lightmaps.
//
// Every ceiling fixture has a baked state (on / flicker => contributed to the
// bake; off / missing => did not) and a live intensity s(t). The field texture
// stores a multiplier M per 0.6 m texel; multiplying the baked light by M
// dims exactly the areas whose fixtures went dark:
//   M = (sum_direct w*s + REG_W * Mreg) / (sum_direct w + REG_W)
// The direct sum runs over fixtures within RADIUS that the texel can see
// (soft: three points across the panel, so shadow edges get a penumbra
// instead of a hard cut). Mreg is the state of the neighbourhood (every baked
// fixture within REG_R, no visibility test) and carries the light that
// reaches a texel only by bouncing: without it, corners that see no fixture
// would keep their baked light through a blackout.
// A second small texture (one texel per 2.4 m cell) drives the emissive lens.
import * as THREE from 'three';
import { mod, rng, clamp } from '../core/util.js';

const FIELD_M = 0.6;
const RADIUS = 5.5;
const SIGMA = 2.3;
const REG_R = 9.6;
const REG_SIGMA = 4.0;
const REG_W = 0.06;

// line of sight on the collision raster, stepping < 1 px along the major
// axis (walls are 2 px thick, so no step can jump one)
function losRaster(sol, n, ax, az, bx, bz) {
  const dx = bx - ax, dz = bz - az;
  const steps = Math.ceil(Math.max(Math.abs(dx), Math.abs(dz)) / 0.9);
  for (let i = 1; i < steps; i++) {
    const t = i / steps;
    let cx = Math.floor(ax + dx * t) % n, cz = Math.floor(az + dz * t) % n;
    if (cx < 0) cx += n;
    if (cz < 0) cz += n;
    if (sol[cz * n + cx]) return false;
  }
  return true;
}

export class LightField {
  constructor(layout, grid) {
    this.size = layout.size;
    this.cells = Math.round(layout.size / 2.4);
    this.res = Math.round(layout.size / FIELD_M);
    this.grid = grid;
    const R = rng(layout.seed ^ 0x5bd1e995);
    this.fixtures = layout.lights.map((L, i) => {
      const baked = L.state === 'on' || L.state === 'flicker' ? 1 : 0;
      return {
        i,
        x: L.x,
        z: L.z,
        cx: L.cell[0],
        cy: L.cell[1],
        state: L.state,
        baked,
        s: baked, // live intensity
        target: baked, // desired steady intensity
        present: L.state !== 'missing',
        tint: R() < 0.18 ? 0.6 + R() * 0.4 : R() * 0.25,
        // flicker schedule
        fl: L.state === 'flicker',
        flT: R() * 6,
        flMode: 0,
        flPhase: R() * 100,
        dying: 0,
        delay: 0,
        texels: [],
      };
    });
    this.byCell = new Int32Array(this.cells * this.cells).fill(-1);
    for (const f of this.fixtures) this.byCell[f.cy * this.cells + f.cx] = f.i;

    // field texture
    const n = this.res;
    this.fieldData = new Uint8Array(n * n * 4).fill(128);
    this.fieldTex = new THREE.DataTexture(this.fieldData, n, n, THREE.RGBAFormat, THREE.UnsignedByteType);
    this.fieldTex.wrapS = this.fieldTex.wrapT = THREE.RepeatWrapping;
    this.fieldTex.magFilter = this.fieldTex.minFilter = THREE.LinearFilter;
    this.fieldTex.generateMipmaps = false;
    this.fieldTex.flipY = false;
    this.fieldTex.needsUpdate = true;

    // fixture texture
    const c = this.cells;
    this.fxData = new Uint8Array(c * c * 4);
    this.fxTex = new THREE.DataTexture(this.fxData, c, c, THREE.RGBAFormat, THREE.UnsignedByteType);
    this.fxTex.magFilter = this.fxTex.minFilter = THREE.NearestFilter;
    this.fxTex.wrapS = this.fxTex.wrapT = THREE.RepeatWrapping;
    this.fxTex.generateMipmaps = false;
    this.fxTex.flipY = false;

    this._buildKernel();
    this._buildEdges();
    this.dirtyTexels = new Set();
    this.dirtyCells = new Set();
    this.recomputeAll();
    this.writeFixtures();
    this.events = []; // {type:'sputter'|'start'|'die', fixture} consumed by audio
  }

  _buildKernel() {
    const n = this.res, S = this.size, g = this.grid;
    const c = this.cells;
    const sol = g.solid, gn = g.n, inv = 1 / g.px;
    const rc = Math.ceil(RADIUS / 2.4) + 1;
    // direct: CSR lists (fixture, weight) per texel
    const off = new Uint32Array(n * n + 1);
    const idx = [], wts = [];
    for (const f of this.fixtures) f.texels = [];
    for (let ty = 0; ty < n; ty++) {
      for (let tx = 0; tx < n; tx++) {
        const t = ty * n + tx;
        off[t] = idx.length;
        const x = (tx + 0.5) * FIELD_M, z = (ty + 0.5) * FIELD_M;
        const ccx = Math.floor(x / 2.4), ccy = Math.floor(z / 2.4);
        for (let dy = -rc; dy <= rc; dy++) {
          for (let dx = -rc; dx <= rc; dx++) {
            const fi = this.byCell[mod(ccy + dy, c) * c + mod(ccx + dx, c)];
            if (fi < 0) continue;
            const f = this.fixtures[fi];
            if (!f.baked) continue;
            let ddx = f.x - x, ddz = f.z - z;
            ddx -= Math.round(ddx / S) * S;
            ddz -= Math.round(ddz / S) * S;
            const d2 = ddx * ddx + ddz * ddz;
            if (d2 > RADIUS * RADIUS) continue;
            // soft visibility: panel centre (x2) and two points across it
            const d = Math.sqrt(d2) || 1;
            const px = (-ddz / d) * 0.45, pz = (ddx / d) * 0.45;
            const ax = x * inv, az = z * inv, bx = (x + ddx) * inv, bz = (z + ddz) * inv;
            let vis = losRaster(sol, gn, ax, az, bx, bz) ? 2 : 0;
            if (losRaster(sol, gn, ax, az, bx + px * inv, bz + pz * inv)) vis++;
            if (losRaster(sol, gn, ax, az, bx - px * inv, bz - pz * inv)) vis++;
            if (!vis) continue;
            idx.push(fi);
            wts.push((vis / 4) * Math.exp(-d2 / (2 * SIGMA * SIGMA)));
            f.texels.push(t);
          }
        }
      }
    }
    off[n * n] = idx.length;
    this.kOff = off;
    this.kIdx = Uint16Array.from(idx);
    this.kW = Float32Array.from(wts);

    // regional: every baked fixture within REG_R of a cell centre
    const rr = Math.ceil(REG_R / 2.4);
    this.regM = new Float32Array(c * c).fill(1);
    this.regList = new Array(c * c);
    for (const f of this.fixtures) f.cells = [];
    for (let cy = 0; cy < c; cy++) {
      for (let cx = 0; cx < c; cx++) {
        const list = [];
        for (let dy = -rr; dy <= rr; dy++) {
          for (let dx = -rr; dx <= rr; dx++) {
            const fi = this.byCell[mod(cy + dy, c) * c + mod(cx + dx, c)];
            if (fi < 0) continue;
            const f = this.fixtures[fi];
            if (!f.baked) continue;
            const d2 = (dx * dx + dy * dy) * 5.76;
            if (d2 > REG_R * REG_R) continue;
            list.push(fi, Math.exp(-d2 / (2 * REG_SIGMA * REG_SIGMA)));
            f.cells.push(cy * c + cx);
          }
        }
        this.regList[cy * c + cx] = list;
      }
    }
    // each texel reads the regional state bilinearly from the 4 nearest cells
    this.tCell = new Int32Array(n * n * 4);
    this.tCellW = new Float32Array(n * n * 4);
    this.cellTexels = Array.from({ length: c * c }, () => []);
    for (let ty = 0; ty < n; ty++) {
      for (let tx = 0; tx < n; tx++) {
        const t = ty * n + tx;
        const u = ((tx + 0.5) * FIELD_M) / 2.4 - 0.5, v = ((ty + 0.5) * FIELD_M) / 2.4 - 0.5;
        const u0 = Math.floor(u), v0 = Math.floor(v), fu = u - u0, fv = v - v0;
        const cs = [
          [u0, v0, (1 - fu) * (1 - fv)],
          [u0 + 1, v0, fu * (1 - fv)],
          [u0, v0 + 1, (1 - fu) * fv],
          [u0 + 1, v0 + 1, fu * fv],
        ];
        for (let k = 0; k < 4; k++) {
          const ci = mod(cs[k][1], c) * c + mod(cs[k][0], c);
          this.tCell[t * 4 + k] = ci;
          this.tCellW[t * 4 + k] = cs[k][2];
          if (cs[k][2] > 0) this.cellTexels[ci].push(t);
        }
      }
    }
    for (let ci = 0; ci < c * c; ci++) this._cell(ci);
  }

  _cell(ci) {
    const list = this.regList[ci];
    let num = 0, den = 0;
    for (let k = 0; k < list.length; k += 2) {
      const w = list[k + 1];
      num += w * this.fixtures[list[k]].s;
      den += w;
    }
    this.regM[ci] = den > 1e-4 ? num / den : 1;
  }

  /** which edges of each 1.2 m half-cell carry a wall, for the shaders'
   *  field lookups (see fieldAt): R west, G north, B east, A south */
  _buildEdges() {
    const g = this.grid, n = g.n, sol = g.solid;
    const P = Math.round(1.2 / g.px); // raster px per half-cell (8)
    const H = Math.round(this.size / 1.2);
    const d = new Uint8Array(H * H * 4);
    const at = (r, c) => sol[mod(r, n) * n + mod(c, n)];
    // the wall band of a grid line is the 2 px pair (line-1, line)
    const vWall = (c, r0) => {
      let k = 0;
      for (let r = r0 + 1; r < r0 + P - 1; r++) if (at(r, c - 1) && at(r, c)) k++;
      return k * 2 >= P - 2;
    };
    const hWall = (r, c0) => {
      let k = 0;
      for (let c = c0 + 1; c < c0 + P - 1; c++) if (at(r - 1, c) && at(r, c)) k++;
      return k * 2 >= P - 2;
    };
    for (let hy = 0; hy < H; hy++) {
      for (let hx = 0; hx < H; hx++) {
        const o = (hy * H + hx) * 4, x0 = hx * P, y0 = hy * P;
        d[o] = vWall(x0, y0) ? 255 : 0;
        d[o + 1] = hWall(y0, x0) ? 255 : 0;
        d[o + 2] = vWall(x0 + P, y0) ? 255 : 0;
        d[o + 3] = hWall(y0 + P, x0) ? 255 : 0;
      }
    }
    this.halfCells = H;
    this.edgeTex = new THREE.DataTexture(d, H, H, THREE.RGBAFormat, THREE.UnsignedByteType);
    this.edgeTex.magFilter = this.edgeTex.minFilter = THREE.NearestFilter;
    this.edgeTex.wrapS = this.edgeTex.wrapT = THREE.RepeatWrapping;
    this.edgeTex.generateMipmaps = false;
    this.edgeTex.flipY = false;
    this.edgeTex.needsUpdate = true;
  }

  _texel(t) {
    let num = 0, den = 0;
    for (let k = this.kOff[t], e = this.kOff[t + 1]; k < e; k++) {
      const w = this.kW[k];
      num += w * this.fixtures[this.kIdx[k]].s;
      den += w;
    }
    const o = t * 4, tc = this.tCell, tw = this.tCellW, rm = this.regM;
    const reg = rm[tc[o]] * tw[o] + rm[tc[o + 1]] * tw[o + 1] + rm[tc[o + 2]] * tw[o + 2] + rm[tc[o + 3]] * tw[o + 3];
    const M = (num + REG_W * reg) / (den + REG_W);
    this.fieldData[t * 4] = clamp(Math.round(M * 127.5), 0, 255);
  }

  recomputeAll() {
    const n = this.res, c = this.cells;
    for (let ci = 0; ci < c * c; ci++) this._cell(ci);
    for (let t = 0; t < n * n; t++) this._texel(t);
    this.fieldTex.needsUpdate = true;
  }

  /** every fixture back to its baked state (a new run of the tape) */
  resetAll() {
    for (const f of this.fixtures) {
      f.s = f.target = f.baked;
      f.fl = f.state === 'flicker';
      f.flMode = 0;
      f.dying = 0;
      f.delay = 0;
    }
    this.dirtyTexels.clear();
    this.dirtyCells.clear();
    this.recomputeAll();
    this.writeFixtures();
    this.events.length = 0;
  }

  writeFixtures() {
    const c = this.cells, d = this.fxData;
    for (const f of this.fixtures) {
      const o = (f.cy * c + f.cx) * 4;
      d[o] = clamp(Math.round(f.s * 255), 0, 255);
      d[o + 1] = f.present ? 255 : 128;
      d[o + 2] = Math.round(f.tint * 255);
      d[o + 3] = 255;
    }
    this.fxTex.needsUpdate = true;
  }

  /** current multiplier at a map position (CPU side, for audio / AI / fog) */
  sample(x, z) {
    const n = this.res;
    const tx = mod(Math.floor(x / FIELD_M), n), ty = mod(Math.floor(z / FIELD_M), n);
    return this.fieldData[(ty * n + tx) * 4] / 127.5;
  }

  /** brightness of baked + live light around a point (0..~1.5), cheap */
  litness(x, z) {
    const c = this.cells;
    const ccx = Math.floor(x / 2.4), ccy = Math.floor(z / 2.4);
    let sum = 0;
    for (let dy = -1; dy <= 1; dy++)
      for (let dx = -1; dx <= 1; dx++) {
        const fi = this.byCell[mod(ccy + dy, c) * c + mod(ccx + dx, c)];
        if (fi >= 0) sum += this.fixtures[fi].s * (dx === 0 && dy === 0 ? 1 : 0.35);
      }
    return sum;
  }

  setFixture(f, target, delay = 0, dying = 0) {
    f.target = target;
    f.delay = delay;
    f.dying = dying;
    f.fl = false;
  }

  /** switch off all fixtures within radius of (x,z), as a wave (speed m/s) */
  blackout(x, z, radius, speed = 9, keepIds = null) {
    const S = this.size;
    const list = [];
    for (const f of this.fixtures) {
      let dx = f.x - x, dz = f.z - z;
      dx -= Math.round(dx / S) * S;
      dz -= Math.round(dz / S) * S;
      const d = Math.hypot(dx, dz);
      if (d < radius && f.target > 0 && !(keepIds && keepIds.has(f.i))) {
        this.setFixture(f, 0, d / speed + Math.random() * 0.15, 0.35 + Math.random() * 0.4);
        list.push(f);
      }
    }
    return list;
  }

  restore(list, speed = 6, x = 0, z = 0) {
    const S = this.size;
    for (const f of list) {
      let dx = f.x - x, dz = f.z - z;
      dx -= Math.round(dx / S) * S;
      dz -= Math.round(dz / S) * S;
      f.target = f.baked;
      f.delay = Math.hypot(dx, dz) / speed + Math.random() * 0.4;
      f.dying = -1; // start-up blink
      f.fl = f.state === 'flicker';
    }
  }

  nearestFixture(x, z, onlyOn = true) {
    const c = this.cells;
    const ccx = Math.floor(x / 2.4), ccy = Math.floor(z / 2.4);
    let best = null, bd = 1e9;
    for (let dy = -2; dy <= 2; dy++)
      for (let dx = -2; dx <= 2; dx++) {
        const fi = this.byCell[mod(ccy + dy, c) * c + mod(ccx + dx, c)];
        if (fi < 0) continue;
        const f = this.fixtures[fi];
        if (onlyOn && f.s < 0.5) continue;
        let ddx = f.x - x, ddz = f.z - z;
        ddx -= Math.round(ddx / this.size) * this.size;
        ddz -= Math.round(ddz / this.size) * this.size;
        const d = ddx * ddx + ddz * ddz;
        if (d < bd) {
          bd = d;
          best = f;
        }
      }
    return best;
  }

  update(dt, px, pz) {
    const S = this.size;
    let changed = false;
    for (const f of this.fixtures) {
      if (!f.present) continue;
      let dx = f.x - px, dz = f.z - pz;
      dx -= Math.round(dx / S) * S;
      dz -= Math.round(dz / S) * S;
      const near = dx * dx + dz * dz < 45 * 45;
      let s = f.s;
      if (f.delay > 0) {
        f.delay -= dt;
        if (f.delay > 0) continue;
      }
      if (f.fl) {
        if (!near) continue;
        s = this._flicker(f, dt);
      } else if (f.dying > 0 && f.target === 0) {
        // short death stutter, then out
        f.dying -= dt;
        s = f.dying > 0 ? (Math.random() < 0.45 ? 1 : 0.05) : 0;
        if (f.dying <= 0 && near) this.events.push({ type: 'die', f });
      } else if (f.dying < 0 && f.target > 0) {
        // fluorescent start: blink a few times
        f.dying -= dt;
        const t = -f.dying;
        if (t < 0.9) s = t > 0.15 && Math.random() < 0.35 ? 0.85 : 0.04;
        else {
          s = f.target;
          f.dying = 0;
          if (near) this.events.push({ type: 'start', f });
        }
      } else {
        s = f.target;
      }
      if (Math.abs(s - f.s) > 0.004) {
        f.s = s;
        for (const t of f.texels) this.dirtyTexels.add(t);
        for (const ci of f.cells) this.dirtyCells.add(ci);
        changed = true;
      }
    }
    if (this.dirtyCells.size) {
      for (const ci of this.dirtyCells) {
        this._cell(ci);
        for (const t of this.cellTexels[ci]) this.dirtyTexels.add(t);
      }
      this.dirtyCells.clear();
    }
    if (this.dirtyTexels.size) {
      for (const t of this.dirtyTexels) this._texel(t);
      this.dirtyTexels.clear();
      this.fieldTex.needsUpdate = true;
    }
    if (changed) this.writeFixtures();
  }

  _flicker(f, dt) {
    // modes: 0 steady (slightly unstable), 1 sputter burst, 2 off, 3 restart
    f.flT -= dt;
    f.flPhase += dt;
    if (f.flT <= 0) {
      const r = Math.random();
      if (f.flMode === 0) {
        f.flMode = r < 0.7 ? 1 : 2;
        f.flT = f.flMode === 1 ? 0.25 + Math.random() * 1.4 : 0.8 + Math.random() * 4;
        this.events.push({ type: 'sputter', f });
      } else if (f.flMode === 2) {
        f.flMode = 3;
        f.flT = 0.4 + Math.random() * 0.6;
      } else {
        f.flMode = 0;
        f.flT = 1.5 + Math.random() * 7;
        if (f.flMode === 0 && r < 0.5) this.events.push({ type: 'start', f });
      }
    }
    switch (f.flMode) {
      case 0:
        return 0.93 + 0.07 * Math.sin(f.flPhase * 37.0) * Math.sin(f.flPhase * 3.1);
      case 1:
        return Math.random() < 0.5 ? (Math.random() < 0.5 ? 1 : 0.55) : 0.03;
      case 2:
        return 0.02;
      default:
        return Math.random() < 0.3 ? 0.9 : 0.06;
    }
  }
}
