// Tape 1, A5 (docs/DESIGN_V2.md §3 A5): the copy, the end of the tape.
//
// Out of the warped room's vent into a duct, on hands and knees, something
// knocking on the outside of it. A room of CLOSING DOWN signs all facing you
// (one of them turns round while you are not looking). Behind a loose sheet
// of drywall the store again, built by something that never saw it lit: the
// TV on its cart plays the store's advert; Marta's radio hisses. When you
// come close it finds her: her voice through the little speaker, words you
// have not heard before. From the dark between the shelves the same voice
// answers with her old ones. The radio dies; the TV goes to snow; the tubes
// still burning go out one after another towards you; footsteps; nothing;
// then it is there. Round the shelving, a phone ringing behind the back wall,
// the staff door locked, a crack beside it. A fire door; a stairwell going
// down; at the bottom the door is bricked up from the inside. The camera
// gives out. A room somewhere else: a TV plays the end of the tape.
import * as THREE from 'three';
import { Chapter1 } from './chapter1.js';
import { clamp, smoothstep } from '../core/util.js';
import { Director } from './director.js';
import { Beacons } from '../audio/beacons.js';

const inRect = (x, z, r) => x >= r[0] && x <= r[2] && z >= r[1] && z <= r[3];
const rand = (a, b) => a + Math.random() * (b - a);
const MV = 'voice/';

export class CopyChapter extends Chapter1 {
  constructor(game) {
    super(game);
    this.ownsBlackout = false;
    this.knockdown = true;
    this.popT = rand(3, 6);
  }

  // ---------------------------------------------------------------- arrival
  /** out of the pits' vent: the zone was swapped while the picture was gone */
  enter(connId, prev) {
    const g = this.g;
    this.captures = prev ? prev.captures : 0;
    this.flags = { ...(prev ? prev.flags : {}), copy: true };
    this._wire();
    const a = this.f('arrive');
    if (a) {
      g.player.spawn(a.pos[0], a.pos[1], a.yaw);
      g.player.low = 1;
      g.rig.snap(g.player);
    }
    // (the vent sequence left the camera low)
    g.rig.extraY = g.rig.extraRoll = g.rig.extraPitch = 0;
    this.setCheckpoint('copy');
    g.player.frozen = false;
    g.player.lookLocked = false;
    g.soundscape.start();
    this.beacons.start();
    this.seq = { name: 'arrive', t: 0, block: false };
  }

  /** straight into this zone (?zone=copy) */
  start() {
    const g = this.g;
    this.flags = { copy: true };
    this._wire();
    const a = this.f('arrive');
    g.player.spawn(a.pos[0], a.pos[1], a.yaw);
    g.player.low = 1;
    g.rig.snap(g.player);
    this.setCheckpoint('copy');
    g.soundscape.start();
    this.beacons.start();
  }

  _wire() {
    const g = this.g;
    if (this.director) this.director.dispose();
    // the duct, the sign room and the back are quiet; the store copy is its
    this.director = new Director(this, {
      calm: [50, 120],
      firstCalm: 60,
      unease: [40, 90],
      safe: (w) => w !== 'copy' || !!this.flags.radio,
      keep: ['copy', 'tv', 'stair', 'stair_low', 'emergency', 'ep_tv', 'ep_lamp'],
    });
    this.districts = g.level.layout.features.filter((f) => f.type === 'district');
    this.knockF = this.f('duct_knock');
    this.panelF = this.f('panel');
    this.radioF = this.f('radio');
    this.tvF = this.f('tv');
    this.crackF = this.f('crack');
    this.endF = this.f('stair_end');
    this.lineF = this.f('light_line');
    this.ringF = this.f('ring');
    if (this.beacons) this.beacons.stop(0);
    this.beacons = new Beacons(g);
    // the store's advert, heard through the wall and then across the floor
    if (this.tvF && g.audio.has('advert_music')) {
      this.tvB = this.beacons.add({ id: 'tv', clip: 'advert_music', pos: [this.tvF.pos[0], 0.95, this.tvF.pos[1]], gain: 0.55, ref: 2.5, range: 46 });
    }
    // Marta's radio, hissing
    if (this.radioF && g.audio.has('radio_static')) {
      this.radioB = this.beacons.add({ id: 'radio', clip: 'radio_static', pos: [this.radioF.pos[0], 0.9, this.radioF.pos[1]], gain: 0.22, ref: 1.2, range: 12 });
    }
    // the wall phone behind the back wall (rings once it comes)
    const wp = this.f('wall_phone');
    if (wp && g.audio.has('phone_ring')) {
      this.phoneB = this.beacons.add({ id: 'phone', clip: 'phone_ring', pos: wp.pos.slice(), gain: 0.85, ref: 2.0, range: 40, on: false });
    }
    if (this.flags.tvDead && this.tvB) this.tvB.on = false;
    if (this.flags.radio && this.radioB) this.radioB.on = false;
    this.afterKnock = () => {
      this.beacons.stop(0);
      this.beacons.start();
      // knocked down in the store: it goes off into the dark, then it comes again
      if (this.flags.hunted && !this.flags.crack) this.after(rand(9, 13), () => this._hunt());
    };
    g.entity.despawn();
    this.entityCtx = this._ctx(false);
  }

  dispose() {
    if (this.beacons) this.beacons.stop(0.3);
    if (this.director) this.director.dispose();
    const g = this.g;
    g.rig.override = null;
    if (this.endRT) this.endRT.dispose();
  }

  setCheckpoint(id) {
    super.setCheckpoint(id);
    if (this.checkpoint && this.checkpoint.id === id) this.checkpoint.yaw -= Math.PI;
  }

  _ctx(allowChase) {
    const g = this.g;
    return {
      allowChase,
      huntSpeed: 2.3,
      gentle: this.captures >= 3 ? 0.8 : this.captures >= 2 ? 0.88 : 0,
      maxChase: 90,
      onChase: () => {
        g.soundscape.fear = 1;
        g.rig.shake = Math.max(g.rig.shake, 0.4);
        this.flags.seenChase = true;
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
    if (w === 'signs' && !F.signs) {
      F.signs = true;
      this.setCheckpoint('signs');
    }
    if (w === 'copy' && !F.store) {
      F.store = true;
      this.setCheckpoint('store');
    }
    this._duct(dt);
    this._turnSign(dt);
    this._radio(dt);
    if (this.chase) {
      this.chase.t += dt;
      if (g.entity.state === 'hidden') this.chase = null;
    }
    // through the crack: it cannot follow
    if (!F.crack && w === 'back') this._crack();
    if (w === 'stair' && !F.stair) {
      F.stair = true;
      this.setCheckpoint('stair');
      if (this.phoneB) this.phoneB.on = false;
    }
    if (this.endF && !F.end && !this.seq && inRect(p.x, p.z, this.endF.rect) && Math.abs(p.y - this.endF.y) < 0.5) this._endStart();
  }

  /** the picture comes back: you are in a duct */
  _arrive(dt) {
    const g = this.g, s = this.seq;
    s.t += dt;
    g.cam.mCamera.uniforms.uFade.value = 1 - smoothstep(0.3, 1.8, s.t);
    if (s.t > 0.4 && !s.a) {
      s.a = 1;
      g.cam.glitchTarget = 0;
      g.cam.trackingTarget = 0;
    }
    if (s.t > 1.9) {
      g.cam.mCamera.uniforms.uFade.value = 0;
      this.seq = null;
    }
  }

  // ---------------------------------------------------------------- the duct
  /** the steel ticks and pops as you crawl; halfway, two knocks on the outside */
  _duct(dt) {
    const g = this.g, p = g.player, F = this.flags;
    if (this.where !== 'duct') return;
    this.popT -= dt;
    if (this.popT <= 0) {
      this.popT = rand(4, 9);
      const a = p.yaw + rand(-1.2, 1.2) + (Math.random() < 0.4 ? Math.PI : 0);
      const d = rand(1.2, 4);
      g.audio.play3D('duct_pop', p.x - Math.sin(a) * d, 0.3, p.z - Math.cos(a) * d, { gain: 0.55, ref: 1.5 });
    }
    const kf = this.knockF;
    if (kf && !F.ductKnock && inRect(p.x, p.z, kf.trigger)) {
      F.ductKnock = true;
      const [x, y, z] = kf.pos;
      g.audio.play3D('wall_knock', x, y, z, { gain: 1.0, ref: 1.5, variant: 0 });
      this.after(0.75, () => g.audio.play3D('wall_knock', x, y, z - 0.6, { gain: 0.9, ref: 1.5, variant: 1 }));
      this.after(0.4, () => (g.soundscape.fear = Math.max(g.soundscape.fear, 0.55)));
    }
  }

  _grille(it) {
    const g = this.g, gr = g.props.grille;
    if (!gr || gr.t >= 0) return;
    gr.t = 0;
    it.disabled = true;
    const [x, z] = gr.f.pos;
    g.audio.play3D('door_metal_close', x + 0.3, 0.2, z, { gain: 0.55, ref: 1.5, rate: 1.3 });
    this.after(0.55, () => g.audio.play3D('bucket_kick', x + 0.5, 0.05, z, { gain: 0.6, ref: 2 }));
    const r = gr.f.rect;
    const lv = g.level;
    lv.grid.setBlocked(r[0], r[1], r[2], r[3], false);
    if (lv.nav && lv.nav.refresh) lv.nav.refresh(r[0], r[1], r[2], r[3]);
    this.flags.grille = true;
  }

  // ---------------------------------------------------------------- the sign room
  /** the board in the aisle that faces the wrong way turns to face you
   *  again once you have passed it and it is out of sight */
  _turnSign(dt) {
    const g = this.g, p = g.player, F = this.flags;
    if (F.signTurned || this.where !== 'signs') return;
    if (!this.aisleSign) {
      this.aisleSign = g.props.items.find((x) => x.zoneProp && x.zoneProp.model === 'sign_closing' && Math.abs(x.x - 21.0) < 0.2) || null;
      if (!this.aisleSign) {
        F.signTurned = true;
        return;
      }
    }
    const s = this.aisleSign;
    if (p.x < s.x + 2.2) return;
    if (g.isOnScreen(s.x, 0.7, s.z)) return;
    F.signTurned = true;
    s.obj.rotation.y = Math.atan2(p.x - s.x, p.z - s.z);
    g.audio.play3D('chair_scrape', s.x, 0.1, s.z, { gain: 0.35, ref: 2, rate: 1.4 });
  }

  _panel(it) {
    const g = this.g, pn = g.props.panel;
    if (!pn || pn.t >= 0) return;
    pn.t = 0;
    it.disabled = true;
    const f = pn.f;
    g.audio.play3D('creak', f.x + 0.3, 1.2, f.pos[1], { gain: 0.6, ref: 2 });
    this.after(0.75, () => g.audio.play3D('thud_far', f.x + 1.6, 0.1, f.pos[1], { gain: 0.9, ref: 3 }));
    const r = f.rect;
    const lv = g.level;
    this.after(0.5, () => {
      lv.grid.setBlocked(r[0], r[1], r[2], r[3], false);
      if (lv.nav && lv.nav.refresh) lv.nav.refresh(r[0], r[1], r[2], r[3]);
      for (const b of this.beacons.list) b.dirty = undefined;
    });
    this.flags.panel = true;
  }

  // ---------------------------------------------------------------- the radio
  /** come close and it finds her: her own voice through the little speaker,
   *  then the same voice from the dark between the shelves, then it comes */
  _radio(dt) {
    const g = this.g, p = g.player, F = this.flags, rf = this.radioF;
    if (!rf || F.radio) return;
    if (!this.radioArmed) {
      const d = Math.hypot(p.x - rf.pos[0], p.z - rf.pos[1]);
      if (this.where !== 'copy' || d > 2.8 || !g.level.grid.los(p.x, p.z, rf.pos[0], rf.pos[1])) return;
    }
    this._radioStart();
  }

  _radioStart() {
    const g = this.g, F = this.flags, rf = this.radioF;
    if (F.radio) return;
    F.radio = true;
    this.markHere('radio');
    const ri = g.props.interactables.find((i) => i.id === 'radio');
    if (ri) ri.disabled = true;
    const [x, z] = rf.pos, y = 0.9;
    const R = { radio: true, ref: 1.6 };
    g.audio.play3D('radio_tune', x, y, z, { ...R, gain: 0.8 });
    if (this.radioB) this.radioB.gain = 0.12;
    // her (the radio)
    const say = (t, id, file, gain = 1.0) => this.after(t, () => g.audio.play3D(id, x, y, z, { ...R, gain, file: MV + file }));
    say(2.2, 'marta_line', 'marta_line_18');
    say(4.3, 'marta_call', 'marta_call_18');
    say(6.5, 'marta_call', 'marta_call_16');
    say(8.4, 'marta_line', 'marta_line_20');
    this.after(10.4, () => {
      g.audio.play3D('static_burst', x, y, z, { gain: 0.5, ref: 1.5 });
      if (g.props.radio) g.props.radio.on = 0;
      if (this.radioB) this.radioB.on = false;
    });
    // it, from the dark among the shelves, in her voice
    const ring = this.ringF;
    const far = (t, id, file, dx) => this.after(t, () => {
      const q = this._darkSpot(ring ? (ring.rect[0] + ring.rect[2]) / 2 + dx : x + dx, ring ? ring.rect[1] - 0.8 : z + 8);
      g.audio.play3D(id, q[0], 1.6, q[1], { gain: 1.0, ref: 3, file: MV + file });
      g.soundscape.fear = Math.max(g.soundscape.fear, 0.65);
    });
    far(12.2, 'marta_call', 'marta_call_25', -3.5);
    far(14.9, 'marta_line', 'marta_line_1', 4.0);
    // the TV to snow; the line of tubes goes out towards you
    this.after(17.0, () => this._tvDies());
    this.after(18.2, () => this._lineOut());
    // footsteps in the dark, coming; then nothing
    for (let k = 0; k < 5; k++) {
      this.after(23.5 + k * 0.62, () => {
        const ph = this.g.player;
        const q = this._darkSpot(ph.x + (ring ? 0 : 6), (ring ? ring.out[3] : ph.z + 10) - k * 1.1);
        g.audio.entityStep(q[0], q[1], false);
      });
    }
    this.after(30.0, () => this._hunt(true));
  }

  /** a point near (x, z) the tall one could stand on */
  _darkSpot(x, z) {
    return this.g.level.grid.nearestFree(x, z, 0.45, true, 3);
  }

  _tvDies() {
    const g = this.g, F = this.flags;
    F.tvDead = true;
    if (this.tvB) this.tvB.on = false;
    const tv = g.props.tvCopy;
    if (tv) {
      g.audio.play3D('crt_whine', tv.x, 0.9, tv.z, { gain: 0.5, ref: 2 });
      this.after(0.3, () => g.audio.play3D('static_burst', tv.x, 0.9, tv.z, { gain: 0.45, ref: 2 }));
      this.after(0.9, () => {
        tv.on = 0;
        if (tv.f) g.level.lights.setFixture(tv.f, 0, 0, 0.2);
      });
    }
  }

  /** the tubes that still burn along the cross aisle go out one after
   *  another, the far end first, towards you; the hum goes with them */
  _lineOut() {
    const g = this.g, L = g.level.lights, p = g.player;
    const cells = new Set((this.lineF ? this.lineF.cells : []).map((c) => c[0] + ',' + c[1]));
    const list = L.fixtures.filter((f) => cells.has(f.cx + ',' + f.cy) && f.target > 0);
    list.sort((a, b) => Math.hypot(b.x - p.x, b.z - p.z) - Math.hypot(a.x - p.x, a.z - p.z));
    list.forEach((f, i) => {
      this.after(i * 0.55, () => {
        L.setFixture(f, 0, 0, 0.25 + Math.random() * 0.2);
        g.audio.play3D('power_down', f.x, 2.8, f.z, { gain: 0.45, ref: 2, rate: 1.1 + Math.random() * 0.2 });
      });
    });
    // and the far one by the storefront
    const lone = L.fixtures.find((f) => f.circuit === 'copy' && f.target > 0 && !cells.has(f.cx + ',' + f.cy));
    if (lone) this.after(list.length * 0.55 + 0.4, () => L.setFixture(lone, 0, 0, 0.3));
    this.after(list.length * 0.55 + 0.6, () => {
      g.soundscape.duck = 1;
      g.soundscape.fear = Math.max(g.soundscape.fear, 0.8);
    });
  }

  /** it comes: out of the dark on the far side, looking for you; the phone
   *  behind the back wall starts ringing */
  _hunt(first) {
    const g = this.g, F = this.flags, e = g.entity, p = g.player;
    if (F.crack || (this.seq && this.seq.block) || e.state !== 'hidden') return;
    F.hunted = true;
    // 10-16 m off where you are not looking (behind you, or round
    // something), and never nearer the crack than you are: it must not stand
    // between you and the way out. It walks to where you are; when it sees
    // you it screams, and you run the right way, away from it.
    const cf = this.crackF, grid = g.level.grid;
    const cx = cf ? cf.pos[0] : p.x, cz = cf ? cf.pos[1] : p.z;
    const pc = Math.hypot(p.x - cx, p.z - cz);
    const fx = -Math.sin(p.yaw), fz = -Math.cos(p.yaw);
    let best = null, bd = -1e9;
    for (let k = 0; k < 60; k++) {
      const a = (k / 60) * Math.PI * 2 + (k % 3) * 0.05;
      const r = 10 + (k % 4) * 2;
      const q = grid.nearestFree(p.x + Math.cos(a) * r, p.z + Math.sin(a) * r, 0.45, true, 1.5);
      if (!inRect(q[0], q[1], [31.4, 1.4, 56.2, 34.6])) continue;
      const dx = q[0] - p.x, dz = q[1] - p.z, d = Math.hypot(dx, dz);
      if (d < 9) continue;
      const toCrack = Math.hypot(q[0] - cx, q[1] - cz);
      const onScreen = (dx * fx + dz * fz) / d > Math.cos(1.05);
      const los = grid.los(p.x, p.z, q[0], q[1]);
      let sc = toCrack * 0.5 - Math.abs(d - 13) * 0.6;
      sc += los ? (onScreen ? -40 : -4) : 6;
      if (toCrack < pc + 1) sc -= 40;
      if (sc > bd) {
        bd = sc;
        best = q;
      }
    }
    if (!best) best = grid.nearestFree(p.x, p.z - 12, 0.45, true, 4);
    e.spawn(best[0], best[1], Math.atan2(p.x - best[0], p.z - best[1]), 'hunt');
    e.goTo(p.x, p.z, true);
    this.entityCtx = this._ctx(true);
    this.chase = { t: 0 };
    if (this.phoneB && !F.exitDoor) this.phoneB.on = true;
    if (first) g.soundscape.duck = 0.6;
  }

  /** through the crack: its arm after you, then it gives up */
  _crack() {
    const g = this.g, F = this.flags, e = g.entity, cf = this.crackF;
    F.crack = true;
    this.setCheckpoint('back');
    this.chase = null;
    if (e.state !== 'hidden' && cf) {
      e.reachThrough(cf.pos[0], cf.pos[1] - 0.6);
      this.after(4.5, () => {
        if (g.entity.state !== 'hidden') g.entity.setState('walkoff');
      });
    }
    g.soundscape.duck = 0.3;
  }

  // ---------------------------------------------------------------- the phone, the door
  _phone(it) {
    const g = this.g, F = this.flags;
    if (F.phoneAnswered) return;
    F.phoneAnswered = true;
    it.disabled = true;
    if (this.phoneB) this.phoneB.on = false;
    const wp = this.f('wall_phone');
    const [x, y, z] = wp ? wp.pos : [g.player.x, 1.4, g.player.z];
    g.audio.play3D('phone_pickup', x, y, z, { gain: 0.8, ref: 1.5 });
    // nobody; breathing; her voice, very small, saying what it has said before
    this.after(1.6, () => g.audio.play3D('marta_breath', x, y, z, { radio: true, gain: 0.5, ref: 0.6, file: MV + 'marta_breath_4' }));
    this.after(4.2, () => g.audio.play3D('marta_call', x, y, z, { radio: true, gain: 0.55, ref: 0.6, file: MV + 'marta_call_8' }));
    this.after(6.0, () => g.audio.play3D('voice_whisper', x, y, z, { radio: true, gain: 0.4, ref: 0.6 }));
  }

  _door(it) {
    const g = this.g;
    const D = g.props.doors;
    const d = D && D.get(it.door);
    if (!d) return;
    if (d.locked) {
      if (d.open < 0.05 && !(this.rattleT > 0)) {
        g.audio.play3D('door_locked_rattle', d.x, d.y + 1, d.z, { gain: 0.9, ref: 2 });
        this.rattleT = 1.3;
        this.after(1.3, () => (this.rattleT = 0));
        it.prompt = 'locked';
      }
      return;
    }
    if (d.target === 1) return;
    g.audio.play3D('door_pushbar', d.x, d.y + 1, d.z, { gain: 1, ref: 2 });
    this.after(0.22, () => g.audio.play3D('door_metal_open', d.x, d.y + 1, d.z, { gain: 0.9, ref: 2 }));
    D.open(it.door, 0.8);
    d.closer = true;
    if (it.door === 'exit_copy') {
      this.flags.exitDoor = true;
      if (this.phoneB) this.phoneB.on = false;
    }
  }

  // ---------------------------------------------------------------- the end
  /** at the bottom of the stairs, the bricked door: the camera gives out */
  _endStart() {
    const g = this.g, p = g.player;
    this.flags.end = true;
    this.seq = { name: 'end', t: 0, block: true, yaw0: p.yaw, pitch0: p.pitch };
    p.frozen = true;
    p.lookLocked = true;
    this.chase = null;
    g.entity.despawn();
  }

  _end(dt) {
    const g = this.g, s = this.seq, p = g.player, rig = g.rig;
    s.t += dt;
    const t = s.t;
    const bf = this.f('bricked');
    if (t < 3.5 && bf) {
      // you look at it: bricks in the door frame
      const want = Math.atan2(-(bf.pos[0] - p.x), -(bf.pos[1] - p.z));
      let dy = want - s.yaw0;
      dy = Math.atan2(Math.sin(dy), Math.cos(dy));
      const k = smoothstep(0, 1.6, t);
      p.yaw = s.yaw0 + dy * k;
      p.pitch = s.pitch0 + (-0.08 - s.pitch0) * k;
    }
    if (t > 1.2 && !s.lampOn) {
      s.lampOn = 1;
      if (!p.lampOn && p.battery > 0.01) {
        p.lampOn = true;
        g.audio.play('cam_light_on', { gain: 0.5, bus: 'ui' });
      }
    }
    if (t > 2.6 && !s.frame) {
      // (what the tape last saw, for the TV at the very end)
      s.frame = 1;
      this._grabFrame();
    }
    if (t > 3.0 && !s.bat) {
      s.bat = 1;
      p.battery = Math.min(p.battery, 0.12);
      g.audio.play('cam_button', { gain: 0.35, bus: 'ui' });
    }
    if (t > 5.2 && !s.die) {
      s.die = 1;
      g.audio.play('power_down', { gain: 0.5 });
      for (const f of g.level.lights.fixtures) if (f.circuit === 'stair_low' || f.circuit === 'stair') g.level.lights.setFixture(f, 0, Math.random() * 0.4, 0.3);
      g.cam.trackingTarget = 0.5;
      g.cam.glitchTarget = 0.5;
    }
    if (t > 7.0 && !s.cut) {
      s.cut = 1;
      g.audio.play('static_burst', { gain: 0.6, bus: 'tape' });
      g.cam.glitchTarget = 1;
      g.cam.mCamera.uniforms.uFade.value = 1;
      p.lampOn = false;
      g.audio.stopAll(0.6);
      g.soundscape.started = false;
    }
    if (t > 7.0 && t < 9.5) g.cam.mCamera.uniforms.uFade.value = 1;
    if (t > 9.5 && !s.ep) {
      // somewhere else: a TV in a dim room, the end of the tape on it
      s.ep = 1;
      this._epilogue();
    }
    if (s.ep) {
      const k = smoothstep(9.5, 11.5, t);
      g.cam.mCamera.uniforms.uFade.value = 1 - k;
      if (t > 10.2) {
        g.cam.glitchTarget = 0.06;
        g.cam.trackingTarget = 0;
      }
      if (t > 19.5 && !s.snow) {
        // the tape runs out
        s.snow = 1;
        this._snow();
      }
      if (s.snow) this._snowTick(dt);
      if (t > 25.0) g.cam.mCamera.uniforms.uFade.value = smoothstep(25.0, 27.0, t);
      if (t > 27.2 && !s.done) {
        s.done = 1;
        g.audio.stopAll(0.5);
        g.ending();
      }
    }
  }

  /** render the bricked doorway once, as the camera last saw it, into a small
   *  picture for the TV at the end */
  _grabFrame() {
    const g = this.g, bf = this.f('bricked');
    if (!bf || !g.renderer || !g.renderer.gl) return;
    const W = 192, H = 144;
    this.endRT = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, depthBuffer: true });
    this.endRT.texture.minFilter = this.endRT.texture.magFilter = THREE.LinearFilter;
    const cam = new THREE.PerspectiveCamera(52, W / H, 0.05, 60);
    cam.rotation.order = 'YXZ';
    const [vx, vy, vz] = bf.view;
    cam.position.set(vx, vy, vz);
    cam.rotation.set(-0.06, Math.atan2(-(bf.pos[0] - vx), -(bf.pos[1] - vz)), 0.02);
    cam.updateMatrixWorld();
    const sh = g.mats.shared;
    const keep = { pos: sh.uCamPos.value.clone(), lamp: sh.uLamp.value.z, lp: sh.uLampPos.value.clone(), ld: sh.uLampDir.value.clone() };
    sh.uCamPos.value.copy(cam.position);
    sh.uLamp.value.z = 5.5;
    sh.uLampPos.value.copy(cam.position);
    cam.getWorldDirection(sh.uLampDir.value);
    const r = g.renderer.gl;
    const prev = r.getRenderTarget();
    r.setRenderTarget(this.endRT);
    r.clear();
    r.render(g.scene, cam);
    r.setRenderTarget(prev);
    sh.uCamPos.value.copy(keep.pos);
    sh.uLamp.value.z = keep.lamp;
    sh.uLampPos.value.copy(keep.lp);
    sh.uLampDir.value.copy(keep.ld);
  }

  _epilogue() {
    const g = this.g, ef = this.f('epilogue');
    if (!ef) return;
    const [cx, cy, cz] = ef.cam, [lx, ly, lz] = ef.look;
    const dx = lx - cx, dy = ly - cy, dz = lz - cz;
    g.rig.override = {
      pos: new THREE.Vector3(cx, cy, cz),
      yaw: Math.atan2(-dx, -dz),
      pitch: Math.atan2(dy, Math.hypot(dx, dz)),
      fov: 50,
    };
    const tv = g.props.endTv;
    if (tv) tv.show(this.endRT ? this.endRT.texture : null, 1);
    // the room: the set's hiss, the tape's own hum, nothing else
    g.audio.loop('ep_hiss', 'tape_hiss_loop', { gain: 0.12, bus: 'tape' });
    g.audio.loop('ep_hum', 'hum_loop_a', { gain: 0.04, pos: [lx, 0.9, lz], ref: 1.2 });
  }

  /** the end of the tape on the set: snow */
  _snow() {
    const g = this.g, tv = g.props.endTv;
    const c = document.createElement('canvas');
    c.width = 96;
    c.height = 72;
    this.snowC = c;
    this.snowTex = new THREE.CanvasTexture(c);
    this.snowTex.colorSpace = THREE.SRGBColorSpace;
    this.snowT = 0;
    this._snowTick(1);
    if (tv) tv.show(this.snowTex, 0.9);
    g.audio.play('static_burst', { gain: 0.25 });
    const lp = g.audio.getLoop('ep_hum');
    if (lp) lp.stop(0.4);
    g.audio.loop('ep_snow', 'radio_static', { gain: 0.1, pos: [this.f('epilogue').look[0], 0.9, this.f('epilogue').look[2]], ref: 1.2 });
  }

  _snowTick(dt) {
    this.snowT = (this.snowT || 0) + dt;
    if (this.snowT < 1 / 20 || !this.snowC) return;
    this.snowT = 0;
    const c = this.snowC, x = c.getContext('2d');
    const img = x.createImageData(c.width, c.height);
    for (let i = 0; i < img.data.length; i += 4) {
      const v = Math.random() * 220;
      img.data[i] = img.data[i + 1] = img.data[i + 2] = v;
      img.data[i + 3] = 255;
    }
    x.putImageData(img, 0, 0);
    this.snowTex.needsUpdate = true;
  }

  markHere(id) {
    const p = this.g.player;
    this.checkpoint = { id, pos: [p.x, p.z], yaw: p.yaw - Math.PI, flags: { ...this.flags } };
  }

  // ---------------------------------------------------------------- caught
  restoreCheckpoint() {
    super.restoreCheckpoint();
    const g = this.g, F = this.flags;
    g.rig.override = null;
    this.beacons.stop(0);
    this.beacons.start();
    if (F.hunted && !F.crack) this.after(3.0, () => this._hunt(false));
  }

  // ---------------------------------------------------------------- interaction
  interact(it) {
    const g = this.g;
    if (it.grille) return this._grille(it);
    if (it.panel) return this._panel(it);
    if (it.radio) {
      if (!this.flags.radio) this._radioStart();
      return;
    }
    if (it.id === 'wall_phone') return this._phone(it);
    if (it.door) return this._door(it);
    if (it.note) {
      g.audio.play('paper_pickup', { gain: 0.8 });
      g.openNote(it.note, () => {
        if (it.note === 'marta_last') this.flags.lastNote = true;
      });
    }
  }

  onLost(stage) {
    for (const b of this.beacons.list) b.boost = stage ? 1.5 : 1;
  }
}
