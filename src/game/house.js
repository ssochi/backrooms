// Tape 1, A3 (docs/DESIGN_V2.md §3 A3): the house.
//
// Through the split at the end of the yellow rooms: a crawl between two
// panelled walls (turn round and the split is gone), then yellow rooms that
// somebody has been furnishing: a lamp, a rug, an armchair turned to a corner,
// a television that comes on behind you. A brown door with a keyhole (a pale
// hall, little stairs, and somebody you cannot see going up them) and a hole
// in the floor in front of it. Past it a household: beige, too tall, a split
// level, a grandfather clock that keeps time. Something was dragged up there
// into the last room, where the tall one sleeps folded into a corner. Marta's
// pack is there. Light or running wakes it; so does the clock when it
// strikes. Back to the hole and down it: green water in a white-tiled hall.
// It comes down after you. A ladder up out of it, a tiled passage, a split
// with yellow light behind it.
import { Vector3 } from 'three';
import { Chapter1 } from './chapter1.js';
import { clamp, smoothstep } from '../core/util.js';
import { Director } from './director.js';
import { Beacons } from '../audio/beacons.js';

const inRect = (x, z, r) => x >= r[0] && x <= r[2] && z >= r[1] && z <= r[3];
const rectDist = (x, z, r) => Math.hypot(Math.max(r[0] - x, 0, x - r[2]), Math.max(r[1] - z, 0, z - r[3]));
const rand = (a, b) => a + Math.random() * (b - a);

export class HouseChapter extends Chapter1 {
  constructor(game) {
    super(game);
    this.ownsBlackout = false;
    this.knockdown = true;
    this.lightT = 0;
    this.runT = 0;
    this.breathT = 2;
    this.peerT = 0;
  }

  // ---------------------------------------------------------------- arrival
  /** through the gallery's split: the zone was swapped mid-squeeze, under a
   *  tear in the picture */
  enter(connId, prev) {
    const g = this.g;
    this.captures = prev ? prev.captures : 0;
    this.flags = { ...(prev ? prev.flags : {}), house: true };
    this._wire();
    this.setCheckpoint('house');
    g.player.frozen = false;
    g.player.lookLocked = false;
    this.beacons.start();
    this.seq = { name: 'arrive', t: 0 };
  }

  /** straight into this zone (?zone=house) */
  start() {
    const g = this.g;
    this.flags = { house: true };
    this._wire();
    const sp = this.f('spawn');
    g.player.spawn(sp.pos[0], sp.pos[1], sp.yaw);
    g.rig.snap(g.player);
    this.setCheckpoint('house');
    g.soundscape.start();
    this.beacons.start();
  }

  _wire() {
    const g = this.g;
    if (this.director) this.director.dispose();
    // the crawl and the nest are its own; the rest of the house is the
    // building's, small things happen
    this.director = new Director(this, {
      calm: [45, 110],
      firstCalm: 40,
      unease: [40, 90],
      safe: (w) => w === 'nest' || w === 'crawl' || w === 'pool' || w === 'passage',
    });
    this.districts = g.level.layout.features.filter((f) => f.type === 'district');
    this.hole = this.f('floor_hole');
    this.sleeperF = this.f('sleeper');
    this.clockF = this.f('grandfather_clock');
    this.landF = this.f('pool_land');
    this.ceilHole = this.f('ceiling_hole');
    this.ladderF = this.f('exit_ladder');
    this.endF = this.f('passage_end');
    this.tvF = g.level.features('tv').find((f) => f.id === 'f4');
    this.yellowF = this.f('yellow_rooms');
    if (this.beacons) this.beacons.stop(0);
    this.beacons = new Beacons(g);
    for (const s of g.level.layout.sounds || []) {
      if (!g.audio.has(s.clip)) continue;
      // the clock is what you follow through the yellow rooms
      if (s.id === 'clock') this.clock = this.beacons.add({ id: 'clock', clip: s.clip, pos: s.pos, gain: s.gain ?? 0.75, ref: 2.4, range: 48 });
      // water somewhere under the hole
      if (s.id === 'hole') this.beacons.add({ id: 'hole', clip: s.clip, pos: s.pos, gain: s.gain ?? 0.18, ref: 1.0, range: 9 });
      if (s.id === 'pool') this.poolSnd = s;
    }
    this.afterKnock = () => {
      this.beacons.stop(0);
      this.beacons.start();
      // knocked down in the water: it went back under the far end; give it
      // a while, then it comes looking again if you are still down here
      const F = this.flags;
      if (F.poolFell && !F.poolOut) this.after(rand(16, 24), () => this._poolHunt(true));
    };
    g.entity.despawn();
    this.entityCtx = this._ctx(true);
    this._sleeper();
  }

  /** put it in its corner, asleep (unless it is already awake) */
  _sleeper() {
    const g = this.g, f = this.sleeperF;
    if (!f || this.flags.awake) return;
    g.entity.sleep(f.pos[0], f.pos[1], f.yaw);
    this.lightT = 0;
    this.runT = 0;
  }

  dispose() {
    if (this.beacons) this.beacons.stop(0.3);
    if (this.director) this.director.dispose();
    const g = this.g;
    g.rig.override = null;
    g.cam.mCamera.uniforms.uMask.value = 0;
  }

  /** checkpoints face the way they say (restore adds a half turn) */
  setCheckpoint(id) {
    super.setCheckpoint(id);
    if (this.checkpoint && this.checkpoint.id === id) this.checkpoint.yaw -= Math.PI;
  }

  markHere(id) {
    const p = this.g.player;
    this.checkpoint = { id, pos: [p.x, p.z], yaw: p.yaw - Math.PI, flags: { ...this.flags } };
  }

  _ctx(allowChase) {
    const g = this.g;
    return {
      allowChase,
      huntSpeed: 2.2,
      gentle: this.captures >= 3 ? 0.8 : this.captures >= 2 ? 0.88 : 0,
      maxChase: 70,
      onChase: () => {
        g.soundscape.fear = 1;
        g.rig.shake = Math.max(g.rig.shake, 0.4);
      },
      onReach: () => {
        g.rig.shake = Math.max(g.rig.shake, 0.6);
      },
      onLost: () => {},
    };
  }

  // ---------------------------------------------------------------- per frame
  _where() {
    const p = this.g.player;
    if (p.y < -1.5) return 'pool';
    for (const d of this.districts || []) if (inRect(p.x, p.z, d.rect)) return d.name;
    return null;
  }

  update(dt) {
    const g = this.g;
    this.t += dt;
    for (let i = this.timers.length - 1; i >= 0; i--) {
      const tm = this.timers[i];
      tm.t -= dt;
      if (tm.t <= 0) {
        this.timers.splice(i, 1);
        tm.fn();
      }
    }
    if (this.seq) {
      const n = this.seq.name;
      if (n === 'arrive') this._arrive(dt);
      else if (n === 'peek') this._peek(dt);
      else if (n === 'fall') this._fall(dt);
      else if (n === 'land') this._land(dt);
      else if (n === 'climb') this._climb(dt);
      else if (n === 'end') this._end(dt);
      else if (n === 'capture') this._capture(dt);
      else if (n === 'knock') this._knock(dt);
      if (this.seq && this.seq.block) return;
    }
    this.beacons.update(dt);
    const F = this.flags, p = g.player;
    this.where = this._where();
    const w = this.where;
    this.director.update(dt);
    if (w === 'household' && !F.household) {
      F.household = true;
      this.setCheckpoint('household');
    }
    if (w === 'nest') F.inNest = true;
    this._tv(dt);
    this._breathe(dt);
    this._nest(dt);
    this._holeEdge(dt);
    if (this.chase) {
      this.chase.t += dt;
      if (g.entity.state === 'hidden') this.chase = null;
    }
    // the pool: out by the ladder in the alcove
    if (w === 'pool' && this.ladderF && !this.seq && inRect(p.x, p.z, this.ladderF.rect)) this._climbStart();
    // the passage: the split at its end
    if (w === 'passage' && this.endF && !this.seq && rectDist(p.x, p.z, this.endF.rect) < 0.01) this._endStart();
  }

  /** out of the split: the tear in the picture closes */
  _arrive(dt) {
    const g = this.g, s = this.seq;
    s.t += dt;
    if (s.t > 0.25 && !s.a) {
      s.a = 1;
      g.cam.glitchTarget = 0;
    }
    if (s.t > 0.9) {
      g.cam.trackingTarget = 0;
      this.seq = null;
    }
  }

  // ---------------------------------------------------------------- the television
  /** after you have been past it and are out of its room, the set in the
   *  fourth room comes on by itself; it goes off again when you come back */
  _tv(dt) {
    const g = this.g, F = this.flags, p = g.player, tv = g.props.tvs && g.props.tvs.f4;
    if (!tv || !this.tvF) return;
    const room = this.tvF.room;
    const inRoom = inRect(p.x, p.z, room);
    if (inRoom) F.tvRoom = true;
    const [tx, tz] = this.tvF.pos;
    const d = Math.hypot(p.x - tx, p.z - tz);
    if (F.tvRoom && !F.tvOn && !inRoom && d > 5 && d < 14 && this.where === 'yellow' && !g.isOnScreen(tx, 0.9, tz)) {
      F.tvOn = true;
      this.tvLive = true;
      tv.on = 1;
      if (tv.light) g.level.lights.setFixture(tv.light, 1, 0, 0);
      g.audio.play3D('crt_on', tx, 0.9, tz, { gain: 0.9, ref: 2 });
      this.tvSnd = g.audio.loop('tv_f4', 'radio_static', { gain: 0.0, pos: [tx, 0.9, tz], ref: 1.8 });
      g.soundscape.fear = Math.max(g.soundscape.fear, 0.45);
    }
    if (this.tvLive) {
      // the hiss of it, from its room
      const lp = g.audio.getLoop('tv_f4');
      if (lp) lp.set(0.21, 0.4); // (turned down: it was too loud)
      // back in its room and looking at it: it clicks off
      if (inRoom && d < 4.5 && g.isOnScreen(tx, 0.9, tz)) {
        this.tvOffT = (this.tvOffT || 0) + dt;
        if (this.tvOffT > 0.7) this._tvOff();
      }
      if (this.where !== 'yellow') this._tvOff(true);
    }
  }

  _tvOff(quiet) {
    const g = this.g, tv = g.props.tvs && g.props.tvs.f4;
    this.tvLive = false;
    if (tv) {
      tv.on = 0;
      if (tv.light) g.level.lights.setFixture(tv.light, 0, 0, 0);
      if (!quiet) g.audio.play3D('relay_click', this.tvF.pos[0], 0.9, this.tvF.pos[1], { gain: 0.8, ref: 1.5 });
    }
    const lp = g.audio.getLoop('tv_f4');
    if (lp) lp.stop(0.05);
  }

  // ---------------------------------------------------------------- the keyhole
  _peekStart(it) {
    const g = this.g;
    if (this.seq) return;
    const kd = it.keyhole;
    this.seq = { name: 'peek', t: 0, block: true, kd, yaw0: g.player.yaw };
    g.player.frozen = true;
    g.player.lookLocked = true;
  }

  /** bend to the keyhole; through it, a pale hall and little stairs going up
   *  into the dark. While you look, somebody you cannot see goes up them */
  _peek(dt) {
    const g = this.g, s = this.seq, kd = s.kd, rig = g.rig, p = g.player;
    s.t += dt;
    const [kx, ky, kz] = kd.keyhole;
    if (s.t < 0.55) {
      // face the door and bend down to it
      const k = smoothstep(0, 0.55, s.t);
      const want = Math.atan2(-(kx - p.x), -(kz - p.z));
      let dy = want - s.yaw0;
      dy = Math.atan2(Math.sin(dy), Math.cos(dy));
      p.yaw = s.yaw0 + dy * k;
      p.pitch += (-0.12 - p.pitch) * Math.min(1, dt * 6);
      rig.extraY = (ky - (p.y + p.eye)) * k;
      return;
    }
    if (!s.in) {
      s.in = 1;
      const [vx, vy, vz] = kd.view;
      rig.override = { pos: new Vector3(vx, vy, vz), yaw: Math.PI, pitch: 0.06, fov: 38 };
      g.cam.mCamera.uniforms.uMask.value = 1;
      g.audio.play('creak', { gain: 0.25 });
      this.flags.peeked = (this.flags.peeked || 0) + 1;
    }
    // the first time: a light comes on at the top of the stairs, footsteps
    // go up them, a door shuts somewhere above, the light goes out
    if (this.flags.peeked === 1) {
      const bh = this.f('back_hall');
      const st = bh ? bh.stairs : [26.85, 27.6, 28.05, 30.0];
      const sx = (st[0] + st[2]) / 2;
      if (s.t > 1.3 && !s.lit) {
        s.lit = 1;
        this._circuit('hb_top', true);
        g.audio.play3D('light_pull', sx, 3.6, 30.6, { gain: 0.35, ref: 1.5 });
      }
      const stepAt = (i) => 1.7 + i * 0.52;
      for (let i = 0; i < 7; i++) {
        if (s.t > stepAt(i) && !(s['st' + i])) {
          s['st' + i] = 1;
          const k = i / 6;
          g.audio.play3D('step_wood_stair', sx, k * 1.5 + 0.1, st[1] + (st[3] - st[1]) * k, { gain: 0.55, ref: 2.2 });
        }
      }
      if (s.t > 5.6 && !s.shut) {
        s.shut = 1;
        g.audio.play3D(g.audio.has('door_slam') ? 'door_slam' : 'door_far', sx, 2.4, 31.4, { gain: 0.35, ref: 2.5 });
      }
      if (s.t > 6.3 && !s.dark) {
        s.dark = 1;
        this._circuit('hb_top', false);
      }
    }
    const done = this.flags.peeked === 1 ? 7.4 : 3.2;
    if (s.t > done || (s.t > 1.2 && g.input.hit('KeyE'))) {
      rig.override = null;
      g.cam.mCamera.uniforms.uMask.value = 0;
      rig.extraY = 0;
      p.frozen = false;
      p.lookLocked = false;
      this.seq = null;
      if (this.flags.peeked === 1) g.soundscape.fear = Math.max(g.soundscape.fear, 0.55);
    }
  }

  _circuit(name, on) {
    const L = this.g.level.lights;
    for (const f of L.fixtures) if (f.circuit === name) L.setFixture(f, on ? 1 : 0, 0, 0);
  }

  // ---------------------------------------------------------------- the nest
  /** its breathing, slow and deep, from its corner */
  _breathe(dt) {
    const g = this.g, e = g.entity;
    if (e.state !== 'sleep') return;
    if (this.hitchT > 0) {
      this.hitchT -= dt;
      return;
    }
    this.breathT -= dt;
    if (this.breathT > 0) return;
    this.breathT = rand(4.2, 5.4);
    const d = Math.hypot(g.player.x - e.x, g.player.z - e.z);
    if (d > 30 || !g.audio.has('breath_large')) return;
    g.audio.play3D('breath_large', e.x, e.fy + 0.9, e.z, { gain: 1.0, ref: 2.2 });
  }

  /** what wakes it: your light on it, running near it, the clock striking
   *  once you have been in its room and left */
  _nest(dt) {
    const g = this.g, F = this.flags, p = g.player, e = g.entity;
    if (F.awake || e.state !== 'sleep') return;
    const dx = e.x - p.x, dz = e.z - p.z, d = Math.hypot(dx, dz);
    const los = g.level.grid.los(p.x, p.z, e.x, e.z);
    if (!F.sawSleeper && los && d < 9 && g.isOnScreen(e.x, e.fy + 0.8, e.z)) {
      F.sawSleeper = true;
      F.sawT = this.t;
      g.soundscape.fear = Math.max(g.soundscape.fear, 0.75);
      g.rig.shake = Math.max(g.rig.shake, 0.12);
    }
    // the camera light held on it
    const fx = -Math.sin(p.yaw), fz = -Math.cos(p.yaw);
    const aim = d > 0.01 ? (fx * dx + fz * dz) / d : 1;
    if (p.lampOn && los && d < 8.5 && aim > 0.82) this.lightT += dt;
    else this.lightT = Math.max(0, this.lightT - dt * 0.5);
    // running in its room, or in the hall outside it
    const near = this.where === 'nest' || this.where === 'upper';
    if (p.running && p.speed > 2.4 && d < 12 && near) this.runT += dt;
    else this.runT = Math.max(0, this.runT - dt * 0.5);
    if (this.lightT > 1.7) return this._wake('light');
    if (this.runT > 0.5) return this._wake('noise');
    // the clock: once you have been in with it and gone out again (or have
    // stood about long enough), it strikes
    const out = this.where !== 'nest';
    if (!this.chime && F.sawSleeper && out && (F.inNest || this.t - F.sawT > 60)) {
      this.chime = true;
      const c = this.clockF;
      if (c && g.audio.has('clock_chime')) g.audio.play3D('clock_chime', c.pos[0] - 0.15, c.y + 1.7, c.pos[1], { gain: 1.3, ref: 5 });
      if (this.clock) this.clock.gain = 0.9;
      this.after(2.4, () => this._wake('clock'));
    }
  }

  _wake(why) {
    const g = this.g, F = this.flags, e = g.entity;
    if (F.awake) return;
    F.awake = true;
    F.wokeBy = why;
    this.markHere('nest_chase');
    this.checkpoint.flags.awake = true;
    this.entityCtx = this._ctx(true);
    e.wake();
    // it knocks the headlamp as it gets up; the beam swings off into the wall
    this.after(1.6, () => {
      const hl = g.props.headlamp;
      if (hl && hl.f) g.level.lights.setFixture(hl.f, 0, 0, 0);
      if (hl && hl.obj) hl.obj.rotation.y += 2.1;
      g.audio.play3D('bucket_kick', e.x + 1.5, e.fy + 0.1, e.z - 1.5, { gain: 0.5, ref: 1.5 });
    });
    g.soundscape.fear = 1;
    this.chase = { t: 0 };
    this.director._log && this.director._log('wake ' + why);
  }

  // ---------------------------------------------------------------- the hole
  /** at its edge: only once it is awake do you go over (before that you
   *  stop and look down; there is water a long way down) */
  _holeEdge(dt) {
    const g = this.g, p = g.player;
    if (!this.hole || this.seq) return;
    if (this.peerT > 0) this.peerT -= dt;
    const r = this.hole.rect;
    const d = rectDist(p.x, p.z, r);
    const cx = (r[0] + r[2]) / 2, cz = (r[1] + r[3]) / 2;
    const into = (cx - p.x) * p.vx + (cz - p.z) * p.vz;
    if (d < 0.42 && into > 0.25) {
      if (this.flags.awake) this.fall();
      else if (this.peerT <= 0) {
        this.peerT = 6;
        g.audio.play3D('drip_single', cx, -1.5, cz, { gain: 0.7, ref: 1.5 });
      }
    }
  }

  /** over the edge */
  fall() {
    const g = this.g;
    if (this.seq) return;
    this.flags.poolFell = true;
    g.player.frozen = true;
    g.player.lookLocked = true;
    this.chase = null;
    g.entity.despawn();
    this.seq = { name: 'fall', t: 0, block: true };
  }

  _fall(dt) {
    const g = this.g, s = this.seq, rig = g.rig;
    s.t += dt;
    const k = clamp(s.t / 0.55, 0, 1);
    rig.extraPitch = -k * k * 1.1;
    rig.extraY = -k * k * 2.2;
    rig.extraRoll = k * 0.3;
    if (s.t > 0.45 && !s.cut) {
      s.cut = 1;
      g.audio.play('static_burst', { gain: 0.6, bus: 'ui' });
      g.cam.glitchTarget = 1;
      g.cam.mCamera.uniforms.uFade.value = 1;
      g.audio.stopAll(0.1);
      g.soundscape.started = false;
      g.soundscape.humSlots = [];
    }
    if (s.t > 0.9) {
      // the pool: you come up in the deep end under the hole in its ceiling
      const lf = this.landF;
      const p = g.player;
      p.spawn(lf.pos[0], lf.pos[1], lf.yaw);
      p.wade = 1;
      g.rig.snap(p);
      rig.extraPitch = rig.extraRoll = 0;
      rig.extraY = -0.9;
      this.seq = { name: 'land', t: 0, block: true };
      g.audio.play3D('splash', lf.pos[0], -3.1, lf.pos[1], { gain: 1.4, ref: 3 });
      if (g.props.water) {
        g.props.water.stir = 1;
        g.props.water.mat.uniforms.uStirAt.value.set(lf.pos[0], lf.pos[1]);
      }
    }
  }

  /** under, then up: green murk, the picture comes back, you are standing in
   *  water to the chest */
  _land(dt) {
    const g = this.g, s = this.seq, rig = g.rig, p = g.player, cam = g.cam;
    s.t += dt;
    const k = smoothstep(0.2, 1.8, s.t);
    cam.mCamera.uniforms.uFade.value = 1 - smoothstep(0.05, 0.6, s.t);
    cam.mCamera.uniforms.uMurk.value = 1 - smoothstep(0.9, 1.9, s.t);
    cam.glitchTarget = s.t < 0.8 ? 0.5 : 0;
    rig.extraY = -0.9 * (1 - k);
    rig.extraRoll = 0.18 * (1 - k) * Math.sin(s.t * 3.0);
    if (s.t > 1.5 && !s.up) {
      s.up = 1;
      g.audio.play('splash', { gain: 0.6, variant: 2 });
      g.soundscape.start();
      g.soundscape.fear = Math.max(g.soundscape.fear, 0.8);
      if (this.poolSnd && !this.poolB) {
        const ps = this.poolSnd;
        this.poolB = this.beacons.add({ id: 'pool', clip: ps.clip, pos: ps.pos, gain: ps.gain ?? 0.55, ref: 5, range: 28 });
      }
      this.beacons.start();
    }
    if (s.t > 2.1) {
      rig.extraY = rig.extraRoll = 0;
      cam.mCamera.uniforms.uMurk.value = 0;
      p.frozen = false;
      p.lookLocked = false;
      this.seq = null;
      this.setCheckpoint('pool');
      this.checkpoint.flags.poolFell = true;
      // it comes down after you, through the same hole
      this.after(rand(4.5, 6.0), () => this._drop());
    }
  }

  /** its legs first through the hole in the ceiling, then all of it, into
   *  the water; it stands up in it */
  _drop() {
    const g = this.g, e = g.entity, F = this.flags;
    if (F.poolDrop || this.seq) return;
    F.poolDrop = true;
    const ch = this.ceilHole;
    const x = ch ? (ch.rect[0] + ch.rect[2]) / 2 : this.landF.pos[0];
    const z = ch ? (ch.rect[1] + ch.rect[3]) / 2 : this.landF.pos[1];
    e.spawn(x, z, Math.atan2(g.player.x - x, g.player.z - z), 'stand');
    e.fy = 1.6;
    this.entityCtx = this._ctx(true);
    g.audio.play3D('thud_far', x, 1.5, z, { gain: 0.7, ref: 3 });
    this.after(0.45, () => {
      g.audio.play3D('splash', x, -3.1, z, { gain: 1.6, ref: 4, variant: 0 });
      if (g.props.water) {
        g.props.water.stir = 1;
        g.props.water.mat.uniforms.uStirAt.value.set(x, z);
      }
      g.rig.shake = Math.max(g.rig.shake, 0.3);
    });
    this.after(2.2, () => {
      if (e.state === 'stand') e.startChase(this.entityCtx);
      this.chase = { t: 0 };
    });
  }

  // ---------------------------------------------------------------- out of the pool
  _climbStart() {
    const g = this.g, e = g.entity, lf = this.ladderF;
    this.seq = { name: 'climb', t: 0, block: true };
    g.player.frozen = true;
    // face the ladder
    this.seq.yaw0 = g.player.yaw;
    if (e.state !== 'hidden') e.reachThrough(lf.base[0] - 1.2, lf.base[1]);
    this.chase = null;
  }

  _climb(dt) {
    const g = this.g, s = this.seq, rig = g.rig, p = g.player, lf = this.ladderF;
    s.t += dt;
    const want = -Math.PI / 2;
    let dy = want - s.yaw0;
    dy = Math.atan2(Math.sin(dy), Math.cos(dy));
    const k0 = smoothstep(0, 0.4, s.t);
    p.yaw = s.yaw0 + dy * k0;
    p.x += (lf.base[0] - p.x) * Math.min(1, dt * 6);
    p.z += (lf.base[1] - p.z) * Math.min(1, dt * 6);
    const rise = lf.y1 - lf.y0;
    const dur = 2.6;
    const k = smoothstep(0.35, dur, s.t);
    rig.extraY = rise * k;
    p.pitch += ((s.t < dur - 0.3 ? 0.35 : 0) - p.pitch) * Math.min(1, dt * 4);
    const rung = Math.floor(s.t / 0.38);
    if (rung !== s.rung && s.t < dur) {
      s.rung = rung;
      g.audio.play('ladder_metal', { gain: 0.55 });
    }
    if (s.t > dur + 0.15) {
      p.spawn(lf.top[0], lf.top[1], want);
      g.rig.snap(p);
      rig.extraY = 0;
      p.frozen = false;
      this.seq = null;
      this.flags.poolOut = true;
      this.setCheckpoint('passage');
      // the pits load while you walk the passage
      g.world.prefetch('pits').catch(() => {});
    }
  }

  /** the split at the end of the passage, yellow light behind it */
  _endStart() {
    const g = this.g;
    this.seq = { name: 'end', t: 0, block: true };
    g.player.frozen = true;
    g.audio.play('whoosh_noclip', { gain: 0.4 });
  }

  _end(dt) {
    const g = this.g, s = this.seq;
    s.t += dt;
    g.cam.mCamera.uniforms.uFade.value = smoothstep(1.2, 3.6, s.t);
    if (s.t > 0.4 && !s.hum) {
      s.hum = 1;
      g.audio.loop('bed_end', 'hum_loop_a', { gain: 0.0 });
    }
    const lp = g.audio.getLoop('bed_end');
    if (lp) lp.set(0.6 * smoothstep(0.4, 2.4, s.t), 0.3);
    if (s.t < 4.0 || s.done) return;
    // through the split: the pits (tools/zones/pits.py) are swapped in while
    // the picture is gone
    const nx = g.world.next;
    const ready = nx && nx.id === 'pits' && nx.done;
    if (!nx || nx.id !== 'pits') g.world.prefetch('pits').catch(() => {});
    // (still loading: the dark holds until it is there)
    if (!ready && !(nx && nx.error) && s.t < 90) return;
    s.done = 1;
    if (ready && g.world.swap('house_pits')) {
      if (lp) lp.stop(1.5);
      this.dispose();
      this.timers.length = 0;
      const ch = g._makeChapter();
      ch.enter('house_pits', this);
      g.chapter = ch;
      g.entity.onCapture = () => g.chapter.capture();
      return;
    }
    // (it did not load: the tape ends here)
    g.ending();
  }

  // ---------------------------------------------------------------- caught
  restoreCheckpoint() {
    super.restoreCheckpoint();
    const g = this.g, F = this.flags;
    this.lightT = this.runT = 0;
    this.chime = F.awake;
    g.rig.override = null;
    g.cam.mCamera.uniforms.uMask.value = 0;
    g.cam.mCamera.uniforms.uMurk.value = 0;
    this.beacons.stop(0);
    this.beacons.start();
    if (F.poolOut) g.world.prefetch('pits').catch(() => {});
    if (!F.awake) {
      this._sleeper();
      return;
    }
    if (!F.poolFell) {
      // in the house: a breath, then it comes again from up the hall
      this.after(2.2, () => {
        const nf = this.sleeperF;
        const e = g.entity;
        const pos = g.level.grid.nearestFree(nf.pos[0] - 4.0, nf.pos[1] - 6.0, 0.45, true);
        e.spawn(pos[0], pos[1], 0, 'hunt');
        e.goTo(g.player.x, g.player.z, true);
        this.entityCtx = this._ctx(true);
        this.chase = { t: 0 };
      });
      return;
    }
    if (!F.poolOut) {
      // in the pool hall: it is in the water at the far end
      this.after(3.0, () => this._poolHunt(false));
    }
  }

  /** it stands up out of the water by the shallow steps and comes looking */
  _poolHunt(onlyIfThere) {
    const g = this.g, e = g.entity, F = this.flags;
    if (F.poolOut || (this.seq && this.seq.block)) return;
    if (onlyIfThere && (this._where() !== 'pool' || e.state !== 'hidden')) return;
    e.spawn(12.6, 42.0, Math.PI / 2, 'hunt');
    e.goTo(g.player.x, g.player.z, true);
    g.audio.play3D('splash', 12.6, -3.1, 42.0, { gain: 0.9, ref: 4, variant: 1 });
    if (g.props.water) {
      g.props.water.stir = 1;
      g.props.water.mat.uniforms.uStirAt.value.set(12.6, 42.0);
    }
    this.entityCtx = this._ctx(true);
    this.chase = { t: 0 };
  }

  // ---------------------------------------------------------------- interaction
  interact(it) {
    const g = this.g;
    if (it.keyhole) return this._peekStart(it);
    if (it.pack) return this._search(it);
    if (it.note) {
      g.audio.play('paper_pickup', { gain: 0.8 });
      g.openNote(it.note);
    }
  }

  /** her pack: at the top of it, folded small, a page torn out of a book */
  _search(it) {
    const g = this.g, F = this.flags;
    g.audio.play('paper_pickup', { gain: 0.7, variant: 1 });
    if (!F.pack) {
      F.pack = true;
      // it stirs: the breathing stops, for a while
      this.hitchT = 3.8;
      if (g.player.battery < 0.6) g.player.battery = 1;
      it.prompt = 'read';
    }
    g.openNote('marta_house');
  }

  /** lost for a long while (Director): the clock gets easier to hear */
  onLost(stage) {
    for (const b of this.beacons.list) b.boost = 1;
    if (!stage) return;
    if (this.clock) this.clock.boost = 1.5;
  }
}
