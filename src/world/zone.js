// Zone: one self-contained space of the tape (written by
// tools/zones/zonekit.py, baked by tools/blender/build_zone.py, encoded by
// tools/zones/encode.py): rasters, lights, nav, baked chunk models with their
// lightmaps, features. Replaces v1's Level and keeps its API (size, wallH,
// wrap, grid, nav, lights, layout, feature(s), wrapOffset, updateWrap, root).
import * as THREE from 'three';
import { Grid, WATER } from './grid.js';
import { LightField } from './lightfield.js';
import { Nav } from '../ai/nav.js';
import { kitFor } from './surfaces.js';

export class Zone {
  constructor(id) {
    this.id = id;
    this.name = id;
    this.root = new THREE.Group();
    this.root.name = 'zone_' + id;
    this.chunks = [];
    this._textures = [];
    this._materials = [];
  }

  /** a path inside the zone's folder, or from the site root if it starts with / */
  path(p) {
    return p.startsWith('/') ? p.slice(1) : `zones/${this.id}/${p}`;
  }

  /** opts.background: build the nav and light field in slices between frames
   *  and do not bind (the zone becomes current later, see World) */
  async load(assets, mats, onStage = () => {}, opts = {}) {
    const bg = !!opts.background;
    const pause = () => new Promise((r) => requestAnimationFrame(() => r()));
    const zj = await assets.json(this.path('zone.json'));
    this.layout = zj;
    this.kind = zj.kind;
    this.W = zj.size[0];
    this.D = zj.size[1];
    this.wrap = !!zj.wrap;
    this.size = this.wrap ? this.W : Infinity;
    this.wallH = zj.ceil;
    onStage('grid');
    const ras = await assets.rasters(this.path(zj.rasters || 'rasters.json'));
    this.grid = new Grid(ras, ras.px, this.wrap);
    this.nav = new Nav(null, zj, this.grid, { defer: bg });
    if (bg) await this.nav.buildAsync(pause);
    if (opts.mark) opts.mark('nav');
    onStage('light');
    this.lights = new LightField(
      { W: this.W, D: this.D, wrap: this.wrap, kind: zj.kind, lights: zj.lights, seed: zj.seed, ceil: zj.ceil, fixtureGrid: zj.fixtureGrid },
      this.grid,
      { defer: bg }
    );
    if (bg) await this.lights.buildAsync(pause);
    if (opts.mark) opts.mark('lightfield');
    const lm = zj.lm || null;
    this.lmEnc = lm ? lm.enc : null;

    // surface kits: textures shared by every chunk of the zone
    const kitTex = new Map();
    const tex = (p, o) => {
      if (!p) return Promise.resolve(null);
      const key = p + JSON.stringify(o);
      if (!kitTex.has(key)) kitTex.set(key, assets.texture(p, o).then((t) => (this._textures.push(t), t)).catch(() => null));
      return kitTex.get(key);
    };
    const aniso = mats.aniso || 1;
    const surf = {};
    await Promise.all(
      Object.entries(zj.surfaces || {}).map(async ([name, rec]) => {
        const k = kitFor(rec);
        const [albedo, normal] = await Promise.all([
          tex(k.albedo, { srgb: true, repeat: true, aniso }),
          tex(k.normal, { repeat: true, aniso }),
        ]);
        surf[name] = { kit: k, albedo, normal };
      })
    );

    const probeP = lm && lm.probe
      ? assets.texture(this.path(lm.probe.file), { flipY: false, repeat: this.wrap, mips: false })
      : Promise.resolve(null);
    const jobs = [];
    for (const c of zj.chunks) {
      const key = `${c.cx}_${c.cz}`;
      const lmRec = lm && lm.chunks && lm.chunks[key];
      const lmP = lmRec ? assets.texture(this.path(lmRec.file), { flipY: false, mips: false }) : Promise.resolve(null);
      const model = c.model || `chunks/c${key}.glb`;
      jobs.push(
        Promise.all([assets.model(this.path(model)), lmP]).then(([gltf, lmTex]) => {
          if (lmTex) this._textures.push(lmTex);
          const g = gltf.scene;
          g.traverse((o) => {
            if (!o.isMesh) return;
            const n = (o.material && o.material.name) || '';
            const s = surf[n] || surf[Object.keys(surf).find((k) => n.startsWith(k))] || null;
            const two = !!o.geometry.attributes.uv1;
            const k = s ? s.kit : { variant: 'generic' };
            const m = mats.world(k.variant, lmTex, {
              lmUV1: two,
              grid: k.grid,
              albedo: s && s.albedo,
              normal: s && s.normal,
              tint: k.tint,
              tile: k.tile,
              base: k.base,
              baseH: k.baseH,
              damp: k.damp,
              grime: k.grime,
              emit: k.emit,
              uvRot: k.uvRot,
            });
            this._materials.push(m);
            o.material = m;
            o.matrixAutoUpdate = false;
            o.updateMatrix();
          });
          this.root.add(g);
          this.chunks.push({
            cx: c.cx,
            cz: c.cz,
            group: g,
            center: new THREE.Vector2((c.cx + 0.5) * zj.chunk, (c.cz + 0.5) * zj.chunk),
          });
        })
      );
    }
    await Promise.all(jobs);
    this.probe = await probeP;
    if (this.probe) {
      this.probe.magFilter = this.probe.minFilter = THREE.LinearFilter;
      this._textures.push(this.probe);
    }
    this.probeSize = lm && lm.probe ? [lm.probe.res[0] * lm.probe.cell, lm.probe.res[1] * lm.probe.cell] : [this.W, this.D];
    if (!bg) this.bind(mats);
    onStage('done');
  }

  /** point the shared (per-zone) uniforms at this zone */
  bind(mats) {
    const s = mats.shared;
    const L = this.lights;
    s.uField.value = L.fieldTex;
    s.uFieldRes.value.set(L.resX, L.resZ);
    s.uFieldWrap.value = this.wrap ? 1 : 0;
    s.uFixtures.value = L.fxTex;
    s.uCells.value = L.cells;
    s.uWallH.value = this.wallH;
    const lm = this.layout.lm || {};
    s.uLmLog.value = lm.enc === 'log' ? 1 : 0;
    s.uLmA0.value = lm.a0 || 0.02;
    s.uLmax.value = lm.lmax || 6;
    s.uLmK.value = Math.log(1 + (lm.lmax || 6) / (lm.a0 || 0.02));
    s.uProbeSize.value.set(this.probeSize[0], this.probeSize[1]);
    // air: fog colour and density per zone (zone.json "atmos")
    const at = this.layout.atmos || {};
    if (!mats.fog0) mats.fog0 = [s.uFogColor.value.clone(), s.uFogDensity.value];
    if (at.fog) s.uFogColor.value.setRGB(at.fog[0], at.fog[1], at.fog[2]);
    else s.uFogColor.value.copy(mats.fog0[0]);
    s.uFogDensity.value = at.density !== undefined ? at.density : mats.fog0[1];
    if (this.probe) s.uProbe.value = this.probe;
    else {
      const t = new THREE.DataTexture(new Uint8Array([200, 196, 180, 255]), 1, 1);
      t.needsUpdate = true;
      s.uProbe.value = t;
    }
  }

  feature(type) {
    return this.layout.features.find((f) => f.type === type);
  }

  /** how deep the water is at (x,z): 0 outside a pool (zone meta.water.y is
   *  the surface; the floor under it is the height raster) */
  waterDepth(x, z) {
    const w = this.layout.meta && this.layout.meta.water;
    if (!w || !this.grid || !(this.grid.flagsAt(x, z) & WATER)) return 0;
    return Math.max(0, w.y - this.grid.heightAt(x, z));
  }
  features(type) {
    return this.layout.features.filter((f) => f.type === type);
  }

  /** world offset (multiple of size) that brings map point (x,z) nearest to (px,pz) */
  wrapOffset(x, z, px, pz) {
    if (!this.wrap) return [0, 0];
    return [Math.round((px - x) / this.W) * this.W, Math.round((pz - z) / this.D) * this.D];
  }

  /** place every chunk at the wrap copy nearest the player */
  updateWrap(px, pz) {
    if (!this.wrap) return;
    for (const ch of this.chunks) {
      const [ox, oz] = this.wrapOffset(ch.center.x, ch.center.y, px, pz);
      if (ch.group.position.x !== ox || ch.group.position.z !== oz) ch.group.position.set(ox, 0, oz);
    }
  }

  /** free everything this zone put on the GPU */
  dispose() {
    this.root.traverse((o) => {
      if (o.isMesh) o.geometry.dispose();
    });
    for (const m of this._materials) m.dispose();
    for (const t of this._textures) t.dispose();
    this.lights.dispose();
    if (this.root.parent) this.root.parent.remove(this.root);
    this._materials.length = 0;
    this._textures.length = 0;
    this.chunks.length = 0;
  }
}
