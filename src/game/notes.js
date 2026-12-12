// Notes are real sheets of paper: a handwritten page (handwriting.js) on a
// folded, slightly crumpled mesh with scanned paper detail, lying where it was
// left. Reading one lifts it off the surface and holds it in front of the
// camcorder: it is lit by the room (and the camera light), the autofocus pulls
// onto it, the hand holding it trembles and breathes, and the mouse moves it
// around in front of the lens. The world keeps running while you read.
import * as THREE from 'three';
import { renderPage, loadHandsFor, PAPERS } from './handwriting.js';
import { rng, clamp, damp, fbm1, smoothstep } from '../core/util.js';

// which stock and which hand each note is written on/with
export const NOTE_SPECS = {
  camp_note: { paper: 'notebook', hand: 'm', seed: 11, crease: 0.5 },
  cut_note: { paper: 'card', hand: 'm', seed: 23, crease: 0.12 },
  // the rebuilt Level 0
  lobby_camp: { paper: 'notebook', hand: 'm', seed: 13, crease: 0.45 },
  lobby_cut: { paper: 'card', hand: 'm', seed: 29, crease: 0.1 },
  fridge_note: { paper: 'card', hand: 'm', seed: 41, crease: 0.05 },
  cache_note: { paper: 'notebook', hand: 'd', seed: 57, crease: 0.3 },
  // the store (prologue)
  store_note: { paper: 'notebook', hand: 'g', seed: 71, crease: 0.08 },
  // under the writing room
  marta_log: { paper: 'notebook', hand: 'm', seed: 83, crease: 0.15 },
  // the house
  marta_house: { paper: 'flyleaf', hand: 'm', seed: 97, crease: 0.55 },
  // the pits (the offices)
  marta_t4: { paper: 'office', hand: 'm', seed: 113, crease: 0.4 },
  // the copy
  marta_last: { paper: 'notebook', hand: 'm', seed: 127, crease: 0.5 },
};

let detailP = null;
/** scanned paper maps shared by every sheet */
export function loadPaperDetail(assets) {
  if (!detailP) {
    const T = (f) => assets.texture('textures/paper/' + f, { repeat: true, aniso: 4 });
    detailP = Promise.all([T('grain.jpg'), T('grain_n.jpg'), T('crease_n.jpg'), T('crease_ao.jpg')]).then(
      ([grain, grainN, creaseN, creaseAO]) => ({ grain, grainN, creaseN, creaseAO })
    );
  }
  return detailP;
}

// sheet mesh in the XY plane (+Z = written side), origin at the centre.
// A page folded in four and opened again keeps its creases: the halves tilt
// against each other along the folds; edges curl a little; the whole thing is
// faintly crumpled.
function sheetGeometry(P, seed) {
  const R = rng(seed);
  const nx = 28, ny = Math.max(8, Math.round((28 * P.h) / P.w / 2) * 2);
  const g = new THREE.PlaneGeometry(P.w, P.h, nx, ny);
  const pos = g.attributes.position;
  const ph = [R() * 9, R() * 9, R() * 9, R() * 9];
  const tilt = [(R() - 0.5) * 0.02, (R() - 0.5) * 0.02, (R() - 0.5) * 0.02, (R() - 0.5) * 0.02];
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), y = pos.getY(i);
    const u = x / P.w, v = y / P.h; // -0.5..0.5
    let z = 0;
    if (P.folds === 'quarter') {
      z += -0.055 * Math.abs(x) + 0.045 * Math.abs(y); // valley down the middle, ridge across
      const q = (x > 0 ? 1 : 0) + (y > 0 ? 2 : 0);
      z += tilt[q] * (Math.abs(x) + Math.abs(y)); // panels never sit quite level
    }
    // edge curl (paper that was carried in a pocket)
    z += 0.006 * Math.pow(Math.abs(u) * 2, 3) + 0.004 * Math.pow(Math.max(0, v * 2), 3);
    // faint crumple
    z += 0.0007 * (Math.sin(x * 61 + ph[0]) * Math.sin(y * 47 + ph[1]) + 0.6 * Math.sin(x * 131 + y * 97 + ph[2]));
    pos.setZ(i, z);
  }
  // lie on the lowest points (the sheet rests on its edges, not through them)
  let lo = Infinity;
  for (let i = 0; i < pos.count; i++) lo = Math.min(lo, pos.getZ(i));
  for (let i = 0; i < pos.count; i++) pos.setZ(i, pos.getZ(i) - lo);
  g.computeVertexNormals();
  return g;
}

export class NoteSheet {
  constructor(id, mats, detail) {
    this.id = id;
    this.spec = NOTE_SPECS[id] || NOTE_SPECS.camp_note;
    this.paper = PAPERS[this.spec.paper];
    const R = rng(this.spec.seed * 31 + 5);
    this.tex = new THREE.CanvasTexture(document.createElement('canvas'));
    this.tex.colorSpace = THREE.SRGBColorSpace;
    this.tex.anisotropy = 8;
    this.material = mats.paper(this.tex, detail, {
      crease: this.spec.crease,
      creaseXf: new THREE.Vector4(0.6 + R() * 0.3, 0.6 + R() * 0.3, R(), R()),
      grainRep: new THREE.Vector2(this.paper.w / 0.07, this.paper.h / 0.07),
      back: new THREE.Color().setRGB(...this.paper.color.map((c) => c / 255), THREE.SRGBColorSpace),
    });
    this.mesh = new THREE.Mesh(sheetGeometry(this.paper, this.spec.seed), this.material);
    this.mesh.name = 'note_' + id;
    this.mesh.frustumCulled = false;
    this.mesh.userData.note = this;
  }

  /** (re)write the page in a language; resolves when the canvas is ready */
  async write(lang, text) {
    const tok = (this._tok = (this._tok || 0) + 1);
    await loadHandsFor(lang, [this.spec.hand]);
    if (tok !== this._tok) return; // a newer write (language switch) won
    const page = renderPage({ paper: this.spec.paper, hand: this.spec.hand, lang, text, seed: this.spec.seed });
    this.tex.image = page.canvas;
    this.tex.needsUpdate = true;
    this.ready = true;
  }
}

const _m = new THREE.Matrix4();
const _q = new THREE.Quaternion();
const _q2 = new THREE.Quaternion();
const _v = new THREE.Vector3();
const _v2 = new THREE.Vector3();
const _e = new THREE.Euler();
const _s = new THREE.Vector3(1, 1, 1);

/**
 * Picks a sheet up, holds it in front of the camera, puts it back.
 * Owner calls handleInput(dt, input) before the player reads input and
 * update(dt, time) after the camera moved, every frame, and renders
 * `overlay` after the scene with depth cleared (the paper is closer than any
 * wall, and must never clip into one).
 */
export class NoteReader {
  constructor(camera, overlay) {
    this.camera = camera;
    this.overlay = overlay;
    this.sheet = null;
    this.state = 'idle'; // lift | hold | lower
    this.t = 0;
    this.pan = new THREE.Vector2();
    this.panT = new THREE.Vector2();
    this.near = 0; // extra closeness (right mouse)
    this.onClose = null;
    this.zoomWanted = 0; // camcorder zoom the reader asks for (small cards)
    this.reach = 0; // how far the camera operator is bent down (0..1)
    this.focusDist = 0; // distance for the autofocus while reading
    this.fromPos = new THREE.Vector3();
    this.fromQuat = new THREE.Quaternion();
    this.home = null; // { parent, position, quaternion }
  }

  get active() {
    return this.state !== 'idle';
  }

  open(sheet, onClose) {
    if (this.active) return;
    this.sheet = sheet;
    this.onClose = onClose;
    const m = sheet.mesh;
    m.updateWorldMatrix(true, false);
    m.matrixWorld.decompose(this.fromPos, this.fromQuat, _v2);
    // low: lying well below the hands (floor, low crate) -> bend down for it
    this.home = { parent: m.parent, position: m.position.clone(), quaternion: m.quaternion.clone(), low: this.fromPos.y < 0.6 };
    if (m.parent) m.parent.remove(m);
    this.overlay.add(m);
    m.position.copy(this.fromPos);
    m.quaternion.copy(this.fromQuat);
    this.state = 'lift';
    this.t = 0;
    this.pan.set(0, 0);
    this.panT.set(0, 0);
    this.near = 0;
    this.wantNear = 0;
    // hold distance so the page fills ~86% of the frame; small cards make
    // the camcorder zoom in rather than come absurdly close
    const P = sheet.paper;
    const cam = this.camera;
    this.dist = clamp(0.25 + (P.h - 0.2) * 0.5, 0.22, 0.32);
    const needHalfV = Math.max(P.h / (2 * 0.86 * this.dist), P.w / (2 * 0.86 * this.dist * cam.aspect));
    this.wantFov = THREE.MathUtils.radToDeg(2 * Math.atan(needHalfV));
  }

  /** put it back (animated) */
  close() {
    if (this.state === 'hold' || this.state === 'lift') {
      // lower from wherever it is now
      this.fromPos.copy(this.sheet.mesh.position);
      this.fromQuat.copy(this.sheet.mesh.quaternion);
      this.state = 'lower';
      this.t = 0;
    }
  }

  /** drop it instantly (capture, scripted interruption) */
  drop() {
    if (!this.active) return;
    this._restore();
  }

  _restore() {
    const m = this.sheet.mesh;
    this.sheet.material.uniforms.uLampScale.value = 1;
    this.overlay.remove(m);
    if (this.home.parent) this.home.parent.add(m);
    m.position.copy(this.home.position);
    m.quaternion.copy(this.home.quaternion);
    this.state = 'idle';
    this.zoomWanted = 0;
    this.focusDist = 0;
    this.reach = 0;
    const cb = this.onClose;
    this.onClose = null;
    this.sheet = null;
    if (cb) cb();
  }

  // pose in front of the lens (world space) for the current camera
  _heldPose(pos, quat, time) {
    const cam = this.camera;
    const d = this.dist * (1 - this.near * 0.35);
    // hand tremor + breathing
    const tx = fbm1(time * 1.7 + 3) * 0.004 + this.pan.x;
    const ty = fbm1(time * 1.3 + 11) * 0.004 + Math.sin(time * 1.6) * 0.0018 + this.pan.y - 0.006;
    _v.set(tx, ty, -d).applyMatrix4(cam.matrixWorld);
    pos.copy(_v);
    // tilted back a little at the top (held below the lens), slight roll
    _e.set(-0.1 + fbm1(time * 0.9 + 5) * 0.03, fbm1(time * 0.8 + 7) * 0.035, fbm1(time * 0.7 + 1) * 0.03, 'YXZ');
    _q.setFromEuler(_e);
    quat.copy(cam.quaternion).multiply(_q);
  }

  /**
   * Mouse / W S slide the page in front of the lens, right mouse brings it
   * closer. Call before the player reads input: this takes the look deltas.
   */
  handleInput(dt, input) {
    if (!this.active) return;
    const [dx, dy] = input.consumeLook();
    if (this.state !== 'hold') return;
    const P = this.sheet.paper;
    const k = 0.18;
    const lx = P.w * 0.42, ly = P.h * 0.42;
    this.panT.x = clamp(this.panT.x - dx * k, -lx, lx);
    this.panT.y = clamp(this.panT.y + dy * k, -ly, ly);
    if (input.down('KeyW') || input.down('ArrowUp')) this.panT.y = clamp(this.panT.y - dt * 0.12, -ly, ly);
    if (input.down('KeyS') || input.down('ArrowDown')) this.panT.y = clamp(this.panT.y + dt * 0.12, -ly, ly);
    this.wantNear = input.mouse(2) ? 1 : 0;
  }

  /** place the sheet for this frame's camera (call after the camera moved) */
  update(dt, time) {
    if (!this.active) return;
    const m = this.sheet.mesh;
    this.t += dt;
    if (this.state === 'hold') {
      this.pan.x = damp(this.pan.x, this.panT.x, 7, dt);
      this.pan.y = damp(this.pan.y, this.panT.y, 7, dt);
      this.near = damp(this.near, this.wantNear || 0, 4, dt);
    }
    this.camera.updateMatrixWorld();
    const heldPos = _v2;
    this._heldPose(heldPos, _q2, time);
    // bend down for it, come back up with it (lower: a smaller bow)
    const reachK = (this.state === 'lift' ? 1 : this.state === 'lower' ? 0.55 : 0) * (this.home && this.home.low ? 1 : 0.4);
    const dur = this.state === 'lift' ? 0.85 : 0.6;
    this.reach = this.state === 'hold' ? 0 : Math.sin(Math.min(1, this.t / dur) * Math.PI) * reachK;
    if (this.state === 'lift') {
      const k = smoothstep(0, 1, Math.min(1, this.t / 0.85));
      // up off the surface first, then towards the lens
      const arc = Math.sin(k * Math.PI) * 0.12;
      m.position.lerpVectors(this.fromPos, heldPos, k);
      m.position.y += arc * (1 - k * 0.6);
      m.quaternion.slerpQuaternions(this.fromQuat, _q2, smoothstep(0.1, 1, k));
      if (this.t >= 0.85) this.state = 'hold';
    } else if (this.state === 'hold') {
      m.position.copy(heldPos);
      m.quaternion.copy(_q2);
    } else if (this.state === 'lower') {
      const k = smoothstep(0, 1, Math.min(1, this.t / 0.6));
      // back down to where it lay
      this.home.parent.updateWorldMatrix(true, false);
      _m.compose(this.home.position, this.home.quaternion, _s).premultiply(this.home.parent.matrixWorld);
      _m.decompose(_v, _q, _s);
      _s.set(1, 1, 1);
      m.position.lerpVectors(this.fromPos, _v, k);
      m.position.y += Math.sin(k * Math.PI) * 0.05;
      m.quaternion.slerpQuaternions(this.fromQuat, _q, k);
      if (this.t >= 0.6) this._restore();
    }
    if (this.active) {
      const camPos = this.camera.position;
      this.focusDist = m.position.distanceTo(camPos);
      // a page 25 cm from a camcorder light is a white-out; whoever holds it
      // tips it out of the hotspot, which we fake by easing the lamp off it
      const near = clamp((0.6 - this.focusDist) / 0.3, 0, 1);
      this.sheet.material.uniforms.uLampScale.value = 1 - 0.78 * near;
      // ask the camcorder for a zoom that frames small paper
      const base = this.camera.userData.baseFov || 52;
      const zf = this.camera.userData.zoomFov || 20;
      const holding = this.state !== 'lower';
      this.zoomWanted = holding ? clamp((base - this.wantFov) / (base - zf), 0, 1) : 0;
    }
  }
}
