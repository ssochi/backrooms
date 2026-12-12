// Material factory: shared lighting uniforms + per-surface ShaderMaterials.
import * as THREE from 'three';
import { worldVert, worldFrag, dynVert, dynFrag, decalVert, decalFrag, paperFrag } from './shaders.js';

export class Materials {
  constructor() {
    // uniforms shared by every scene material (same objects => one update)
    this.shared = {
      uField: { value: null },
      uEdges: { value: null }, // walls on the edges of each 1.2 m half-cell
      uHC: { value: 96 },
      uSize: { value: 115.2 },
      uLampPos: { value: new THREE.Vector3() },
      uLampDir: { value: new THREE.Vector3(0, 0, -1) },
      uLamp: { value: new THREE.Vector4(Math.cos(0.52), Math.cos(0.2), 0, 0) },
      uLampColor: { value: new THREE.Color(1.0, 0.93, 0.80) },
      uFogColor: { value: new THREE.Color(0.2, 0.18, 0.1) },
      uFogDensity: { value: 0.009 },
      uCamPos: { value: new THREE.Vector3() },
      uTime: { value: 0 },
      uExtraLight: { value: 0 },
      uProbe: { value: null },
      uLmax: { value: 6.0 },
      uWallH: { value: 2.75 },
      uFixtures: { value: null },
      uCells: { value: 48 },
      uLensRadiance: { value: 9.0 },
    };
    this.surfaceTex = { floor: {}, wall: {}, ceiling: {}, grime: null };
    this._dynCache = new Map();
  }

  world(kind, lightmap) {
    const t = this.surfaceTex[kind];
    const s = this.shared;
    const mat = new THREE.ShaderMaterial({
      name: 'world_' + kind,
      vertexShader: worldVert,
      fragmentShader: worldFrag,
      defines: { ['SURF_' + kind.toUpperCase()]: 1 },
      uniforms: {
        uField: s.uField, uEdges: s.uEdges, uHC: s.uHC, uSize: s.uSize, uLampPos: s.uLampPos, uLampDir: s.uLampDir, uLamp: s.uLamp,
        uLampColor: s.uLampColor, uFogColor: s.uFogColor, uFogDensity: s.uFogDensity, uCamPos: s.uCamPos,
        uTime: s.uTime, uExtraLight: s.uExtraLight, uLmax: s.uLmax, uFixtures: s.uFixtures, uCells: s.uCells,
        uLensRadiance: s.uLensRadiance, uWallH: s.uWallH,
        uLM: { value: lightmap || null },
        uHasLM: { value: lightmap ? 1 : 0 },
        uAlbedo: { value: t.albedo || null },
        uNormal: { value: t.normal || t.albedo || null },
        uGrime: { value: this.surfaceTex.grime },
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
        uField: s.uField, uEdges: s.uEdges, uHC: s.uHC, uSize: s.uSize, uLampPos: s.uLampPos, uLampDir: s.uLampDir, uLamp: s.uLamp,
        uLampColor: s.uLampColor, uFogColor: s.uFogColor, uFogDensity: s.uFogDensity, uCamPos: s.uCamPos,
        uTime: s.uTime, uExtraLight: s.uExtraLight, uProbe: s.uProbe, uLmax: s.uLmax, uWallH: s.uWallH,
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
        uOpacity: { value: 1 },
      },
    });
    if (map) map.colorSpace = THREE.SRGBColorSpace;
    if (em) em.colorSpace = THREE.SRGBColorSpace;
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
        uField: s.uField, uEdges: s.uEdges, uHC: s.uHC, uSize: s.uSize, uLampPos: s.uLampPos, uLampDir: s.uLampDir, uLamp: s.uLamp,
        uLampColor: s.uLampColor, uFogColor: s.uFogColor, uFogDensity: s.uFogDensity, uCamPos: s.uCamPos,
        uTime: s.uTime, uExtraLight: s.uExtraLight, uProbe: s.uProbe, uLmax: s.uLmax,
        uMap: { value: map },
        uColor: { value: color || new THREE.Color(1, 1, 1) },
        uOpacity: { value: opts.opacity ?? 1 },
        uGloss: { value: opts.gloss ?? 0.3 },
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
        uField: s.uField, uEdges: s.uEdges, uHC: s.uHC, uSize: s.uSize, uLampPos: s.uLampPos, uLampDir: s.uLampDir, uLamp: s.uLamp,
        uLampColor: s.uLampColor, uFogColor: s.uFogColor, uFogDensity: s.uFogDensity, uCamPos: s.uCamPos,
        uTime: s.uTime, uExtraLight: s.uExtraLight, uProbe: s.uProbe, uLmax: s.uLmax, uWallH: s.uWallH,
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
      },
    });
  }
}
