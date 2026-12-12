// Tape 1, A1 "the lobby" (docs/DESIGN_V2.md §3 A1): the rebuilt Level 0.
// Beats fire on conditions (where you are, what you have read, what you are
// looking at, how long you have followed the line), not on floor tiles.
// Guidance is a relay: the radio to the camp, the red line to the cut, the
// TV down the orange cord, the red light to the crack.
import { Chapter1 } from './chapter1.js';
import { TV } from './tv.js';
import { Beacons } from '../audio/beacons.js';
import { Director } from './director.js';
import { wrapDelta, clamp } from '../core/util.js';

const inRect = (x, z, r, S) => {
  const cx = (r[0] + r[2]) / 2, cz = (r[1] + r[3]) / 2;
  const dx = Number.isFinite(S) ? wrapDelta(cx, x, S) : x - cx;
  const dz = Number.isFinite(S) ? wrapDelta(cz, z, S) : z - cz;
  return Math.abs(dx) <= (r[2] - r[0]) / 2 && Math.abs(dz) <= (r[3] - r[1]) / 2;
};

/** distance from a point to a polyline (wrap-aware, short polylines) */
function distToLine(x, z, pts, S) {
  let best = 1e9;
  for (let i = 1; i < pts.length; i++) {
    const ax = pts[i - 1][0], az = pts[i - 1][1];
    const px = ax + wrapDelta(ax, x, S), pz = az + wrapDelta(az, z, S);
    const bx = pts[i][0], bz = pts[i][1];
    const vx = bx - ax, vz = bz - az;
    const L2 = vx * vx + vz * vz || 1;
    const t = clamp(((px - ax) * vx + (pz - az) * vz) / L2, 0, 1);
    best = Math.min(best, Math.hypot(px - (ax + vx * t), pz - (az + vz * t)));
  }
  return best;
}

export class LobbyChapter extends Chapter1 {
  constructor(game) {
    super(game);
    this.knockdown = true;
    this.beacons = new Beacons(game);
    this.tv = new TV(game);
    this.lineT = 0;
    this.walked = 0;
    this.lastP = null;
    const L = game.level.layout;
    this.districts = L.districts || [];
    this.rope = (game.level.feature('rope') || {}).points || [];
  }

  /** the district (or named set piece) at a point */
  district(x, z) {
    const S = this.g.level.size;
    let best = null;
    for (const d of this.districts) {
      if (!inRect(x, z, d.rect, S)) continue;
      // named pieces (kitchen, pocket, corridors) sit inside the blocks
      if (!best || (d.rect[2] - d.rect[0]) * (d.rect[3] - d.rect[1]) < (best.rect[2] - best.rect[0]) * (best.rect[3] - best.rect[1])) best = d;
    }
    return best ? best.name : null;
  }
  rectOf(name) {
    const d = this.districts.find((r) => r.name === name);
    return d ? d.rect : null;
  }

  // checkpoints store the player's own yaw (Chapter1 adds a half turn back)
  setCheckpoint(id) {
    super.setCheckpoint(id);
    if (this.checkpoint && this.checkpoint.id === id) this.checkpoint.yaw -= Math.PI;
  }
  markHere(id) {
    const p = this.g.player;
    this.checkpoint = { id, pos: [p.x, p.z], yaw: p.yaw - Math.PI, flags: { ...this.flags } };
  }

  // ---------------------------------------------------------------- start
  start() {
    const g = this.g;
    const sp = this.f('spawn');
    g.player.spawn(sp.pos[0], sp.pos[1], sp.yaw);
    g.rig.snap(g.player);
    g.entity.despawn();
    this.flags = {};
    this.lineT = 0;
    this.walked = 0;
    this.checkpoint = { id: 'start', pos: sp.pos, yaw: sp.yaw - Math.PI, flags: {} };
    if (g.props.doors) g.props.doors.onLatch = (d) => this._latched(d);
    this._setupBeacons();
    if (this.director) this.director.dispose();
    this.director = new Director(this, { safe: (w) => w === 'kitchen' || w === 'pocket' || w === 'stair' });
    this.intro();
    // the beacons were silenced with everything else while you were out
    this.afterKnock = () => {
      this.beacons.stop(0);
      this.beacons.start();
    };
  }

  _setupBeacons() {
    const g = this.g;
    if (this.beacons.list.length) {
      this.beacons.start();
      return;
    }
    const snd = g.level.layout.sounds || [];
    const S = (id) => snd.find((s) => s.id === id);
    const add = (id, clip, alt, opts) => {
      const s = S(id);
      if (!s) return null;
      const c = g.audio.has(clip) ? clip : alt;
      return this.beacons.add({ id, clip: c, pos: s.pos, ...opts });
    };
    add('radio', 'camp_radio', 'radio_static', { gain: 0.9, ref: 3.5, range: 80 });
    add('tv', 'tv_programme', 'radio_static', { gain: 0.85, ref: 3.0, range: 75 });
    add('fridge', 'fridge_hum', 'hum_loop_b', { gain: 0.35, ref: 1.2, range: 14 });
    this.phone = add('phone', 'phone_ring', null, { gain: 0, ref: 3, range: 90, on: false });
    // drips: one at a time, irregular, into the puddles (wet rooms only)
    this.drips = snd.filter((s) => s.id.startsWith('drip')).map((s) => ({ x: s.pos[0], z: s.pos[2], t: Math.random() * 3 }));
    if (!g.audio.has('drip_single')) {
      for (const s of snd.filter((s) => s.id.startsWith('drip'))) {
        this.beacons.add({ id: s.id, clip: 'drip_loop', pos: s.pos, gain: 0.5, ref: 1.2, range: 18 });
      }
      this.drips = [];
    }
    // (the phone recording carries its own ring cadence: it simply loops)
    this._deviceSwitches();
    this.beacons.start();
  }

  /** the camp radio and the kitchen TV can be switched off, each once its
   *  part is done: the radio once you have found the camp, the TV once
   *  Dan's tape has played out (the ringing phone is never switched off) */
  _deviceSwitches() {
    const g = this.g, B = this.beacons;
    // (the radio stands on the carpet at the camp)
    B.offer(B.get('radio'), { y: 0.15, r: 1.6, when: () => !!this.flags.campFound });
    const tvp = g.props.tv;
    if (!tvp) return;
    B.offer(B.get('tv'), {
      x: tvp.x, z: tvp.z, y: 0.95, r: 2.0, click: 'light_switch',
      when: () => !!this.flags.tapeSeen && !this.tv.playing,
      onOff: () => {
        this.tvOff = true;
        this.tv.mode = 'off';
        g.audio.play3D('static_burst', tvp.x, 0.95, tvp.z, { gain: 0.12, ref: 1.2 });
      },
    });
  }

  // ---------------------------------------------------------------- per frame
  update(dt) {
    const g = this.g;
    this.t += dt;
    if (g.player.lampOn) this.lampUsed = true;
    for (let i = this.timers.length - 1; i >= 0; i--) {
      const tm = this.timers[i];
      tm.t -= dt;
      if (tm.t <= 0) {
        this.timers.splice(i, 1);
        tm.fn();
      }
    }
    this.tv.update(dt);
    this._tvEmit();
    if (this.seq) {
      if (this.seq.name === 'intro') this._intro(dt);
      else if (this.seq.name === 'capture') this._capture(dt);
      else if (this.seq.name === 'knock') this._knock(dt);
      else if (this.seq.name === 'exit') this._exit(dt);
      if (this.seq && this.seq.block) return;
    }
    if (this.holdT > 0) this.holdT -= dt;
    this.beacons.update(dt);
    if (this.director) this.director.update(dt);
    this._dripsAndBuckets(dt);
    if (this.flags.stairIn && g.devA2) this._below();
    if (this.rattleT > 0) this.rattleT -= dt;
    const F = this.flags;
    const p = g.player;
    const S = g.level.size;
    if (this.lastP) this.walked += Math.hypot(wrapDelta(this.lastP[0], p.x, S), wrapDelta(this.lastP[1], p.z, S));
    this.lastP = [p.x, p.z];
    const where = this.district(p.x, p.z);
    this.where = where;
    const fwdX = -Math.sin(p.yaw), fwdZ = -Math.cos(p.yaw);

    // B1: somewhere far off a phone rings, twice, and stops
    if (!F.phoneTease && this.t > 75 && this.walked > 40 && this.phone) {
      F.phoneTease = true;
      this.phone.on = true;
      this.phone.gain = 0.8;
      this.after(11.5, () => {
        if (!this.flags.blackout) this.phone.on = false;
      });
    }

    // B2: the camp
    const camp = this.f('camp');
    if (!F.campFound && camp && Math.hypot(wrapDelta(p.x, camp.pos[0], S), wrapDelta(p.z, camp.pos[1], S)) < 4.5) {
      F.campFound = true;
      g.soundscape.fear = Math.max(g.soundscape.fear, 0.1);
    }

    // B3: following the line; a howl from where it goes
    if (F.noteRead && this.rope.length) {
      if (distToLine(p.x, p.z, this.rope, S) < 2.6) this.lineT += dt;
      if (!F.howl && this.lineT > 40 && (F.sighting || this.lineT > 70)) {
        F.howl = true;
        const cut = this.f('rope_cut').pos;
        const dx = wrapDelta(p.x, cut[0], S), dz = wrapDelta(p.z, cut[1], S);
        const d = Math.hypot(dx, dz) || 1;
        const k = Math.min(1, 42 / d);
        g.audio.play3D('entity_howl_far', p.x + dx * k, 2, p.z + dz * k, { gain: 1.2, ref: 6, muffle: 2 });
        g.soundscape.fear = Math.max(g.soundscape.fear, 0.4);
      }
    }

    // B4: the first sighting, down corridor B (or wherever the line is long and straight)
    const sg = this.f('sighting');
    if (F.noteRead && !F.sighting && sg && g.entity.state === 'hidden') {
      const pp = sg.player;
      const inB = Math.abs(wrapDelta(pp[0], p.x, S)) < 1.6 && wrapDelta(pp[1], p.z, S) > -7 && wrapDelta(pp[1], p.z, S) < 15;
      const lookingSouth = fwdZ > 0.8;
      if (inB && lookingSouth && this.lineT > 6) {
        // the hum drains for a moment first
        F.sighting = true;
        if (this.director) this.director.prelude(1.3 + Math.random() * 0.9, () => this._sightingStart(sg));
        else this._sightingStart(sg);
      }
    }
    if (this.sight) this._sighting(dt);

    // B5: the cut
    const cut = this.f('rope_cut');
    if (!F.cut && cut && Math.hypot(wrapDelta(p.x, cut.pos[0], S), wrapDelta(p.z, cut.pos[1], S)) < 2.6) {
      F.cut = true;
      this.setCheckpoint('cut');
      g.soundscape.fear = Math.max(g.soundscape.fear, 0.25);
    }

    // B6: the kitchen, a safe room with the TV on
    if (where === 'kitchen') {
      if (!F.kitchen) {
        F.kitchen = true;
        this.setCheckpoint('kitchen');
      }
      this.kitchenT = (this.kitchenT || 0) + dt;
      g.soundscape.fear = Math.max(0, g.soundscape.fear - dt * 0.05);
    } else if (F.kitchen) this.awayT = (this.awayT || 0) + dt;
    const tvp = g.props.tv;
    if (tvp) {
      const dx = wrapDelta(p.x, tvp.x, S), dz = wrapDelta(p.z, tvp.z, S);
      const d = Math.hypot(dx, dz);
      const facing = (dx * fwdX + dz * fwdZ) / (d || 1);
      this.tvNear = d < 9;
      if (d < 4.2 && facing > 0.8 && !this.tv.playing && !F.tapeSeen && !this.tvOff) {
        this.watchT = (this.watchT || 0) + dt;
        if (this.watchT > 1.2) this._playTape();
      } else this.watchT = 0;
      if (this.tv.playing) {
        // watching it: stay with it to count it as seen
        if (d < 6 && facing > 0.6) this.tapeWatch = (this.tapeWatch || 0) + dt;
        if (this.tapeWatch > 22) F.tapeSeen = true;
      }
    }

    // B7: the blackout, when you go on toward the dark rooms
    const toward = where === 'DARK' || (where === 'KITCHEN' && p.x < 40 && F.kitchen);
    if (!F.blackout && toward && (F.tapeSeen || (F.kitchen && this.awayT > 25))) this._blackout();
    if (F.blackout && !F.darkMark && this.t - this.blackoutT > 10) {
      F.darkMark = true;
      this.markHere('dark');
    }

    // B8: stalked in the dark
    if (F.blackout) this._dark(dt);
    if (this.chase) this._chaseLobby(dt);

    // B9: the exit pocket
    if (where === 'pocket' && !F.pocket) {
      F.pocket = true;
      this.markHere('pocket');
    }
    if (g.props.exitSign) g.props.exitSign.mod = Math.random() < 0.015 ? 0.35 : 1;
  }

  /** water dripping into the puddles; a bucket you walk into goes over */
  _dripsAndBuckets(dt) {
    const g = this.g, p = g.player, S = g.level.size;
    for (const d of this.drips || []) {
      d.t -= dt;
      if (d.t > 0) continue;
      d.t = 1.4 + Math.random() * 2.4;
      const dx = wrapDelta(p.x, d.x, S), dz = wrapDelta(p.z, d.z, S);
      if (dx * dx + dz * dz > 22 * 22) continue;
      g.audio.play3D('drip_single', p.x + dx, 0.05, p.z + dz, { gain: 0.45 + Math.random() * 0.2, ref: 1.2 });
    }
    for (const b of g.props.buckets || []) {
      if (b.down) continue;
      const dx = wrapDelta(p.x, b.x, S), dz = wrapDelta(p.z, b.z, S);
      if (dx * dx + dz * dz > 0.5 * 0.5 || p.speed < 0.8) continue;
      b.down = true;
      const o = b.it.obj;
      const a = Math.atan2(p.vx, p.vz);
      o.rotation.order = 'YXZ';
      o.rotation.y = a;
      o.rotation.x = Math.PI / 2 - 0.08;
      o.position.y = 0.15;
      b.it.y = 0.15;
      b.it.x += Math.sin(a) * 0.35;
      b.it.z += Math.cos(a) * 0.35;
      g.audio.play3D('bucket_kick', b.it.x, 0.2, b.it.z, { gain: 0.9, ref: 1.5 });
      p.lastNoise = Math.max(p.lastNoise || 0, 0.8);
    }
  }

  /** before the main frame: Dan's tape renders when you can see the TV */
  preRender() {
    this.tv.render(this.tvNear);
  }

  _tvEmit() {
    const tvp = this.g.props.tv;
    if (!tvp || !tvp.emit) return;
    if (this.tvOff) {
      // switched off: a dark screen, and its glow on the room goes too
      tvp.emit.setRGB(0, 0, 0);
      const L = this.g.level.lights;
      for (const f of L.fixtures) {
        if (f.circuit !== 'tv' || f.target === 0) continue;
        if (Math.hypot(f.x - tvp.x, f.z - tvp.z) < 5) L.setFixture(f, 0, 0, 0.2);
      }
      return;
    }
    const m = this.tv.mode;
    const k = m === 'tape' ? 1.1 : m === 'blue' ? 1.3 : 1.6;
    const flick = 0.94 + Math.random() * 0.06;
    tvp.emit.setRGB(k * flick, k * flick, k * flick);
  }

  _playTape() {
    const g = this.g;
    this.tv.playTape();
    this.tapeWatch = 0;
    g.audio.play3D('vcr_insert', g.props.tv.x, 0.6, g.props.tv.z, { gain: 0.7, ref: 1.5 });
    const tvb = this.beacons.get('tv');
    if (tvb) tvb.gain = 0.15; // the programme is gone; the tape is quiet
    const T = g.props.tv;
    // Dan, through the TV speaker: his steps, his breathing, his "hello?"
    if (g.audio.has('tape_hiss_loop')) this.tapeHiss = g.audio.loop('tv_tape', 'tape_hiss_loop', { pos: [T.x, 0.95, T.z], gain: 0.33, ref: 1.6, muffle: 1 });
    const walkT = this.tv.len / this.tv.walk;
    for (let t = 4.2; t < 4 + walkT; t += 0.58 + Math.random() * 0.06) {
      this.after(t, () => this.tv.playing && g.audio.play3D('step_carpet_walk', T.x, 0.9, T.z, { gain: 0.35, ref: 1.2, muffle: 1 }));
    }
    // Dan calls out on his tape (the take the tall one learns: see _dark)
    this.after(4 + walkT * 0.55, () => this.tv.playing && g.audio.play3D('voice_hello', T.x, 0.95, T.z, { gain: 0.6, ref: 1.4, muffle: 1, variant: 1 }));
    this.tv.onEnd = () => {
      g.audio.play3D('static_burst', T.x, 0.95, T.z, { gain: 0.8, ref: 1.6 });
      this.after(0.8, () => g.audio.play3D('vcr_play', T.x, 0.55, T.z, { gain: 0.7, ref: 1.4 }));
      // (not if you have switched it off in the meantime)
      this.after(6.0, () => !this.tvOff && g.audio.play3D('crt_on', T.x, 0.95, T.z, { gain: 0.6, ref: 1.4 }));
      if (this.tapeHiss) this.tapeHiss.stop(0.3);
      this.tapeHiss = null;
      this.flags.tapeSeen = true;
      g.soundscape.fear = Math.max(g.soundscape.fear, 0.55);
      if (tvb) this.after(7, () => (tvb.gain = 0.85));
    };
  }

  // ---------------------------------------------------------------- sighting
  _sightingStart(sg) {
    const g = this.g;
    this.flags.sighting = true;
    const [ex, ez] = sg.entity;
    g.entity.spawn(ex, ez, 0, 'scripted');
    // step out of the side room into the corridor, toward the player's side
    g.entity.goTo(sg.entity[0] - 2.2, sg.entity[1], false);
    this.sight = { t: 0, seen: false, walked: false, exit: sg.toward, stood: false };
    this.flickerAround(ex, ez, 4.5, 3.5);
  }

  _sighting(dt) {
    const g = this.g, s = this.sight, e = g.entity;
    s.t += dt;
    if (e.state === 'hidden') {
      this.sight = null;
      return;
    }
    if (!s.stood && !e.path) {
      s.stood = true;
      e.setState('stand');
    }
    const onScreen = g.isOnScreen(e.x, 2.0, e.z);
    if (onScreen && !s.seen && s.stood) {
      s.seen = true;
      s.seenT = s.t;
      // no sting: the lights around it sag, the hum dips, that's all
      g.soundscape.fear = Math.max(g.soundscape.fear, 0.8);
      this.flickerAround(e.x, e.z, 5, 2.5);
    }
    const close = e.distToPlayer < 9;
    if (s.stood && !s.walked && ((s.seen && s.t - s.seenT > 2.2) || s.t > 12 || close)) {
      s.walked = true;
      e.setState('walkoff');
      e.goTo(s.exit[0], s.exit[1], close);
    }
    if (s.walked && !onScreen) {
      s.hiddenT = (s.hiddenT || 0) + dt;
      if (s.hiddenT > 1.2) {
        e.despawn();
        this.sight = null;
      }
    } else if (s.walked) s.hiddenT = 0;
    if (s.t > 30) {
      e.despawn();
      this.sight = null;
    }
  }

  // ---------------------------------------------------------------- blackout
  _blackout() {
    const g = this.g;
    const F = this.flags;
    F.blackout = true;
    this.blackoutT = this.t;
    // the wave starts at the far side of the dark rooms and comes toward you
    const dark = this.districts.filter((d) => d.name === 'DARK');
    const p = g.player;
    let ox = 6, oz = 57.6;
    if (dark.length) {
      const r = dark[0].rect;
      ox = r[0] + 3;
      oz = (r[1] + (dark[dark.length - 1].rect[3])) / 2;
    }
    const L = g.level.lights;
    const keep = new Set(L.fixtures.filter((f) => ['kitchen', 'tv', 'emergency', 'camp', 'stair'].includes(f.circuit)).map((f) => f.i));
    const S = g.level.size;
    const dp = Math.hypot(wrapDelta(ox, p.x, S), wrapDelta(oz, p.z, S));
    this.blackoutList = L.blackout(ox, oz, dp + 14, 7.5, keep);
    g.audio.play('power_down', { gain: 0.9 });
    // the hum goes out with the lights; the TV keeps playing behind you
    this.after(dp / 7.5, () => {
      g.soundscape.silence = 1;
      g.soundscape.fear = Math.max(g.soundscape.fear, 0.6);
    });
    // a hint only for someone who has never found the lamp, after a while
    this.after(dp / 7.5 + 9, () => {
      if (!g.player.lampOn && !this.lampUsed) g.ui.hint(g.ui.s.hintLight, 6);
    });
    this.after(dp / 7.5 + 50, () => (g.soundscape.silence = Math.min(g.soundscape.silence, 0.65)));
    this._doorPrompt('open');
    // the phone in the pocket starts ringing and keeps ringing
    if (this.phone) {
      this.after(14, () => {
        this.phone.on = true;
        this.phone.gain = 0.9;
      });
    }
  }

  // ---------------------------------------------------------------- the dark
  _dark(dt) {
    const g = this.g, F = this.flags, e = g.entity, p = g.player;
    // knocked down a moment ago: it keeps away for a while
    if (this.holdT > 0) return;
    const since = this.t - this.blackoutT;
    const S = g.level.size;
    const crack = this.f('crack');
    const dCrack = crack ? Math.hypot(wrapDelta(p.x, crack.pos[0], S), wrapDelta(p.z, crack.pos[1], S)) : 99;
    // it comes in behind you a while after the lights go
    if (!F.stalk && since > 16 && e.state === 'hidden' && this.where !== 'kitchen' && this.where !== 'pocket') {
      const spot = this._spotOutOfSight(16, 24);
      if (spot) {
        F.stalk = true;
        e.spawn(spot[0], spot[1], 0, 'stalk');
        this.entityCtx = this._ctx(false);
      }
    }
    // the lure: Dan's "hello?" (the same take as on his tape) from a dead end
    if (F.stalk && !F.mimic && since > 30 && e.state === 'stalk') {
      F.mimic = true;
      const spot = this._spotOutOfSight(12, 18) || [e.x, e.z];
      this.mimicAt = spot;
      // it can only say what it has heard: Dan's words from the tape, the same
      // take exactly, twice
      g.audio.play3D('voice_hello', spot[0], 1.6, spot[1], { gain: 0.9, ref: 2.2, variant: 1, pitchVar: 0 });
      this.after(9, () => {
        if (!this.mimicMet) g.audio.play3D('voice_hello', spot[0], 1.6, spot[1], { gain: 0.8, ref: 2.2, variant: 1, pitchVar: 0 });
      });
      this.entityCtx = this._ctx(true);
    }
    if (this.mimicAt && !this.mimicMet && Math.hypot(wrapDelta(p.x, this.mimicAt[0], S), wrapDelta(p.z, this.mimicAt[1], S)) < 3.5) {
      // nobody there. something breathes right beside you
      this.mimicMet = true;
      g.audio.play3D('entity_rattle', p.x + Math.sin(p.yaw) * 1.4, 2.3, p.z + Math.cos(p.yaw) * 1.4, { gain: 0.45, ref: 1 });
      if (e.state === 'stalk') {
        e.setState('hunt');
        e.goTo(p.x, p.z, false);
      }
    }
    // stalking turns into the chase when it sees you; or, near the end, it
    // comes for you anyway: from behind, following the sound of you
    if (!this.chase && !F.escaped && (e.state === 'scream' || e.state === 'chase')) this._chaseBegin();
    if (!this.chase && !F.escaped && !F.forced && dCrack < 30 && since > 8) {
      F.forced = true;
      const behind = this._spotBehind(crack ? crack.pos : null, 13, 18);
      if (behind && (e.state === 'hidden' || e.distToPlayer > 20 || !e.seen)) {
        e.spawn(behind[0], behind[1], 0, 'hunt');
      } else if (e.state !== 'hidden') e.setState('hunt');
      if (e.state === 'hunt') {
        this.entityCtx = this._ctx(true);
        e.goTo(p.x, p.z, false);
        g.audio.play3D('entity_rattle', e.x, 2.4, e.z, { gain: 0.8 });
      }
    }
    if (e.state === 'hunt' && !this.chase) {
      this.huntT = (this.huntT || 0) - dt;
      if (this.huntT <= 0) {
        this.huntT = 1.1;
        e.goTo(p.x, p.z, false);
      }
    }
  }

  /** a spot out of sight, r0..r1 away, on the far side from `away` */
  _spotBehind(away, r0, r1) {
    const g = this.g, p = g.player, S = g.level.size;
    for (let k = 0; k < 6; k++) {
      const s = this._spotOutOfSight(r0, r1);
      if (!s) continue;
      if (!away) return s;
      const dp = Math.hypot(wrapDelta(p.x, away[0], S), wrapDelta(p.z, away[1], S));
      const ds = Math.hypot(wrapDelta(s[0], away[0], S), wrapDelta(s[1], away[1], S));
      if (ds > dp + 5) return s;
    }
    return this._spotOutOfSight(r0, r1);
  }

  _ctx(allowChase) {
    const g = this.g;
    return {
      allowChase,
      gentle: this.captures >= 3 ? 0.8 : this.captures >= 2 ? 0.88 : 0,
      maxChase: 55,
      onChase: () => {
        g.soundscape.fear = 1;
        g.rig.shake = Math.max(g.rig.shake, 0.4);
      },
      onReach: () => {
        g.rig.shake = Math.max(g.rig.shake, 0.6);
        g.soundscape.fear = 1;
      },
      onLost: () => {
        if (this.chase) this.chase.lost = true;
      },
    };
  }

  /** a free point r0..r1 from the player that the player cannot see */
  _spotOutOfSight(r0, r1) {
    const g = this.g, p = g.player, grid = g.level.grid;
    for (let k = 0; k < 40; k++) {
      const a = Math.random() * Math.PI * 2;
      const r = r0 + Math.random() * (r1 - r0);
      let x = p.x + Math.cos(a) * r, z = p.z + Math.sin(a) * r;
      [x, z] = grid.nearestFree(x, z, 0.45, true);
      if (grid.los(p.x, p.z, x, z)) continue;
      if (this.district(x, z) === 'kitchen' || this.district(x, z) === 'pocket') continue;
      const path = g.level.nav.path(x, z, p.x, p.z, { maxNodes: 3000 });
      if (!path || !path.found || path.cost > r1 * 2.2) continue;
      return [x, z];
    }
    return null;
  }

  _chaseBegin() {
    const g = this.g;
    this.chase = { t: 0, lost: false };
    this.flags.chase = true;
    if (!this.flags.chaseMark) {
      this.flags.chaseMark = true;
      this.markHere('chase');
      this.checkpoint.flags.chase = false;
      this.checkpoint.flags.forced = false;
    }
    g.soundscape.silence = 0.3;
  }

  _chaseLobby(dt) {
    const g = this.g, c = this.chase, e = g.entity;
    c.t += dt;
    const S = g.level.size;
    const crack = this.f('crack');
    if (crack && !c.through && this.where === 'pocket') {
      c.through = true;
      c.lost = true;
      this.flags.escaped = true;
      // it reaches in after you, then gives up
      if (e.state !== 'hidden' && e.state !== 'walkoff') e.reachThrough(crack.pos[0], crack.pos[1] - 0.7);
    }
    if (c.lost && (e.state === 'hidden' || e.state === 'search')) {
      if (e.state === 'search') this.after(6, () => g.entity.state === 'search' && g.entity._leave());
      this.chase = null;
      if (!this.flags.escaped) this.flags.escaped = true;
      g.soundscape.fear = 0.6;
    }
    void S;
  }

  // ---------------------------------------------------------------- after a capture
  restoreCheckpoint() {
    super.restoreCheckpoint();
    // a TV you switched off had played the tape out (it stays off)
    if (this.tvOff) this.flags.tapeSeen = true;
    // the capture stopped every sound: the things that keep playing play on
    this.beacons.stop(0);
    this.beacons.start();
    this.chaseHold = 0;
    if (this.flags.blackout) this._doorPrompt(this.flags.stairIn ? 'locked' : 'open');
    if (this.flags.stairIn) this.g.soundscape.silence = 0;
    // a capture changes things: it does not come back the same way
    this.flags.stalk = false;
    this.flags.mimic = this.flags.mimic && this.captures > 1;
    this.mimicMet = false;
    this.lastP = null;
    if (this.flags.blackout) this.blackoutT = this.t - 6;
  }

  interact(it) {
    const g = this.g;
    if (this.beacons.interact(it)) return;
    if (it.note) {
      g.audio.play('paper_pickup', { gain: 0.8 });
      g.openNote(it.note, () => {
        if (it.id === 'camp_note' && !this.flags.noteRead) {
          this.flags.noteRead = true;
          this.flags.campFound = true;
          this.setCheckpoint('camp');
          this.after(4, () => g.ui.hint(g.ui.s.hintZoom, 5));
        }
      });
      return;
    }
    if (it.id === 'battery') {
      g.player.battery = 1;
      g.audio.play('cam_button', { gain: 0.6, bus: 'ui' });
      it.disabled = true;
      if (it.obj) it.obj.visible = false;
      return;
    }
    if (it.door) this._door(it);
  }

  /** the pocket door's push-bar side handle prompt */
  _doorPrompt(p) {
    const D = this.g.props.doors;
    const d = D && D.get('pocket');
    if (d) d.handles[0].prompt = p;
  }

  _rattle(it) {
    if (this.rattleT > 0) return;
    this.g.audio.play('door_locked_rattle', { gain: 0.9 });
    this.rattleT = 1.3;
    it.prompt = 'locked';
  }

  /** fire doors: the pocket door (maglocked until the blackout, then it lets
   *  you onto the stair and locks behind you) and the door at the bottom */
  _door(it) {
    const g = this.g;
    const D = g.props.doors;
    const d = D.get(it.door);
    if (!d) return;
    if (it.door === 'pocket') {
      if (it.side < 0 || d.locked || !this.flags.blackout) {
        if (d.open < 0.05) this._rattle(it);
        if (it.side > 0) this.flags.doorTried = true;
        return;
      }
      if (d.target === 1) return;
      // the maglock let go when the power went: push the bar
      if (this.phone) this.phone.on = false;
      g.audio.play3D('door_pushbar', d.x, d.y + 1, d.z, { gain: 1, ref: 2 });
      this.after(0.22, () => g.audio.play3D('door_metal_open', d.x, d.y + 1, d.z, { gain: 0.9, ref: 2 }));
      D.open('pocket', 0.8);
      d.closer = true;
      this.flags.doorOpen = true;
      return;
    }
    if (it.door === 'stair_bottom') {
      if (it.side < 0) return;
      const nx = g.world.next;
      // the rooms below are still loading: the door opens once they are there
      if (g.devA2 && !(nx && nx.error)) {
        this.pendingBottom = true;
        return;
      }
      this.exit();
    }
  }

  /** on the stair: the rooms below load in the background and are swapped
   *  in under you on the lower flight (both zones have the same stairwell) */
  _below() {
    const g = this.g, p = g.player;
    if (!this.belowReq) {
      this.belowReq = true;
      g.world.prefetch('a2').catch(() => {});
    }
    const nx = g.world.next;
    if (!nx || !nx.done || this.seq) return;
    const st = this.f('stair');
    if (!st || !inRect(p.x, p.z, st.rect, g.level.size) || (p.y > -0.9 && !this.pendingBottom)) return;
    if (!g.world.swap('lobby_a2')) {
      nx.error = nx.error || new Error('swap failed');
      return;
    }
    this.leave();
    const ch = g._makeChapter();
    ch.enter('lobby_a2', this);
    g.chapter = ch;
    g.entity.onCapture = () => g.chapter.capture();
    if (this.pendingBottom) ch.interact({ door: 'stair_bottom', side: 1 });
  }

  /** lost for a long while (Director): the guide you need now gets easier
   *  to hear; after much longer, two words */
  onLost(stage) {
    const g = this.g, F = this.flags;
    for (const b of this.beacons.list) b.boost = 1;
    if (!stage) return;
    const id = !F.campFound || !F.cut ? 'radio' : F.blackout ? 'phone' : 'tv';
    const b = this.beacons.get(id);
    if (b) b.boost = 1.5;
    if (stage === 2) g.ui.hint(g.ui.s.hintListen, 6);
  }

  dispose() {
    if (!this.left) this.leave();
  }

  /** the tape went on below: this zone's sounds and screens stop */
  leave() {
    this.left = true;
    if (this.director) this.director.dispose();
    this.beacons.stop(0.6);
    this.beacons.dropOffers();
    this.beacons.list = [];
    this.drips = [];
    this.timers.length = 0;
    this.tv.dispose();
  }

  /** a fire door's closer has pulled it shut */
  _latched(d) {
    const g = this.g;
    g.audio.play3D('door_metal_close', d.x, d.y + 1.2, d.z, { gain: 1.1, ref: 2.5 });
    if (d.id !== 'pocket') return;
    g.props.doors.setLocked('pocket', true);
    d.handles[1].prompt = 'locked';
    if (!this.flags.stairIn) {
      this.flags.stairIn = true;
      this.setCheckpoint('stair');
      // nothing follows you onto the stair
      if (g.entity.state !== 'hidden') g.entity.setState('walkoff');
      this.chase = null;
      g.soundscape.silence = 0;
      g.soundscape.fear = Math.min(g.soundscape.fear, 0.3);
    }
  }

  /** the tape ends at the door at the bottom of the stair (for now) */
  exit() {
    const g = this.g;
    if (this.seq) return;
    const D = g.props.doors;
    const d = D && D.get('stair_bottom');
    if (!d) return super.exit();
    g.player.frozen = true;
    g.audio.play3D('door_pushbar', d.x, d.y + 1, d.z, { gain: 1, ref: 2 });
    this.after(0.25, () => g.audio.play3D('door_metal_open', d.x, d.y + 1, d.z, { gain: 1, ref: 2 }));
    D.open('stair_bottom', 0.75);
    g.props.door = { fire: true, nx: d.nx, nz: d.nz, x: d.x, z: d.z };
    this.seq = { name: 'exit', t: 0, block: true };
  }

}
