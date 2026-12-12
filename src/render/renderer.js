// WebGL renderer + 4:3 viewport management.
import * as THREE from 'three';
import { Camcorder } from './camcorder.js';

export class Renderer {
  constructor(canvas) {
    this.canvas = canvas;
    this.gl = new THREE.WebGLRenderer({
      canvas,
      antialias: false,
      alpha: false,
      depth: new URLSearchParams(location.search).has('nopost'),
      stencil: false,
      powerPreference: 'high-performance',
      preserveDrawingBuffer: false,
    });
    this.gl.outputColorSpace = THREE.LinearSRGBColorSpace;
    this.gl.toneMapping = THREE.NoToneMapping;
    this.gl.autoClear = false;
    // three.js runs at pixel ratio 1 and the drawing buffer is sized in device
    // pixels by resize(): every viewport in this renderer is in device pixels.
    // (setViewport() scales by the pixel ratio, so a ratio of 2 on a Retina
    // screen used to double the 4:3 area and push it off to the right.)
    this.gl.setPixelRatio(1);
    this.dpr = 1;
    this.cam = new Camcorder(this.gl);
    this.viewport = { x: 0, y: 0, w: 1, h: 1 };
    const q = new URLSearchParams(location.search);
    this.nopost = q.has('nopost');
    // ?offscreen (automated tests): never present the WebGL canvas; the final
    // image goes to a render target that capture() reads back. Headless
    // SwiftShader with software compositing leaks memory on every presented
    // WebGL frame, which crashed the screenshot harness.
    this.offscreen = q.has('offscreen');
    this.norender = q.has('norender'); // logic-only playthrough tests
    this.outRT = null;
    // drawn after the scene with the depth cleared (see Camcorder.renderScene)
    this.overlay = new THREE.Scene();
    this.overlay.matrixWorldAutoUpdate = true;
    this.resize();
    window.addEventListener('resize', () => this.resize());
  }

  resize() {
    const w = Math.max(1, window.innerWidth), h = Math.max(1, window.innerHeight);
    this.dpr = Math.min(window.devicePixelRatio || 1, 2);
    // the picture is 640x480 inside: past ~1440 device pixels tall a bigger
    // backing store only costs fill rate (5K screens), so cap the scale there
    const picH = Math.min(h, (w * 3) / 4);
    this.scale = Math.max(1, Math.min(this.dpr, 1440 / picH));
    if (this.scale > this.dpr) this.scale = this.dpr;
    this.gl.setSize(Math.round(w * this.scale), Math.round(h * this.scale), false);
    this.canvas.style.width = w + 'px';
    this.canvas.style.height = h + 'px';
    const dw = this.gl.domElement.width, dh = this.gl.domElement.height;
    // fit 4:3 (pillarbox / letterbox)
    let vw = dw, vh = Math.round((dw * 3) / 4);
    if (vh > dh) {
      vh = dh;
      vw = Math.round((dh * 4) / 3);
    }
    this.viewport = { x: Math.floor((dw - vw) / 2), y: Math.floor((dh - vh) / 2), w: vw, h: vh };
    const r = this.scale;
    this.cssViewport = {
      x: this.viewport.x / r,
      y: this.viewport.y / r,
      w: this.viewport.w / r,
      h: this.viewport.h / r,
    };
    if (this.onResize) this.onResize(this.cssViewport);
    // setSize cleared the canvas: put the last picture back (a paused game
    // does not render, and its frozen frame would turn black)
    if (this.cam.frame > 0 && !this.offscreen && !this.norender && !this.nopost) this.cam.present(this.viewport);
  }

  render(scene, camera, dt) {
    if (this.norender) return;
    // moving the window to another screen changes the ratio without a resize event
    if (Math.min(window.devicePixelRatio || 1, 2) !== this.dpr) this.resize();
    if (this.nopost) {
      this.gl.setRenderTarget(null);
      this.gl.setViewport(this.viewport.x, this.viewport.y, this.viewport.w, this.viewport.h);
      this.gl.clear(true, true, false);
      this.gl.render(scene, camera);
      if (this.overlay.children.length) {
        this.gl.clearDepth();
        this.gl.render(this.overlay, camera);
      }
      return;
    }
    this.cam.renderScene(scene, camera, this.overlay);
    if (this.offscreen) {
      const w = this.viewport.w, h = this.viewport.h;
      if (!this.outRT || this.outRT.width !== w || this.outRT.height !== h) {
        if (this.outRT) this.outRT.dispose();
        this.outRT = new THREE.WebGLRenderTarget(w, h, { depthBuffer: false });
      }
      this.cam.process(dt, { x: 0, y: 0, w, h }, this.outRT);
    } else this.cam.process(dt, this.viewport);
  }

  /** PNG data URL of the last offscreen frame (tests only) */
  capture() {
    const rt = this.outRT;
    if (!rt) return null;
    const w = rt.width, h = rt.height;
    const buf = new Uint8Array(w * h * 4);
    this.gl.readRenderTargetPixels(rt, 0, 0, w, h, buf);
    const c = document.createElement('canvas');
    c.width = w;
    c.height = h;
    const ctx = c.getContext('2d');
    const img = ctx.createImageData(w, h);
    for (let y = 0; y < h; y++) img.data.set(buf.subarray((h - 1 - y) * w * 4, (h - y) * w * 4), y * w * 4);
    for (let i = 3; i < img.data.length; i += 4) img.data[i] = 255;
    ctx.putImageData(img, 0, 0);
    return c.toDataURL('image/png');
  }
}
