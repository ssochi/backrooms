// Runtime light states on top of the baked lightmaps.
//
// Every ceiling fixture has a baked state (on / flicker => contributed to the
// bake; off / missing => did not) and a live intensity s(t). The field texture
// stores M = sum(w*s*b) / sum(w*b) per 0.6 m texel, where w is a smooth
// distance kernel that is zero when a wall blocks the fixture: multiplying the
// baked light by M dims exactly the areas whose fixtures went dark.
// A second small texture (one texel per 2.4 m cell) drives the emissive lens.
import * as THREE from 'three';
import { mod, rng, clamp } from '../core/util.js';

const FIELD_M = 0.6;
const RADIUS = 5.0;
const SIGMA = 2.3;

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
    this.dirtyTexels = new Set();
    this.recomputeAll();
    this.writeFixtures();
    this.events = []; // {type:'sputter'|'start'|'die', fixture} consumed by audio
  }

  _buildKernel() {
    const n = this.res, S = this.size, g = this.grid;
    const c = this.cells;
    const rc = Math.ceil(RADIUS / 2.4) + 1;
    this.texW = new Array(n * n);
    for (let ty = 0; ty < n; ty++) {
      for (let tx = 0; tx < n; tx++) {
        const x = (tx + 0.5) * FIELD_M, z = (ty + 0.5) * FIELD_M;
        const list = [];
        const ccx = Math.floor(x / 2.4), ccy = Math.floor(z / 2.4);
        for (let dy = -rc; dy <= rc; dy++) {
          for (let dx = -rc; dx <= rc; dx++) {
            const fi = this.byCell[mod(ccy + dy, c) * c + mod(ccx + dx, c)];
            if (fi < 0) continue;
            const f = this.fixtures[fi];
            // wrapped delta
            let ddx = f.x - x, ddz = f.z - z;
            ddx -= Math.round(ddx / S) * S;
            ddz -= Math.round(ddz / S) * S;
            const d2 = ddx * ddx + ddz * ddz;
            if (d2 > RADIUS * RADIUS) continue;
            if (!g.los(x, z, x + ddx, z + ddz)) continue;
            const w = Math.exp(-d2 / (2 * SIGMA * SIGMA));
            list.push(fi, w);
            f.texels.push(ty * n + tx);
          }
        }
        this.texW[ty * n + tx] = list;
      }
    }
  }

  _texel(t) {
    const list = this.texW[t];
    let num = 0, den = 0;
    for (let k = 0; k < list.length; k += 2) {
      const f = this.fixtures[list[k]];
      const w = list[k + 1];
      if (f.baked) {
        num += w * f.s;
        den += w;
      }
    }
    const M = den > 1e-4 ? num / den : 1;
    this.fieldData[t * 4] = clamp(Math.round(M * 127.5), 0, 255);
  }

  recomputeAll() {
    const n = this.res;
    for (let t = 0; t < n * n; t++) this._texel(t);
    this.fieldTex.needsUpdate = true;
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
        changed = true;
      }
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
