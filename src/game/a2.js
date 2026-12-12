// Tape 1, A2 "the stairwell" (docs/DESIGN_V2.md §3 A2): under Level 0.
// You arrive on the fire stair (the zone was swapped under you on the way
// down, see World). Below: a vestibule, then older, dimmer rooms with someone
// else's arrows scratched into the paper, to the writing room. It is a dead
// end: while you read its walls the tall one comes in behind you, and the
// only way out is the hole in the floor you walked past.
import { Chapter1 } from './chapter1.js';
import { clamp } from '../core/util.js';
import { Director } from './director.js';
import { Beacons } from '../audio/beacons.js';

const inRect = (x, z, r) => x >= r[0] && x <= r[2] && z >= r[1] && z <= r[3];
const rectDist = (x, z, r) => Math.hypot(Math.max(r[0] - x, 0, x - r[2]), Math.max(r[1] - z, 0, z - r[3]));

export class A2Chapter extends Chapter1 {
  constructor(game) {
    super(game);
    this.ownsBlackout = false;
    this.rattleT = 0;
    this.knockdown = true;
  }

  /** the zone was swapped under you on the lobby's stair */
  enter(connId, prev) {
    this.captures = prev ? prev.captures : 0;
    this.flags = { ...(prev ? prev.flags : {}), a2: true };
    this._wire();
    this.setCheckpoint('stair');
  }

  /** checkpoints face the way you came in (restore adds a half turn) */
  setCheckpoint(id) {
    super.setCheckpoint(id);
    if (this.checkpoint && this.checkpoint.id === id) this.checkpoint.yaw -= Math.PI;
  }

  /** straight into this zone (?zone=a2) */
  start() {
    const g = this.g;
    this._wire();
    const cp = this.g.level.layout.features.find((f) => f.type === 'checkpoint' && f.id === 'stair');
    g.player.spawn(cp.pos[0], cp.pos[1], cp.yaw);
    g.rig.snap(g.player);
    g.entity.despawn();
    this.flags = { a2: true };
    this.setCheckpoint('stair');
    g.soundscape.start();
  }

  _wire() {
    const g = this.g;
    if (this.director) this.director.dispose();
    // older, dimmer rooms: it is closer here, things happen sooner
    this.director = new Director(this, {
      calm: [70, 160],
      firstCalm: 60,
      unease: [50, 110],
      safe: (w) => w === 'stair',
    });
    if (g.props.doors) {
      g.props.doors.onLatch = (d) => g.audio.play3D('door_metal_close', d.x, d.y + 1.2, d.z, { gain: 1, ref: 2.5 });
    }
    this.hole = this.f('floor_hole');
    this.wroom = this.f('writing_room');
    // someone's radio on the boxes in the writing room, between stations: you
    // hear it from the stair door and follow it (with the arrows)
    if (this.beacons) this.beacons.stop(0);
    this.beacons = new Beacons(g);
    const rf = this.f('radio');
    if (rf && g.audio.has('camp_radio')) {
      this.radio = this.beacons.add({ id: 'radio', clip: 'camp_radio', pos: [rf.pos[0], (rf.y ?? 0) + 0.1, rf.pos[1]], gain: 0.8, ref: 3, range: 70 });
      // you can switch it off once you are at it (its going off by itself
      // later is only a cue: the timer in the writing room runs either way)
      this.beacons.offer(this.radio, { r: 1.6 });
    }
    this.beacons.start();
    this.afterKnock = () => {
      this.beacons.stop(0);
      this.beacons.start();
    };
    const st = this.f('stair');
    this.stairRect = st ? st.rect : null;
  }

  /** the tape state carried on to the next zone */
  dispose() {
    if (this.beacons) this.beacons.stop(0.3);
    if (this.director) this.director.dispose();
  }

  restoreCheckpoint() {
    super.restoreCheckpoint();
    this.chargeSoon = false;
    if (this.radio) this.radio.on = true;
    if (this.beacons) {
      this.beacons.stop(0);
      this.beacons.start();
    }
  }

  markHere(id) {
    const p = this.g.player;
    this.checkpoint = { id, pos: [p.x, p.z], yaw: p.yaw - Math.PI, flags: { ...this.flags } };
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
      if (this.seq.name === 'capture') this._capture(dt);
      else if (this.seq.name === 'exit') this._exit(dt);
      else if (this.seq.name === 'fall') this._fall(dt);
      else if (this.seq.name === 'knock') this._knock(dt);
      if (this.seq && this.seq.block) return;
    }
    if (this.rattleT > 0) this.rattleT -= dt;
    if (this.beacons) this.beacons.update(dt);
    const F = this.flags;
    const p = g.player;
    this.where = this.stairRect && inRect(p.x, p.z, this.stairRect) ? 'stair' : this.wroom && inRect(p.x, p.z, this.wroom.rect) ? 'writing' : null;
    if (this.director) this.director.update(dt);

    // the writing room: the hum drains away while you read; then it comes in behind you
    if (this.wroom && inRect(p.x, p.z, this.wroom.rect)) {
      if (!F.writing) {
        F.writing = true;
        this.markHere('writing');
        this.writingT = 0;
        // what is under the floor starts loading now
        g.world.prefetch('gallery').catch(() => {});
      }
      this.writingT += dt;
      g.soundscape.silence = Math.max(g.soundscape.silence, clamp((this.writingT - 3) / 8, 0, 0.75));
      // the radio goes off; a breath later, the scream behind you
      if (!F.charge && !this.chargeSoon && this.writingT > 16) {
        this.chargeSoon = true;
        if (this.radio) this.radio.on = false;
        this.after(1.6, () => this._charge());
      }
    }
    // the hole: push into its edge and you go through
    if (this.hole && !this.seq) {
      const d = rectDist(p.x, p.z, this.hole.rect);
      const r = this.hole.rect;
      const cx = (r[0] + r[2]) / 2, cz = (r[1] + r[3]) / 2;
      const into = (cx - p.x) * p.vx + (cz - p.z) * p.vz;
      if (d < 0.42 && into > 0.25) this.fall();
    }
    if (this.chase) this._chaseA2(dt);
  }

  /** it comes through the door behind you, fast */
  _charge() {
    const g = this.g;
    const F = this.flags;
    F.charge = true;
    const en = this.wroom.entrance;
    g.entity.spawn(en[0], en[1], 0, 'scream');
    this.entityCtx = {
      allowChase: true,
      huntSpeed: 2.4,
      gentle: this.captures >= 2 ? 0.85 : 0,
      maxChase: 40,
      onChase: () => {
        g.soundscape.fear = 1;
        g.rig.shake = Math.max(g.rig.shake, 0.45);
      },
      onReach: () => {
        g.rig.shake = Math.max(g.rig.shake, 0.6);
      },
      onLost: () => {},
    };
    g.soundscape.silence = 1;
    this.chase = { t: 0 };
  }

  _chaseA2(dt) {
    this.chase.t += dt;
  }

  /** over the edge */
  fall() {
    const g = this.g;
    if (this.seq) return;
    this.flags.fell = true;
    g.world.prefetch('gallery').catch(() => {});
    g.player.frozen = true;
    g.player.lookLocked = true;
    this.chase = null;
    g.entity.setState('walkoff');
    this.seq = { name: 'fall', t: 0, block: true };
  }

  _fall(dt) {
    const g = this.g, s = this.seq;
    s.t += dt;
    const rig = g.rig;
    // tip forward, drop, hit
    const k = clamp(s.t / 0.55, 0, 1);
    rig.extraPitch = -k * k * 1.1;
    rig.extraY = -k * k * 2.2;
    rig.extraRoll = k * 0.35;
    if (s.t > 0.5 && !s.hit) {
      s.hit = 1;
      g.audio.play('thud_body', { gain: 1 });
      g.audio.play('static_burst', { gain: 0.7, bus: 'ui' });
      g.cam.glitchTarget = 1;
      g.cam.mCamera.uniforms.uFade.value = 1;
      g.audio.stopAll(0.1);
      g.soundscape.started = false;
    }
    if (s.t > 0.9 && !s.blue) {
      s.blue = 1;
      g.cam.glitchTarget = 0;
      g.cam.mVHS.uniforms.uNoSignal.value = 1;
      g.ui.osd('center', g.ui.s.noSignal, 0);
    }
    if (s.t > 4.5 && !s.end) {
      // the blue screen holds until the cellar has loaded
      const nx = g.world.next;
      const ready = nx && nx.id === 'gallery' && nx.done;
      if (!ready && nx && nx.id === 'gallery' && !nx.error && s.t < 90) return;
      s.end = 1;
      g.ui.osd('center', '', 1);
      g.cam.mVHS.uniforms.uNoSignal.value = 0;
      if (ready && g.world.swap(null)) {
        this.dispose();
        this.timers.length = 0;
        const ch = g._makeChapter();
        ch.enter('a2_gallery', this);
        g.chapter = ch;
        g.entity.onCapture = () => g.chapter.capture();
        return;
      }
      // (it did not load: the tape ends here)
      g.ending();
    }
  }

  interact(it) {
    const g = this.g;
    if (this.beacons && this.beacons.interact(it)) return;
    if (it.note) {
      g.audio.play('paper_pickup', { gain: 0.8 });
      g.openNote(it.note);
      return;
    }
    if (it.door) {
      const D = g.props.doors;
      const d = D.get(it.door);
      if (!d) return;
      if (d.locked || it.side < 0 && it.door === 'pocket') {
        if (d.open < 0.05 && !(this.rattleT > 0)) {
          g.audio.play3D('door_locked_rattle', d.x, d.y + 1, d.z, { gain: 0.9, ref: 2 });
          this.rattleT = 1.3;
          it.prompt = 'locked';
        }
        return;
      }
      if (d.target === 1) return;
      g.audio.play3D('door_pushbar', d.x, d.y + 1, d.z, { gain: 1, ref: 2 });
      this.after(0.22, () => g.audio.play3D('door_metal_open', d.x, d.y + 1, d.z, { gain: 0.9, ref: 2 }));
      D.open(it.door, 0.8);
      d.closer = true;
      if (it.door === 'stair_bottom' && !this.flags.below) {
        this.flags.below = true;
        this.after(2.5, () => this.setCheckpoint('vestibule'));
      }
    }
  }
}
