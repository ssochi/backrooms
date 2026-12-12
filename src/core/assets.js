// Asset loading with progress reporting.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const BASE = import.meta.env.BASE_URL || './';
export const url = (p) => BASE + p.replace(/^\//, '');

export class Assets {
  constructor() {
    this.gltf = new GLTFLoader();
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

  /** raw pixel data of an image (for collision / nav rasters) */
  imageData(path) {
    return this._track(
      new Promise((resolve, reject) => {
        const img = new Image();
        img.onload = () => {
          const c = document.createElement('canvas');
          c.width = img.width;
          c.height = img.height;
          const g = c.getContext('2d', { willReadFrequently: true });
          g.drawImage(img, 0, 0);
          resolve(g.getImageData(0, 0, img.width, img.height));
        };
        img.onerror = () => reject(new Error('image ' + path));
        img.src = url(path);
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
