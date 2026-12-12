// Tape 1, P "the store" (docs/DESIGN_V2.md §3 P): November 1996, after hours.
// Halvorsen Home Furnishings is closing down; you came to film it empty. Only
// normal things happen here, slowly: a radio plays in the office, the
// stockroom tube buzzes and gives out, and the hum comes through the far wall
// of the basement where it has gone soft. You back into it.
import { Chapter1 } from './chapter1.js';
import { Beacons } from '../audio/beacons.js';
import { clamp, smoothstep } from '../core/util.js';

const inRect = (x, z, r) => x >= r[0] && x <= r[2] && z >= r[1] && z <= r[3];

export class StoreChapter extends Chapter1 {
  constructor(game) {
    super(game);
    this.ownsBlackout = false;
    this.beacons = new Beacons(game);
  }

  start() {
    const g = this.g;
    const sp = this.f('spawn');
    g.player.spawn(sp.pos[0], sp.pos[1], sp.yaw);
    g.rig.snap(g.player);
    g.entity.despawn();
    this.flags = {};
    this.checkpoint = { id: 'start', pos: sp.pos, yaw: sp.yaw - Math.PI, flags: {} };
    this.districts = g.level.layout.features.filter((f) => f.type === 'district');
    // things that make their sound: the radio in the office, the hum in the wall
    const snd = g.level.layout.sounds || [];
    for (const s of snd) {
      if (s.id === 'radio') this.radio = this.beacons.add({ id: 'radio', clip: g.audio.has(s.clip) ? s.clip : 'radio_static', pos: s.pos, gain: 0.85, ref: 2.6, range: 60 });
      if (s.id === 'seam') this.seamHum = this.beacons.add({ id: 'seam', clip: s.clip, pos: s.pos, gain: 0.0, ref: 1.6, range: 26 });
      if (s.id === 'street') this.beacons.add({ id: 'street', clip: s.clip, pos: s.pos, gain: s.gain ?? 0.4, ref: 2.5, range: 22 });
    }
    // the radio can be switched off (it only leads you to the office)
    if (this.radio) this.beacons.offer(this.radio, { r: 1.6 });
    this.beacons.start();
    if (g.props.doors) g.props.doors.onLatch = (d) => g.audio.play3D('door_metal_close', d.x, d.y + 1.2, d.z, { gain: 0.8, ref: 2.5 });
    this.tube = g.level.lights.fixtures.find((f) => f.circuit === 'tube');
    this.seam = this.f('seam');
    this.seq = { name: 'rec', t: 0, block: true };
    g.player.frozen = true;
    g.player.lookLocked = true;
    g.cam.mCamera.uniforms.uFade.value = 1;
    // the next zone loads in the background while you walk round
    this.after(6, () => g.world.prefetch('lobby').catch(() => {}));
  }

  /** the tape starts: REC, the picture comes up */
  _rec(dt) {
    const g = this.g, s = this.seq;
    s.t += dt;
    if (s.t > 0.3 && !s.click) {
      s.click = 1;
      g.audio.play('cam_button', { gain: 0.6, bus: 'ui' });
      g.ui.osd('tl', '● REC', 2600);
    }
    if (s.t > 0.5 && !s.sound) {
      s.sound = 1;
      g.soundscape.start();
    }
    g.cam.mCamera.uniforms.uFade.value = clamp(1 - (s.t - 0.4) / 1.1, 0, 1);
    if (s.t > 1.6) {
      g.player.frozen = false;
      g.player.lookLocked = false;
      this.seq = null;
      const drag = g.input.lockFailed && !g.input.locked;
      this.after(1.0, () => g.ui.hint(drag ? g.ui.s.hintMoveDrag : g.ui.s.hintMove, drag ? 10 : 7));
      this.after(24, () => g.ui.hint(g.ui.s.hintRun, 6));
    }
  }

  where() {
    const p = this.g.player;
    let best = null;
    for (const d of this.districts) {
      if (!inRect(p.x, p.z, d.rect)) continue;
      if (!best || (d.rect[2] - d.rect[0]) * (d.rect[3] - d.rect[1]) < (best.rect[2] - best.rect[0]) * (best.rect[3] - best.rect[1])) best = d;
    }
    return best ? best.name : null;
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
      if (this.seq.name === 'rec') this._rec(dt);
      else if (this.seq.name === 'fall') this._fall(dt);
      if (this.seq && this.seq.block) return;
    }
    this.beacons.update(dt);
    if (g.player.lampOn) this.lampUsed = true;
    const F = this.flags, p = g.player;
    const where = this.where();
    const fwdX = -Math.sin(p.yaw), fwdZ = -Math.cos(p.yaw);

    // framing: the first time you look at a sign from close by, the zoom
    if (!F.zoomHint) {
      const sign = (g.level.layout.props || []).find((r) => r.model === 'sign_closing' && Math.hypot(r.pos[0] - p.x, r.pos[2] - p.z) < 5);
      if (sign) {
        const dx = sign.pos[0] - p.x, dz = sign.pos[2] - p.z, d = Math.hypot(dx, dz) || 1;
        if ((dx * fwdX + dz * fwdZ) / d > 0.9) {
          this.signT = (this.signT || 0) + dt;
          if (this.signT > 1.2) {
            F.zoomHint = true;
            g.ui.hint(g.ui.s.hintFrame || g.ui.s.hintZoom, 6);
          }
        }
      }
    }

    // the stockroom: the tube buzzes a while, then gives out
    if (where === 'stockroom') {
      if (!F.down) {
        F.down = true;
        this.setCheckpoint('stockroom');
        this.after(5 + Math.random() * 3, () => this._tubeDies());
      }
      if (this.seamHum) this.seamHum.gain = 0.5;
    }

    // the seam: warm light breathing in the block wall; touch it and you go
    if (this.seam) {
      const sm = g.props.seam;
      if (sm) {
        const k = 0.75 + 0.25 * Math.sin(this.t * 0.9) * Math.sin(this.t * 0.37 + 1.3);
        sm.mat.opacity = k;
      }
      const dx = p.x - this.seam.pos[0];
      const dz = p.z - this.seam.pos[1];
      const nx = this.seam.normal[0], nz = this.seam.normal[1];
      const out = dx * nx + dz * nz;              // distance out from the wall
      const side = Math.abs(dx * nz - dz * nx);   // along the wall
      if (out < 0.55 && side < 0.6) {
        this.touchT = (this.touchT || 0) + dt;
        if (this.touchT > 0.25) this.fall();
      } else this.touchT = 0;
    }
  }

  _tubeDies() {
    const g = this.g;
    if (!this.tube) return;
    g.level.lights.setFixture(this.tube, 0, 0, 1.4);
    // a hint only for someone who has never found the light
    this.after(4, () => {
      if (!g.player.lampOn && !this.lampUsed) g.ui.hint(g.ui.s.hintLight, 6);
    });
  }

  /** backing into the soft wall: through it */
  fall() {
    const g = this.g;
    if (this.seq) return;
    this.flags.fell = true;
    g.player.frozen = true;
    g.player.lookLocked = true;
    this.seq = { name: 'fall', t: 0, block: true };
    g.audio.play('whoosh_noclip', { gain: 0.9 });
  }

  _fall(dt) {
    const g = this.g, s = this.seq, rig = g.rig;
    s.t += dt;
    // tipping back through the wall, the picture tearing
    const k = smoothstep(0, 0.7, s.t);
    rig.extraPitch = k * 0.9;
    rig.extraY = -k * 0.8;
    rig.extraRoll = k * 0.25;
    if (s.t > 0.15 && !s.tear) {
      s.tear = 1;
      g.cam.glitchTarget = 1;
      g.audio.play('static_burst', { gain: 0.7, bus: 'tape' });
    }
    if (s.t > 0.75 && !s.black) {
      s.black = 1;
      g.cam.mCamera.uniforms.uFade.value = 1;
      g.audio.stopAll(0.2);
      g.soundscape.started = false;
      g.soundscape.humSlots = [];
      this.beacons.list.forEach((b) => (b.h = null));
    }
    // then the lobby (it has been loading since you came in)
    if (s.black && !s.swapped) {
      const nx = g.world.next;
      if (!nx || nx.id !== 'lobby') g.world.prefetch('lobby').catch(() => {});
      if (g.world.next && g.world.next.done && s.t > 1.4) {
        s.swapped = 1;
        g.world.swap(null);
        rig.extraY = rig.extraRoll = rig.extraPitch = 0;
        const ch = g._makeChapter();
        g.chapter = ch;
        g.entity.onCapture = () => g.chapter.capture();
        ch.start();
      }
    }
  }

  interact(it) {
    const g = this.g;
    if (this.beacons.interact(it)) return;
    if (it.note) {
      g.audio.play('paper_pickup', { gain: 0.8 });
      g.openNote(it.note, () => {
        this.flags.noteRead = true;
      });
      return;
    }
    if (it.door) {
      const D = g.props.doors;
      const d = D && D.get(it.door);
      if (!d || d.target === 1) return;
      g.audio.play3D('door_pushbar', d.x, d.y + 1, d.z, { gain: 0.8, ref: 2 });
      this.after(0.2, () => g.audio.play3D('door_metal_open', d.x, d.y + 1, d.z, { gain: 0.7, ref: 2 }));
      D.open(it.door, 0.8);
      d.closer = true;
    }
  }

  dispose() {
    this.beacons.stop(0.2);
  }

  /** (nothing catches you here) */
  capture() {}
}

