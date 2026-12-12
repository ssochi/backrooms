// Tape 1, A2 continued (docs/DESIGN_V2.md §3 A2.4-6): under the writing room.
//
// You come to on a mattress in a house cellar, under the hole you fell
// through. No hum down here, only the furnace; one bulb lit over the stair, a
// switch at its foot that works, pull chains in the back rooms. On a shelf, a
// cassette recorder with Marta's tape in it (her breathing, her line reeling
// in, her voice calling). Up the stair, a white gallery round a courtyard full
// of overcast daylight you cannot get into, and her camp: her notebook, a
// battery, her map on the wall. The only other door is a FIRE EXIT; the stair
// behind it goes up, the door at the top lets you into yellow rooms and locks
// behind you. In there something throws a chair across your path, then comes
// looking. The way on is a split in a wall at the far end, a clock ticking
// behind it.
import * as THREE from 'three';
import { Chapter1 } from './chapter1.js';
import { clamp, smoothstep } from '../core/util.js';
import { Director } from './director.js';
import { Beacons } from '../audio/beacons.js';

const _box = new THREE.Box3();
const _floor = new THREE.Vector3();

const inRect = (x, z, r) => x >= r[0] && x <= r[2] && z >= r[1] && z <= r[3];
const rand = (a, b) => a + Math.random() * (b - a);

/** what Marta's tape plays, in seconds from PLAY: [time, clip, gain, recording]
 *  (her breathing, the line reeling in, her calling for Dan, who does not answer) */
const TAPE = [
  [0.7, 'marta_breath', 0.7, 'voice/marta_breath_2'],
  [3.9, 'line_reel', 0.65, null],
  [6.4, 'marta_call', 0.8, 'voice/marta_call_20'],
  [9.0, 'line_reel', 0.55, null],
  [11.3, 'marta_call', 0.55, 'voice/marta_call_25'],
  [13.4, 'marta_breath', 0.7, 'voice/marta_breath_4'],
  [14.6, 'marta_line', 0.75, 'voice/marta_line_7'],
  [17.1, 'marta_breath', 0.65, 'voice/marta_breath_1'],
  [20.6, 'marta_call', 0.45, 'voice/marta_call_23'],
];
const TAPE_END = 23.5;

export class GalleryChapter extends Chapter1 {
  constructor(game) {
    super(game);
    this.ownsBlackout = false;
    this.rattleT = 0;
    this.knockdown = true;
  }

  // ---------------------------------------------------------------- arrival
  /** down through the hole in the writing room (the zone was swapped while
   *  the picture was black) */
  enter(connId, prev) {
    this.captures = prev ? prev.captures : 0;
    this.flags = { ...(prev ? prev.flags : {}), gallery: true };
    this._wire();
    this._fallen();
  }

  /** straight into this zone (?zone=gallery) */
  start() {
    this.flags = { gallery: true };
    this._wire();
    this._fallen();
  }

  _wire() {
    const g = this.g;
    if (this.director) this.director.dispose();
    // the cellar and the gallery are rests; the yellow rooms are not
    this.director = new Director(this, {
      calm: [50, 120],
      firstCalm: 45,
      unease: [40, 90],
      safe: (w) => w !== 'yellow',
    });
    if (g.props.doors) {
      g.props.doors.onLatch = (d) => g.audio.play3D('door_metal_close', d.x, d.y + 1.2, d.z, { gain: 1, ref: 2.5 });
    }
    this.districts = g.level.layout.features.filter((f) => f.type === 'district');
    this.gap = this.f('gap');
    this.throwF = this.f('chair_throw');
    this.entryF = this.f('yellow_entry');
    // things that keep making their sound: the furnace, the yard, the clock
    if (this.beacons) this.beacons.stop(0);
    this.beacons = new Beacons(g);
    const snd = g.level.layout.sounds || [];
    for (const s of snd) {
      if (!g.audio.has(s.clip)) continue;
      if (s.id === 'furnace') this.beacons.add({ id: s.id, clip: s.clip, pos: s.pos, gain: s.gain ?? 0.5, ref: 1.6, range: 22 });
      if (s.id === 'yard') this.beacons.add({ id: s.id, clip: s.clip, pos: s.pos, gain: s.gain ?? 0.12, ref: 6, range: 30 });
      if (s.id === 'clock') this.clock = this.beacons.add({ id: s.id, clip: s.clip, pos: s.pos, gain: s.gain ?? 0.7, ref: 2.2, range: 60 });
    }
    this.afterKnock = () => {
      this.beacons.stop(0);
      this.beacons.start();
    };
    this.tape = null;
  }

  /** the tape state carried on to the next zone */
  dispose() {
    if (this.beacons) this.beacons.stop(0.3);
    if (this.director) this.director.dispose();
  }

  /** checkpoints face the way you came in (restore adds a half turn) */
  setCheckpoint(id) {
    super.setCheckpoint(id);
    if (this.checkpoint && this.checkpoint.id === id) this.checkpoint.yaw -= Math.PI;
  }

  restoreCheckpoint() {
    super.restoreCheckpoint();
    this.throwSoon = false;
    if (this.beacons) {
      this.beacons.stop(0);
      this.beacons.start();
    }
  }

  markHere(id) {
    const p = this.g.player;
    this.checkpoint = { id, pos: [p.x, p.z], yaw: p.yaw - Math.PI, flags: { ...this.flags } };
  }

  /** on your back on the mattress, under the hole */
  _fallen() {
    const g = this.g;
    const sp = this.f('spawn');
    g.player.spawn(sp.pos[0], sp.pos[1], sp.yaw);
    g.rig.snap(g.player);
    g.entity.despawn();
    this.setCheckpoint('cellar');
    g.player.frozen = true;
    g.player.lookLocked = true;
    g.cam.mCamera.uniforms.uFade.value = 1;
    this.seq = { name: 'wake', t: 0, block: true };
  }

  _wake(dt) {
    const g = this.g, s = this.seq, rig = g.rig;
    s.t += dt;
    // looking straight up at the hole, the picture tearing back in; then you
    // roll over and get up
    const lie = 1 - smoothstep(5.0, 7.6, s.t);
    rig.extraY = -1.38 * lie;
    rig.extraPitch = 1.25 * lie;
    rig.extraRoll = 0.3 * lie + 0.25 * Math.sin(smoothstep(4.6, 6.4, s.t) * Math.PI);
    if (s.t > 0.3 && !s.sound) {
      s.sound = 1;
      g.soundscape.start();
      this.beacons.start();
      g.audio.play('static_burst', { gain: 0.45, bus: 'tape' });
      g.cam.trackingTarget = 0.8;
      g.cam.glitchTarget = 0.6;
    }
    g.cam.mCamera.uniforms.uFade.value = 1 - smoothstep(0.8, 2.6, s.t);
    if (s.t > 1.6 && !s.clear) {
      s.clear = 1;
      g.cam.glitchTarget = 0;
    }
    if (s.t > 3.0 && !s.track) {
      s.track = 1;
      g.cam.trackingTarget = 0;
    }
    if (s.t > 4.4 && !s.breath) {
      s.breath = 1;
      g.soundscape.fear = Math.max(g.soundscape.fear, 0.5);
    }
    if (s.t > 7.6) {
      rig.extraY = rig.extraPitch = rig.extraRoll = 0;
      g.player.frozen = false;
      g.player.lookLocked = false;
      this.seq = null;
      this.after(5, () => {
        const p = g.player;
        if (!this.lampHint && !p.lampOn && g.level.lights.sample(p.x, p.z) < 0.25) {
          this.lampHint = true;
          g.ui.hint(g.ui.s.hintLight, 5);
        }
      });
    }
  }

  // ---------------------------------------------------------------- per frame
  _where() {
    const p = this.g.player;
    if ((p.x >= 46.8 && p.z < 39.6) || p.z >= 39.6) return 'yellow';
    for (const d of this.districts || []) if (d.name !== 'yellow' && inRect(p.x, p.z, d.rect)) return d.name;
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
      if (this.seq.name === 'wake') this._wake(dt);
      else if (this.seq.name === 'capture') this._capture(dt);
      else if (this.seq.name === 'knock') this._knock(dt);
      else if (this.seq.name === 'gap') this._gapEnd(dt);
      if (this.seq && this.seq.block) return;
    }
    if (this.rattleT > 0) this.rattleT -= dt;
    this.beacons.update(dt);
    this._flame(dt);
    this._tapeUpdate(dt);
    if (this.thrown) this._chairFly(dt);
    const F = this.flags, p = g.player, e = g.entity;
    this.where = this._where();
    const w = this.where;
    this.director.update(dt);

    if (w === 'gallery' && !F.upstairs) {
      F.upstairs = true;
      this.setCheckpoint('gallery');
    }
    // through the top door: it shuts behind you and does not open again
    if (w === 'yellow' && !F.yellow) {
      F.yellow = true;
      this.setCheckpoint('yellow');
      // the rooms past the split load while you are in these
      g.world.prefetch('house').catch(() => {});
      const D = g.props.doors, d = D && D.get('gtop');
      if (d) {
        this.after(1.2, () => {
          D.shut('gtop', 0.5);
          D.setLocked('gtop', true);
        });
      }
    }
    if (w === 'yellow') this._yellow(dt);
    // the gap: squeeze in and the clock gets loud
    if (this.gap && !this.seq && inRect(p.x, p.z, this.gap.rect) && p.x < this.gap.pos[0] - 0.35) this._gapStart();
    void e;
  }

  /** the flame in the furnace's sight glass */
  _flame(dt) {
    const fl = this.g.props.flames;
    if (!fl || !fl.length) return;
    this.flT = (this.flT || 0) + dt;
    const k = 1.6 + 0.35 * Math.sin(this.flT * 11.3) + 0.25 * Math.sin(this.flT * 23.7 + 1.1) + (Math.random() - 0.5) * 0.3;
    for (const em of fl) em.setRGB(1.0 * k, 0.42 * k, 0.1 * k);
  }

  // ---------------------------------------------------------------- the yellow rooms
  _yellow(dt) {
    const g = this.g, F = this.flags, p = g.player, e = g.entity;
    // the chair: a few rooms in, through a doorway you are walking towards
    const ct = this.throwF;
    if (ct && !F.thrown && !this.throwSoon && inRect(p.x, p.z, ct.room)) {
      const dx = ct.door[0] - p.x, dz = ct.door[1] - p.z, d = Math.hypot(dx, dz);
      const fwd = (-Math.sin(p.yaw) * dx - Math.cos(p.yaw) * dz) / (d || 1);
      if (d < 7 && d > 2.2 && (fwd > 0.55 || d < 3.2) && g.level.grid.los(p.x, p.z, ct.door[0], ct.door[1])) {
        this.throwSoon = true;
        this.after(rand(0.3, 0.9), () => this._chairThrow());
      }
    }
    // a while after the chair it comes looking; it hunts by sound
    if (F.thrown && !F.hunt && this.t - this.throwT > 14 && e.state === 'hidden' && !this.holdT) {
      const spot = this._spotOutOfSight(14, 22);
      if (spot) {
        F.hunt = true;
        e.spawn(spot[0], spot[1], 0, 'hunt');
        e.goTo(p.x, p.z, false);
        this.entityCtx = this._ctx(true);
        g.audio.play3D('entity_rattle', spot[0], UPY + 2.4, spot[1], { gain: 0.7 });
      }
    }
    if (this.holdT > 0) this.holdT -= dt;
    if (!this.chase && (e.state === 'scream' || e.state === 'chase')) {
      this.chase = { t: 0 };
      if (!F.yChaseMark) {
        F.yChaseMark = true;
        this.markHere('ychase');
      }
    }
    if (this.chase) {
      this.chase.t += dt;
      if (e.state === 'hidden') this.chase = null;
    }
  }

  _ctx(allowChase) {
    const g = this.g;
    return {
      allowChase,
      gentle: this.captures >= 3 ? 0.8 : this.captures >= 2 ? 0.88 : 0,
      maxChase: 45,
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

  /** a free point r0..r1 from you, in the yellow rooms, out of your sight */
  _spotOutOfSight(r0, r1) {
    const g = this.g, p = g.player, grid = g.level.grid;
    for (let k = 0; k < 40; k++) {
      const a = Math.random() * Math.PI * 2;
      const r = r0 + Math.random() * (r1 - r0);
      let x = p.x + Math.cos(a) * r, z = p.z + Math.sin(a) * r;
      [x, z] = grid.nearestFree(x, z, 0.45, true);
      if (!((x >= 47.2 && z < 39.6) || z >= 40.0)) continue;
      if (grid.los(p.x, p.z, x, z)) continue;
      const path = g.level.nav.path(x, z, p.x, p.z, { maxNodes: 3000 });
      if (!path || !path.found || path.cost > r1 * 2.2) continue;
      return [x, z];
    }
    return null;
  }

  /** a kitchen chair comes through the doorway ahead, end over end, and hits
   *  the wall; whatever threw it walks off */
  _chairThrow() {
    const g = this.g, p = g.player, ct = this.throwF;
    const it = g.props.thrownChair;
    if (!it || this.flags.thrown) return;
    this.flags.thrown = true;
    this.throwT = this.t;
    const y0 = UPY;
    const [dx0, dz0] = ct.door;
    // n points from the doorway into this room, t along its wall
    const [cx, cz] = ct.centre;
    let nx = 0, nz = 0;
    if (ct.axis === 'v') nx = Math.sign(cx - dx0) || 1;
    else nz = Math.sign(cz - dz0) || 1;
    const tx = -nz, tz = nx;
    // it lands between the doorway and you, off to one side, in front of you
    const d = Math.hypot(p.x - dx0, p.z - dz0) || 1;
    const ux = (p.x - dx0) / d, uz = (p.z - dz0) / d;
    const k = clamp(d * 0.5, 1.3, 2.6);
    const side = Math.random() < 0.5 ? -1 : 1;
    let E = [dx0 + ux * k - uz * side * 0.7, dz0 + uz * k + ux * side * 0.7];
    const r = ct.room;
    E = [clamp(E[0], r[0] + 0.5, r[2] - 0.5), clamp(E[1], r[1] + 0.5, r[3] - 0.5)];
    E = g.level.grid.nearestFree(E[0], E[1], 0.3);
    // from well back in the next room, so it crosses the doorway at its middle
    const eN = (E[0] - dx0) * nx + (E[1] - dz0) * nz, eT = (E[0] - dx0) * tx + (E[1] - dz0) * tz;
    const back = 2.4;
    const sT = -eT * (back / Math.max(0.5, eN));
    const S = [dx0 - nx * back + tx * clamp(sT, -1.2, 1.2), dz0 - nz * back + tz * clamp(sT, -1.2, 1.2)];
    const o = it.obj;
    o.visible = true;
    this.thrown = {
      t: 0, dur: 0.55, S, E, y0, it,
      spin: [rand(5, 8) * (Math.random() < 0.5 ? -1 : 1), rand(-3, 3), rand(4, 7)],
      yaw: Math.atan2(E[0] - S[0], E[1] - S[1]),
    };
    // the chair scraping off the floor as it is picked up
    g.audio.play3D('chair_scrape', S[0], y0 + 0.5, S[1], { gain: 0.55, ref: 2 });
  }

  _chairFly(dt) {
    const g = this.g, c = this.thrown, o = c.it.obj;
    c.t += dt;
    const k = Math.min(1, c.t / c.dur);
    if (!c.landed) {
      const x = c.S[0] + (c.E[0] - c.S[0]) * k, z = c.S[1] + (c.E[1] - c.S[1]) * k;
      const y = c.y0 + 0.9 + 0.35 * Math.sin(Math.PI * k) - 0.75 * k * k;
      c.it.x = x;
      c.it.z = z;
      c.it.y = y;
      o.position.set(x, y, z);
      o.rotation.set(c.spin[0] * c.t, c.yaw + c.spin[1] * c.t, c.spin[2] * c.t);
      if (k >= 1) {
        c.landed = 1;
        c.lt = 0;
        g.audio.play3D(g.audio.has('chair_crash') ? 'chair_crash' : 'distant_bang', c.E[0], c.y0 + 0.4, c.E[1], { gain: 1, ref: 2.5 });
        g.rig.shake = Math.max(g.rig.shake, 0.25);
        g.soundscape.fear = Math.max(g.soundscape.fear, 0.8);
        c.rest = [Math.PI / 2 * (Math.random() < 0.5 ? 1 : -1), c.yaw + rand(-0.6, 0.6), rand(-0.2, 0.2)];
        c.from = [o.rotation.x, o.rotation.y, o.rotation.z];
        // it skids on a little (not into a wall)
        const fx = c.E[0] - c.S[0], fz = c.E[1] - c.S[1], fl = Math.hypot(fx, fz) || 1;
        c.skid = [(fx / fl) * 0.45, (fz / fl) * 0.45];
        if (g.level.grid.hitsCircle(c.E[0] + c.skid[0], c.E[1] + c.skid[1], 0.25)) c.skid = [0, 0];
        // then whatever threw it goes away, heavily, through the next rooms
        const [sx, sz] = c.S;
        for (let i = 0; i < 4; i++) {
          this.after(1.4 + i * 0.62, () => {
            const d = 1 + i * 1.6;
            g.audio.play3D('entity_step', sx - (c.E[0] - sx) * 0.25 * d, c.y0, sz - (c.E[1] - sz) * 0.25 * d, { gain: 0.9 - i * 0.15, ref: 2 });
          });
        }
      }
    } else {
      // it skids and tips over onto its side
      c.lt += dt;
      const q = smoothstep(0, 0.45, c.lt);
      const sk = 1 - (1 - Math.min(1, c.lt / 0.45)) ** 2;
      o.position.x = c.it.x = c.E[0] + c.skid[0] * sk;
      o.position.z = c.it.z = c.E[1] + c.skid[1] * sk;
      o.position.y = c.y0 + 0.15 * (1 - q);
      o.rotation.set(c.from[0] + (c.rest[0] - c.from[0]) * q, c.from[1] + (c.rest[1] - c.from[1]) * q, c.from[2] + (c.rest[2] - c.from[2]) * q);
      // tipped about its feet it would swing half its depth under the carpet:
      // lift it so its lowest point rests on the floor
      o.updateMatrixWorld(true);
      _box.setFromObject(o, true);
      _floor.set(0, c.y0, 0);
      if (o.parent) o.parent.localToWorld(_floor);
      if (_box.min.y < _floor.y) o.position.y += _floor.y - _box.min.y;
      c.it.y = o.position.y;
      if (c.lt > 0.5) this.thrown = null;
    }
  }

  // ---------------------------------------------------------------- the way on
  _gapStart() {
    const g = this.g;
    this.seq = { name: 'gap', t: 0, block: true };
    g.player.frozen = true;
    if (g.entity.state !== 'hidden') g.entity.setState('walkoff');
    this.chase = null;
    g.world.prefetch('house').catch(() => {});
  }

  /** through the split: the picture tears as you come out the other side,
   *  and the house (tools/zones/house.py, which carries these metres of
   *  crawl) is swapped in under the tear */
  _gapEnd(dt) {
    const g = this.g, s = this.seq;
    s.t += dt;
    if (this.clock) this.clock.gain = 0.7 + Math.min(0.6, s.t * 0.5);
    if (s.t > 0.3 && !s.tear) {
      s.tear = 1;
      g.cam.glitchTarget = 0.85;
      g.cam.trackingTarget = 0.6;
      g.audio.play('static_burst', { gain: 0.45, bus: 'tape' });
    }
    if (s.t < 0.75 || s.end) return;
    const nx = g.world.next;
    const ready = nx && nx.id === 'house' && nx.done;
    // (still loading: the tape keeps breaking up until it is there)
    if (!ready && nx && nx.id === 'house' && !nx.error && s.t < 90) return;
    s.end = 1;
    if (ready && g.world.swap('gallery_house')) {
      this.dispose();
      this.timers.length = 0;
      const ch = g._makeChapter();
      ch.enter('gallery_house', this);
      g.chapter = ch;
      g.entity.onCapture = () => g.chapter.capture();
      return;
    }
    // (it did not load: the tape ends here)
    g.cam.mCamera.uniforms.uFade.value = 1;
    g.ending();
  }

  // ---------------------------------------------------------------- interaction
  interact(it) {
    const g = this.g;
    if (it.note) {
      g.audio.play('paper_pickup', { gain: 0.8 });
      g.openNote(it.note, () => {
        if (it.id === 'marta_log') this.flags.logRead = true;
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
    if (it.sw) return this._flip(it);
    if (it.pull) return this._pull(it);
    if (it.recorder) return this._tapeToggle(it);
    if (it.door) return this._door(it);
  }

  _circuit(name, on) {
    const L = this.g.level.lights;
    for (const f of L.fixtures) if (f.circuit === name) L.setFixture(f, on ? 1 : 0, 0, 0);
  }

  _circuitOn(name) {
    const f = this.g.level.lights.fixtures.find((x) => x.circuit === name);
    return !!(f && f.target > 0);
  }

  _flip(it) {
    const g = this.g, sw = it.sw;
    sw.on = !this._circuitOn(it.circuit);
    this._circuit(it.circuit, sw.on);
    if (sw.toggle) sw.toggle.rotation.x = sw.on ? -0.5 : 0;
    const clip = g.audio.has('light_switch') ? 'light_switch' : 'cam_button';
    g.audio.play3D(clip, sw.f.pos[0], sw.f.y, sw.f.pos[1], { gain: 0.8, ref: 1 });
  }

  _pull(it) {
    const g = this.g, f = it.pull;
    const on = !this._circuitOn(it.circuit);
    this._circuit(it.circuit, on);
    const clip = g.audio.has('light_pull') ? 'light_pull' : 'cam_button';
    g.audio.play3D(clip, f.pos[0], f.y + 0.4, f.pos[1], { gain: 0.8, ref: 1 });
  }

  /** PLAY on the recorder: Marta's tape (or STOP) */
  _tapeToggle(it) {
    const g = this.g, rf = g.props.recorder.f;
    const [x, z] = rf.pos, y = (rf.y ?? 0) + 0.05;
    const btn = () => g.audio.play3D(g.audio.has('cassette_button') ? 'cassette_button' : 'cam_button', x, y, z, { gain: 0.9, ref: 1 });
    btn();
    if (this.tape) {
      this._tapeStop();
      return;
    }
    it.prompt = 'stop';
    this.tapeIt = it;
    this.flags.tapeHeard = this.flags.tapeHeard || false;
    this.tape = { t: 0, next: 0, hiss: null, x, y, z };
    if (g.audio.has('tape_hiss_loop')) {
      this.tape.hiss = this.beacons.add({ id: 'tape_hiss', clip: 'tape_hiss_loop', pos: [x, y, z], gain: 0.32, ref: 0.8, range: 9 });
      this.beacons.start();
    }
  }

  _tapeStop() {
    const g = this.g;
    if (!this.tape) return;
    if (this.tape.hiss) {
      this.beacons.remove(this.tape.hiss, 0.15);
    }
    for (const v of this.tape.voices || []) {
      try {
        if (v && v.src) v.src.stop();
      } catch {
        /* already ended */
      }
    }
    this.tape = null;
    if (this.tapeIt) this.tapeIt.prompt = 'play';
    void g;
  }

  _tapeUpdate(dt) {
    const g = this.g, tp = this.tape;
    if (!tp) return;
    tp.t += dt;
    while (tp.next < TAPE.length && tp.t >= TAPE[tp.next][0]) {
      const [, id, gain, file] = TAPE[tp.next];
      const clip = g.audio.has(id) ? id : id === 'line_reel' ? null : 'voice_whisper';
      if (clip) {
        const opts = { gain, ref: 0.9, pitchVar: 0, muffle: 0.35 };
        if (clip === id && file) opts.file = file;
        const v = g.audio.play3D(clip, tp.x, tp.y, tp.z, opts);
        (tp.voices = tp.voices || []).push(v);
      }
      tp.next++;
    }
    if (tp.t > TAPE_END) {
      // the end of what she recorded: the mechanism clicks off
      g.audio.play3D(g.audio.has('cassette_button') ? 'cassette_button' : 'cam_button', tp.x, tp.y, tp.z, { gain: 0.7, ref: 1, variant: 3 });
      this.flags.tapeHeard = true;
      this._tapeStop();
    }
  }

  /** the fire doors: the FIRE EXIT (push bar), the door at the top */
  _door(it) {
    const g = this.g;
    const D = g.props.doors;
    const d = D && D.get(it.door);
    if (!d) return;
    if (d.locked || (it.door === 'gtop' && it.side < 0)) {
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
    if (it.door === 'gexit' && !this.flags.fireStair) {
      this.flags.fireStair = true;
      this.after(2.0, () => this.setCheckpoint('fire_stair'));
    }
  }
}

// the yellow rooms' floor (zone 'gallery', tools/zones/gallery.py UP)
const UPY = 3.0;
