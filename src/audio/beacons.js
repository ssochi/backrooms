// Sound beacons: steady sources (the camp radio, the TV, the fridge, the
// phone, drips) the player follows by ear. Sound in a building reaches you
// round corners, not through walls: each beacon is heard from the first
// opening along the walking path to it, as far away as that path is long,
// and duller the more corners the path turns.
import { wrapDelta } from '../core/util.js';

export class Beacons {
  constructor(game) {
    this.g = game;
    this.list = [];
    this.t = 0;
    this.k = 0;
  }

  /** spec: {id, clip, pos: [x, y, z], gain, ref, range, on, pattern(t) -> 0..1} */
  add(spec) {
    const b = { gain: 1, ref: 2, range: 70, on: true, level: 0, vx: spec.pos[0], vz: spec.pos[2], muffle: 0, ...spec };
    this.list.push(b);
    return b;
  }

  get(id) {
    return this.list.find((b) => b.id === id);
  }

  /** take a beacon away (its loop fades out) */
  remove(b, fade = 0.3) {
    if (!b) return;
    if (b.h) b.h.stop(fade);
    b.h = null;
    const i = this.list.indexOf(b);
    if (i >= 0) this.list.splice(i, 1);
    if (this.k >= this.list.length) this.k = 0;
  }

  start() {
    const a = this.g.audio;
    for (const b of this.list) {
      if (b.h || !a.has(b.clip)) continue;
      b.h = a.loop('beacon_' + b.id, b.clip, { pos: b.pos, gain: 0, ref: b.ref, rolloff: b.rolloff ?? 1.0, fadeIn: 0.1 });
      if (b.h && b.h.g._voice) b.h.g._voice.fixedOcc = true;
    }
  }

  stop(fade = 0.3) {
    for (const b of this.list) {
      if (b.h) b.h.stop(fade);
      b.h = null;
    }
  }

  update(dt) {
    const g = this.g;
    this.t += dt;
    if (!g.audio.enabled) return;
    const L = g.audio.listener;
    const lv = g.level;
    const S = lv.size;
    // one path query per frame, round robin
    const n = this.list.length;
    if (!n) return;
    this.k = (this.k + 1) % n;
    this.list.forEach((b, i) => {
      if (!b.h) return;
      const dx = lv.wrap ? wrapDelta(L.x, b.pos[0], S) : b.pos[0] - L.x;
      const dz = lv.wrap ? wrapDelta(L.z, b.pos[2], S) : b.pos[2] - L.z;
      const d = Math.hypot(dx, dz);
      const boost = b.boost || 1;
      const range = b.range * (boost > 1 ? 1.35 : 1);
      const want = b.on ? b.gain * boost * (b.pattern ? b.pattern(this.t) : 1) : 0;
      if (d > range) {
        b.h.set(0, 0.5);
        return;
      }
      if (i === this.k || b.dirty === undefined) this._route(b, L, dx, dz, d);
      const v = b.h.g._voice;
      if (v) {
        v.occK = 0;
        v.muffle = b.muffle;
      }
      b.h.move(L.x + b.vx, b.pos[1], L.z + b.vz);
      // fade out over the last fifth of the range
      const edge = Math.min(1, (range - d) / (range * 0.2));
      b.h.set(want * edge, 0.25);
    });
  }

  /** where the beacon seems to be: along the walking path, round corners */
  _route(b, L, dx, dz, d) {
    const lv = this.g.level;
    const grid = lv.grid;
    b.dirty = false;
    if (grid.los(L.x, L.z, L.x + dx, L.z + dz)) {
      b.vx = dx;
      b.vz = dz;
      b.muffle = 0;
      return;
    }
    const r = lv.nav.path(L.x, L.z, L.x + dx, L.z + dz, { player: true, partial: true, maxNodes: 2500 });
    if (!r || !r.points || !r.points.length) {
      b.vx = dx;
      b.vz = dz;
      b.muffle = 3;
      return;
    }
    // corners of the walking path (string-pulled by line of sight)
    const pts = lv.nav.smooth(r.points, L.x, L.z, false) || r.points;
    const cx = pts[0][0] - L.x, cz = pts[0][1] - L.z;
    const cl = Math.hypot(cx, cz) || 1;
    let len = cl;
    for (let k = 1; k < pts.length; k++) len += Math.hypot(pts[k][0] - pts[k - 1][0], pts[k][1] - pts[k - 1][1]);
    const turns = pts.length - 1;
    if (!r.found) len += Math.max(0, d - len * 0.5);
    b.vx = (cx / cl) * len;
    b.vz = (cz / cl) * len;
    b.muffle = Math.min(3, Math.floor((turns + 1) / 2) + (r.found ? 0 : 1));
  }
}
