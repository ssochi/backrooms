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
  'step_concrete_walk', 'step_concrete_run', 'door_metal_close',
  // guidance: things that keep making their sound (docs/DESIGN_V2.md §6)
  'camp_radio', 'tv_programme', 'fridge_hum', 'phone_ring', 'phone_pickup', 'vcr_play', 'crt_on', 'crt_whine',
  'drip_single', 'bucket_kick',
  // the building's own small noises (the director's ambience, docs/DESIGN_V2.md §5.6)
  'pipe_knock', 'duct_pop', 'tile_shift', 'chair_scrape', 'door_far', 'relay_click', 'wall_knock', 'thud_far',
  'outdoor_night_loop',
];

/** what each later zone adds (loaded while the zone itself loads) */
export const ZONE_SOUNDS = {
  gallery: [
    'basement_loop', 'clock_tick_loop', 'marta_breath', 'marta_call', 'marta_line', 'line_reel', 'light_switch',
    'light_pull', 'cassette_button', 'chair_crash', 'step_wood_walk', 'step_wood_run', 'step_wood_stair', 'drip_loop',
    'door_slam',
  ],
};

export class Soundscape {
  constructor(audio, level) {
    this.a = audio;
    this.level = level;
    this.humSlots = [];
    this.t = 0;
    this.randT = 25 + Math.random() * 20;
    this.fear = 0;
    this.silence = 0; // 0..1 forces the world quiet (scripted)
    this.duck = 0; // 0..1 the hum ducks (the tall one is near, or a look-alike dip)
    this.duckS = 0;
    this.directed = false; // a Director owns fear and the distant noises
    this.started = false;
    this.setLevel(level);
  }

  /** what the floor is made of, by area (zone features); the rest is the zone's default */
  setLevel(level) {
    this.level = level;
    this.floorDefault = (level.layout && level.layout.stepSurface) || 'carpet';
    // how loud the tubes hum here (the store is a real building: barely)
    this.humScale = (level.layout && level.layout.humScale) ?? 1;
    this.humKinds = level.layout && level.layout.humKinds ? new Set(level.layout.humKinds) : null;
    this.floorRects = [];
    if (level.features) {
      for (const f of level.features('stair')) this.floorRects.push({ r: f.rect, s: f.surface || 'concrete' });
      for (const f of level.features('surface')) this.floorRects.push({ r: f.rect, s: f.surface });
    }
  }

  /** the floor surface under a point (for footsteps) */
  floorAt(x, z) {
    for (const fr of this.floorRects) {
      const r = fr.r;
      if (x >= r[0] && x <= r[2] && z >= r[1] && z <= r[3]) return fr.s;
    }
    return this.floorDefault;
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
    this.duckS += (this.duck - this.duckS) * (1 - Math.exp(-dt * (this.duck > this.duckS ? 6 : 1.5)));
    const quiet = (1 - this.silence) * (1 - this.duckS);
    // the fixtures that hum near you (in a zone with bulbs and daylight too,
    // only its tubes do)
    const near = [];
    let humLit = 0;
    lights.nearby(player.x, player.z, 6, (f, ddx, ddz, d2) => {
      if (f.s < 0.3 || f.power < 5) return;
      if (this.humKinds && !this.humKinds.has(f.kind)) return;
      near.push({ f, d: d2, y: f.y });
      humLit += f.s * Math.max(0, 1 - Math.sqrt(d2) / 6);
    });
    near.sort((p, q) => p.d - q.d);
    // hum bed: proportional to working fixtures around the listener
    const bed = clamp((this.humKinds ? humLit * 0.8 : lit) / 1.8, 0, 1) * quiet * this.humScale;
    const ba = a.getLoop('bed_a'), bb = a.getLoop('bed_b');
    if (ba) ba.set(0.30 * bed, 0.25);
    if (bb) bb.set(0.16 * bed, 0.25);
    const hv = a.getLoop('hvac');
    if (hv) hv.set(0.30 * (0.35 + 0.65 * quiet), 1.0);
    // positional hums: the nearest lit fixtures (re-evaluated every frame, cheap)
    this.humSlots.forEach((slot, i) => {
      const n = near[i];
      if (!slot.h) return;
      if (n) {
        slot.h.move(n.f.x, n.f.y ?? 2.7, n.f.z);
        slot.h.set(0.55 * n.f.s * quiet * this.humScale * (n.f.fl ? 1.25 : 1), 0.05);
      } else slot.h.set(0, 0.1);
    });
    // flicker / start / die events -> crackles and pings at the fixture
    for (const ev of lights.events) {
      const f = ev.f;
      const d = Math.hypot(wrapDelta(player.x, f.x, S), wrapDelta(player.z, f.z, S));
      if (d > 30) continue;
      if (ev.type === 'sputter') a.play3D('flicker_buzz', f.x, f.y ?? 2.7, f.z, { gain: 0.8, ref: 1.5 });
      else if (ev.type === 'start') a.play3D('tube_start', f.x, f.y ?? 2.7, f.z, { gain: 0.5, ref: 1.5 });
      else if (ev.type === 'die' && Math.random() < 0.3) a.play3D('fluorescent_tick', f.x, f.y ?? 2.7, f.z, { gain: 0.6, ref: 1.5 });
    }
    lights.events.length = 0;
    // footsteps
    if (player.steps.length) {
      const surf = this.floorAt(player.x, player.z);
      for (const st of player.steps) {
        const gait = st.run ? 'run' : 'walk';
        const hard = surf !== 'carpet';
        // a floor whose steps are not loaded sounds like the nearest one that is
        const want = `step_${surf}_${gait}`, alt = `step_${hard ? 'concrete' : 'carpet'}_${gait}`;
        // (a surface with one set for both gaits, e.g. a wooden stair: step_wood_stair)
        const id = a.has(want) ? want : a.has(`step_${surf}`) ? `step_${surf}` : a.has(alt) ? alt : `step_carpet_${gait}`;
        if (st.run) a.play(id, { gain: hard ? 0.7 : 0.8 });
        else a.play(id, { gain: (st.crouch ? 0.22 : 0.5) * (hard ? 0.85 : 1) });
      }
    }
    // breathing, heartbeat
    const tired = 1 - player.stamina;
    const br = a.getLoop('breath');
    if (br) br.set(clamp(tired * 1.4 - 0.15, 0, 1) * 0.55 + this.fear * 0.15, 0.6);
    const calm = a.getLoop('calm');
    if (calm) calm.set((1 - tired) * (0.05 + this.fear * 0.35), 1.2);
    // (no heartbeat: the camera's mic hears breathing, not a pulse)
    if (!this.directed) this.fear = Math.max(0, this.fear - dt * 0.05);
    // rare distant noises (never during scripted silence; a Director does its own)
    this.randT -= dt;
    if (this.randT <= 0 && !this.directed) {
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
