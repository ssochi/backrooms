// The TV in the kitchen: an old broadcast nobody switched off, and Dan's
// tape. The tape is real footage of this place: the game renders it live
// from a hand-held camera walking Dan's route (kitchen -> the white rooms ->
// the red crack), into a small half-float target shown on the CRT, so it is
// lit by the same lights the player will walk under.
import * as THREE from 'three';
import { fbm1, clamp, smoothstep } from '../core/util.js';

const W = 192, H = 144;

export class TV {
  constructor(game) {
    this.g = game;
    this.props = game.props;
    this.mode = 'programme';
    this.tapeT = 0;
    this.t = 0;
    this.prog = this._programme();
    this.rt = null;
    this.cam = new THREE.PerspectiveCamera(56, W / H, 0.05, 80);
    this.cam.rotation.order = 'YXZ';
    const dp = game.level.feature('dan_path');
    this.path = dp ? dp.points : null;
    this.len = 0;
    if (this.path) {
      this.cum = [0];
      for (let i = 1; i < this.path.length; i++) {
        this.len += Math.hypot(this.path[i][0] - this.path[i - 1][0], this.path[i][1] - this.path[i - 1][1]);
        this.cum.push(this.len);
      }
    }
    this.walk = 1.05;                         // Dan's pace (m/s)
    this.dur = 4 + this.len / this.walk + 7;  // lead-in + walk + the end
    this.show(this.prog.tex);
    this.lastYaw = null;
  }

  show(tex) {
    if (this.props.tv) this.props.tv.setTexture(tex);
  }

  /** the old broadcast: a canvas that changes like a programme does */
  _programme() {
    const c = document.createElement('canvas');
    c.width = 128;
    c.height = 96;
    const g = c.getContext('2d');
    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    return { c, g, tex, shot: 0, shotT: 0, pal: 0 };
  }

  _drawProgramme(dt) {
    const p = this.prog, g = p.g, w = p.c.width, h = p.c.height;
    p.shotT -= dt;
    if (p.shotT <= 0) {
      p.shotT = 2.5 + Math.random() * 4;
      p.shot = Math.floor(Math.random() * 4);
      p.pal = Math.floor(Math.random() * 3);
    }
    const t = this.t;
    const pals = [
      ['#2b4a7a', '#d9a35a', '#e8d8b0'],
      ['#5a2f2a', '#c76b3c', '#f0d9a8'],
      ['#2f5a45', '#a7b26a', '#dfe6c6'],
    ][p.pal];
    const bg = g.createLinearGradient(0, 0, w, h);
    bg.addColorStop(0, pals[0]);
    bg.addColorStop(1, pals[1]);
    g.fillStyle = bg;
    g.fillRect(0, 0, w, h);
    // one or two people in frame, talking (blurry shapes at this size)
    const n = p.shot === 0 ? 2 : 1;
    for (let i = 0; i < n; i++) {
      const cx = n === 2 ? (i ? w * 0.7 : w * 0.3) : w * (0.5 + 0.06 * Math.sin(t * 0.3));
      const sway = Math.sin(t * (1.3 + i) + i) * 1.5;
      g.fillStyle = '#2a211c';
      g.beginPath();
      g.ellipse(cx + sway, h * 0.9, w * 0.17, h * 0.34, 0, 0, Math.PI * 2);
      g.fill();
      g.fillStyle = pals[2];
      g.beginPath();
      g.ellipse(cx + sway, h * 0.42, w * 0.075, h * 0.12, 0, 0, Math.PI * 2);
      g.fill();
    }
    if (p.shot === 3) {
      // a caption bar
      g.fillStyle = 'rgba(20,20,60,0.8)';
      g.fillRect(0, h * 0.76, w, h * 0.12);
      g.fillStyle = 'rgba(240,240,240,0.85)';
      g.fillRect(w * 0.08, h * 0.79, w * 0.5, h * 0.05);
    }
    // scanlines, noise and a slow hum bar
    const img = g.getImageData(0, 0, w, h);
    const d = img.data;
    const bar = (t * 9) % h;
    for (let y = 0; y < h; y++) {
      const k = (y % 2 ? 0.86 : 1) * (1 - 0.12 * Math.exp(-Math.pow((y - bar) / 6, 2)));
      for (let x = 0; x < w; x++) {
        const i = (y * w + x) * 4;
        const nz = (Math.random() - 0.5) * 26;
        d[i] = d[i] * k + nz;
        d[i + 1] = d[i + 1] * k + nz;
        d[i + 2] = d[i + 2] * k + nz;
      }
    }
    g.putImageData(img, 0, 0);
    p.tex.needsUpdate = true;
  }

  /** start Dan's tape from the top */
  playTape() {
    if (!this.path) return;
    this.mode = 'tape';
    this.tapeT = 0;
    this.lastYaw = null;
    if (!this.rt) {
      this.rt = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, depthBuffer: true });
      this.rt.texture.minFilter = this.rt.texture.magFilter = THREE.LinearFilter;
    }
    this.show(this.rt.texture);
  }

  dispose() {
    if (this.rt) this.rt.dispose();
    this.rt = null;
    this.prog.tex.dispose();
    this.mode = 'off';
  }

  get playing() {
    return this.mode === 'tape';
  }

  /** where Dan's camera is at tape time t */
  _pose(t) {
    const s = clamp((t - 4) * this.walk, 0, this.len);
    const P = this.path;
    let i = 1;
    while (i < P.length - 1 && this.cum[i] < s) i++;
    const a = P[i - 1], b = P[i];
    const seg = this.cum[i] - this.cum[i - 1] || 1;
    const u = clamp((s - this.cum[i - 1]) / seg, 0, 1);
    const x = a[0] + (b[0] - a[0]) * u, z = a[1] + (b[1] - a[1]) * u;
    // look a few metres ahead along the route
    const ahead = Math.min(this.len, s + 2.5);
    let j = 1;
    while (j < P.length - 1 && this.cum[j] < ahead) j++;
    const c = P[j - 1], d = P[j];
    const sg = this.cum[j] - this.cum[j - 1] || 1;
    const v = clamp((ahead - this.cum[j - 1]) / sg, 0, 1);
    const lx = c[0] + (d[0] - c[0]) * v, lz = c[1] + (d[1] - c[1]) * v;
    let yaw = Math.atan2(-(lx - x), -(lz - z));
    return { x, z, yaw, s };
  }

  update(dt) {
    this.t += dt;
    if (this.mode === 'programme') {
      this._progT = (this._progT || 0) - dt;
      if (this._progT <= 0) {
        this._progT = 1 / 12;
        this._drawProgramme(1 / 12);
      }
      return;
    }
    if (this.mode === 'tape') {
      this.tapeT += dt;
      if (this.tapeT > this.dur) {
        this.mode = 'blue';
        this.blueT = 0;
        this.show(this._blue());
      }
    } else if (this.mode === 'blue') {
      this.blueT += dt;
      if (this.blueT > 6) {
        // the VCR rewinds and goes back to the broadcast
        this.mode = 'programme';
        this.show(this.prog.tex);
      }
    }
  }

  _blue() {
    if (!this.blueTex) {
      const c = document.createElement('canvas');
      c.width = 64;
      c.height = 48;
      const g = c.getContext('2d');
      g.fillStyle = '#1a2fbf';
      g.fillRect(0, 0, 64, 48);
      this.blueTex = new THREE.CanvasTexture(c);
      this.blueTex.colorSpace = THREE.SRGBColorSpace;
    }
    return this.blueTex;
  }

  /** render the tape's frame (before the main frame); only when watched */
  render(near) {
    if (this.mode !== 'tape' || !near || !this.rt) return;
    const g = this.g;
    const t = this.tapeT;
    const pose = this._pose(t);
    const end = t > 4 + this.len / this.walk;
    const endT = t - (4 + this.len / this.walk);
    // hand-held: breathing bob, steps, small yaw drift
    const step = Math.sin(t * 2 * Math.PI * 1.7);
    let yaw = pose.yaw + fbm1(t * 0.35, 3) * 0.12;
    let pitch = -0.06 + fbm1(t * 0.5 + 9, 2) * 0.05 + (end ? 0 : step * 0.008);
    if (this.lastYaw != null) yaw = this.lastYaw + Math.atan2(Math.sin(yaw - this.lastYaw), Math.cos(yaw - this.lastYaw)) * 0.12;
    this.lastYaw = yaw;
    // the end: he stops at the crack, then turns round
    let turn = 0;
    if (end) turn = smoothstep(2.2, 3.4, endT) * Math.PI * 0.92;
    this.cam.position.set(pose.x, 1.52 + (end ? 0 : Math.abs(step) * 0.018), pose.z);
    this.cam.rotation.set(pitch, yaw + turn, fbm1(t * 0.4 + 3, 2) * 0.03);
    this.cam.updateMatrixWorld();
    const ent = g.entity;
    const keep = { vis: ent.root.visible, x: ent.root.position.x, z: ent.root.position.z, ry: ent.root.rotation.y };
    if (end && endT > 3.0) {
      // something tall standing where he came from
      const bx = pose.x + Math.sin(yaw) * 2.6, bz = pose.z + Math.cos(yaw) * 2.6;
      ent.root.visible = true;
      ent.root.position.set(bx, 0, bz);
      ent.root.rotation.y = Math.atan2(pose.x - bx, pose.z - bz);
      ent.root.updateMatrixWorld(true);
    } else ent.root.visible = false;
    const sh = g.mats.shared;
    const camPos = sh.uCamPos.value.clone();
    const lamp = sh.uLamp.value.z;
    const lampPos = sh.uLampPos.value.clone(), lampDir = sh.uLampDir.value.clone();
    sh.uCamPos.value.copy(this.cam.position);
    // Dan's camera light: on in the dark rooms
    const lit = g.level.lights.sample(pose.x, pose.z);
    sh.uLamp.value.z = lit < 0.35 ? 6.0 : 0;
    sh.uLampPos.value.copy(this.cam.position);
    this.cam.getWorldDirection(sh.uLampDir.value);
    const tvObj = this.props.tv && this.props.tv.obj;
    if (tvObj) tvObj.visible = false;
    const r = g.renderer.gl;
    const prevRT = r.getRenderTarget();
    r.setRenderTarget(this.rt);
    r.clear();
    r.render(g.scene, this.cam);
    r.setRenderTarget(prevRT);
    if (tvObj) tvObj.visible = true;
    sh.uCamPos.value.copy(camPos);
    sh.uLamp.value.z = lamp;
    sh.uLampPos.value.copy(lampPos);
    sh.uLampDir.value.copy(lampDir);
    ent.root.visible = keep.vis;
    ent.root.position.x = keep.x;
    ent.root.position.z = keep.z;
    ent.root.rotation.y = keep.ry;
    // the picture breaks up at the very end
    if (end && endT > 3.6) {
      this.mode = 'blue';
      this.blueT = 0;
      this.show(this._blue());
      if (this.onEnd) this.onEnd();
    }
  }
}
