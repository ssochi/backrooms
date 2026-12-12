// Game: owns every system, runs the frame loop, pause / notes / ending.
import * as THREE from 'three';
import { Input } from '../core/input.js';
import { Assets } from '../core/assets.js';
import { Renderer } from '../render/renderer.js';
import { Materials } from '../render/materials.js';
import { Zone } from '../world/zone.js';
import { World } from '../world/world.js';
import { Sandbox } from './sandbox.js';
import { Props } from '../world/props.js';
import { Player, CameraRig } from '../player/player.js';
import { TallOne } from '../ai/tallone.js';
import { AudioEngine } from '../audio/audio.js';
import { Soundscape, LEVEL0_SOUNDS, ZONE_SOUNDS } from '../audio/soundscape.js';
import { Chapter1 } from './chapter1.js';
import { LobbyChapter } from './lobby.js';
import { A2Chapter } from './a2.js';
import { StoreChapter } from './store.js';
import { GalleryChapter } from './gallery.js';
import { HouseChapter } from './house.js';
import { PitsChapter } from './pits.js';
import { CopyChapter } from './copy.js';
import { UI } from './ui.js';
import { NoteReader } from './notes.js';
import { STRINGS } from './strings.js';
import { clamp } from '../core/util.js';

/** the haze's colour in the lit yellow rooms (zones may tint their own) */
const FOG_TINT = [0.42, 0.38, 0.22];

// the places of the tape, in order (the save and the test menu)
const PLACES = ['store', 'lobby', 'a2', 'gallery', 'house', 'pits', 'copy'];

export class Game {
  constructor() {
    this.canvas = document.getElementById('view');
    this.ui = new UI();
    try {
      this.renderer = new Renderer(this.canvas);
    } catch (e) {
      // no WebGL 2 (acceleration off, blocklisted GPU, remote desktop...)
      this.ui.fatal(this.ui.s.noWebGL, e);
      throw e;
    }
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
    this.world = new World(this);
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
      if (locked && this.paused && this._resumeWanted) this._finishResume();
      else if (!locked && this.state === 'play' && !this.paused && !this.input.lockFailed) {
        if (this.modal) this.closeNote();
        this.pause();
      }
    };
    // a refused lock while resuming: in a frame that forbids the lock, play on
    // with drag-to-look; otherwise wait for the next click
    this.input.onLockRefused = () => {
      this._lockAnswered = true;
      if (this.paused && this._resumeWanted && this.input.lockUnavailable) this._finishResume();
    };
    window.addEventListener('keydown', (e) => this._key(e));
    // the wheel must not scroll the page the game is embedded in
    window.addEventListener('wheel', (e) => {
      if (this.state !== 'play' || this.paused) return;
      e.preventDefault();
      if (this.modal) this._scrollNote(e.deltaY);
    }, { passive: false });
    // focus elsewhere (the chat, another window, another tab): stop the tape
    const away = () => {
      if (this.state !== 'play' || this.paused) return;
      if (this.modal) this.closeNote();
      this.pause();
    };
    window.addEventListener('blur', away);
    document.addEventListener('visibilitychange', () => {
      if (document.hidden) away();
    });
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
    this.mats.aniso = Math.min(8, this.renderer.gl.capabilities.getMaxAnisotropy());
    const texJobs = Promise.all([tex('textures/grime.jpg', { repeat: true }).then((t) => (T.grime = t))]);
    const manifestJob = this.audio.loadManifest(a);
    await texJobs;
    // the zone to play: the tape starts in the store (the prologue), any
    // zone with ?zone=<id>
    const q = new URLSearchParams(location.search);
    const zoneId = q.get('zone') || 'store';
    this.startZone = zoneId;
    this.urlZone = zoneId;
    // the stair at the end of Level 0 goes on down to A2 (?noa2: the tape
    // ends at its door, as it did before A2 was built)
    this.devA2 = !q.has('noa2');
    this.story = ['l0_v1', 'lobby', 'a2', 'store', 'gallery', 'house', 'pits', 'copy'].includes(zoneId);
    this.lobby = zoneId === 'lobby';
    this.level = new Zone(zoneId);
    await this.level.load(a, this.mats);
    this.scene.add(this.level.root);
    if (this.story) {
      this.props = new Props(this.level, this.mats, a);
      await this.props.load();
      this.props.build();
      await this.props.ready;
      await this.props.writeNotes(this.ui.lang, STRINGS);
    } else this.props = Props.empty();
    this.scene.add(this.props.root);
    this.entity = new TallOne(this.level, this.mats, a, this.audio);
    await this.entity.load();
    this.scene.add(this.entity.root);
    this.player = new Player(this.level);
    this.chapter = this._makeChapter();
    this.entity.onCapture = () => this.chapter.capture();
    await manifestJob;
    this.ui.setAudioManifest(this.audio.manifest);
    this.soundscape = new Soundscape(this.audio, this.level);
    this.audio.level = this.level;
    // warm up shaders
    const sp = this.level.feature('spawn') || { pos: [this.level.W / 2, this.level.D / 2], yaw: 0 };
    this.player.spawn(sp.pos[0], sp.pos[sp.pos.length - 1], this._spawnYaw(sp));
    this.rig.update(0.016, this.player);
    this._updateWorld(0.016);
    this.renderer.gl.compile(this.scene, this.camera);
    await this._warmUp();
    this.state = 'title';
  }

  /** upload every texture and draw everything once behind the loading bar, so
   *  the first look around does not stall on lightmap decodes */
  async _warmUp() {
    if (this.renderer.norender) return;
    const gl = this.renderer.gl;
    const texs = new Set();
    const add = (v) => {
      if (v && v.isTexture && !v.isRenderTargetTexture) texs.add(v);
    };
    const flip = [];
    this.scene.traverse((o) => {
      flip.push([o, o.visible, o.frustumCulled]);
      o.visible = true;
      o.frustumCulled = false;
      const mats = o.material ? (Array.isArray(o.material) ? o.material : [o.material]) : [];
      for (const m of mats) {
        if (m.uniforms) for (const k in m.uniforms) add(m.uniforms[k].value);
        for (const k of ['map', 'normalMap', 'aoMap', 'emissiveMap', 'roughnessMap', 'alphaMap']) add(m[k]);
      }
    });
    let i = 0;
    for (const t of texs) {
      gl.initTexture(t);
      if (++i % 6 === 0) await new Promise((r) => setTimeout(r, 0));
    }
    try {
      if (!this.renderer.nopost) this.cam.renderScene(this.scene, this.camera, this.renderer.overlay);
    } finally {
      for (const [o, v, f] of flip) {
        o.visible = v;
        o.frustumCulled = f;
      }
    }
  }

  _wireMenus() {
    const $ = (id) => document.getElementById(id);
    // PLAY starts the tape where the page says (the store); CONTINUE at the
    // start of the last place you reached
    $('b-play').onclick = () => {
      this.startZone = this.urlZone || 'store';
      this.startGame();
    };
    $('b-continue').onclick = () => {
      const z = this._savedZone();
      if (!z) return;
      this.startZone = z;
      this.startGame();
    };
    $('b-lang').onclick = () => {
      this.ui.setLang(this.ui.lang === 'zh' ? 'en' : 'zh');
      this._refreshContinue();
    };
    // the continue button follows the save whenever the title comes up
    const show0 = this.ui.show.bind(this.ui);
    this.ui.show = (name) => {
      show0(name);
      if (name === 'title') this._refreshContinue();
    };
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
      // a capture is already rewinding, the exit is already leaving: let them run
      const seq = this.chapter.seq;
      if (seq && seq.block) return this.resume();
      if (seq) this.chapter.abortSeq();
      this.reader.drop();
      this.resume();
      this.chapter.restoreCheckpoint();
      this.ui.osd('tl', '▶ ' + this.ui.s.playOsd, 2500);
    };
    $('p-quit').onclick = () => this.toTitle();
    $('note').onclick = () => (this.reading ? this._toggleTranscript() : this.closeNote());
    // "CLICK TO RESUME": the click is the gesture the pointer lock needs
    $('view').addEventListener('click', () => {
      if (this.state === 'play' && this.paused && !this.modal && !this.ui.current) this.resume();
    });
  }

  _key(e) {
    const cur = this.ui.current;
    if (this.state !== 'play') {
      // Esc backs out of the title's sub-screens
      if (e.code === 'Escape' && !e.repeat && this.state === 'title' && (cur === 'credits' || cur === 'settings' || cur === 'levels')) this.ui.show('title');
      // for testing: E five times on the title opens the place select
      if (e.code === 'KeyE' && !e.repeat && this.state === 'title' && cur === 'title') {
        const now = performance.now();
        this._eTaps = (this._eTaps || []).filter((t) => now - t < 3000);
        this._eTaps.push(now);
        if (this._eTaps.length >= 5) {
          this._eTaps = [];
          this._showLevels();
        }
      }
      return;
    }
    if (this.modal) {
      if (e.code === 'KeyE' || e.code === 'Escape') {
        e.preventDefault();
        if (!e.repeat) this.closeNote();
        return;
      }
      // the pointer is locked, so the wheel and W/S keys scroll the page
      const k = { KeyW: -1, ArrowUp: -1, KeyS: 1, ArrowDown: 1, PageUp: -4, PageDown: 4 }[e.code];
      if (k) this._scrollNote(k * 40);
      return;
    }
    if (e.repeat) return;
    if (this.reading && !this.paused && e.code === 'KeyQ') {
      this._toggleTranscript();
      return;
    }
    if (e.code === 'Escape' || e.code === 'KeyP') {
      if (!this.paused) this.pause();
      else if (cur === 'settings') this.ui.show('pause');
      else if (cur === 'pause') this.resume();
      else if (e.code === 'Escape') this._showPauseMenu(); // back from "click to resume"
      else this.resume();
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

  /** the test menu: start the tape at the top of any place */
  _showLevels() {
    const $ = (id) => document.getElementById(id);
    const s = this.ui.s;
    $('l-title').textContent = s.levels;
    const menu = $('levels-menu');
    menu.textContent = '';
    for (const id of PLACES) {
      const b = document.createElement('button');
      b.textContent = '▶ ' + ((s.places && s.places[id]) || id);
      b.onclick = () => {
        this.startZone = id;
        this.startGame();
      };
      menu.appendChild(b);
    }
    const back = document.createElement('button');
    back.textContent = '◀ ' + s.levelsBack;
    back.onclick = () => this.ui.show('title');
    menu.appendChild(back);
    this.ui.show('levels');
  }

  /** the save: the last place reached (a run continues from its start) */
  _savedZone() {
    try {
      const v = JSON.parse(localStorage.getItem('br_save') || 'null');
      return v && PLACES.includes(v.zone) ? v.zone : null;
    } catch (e) {
      return null;
    }
  }

  _save(id) {
    this._saveId = id;
    if (!PLACES.includes(id)) return;
    try {
      localStorage.setItem('br_save', JSON.stringify({ zone: id }));
    } catch (e) {
      /* storage refused: the tape just starts from the top */
    }
  }

  _refreshContinue() {
    const b = document.getElementById('b-continue');
    if (!b) return;
    const z = this._savedZone();
    const s = this.ui.s;
    b.style.display = z && z !== 'store' ? '' : 'none';
    if (z) b.textContent = '▶ ' + s.cont + ' · ' + ((s.places && s.places[z]) || z);
  }

  /** a zone loading in the background: a corner label, so a door that waits
   *  for it does not look like a hang */
  _loadingLabel(now) {
    const nx = this.world && this.world.next;
    const on = this.state === 'play' && !!nx && !nx.done && !nx.error && performance.now() - nx.t0 > 800;
    const el = this._loadingEl || (this._loadingEl = document.getElementById('loading'));
    if (!el) return;
    if (on !== this._loadingOn) {
      this._loadingOn = on;
      el.classList.toggle('on', on);
    }
    if (on) {
      const txt = this.ui.s.zoneLoading + '.'.repeat(1 + (Math.floor(now / 450) % 3));
      if (el.textContent !== txt) el.textContent = txt;
    }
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
    await this.audio.load([...LEVEL0_SOUNDS, ...(ZONE_SOUNDS[this.level.id] || [])], this.assets);
    if (this.level.id !== this.startZone) {
      // the tape moved on to another zone: a new run starts back at the top
      await this.world.prefetch(this.startZone);
      this.world.swap(null);
    }
    this.ui.hideAll();
    this.audio.play('vcr_insert', { gain: 0.8, bus: 'ui' });
    this.resetWorld();
    this.state = 'play';
    this.paused = false;
    this._resumeWanted = false;
    this.input.enabled = true;
    this.input.discardLook();
    if (!this.input.locked) this.input.requestLock();
    this.cam.resetExposure = true;
    // the last run's chapter (its sounds, its TV) goes
    if (this.chapter && this.chapter.dispose) this.chapter.dispose();
    this.chapter = this._makeChapter();
    this.entity.onCapture = () => this.chapter.capture();
    this.chapter.start();
  }

  /** the script for the zone you are in */
  _makeChapter() {
    const id = this.level.id;
    if (id === 'lobby') return new LobbyChapter(this);
    if (id === 'a2') return new A2Chapter(this);
    if (id === 'store') return new StoreChapter(this);
    if (id === 'gallery') return new GalleryChapter(this);
    if (id === 'house') return new HouseChapter(this);
    if (id === 'pits') return new PitsChapter(this);
    if (id === 'copy') return new CopyChapter(this);
    if (this.story) return new Chapter1(this);
    return new Sandbox(this);
  }

  /** v1's Level 0 faced the other way */
  _spawnYaw(sp) {
    return sp.yaw + (this.level.id === 'l0_v1' ? Math.PI : 0);
  }

  pause() {
    if (this.state !== 'play' || this.paused) return;
    this.paused = true;
    this._resumeWanted = false;
    this.input.exitLock();
    this.input.enabled = false; // menus get Tab / Space / arrows back
    this.input.discardLook();
    if (this.reading) this.reading.transcript = false;
    this.ui.readHint('');
    this.ui.prompt('');
    this._showPauseMenu();
    if (this.audio.ctx) this.audio.ctx.suspend();
  }

  _showPauseMenu() {
    this._resumeWanted = false;
    if (this._clickPrompt) {
      this._clickPrompt = false;
      this.ui.osd('center', '', 1);
    }
    this.ui.show('pause');
    this.ui.osd('tl', '‖ ' + this.ui.s.pauseOsd, 0);
  }

  /** unpausing needs the mouse back first: ask for the lock (this runs from a
   *  click or key press) and finish in onLockChange once it is granted. If the
   *  browser refuses (Esc carries no gesture; Chrome refuses for 1.25 s after
   *  the user's Esc), say so and let the next click try again. */
  resume() {
    if (!this.paused) return;
    const inp = this.input;
    if (inp.locked || inp.lockUnavailable) return this._finishResume();
    this._resumeWanted = true;
    this.ui.hideAll();
    this._clickPrompt = true;
    this.ui.osd('center', this.ui.s.lockLost, 0);
    this._lockAnswered = false;
    inp.requestLock(true);
    // a browser that neither grants nor refuses: play on with drag-to-look
    clearTimeout(this._resumeT);
    this._resumeT = setTimeout(() => {
      if (this.paused && this._resumeWanted && !this.input.locked && !this._lockAnswered) this._finishResume();
    }, 1500);
  }

  _finishResume() {
    if (!this.paused) return;
    this.paused = false;
    this._resumeWanted = false;
    if (this._clickPrompt) {
      this._clickPrompt = false;
      this.ui.osd('center', '', 1);
    }
    this.input.enabled = true;
    this.input.discardLook();
    this.ui.hideAll();
    this.ui.osd('tl', '▶ ' + this.ui.s.playOsd, 2000);
    if (this.audio.ctx) this.audio.ctx.resume();
    this.last = performance.now();
  }

  /** put everything a run can change back the way the tape starts */
  resetWorld() {
    if (this.chapter) this.chapter.abortSeq(true);
    this.reader.drop();
    const L = this.level.lights;
    L.resetAll();
    const d = this.props.door;
    if (d && !d.fire) {
      d.open = 0;
      d.opening = false;
      if (d.leaf) d.leaf.rotation.y = 0;
    }
    if (this.props.doors) this.props.doors.reset();
    for (const it of this.props.interactables) if (it.prompt0) it.prompt = it.prompt0;
    const p = this.player;
    p.battery = 1;
    p.lampOn = false;
    p.crouching = false;
    p.crouch = 0;
    p.zoom = 0;
    p.zoomHold = null;
    p.lastNoise = 0;
    p.frozen = false;
    p.lookLocked = false;
    p.lampWhileFrozen = false;
    this.soundscape.silence = 0;
    this.soundscape.fear = 0;
    this.entity.despawn();
    this.entity.lastSeen = null;
    this._clearScreen();
  }

  /** camcorder and on-screen state left over from a sequence */
  _clearScreen() {
    const cam = this.cam;
    cam.mVHS.uniforms.uRewind.value = 0;
    cam.mVHS.uniforms.uNoSignal.value = 0;
    cam.mCamera.uniforms.uFade.value = 0;
    cam.glitch = cam.glitchTarget = 0;
    cam.trackingTarget = 0;
    cam.interference = 0;
    this.afHunt = null;
    this.soundscape.duck = 0;
    const rig = this.rig;
    rig.extraY = rig.extraRoll = rig.extraPitch = 0;
    rig.shake = 0;
    rig.reach = 0;
    this._clickPrompt = false;
    for (const side of ['tl', 'tr', 'center']) this.ui.osd(side, '', 1);
    this.ui.prompt('');
    this.ui.hint('', 0);
    this.ui.readHint('');
    this.ui.battery(1, false);
  }

  toTitle() {
    clearTimeout(this._endT1);
    clearTimeout(this._endT2);
    if (this.chapter) this.chapter.abortSeq(true);
    this.reader.drop();
    this.paused = false;
    this._resumeWanted = false;
    this.input.enabled = false;
    this.audio.stopAll(0.1);
    if (this.soundscape) {
      this.soundscape.started = false;
      this.soundscape.humSlots = [];
    }
    if (this.audio.ctx) this.audio.ctx.resume();
    this.input.exitLock();
    this._clearScreen();
    // the title drifts in the spawn hall, not wherever the tape stopped
    if (this.entity) this.entity.despawn();
    const sp = this.level && this.level.feature('spawn');
    if (sp) {
      this.player.spawn(sp.pos[0], sp.pos[sp.pos.length - 1], this._spawnYaw(sp));
      this.player.crouching = false;
      this.player.crouch = 0;
      this.rig.snap(this.player);
    }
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
    // the E that closed it must not open it again on the next frame
    this.input.pressed.delete('KeyE');
    this.input.discardLook();
    if (m.onClose) m.onClose();
    if (!this.input.locked) this.input.requestLock();
  }

  ending() {
    this.state = 'ending';
    this.input.enabled = false;
    this.input.exitLock();
    const s = this.ui.s;
    this.ui.card(s.endCard);
    this._endT1 = setTimeout(() => this.ui.card(s.endChapter + '\n\n' + s.thanks), 14000);
    this._endT2 = setTimeout(() => this.toTitle(), 19000);
  }

  /** is a world point (map coords) visible in the camera frustum? */
  isOnScreen(x, y, z) {
    const S = this.level.size;
    // (zones that do not wrap have size Infinity: no offset)
    const wrap = Number.isFinite(S);
    const ox = wrap ? Math.round((this.player.x - x) / S) * S : 0;
    const oz = wrap ? Math.round((this.player.z - z) / S) * S : 0;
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
    // fog colour follows the light where the camera stands (no light, no haze);
    // its tint and thickness are the zone's (zone.json atmos.tint/density),
    // or a room's own (atmos.areas: [{rect, tint, density}]), eased between
    const lit = clamp(this.level.lights.sample(p.x, p.z), 0, 1.2);
    this._fogLit = this._fogLit == null ? lit : this._fogLit + (lit - this._fogLit) * Math.min(1, dt * 3);
    const at = this.level.layout.atmos || {};
    let tint = at.tint || FOG_TINT;
    let dens = at.density !== undefined ? at.density : this.mats.fog0 ? this.mats.fog0[1] : sh.uFogDensity.value;
    for (const ar of at.areas || []) {
      const r = ar.rect;
      if (p.x < r[0] || p.x > r[2] || p.z < r[1] || p.z > r[3]) continue;
      if (ar.tint) tint = ar.tint;
      if (ar.density !== undefined) dens = ar.density;
      break;
    }
    const ft = this._fogTint || (this._fogTint = { c: tint.slice(), d: dens });
    const k = Math.min(1, dt * 1.2);
    for (let i = 0; i < 3; i++) ft.c[i] += (tint[i] - ft.c[i]) * k;
    ft.d += (dens - ft.d) * k;
    sh.uFogColor.value.setRGB(ft.c[0], ft.c[1], ft.c[2]).multiplyScalar(this._fogLit);
    sh.uFogDensity.value = ft.d;
    // the end of a long hall in a zone that wraps fades into the haze
    if (this.level.wrap) {
      if (!this._haze) this._haze = sh.uFogColor.value.clone();
      this._haze.copy(sh.uFogColor.value);
      this.cam.clearHaze = this._haze;
    } else this.cam.clearHaze = null;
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
    const fy0 = this.player.y || 0; // the floor you stand on
    if (f.y < -0.02) d = Math.min(d, (cam.position.y - fy0) / -f.y);
    else if (f.y > 0.02) d = Math.min(d, Math.max(0.3, fy0 + this.level.wallH - cam.position.y) / f.y);
    if (this.entity && this.entity.state !== 'hidden' && this.isOnScreen(this.entity.x, (this.entity.fy || 0) + 1.8, this.entity.z)) {
      const e = this.entity;
      const ed = Math.hypot(e.x - cx, e.z - cz);
      if (ed < d) d = ed;
    }
    // the lens found something out there in the dark (a tell, see Director)
    const hunt = this.afHunt;
    if (hunt && hunt.t > 0) {
      hunt.t -= dt;
      d = hunt.d;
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
    this._loadingLabel(now);
    if (this.state === 'play' && !this.paused && !this.modal) {
      const p = this.player;
      this.chapter.update(dt);
      if (this.level.id !== this._saveId) this._save(this.level.id);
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
      this.props.update(dt, p);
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
      this.input.discardLook();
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
      if (!this.paused && this.state === 'play' && this.chapter && this.chapter.preRender && !this.renderer.norender) this.chapter.preRender(dt);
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
