// Ambient sound logic: fluorescent hum that follows the lit fixtures around
// you (and dies with them), HVAC room tone, the player's own footsteps,
// breathing and heartbeat, flicker crackles, distant random noises.
import { clamp, wrapDelta } from '../core/util.js';

export const LEVEL0_SOUNDS = [
  'hum_loop_a', 'hum_loop_b', 'hvac_loop', 'tape_hiss_loop', 'breath_calm_loop', 'breath_heavy_loop',
  'heartbeat_loop', 'step_carpet_walk', 'step_carpet_run', 'flicker_buzz', 'tube_start', 'power_down',
  'cam_button', 'cam_light_on', 'cam_light_off', 'tape_rewind', 'static_burst', 'entity_howl_far',
  'entity_scream_near', 'entity_step', 'entity_rattle', 'stinger', 'door_metal_open', 'door_pushbar',
  'door_locked_rattle', 'distant_bang', 'creak', 'paper_pickup', 'whoosh_noclip', 'thud_body',
  'voice_hello', 'voice_help', 'voice_whisper', 'fluorescent_tick', 'radio_static', 'vcr_insert',
];

export class Soundscape {
  constructor(audio, level) {
    this.a = audio;
    this.level = level;
    this.humSlots = [];
    this.t = 0;
    this.randT = 25 + Math.random() * 20;
    this.fear = 0;
    this.silence = 0; // 0..1 forces the world quiet (scripted)
    this.started = false;
  }

  start() {
    const a = this.a;
    if (!a.enabled || this.started) return;
    this.started = true;
    a.loop('hiss', 'tape_hiss_loop', { gain: 0.16, bus: 'tape' });
    a.loop('hvac', 'hvac_loop', { gain: 0.32 });
    a.loop('bed_a', 'hum_loop_a', { gain: 0.0 });
    a.loop('bed_b', 'hum_loop_b', { gain: 0.0 });
    a.loop('breath', 'breath_heavy_loop', { gain: 0 });
    a.loop('calm', 'breath_calm_loop', { gain: 0 });
    a.loop('heart', 'heartbeat_loop', { gain: 0 });
    // positional hum slots at the nearest working fixtures
    for (let i = 0; i < 3; i++) {
      const h = a.loop('humpos' + i, i % 2 ? 'hum_loop_b' : 'hum_loop_a', {
        gain: 0,
        pos: [0, 2.7, 0],
        ref: 1.2,
        rolloff: 1.6,
        hrtf: false,
        rate: 0.97 + i * 0.03,
      });
      this.humSlots.push({ h, f: null });
    }
  }

  stop() {
    this.a.stopAll(0.4);
    this.started = false;
    this.humSlots = [];
  }

  update(dt, player, lights) {
    const a = this.a;
    if (!a.enabled || !this.started) return;
    this.t += dt;
    const lv = this.level;
    const S = lv.size;
    const lit = lights.litness(player.x, player.z);
    const quiet = 1 - this.silence;
    // hum bed: proportional to working fixtures around the listener
    const bed = clamp(lit / 1.8, 0, 1) * quiet;
    const ba = a.getLoop('bed_a'), bb = a.getLoop('bed_b');
    if (ba) ba.set(0.30 * bed, 0.25);
    if (bb) bb.set(0.16 * bed, 0.25);
    const hv = a.getLoop('hvac');
    if (hv) hv.set(0.30 * (0.35 + 0.65 * quiet), 1.0);
    // positional hums: assign nearest lit fixtures (re-evaluated every frame, cheap)
    const near = [];
    const c = lights.cells;
    const ccx = Math.floor(player.x / 2.4), ccy = Math.floor(player.z / 2.4);
    for (let dy = -2; dy <= 2; dy++)
      for (let dx = -2; dx <= 2; dx++) {
        const fi = lights.byCell[(((ccy + dy) % c) + c) % c * c + ((((ccx + dx) % c) + c) % c)];
        if (fi < 0) continue;
        const f = lights.fixtures[fi];
        if (f.s < 0.3) continue;
        const ddx = wrapDelta(player.x, f.x, S), ddz = wrapDelta(player.z, f.z, S);
        near.push({ f, d: ddx * ddx + ddz * ddz });
      }
    near.sort((p, q) => p.d - q.d);
    this.humSlots.forEach((slot, i) => {
      const n = near[i];
      if (!slot.h) return;
      if (n) {
        slot.h.move(n.f.x, 2.7, n.f.z);
        slot.h.set(0.55 * n.f.s * quiet * (n.f.fl ? 1.25 : 1), 0.05);
      } else slot.h.set(0, 0.1);
    });
    // flicker / start / die events -> crackles and pings at the fixture
    for (const ev of lights.events) {
      const f = ev.f;
      const d = Math.hypot(wrapDelta(player.x, f.x, S), wrapDelta(player.z, f.z, S));
      if (d > 30) continue;
      if (ev.type === 'sputter') a.play3D('flicker_buzz', f.x, 2.7, f.z, { gain: 0.8, ref: 1.5 });
      else if (ev.type === 'start') a.play3D('tube_start', f.x, 2.7, f.z, { gain: 0.5, ref: 1.5 });
      else if (ev.type === 'die' && Math.random() < 0.3) a.play3D('fluorescent_tick', f.x, 2.7, f.z, { gain: 0.6, ref: 1.5 });
    }
    lights.events.length = 0;
    // footsteps
    for (const st of player.steps) {
      if (st.run) a.play('step_carpet_run', { gain: 0.8 });
      else a.play('step_carpet_walk', { gain: st.crouch ? 0.22 : 0.5 });
    }
    // breathing, heartbeat
    const tired = 1 - player.stamina;
    const br = a.getLoop('breath');
    if (br) br.set(clamp(tired * 1.4 - 0.15, 0, 1) * 0.55 + this.fear * 0.15, 0.6);
    const calm = a.getLoop('calm');
    if (calm) calm.set((1 - tired) * (0.05 + this.fear * 0.35), 1.2);
    const hb = a.getLoop('heart');
    this.fear = Math.max(0, this.fear - dt * 0.05);
    if (hb) hb.set(clamp(this.fear * 1.2 - 0.2, 0, 1) * 0.7, 0.8);
    // rare distant noises (never during scripted silence)
    this.randT -= dt;
    if (this.randT <= 0) {
      this.randT = 35 + Math.random() * 50;
      if (this.silence < 0.5) {
        const ang = Math.random() * Math.PI * 2;
        const r = 18 + Math.random() * 25;
        const x = player.x + Math.cos(ang) * r, z = player.z + Math.sin(ang) * r;
        const id = Math.random() < 0.6 ? 'distant_bang' : 'creak';
        a.play3D(id, x, 1.5, z, { gain: 0.9, ref: 3, muffle: 1 });
      }
    }
  }
}
