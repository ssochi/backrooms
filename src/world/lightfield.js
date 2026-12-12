// Runtime light states on top of the baked lightmaps.
//
// Every fixture has a baked state (on / flicker => in the bake; off / broken /
// missing => not) and a live intensity s(t). The field texture stores a
// multiplier M per 0.6 m texel; multiplying the baked light by M dims exactly
// the places whose fixtures went dark:
//   M = (sum_direct w*s + REG_W * Mreg) / (sum_direct w + REG_W)
// The direct sum runs over fixtures within RADIUS that the texel can see
// (soft: three rays across the fixture, so shadow edges get a penumbra),
// weighted by power. Mreg is the state of the neighbourhood (every baked
// fixture within REG_R, no visibility) and carries the light that reaches a
// texel only by bouncing.
//
// The field texture also stores, per texel, whether it connects to its +x and
// +z neighbours (no wall between their points): the shaders blend only the
// texels reachable from the shaded point, so light state never bleeds under a
// wall into the next room (see fieldAt in shaders.js).
//
// Lobby zones (fixtures on the 2.4 m ceiling grid) also get a per-cell
// fixture texture for the procedural troffer lenses; other zones draw their
// fixtures as models that read a per-fixture state texture.
import * as THREE from 'three';
import { mod, rng, clamp } from '../core/util.js';

const FIELD_M = 0.6;
const RADIUS = 5.5;
const SIGMA = 2.3;
const REG_R = 9.6;
const REG_SIGMA = 4.0;
const REG_W = 0.06;
const BUCKET = 2.4;
const REF_POWER = 55;

export class LightField {
  /** zone: {W, D, wrap, kind, lights} ; grid: the zone's Grid */
  constructor(zone, grid, opts = {}) {
    this.W = zone.W;
    this.D = zone.D;
    this.wrap = zone.wrap;
    this.size = zone.wrap ? zone.W : Infinity;
    this.grid = grid;
    this.resX = Math.round(this.W / FIELD_M);
    this.resZ = Math.round(this.D / FIELD_M);
    this.res = this.resX; // (square lobby)
    this.bx = Math.ceil(this.W / BUCKET);
    this.bz = Math.ceil(this.D / BUCKET);
    const R = rng((zone.seed || 1) ^ 0x5bd1e995);
    this.fixtures = zone.lights.map((L, i) => {
      const baked = L.state === 'on' || L.state === 'flicker' ? 1 : 0;
      // baked on but switched off when the zone loads (a light switch, a
      // pull chain): turning it on brings back exactly its baked light
      const live = L.live === 'off' ? 0 : baked;
      const x = L.pos ? L.pos[0] : L.x;
      const y = L.pos ? L.pos[1] : zone.ceil || 2.75;
      const z = L.pos ? L.pos[2] : L.z;
      return {
        i,
        id: L.id ?? i,
        kind: L.kind || 'troffer',
        circuit: L.circuit || 'main',
        x,
        y,
        z,
        power: L.power ?? REF_POWER,
        cx: L.cell ? L.cell[0] : Math.floor(x / 2.4),
        cy: L.cell ? L.cell[1] : Math.floor(z / 2.4),
        state: L.state,
        baked,
        live0: live, // how a run of the tape starts
        s: live, // live intensity
        target: live, // desired steady intensity
        present: L.state !== 'missing',
        tint: R() < 0.18 ? 0.6 + R() * 0.4 : R() * 0.25,
        // flicker schedule
        fl: L.state === 'flicker' && live > 0,
        flT: R() * 6,
        flMode: 0,
        flPhase: R() * 100,
        dying: 0,
        delay: 0,
        texels: [],
        cells: [],
      };
    });
    // spatial buckets for neighbour queries
    this.buckets = Array.from({ length: this.bx * this.bz }, () => []);
    for (const f of this.fixtures) this.buckets[this._bucket(f.x, f.z)].push(f.i);
    // lobby lens grid: one fixture per 2.4 m cell
    this.lensGrid = zone.kind === 'lobby' || zone.fixtureGrid;
    this.cells = Math.round(this.W / 2.4);
    this.byCell = new Int32Array(this.cells * Math.round(this.D / 2.4)).fill(-1);
    // (only troffers sit in the ceiling grid: an exit sign, a bulkhead, a
    // pendant or a TV in a cell is not a lens there)
    if (this.lensGrid) for (const f of this.fixtures) if (f.kind === 'troffer') this.byCell[mod(f.cy, this.cells) * this.cells + mod(f.cx, this.cells)] = f.i;

    // field texture: r = M / 2, g = open to +x, b = open to +z
    const nx = this.resX, nz = this.resZ;
    this.fieldData = new Uint8Array(nx * nz * 4).fill(128);
    this.fieldTex = new THREE.DataTexture(this.fieldData, nx, nz, THREE.RGBAFormat, THREE.UnsignedByteType);
    this.fieldTex.magFilter = this.fieldTex.minFilter = THREE.NearestFilter;
    this.fieldTex.wrapS = this.fieldTex.wrapT = this.wrap ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping;
    this.fieldTex.generateMipmaps = false;
    this.fieldTex.flipY = false;

    // per-fixture state (for fixture models): r = s, g = present
    const nf = Math.max(1, this.fixtures.length);
    this.stateW = Math.min(nf, 1024);
    this.stateH = Math.ceil(nf / this.stateW);
    this.stateData = new Uint8Array(this.stateW * this.stateH * 4);
    this.stateTex = new THREE.DataTexture(this.stateData, this.stateW, this.stateH, THREE.RGBAFormat, THREE.UnsignedByteType);
    this.stateTex.magFilter = this.stateTex.minFilter = THREE.NearestFilter;
    this.stateTex.generateMipmaps = false;
    this.stateTex.flipY = false;

    // lens texture (lobby): per 2.4 m cell
    const c = this.cells;
    this.fxData = new Uint8Array(c * c * 4);
    this.fxTex = new THREE.DataTexture(this.fxData, c, c, THREE.RGBAFormat, THREE.UnsignedByteType);
    this.fxTex.magFilter = this.fxTex.minFilter = THREE.NearestFilter;
    this.fxTex.wrapS = this.fxTex.wrapT = THREE.RepeatWrapping;
    this.fxTex.generateMipmaps = false;
    this.fxTex.flipY = false;

    this.dirtyTexels = new Set();
    this.dirtyCells = new Set();
    this.events = []; // {type:'sputter'|'start'|'die', f} consumed by audio
    this.built = false;
    if (!opts.defer) this.build();
  }

  /** build everything now (a loading screen) */
  build() {
    const t0 = performance.now();
    for (const _ of this._steps());
    this._finish(t0);
  }

  /** build in slices of ~budget ms, awaiting pause() between them (a zone
   *  loading in the background while you play) */
  async buildAsync(pause, budget = 6) {
    const t0 = performance.now();
    let ts = performance.now();
    for (const _ of this._steps()) {
      if (performance.now() - ts > budget) {
        await pause();
        ts = performance.now();
      }
    }
    this._finish(t0);
  }

  *_steps() {
    yield* this._buildPoints();
    yield* this._buildKernel();
    yield* this._buildOpen();
  }

  _finish(t0) {
    this.buildMs = performance.now() - t0;
    this.recomputeAll();
    this.writeFixtures();
    this.built = true;
  }

  // ------------------------------------------------------------------ helpers
  _bucket(x, z) {
    let bx = Math.floor(x / BUCKET), bz = Math.floor(z / BUCKET);
    if (this.wrap) {
      bx = mod(bx, this.bx);
      bz = mod(bz, this.bz);
    } else {
      bx = clamp(bx, 0, this.bx - 1);
      bz = clamp(bz, 0, this.bz - 1);
    }
    return bz * this.bx + bx;
  }
  _d(a, b, S) {
    let d = b - a;
    if (this.wrap) d -= Math.round(d / S) * S;
    return d;
  }
  /** call fn(f, dx, dz, d2) for every fixture within r of (x, z) */
  nearby(x, z, r, fn) {
    const k = Math.ceil(r / BUCKET);
    const bx0 = Math.floor(x / BUCKET), bz0 = Math.floor(z / BUCKET);
    const seen = this.wrap && (2 * k + 1 > this.bx || 2 * k + 1 > this.bz) ? new Set() : null;
    for (let dz = -k; dz <= k; dz++) {
      for (let dx = -k; dx <= k; dx++) {
        let bx = bx0 + dx, bz = bz0 + dz;
        if (this.wrap) {
          bx = mod(bx, this.bx);
          bz = mod(bz, this.bz);
        } else if (bx < 0 || bz < 0 || bx >= this.bx || bz >= this.bz) continue;
        const bi = bz * this.bx + bx;
        if (seen) {
          if (seen.has(bi)) continue;
          seen.add(bi);
        }
        for (const fi of this.buckets[bi]) {
          const f = this.fixtures[fi];
          const ddx = this._d(x, f.x, this.W), ddz = this._d(z, f.z, this.D);
          const d2 = ddx * ddx + ddz * ddz;
          if (d2 <= r * r) fn(f, ddx, ddz, d2);
        }
      }
    }
  }

  /** where each texel is evaluated: its centre, or a free point inside it */
  *_buildPoints() {
    const nx = this.resX, nz = this.resZ, g = this.grid;
    this.px = new Float32Array(nx * nz);
    this.pz = new Float32Array(nx * nz);
    const offs = [[0, 0], [0.2, 0], [-0.2, 0], [0, 0.2], [0, -0.2], [0.2, 0.2], [-0.2, -0.2], [0.2, -0.2], [-0.2, 0.2]];
    for (let tz = 0; tz < nz; tz++) {
      if (tz % 16 === 0) yield;
      for (let tx = 0; tx < nx; tx++) {
        const t = tz * nx + tx;
        const cx = (tx + 0.5) * FIELD_M, cz = (tz + 0.5) * FIELD_M;
        let x = cx, z = cz;
        for (const [ox, oz] of offs) {
          const i = g.cell(cx + ox, cz + oz);
          if (i >= 0 && !g.blockSight[i]) {
            x = cx + ox;
            z = cz + oz;
            break;
          }
        }
        this.px[t] = x;
        this.pz[t] = z;
      }
    }
  }

  *_buildKernel() {
    const nx = this.resX, nz = this.resZ, g = this.grid;
    const off = new Uint32Array(nx * nz + 1);
    const idx = [], wts = [];
    for (const f of this.fixtures) f.texels = [];
    for (let t = 0; t < nx * nz; t++) {
      if ((t & 511) === 0) yield;
      off[t] = idx.length;
      const x = this.px[t], z = this.pz[t];
      this.nearby(x, z, RADIUS, (f, ddx, ddz, d2) => {
        if (!f.baked) return;
        // soft visibility: fixture centre (x2) and two points across it
        const d = Math.sqrt(d2) || 1;
        const sx = (-ddz / d) * 0.45, sz = (ddx / d) * 0.45;
        let vis = g.los(x, z, x + ddx, z + ddz) ? 2 : 0;
        if (g.los(x, z, x + ddx + sx, z + ddz + sz)) vis++;
        if (g.los(x, z, x + ddx - sx, z + ddz - sz)) vis++;
        if (!vis) return;
        idx.push(f.i);
        wts.push((vis / 4) * (f.power / REF_POWER) * Math.exp(-d2 / (2 * SIGMA * SIGMA)));
        f.texels.push(t);
      });
    }
    off[nx * nz] = idx.length;
    this.kOff = off;
    this.kIdx = Uint32Array.from(idx);
    this.kW = Float32Array.from(wts);

    // regional: every baked fixture within REG_R of a bucket centre
    const B = this.bx * this.bz;
    this.regM = new Float32Array(B).fill(1);
    this.regList = new Array(B);
    for (const f of this.fixtures) f.cells = [];
    for (let bz = 0; bz < this.bz; bz++) {
      yield;
      for (let bx = 0; bx < this.bx; bx++) {
        const bi = bz * this.bx + bx;
        const list = [];
        this.nearby((bx + 0.5) * BUCKET, (bz + 0.5) * BUCKET, REG_R, (f, ddx, ddz, d2) => {
          if (!f.baked) return;
          list.push(f.i, (f.power / REF_POWER) * Math.exp(-d2 / (2 * REG_SIGMA * REG_SIGMA)));
          f.cells.push(bi);
        });
        this.regList[bi] = list;
      }
    }
    // each texel reads the regional state bilinearly from the 4 nearest buckets
    this.tCell = new Int32Array(nx * nz * 4);
    this.tCellW = new Float32Array(nx * nz * 4);
    this.cellTexels = Array.from({ length: B }, () => []);
    for (let tz = 0; tz < nz; tz++) {
      for (let tx = 0; tx < nx; tx++) {
        const t = tz * nx + tx;
        const u = ((tx + 0.5) * FIELD_M) / BUCKET - 0.5, v = ((tz + 0.5) * FIELD_M) / BUCKET - 0.5;
        const u0 = Math.floor(u), v0 = Math.floor(v), fu = u - u0, fv = v - v0;
        const cs = [
          [u0, v0, (1 - fu) * (1 - fv)],
          [u0 + 1, v0, fu * (1 - fv)],
          [u0, v0 + 1, (1 - fu) * fv],
          [u0 + 1, v0 + 1, fu * fv],
        ];
        for (let k = 0; k < 4; k++) {
          let cx = cs[k][0], cz = cs[k][1];
          if (this.wrap) {
            cx = mod(cx, this.bx);
            cz = mod(cz, this.bz);
          } else {
            cx = clamp(cx, 0, this.bx - 1);
            cz = clamp(cz, 0, this.bz - 1);
          }
          const ci = cz * this.bx + cx;
          this.tCell[t * 4 + k] = ci;
          this.tCellW[t * 4 + k] = cs[k][2];
          if (cs[k][2] > 0) this.cellTexels[ci].push(t);
        }
      }
    }
    for (let ci = 0; ci < B; ci++) this._cell(ci);
  }

  /** can each texel's point see its +x and +z neighbours' points? */
  *_buildOpen() {
    const nx = this.resX, nz = this.resZ, g = this.grid, d = this.fieldData;
    for (let tz = 0; tz < nz; tz++) {
      if (tz % 16 === 0) yield;
      for (let tx = 0; tx < nx; tx++) {
        const t = tz * nx + tx;
        const x = this.px[t], z = this.pz[t];
        const open = [0, 0];
        for (let k = 0; k < 2; k++) {
          let ux = tx + (k === 0 ? 1 : 0), uz = tz + (k === 1 ? 1 : 0);
          if (this.wrap) {
            ux = mod(ux, nx);
            uz = mod(uz, nz);
          } else if (ux >= nx || uz >= nz) continue;
          const u = uz * nx + ux;
          // the neighbour's point, next to this one (across the wrap seam too)
          const qx = x + this._d(x, this.px[u], this.W), qz = z + this._d(z, this.pz[u], this.D);
          open[k] = g.los(x, z, qx, qz) ? 255 : 0;
        }
        d[t * 4 + 1] = open[0];
        d[t * 4 + 2] = open[1];
        d[t * 4 + 3] = 255;
      }
    }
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
    const B = this.bx * this.bz;
    for (let ci = 0; ci < B; ci++) this._cell(ci);
    for (let t = 0; t < this.resX * this.resZ; t++) this._texel(t);
    this.fieldTex.needsUpdate = true;
  }

  /** every fixture back to its baked state (a new run of the tape) */
  resetAll() {
    for (const f of this.fixtures) {
      f.s = f.target = f.live0;
      f.fl = f.state === 'flicker' && f.live0 > 0;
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
    const c = this.cells, d = this.fxData, sd = this.stateData;
    for (const f of this.fixtures) {
      const sv = clamp(Math.round(f.s * 255), 0, 255);
      sd[f.i * 4] = sv;
      sd[f.i * 4 + 1] = f.present ? 255 : 0;
      sd[f.i * 4 + 2] = Math.round(f.tint * 255);
      sd[f.i * 4 + 3] = 255;
      if (this.lensGrid && f.kind === 'troffer') {
        const o = (mod(f.cy, c) * c + mod(f.cx, c)) * 4;
        d[o] = sv;
        d[o + 1] = f.present ? 255 : 128;
        d[o + 2] = Math.round(f.tint * 255);
        d[o + 3] = 255;
      }
    }
    this.fxTex.needsUpdate = true;
    this.stateTex.needsUpdate = true;
  }

  /** current multiplier at a map position (CPU side, for audio / AI / fog) */
  sample(x, z) {
    let tx = Math.floor(x / FIELD_M), tz = Math.floor(z / FIELD_M);
    if (this.wrap) {
      tx = mod(tx, this.resX);
      tz = mod(tz, this.resZ);
    } else {
      tx = clamp(tx, 0, this.resX - 1);
      tz = clamp(tz, 0, this.resZ - 1);
    }
    return this.fieldData[(tz * this.resX + tx) * 4] / 127.5;
  }

  /** brightness of live fixtures around a point (0..~1.5), cheap */
  litness(x, z) {
    let sum = 0;
    this.nearby(x, z, 3.6, (f, dx, dz, d2) => {
      if (f.power < 5) return;
      sum += f.s * Math.min(1, f.power / REF_POWER) * (d2 < 1.44 ? 1 : 0.35);
    });
    return sum;
  }

  setFixture(f, target, delay = 0, dying = 0) {
    f.target = target;
    f.delay = delay;
    f.dying = dying;
    f.fl = false;
  }

  /** switch off all fixtures within radius of (x,z), as a wave (speed m/s) */
  blackout(x, z, radius, speed = 9, keepIds = null, circuit = null) {
    const list = [];
    for (const f of this.fixtures) {
      if (circuit && f.circuit !== circuit) continue;
      const d = Math.hypot(this._d(x, f.x, this.W), this._d(z, f.z, this.D));
      if (d < radius && f.target > 0 && !(keepIds && keepIds.has(f.i))) {
        this.setFixture(f, 0, d / speed + Math.random() * 0.15, 0.35 + Math.random() * 0.4);
        list.push(f);
      }
    }
    return list;
  }

  restore(list, speed = 6, x = 0, z = 0) {
    for (const f of list) {
      f.target = f.baked;
      f.delay = Math.hypot(this._d(x, f.x, this.W), this._d(z, f.z, this.D)) / speed + Math.random() * 0.4;
      f.dying = -1; // start-up blink
      f.fl = f.state === 'flicker';
    }
  }

  /** a tube sputters for a moment and comes back */
  sputter(f, dur = 1) {
    f.spT = dur;
    this.events.push({ type: 'sputter', f });
  }

  /** fixtures within r of (x, z) sag to 50-75 % and flutter at 8-15 Hz
   *  (the tall one's tell); call every frame it applies, it fades after */
  sag(x, z, r, k = 1, hold = 0.3) {
    this.nearby(x, z, r, (f, dx, dz, d2) => {
      const a = k * (1 - 0.4 * Math.sqrt(d2) / r);
      if (a > (f.sagK || 0)) f.sagK = a;
      f.sagHold = Math.max(f.sagHold || 0, hold);
    });
  }

  nearestFixture(x, z, onlyOn = true, r = 5) {
    let best = null, bd = 1e9;
    this.nearby(x, z, r, (f, dx, dz, d2) => {
      if (onlyOn && f.s < 0.5) return;
      if (d2 < bd) {
        bd = d2;
        best = f;
      }
    });
    return best;
  }

  update(dt, px, pz) {
    let changed = false;
    for (const f of this.fixtures) {
      if (!f.present) continue;
      const dx = this._d(px, f.x, this.W), dz = this._d(pz, f.z, this.D);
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
      if (f.spT > 0) {
        f.spT -= dt;
        if (s > 0.2) s = Math.random() < 0.45 ? s * (Math.random() < 0.5 ? 1 : 0.55) : 0.04;
        if (f.spT <= 0) s = f.target;
      }
      if (f.sagK > 0) {
        if (f.sagHold > 0) f.sagHold -= dt;
        else f.sagK = Math.max(0, f.sagK - dt * 0.9);
        f.sagPh = (f.sagPh || f.flPhase) + dt * (8 + f.tint * 7) * Math.PI * 2;
        s *= 1 - Math.min(1, f.sagK) * (0.25 + 0.25 * (0.5 + 0.5 * Math.sin(f.sagPh)));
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
        if (r < 0.5) this.events.push({ type: 'start', f });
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

  dispose() {
    this.fieldTex.dispose();
    this.fxTex.dispose();
    this.stateTex.dispose();
  }
}
