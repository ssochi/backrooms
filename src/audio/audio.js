// Web Audio engine. Every sound is a downloaded recording (see AUDIO_CREDITS.md);
// this module only mixes, positions and processes them: 3D panning with
// wall occlusion, the camcorder microphone (band-limit, AGC compressor,
// saturation) and VHS playback (wow & flutter, tape hiss).
import { url } from '../core/assets.js';
import { clamp, wrapDelta } from '../core/util.js';

// occlusion steps: a voice behind 0..4 walls (or muffled as much)
const OCC_FREQ = [20000, 2600, 1300, 750, 480];
const OCC_GAIN = [1, 0.62, 0.42, 0.28, 0.2];

export class AudioEngine {
  constructor() {
    this.ctx = null;
    this.manifest = {};
    this.buffers = new Map(); // id -> [AudioBuffer]
    this.loops = new Map();
    this.voices = new Set();
    this.listener = { x: 0, y: 1.6, z: 0, yaw: 0 };
    this.level = null;
    this.enabled = false;
    this.volume = 0.9;
    this.ext = 'mp3';
    this.occT = 0;
  }

  /** must be called from a user gesture */
  async init() {
    if (new URLSearchParams(location.search).has('noaudio')) return;
    if (this.ctx) {
      if (this.ctx.state === 'suspended') await this.ctx.resume();
      return;
    }
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    this.ctx = new AC({ latencyHint: 'interactive' });
    // MP3 everywhere: Chrome trims the encoder delay/padding (gapless loops);
    // loop() corrects decoders that do not
    this.ext = 'mp3';
    const c = this.ctx;

    // --- camcorder mic chain -------------------------------------------------
    this.input = c.createGain(); // everything "heard" by the camera mic
    const hp = c.createBiquadFilter();
    hp.type = 'highpass';
    hp.frequency.value = 95;
    hp.Q.value = 0.6;
    const lp = c.createBiquadFilter();
    lp.type = 'lowpass';
    lp.frequency.value = 11000;
    lp.Q.value = 0.5;
    const pres = c.createBiquadFilter();
    pres.type = 'peaking';
    pres.frequency.value = 2600;
    pres.gain.value = 2.5;
    pres.Q.value = 0.9;
    const comp = c.createDynamicsCompressor(); // camcorder AGC: pumps on loud events
    comp.threshold.value = -28;
    comp.knee.value = 10;
    comp.ratio.value = 6;
    comp.attack.value = 0.004;
    comp.release.value = 0.45;
    const makeup = c.createGain();
    makeup.gain.value = 1.8;
    const sat = c.createWaveShaper();
    const curve = new Float32Array(1024);
    for (let i = 0; i < 1024; i++) {
      const x = (i / 1023) * 2 - 1;
      curve[i] = Math.tanh(x * 1.6) / Math.tanh(1.6);
    }
    sat.curve = curve;
    sat.oversample = '2x';
    // --- tape: wow & flutter as a modulated delay -------------------------------
    this.tape = c.createDelay(0.1);
    this.tape.delayTime.value = 0.02;
    const wow = c.createOscillator();
    wow.frequency.value = 0.55;
    const wowG = c.createGain();
    wowG.gain.value = 0.0009;
    const flut = c.createOscillator();
    flut.frequency.value = 6.8;
    const flutG = c.createGain();
    flutG.gain.value = 0.00009;
    wow.connect(wowG).connect(this.tape.delayTime);
    flut.connect(flutG).connect(this.tape.delayTime);
    wow.start();
    flut.start();
    this.master = c.createGain();
    this.master.gain.value = this.volume;
    // --- the room: what the mic hears comes back off the walls. Convolution
    // with real impulse responses recorded in rooms like these (downloaded,
    // see AUDIO_CREDITS.md); two convolvers so one room can fade into the next
    this.pre = c.createGain();
    this.input.connect(this.pre);
    this.verbIn = c.createGain();
    this.verbIn.gain.value = 0;
    this.input.connect(this.verbIn);
    this.verbs = [];
    for (let i = 0; i < 2; i++) {
      const cv = c.createConvolver();
      cv.normalize = true;
      const g = c.createGain();
      g.gain.value = 0;
      this.verbIn.connect(cv).connect(g).connect(this.pre);
      this.verbs.push({ cv, g, id: null });
    }
    this.verbK = 0;
    this.verbId = null;
    this.pre.connect(hp).connect(lp).connect(pres).connect(comp).connect(makeup).connect(sat).connect(this.tape).connect(this.master);
    this.master.connect(c.destination);
    // tape bus (hiss etc.) bypasses the mic but goes through the tape
    this.tapeBus = c.createGain();
    this.tapeBus.connect(this.tape);
    // ui bus (dry)
    this.ui = c.createGain();
    this.ui.connect(this.master);
    this.comp = comp;
    this.lp = lp;
    this.enabled = true;
  }

  /** the room the mic is in: an impulse response id (see the manifest's ir_*)
   *  and how much of it comes back; a room without one is dry */
  space(id, wet, tc = 0.7) {
    if (!this.enabled || !this.verbs) return;
    const c = this.ctx, t = c.currentTime;
    if (!id || !this.has(id)) {
      this.verbIn.gain.setTargetAtTime(0, t, tc);
      return;
    }
    if (id !== this.verbId) {
      // the idle convolver takes the new room and fades in over the old one
      const k = this.verbs[this.verbK].id === null ? this.verbK : 1 - this.verbK;
      const nv = this.verbs[k], ov = this.verbs[1 - k];
      if (nv.id !== id) {
        // (the first listed recording is the chosen one; decodes finish in any order)
        const first = this.manifest && this.manifest[id] && this.manifest[id][0];
        const buf = (first && this._pick(id, undefined, first.file)) || this._pick(id, 0);
        nv.cv.buffer = buf;
        nv.id = id;
        // normalize = true leaves a long recording louder than a short one
        // (the browser scales by RMS power: 0.00125 * 44100 / rate / power,
        // so the tail's energy grows with its length). Undo that, so that a
        // room's wet is its echo's level against the dry sound (0.1 = -20 dB)
        const E = buf ? Math.pow((0.00125 * 44100) / buf.sampleRate, 2) * buf.length : 1;
        nv.cal = 1 / Math.sqrt(Math.max(E, 1e-4));
      }
      nv.g.gain.setTargetAtTime(nv.cal || 1, t, tc);
      if (ov !== nv) ov.g.gain.setTargetAtTime(0, t, tc);
      this.verbK = k;
      this.verbId = id;
    }
    this.verbIn.gain.setTargetAtTime(wet, t, tc);
  }

  setVolume(v) {
    this.volume = v;
    if (this.master) this.master.gain.setTargetAtTime(v, this.ctx.currentTime, 0.05);
  }

  async loadManifest(assets) {
    try {
      this.manifest = await assets.json('audio/manifest.json');
    } catch (e) {
      console.warn('audio manifest missing', e);
      this.manifest = {};
    }
  }

  has(id) {
    return this.buffers.has(id) && this.buffers.get(id).length > 0;
  }

  async load(ids, assets) {
    if (!this.ctx) return;
    const jobs = [];
    for (const id of ids) {
      if (this.buffers.has(id)) continue;
      const list = this.manifest[id];
      if (!list) continue;
      this.buffers.set(id, []);
      for (const e of list) {
        jobs.push(
          assets
            .arrayBuffer(`audio/${e.file}.${this.ext}`)
            .then((ab) => this.ctx.decodeAudioData(ab))
            .then((buf) => {
              buf._meta = e;
              this.buffers.get(id).push(buf);
            })
            .catch((err) => console.warn('audio', id, err))
        );
      }
    }
    await Promise.all(jobs);
  }

  _pick(id, variant, file) {
    const list = this.buffers.get(id);
    if (!list || !list.length) return null;
    // one exact recording (variants decode in any order, so not by index)
    if (file) return list.find((b) => b._meta && b._meta.file === file) || null;
    if (variant !== undefined) return list[variant % list.length];
    // avoid immediate repeats
    let i = Math.floor(Math.random() * list.length);
    if (list.length > 1 && list._last === i) i = (i + 1) % list.length;
    list._last = i;
    return list[i];
  }

  /** non-positional one-shot (heard by the mic) */
  play(id, opts = {}) {
    if (!this.enabled) return null;
    const buf = this._pick(id, opts.variant, opts.file);
    if (!buf) return null;
    const c = this.ctx;
    const src = c.createBufferSource();
    src.buffer = buf;
    src.playbackRate.value = (opts.rate || 1) * (1 + (Math.random() - 0.5) * (opts.pitchVar ?? 0.06));
    const g = c.createGain();
    g.gain.value = (opts.gain ?? 1) * (buf._meta.gain_hint ?? 1);
    let node = src.connect(g);
    if (opts.lowpass) {
      const f = c.createBiquadFilter();
      f.type = 'lowpass';
      f.frequency.value = opts.lowpass;
      node = node.connect(f);
    }
    node.connect(opts.bus === 'ui' ? this.ui : opts.bus === 'tape' ? this.tapeBus : this.input);
    src.start(c.currentTime + (opts.delay || 0), opts.offset || 0);
    return { src, gain: g };
  }

  /** positional one-shot at map coordinates (wrap-aware) */
  play3D(id, x, y, z, opts = {}) {
    if (!this.enabled) return null;
    const buf = this._pick(id, opts.variant, opts.file);
    if (!buf) return null;
    const c = this.ctx;
    const src = c.createBufferSource();
    src.buffer = buf;
    src.playbackRate.value = (opts.rate || 1) * (1 + (Math.random() - 0.5) * (opts.pitchVar ?? 0.06));
    const v = this._voice(x, y, z, opts);
    src.connect(v.in);
    v.gain.gain.value = (opts.gain ?? 1) * (buf._meta.gain_hint ?? 1);
    src.start(c.currentTime + (opts.delay || 0));
    src.onended = () => {
      this.voices.delete(v);
      try {
        v.out.disconnect();
      } catch (e) {
        /* */
      }
    };
    v.src = src;
    this._updateVoice(v, true);
    return v;
  }

  _voice(x, y, z, opts) {
    const c = this.ctx;
    const gain = c.createGain();
    const occ = c.createBiquadFilter();
    occ.type = 'lowpass';
    occ.frequency.value = 20000;
    const occG = c.createGain();
    const pan = c.createPanner();
    pan.panningModel = opts.hrtf === false ? 'equalpower' : 'HRTF';
    pan.distanceModel = 'inverse';
    pan.refDistance = opts.ref ?? 1.5;
    pan.rolloffFactor = opts.rolloff ?? 1.15;
    pan.maxDistance = 200;
    // (a voice through a small speaker: a radio, a phone's earpiece)
    let head = gain;
    if (opts.radio) {
      const hp = c.createBiquadFilter();
      hp.type = 'highpass';
      hp.frequency.value = 520;
      hp.Q.value = 0.9;
      const lp = c.createBiquadFilter();
      lp.type = 'lowpass';
      lp.frequency.value = 2700;
      lp.Q.value = 1.2;
      head = gain.connect(hp).connect(lp);
    }
    head.connect(occ).connect(occG).connect(pan).connect(this.input);
    const v = { x, y, z, in: gain, gain, occ, occG, pan, out: pan, occK: 0, muffle: opts.muffle || 0 };
    this.voices.add(v);
    return v;
  }

  _updateVoice(v, immediate = false) {
    const L = this.listener;
    const S = this.level ? this.level.size : 1e9;
    const wrap = this.level ? this.level.wrap : false;
    const dx = wrap ? wrapDelta(L.x, v.x, S) : v.x - L.x;
    const dz = wrap ? wrapDelta(L.z, v.z, S) : v.z - L.z;
    const t = this.ctx.currentTime;
    const tc = immediate ? 0.001 : 0.08;
    const px = L.x + dx, pz = L.z + dz;
    // (an audio param throws on NaN, and a throw here would stop the game:
    // a sound with no good position keeps the last one it had)
    if (Number.isFinite(px) && Number.isFinite(v.y) && Number.isFinite(pz)) {
      v.pan.positionX.setTargetAtTime(px, t, tc);
      v.pan.positionY.setTargetAtTime(v.y, t, tc);
      v.pan.positionZ.setTargetAtTime(pz, t, tc);
    }
    if (this.level && !v.fixedOcc && (immediate || v.needsOcc)) {
      const walls = this.level.grid.wallsBetween(L.x, L.z, L.x + dx, L.z + dz, 4);
      v.occK = Number.isFinite(walls) ? walls : 0;
      v.needsOcc = false;
    }
    // walls between and any muffling asked for: a fraction (a muffle of 0.35,
    // a recorder in a cupboard) falls between two steps of the table
    const k = Math.max(0, Math.min((v.occK || 0) + (v.muffle || 0), 4));
    const i = Math.min(Math.floor(k), 3), f = k - i;
    const freq = OCC_FREQ[i] * Math.pow(OCC_FREQ[i + 1] / OCC_FREQ[i], f);
    const g = OCC_GAIN[i] + (OCC_GAIN[i + 1] - OCC_GAIN[i]) * f;
    v.occ.frequency.setTargetAtTime(freq, t, immediate ? 0.001 : 0.15);
    v.occG.gain.setTargetAtTime(g, t, immediate ? 0.001 : 0.15);
  }

  /** looping bed (2D) with smooth gain control */
  loop(name, id, opts = {}) {
    if (!this.enabled) return null;
    if (this.loops.has(name)) return this.loops.get(name);
    const buf = this._pick(id, opts.variant, opts.file);
    if (!buf) return null;
    const c = this.ctx;
    const src = c.createBufferSource();
    src.buffer = buf;
    src.loop = true;
    // decoders that keep MP3 priming/padding: loop only the real samples
    const real = buf._meta && buf._meta.duration;
    if (real && buf.duration > real + 0.01) {
      src.loopStart = Math.min(1105 / buf.sampleRate, buf.duration - real);
      src.loopEnd = src.loopStart + real;
    }
    src.playbackRate.value = opts.rate || 1;
    const g = c.createGain();
    g.gain.value = 0;
    const hint = buf._meta.gain_hint ?? 1;
    let node = src.connect(g);
    if (opts.lowpass) {
      const f = c.createBiquadFilter();
      f.type = 'lowpass';
      f.frequency.value = opts.lowpass;
      node = node.connect(f);
      g._lp = f;
    }
    if (opts.pos) {
      const v = this._voice(opts.pos[0], opts.pos[1], opts.pos[2], opts);
      node.connect(v.in);
      g._voice = v;
    } else node.connect(opts.bus === 'tape' ? this.tapeBus : this.input);
    src.start(c.currentTime, (src.loopStart || 0) + Math.random() * (real || buf.duration));
    const h = {
      src,
      g,
      hint,
      set: (v, tc = 0.3) => g.gain.setTargetAtTime(v * hint, c.currentTime, tc),
      rate: (r, tc = 0.3) => src.playbackRate.setTargetAtTime(r, c.currentTime, tc),
      move: (x, y, z) => {
        if (g._voice) {
          g._voice.x = x;
          g._voice.y = y;
          g._voice.z = z;
        }
      },
      stop: (fade = 0.5) => {
        g.gain.setTargetAtTime(0, c.currentTime, fade / 3);
        src.stop(c.currentTime + fade + 0.1);
        this.loops.delete(name);
        if (g._voice) this.voices.delete(g._voice);
      },
    };
    h.set(opts.gain ?? 1, opts.fadeIn ?? 0.5);
    this.loops.set(name, h);
    return h;
  }

  getLoop(name) {
    return this.loops.get(name);
  }

  stopAll(fade = 0.3) {
    for (const h of [...this.loops.values()]) h.stop(fade);
    for (const v of this.voices) {
      try {
        if (v.src) v.src.stop();
      } catch (e) {
        /* */
      }
    }
    this.voices.clear();
  }

  entityStep(x, z, run, y = 0) {
    this.play3D('entity_step', x, y + 0.2, z, { gain: run ? 1.0 : 0.55, ref: 2.5, rate: run ? 1 : 0.85 });
  }

  /** duck everything briefly (camera AGC reacting to a loud sound) */
  duck(amount = 0.5, time = 0.6) {
    if (!this.master) return;
    const t = this.ctx.currentTime;
    this.master.gain.cancelScheduledValues(t);
    this.master.gain.setValueAtTime(this.volume * amount, t);
    this.master.gain.setTargetAtTime(this.volume, t + 0.05, time);
  }

  update(dt, cam, yaw) {
    if (!this.enabled) return;
    const c = this.ctx;
    const L = this.listener;
    L.x = cam.position.x;
    L.y = cam.position.y;
    L.z = cam.position.z;
    const l = c.listener;
    const t = c.currentTime;
    const fx = -Math.sin(yaw), fz = -Math.cos(yaw);
    if (l.positionX) {
      l.positionX.setTargetAtTime(L.x, t, 0.02);
      l.positionY.setTargetAtTime(L.y, t, 0.02);
      l.positionZ.setTargetAtTime(L.z, t, 0.02);
      l.forwardX.setTargetAtTime(fx, t, 0.02);
      l.forwardY.setTargetAtTime(0, t, 0.02);
      l.forwardZ.setTargetAtTime(fz, t, 0.02);
      l.upX.value = 0;
      l.upY.value = 1;
      l.upZ.value = 0;
    } else {
      l.setPosition(L.x, L.y, L.z);
      l.setOrientation(fx, 0, fz, 0, 1, 0);
    }
    this.occT -= dt;
    const doOcc = this.occT <= 0;
    if (doOcc) this.occT = 0.12;
    for (const v of this.voices) {
      if (doOcc) v.needsOcc = true;
      this._updateVoice(v);
    }
  }
}

/** loudness helper: dB to gain */
export const db = (x) => Math.pow(10, x / 20);
export { clamp };
