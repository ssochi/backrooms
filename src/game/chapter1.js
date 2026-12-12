// Chapter 1 "The Lobby": scripted beats on top of free exploration.
import * as THREE from 'three';
import { wrapDelta, clamp, lerp, smoothstep } from '../core/util.js';

const near = (g, pos, r) => {
  const S = g.level.size;
  return Math.hypot(wrapDelta(g.player.x, pos[0], S), wrapDelta(g.player.z, pos[1], S)) < r;
};

export class Chapter1 {
  constructor(game) {
    this.g = game;
    this.flags = {};
    this.t = 0;
    this.seq = null; // running timed sequence
    this.timers = [];
    this.captures = 0;
    this.checkpoint = null;
    this.blackoutList = null;
    // the lobby's blackout (its flag goes on with you into later chapters,
    // whose lights it never touched)
    this.ownsBlackout = true;
  }

  // ---------------------------------------------------------------- helpers
  after(sec, fn) {
    this.timers.push({ t: sec, fn });
  }
  f(type) {
    return this.g.level.feature(type);
  }

  setCheckpoint(id) {
    const cp = this.g.level.layout.features.find((f) => f.type === 'checkpoint' && f.id === id);
    if (!cp) return;
    this.checkpoint = { id, pos: cp.pos, yaw: cp.yaw, flags: { ...this.flags } };
  }

  /** stop a running sequence and undo what it does to the camera and the
   *  screen (full: also every pending timer, for a new run or the title) */
  abortSeq(full = false) {
    const g = this.g;
    const name = this.seq && this.seq.name;
    this.seq = null;
    if (full) {
      this.timers.length = 0;
      this.chase = null;
      this.sight = null;
    }
    g.player.frozen = false;
    g.player.lookLocked = false;
    const rig = g.rig;
    rig.extraY = rig.extraRoll = rig.extraPitch = 0;
    rig.shake = 0;
    const cam = g.cam;
    cam.mCamera.uniforms.uFade.value = 0;
    cam.mVHS.uniforms.uRewind.value = 0;
    cam.mVHS.uniforms.uNoSignal.value = 0;
    cam.glitchTarget = 0;
    // cut short before the room tone came up
    if (!full && name === 'intro') g.soundscape.start();
  }

  // ---------------------------------------------------------------- start
  start() {
    const g = this.g;
    const sp = this.f('spawn');
    g.player.spawn(sp.pos[0], sp.pos[1], sp.yaw + Math.PI);
    g.rig.snap(g.player);
    g.entity.despawn();
    this.flags = {};
    this.checkpoint = { id: 'start', pos: sp.pos, yaw: sp.yaw, flags: {} };
    this.intro();
  }

  intro() {
    const g = this.g;
    const p = g.player, rig = g.rig;
    p.frozen = true;
    p.lookLocked = true;
    p.pitch = -0.1;
    rig.extraY = -1.42;
    rig.extraRoll = 1.38;
    rig.extraPitch = 0.05;
    g.cam.mCamera.uniforms.uFade.value = 1;
    g.audio.play('whoosh_noclip', { gain: 0.9, bus: 'ui' });
    g.ui.osd('tl', '▶ ' + g.ui.s.playOsd, 4000);
    this.seq = { name: 'intro', t: 0 };
  }

  _intro(dt) {
    const g = this.g, s = this.seq, rig = g.rig;
    s.t += dt;
    const t = s.t;
    const u = g.cam.mCamera.uniforms;
    if (t > 0.5 && !s.burst) {
      s.burst = 1;
      g.cam.glitchTarget = 1;
      g.audio.play('static_burst', { gain: 0.5, bus: 'tape' });
      g.audio.play('thud_body', { gain: 0.8 });
    }
    if (t > 1.0) g.cam.glitchTarget = 0;
    u.uFade.value = clamp(1 - (t - 0.6) / 1.2, 0, 1);
    if (t > 1.6 && !s.sound) {
      s.sound = 1;
      g.soundscape.start();
    }
    // camera lying on its side; picked up at 4.2 s
    const k = smoothstep(4.2, 6.6, t);
    const e = k * k * (3 - 2 * k);
    rig.extraY = lerp(-1.42, 0, e) + Math.sin(t * 9) * 0.01 * k * (1 - k) * 4;
    rig.extraRoll = lerp(1.38, 0, smoothstep(4.0, 6.2, t)) + Math.sin(t * 3.1) * 0.04 * (1 - k);
    rig.extraPitch = lerp(0.05, 0, e);
    if (t > 4.2 && !s.lift) {
      s.lift = 1;
      g.audio.play('cam_button', { gain: 0.5 });
    }
    if (t > 6.8) {
      rig.extraY = rig.extraRoll = rig.extraPitch = 0;
      g.player.frozen = false;
      g.player.lookLocked = false;
      this.seq = null;
      // the frame may refuse pointer lock: then looking is click-and-drag
      const drag = g.input.lockFailed && !g.input.locked;
      g.ui.hint(drag ? g.ui.s.hintMoveDrag : g.ui.s.hintMove, drag ? 10 : 7);
      this.after(30, () => g.ui.hint(g.ui.s.hintRun, 6));
    }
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
      if (this.seq.name === 'intro') this._intro(dt);
      else if (this.seq.name === 'capture') this._capture(dt);
      else if (this.seq.name === 'exit') this._exit(dt);
      if (this.seq && this.seq.block) return;
    }
    const F = this.flags;
    const p = g.player;

    // camp radio static: guides the player by ear until the camp is found
    if (!F.campFound) {
      this.radioT = (this.radioT ?? 3) - dt;
      if (this.radioT <= 0) {
        this.radioT = 7 + Math.random() * 4;
        const c = this.f('camp').pos;
        g.audio.play3D('radio_static', c[0], 0.6, c[1], { gain: 0.9, ref: 2.5 });
      }
      if (near(g, this.f('camp').pos, 3.2)) {
        F.campFound = true;
        g.soundscape.fear = Math.max(g.soundscape.fear, 0.15);
      }
    }

    // howl
    const howl = this.f('event_howl');
    if (F.noteRead && !F.howl && howl && near(g, howl.pos, 3)) {
      F.howl = true;
      const a = g.player.yaw + Math.PI * (0.6 + Math.random() * 0.8);
      const x = p.x - Math.sin(a) * 38, z = p.z - Math.cos(a) * 38;
      g.audio.play3D('entity_howl_far', x, 2, z, { gain: 1.3, ref: 6, muffle: 1 });
      g.soundscape.fear = Math.max(g.soundscape.fear, 0.45);
      this.flickerAround(p.x, p.z, 7, 1.5);
    }

    // sighting
    const sg = this.f('event_sighting');
    if (F.noteRead && !F.sighting && sg && near(g, sg.pos, 2.2)) {
      F.sighting = true;
      const [ex, ez] = sg.entity;
      g.entity.spawn(ex, ez, Math.atan2(wrapDelta(ex, p.x, g.level.size), wrapDelta(ez, p.z, g.level.size)), 'stand');
      this.sight = { t: 0, seen: false, walked: false, exit: sg.exit };
      this.flickerAround(ex, ez, 4, 3);
    }
    if (this.sight) this._sighting(dt);

    // rope cut
    const cut = this.f('rope_cut');
    if (!F.cut && cut && near(g, cut.pos, 2.2)) {
      F.cut = true;
      this.setCheckpoint('cut');
      g.soundscape.fear = Math.max(g.soundscape.fear, 0.3);
    }

    // blackout
    const bo = this.f('event_blackout');
    if (F.cut && !F.blackout && bo && near(g, bo.pos, bo.radius || 2)) {
      F.blackout = true;
      this.blackoutCenter = [p.x, p.z];
      this.blackoutList = g.level.lights.blackout(p.x, p.z, 36, 8);
      const door = g.props.interactables.find((i) => i.id === 'exit_door');
      if (door) door.prompt = 'open';
      g.audio.play('power_down', { gain: 1.0 });
      g.soundscape.silence = 1;
      g.soundscape.fear = Math.max(g.soundscape.fear, 0.6);
      g.rig.shake = Math.max(g.rig.shake, 0.3);
      this.after(2.6, () => {
        if (!g.player.lampOn) g.ui.hint(g.ui.s.hintLight, 6);
      });
      this.after(40, () => (g.soundscape.silence = 0.6));
    }
    if (F.blackout && !F.voice) {
      const vc = this.f('event_voice');
      if (vc && near(g, vc.pos, vc.radius || 2)) {
        F.voice = true;
        this.voiceSrc = vc.source;
        this.after(1.2, () => g.audio.play3D('voice_hello', vc.source[0], 1.6, vc.source[1], { gain: 1.0, ref: 2 }));
        this.after(8.5, () => {
          if (!this.voiceApproached) g.audio.play3D('voice_help', vc.source[0], 1.6, vc.source[1], { gain: 0.8, ref: 2 });
        });
        g.soundscape.fear = Math.max(g.soundscape.fear, 0.7);
      }
    }
    if (this.voiceSrc && !this.voiceApproached && near(g, this.voiceSrc, 3.5)) {
      // nobody there: a whisper right next to you, then something heavy falls far away
      this.voiceApproached = true;
      g.audio.play3D('voice_whisper', p.x + Math.sin(p.yaw) * 1.2, 1.7, p.z + Math.cos(p.yaw) * 1.2, { gain: 0.7, ref: 1 });
      this.after(2.5, () => g.audio.play3D('distant_bang', p.x + 20, 1, p.z - 14, { gain: 1, ref: 3, muffle: 1 }));
      g.rig.shake = Math.max(g.rig.shake, 0.4);
    }

    const fs = this.f('event_footsteps');
    if (F.blackout && !F.footsteps && fs && near(g, fs.pos, fs.radius || 2)) {
      F.footsteps = true;
      this.setCheckpoint('dark');
      const [sx, sz] = fs.source;
      const S = g.level.size;
      const dx = wrapDelta(sx, p.x, S), dz = wrapDelta(sz, p.z, S);
      for (let i = 0; i < 6; i++) {
        const k = i / 9;
        this.after(1.0 + i * 0.62 + (i === 3 ? 0.4 : 0), () =>
          g.audio.play3D('entity_step', sx + dx * k, 0.2, sz + dz * k, { gain: 0.8, ref: 2.5 })
        );
      }
      this.after(6.0, () => g.audio.play3D('entity_rattle', sx + dx * 0.55, 2.4, sz + dz * 0.55, { gain: 0.9 }));
      this.after(4.5, () => (g.soundscape.fear = Math.max(g.soundscape.fear, 0.9)));
    }

    // chase
    if (this.rattleT > 0) this.rattleT -= dt;
    const ch = this.f('event_chase');
    if (this.chaseHold > 0) this.chaseHold -= dt;
    if (F.footsteps && !F.chase && ch && near(g, ch.pos, ch.radius || 2) && !(this.chaseHold > 0)) {
      this.startChase();
    }
    if (this.chase) this._chase(dt);

    // exit sign flicker when close (draws the eye)
    if (g.props.exitSign) {
      const ex = this.f('exit_door').pos;
      const d = Math.hypot(wrapDelta(p.x, ex[0], g.level.size), wrapDelta(p.z, ex[1], g.level.size));
      const fl = d < 25 && Math.random() < 0.02 ? 0.3 : 1;
      g.props.exitSign.emit.setRGB(3.2 * fl, 0.25 * fl, 0.1 * fl);
    }
  }

  flickerAround(x, z, r, dur) {
    const L = this.g.level.lights;
    const S = this.g.level.size;
    for (const f of L.fixtures) {
      if (f.target <= 0 || !f.present) continue;
      const d = Math.hypot(wrapDelta(x, f.x, S), wrapDelta(z, f.z, S));
      if (d < r) {
        const wasFl = f.fl;
        f.fl = true;
        f.flMode = 1;
        f.flT = dur * (0.5 + Math.random() * 0.5);
        this.after(dur + 0.5, () => {
          f.fl = wasFl;
          f.flMode = 0;
        });
      }
    }
  }

  _sighting(dt) {
    const g = this.g, s = this.sight, e = g.entity;
    s.t += dt;
    if (e.state === 'hidden') {
      this.sight = null;
      return;
    }
    const onScreen = g.isOnScreen(e.x, 2.0, e.z) && e.seen;
    if (onScreen && !s.seen) {
      s.seen = true;
      s.seenT = s.t;
      g.audio.play('stinger', { gain: 0.55, variant: 0 });
      g.soundscape.fear = 1;
      g.rig.shake = Math.max(g.rig.shake, 0.35);
    }
    const close = e.distToPlayer < 7.5;
    if (!s.walked && ((s.seen && s.t - s.seenT > 1.7) || s.t > 9 || close)) {
      s.walked = true;
      e.setState('walkoff');
      const tgt = s.exit || [e.x + 10, e.z];
      e.goTo(tgt[0], tgt[1], close);
    }
    // vanish once out of sight after walking off
    if (s.walked && !e.seen) {
      s.hiddenT = (s.hiddenT || 0) + dt;
      if (s.hiddenT > 0.8) {
        e.despawn();
        this.sight = null;
      }
    } else if (s.walked) s.hiddenT = 0;
    if (s.walked && s.t > 25) {
      e.despawn();
      this.sight = null;
    }
  }

  startChase() {
    const g = this.g;
    const ch = this.f('event_chase');
    this.flags.chase = true;
    this.setCheckpoint('chase');
    this.checkpoint.flags.chase = false;
    const [ex, ez] = ch.entity;
    const p = g.player;
    g.entity.spawn(ex, ez, 0, 'hunt');
    g.entity.goTo(p.x, p.z, false);
    this.chase = { t: 0, screamed: false };
    g.soundscape.silence = 0.3;
  }

  _chase(dt) {
    const g = this.g, c = this.chase, e = g.entity, p = g.player;
    c.t += dt;
    // squeezed through the crack: it cannot follow, but it will try
    const gap = this.f('escape_gap');
    if (gap && !c.through) {
      const hc = g.level.layout.hc * g.level.layout.px;
      if (near(g, [(gap.after[0] + 0.5) * hc, (gap.after[1] + 0.5) * hc], 0.75)) {
        c.through = true;
        c.lost = true;
        this.flags.escaped = true;
        if (e.state !== 'hidden' && e.state !== 'walkoff') e.reachThrough((gap.before[0] + 0.5) * hc, (gap.before[1] + 0.5) * hc);
      }
    }
    const ctx = {
      allowChase: true,
      gentle: this.captures >= 3 ? 0.8 : this.captures >= 2 ? 0.88 : 0,
      maxChase: 50,
      onReach: () => {
        g.cam.glitchTarget = 0.5;
        this.after(0.6, () => (g.cam.glitchTarget = 0));
        g.rig.shake = Math.max(g.rig.shake, 0.7);
        g.soundscape.fear = 1;
      },
      onChase: () => {
        c.screamed = true;
        g.cam.glitchTarget = 0.35;
        this.after(0.5, () => (g.cam.glitchTarget = 0));
        g.audio.duck(0.6, 0.8);
        g.soundscape.fear = 1;
        g.rig.shake = Math.max(g.rig.shake, 0.6);
        g.ui.hint('', 0);
      },
      onLost: () => {
        c.lost = true;
        this.flags.escaped = true;
        g.soundscape.fear = 0.7;
      },
      noReacquire: false,
    };
    this.entityCtx = ctx;
    if (e.state === 'hunt') {
      if (c.t > 0.9 || (e.seen && e.distToPlayer < 20)) e.startChase(ctx);
      else {
        e.pathT = (e.pathT || 0) - dt;
        if (e.pathT <= 0) {
          e.pathT = 0.5;
          e.goTo(p.x, p.z, false);
        }
      }
    }
    if (c.lost && e.state === 'hidden') this.chase = null;
  }

  /** called by the entity when it reaches the player */
  capture() {
    const g = this.g;
    if (this.seq && (this.seq.name === 'capture' || this.seq.name === 'knock')) return;
    // v2: the first time in an area it knocks you down and leaves; you lose nothing
    if (this.knockdown && !this.knocked) return this._knockStart();
    g.reader.drop(); // the page falls back where it was
    this.captures++;
    g.player.frozen = true;
    g.player.lookLocked = true;
    g.audio.play('entity_scream_near', { gain: 1.2 });
    g.audio.duck(0.4, 1.2);
    g.cam.glitchTarget = 0.8;
    g.rig.shake = 1;
    g.entity.play('lunge', 0.08, true);
    this.seq = { name: 'capture', t: 0, block: true };
  }

  _capture(dt) {
    const g = this.g, s = this.seq, rig = g.rig, p = g.player, e = g.entity;
    s.t += dt;
    const t = s.t;
    // turn toward it
    const S = g.level.size;
    const ty = Math.atan2(-wrapDelta(p.x, e.x, S), -wrapDelta(p.z, e.z, S));
    p.yaw += (((ty - p.yaw + Math.PI) % (Math.PI * 2)) - Math.PI) * Math.min(1, dt * 8) * (t < 0.6 ? 1 : 0);
    p.pitch += (0.32 - p.pitch) * Math.min(1, dt * 6) * (t < 0.6 ? 1 : 0);
    if (t > 0.7 && !s.rew) {
      const k = smoothstep(0.7, 1.05, t);
      rig.extraY = -1.4 * k;
      rig.extraRoll = 1.2 * k;
      rig.extraPitch = 0.4 * k;
      if (!s.drop) {
        s.drop = 1;
        g.audio.play('thud_body', { gain: 1 });
        g.cam.glitchTarget = 1;
      }
    }
    if (t > 1.5 && !s.cut) {
      s.cut = 1;
      g.cam.mCamera.uniforms.uFade.value = 1;
      g.audio.stopAll(0.05);
      g.soundscape.started = false;
      g.soundscape.humSlots = [];
    }
    if (t > 2.0 && !s.rew) {
      s.rew = 1;
      // rewind: jump to the checkpoint while the picture is rewinding
      g.ui.osd('tl', '◀◀ ' + g.ui.s.rewOsd, 0);
      g.audio.play('tape_rewind', { gain: 0.8, bus: 'ui', pitchVar: 0 });
      this.restoreCheckpoint();
      g.cam.mVHS.uniforms.uRewind.value = 1;
      g.cam.glitchTarget = 0.6;
      g.cam.mCamera.uniforms.uFade.value = 0.35;
    }
    if (t > 2.0 && t < 4.4) {
      // picture runs backwards: jitter the camera a bit
      rig.shake = 0.3;
    }
    if (t > 4.4 && !s.play) {
      s.play = 1;
      g.cam.mVHS.uniforms.uRewind.value = 0;
      g.cam.glitchTarget = 0;
      g.cam.mCamera.uniforms.uFade.value = 0;
      g.ui.osd('tl', '▶ ' + g.ui.s.playOsd, 2500);
      g.audio.play('cam_button', { gain: 0.6, bus: 'ui' });
      g.soundscape.start();
      rig.extraY = rig.extraRoll = rig.extraPitch = 0;
      rig.shake = 0;
      p.frozen = false;
      p.lookLocked = false;
      this.seq = null;
    }
  }

  // ---------------------------------------------------------------- knocked down
  _knockStart() {
    const g = this.g, p = g.player, e = g.entity;
    this.knocked = true;
    this.captures++;
    g.reader.drop();
    p.frozen = true;
    p.lookLocked = true;
    g.audio.play('entity_scream_near', { gain: 1.2 });
    g.audio.duck(0.4, 1.2);
    g.rig.shake = 1;
    e.play('lunge', 0.08, true);
    this.chase = null;
    this.entityCtx = { allowChase: false };
    this.seq = { name: 'knock', t: 0, block: true };
  }

  _knock(dt) {
    const g = this.g, s = this.seq, rig = g.rig, p = g.player, e = g.entity;
    const S = g.level.size;
    s.t += dt;
    const t = s.t;
    if (t < 0.6) {
      const ty = Math.atan2(-wrapDelta(p.x, e.x, S), -wrapDelta(p.z, e.z, S));
      p.yaw += (((ty - p.yaw + Math.PI) % (Math.PI * 2)) - Math.PI) * Math.min(1, dt * 8);
      p.pitch += (0.3 - p.pitch) * Math.min(1, dt * 6);
    }
    // thrown down: the camera ends up on its side on the floor
    if (t > 0.65) {
      const k = smoothstep(0.65, 1.0, t);
      rig.extraY = -1.46 * k;
      rig.extraRoll = 1.5 * k;
      rig.extraPitch = 0.05 * k;
      p.pitch += (-0.02 - p.pitch) * Math.min(1, dt * 5);
      if (!s.drop) {
        s.drop = 1;
        g.audio.play('thud_body', { gain: 1 });
        g.cam.glitchTarget = 1;
        g.rig.shake = 0.6;
      }
    }
    // it looks down at you, then walks off; the camera films its legs going
    if (t > 1.15 && !s.off) {
      s.off = 1;
      g.cam.glitchTarget = 0.12;
      g.rig.shake = 0;
      const dx = wrapDelta(p.x, e.x, S), dz = wrapDelta(p.z, e.z, S);
      const d = Math.hypot(dx, dz) || 1;
      const [tx, tz] = g.level.grid.nearestFree(e.x + (dx / d) * 16, e.z + (dz / d) * 16, 0.36, true, 4);
      e.setState('walkoff');
      e.goTo(tx, tz, false);
    }
    if (t > 4.9 && !s.dark) {
      s.dark = 1;
      g.cam.mCamera.uniforms.uFade.value = 1;
      g.cam.trackingTarget = 0.85;
      g.audio.stopAll(1.2);
      g.soundscape.started = false;
      g.soundscape.humSlots = [];
      e.despawn();
    }
    // out for a while; then the picture comes back and you get up
    if (t > 9.8 && !s.wake) {
      s.wake = 1;
      g.cam.trackingTarget = 0;
      g.cam.glitchTarget = 0.35;
      g.cam.mCamera.uniforms.uFade.value = 0.5;
      g.soundscape.start();
      p.spawn(...g.level.grid.nearestFree(p.x, p.z, 0.3, false, 2), p.yaw + Math.PI);
      p.yaw -= Math.PI;
      if (this.director) {
        this.director.damaged = true;
        this.director.hold = 120;
        this.director._enter('aftermath');
        this.director.len = 130;
      }
      this.holdT = 120;
    }
    if (s.wake) {
      const k = smoothstep(9.8, 11.6, t);
      rig.extraY = -1.46 * (1 - k);
      rig.extraRoll = 1.5 * (1 - k) * (1 - k);
      g.cam.mCamera.uniforms.uFade.value = 0.5 * (1 - k);
      if (t > 10.6) g.cam.glitchTarget = 0;
    }
    if (t > 11.7) {
      rig.extraY = rig.extraRoll = rig.extraPitch = 0;
      g.cam.mCamera.uniforms.uFade.value = 0;
      p.frozen = false;
      p.lookLocked = false;
      this.entityCtx = {};
      this.seq = null;
      if (this.afterKnock) this.afterKnock();
    }
  }

  restoreCheckpoint() {
    const g = this.g;
    const cp = this.checkpoint;
    g.entity.despawn();
    this.chase = null;
    this.sight = null;
    this.timers.length = 0;
    this.flags = { ...cp.flags };
    g.player.spawn(cp.pos[0], cp.pos[1], cp.yaw + Math.PI);
    g.player.crouching = false;
    g.player.crouch = 0;
    g.rig.snap(g.player);
    g.rig.extraY = g.rig.extraRoll = g.rig.extraPitch = 0;
    // the hum belongs to the lights: silent only if the mark is after the
    // blackout (and it creeps back later, as it did the first time)
    const bo = this.flags.blackout && this.ownsBlackout;
    g.soundscape.silence = bo ? 1 : 0;
    if (bo) this.after(40, () => (g.soundscape.silence = Math.min(g.soundscape.silence, 0.6)));
    if (cp.id === 'chase') {
      // a breath before it comes again (wherever you are by then); after two
      // failures, point the way
      this.chaseHold = 99;
      this.after(2.2, () => {
        this.chaseHold = 0;
        if (!this.flags.chase && !this.flags.escaped) this.startChase();
      });
      if (this.captures >= 2) this.after(1.0, () => g.ui.hint(g.ui.s.hintChase, 6));
    }
    g.player.stamina = 1;
    g.cam.resetExposure = true;
    // lights: keep the blackout if it happened before this checkpoint
    const L = g.level.lights;
    if (this.blackoutList && !this.flags.blackout) {
      L.restore(this.blackoutList, 100, g.player.x, g.player.z);
      this.blackoutList = null;
    } else if (this.blackoutList) {
      for (const f of this.blackoutList) {
        f.target = 0;
        f.delay = 0;
        f.dying = 0;
        f.s = 0;
        f.fl = false;
      }
      L.recomputeAll();
      L.writeFixtures();
    }
  }

  interact(it) {
    const g = this.g;
    if (it.id === 'camp_note' || it.id === 'cut_note') {
      g.audio.play('paper_pickup', { gain: 0.8 });
      g.openNote(it.id === 'camp_note' ? 'camp_note' : 'cut_note', () => {
        if (it.id === 'camp_note' && !this.flags.noteRead) {
          this.flags.noteRead = true;
          this.flags.campFound = true;
          this.setCheckpoint('camp');
          this.after(4, () => g.ui.hint(g.ui.s.hintZoom, 5));
        }
      });
    } else if (it.id === 'exit_door') {
      if (!this.flags.blackout) {
        // the door's magnetic lock holds while the power is on (it lets go
        // in the blackout, the way fire-door maglocks fail open)
        if (!(this.rattleT > 0)) {
          g.audio.play('door_locked_rattle', { gain: 0.9 });
          this.rattleT = 1.3;
          it.prompt = 'locked';
          this.flags.doorTried = true;
        }
        return;
      }
      it.prompt = 'open';
      this.exit();
    }
  }

  exit() {
    const g = this.g;
    if (this.seq) return;
    g.player.frozen = true;
    g.audio.play('door_pushbar', { gain: 1 });
    this.after(0.25, () => g.audio.play('door_metal_open', { gain: 1 }));
    if (g.props.door) g.props.door.opening = true;
    this.seq = { name: 'exit', t: 0, block: true };
    if (g.entity.state !== 'hidden' && g.entity.state !== 'walkoff') {
      g.entity.setState('walkoff');
    }
  }

  _exit(dt) {
    const g = this.g, s = this.seq;
    s.t += dt;
    const u = g.cam.mCamera.uniforms;
    // step through the door into darkness
    const d = g.props.door;
    if (d && s.t > 0.6 && s.t < 3) {
      const k = Math.min(1, (s.t - 0.6) / 2.4);
      g.player.x -= d.nx * dt * 0.55 * (1 - k * 0.5);
      g.player.z -= d.nz * dt * 0.55 * (1 - k * 0.5);
    }
    u.uFade.value = clamp((s.t - 1.2) / 1.6, 0, 1);
    if (s.t > 3.0 && !s.stop) {
      s.stop = 1;
      g.audio.stopAll(0.2);
      g.soundscape.started = false;
      g.cam.glitchTarget = 1;
      g.audio.play('static_burst', { gain: 0.6, bus: 'ui' });
    }
    if (s.t > 3.4 && !s.blue) {
      s.blue = 1;
      g.cam.glitchTarget = 0;
      g.cam.mVHS.uniforms.uNoSignal.value = 1;
      g.ui.osd('center', g.ui.s.noSignal, 0);
    }
    if (s.t > 7.0 && !s.card) {
      s.card = 1;
      g.ui.osd('center', '', 1);
      g.cam.mVHS.uniforms.uNoSignal.value = 0;
      g.ending();
    }
  }
}
