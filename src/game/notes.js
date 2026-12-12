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
    await loadHandsFor(lang, [this.spec.hand]);
    const page = renderPage({ paper: this.spec.paper, hand: this.spec.hand, lang, text, seed: this.spec.seed });
    this.tex.image = page.canvas;
    this.tex.needsUpdate = true;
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
 * Owner calls update(dt, input) every frame while active and renders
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
    this.home = { parent: m.parent, position: m.position.clone(), quaternion: m.quaternion.clone() };
    if (m.parent) m.parent.remove(m);
    this.overlay.add(m);
    m.position.copy(this.fromPos);
    m.quaternion.copy(this.fromQuat);
    this.state = 'lift';
    this.t = 0;
    this.pan.set(0, 0);
    this.panT.set(0, 0);
    this.near = 0;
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
    this.overlay.remove(m);
    if (this.home.parent) this.home.parent.add(m);
    m.position.copy(this.home.position);
    m.quaternion.copy(this.home.quaternion);
    this.state = 'idle';
    this.zoomWanted = 0;
    this.focusDist = 0;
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
   * input: Input. Returns true while the reader wants the world frozen for the
   * player (always while active).
   */
  update(dt, input, time) {
    if (!this.active) return false;
    const m = this.sheet.mesh;
    this.t += dt;
    if (this.state === 'hold') {
      // mouse / W S move the page in front of the lens; right mouse brings it closer
      const [dx, dy] = input.consumeLook();
      const P = this.sheet.paper;
      const k = 0.18;
      this.panT.x = clamp(this.panT.x - dx * k, -P.w * 0.42, P.w * 0.42);
      this.panT.y = clamp(this.panT.y + dy * k, -P.h * 0.42, P.h * 0.42);
      if (input.down('KeyW') || input.down('ArrowUp')) this.panT.y = clamp(this.panT.y - dt * 0.12, -P.h * 0.42, P.h * 0.42);
      if (input.down('KeyS') || input.down('ArrowDown')) this.panT.y = clamp(this.panT.y + dt * 0.12, -P.h * 0.42, P.h * 0.42);
      this.pan.x = damp(this.pan.x, this.panT.x, 7, dt);
      this.pan.y = damp(this.pan.y, this.panT.y, 7, dt);
      this.near = damp(this.near, input.mouse(2) ? 1 : 0, 4, dt);
    } else {
      input.consumeLook();
    }
    const heldPos = _v2;
    this._heldPose(heldPos, _q2, time);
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
      // ask the camcorder for a zoom that frames small paper
      const base = this.camera.userData.baseFov || 52;
      const zf = this.camera.userData.zoomFov || 20;
      const holding = this.state !== 'lower';
      this.zoomWanted = holding ? clamp((base - this.wantFov) / (base - zf), 0, 1) : 0;
    }
    return true;
  }
}
