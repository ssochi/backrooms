// Game: owns every system, runs the frame loop, pause / notes / ending.
import * as THREE from 'three';
import { Input } from '../core/input.js';
import { Assets } from '../core/assets.js';
import { Renderer } from '../render/renderer.js';
import { Materials } from '../render/materials.js';
import { Level } from '../world/level.js';
import { Props } from '../world/props.js';
import { Player, CameraRig } from '../player/player.js';
import { TallOne } from '../ai/tallone.js';
import { AudioEngine } from '../audio/audio.js';
import { Soundscape, LEVEL0_SOUNDS } from '../audio/soundscape.js';
import { Chapter1 } from './chapter1.js';
import { UI } from './ui.js';
import { NoteReader } from './notes.js';
import { STRINGS } from './strings.js';
import { clamp } from '../core/util.js';

export class Game {
  constructor() {
    this.canvas = document.getElementById('view');
    this.ui = new UI();
    this.renderer = new Renderer(this.canvas);
    this.renderer.onResize = (vp) => this.ui.layout(vp);
    this.ui.layout(this.renderer.cssViewport);
    this.cam = this.renderer.cam;
    this.input = new Input(this.canvas);
    this.assets = new Assets();
    this.mats = new Materials();
    this.audio = new AudioEngine();
    this.scene = new THREE.Scene();
    this.camera = new THREE.PerspectiveCamera(52, 4 / 3, 0.04, 80);
    this.rig = new CameraRig(this.camera);
    this.camera.userData.baseFov = this.rig.baseFov;
    this.camera.userData.zoomFov = this.rig.zoomFov;
    // notes are picked up and held in front of the lens (rendered in the
    // renderer's overlay pass so the page never clips into a wall)
    this.reader = new NoteReader(this.camera, this.renderer.overlay);
    this.reading = null; // { id, transcript }
    this.state = 'boot';
    this.time = 0;
    this.last = performance.now();
    this.paused = false;
    this.modal = null;
    this.debug = new URLSearchParams(location.search).has('debug');
    this.applySettings(this.ui.settings);
    this.ui.onSettings = (s) => this.applySettings(s);
    this.ui.onLang = (l) => {
      if (this.props) this.props.writeNotes(l, STRINGS);
      if (this.reading && this.reading.transcript) this.ui.note(this.reading.id);
    };
    this.input.onLockChange = (locked) => {
      if (!locked && this.state === 'play' && !this.paused && !this.input.lockFailed) {
        if (this.modal) this.closeNote();
        this.pause();
      }
    };
    window.addEventListener('keydown', (e) => this._key(e));
    window.addEventListener('wheel', (e) => {
      if (this.modal) this._scrollNote(e.deltaY);
    }, { passive: true });
    this._wireMenus();
  }

  applySettings(s) {
    this.input.sensitivity = s.sensitivity;
    this.input.invertY = s.invertY;
    this.audio.setVolume(s.volume);
    // a trace of fill so the nearest walls survive a blackout (it only reaches
    // a few metres, see extraAt); real darkness stays dark
    this.mats.shared.uExtraLight.value = 0.0012 + s.brightness * 0.004;
    this.cam.mVHS.uniforms.uBlack.value = 0.035 + s.brightness * 0.03;
    this.cam.mAdapt.uniforms.uTarget.value = 0.26 + s.brightness * 0.1;
  }

  async load() {
    const a = this.assets;
    a.onProgress = (d, t) => this.ui.boot(t ? d / t : 0);
    const tex = (p, o) => a.texture(p, o);
    const T = this.mats.surfaceTex;
    const aniso = Math.min(8, this.renderer.gl.capabilities.getMaxAnisotropy());
    const texJobs = Promise.all([
      tex('textures/l0_carpet_albedo.jpg', { srgb: true, repeat: true, aniso }).then((t) => (T.floor.albedo = t)),
      tex('textures/l0_carpet_normal.jpg', { repeat: true, aniso }).then((t) => (T.floor.normal = t)),
      tex('textures/l0_wall_albedo.jpg', { srgb: true, repeat: true, aniso }).then((t) => (T.wall.albedo = t)),
      tex('textures/l0_wall_normal.jpg', { repeat: true, aniso }).then((t) => (T.wall.normal = t)),
      tex('textures/l0_ceiling_albedo.jpg', { srgb: true, repeat: true, aniso }).then((t) => (T.ceiling.albedo = t)),
      tex('textures/grime.jpg', { repeat: true }).then((t) => (T.grime = t)),
    ]);
    const manifestJob = this.audio.loadManifest(a);
    await texJobs;
    this.level = new Level('level0');
    await this.level.load(a, this.mats);
    this.scene.add(this.level.root);
    this.props = new Props(this.level, this.mats, a);
    await this.props.load();
    this.props.build();
    await this.props.writeNotes(this.ui.lang, STRINGS);
    this.scene.add(this.props.root);
    this.entity = new TallOne(this.level, this.mats, a, this.audio);
    await this.entity.load();
    this.scene.add(this.entity.root);
    this.player = new Player(this.level);
    this.chapter = new Chapter1(this);
    this.entity.onCapture = () => this.chapter.capture();
    await manifestJob;
    this.ui.setAudioManifest(this.audio.manifest);
    this.soundscape = new Soundscape(this.audio, this.level);
    this.audio.level = this.level;
    // warm up shaders
    const sp = this.level.feature('spawn');
    this.player.spawn(sp.pos[0], sp.pos[1], sp.yaw + Math.PI);
    this.rig.update(0.016, this.player);
    this._updateWorld(0.016);
    this.renderer.gl.compile(this.scene, this.camera);
    this.state = 'title';
  }

  _wireMenus() {
    const $ = (id) => document.getElementById(id);
    $('b-play').onclick = () => this.startGame();
    $('b-lang').onclick = () => this.ui.setLang(this.ui.lang === 'zh' ? 'en' : 'zh');
    $('b-settings').onclick = () => {
      this._settingsBack = 'title';
      this.ui.show('settings');
    };
    $('b-credits').onclick = () => this.ui.show('credits');
    $('c-back').onclick = () => this.ui.show('title');
    $('s-back').onclick = () => this.ui.show(this._settingsBack || 'title');
    $('p-resume').onclick = () => this.resume();
    $('p-settings').onclick = () => {
      this._settingsBack = 'pause';
      this.ui.show('settings');
    };
    $('p-restart').onclick = () => {
      this.reader.drop();
      this.resume();
      this.chapter.restoreCheckpoint();
      this.ui.osd('tl', '▶ ' + this.ui.s.playOsd, 2500);
    };
    $('p-quit').onclick = () => this.toTitle();
    $('note').onclick = () => (this.reading ? this._toggleTranscript() : this.closeNote());
    $('view').addEventListener('click', () => {
      if (this.state === 'play' && this.paused && !this.modal && this.ui.current !== 'pause') this.resume();
    });
  }

  _key(e) {
    if (this.state !== 'play') return;
    if (this.modal && (e.code === 'KeyE' || e.code === 'Escape')) {
      e.preventDefault();
      this.closeNote();
      return;
    }
    if (this.modal) {
      // the pointer is locked, so the wheel and W/S keys scroll the page
      const k = { KeyW: -1, ArrowUp: -1, KeyS: 1, ArrowDown: 1, PageUp: -4, PageDown: 4 }[e.code];
      if (k) this._scrollNote(k * 40);
      return;
    }
    if (this.reading && !this.paused && e.code === 'KeyQ') {
      this._toggleTranscript();
      return;
    }
    if (e.code === 'Escape' || e.code === 'KeyP') {
      if (this.paused) this.resume();
      else this.pause();
    }
  }

  /** typed transcript of the note being held (Q) */
  _toggleTranscript() {
    const r = this.reading;
    if (!r) return;
    r.transcript = !r.transcript;
    if (r.transcript) this.ui.note(r.id, true);
    else this.ui.hideAll();
  }

  _scrollNote(dy) {
    const paper = document.querySelector('#note .paper');
    if (paper) paper.scrollTop += dy;
  }

  showTitle() {
    this.state = 'title';
    this.ui.show('title');
  }

  async startGame() {
    // pointer lock and the AudioContext both need the Play click's user
    // activation, so ask for them before anything is awaited
    this.input.requestLock(true);
    const audioReady = this.audio.init();
    await audioReady;
    this.audio.setVolume(this.ui.settings.volume);
    // decode the sounds (fast; manifest already fetched)
    this.ui.show('boot');
    this.ui.boot(0);
    const before = this.assets.done, total0 = this.assets.total;
    this.assets.onProgress = (d, t) => this.ui.boot(t - total0 > 0 ? (d - before) / (t - total0) : 1);
    await this.audio.load(LEVEL0_SOUNDS, this.assets);
    this.ui.hideAll();
    this.audio.play('vcr_insert', { gain: 0.8, bus: 'ui' });
    this.state = 'play';
    this.paused = false;
    this.input.enabled = true;
    if (!this.input.locked) this.input.requestLock();
    this.cam.resetExposure = true;
    this.chapter = new Chapter1(this);
    this.entity.onCapture = () => this.chapter.capture();
    this.chapter.start();
  }

  pause() {
    if (this.state !== 'play' || this.paused) return;
    this.paused = true;
    this.input.exitLock();
    if (this.reading) this.reading.transcript = false;
    this.ui.readHint('');
    this.ui.show('pause');
    this.ui.osd('tl', '‖ ' + this.ui.s.pauseOsd, 0);
    if (this.audio.ctx) this.audio.ctx.suspend();
  }

  resume() {
    if (!this.paused) return;
    this.paused = false;
    this.ui.hideAll();
    this.ui.osd('tl', '▶ ' + this.ui.s.playOsd, 2000);
    this.input.requestLock();
    if (this.audio.ctx) this.audio.ctx.resume();
    this.last = performance.now();
  }

  toTitle() {
    this.reader.drop();
    this.paused = false;
    this.audio.stopAll(0.1);
    if (this.soundscape) {
      this.soundscape.started = false;
      this.soundscape.humSlots = [];
    }
    if (this.audio.ctx) this.audio.ctx.resume();
    this.ui.osd('tl', '', 1);
    this.input.exitLock();
    this.cam.mCamera.uniforms.uFade.value = 0;
    this.cam.mVHS.uniforms.uNoSignal.value = 0;
    this.showTitle();
  }

  /** pick a note up: the sheet comes off the floor / desk into the hands */
  openNote(id, onClose) {
    const sheet = this.props.notes[id];
    if (!sheet || !sheet.ready || this.reader.active) {
      // no 3D page (fonts failed?): the typed page
      this.modal = { id, onClose };
      this.ui.note(id);
      return;
    }
    const p = this.player;
    this.reading = { id, transcript: false };
    p.frozen = true;
    p.lampWhileFrozen = true;
    this.reader.open(sheet, () => {
      // back where it lay (or dropped by a capture / quit / restart)
      p.frozen = false;
      p.lampWhileFrozen = false;
      p.zoomHold = null;
      this.rig.reach = 0;
      if (this.reading && this.reading.transcript && this.ui.current === 'note') this.ui.hideAll();
      this.reading = null;
      this.ui.readHint('');
      if (onClose) onClose();
    });
  }

  closeNote() {
    if (!this.modal) return;
    const m = this.modal;
    this.modal = null;
    this.ui.hideAll();
    if (m.onClose) m.onClose();
    if (!this.input.locked) this.input.requestLock();
  }

  ending() {
    this.state = 'ending';
    this.input.exitLock();
    const s = this.ui.s;
    this.ui.card(s.endCard);
    setTimeout(() => this.ui.card(s.endChapter + '\n\n' + s.thanks), 14000);
    setTimeout(() => this.toTitle(), 19000);
  }

  /** is a world point (map coords) visible in the camera frustum? */
  isOnScreen(x, y, z) {
    const S = this.level.size;
    const ox = Math.round((this.player.x - x) / S) * S;
    const oz = Math.round((this.player.z - z) / S) * S;
    const v = new THREE.Vector3(x + ox, y, z + oz).project(this.camera);
    return v.z < 1 && Math.abs(v.x) < 0.92 && Math.abs(v.y) < 0.92;
  }

  _updateWorld(dt) {
    const p = this.player;
    this.level.updateWrap(p.x, p.z);
    this.props.updateWrap(p.x, p.z);
    this.entity.updateTransform(p.x, p.z);
    const sh = this.mats.shared;
    sh.uCamPos.value.copy(this.camera.position);
    sh.uTime.value = this.time;
    sh.uLampPos.value.copy(this.rig.lampPos);
    sh.uLampDir.value.copy(this.rig.lampDir);
    const bat = p.battery;
    const flick = bat < 0.15 ? (Math.random() < 0.08 ? 0.3 : 1) : 1;
    sh.uLamp.value.z = p.lampOn ? 7.5 * clamp(0.45 + bat * 0.8, 0, 1) * flick : 0;
    this._autofocus(dt);
    // fog colour follows the light where the camera stands (no light, no haze)
    const lit = clamp(this.level.lights.sample(p.x, p.z), 0, 1.2);
    this._fogLit = this._fogLit == null ? lit : this._fogLit + (lit - this._fogLit) * Math.min(1, dt * 3);
    sh.uFogColor.value.setRGB(0.42, 0.38, 0.22).multiplyScalar(this._fogLit);
  }

  /** camcorder autofocus: lens focus (in dioptres) chases the subject with a
   *  slightly underdamped spring, so it hunts a little after big jumps; the
   *  blur is the dioptre error scaled by focal length (zoom). */
  _autofocus(dt) {
    const cam = this.camera;
    const f = this._fwd || (this._fwd = new THREE.Vector3());
    f.set(0, 0, -1).applyQuaternion(cam.quaternion);
    const S = this.level.size;
    const cx = ((cam.position.x % S) + S) % S, cz = ((cam.position.z % S) + S) % S;
    const h = Math.hypot(f.x, f.z);
    let d = 30;
    if (h > 0.05) d = Math.min(d, this.level.grid.ray(cx, cz, f.x / h, f.z / h, 30) / h);
    if (f.y < -0.02) d = Math.min(d, cam.position.y / -f.y);
    else if (f.y > 0.02) d = Math.min(d, (this.level.wallH - cam.position.y) / f.y);
    if (this.entity && this.entity.state !== 'hidden' && this.isOnScreen(this.entity.x, 1.8, this.entity.z)) {
      const e = this.entity;
      const ed = Math.hypot(e.x - cx, e.z - cz);
      if (ed < d) d = ed;
    }
    // a page held up to the lens is the subject (closer than any wall)
    const rd = this.reader.active && this.reader.state !== 'lower' ? this.reader.focusDist : 0;
    if (rd > 0) d = rd;
    const target = 1 / Math.max(rd > 0 ? 0.12 : 0.25, d);
    const af = this._af || (this._af = { D: target, v: 0 });
    const w = 8.5, zeta = 0.5;
    af.v += (w * w * (target - af.D) - 2 * zeta * w * af.v) * dt;
    af.D += af.v * dt;
    const zoom = this.player ? this.player.zoom : 0;
    // (macro penalty: the lens can't focus closer than ~0.6 m, except on a
    // page brought up to it, where the camcorder's macro mode kicks in)
    const macro = rd > 0 ? 0 : Math.max(0, target - 1.6) * 0.8;
    const blur = Math.abs(af.D - target) * 0.9 * (1 + zoom * 5.5) + macro;
    this.cam.mCamera.uniforms.uDefocus.value = Math.min(2.2, blur);
  }

  frame(now) {
    const dt = Math.min(0.05, Math.max(0.001, (now - this.last) / 1000));
    this.last = now;
    this.time += dt;
    if (this.state === 'play' && !this.paused && !this.modal) {
      const p = this.player;
      this.chapter.update(dt);
      const reader = this.reader;
      if (reader.active) {
        // the page takes the mouse; E puts it back down
        reader.handleInput(dt, this.input);
        if (reader.state !== 'lower' && this.input.hit('KeyE')) {
          reader.close();
          this.audio.play('paper_pickup', { gain: 0.45, variant: 1 });
        }
        p.zoomHold = reader.active ? reader.zoomWanted : null;
      }
      p.update(dt, this.input, { batterySeconds: 540 });
      if (p.lampToggled) {
        p.lampToggled = false;
        this.audio.play(p.lampOn ? 'cam_light_on' : 'cam_light_off', { gain: 0.6, bus: 'ui' });
      }
      this.rig.reach = reader.reach;
      this.rig.update(dt, p);
      reader.update(dt, this.time);
      this.ui.readHint(reader.state === 'hold' ? this.ui.s.readHint : '');
      this.entity.update(dt, p, this.chapter.entityCtx || {});
      this.level.lights.update(dt, p.x, p.z);
      this.props.update(dt);
      this.soundscape.update(dt, p, this.level.lights);
      p.fear = this.soundscape.fear;
      // interaction
      const fwd = new THREE.Vector3(0, 0, -1).applyQuaternion(this.camera.quaternion);
      const it = p.frozen ? null : this.props.pick(this.camera.position, fwd, p.x, p.z);
      this.ui.prompt(it ? `E  ${this.ui.s[it.prompt] || ''}` : '');
      if (it && this.input.hit('KeyE')) this.chapter.interact(it);
      this.ui.battery(p.battery, p.lampOn);
      this.audio.update(dt, this.camera, this.rig.yawS.v);
      this.cam.blurVec.copy(this.rig.blur);
    } else if (this.state === 'play' && this.modal) {
      this.cam.blurVec.set(0, 0);
    } else if (this.state === 'title' || this.state === 'ending') {
      // idle camera drifting in the spawn hall behind the menu
      if (this.player) {
        this.player.yaw += dt * 0.03;
        this.rig.update(dt, this.player);
      }
    }
    this.ui.update(dt);
    if (this.level && this.player && this.entity) {
      this._updateWorld(dt);
      if (!this.paused) this.renderer.render(this.scene, this.camera, dt);
    }
    this.input.endFrame();
  }

  /** manual stepping for automated tests (?manual) */
  step(n = 1, dt = 1 / 60) {
    for (let i = 0; i < n; i++) {
      this.last = performance.now() - dt * 1000;
      this.frame(performance.now());
    }
  }

  run() {
    if (new URLSearchParams(location.search).has('manual')) return;
    const loop = (t) => {
      try {
        this.frame(t);
      } catch (e) {
        console.error(e);
        this.ui.error(String(e.stack || e));
      }
      requestAnimationFrame(loop);
    };
    requestAnimationFrame(loop);
  }
}
