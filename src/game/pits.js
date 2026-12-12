// Tape 1, A4 (docs/DESIGN_V2.md §3 A4): the pits.
//
// Out of the house's service passage through a split: a small lit room, then
// a hall of papered pillars that is nearly all dark, the expedition's green
// glow sticks across it. Footsteps among the pillars keep pace with yours;
// halfway, the camera light finds something tall standing between two of
// them, and it steps out of sight. A boarded doorway; a lit room whose floor
// is a grid of square pits with a plank walkway across. The plank over pit 9
// gives. A steel chute, an office floor: phones ring one after another and
// stop as you reach them, as far as Marta's map on a whiteboard. Her rope
// comes down the chute with a suitcase tied to it (her note, her last tape).
// Past the long window a street that is indoors and lit red; somebody calls
// from the house across it. It is not anybody. It chases you back to the
// rope; something hauls you up it onto the far side of the pits, by the door
// with green light at its cracks. A room that went wrong; a vent.
import { Vector3 } from 'three';
import { Chapter1 } from './chapter1.js';
import { clamp, smoothstep } from '../core/util.js';
import { Director } from './director.js';
import { Beacons } from '../audio/beacons.js';

const inRect = (x, z, r) => x >= r[0] && x <= r[2] && z >= r[1] && z <= r[3];
const rand = (a, b) => a + Math.random() * (b - a);

export class PitsChapter extends Chapter1 {
  constructor(game) {
    super(game);
    this.ownsBlackout = false;
    this.knockdown = true;
    this.echo = null;
    this.phoneN = -1;
    this.pitRingT = rand(14, 22);
  }

  // ---------------------------------------------------------------- arrival
  /** out of the house's split: the zone was swapped while the picture was gone */
  enter(connId, prev) {
    const g = this.g;
    this.captures = prev ? prev.captures : 0;
    this.flags = { ...(prev ? prev.flags : {}), pits: true };
    this._wire();
    // (the split is a hand wide: you come out of it while the picture is gone)
    const a = this.f('arrive');
    if (a) {
      g.player.spawn(a.pos[0], a.pos[1], a.yaw);
      g.rig.snap(g.player);
    }
    this.setCheckpoint('pits');
    g.player.frozen = false;
    g.player.lookLocked = false;
    g.soundscape.start();
    this.beacons.start();
    this.seq = { name: 'arrive', t: 0, block: false };
  }

  /** straight into this zone (?zone=pits) */
  start() {
    const g = this.g;
    this.flags = { pits: true };
    this._wire();
    const a = this.f('arrive');
    g.player.spawn(a.pos[0], a.pos[1], a.yaw);
    g.rig.snap(g.player);
    this.setCheckpoint('pits');
    g.soundscape.start();
    this.beacons.start();
  }

  _wire() {
    const g = this.g;
    if (this.director) this.director.dispose();
    // its own appearances are the scenes here; the building does small things
    // in the hall and the pit room and the offices
    this.director = new Director(this, {
      calm: [45, 110],
      firstCalm: 50,
      unease: [40, 90],
      safe: (w) => w === 'vestibule' || w === 'closet' || w === 'warped' || w === 'street' || !!this.flags.lure,
    });
    this.districts = g.level.layout.features.filter((f) => f.type === 'district');
    this.sightF = this.f('sighting');
    this.snapF = this.f('snap_plank');
    this.chuteF = this.f('chute');
    this.haulF = this.f('haul_top');
    this.lureF = this.f('lure');
    this.ventF = this.f('vent');
    this.boardF = this.f('whiteboard');
    this.screechF = this.f('screech');
    this.pitsF = this.f('pits');
    if (this.beacons) this.beacons.stop(0);
    this.beacons = new Beacons(g);
    for (const s of g.level.layout.sounds || []) {
      if (!g.audio.has(s.clip)) continue;
      if (s.id === 'hall_hum') this.beacons.add({ id: 'hall_hum', clip: s.clip, pos: s.pos, gain: s.gain ?? 0.3, ref: 2.5, range: 34 });
      if (s.id === 'pit_air') this.beacons.add({ id: 'pit_air', clip: s.clip, pos: s.pos, gain: s.gain ?? 0.25, ref: 1.5, range: 14 });
    }
    // outside the long window: the street's own air (heard through the glass)
    const st = this.districts.find((d) => d.name === 'street');
    if (st && g.audio.has('street_loop')) {
      const r = st.rect;
      this.streetB = this.beacons.add({ id: 'street', clip: 'street_loop', pos: [(r[0] + r[2]) / 2, -4.6, (r[1] + r[3]) / 2 - 2], gain: 0.45, ref: 6, range: 40 });
    }
    this.afterKnock = () => {
      this.beacons.stop(0);
      this.beacons.start();
      // knocked down out there: it goes back into the house; then it comes looking
      if (this.flags.lured && !this.flags.hauled) this.after(rand(10, 15), () => this._hunt());
    };
    g.entity.despawn();
    this.entityCtx = this._ctx(false);
  }

  dispose() {
    if (this.beacons) this.beacons.stop(0.3);
    if (this.director) this.director.dispose();
    const g = this.g;
    g.rig.override = null;
    g.cam.mCamera.uniforms.uMask.value = 0;
    if (this.ringV) this._stopRing();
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
      maxChase: 80,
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

  _where() {
    const p = this.g.player;
    for (const d of this.districts || []) if (inRect(p.x, p.z, d.rect)) return d.name;
    return null;
  }

  // ---------------------------------------------------------------- per frame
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
      else if (n === 'snap') this._snap(dt);
      else if (n === 'chute') this._chute(dt);
      else if (n === 'board') this._board(dt);
      else if (n === 'haul') this._haul(dt);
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
    if (w === 'hall' && !F.hall) {
      F.hall = true;
      this.setCheckpoint('hall');
    }
    if (w === 'pit_room' && !F.pitRoom) {
      F.pitRoom = true;
      this.setCheckpoint('pit_room');
    }
    this._echo(dt);
    this._sighting(dt);
    this._pitRoom(dt);
    this._phones(dt);
    this._lure(dt);
    if (this.chase) {
      this.chase.t += dt;
      if (g.entity.state === 'hidden') this.chase = null;
    }
    if (w === 'warped' && !F.warped) {
      F.warped = true;
      this.setCheckpoint('warped');
      // somewhere behind the walls, far off, it screams
      const sc = this.screechF;
      if (sc) this.after(rand(3, 5), () => g.audio.play3D('entity_howl_far', sc.pos[0], sc.pos[1], sc.pos[2], { gain: 0.9, ref: 3, muffle: 2 }));
    }
    // the plank over pit 9
    if (this.snapF && !F.snapped && !this.seq && inRect(p.x, p.z, this.snapF.trigger)) this._snapStart();
  }

  /** the picture comes back: you are through the split */
  _arrive(dt) {
    const g = this.g, s = this.seq;
    s.t += dt;
    g.cam.mCamera.uniforms.uFade.value = 1 - smoothstep(0.1, 1.2, s.t);
    if (s.t > 0.3 && !s.a) {
      s.a = 1;
      g.cam.glitchTarget = 0;
      g.cam.trackingTarget = 0;
    }
    if (s.t > 1.3) {
      g.cam.mCamera.uniforms.uFade.value = 0;
      this.seq = null;
    }
  }

  // ---------------------------------------------------------------- the pillar hall
  /** footsteps among the pillars that keep pace with yours, off to one side,
   *  and stop when you stop (only for a while, the first time through) */
  _echo(dt) {
    const g = this.g, p = g.player, F = this.flags;
    if (this.where !== 'hall' || F.sighted || this.sight || this.seq) return;
    if (!this.echo) {
      if (p.x < 14) return;
      this.echo = { t: 0, side: Math.random() < 0.5 ? -1 : 1, n: 0, last: 0 };
    }
    const ec = this.echo;
    ec.t += dt;
    if (ec.t > 28) return;
    for (const st of p.steps || []) {
      if (st.run) continue;
      ec.n++;
      const lag = 0.14 + Math.random() * 0.06;
      this.after(lag, () => {
        // a step somewhere off to the side among the pillars
        const a = p.yaw + ec.side * (Math.PI / 2 + rand(-0.35, 0.35));
        const d = rand(10, 14);
        const x = p.x - Math.sin(a) * d, z = p.z - Math.cos(a) * d;
        g.audio.play3D('step_carpet_walk', x, 0.1, z, { gain: 0.42, ref: 2.2, muffle: 1 });
      });
      ec.last = this.t;
    }
  }

  /** at the edge of the camera light, between two pillars: something tall,
   *  facing you. When you have seen it (or come at it, or not seen it for a
   *  while) it steps out of sight behind a pillar */
  _sighting(dt) {
    const g = this.g, p = g.player, F = this.flags, e = g.entity, sf = this.sightF;
    if (!sf || F.sighted) return;
    if (!this.sight) {
      if (this.seq || !inRect(p.x, p.z, sf.trigger)) return;
      this.sight = { t: 0, seen: 0 };
      e.spawn(sf.pos[0], sf.pos[1], Math.atan2(p.x - sf.pos[0], p.z - sf.pos[1]), 'stand');
      this.entityCtx = this._ctx(false);
      return;
    }
    const s = this.sight;
    s.t += dt;
    const d = Math.hypot(p.x - e.x, p.z - e.z);
    const los = g.level.grid.los(p.x, p.z, e.x, e.z);
    if (los && g.isOnScreen(e.x, 1.7, e.z)) {
      s.seen += dt;
      if (!s.noted) {
        s.noted = 1;
        g.soundscape.fear = Math.max(g.soundscape.fear, 0.7);
      }
    }
    if (!s.go && (s.seen > 0.9 || d < 7 || s.t > 10)) {
      s.go = 1;
      e.setState('walkoff');
      e.goTo(sf.hide[0], sf.hide[1], false);
    }
    if (s.go && (e.state === 'hidden' || s.t > 18)) {
      if (e.state !== 'hidden') e.despawn();
      F.sighted = true;
      // (the director may now do its own footsteps)
      F.sighting = true;
      this.sight = null;
    }
  }

  // ---------------------------------------------------------------- the pits
  /** now and then, far down one of the pits, a phone rings once */
  _pitRoom(dt) {
    const g = this.g, F = this.flags;
    if (this.where !== 'pit_room' || F.snapped || !this.pitsF) return;
    this.pitRingT -= dt;
    if (this.pitRingT > 0) return;
    this.pitRingT = rand(24, 40);
    const L = this.pitsF.list;
    const pt = L[(Math.random() * L.length) | 0];
    const x = (pt[2] + pt[4]) / 2, z = (pt[3] + pt[5]) / 2;
    const v = g.audio.play3D('office_phone', x, -3.0, z, { gain: 0.55, ref: 2.5, muffle: 2 });
    if (v && v.src) this.after(rand(2.4, 3.4), () => {
      try {
        v.src.stop();
      } catch (e) {
        /* */
      }
    });
  }

  /** the plank: it bends and creaks under you, then it goes */
  _snapStart() {
    const g = this.g, p = g.player, sf = this.snapF;
    this.flags.snapped = true;
    this.seq = { name: 'snap', t: 0, block: true, yaw0: p.yaw };
    p.frozen = true;
    p.lookLocked = true;
    g.audio.play3D('plank_creak', sf.pos[0], 0.05, sf.pos[1], { gain: 1.1, ref: 2 });
    g.soundscape.fear = Math.max(g.soundscape.fear, 0.6);
  }

  _snap(dt) {
    const g = this.g, s = this.seq, rig = g.rig, p = g.player, sf = this.snapF;
    s.t += dt;
    if (s.t < 0.6) {
      // the board flexes; you look down at it
      rig.extraY = -0.035 * Math.sin(Math.min(1, s.t / 0.5) * Math.PI * 0.5);
      p.pitch += (-0.75 - p.pitch) * Math.min(1, dt * 4);
      return;
    }
    if (!s.brk) {
      s.brk = 1;
      g.audio.play3D('plank_break', sf.pos[0], 0.0, sf.pos[1], { gain: 1.3, ref: 2.5 });
      if (g.props.snap) g.props.snap.t = 0;
      g.rig.shake = Math.max(g.rig.shake, 0.6);
    }
    const k = clamp((s.t - 0.6) / 0.55, 0, 1);
    rig.extraY = -0.035 - k * k * 3.2;
    rig.extraPitch = -k * 0.5;
    rig.extraRoll = k * 0.35;
    if (s.t > 1.05 && !s.cut) {
      s.cut = 1;
      g.audio.play('static_burst', { gain: 0.5, bus: 'ui' });
      g.cam.glitchTarget = 1;
      g.cam.mCamera.uniforms.uFade.value = 1;
      g.soundscape.stop();
      this.beacons.stop(0.1);
    }
    if (s.t > 1.25) {
      rig.extraPitch = rig.extraRoll = 0;
      rig.extraY = 0;
      this.seq = { name: 'chute', t: 0, block: true };
    }
  }

  /** down the chute in the dark; out onto carpet tiles */
  _chute(dt) {
    const g = this.g, s = this.seq, rig = g.rig, p = g.player, ch = this.chuteF;
    s.t += dt;
    g.cam.mCamera.uniforms.uFade.value = 1;
    if (s.t > 0.15 && !s.s1) {
      s.s1 = 1;
      g.audio.play('chute_slide', { gain: 1.0, variant: 0 });
      g.cam.glitchTarget = 0.3;
    }
    if (s.t > 1.6 && !s.s2) {
      s.s2 = 1;
      g.audio.play('chute_slide', { gain: 0.9, variant: 1, rate: 1.1 });
      g.audio.play('thud_far', { gain: 0.5 });
    }
    if (s.t > 3.1 && !s.land) {
      s.land = 1;
      p.spawn(ch.land[0], ch.land[1], ch.land_yaw);
      g.rig.snap(p);
      rig.extraY = -1.35;
      rig.extraRoll = 0.7;
      g.audio.play('thud_body', { gain: 1.0 });
      g.cam.glitchTarget = 0.6;
      g.soundscape.start();
      this.beacons.start();
    }
    if (s.land) {
      const k = smoothstep(3.4, 6.0, s.t);
      g.cam.mCamera.uniforms.uFade.value = 1 - smoothstep(3.3, 4.4, s.t);
      rig.extraY = -1.35 * (1 - k);
      rig.extraRoll = 0.7 * (1 - k) * (1 - k);
      if (s.t > 4.6) g.cam.glitchTarget = 0;
    }
    if (s.t > 6.1) {
      rig.extraY = rig.extraRoll = 0;
      p.frozen = false;
      p.lookLocked = false;
      this.seq = null;
      this.flags.chute = true;
      this.setCheckpoint('offices');
      // a phone starts ringing somewhere out on the floor
      this.phoneN = 0;
      this.phoneGap = 4.0;
    }
  }

  // ---------------------------------------------------------------- the offices
  _stopRing() {
    const v = this.ringV;
    this.ringV = null;
    if (v && v.src) {
      try {
        v.src.stop();
      } catch (e) {
        /* */
      }
    }
  }

  /** one phone rings until you get to it, then it stops and another one
   *  further on starts; the last one is by her whiteboard */
  _phones(dt) {
    const g = this.g, F = this.flags, P = g.props, p = g.player;
    const phones = P.phones || [];
    if (!F.chute || !phones.length || F.lured || this.phoneN < 0 || this.phoneN >= phones.length) return;
    if (this.phoneGap > 0) {
      this.phoneGap -= dt;
      return;
    }
    const ph = phones[this.phoneN];
    if (!ph.ring) {
      ph.ring = 1;
      this.ringT = 0;
    }
    this.ringT -= dt;
    if (this.ringT <= 0) {
      this.ringV = g.audio.play3D('office_phone', ph.pos[0], ph.pos[1], ph.pos[2], { gain: 0.95, ref: 2.2 });
      const dur = this.ringV && this.ringV.src && this.ringV.src.buffer ? this.ringV.src.buffer.duration : 6;
      this.ringT = dur + rand(0.6, 1.2);
    }
    const d = Math.hypot(p.x - ph.pos[0], p.z - ph.pos[2]);
    if (d < 3.0 && g.level.grid.los(p.x, p.z, ph.pos[0], ph.pos[2])) {
      // it stops as you get there
      ph.ring = 0;
      this._stopRing();
      this.phoneN++;
      this.phoneGap = rand(1.4, 2.4);
      if (this.phoneN >= phones.length) F.phonesDone = true;
    }
  }

  /** her whiteboard, close up */
  _boardStart(it) {
    const g = this.g, p = g.player;
    if (this.seq) return;
    const b = it.board;
    const [nx, nz] = b.normal;
    const pos = new Vector3(b.pos[0] + nx * 1.3, b.y + b.h / 2 + 0.02, b.pos[1] + nz * 1.3);
    this.seq = { name: 'board', t: 0, block: true, pos, yaw: Math.atan2(nx, nz) };
    p.frozen = true;
    p.lookLocked = true;
  }

  _board(dt) {
    const g = this.g, s = this.seq, rig = g.rig, p = g.player;
    s.t += dt;
    if (!s.in) {
      s.in = 1;
      rig.override = { pos: s.pos, yaw: s.yaw, pitch: 0, fov: 48 };
      g.audio.play('cam_button', { gain: 0.3, bus: 'ui' });
    }
    if (s.t > 14 || (s.t > 0.8 && g.input.hit('KeyE'))) {
      rig.override = null;
      p.frozen = false;
      p.lookLocked = false;
      this.seq = null;
      if (!this.flags.board) {
        this.flags.board = true;
        // the calling starts while you are still standing there
        this.after(rand(3.5, 5.5), () => this._lureBegin());
      }
    }
  }

  // ---------------------------------------------------------------- the street
  _lureBegin() {
    const F = this.flags;
    if (F.lure || F.hauled) return;
    F.lure = true;
    this.lureT = 0;
    this.voiceT = 0.5;
  }

  /** somebody calls from the house across the street; through its door, the
   *  voice once more right in front of you, and then it is there. If you
   *  never go, it gets tired of calling and comes out */
  _lure(dt) {
    const g = this.g, F = this.flags, p = g.player, lf = this.lureF;
    if (!lf) return;
    // (reading the board is not the only way: long enough down here, and
    // looking out of the window, it starts anyway)
    if (F.chute && !F.lure && !F.hauled) {
      this.lureWait = (this.lureWait || 0) + dt;
      if (this.lureWait > 150) this._lureBegin();
    }
    if (!F.lure || F.lured) return;
    this.lureT += dt;
    this.voiceT -= dt;
    if (this.voiceT <= 0) {
      this.voiceT = rand(7, 11);
      const v = lf.voice;
      const id = Math.random() < 0.55 ? 'voice_hello' : 'voice_help';
      g.audio.play3D(id, v[0], v[1], v[2], { gain: 1.0, ref: 3.5 });
    }
    if (inRect(p.x, p.z, lf.trigger)) return this._lureSpring();
    if (this.lureT > 80 && !this.lureOut) {
      // it stops calling; a while later it comes out
      this.lureOut = true;
      this.after(rand(8, 12), () => {
        if (this.flags.lured) return;
        this.flags.lured = true;
        this._allPhones();
        this._hunt();
      });
    }
  }

  _lureSpring() {
    const g = this.g, F = this.flags, lf = this.lureF, e = g.entity, p = g.player;
    F.lured = true;
    this.markHere('street');
    g.soundscape.duck = 1;
    // the voice, close, in the dark of the hall
    const v = lf.voice;
    g.audio.play3D('voice_hello', v[0], v[1], v[2], { gain: 1.15, ref: 2 });
    this.after(1.5, () => {
      e.spawn(lf.pos[0], lf.pos[1], Math.atan2(p.x - lf.pos[0], p.z - lf.pos[1]), 'stand');
      this.entityCtx = this._ctx(true);
      g.rig.shake = Math.max(g.rig.shake, 0.25);
    });
    this.after(2.3, () => {
      if (e.state === 'stand') e.startChase(this.entityCtx);
      this.chase = { t: 0 };
      this._allPhones();
    });
  }

  /** every phone on the floor at once */
  _allPhones() {
    const g = this.g;
    this._stopRing();
    (g.props.phones || []).forEach((ph, i) => {
      ph.ring = 1;
      this.after(i * 0.35, () => g.audio.play3D('office_phone', ph.pos[0], ph.pos[1], ph.pos[2], { gain: 0.9, ref: 2.2 }));
    });
  }

  /** it comes out of the house looking for you */
  _hunt() {
    const g = this.g, F = this.flags, e = g.entity, lf = this.lureF;
    if (F.hauled || (this.seq && this.seq.block) || e.state !== 'hidden') return;
    e.spawn(lf.pos[0], lf.pos[1], Math.PI, 'hunt');
    e.goTo(g.player.x, g.player.z, true);
    this.entityCtx = this._ctx(true);
    this.chase = { t: 0 };
  }

  // ---------------------------------------------------------------- the rope
  _rope() {
    const g = this.g, F = this.flags, ch = this.chuteF;
    if (this.seq) return;
    if (!F.lured || F.hauled) {
      // pulled twice: it takes a little weight, something shifts far up the
      // chute, then nothing
      g.audio.play('rope_creak', { gain: 0.7 });
      this.after(0.8, () => g.audio.play('rope_creak', { gain: 0.6 }));
      this.after(2.0, () => g.audio.play3D('thud_far', ch.mouth[0] + 3, ch.mouth[1] + 5, ch.mouth[2], { gain: 0.45, ref: 3, muffle: 2 }));
      F.ropeTried = (F.ropeTried || 0) + 1;
      if (F.lure && !F.lured && F.ropeTried >= 2) this.lureT = Math.max(this.lureT || 0, 70);
      return;
    }
    this._haulStart();
  }

  _haulStart() {
    const g = this.g, e = g.entity, ch = this.chuteF, p = g.player;
    this.seq = { name: 'haul', t: 0, block: true, yaw0: p.yaw };
    p.frozen = true;
    p.lookLocked = true;
    this.chase = null;
    if (e.state !== 'hidden') e.reachThrough(ch.land[0] - 0.6, ch.land[1]);
    g.audio.play('rope_creak', { gain: 1.0 });
  }

  /** the rope goes taut and drags you into the chute, and up it */
  _haul(dt) {
    const g = this.g, s = this.seq, rig = g.rig, p = g.player, ch = this.chuteF, hf = this.haulF;
    s.t += dt;
    if (s.t < 1.4) {
      // turned to the mouth, hands on the rope, pulled off your feet
      const want = -Math.PI / 2;
      let dy = want - s.yaw0;
      dy = Math.atan2(Math.sin(dy), Math.cos(dy));
      p.yaw = s.yaw0 + dy * smoothstep(0, 0.35, s.t);
      p.pitch += (0.25 - p.pitch) * Math.min(1, dt * 3);
      const k = smoothstep(0.45, 1.35, s.t);
      p.x += (ch.mouth[0] - 0.2 - p.x) * Math.min(1, dt * 2.5 * k);
      p.z += (ch.mouth[2] - p.z) * Math.min(1, dt * 2.5 * k);
      rig.extraY = -0.6 * k;
      rig.shake = Math.max(rig.shake, 0.25 * k);
      if (s.t > 0.45 && !s.jerk) {
        s.jerk = 1;
        g.audio.play('rope_creak', { gain: 1.1, variant: 2 });
        g.audio.play('thud_body', { gain: 0.6 });
      }
      return;
    }
    if (!s.dark) {
      s.dark = 1;
      g.cam.mCamera.uniforms.uFade.value = 1;
      g.cam.glitchTarget = 0.4;
      g.audio.play('chute_slide', { gain: 0.9, variant: 1, rate: 0.8 });
      g.entity.despawn();
      g.soundscape.stop();
      this.beacons.stop(0.1);
      (g.props.phones || []).forEach((ph) => (ph.ring = 0));
    }
    if (s.t > 2.9 && !s.s2) {
      s.s2 = 1;
      g.audio.play('chute_slide', { gain: 0.8, variant: 0, rate: 0.75 });
      g.audio.play('rope_creak', { gain: 0.8 });
    }
    if (s.t > 4.6 && !s.out) {
      // out over the edge of pit 12, onto the far side
      s.out = 1;
      p.spawn(hf.pos[0], hf.pos[1], hf.yaw);
      g.rig.snap(p);
      rig.extraY = -1.0;
      rig.extraPitch = 0.3;
      g.soundscape.start();
      this.beacons.start();
      g.audio.play('thud_body', { gain: 0.7 });
    }
    if (s.out) {
      const k = smoothstep(4.7, 7.0, s.t);
      g.cam.mCamera.uniforms.uFade.value = 1 - smoothstep(4.7, 5.6, s.t);
      rig.extraY = -1.0 * (1 - k);
      rig.extraPitch = 0.3 * (1 - k);
      if (s.t > 5.8) g.cam.glitchTarget = 0;
    }
    if (s.t > 7.1) {
      rig.extraY = rig.extraPitch = 0;
      p.frozen = false;
      p.lookLocked = false;
      this.seq = null;
      this.flags.hauled = true;
      this.markHere('far_landing');
      // the copy loads while you are in the room that went wrong
      g.world.prefetch('copy').catch(() => {});
      const gd = g.props.interactables.find((i) => i.id === 'green_door');
      if (gd) gd.disabled = false;
      // nobody at the top: the rope lies slack over the edge
      g.soundscape.fear = Math.max(g.soundscape.fear, 0.5);
    }
  }

  // ---------------------------------------------------------------- the end of the pits
  _endStart() {
    const g = this.g, p = g.player;
    if (this.seq) return;
    this.seq = { name: 'end', t: 0, block: true, yaw0: p.yaw };
    p.frozen = true;
    p.lookLocked = true;
    g.audio.play('creak', { gain: 0.4 });
  }

  /** into the vent on hands and knees; dark */
  _end(dt) {
    const g = this.g, s = this.seq, rig = g.rig, p = g.player, vf = this.ventF;
    s.t += dt;
    const k = smoothstep(0, 1.2, s.t);
    p.yaw = s.yaw0 + Math.atan2(Math.sin(Math.PI / 2 * -1 - s.yaw0), Math.cos(Math.PI / 2 * -1 - s.yaw0)) * k;
    // (down to 0.4 m, wherever the eye is: by the vent you are already low)
    rig.extraY = -Math.max(0, p.eye - 0.4) * k;
    p.x += (vf.x - 0.2 - p.x) * Math.min(1, dt * 1.5 * k);
    p.z += (vf.pos[1] - p.z) * Math.min(1, dt * 1.5 * k);
    g.cam.mCamera.uniforms.uFade.value = smoothstep(1.4, 3.2, s.t);
    if (s.t < 3.6 || s.done) return;
    // into the duct: the copy (tools/zones/copy.py) is swapped in in the dark
    const nx = g.world.next;
    const ready = nx && nx.id === 'copy' && nx.done;
    if (!nx || nx.id !== 'copy') g.world.prefetch('copy').catch(() => {});
    if (!ready && !(nx && nx.error) && s.t < 90) return;
    s.done = 1;
    if (ready && g.world.swap('pits_copy')) {
      this.dispose();
      this.timers.length = 0;
      const ch = g._makeChapter();
      ch.enter('pits_copy', this);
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
    g.rig.override = null;
    g.cam.mCamera.uniforms.uMask.value = 0;
    this.beacons.stop(0);
    this.beacons.start();
    this._stopRing();
    (g.props.phones || []).forEach((ph) => (ph.ring = 0));
    if (F.lured && !F.hauled) this.after(3.0, () => this._hunt());
    if (F.hauled) g.world.prefetch('copy').catch(() => {});
  }

  // ---------------------------------------------------------------- interaction
  interact(it) {
    const g = this.g;
    if (it.id === 'battery') {
      g.player.battery = 1;
      g.audio.play('cam_button', { gain: 0.6, bus: 'ui' });
      it.disabled = true;
      if (it.obj) it.obj.visible = false;
      return;
    }
    if (it.id === 'suitcase') {
      g.audio.play('paper_pickup', { gain: 0.7, variant: 1 });
      if (!this.flags.tape4) {
        this.flags.tape4 = true;
        g.audio.play('cassette_button', { gain: 0.5 });
        if (g.player.battery < 0.6) g.player.battery = 1;
        it.prompt = 'read';
      }
      g.openNote('marta_t4');
      return;
    }
    if (it.rope) return this._rope();
    if (it.board) return this._boardStart(it);
    if (it.door) {
      const gd = g.props.greenDoor;
      if (gd && !gd.opening) {
        gd.opening = true;
        it.disabled = true;
        g.audio.play3D('creak', gd.f.x, 1.0, (gd.f.z[0] + gd.f.z[1]) / 2, { gain: 0.8, ref: 2 });
      }
      return;
    }
    if (it.vent) return this._endStart();
    if (it.note) {
      g.audio.play('paper_pickup', { gain: 0.8 });
      g.openNote(it.note);
    }
  }

  /** lost for a long while (Director): the guides get easier to hear */
  onLost(stage) {
    for (const b of this.beacons.list) b.boost = stage ? 1.5 : 1;
  }
}
