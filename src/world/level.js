// Level: layout + collision + nav + baked chunks (GLB + lightmap atlas) and the
// wrap-around placement of chunks around the player.
import * as THREE from 'three';
import { Grid } from './grid.js';
import { LightField } from './lightfield.js';
import { Nav } from '../ai/nav.js';

export class Level {
  constructor(name) {
    this.name = name;
    this.root = new THREE.Group();
    this.root.name = 'level_' + name;
    this.chunks = [];
  }

  async load(assets, mats, onStage = () => {}) {
    const base = `levels/${this.name}/`;
    const [layout, col, nav, lmMeta] = await Promise.all([
      assets.json(base + 'layout.json'),
      assets.imageData(base + 'collision.png'),
      assets.imageData(base + 'nav.png'),
      assets.json(base + 'lightmaps.json').catch(() => null),
    ]);
    this.layout = layout;
    this.size = layout.size;
    this.wallH = layout.wallHeight;
    this.wrap = layout.wrap;
    onStage('grid');
    this.grid = new Grid(col, layout.px, layout.wrap);
    this.nav = new Nav(nav, layout, this.grid);
    onStage('light');
    this.lights = new LightField(layout, this.grid);
    mats.shared.uField.value = this.lights.fieldTex;
    mats.shared.uEdges.value = this.lights.edgeTex;
    mats.shared.uHC.value = this.lights.halfCells;
    mats.shared.uFixtures.value = this.lights.fxTex;
    mats.shared.uCells.value = this.lights.cells;
    mats.shared.uSize.value = layout.size;
    mats.shared.uWallH.value = layout.wallHeight;

    // lightmaps
    const lmFiles = new Map();
    if (lmMeta) {
      mats.shared.uLmax.value = lmMeta.lmax;
      for (const c of lmMeta.chunks) lmFiles.set(`${c.cx}_${c.cy}`, c.file);
    }
    this.lmax = lmMeta ? lmMeta.lmax : 6;
    const probeP = lmMeta
      ? assets.texture(base + 'probe.webp', { flipY: false, repeat: true, mips: false })
      : Promise.resolve(null);

    const nC = layout.nChunk;
    const jobs = [];
    for (let cy = 0; cy < nC; cy++) {
      for (let cx = 0; cx < nC; cx++) {
        const key = `${cx}_${cy}`;
        const lmP = lmFiles.has(key)
          ? assets.texture(base + lmFiles.get(key), { flipY: false, mips: false })
          : Promise.resolve(null);
        jobs.push(
          Promise.all([assets.model(base + `chunks/c${key}.glb`), lmP]).then(([gltf, lm]) => {
            const g = gltf.scene;
            g.traverse((o) => {
              if (!o.isMesh) return;
              const n = (o.material && o.material.name) || '';
              const kind = n.includes('floor') ? 'floor' : n.includes('ceiling') ? 'ceiling' : 'wall';
              o.material = mats.world(kind, lm);
              o.matrixAutoUpdate = false;
              o.updateMatrix();
            });
            const ch = {
              cx,
              cy,
              group: g,
              center: new THREE.Vector2((cx + 0.5) * layout.chunkSize, (cy + 0.5) * layout.chunkSize),
            };
            this.root.add(g);
            this.chunks.push(ch);
          })
        );
      }
    }
    await Promise.all(jobs);
    const probe = await probeP;
    if (probe) {
      probe.magFilter = probe.minFilter = THREE.LinearFilter;
      mats.shared.uProbe.value = probe;
    } else {
      // flat fallback probe
      const d = new Uint8Array([200, 196, 180, 255]);
      const t = new THREE.DataTexture(d, 1, 1);
      t.needsUpdate = true;
      mats.shared.uProbe.value = t;
    }
    onStage('done');
  }

  feature(type) {
    return this.layout.features.find((f) => f.type === type);
  }
  features(type) {
    return this.layout.features.filter((f) => f.type === type);
  }

  /** world offset (multiple of size) that brings map point (x,z) nearest to (px,pz) */
  wrapOffset(x, z, px, pz) {
    if (!this.wrap) return [0, 0];
    const S = this.size;
    return [Math.round((px - x) / S) * S, Math.round((pz - z) / S) * S];
  }

  /** place every chunk at the wrap copy nearest the player */
  updateWrap(px, pz) {
    for (const ch of this.chunks) {
      const [ox, oz] = this.wrapOffset(ch.center.x, ch.center.y, px, pz);
      if (ch.group.position.x !== ox || ch.group.position.z !== oz) {
        ch.group.position.set(ox, 0, oz);
      }
    }
  }
}
