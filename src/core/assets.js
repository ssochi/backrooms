// Asset loading with progress reporting.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const BASE = import.meta.env.BASE_URL || './';
export const url = (p) => BASE + p.replace(/^\//, '');

export class Assets {
  constructor() {
    this.gltf = new GLTFLoader();
    // Decode textures embedded in GLBs through <img> rather than fetch(): the
    // loader hands them over as blob: URLs, which a sandboxed page's CSP may
    // allow as images but not as fetch targets.
    this.gltf.register((parser) => {
      const o = parser.options;
      const tl = new THREE.TextureLoader(o.manager);
      tl.setCrossOrigin(o.crossOrigin);
      tl.setWithCredentials(o.withCredentials);
      tl.setRequestHeader(o.requestHeader);
      parser.textureLoader = tl;
      return { name: 'img_element_textures' };
    });
    this.tex = new THREE.TextureLoader();
    this.total = 0;
    this.done = 0;
    this.onProgress = null;
    this.cache = new Map();
  }

  _track(promise) {
    this.total++;
    this._report();
    return promise.then((v) => {
      this.done++;
      this._report();
      return v;
    });
  }
  _report() {
    if (this.onProgress) this.onProgress(this.done, this.total);
  }

  json(path) {
    return this._track(fetch(url(path)).then((r) => {
      if (!r.ok) throw new Error(`${path}: ${r.status}`);
      return r.json();
    }));
  }

  /** texture: opts {srgb, repeat, flipY, filter:'linear'|'nearest', mips, aniso} */
  texture(path, opts = {}) {
    return this._track(
      new Promise((resolve, reject) => {
        this.tex.load(url(path), resolve, undefined, () => reject(new Error('texture ' + path)));
      }).then((t) => {
        t.colorSpace = opts.srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
        t.flipY = opts.flipY ?? true;
        if (opts.repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping;
        else t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping;
        const nearest = opts.filter === 'nearest';
        t.magFilter = nearest ? THREE.NearestFilter : THREE.LinearFilter;
        const mips = opts.mips ?? true;
        t.generateMipmaps = mips && !nearest;
        t.minFilter = nearest ? THREE.NearestFilter : mips ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter;
        t.anisotropy = opts.aniso ?? 1;
        t.needsUpdate = true;
        return t;
      })
    );
  }

  /** raw pixel data of an image (for collision / nav rasters). Fetched as a
   *  blob so the canvas stays origin-clean in a sandboxed (opaque-origin) frame. */
  imageData(path) {
    return this._track(
      fetch(url(path))
        .then((r) => {
          if (!r.ok) throw new Error(`${path}: ${r.status}`);
          return r.blob();
        })
        .then((b) => createImageBitmap(b, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }))
        .then((bmp) => {
          const c = document.createElement('canvas');
          c.width = bmp.width;
          c.height = bmp.height;
          const g = c.getContext('2d', { willReadFrequently: true });
          g.drawImage(bmp, 0, 0);
          if (bmp.close) bmp.close();
          return g.getImageData(0, 0, c.width, c.height);
        })
    );
  }

  model(path) {
    if (this.cache.has(path)) return this.cache.get(path);
    const p = this._track(
      new Promise((resolve, reject) => this.gltf.load(url(path), resolve, undefined, (e) => reject(e)))
    );
    this.cache.set(path, p);
    return p;
  }

  /** optional model: resolves null when missing */
  modelOptional(path) {
    return this.model(path).catch(() => null);
  }

  arrayBuffer(path) {
    return this._track(fetch(url(path)).then((r) => {
      if (!r.ok) throw new Error(`${path}: ${r.status}`);
      return r.arrayBuffer();
    }));
  }
}
