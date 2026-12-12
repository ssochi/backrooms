// Asset loading with progress reporting.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const BASE = import.meta.env.BASE_URL || './';
export const url = (p) => BASE + p.replace(/^\//, '');
// Production builds store each .glb as glTF JSON with an embedded buffer
// (<name>.gltf.json, see tools/build/gltf-json.mjs).
const PACKED_MODELS = !!import.meta.env.PROD;

function base64Bytes(s) {
  if (Uint8Array.fromBase64) return Uint8Array.fromBase64(s);
  const t = atob(s);
  const u = new Uint8Array(t.length);
  for (let i = 0; i < t.length; i++) u[i] = t.charCodeAt(i);
  return u;
}

/** zlib (deflate) bytes -> bytes, with the browser's DecompressionStream */
async function inflate(u8) {
  const stream = new Blob([u8]).stream().pipeThrough(new DecompressionStream('deflate'));
  const buf = await new Response(stream).arrayBuffer();
  // (copy into a fresh, aligned buffer: Int16Array views need even offsets)
  return new Uint8Array(buf);
}

/** glTF JSON + its embedded buffer -> GLB bytes, so the loader fetches nothing */
function packGLB(json, bin) {
  const js = new TextEncoder().encode(JSON.stringify(json));
  const jl = (js.length + 3) & ~3;
  const bl = (bin.length + 3) & ~3;
  const out = new Uint8Array(12 + 8 + jl + 8 + bl);
  const dv = new DataView(out.buffer);
  dv.setUint32(0, 0x46546c67, true); // 'glTF'
  dv.setUint32(4, 2, true);
  dv.setUint32(8, out.length, true);
  dv.setUint32(12, jl, true);
  dv.setUint32(16, 0x4e4f534a, true); // JSON
  out.set(js, 20);
  out.fill(0x20, 20 + js.length, 20 + jl);
  dv.setUint32(20 + jl, bl, true);
  dv.setUint32(24 + jl, 0x004e4942, true); // BIN
  out.set(bin, 28 + jl);
  return out.buffer;
}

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
      PACKED_MODELS && path.endsWith('.glb')
        ? this._packedModel(path)
        : new Promise((resolve, reject) => this.gltf.load(url(path), resolve, undefined, (e) => reject(e)))
    );
    this.cache.set(path, p);
    return p;
  }

  async _packedModel(path) {
    const r = await fetch(url(path.replace(/\.glb$/, '.gltf.json')));
    if (!r.ok) throw new Error(`${path}: ${r.status}`);
    const json = await r.json();
    const b = json.buffers && json.buffers[0];
    const m = b && /^data:[^,]*;base64,/.exec(b.uri || '');
    if (!m || json.buffers.length !== 1) throw new Error(`${path}: expected one embedded buffer`);
    const bin = base64Bytes(b.uri.slice(m[0].length));
    delete b.uri;
    const glb = packGLB(json, bin);
    return new Promise((resolve, reject) => this.gltf.parse(glb, '', resolve, reject));
  }

  /** optional model: resolves null when missing */
  modelOptional(path) {
    return this.model(path).catch(() => null);
  }

  /** a zone's rasters.json: each raster is deflated, then base64 (no canvas
   *  readback, so anti-fingerprinting noise cannot touch the bits) */
  rasters(path) {
    return this._track(
      fetch(url(path))
        .then((r) => {
          if (!r.ok) throw new Error(`${path}: ${r.status}`);
          return r.json();
        })
        .then(async (j) => {
          const out = { w: j.w, h: j.h, px: j.px };
          for (const k of ['move', 'sight', 'height']) {
            if (!j[k]) continue;
            const bytes = await inflate(base64Bytes(j[k]));
            out[k] = k === 'height' ? new Int16Array(bytes.buffer, bytes.byteOffset, bytes.byteLength >> 1) : bytes;
          }
          return out;
        })
    );
  }

  arrayBuffer(path) {
    return this._track(this._packed(path).then((b) => b || fetch(url(path)).then((r) => {
      if (!r.ok) throw new Error(`${path}: ${r.status}`);
      return r.arrayBuffer();
    })));
  }

  /** production builds join each audio folder into one file
   *  (tools/build/pack-audio.mjs): a copy of this file's bytes, or null */
  async _packed(path) {
    if (!PACKED_MODELS || !path.startsWith('audio/')) return null;
    if (!this._packIndex) {
      this._packIndex = fetch(url('audio/pack/index.json'))
        .then((r) => (r.ok ? r.json() : null))
        .catch(() => null);
      this._packs = new Map();
    }
    const idx = await this._packIndex;
    const e = idx && idx[path];
    if (!e) return null;
    const [name, off, len] = e;
    if (!this._packs.has(name)) {
      const p = fetch(url(`audio/pack/${name}.mp3`)).then((r) => {
        if (!r.ok) throw new Error(`audio pack ${name}: ${r.status}`);
        return r.arrayBuffer();
      });
      // a failed pack may be retried later
      p.catch(() => this._packs.delete(name));
      this._packs.set(name, p);
    }
    const buf = await this._packs.get(name);
    // decodeAudioData detaches what it is given: hand over a copy
    return buf.slice(off, off + len);
  }
}
