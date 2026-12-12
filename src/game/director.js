// The director (docs/DESIGN_V2.md §5.1). The authored beats (the camp, the
// sighting, the blackout...) are few; between them the building should not
// go dead, and it should not perform either. The director keeps a phase
//   calm -> unease -> calm ...     contact (the tall one is out) -> aftermath
// and an intensity, and spends small, ambiguous things in unease: a tube
// ahead sputters, the hum sags for a breath, a light dies somewhere behind
// you, something knocks in a pipe two rooms away. Most of them mean nothing.
//
// The tells mean it, every time: while the tall one is out the lights near it
// sag and flutter, the hum ducks the closer it is, and (once it has been close
// to you before) the camera picks up interference near it.
import { clamp, wrapDelta, mod } from '../core/util.js';

const rand = (a, b) => a + Math.random() * (b - a);

// the building's own noises: [id, weight, near, far, height, gain, ref]
const AMBIENT = [
  ['pipe_knock', 1.0, 8, 26, 2.6, 0.8, 2.0],
  ['duct_pop', 1.0, 6, 22, 2.75, 0.75, 2.0],
  ['tile_shift', 0.7, 6, 18, 2.75, 0.7, 1.6],
  ['chair_scrape', 0.5, 12, 30, 0.4, 0.7, 2.2],
  ['door_far', 0.6, 18, 36, 1.2, 0.9, 3.0],
  ['relay_click', 0.6, 5, 18, 2.4, 0.6, 1.5],
  ['wall_knock', 0.35, 7, 15, 1.1, 0.7, 1.8],
  ['thud_far', 0.6, 18, 36, 0.5, 1.0, 3.0],
  ['distant_bang', 0.5, 20, 40, 1.5, 0.9, 3.0],
  ['creak', 0.8, 8, 24, 2.2, 0.75, 2.0],
];

function pick(list, w = (x) => x[1]) {
  let sum = 0;
  for (const x of list) sum += w(x);
  let r = Math.random() * sum;
  for (const x of list) if ((r -= w(x)) <= 0) return x;
  return list[list.length - 1];
}

export class Director {
  /** opts: per-area settings; keep: light circuits it never touches;
   *  safe(where): rooms where nothing happens */
  constructor(chapter, opts = {}) {
    this.ch = chapter;
    this.g = chapter.g;
    this.o = {
      calm: [90, 240],
      firstCalm: 150,
      unease: [60, 150],
      acts: [2, 4],
      gap: [15, 40],
      after: [60, 120],
      amb: [60, 150],
      maxDead: 4,
      keep: ['kitchen', 'tv', 'emergency', 'camp', 'stair'],
      safe: () => false,
      ...opts,
    };
    this.phase = 'calm';
    this.phaseT = 0;
    this.len = rand(this.o.firstCalm, Math.max(this.o.firstCalm + 1, this.o.calm[1]));
    this.intensity = 0;
    this.wrote = 0;
    this.ambT = rand(25, 55);
    this.actT = 0;
    this.acts = 0;
    this.want = 0;
    this.dead = 0;
    this.steps = 0;
    this.dipT = 0;
    this.dipK = 0;
    this.prel = null;
    this.noticed = false;
    this.closeNow = false;
    this.closeBefore = false;
    this.crackleT = 0;
    this.cells = new Set();
    this.progressT = 0;
    this.lostStage = 0;
    this.lastAmb = null;
    this.log = [];
    this.g.soundscape.directed = true;
  }

  /** the next zone's chapter takes over */
  dispose() {
    const g = this.g;
    g.soundscape.duck = 0;
    g.cam.interference = 0;
    if (this.damaged) g.cam.trackingTarget = 0;
  }

  // ------------------------------------------------------------------ phases
  _enter(phase) {
    const o = this.o;
    if (this.phase === 'contact' && phase === 'aftermath' && this.closeNow) this.closeBefore = true;
    this.phase = phase;
    this.phaseT = 0;
    if (phase === 'calm') this.len = rand(o.calm[0], o.calm[1]);
    else if (phase === 'unease') {
      this.len = rand(o.unease[0], o.unease[1]);
      this.acts = 0;
      this.want = Math.round(rand(o.acts[0], o.acts[1] + 0.49));
      this.actT = rand(6, 14);
    } else if (phase === 'aftermath') this.len = rand(o.after[0], o.after[1]);
    else if (phase === 'contact') {
      this.noticed = false;
      this.closeNow = false;
    }
    this._log('phase ' + phase);
  }

  _log(s) {
    this.log.push([Math.round(this.ch.t * 10) / 10, s]);
    if (this.log.length > 60) this.log.shift();
  }

  /** nothing small happens now: a scene, a safe room, a lost player */
  quiet() {
    const ch = this.ch, g = this.g;
    return !!(ch.seq || ch.chase || ch.sight || g.reading || this.prel || this.lostStage > 0 || this.o.safe(ch.where));
  }

  /** before an encounter: the hum drains for `secs`, then fn() */
  prelude(secs, fn) {
    this.prel = { t: secs, fn };
  }

  update(dt) {
    const g = this.g, e = g.entity, p = g.player;
    const lv = g.level;
    // (asleep in its corner it is part of the room, not an encounter)
    const out = e.state !== 'hidden' && e.state !== 'sleep';
    this.phaseT += dt;

    // progress: somewhere new (4.8 m cells)
    const S = lv.wrap ? lv.size : 0;
    const cx = Math.floor((S ? mod(p.x, S) : p.x) / 4.8), cz = Math.floor((S ? mod(p.z, S) : p.z) / 4.8);
    const key = cx * 4096 + cz;
    if (!this.cells.has(key)) {
      this.cells.add(key);
      this.progressT = 0;
    } else if (!this.ch.seq) this.progressT += dt;
    this._lost();

    if (out && this.phase !== 'contact') this._enter('contact');
    else if (!out && this.phase === 'contact') this._enter('aftermath');
    if (this.phase === 'calm' && this.phaseT > this.len) this._enter('unease');
    else if (this.phase === 'unease') {
      this.actT -= dt;
      if (this.actT <= 0 && this.acts < this.want) {
        if (!this.quiet() && this._act()) {
          this.acts++;
          this.actT = rand(this.o.gap[0], this.o.gap[1]);
        } else this.actT = 4;
      }
      if (this.phaseT > this.len) this._enter('calm');
    } else if (this.phase === 'aftermath' && this.phaseT > this.len) this._enter('calm');

    this._ambient(dt);
    this._tells(dt);
    this._intensity(dt);
    this._damage(dt);
  }

  /** the camera hit the floor: the tape tracks badly now and then */
  _damage(dt) {
    if (!this.damaged) return;
    const cam = this.g.cam;
    this.dmgT = (this.dmgT ?? rand(6, 14)) - dt;
    if (this.dmgOn > 0) {
      this.dmgOn -= dt;
      if (this.dmgOn <= 0) cam.trackingTarget = 0;
    } else if (this.dmgT <= 0) {
      this.dmgT = rand(9, 28);
      this.dmgOn = rand(0.25, 0.8);
      cam.trackingTarget = rand(0.25, 0.55);
    }
  }

  /** no progress for a long time: no scares; the guide gets easier to hear;
   *  words only much later */
  _lost() {
    const ch = this.ch;
    if (this.progressT < 150) {
      if (this.lostStage) {
        this.lostStage = 0;
        if (ch.onLost) ch.onLost(0);
      }
      return;
    }
    const stage = this.progressT > 300 ? 2 : 1;
    if (stage !== this.lostStage) {
      this.lostStage = stage;
      this._log('lost ' + stage);
      if (ch.onLost) ch.onLost(stage);
    }
  }

  // ------------------------------------------------------------- intensity
  _intensity(dt) {
    const g = this.g, e = g.entity, ss = g.soundscape;
    // a beat may have raised (or the kitchen lowered) fear since last frame
    let I = Math.abs(ss.fear - this.wrote) > 1e-4 ? ss.fear : this.intensity;
    const out = e.state !== 'hidden' && e.state !== 'sleep';
    const d = out ? e.distToPlayer ?? 99 : 99;
    if (out && e.root.visible) {
      const onScreen = g.isOnScreen(e.x, (e.fy || 0) + 2.0, e.z);
      if (onScreen && d < 30 && !this.noticed) {
        this.noticed = true;
        I += 0.3;
      }
      if (onScreen && d < 20) I += 0.08 * dt;
      if (e.state === 'chase' && d < 10) I += 0.15 * dt;
    }
    if (!(out && d < 30)) I -= 0.03 * dt;
    this.intensity = clamp(I, 0, 1);
    ss.fear = this.wrote = this.intensity;
  }

  // ------------------------------------------------------------------ tells
  _tells(dt) {
    const g = this.g, e = g.entity, ss = g.soundscape;
    let duck = 0, itf = 0;
    if (e.state !== 'hidden' && e.state !== 'sleep' && e.root.visible) {
      const d = e.distToPlayer ?? 99;
      g.level.lights.sag(e.x, e.z, 4.8, 1);
      duck = d < 6 ? 0.75 : d < 15 ? 0.5 : 0; // -12 dB / -6 dB
      if (d < 8) this.closeNow = true;
      // the autofocus hunts toward it where you can't see it (dark, or round a corner)
      this.afT = (this.afT ?? 2) - dt;
      if (this.afT <= 0 && d < 15 && d > 2) {
        const p = g.player, S = g.level.size;
        const dx = wrapDelta(p.x, e.x, S), dz = wrapDelta(p.z, e.z, S);
        const [fx, fz] = this._fwd();
        const ahead = (dx * fx + dz * fz) / (d || 1) > 0.6;
        const hidden = g.level.lights.litness(e.x, e.z) < 0.25 || !g.level.grid.los(p.x, p.z, p.x + dx, p.z + dz);
        this.afT = rand(3, 7);
        if (ahead && hidden) g.afHunt = { d, t: rand(0.4, 0.8) };
      }
      if (this.closeBefore) {
        itf = clamp((8 - d) / 8, 0, 1);
        if (d < 2.2) {
          this.crackleT -= dt;
          if (this.crackleT <= 0) {
            this.crackleT = rand(0.35, 1.1);
            g.audio.play('static_burst', { gain: 0.1 + Math.random() * 0.08, bus: 'tape', rate: 1.4 });
          }
        }
      }
    }
    if (this.dipT > 0) {
      this.dipT -= dt;
      duck = Math.max(duck, this.dipK);
    }
    if (this.prel) {
      duck = Math.max(duck, 0.8);
      this.prel.t -= dt;
      if (this.prel.t <= 0) {
        const fn = this.prel.fn;
        this.prel = null;
        fn();
      }
    }
    ss.duck = duck;
    g.cam.interference = itf;
  }

  // ---------------------------------------------------------- small actions
  /** one small unease action; false if none fits here */
  _act() {
    const g = this.g, p = g.player;
    const L = g.level.lights;
    const lit = L.litness(p.x, p.z) > 0.3 && g.soundscape.silence < 0.5;
    const opts = [['noise', 3]];
    if (lit) opts.push(['sputter', 3], ['dip', 2], ['sag', 1.5]);
    if (lit && this.dead < this.o.maxDead) opts.push(['die', 1.2]);
    if (this.ch.flags && this.ch.flags.sighting && this.steps < 2 && this.intensity < 0.5) opts.push(['steps', 1]);
    for (let k = 0; k < 4 && opts.length; k++) {
      const a = pick(opts);
      if (this['_' + a[0]]()) {
        this._log(a[0]);
        return true;
      }
      opts.splice(opts.indexOf(a), 1);
    }
    return false;
  }

  _fwd() {
    const y = this.g.player.yaw;
    return [-Math.sin(y), -Math.cos(y)];
  }

  /** fixtures near the player matching fn(f, dx, dz, d, dot) */
  _fixtures(r, fn) {
    const g = this.g, p = g.player, L = g.level.lights;
    const [fx, fz] = this._fwd();
    const out = [];
    const keep = this.o.keep;
    L.nearby(p.x, p.z, r, (f, dx, dz, d2) => {
      if (!f.present || f.s < 0.8 || f.target < 0.8 || keep.includes(f.circuit)) return;
      const d = Math.sqrt(d2) || 1;
      if (fn(f, dx, dz, d, (dx * fx + dz * fz) / d)) out.push(f);
    });
    return out;
  }

  /** a tube ahead sputters */
  _sputter() {
    const g = this.g, p = g.player;
    const grid = g.level.grid;
    const c = this._fixtures(22, (f, dx, dz, d, dot) => d > 6 && dot > 0.82 && grid.los(p.x, p.z, p.x + dx, p.z + dz));
    if (!c.length) return false;
    g.level.lights.sputter(c[(Math.random() * c.length) | 0], rand(0.6, 1.6));
    return true;
  }

  /** the hum sags for a breath (a tell's look-alike) */
  _dip() {
    const g = this.g, p = g.player;
    this.dipT = rand(1.4, 2.8);
    this.dipK = rand(0.35, 0.55);
    const f = g.level.lights.nearestFixture(p.x, p.z, true, 6);
    if (f && g.audio.has('relay_click')) {
      const S = g.level.size;
      g.audio.play3D('relay_click', p.x + wrapDelta(p.x, f.x, S), f.y ?? 2.6, p.z + wrapDelta(p.z, f.z, S), { gain: 0.45, ref: 1.5 });
    }
    return true;
  }

  /** the light over you dims and flutters for a moment (a tell's look-alike) */
  _sag() {
    const g = this.g, p = g.player;
    const f = g.level.lights.nearestFixture(p.x, p.z, true, 3);
    if (!f || this.o.keep.includes(f.circuit)) return false;
    g.level.lights.sag(f.x, f.z, 0.5, 0.85, rand(0.8, 1.8));
    return true;
  }

  /** a tube somewhere behind you goes out, for good */
  _die() {
    const g = this.g;
    const c = this._fixtures(24, (f, dx, dz, d, dot) => d > 9 && dot < -0.25 && f.state === 'on');
    if (!c.length) return false;
    const f = c[(Math.random() * c.length) | 0];
    g.level.lights.setFixture(f, 0, 0, rand(0.5, 1.1));
    this.dead++;
    return true;
  }

  /** a few heavy steps somewhere far off, out of sight (it is around) */
  _steps() {
    const g = this.g, p = g.player;
    const grid = g.level.grid;
    for (let k = 0; k < 10; k++) {
      const a = Math.random() * Math.PI * 2, r = rand(22, 32);
      let x = p.x + Math.cos(a) * r, z = p.z + Math.sin(a) * r;
      [x, z] = grid.nearestFree(x, z, 0.36, true);
      if (grid.los(p.x, p.z, x, z)) continue;
      if (!g.level.wrap && (x < 0 || z < 0 || x > g.level.W || z > g.level.D)) continue;
      const n = 3 + ((Math.random() * 3) | 0);
      const h = Math.random() * Math.PI * 2;
      for (let i = 0; i < n; i++) {
        this.ch.after(i * rand(0.55, 0.7), () => g.audio.entityStep(x + Math.cos(h) * i * 0.6, z + Math.sin(h) * i * 0.6, false));
      }
      this.steps++;
      return true;
    }
    return false;
  }

  /** a building noise somewhere off */
  _noise() {
    return this._ambientOne();
  }

  // --------------------------------------------------------------- ambience
  _ambient(dt) {
    this.ambT -= dt;
    if (this.ambT > 0) return;
    this.ambT = rand(this.o.amb[0], this.o.amb[1]);
    if (this.phase === 'contact' || this.ch.seq || this.g.soundscape.silence > 0.9) return;
    if (this._ambientOne()) this._log('ambient');
  }

  _ambientOne() {
    const g = this.g, p = g.player, lv = g.level;
    const list = AMBIENT.filter((a) => g.audio.has(a[0]) && a[0] !== this.lastAmb);
    if (!list.length) return false;
    const a = pick(list);
    const [id, , near, far, y, gain, ref] = a;
    for (let k = 0; k < 10; k++) {
      const ang = Math.random() * Math.PI * 2, r = rand(near, far);
      let x = p.x + Math.cos(ang) * r, z = p.z + Math.sin(ang) * r;
      if (!lv.wrap && (x < 1 || z < 1 || x > lv.W - 1 || z > lv.D - 1)) continue;
      [x, z] = lv.grid.nearestFree(x, z, 0.3, false, 2);
      g.audio.play3D(id, x, y, z, { gain, ref });
      this.lastAmb = id;
      return true;
    }
    return false;
  }
}
