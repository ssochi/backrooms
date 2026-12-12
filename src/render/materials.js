// Material factory: shared lighting uniforms + per-surface ShaderMaterials.
import * as THREE from 'three';
import { worldVert, worldFrag, dynVert, dynFrag, decalVert, decalFrag, paperFrag } from './shaders.js';

export class Materials {
  constructor() {
    // uniforms shared by every scene material (same objects => one update)
    this.shared = {
      uField: { value: null },
      uFieldRes: { value: new THREE.Vector2(192, 192) },
      uFieldWrap: { value: 1 },
      uLmLog: { value: 0 },
      uLmA0: { value: 0.02 },
      uLmK: { value: Math.log(1 + 6 / 0.02) },
      uLmax: { value: 6.0 },
      uProbe: { value: null },
      uProbeSize: { value: new THREE.Vector2(115.2, 115.2) },
      uLampPos: { value: new THREE.Vector3() },
      uLampDir: { value: new THREE.Vector3(0, 0, -1) },
      uLamp: { value: new THREE.Vector4(Math.cos(0.52), Math.cos(0.2), 0, 0) },
      uLampColor: { value: new THREE.Color(1.0, 0.93, 0.80) },
      uFogColor: { value: new THREE.Color(0.2, 0.18, 0.1) },
      uFogDensity: { value: 0.009 },
      uCamPos: { value: new THREE.Vector3() },
      uTime: { value: 0 },
      uExtraLight: { value: 0 },
      uWallH: { value: 2.75 },
      uFixtures: { value: null },
      uCells: { value: 48 },
      uLensRadiance: { value: 9.0 },
    };
    this.surfaceTex = { floor: {}, wall: {}, ceiling: {}, grime: null };
    this._dynCache = new Map();
    this._white = null;
  }

  /** the shared uniforms every scene shader reads (commonPars) */
  common() {
    const s = this.shared;
    return {
      uField: s.uField, uFieldRes: s.uFieldRes, uFieldWrap: s.uFieldWrap,
      uLmLog: s.uLmLog, uLmA0: s.uLmA0, uLmK: s.uLmK, uLmax: s.uLmax, uProbeSize: s.uProbeSize,
      uLampPos: s.uLampPos, uLampDir: s.uLampDir, uLamp: s.uLamp, uLampColor: s.uLampColor,
      uFogColor: s.uFogColor, uFogDensity: s.uFogDensity, uCamPos: s.uCamPos,
      uTime: s.uTime, uExtraLight: s.uExtraLight,
    };
  }

  white() {
    if (!this._white) {
      this._white = new THREE.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1);
      this._white.needsUpdate = true;
    }
    return this._white;
  }

  /** a baked world surface. kind: floor | wall | ceiling | generic.
   *  opts: { lmUV1 (lightmap in the second uv set), grid (troffer lenses),
   *          albedo, normal (textures), tint [r,g,b], tile (m), base, baseH } */
  world(kind, lightmap, opts = {}) {
    const t = this.surfaceTex[kind] || {};
    const s = this.shared;
    const defines = { ['SURF_' + kind.toUpperCase()]: 1 };
    if (opts.lmUV1) defines.LM_UV1 = 1;
    if (kind === 'ceiling' && (opts.grid ?? true)) defines.FIXTURE_GRID = 1;
    const albedo = opts.albedo || t.albedo || this.white();
    const normal = opts.normal || t.normal || null;
    const tint = opts.tint || [1, 1, 1];
    const mat = new THREE.ShaderMaterial({
      name: 'world_' + kind,
      vertexShader: worldVert,
      fragmentShader: worldFrag,
      defines,
      uniforms: {
        ...this.common(),
        uFixtures: s.uFixtures, uCells: s.uCells, uLensRadiance: s.uLensRadiance, uWallH: s.uWallH,
        uLM: { value: lightmap || null },
        uHasLM: { value: lightmap ? 1 : 0 },
        uAlbedo: { value: albedo },
        uNormal: { value: normal || albedo },
        uHasNormal: { value: normal ? 1 : 0 },
        uGrime: { value: this.surfaceTex.grime },
        uTint: { value: new THREE.Vector3(tint[0], tint[1], tint[2]) },
        uTile: { value: opts.tile || (kind === 'floor' ? 1.6 : kind === 'wall' ? 1.2 : 1.0) },
        uBase: { value: new THREE.Vector4(...(opts.base || [0.62, 0.55, 0.3]), opts.baseH ?? 0.1) },
        uDamp: { value: new THREE.Vector3(...(opts.damp || [1, 0, 0.5])) },
        uGrimeAmt: { value: opts.grime ?? 0 },
        uEmit: { value: new THREE.Vector3(...(opts.emit || [0, 0, 0])) },
        uUvRot: { value: opts.uvRot ? 1 : 0 },
      },
    });
    return mat;
  }

  /** convert a GLTF (MeshStandardMaterial) into our probe-lit material */
  dynamic(src, opts = {}) {
    const s = this.shared;
    const map = src && src.map ? src.map : null;
    const ao = src && src.aoMap ? src.aoMap : null;
    const em = src && src.emissiveMap ? src.emissiveMap : null;
    const color = src && src.color ? src.color.clone() : new THREE.Color(0.5, 0.5, 0.5);
    const mat = new THREE.ShaderMaterial({
      name: 'dyn_' + (src ? src.name : 'x'),
      vertexShader: dynVert,
      fragmentShader: dynFrag,
      side: opts.side ?? (src ? src.side : THREE.FrontSide),
      vertexColors: !!(src && src.vertexColors),
      uniforms: {
        ...this.common(),
        uProbe: s.uProbe, uWallH: s.uWallH,
        uMap: { value: map },
        uHasMap: { value: map ? 1 : 0 },
        uAO: { value: ao },
        uHasAO: { value: ao ? 1 : 0 },
        uColor: { value: color },
        uRough: { value: opts.rough ?? (src && src.roughness !== undefined ? src.roughness : 0.8) },
        uMetal: { value: opts.metal ?? (src && src.metalness !== undefined ? src.metalness : 0) },
        uEmissive: { value: opts.emissive || new THREE.Color(0, 0, 0) },
        uEmMap: { value: em },
        uHasEmMap: { value: em ? 1 : 0 },
        uEmFlipY: { value: 0 },
        uOpacity: { value: 1 },
        uBlend: { value: 1 },
        // (the floor-light probe read a little in front of a face: a poster
        // on a wall, a cabinet's front, not the black inside the wall)
        uProbeOff: { value: opts.probeOff ?? 0.25 },
      },
    });
    if (map) map.colorSpace = THREE.SRGBColorSpace;
    if (em) em.colorSpace = THREE.SRGBColorSpace;
    // a see-through glTF material (alphaMode BLEND, no texture: a bottle, a
    // cabinet's glass) is blended over what is behind it
    if (src && src.transparent && src.opacity < 0.999 && !map) {
      mat.transparent = true;
      mat.depthWrite = false;
      mat.uniforms.uBlend.value = src.opacity;
    }
    return mat;
  }

  /** replace every material in an object tree with probe-lit dynamic materials */
  convert(root, overrides = {}) {
    root.traverse((o) => {
      if (!o.isMesh) return;
      const conv = (m) => {
        const key = m.uuid;
        if (overrides[m.name]) return overrides[m.name](m);
        if (!this._dynCache.has(key)) this._dynCache.set(key, this.dynamic(m));
        return this._dynCache.get(key);
      };
      o.material = Array.isArray(o.material) ? o.material.map(conv) : conv(o.material);
      o.frustumCulled = !o.isSkinnedMesh;
    });
    return root;
  }

  decal(map, color, opts = {}) {
    const s = this.shared;
    return new THREE.ShaderMaterial({
      name: 'decal',
      vertexShader: decalVert,
      fragmentShader: decalFrag,
      transparent: true,
      depthWrite: false,
      polygonOffset: true,
      polygonOffsetFactor: -2,
      polygonOffsetUnits: -2,
      uniforms: {
        ...this.common(),
        uProbe: s.uProbe,
        uMap: { value: map },
        uColor: { value: color || new THREE.Color(1, 1, 1) },
        uOpacity: { value: opts.opacity ?? 1 },
        uGloss: { value: opts.gloss ?? 0.3 },
        uDecalN: { value: new THREE.Vector3(...(opts.normal || [0, 1, 0])) },
        uRetro: { value: opts.retro ?? 0 },
      },
    });
  }

  /** handwritten paper: page canvas texture + shared scanned detail maps */
  paper(map, detail, opts = {}) {
    const s = this.shared;
    return new THREE.ShaderMaterial({
      name: 'paper',
      vertexShader: dynVert,
      fragmentShader: paperFrag,
      side: THREE.DoubleSide,
      uniforms: {
        ...this.common(),
        uProbe: s.uProbe, uWallH: s.uWallH,
        uMap: { value: map },
        uGrain: { value: detail.grain },
        uGrainN: { value: detail.grainN },
        uCreaseN: { value: detail.creaseN },
        uCreaseAO: { value: detail.creaseAO },
        uCreaseXf: { value: opts.creaseXf || new THREE.Vector4(1, 1, 0, 0) },
        uCrease: { value: opts.crease ?? 0.5 },
        uGrainRep: { value: opts.grainRep || new THREE.Vector2(3, 4) },
        uBack: { value: opts.back || new THREE.Color(0.85, 0.83, 0.77) },
        uLampScale: { value: 1 },
        // > 0 for a sheet taped to a wall or a door: read the floor-light
        // probe that far out in front of it, not in the dark inside the wall
        uProbeOff: { value: opts.probeOff ?? 0 },
        uLightGain: { value: 1 },
      },
    });
  }
}
