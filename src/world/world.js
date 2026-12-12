// The tape is a graph of zones (docs/DESIGN_V2.md §9.1) joined by connectors:
// a fire stair, a drop through a hole, a gap in a wall. Near a connector the
// next zone loads in the background, in slices so nothing stalls. Inside the
// connector, where both zones carry the same few metres of building, the game
// swaps zones in one frame and puts you at the same spot in the new zone's
// coordinates (a "re-root"). Then the old zone is freed.
//
// A connector is a zone feature {type:'connector', id, to, frame:[x,y,z,yaw]};
// the zone on the other side has a connector with the same id whose frame
// marks the same physical spot.
import * as THREE from 'three';
import { Zone } from './zone.js';
import { Props } from './props.js';
import { STRINGS } from '../game/strings.js';
import { ZONE_SOUNDS } from '../audio/soundscape.js';
import { wrapDelta } from '../core/util.js';

const nextFrame = () => new Promise((r) => requestAnimationFrame(() => r()));

export class World {
  constructor(game) {
    this.g = game;
    this.next = null; // {id, zone, props, ready, done, error}
  }

  /** start loading zone `id` in the background; resolves when it can be entered */
  prefetch(id) {
    if (this.next && this.next.id === id) return this.next.ready;
    if (this.next && !this.next.done) return this.next.ready.then(() => this.prefetch(id));
    const g = this.g;
    const zone = new Zone(id);
    const rec = { id, zone, props: null, done: false, error: null, t0: performance.now() };
    const mark = (k) => (rec.phases[k] = Math.round(performance.now() - rec.t0));
    rec.phases = {};
    rec.ready = (async () => {
      // the zone's own sounds decode alongside it
      const sounds = ZONE_SOUNDS[id] && g.audio.ctx ? g.audio.load(ZONE_SOUNDS[id], g.assets).catch(() => {}) : null;
      await zone.load(g.assets, g.mats, () => {}, { background: true, mark });
      mark('zone');
      const props = new Props(zone, g.mats, g.assets);
      await props.load();
      props.build();
      await props.ready;
      mark('props');
      await props.writeNotes(g.ui.lang, STRINGS);
      mark('notes');
      rec.props = props;
      await this._warm(zone, props, mark);
      if (sounds) await sounds;
      rec.done = true;
      rec.ms = performance.now() - rec.t0;
      return rec;
    })();
    rec.ready.catch((e) => {
      rec.error = e;
      console.error('zone prefetch failed:', id, e);
    });
    this.next = rec;
    return rec.ready;
  }

  /** upload the new zone's textures a few per frame, then compile its shaders */
  async _warm(zone, props, mark = () => {}) {
    const g = this.g;
    if (g.renderer.norender) return;
    const gl = g.renderer.gl;
    const texs = new Set();
    const add = (v) => {
      if (v && v.isTexture && !v.isRenderTargetTexture) texs.add(v);
    };
    for (const root of [zone.root, props.root]) {
      root.traverse((o) => {
        const mats = o.material ? (Array.isArray(o.material) ? o.material : [o.material]) : [];
        for (const m of mats) {
          if (m.uniforms) for (const k in m.uniforms) add(m.uniforms[k].value);
          for (const k of ['map', 'normalMap', 'aoMap', 'emissiveMap']) add(m[k]);
        }
      });
    }
    let i = 0;
    for (const t of texs) {
      gl.initTexture(t);
      if (++i % 3 === 0) await nextFrame();
    }
    mark('textures');
    // shaders: most programs exist already (same materials as the zone you
    // are in); compile the rest off to the side
    const tmp = new THREE.Scene();
    tmp.add(zone.root, props.root);
    try {
      if (gl.compileAsync) await gl.compileAsync(tmp, g.camera);
      else gl.compile(tmp, g.camera);
    } catch (e) {
      console.warn('compile', e);
    }
    tmp.remove(zone.root, props.root);
    mark('shaders');
  }

  /** the connector record `id` in a zone */
  static connector(zone, id) {
    return zone.layout.features.find((f) => f.type === 'connector' && f.id === id) || null;
  }

  /** swap to the prefetched zone through connector `connId` (in one frame) */
  swap(connId) {
    const g = this.g;
    const rec = this.next;
    if (!rec || !rec.done) return false;
    const old = g.level, oldProps = g.props;
    if (connId) {
      const cs = World.connector(old, connId), ct = World.connector(rec.zone, connId);
      if (!cs || !ct) {
        console.warn('no connector', connId, !!cs, !!ct);
        return false;
      }
      this.reroot(old, cs.frame, ct.frame);
    }
    // the scene and the shared uniforms
    g.scene.remove(old.root);
    g.scene.remove(oldProps.root);
    g.scene.add(rec.zone.root);
    g.scene.add(rec.props.root);
    rec.zone.bind(g.mats);
    g.level = rec.zone;
    g.props = rec.props;
    g.player.level = rec.zone;
    g.entity.setLevel(rec.zone);
    g.audio.level = rec.zone;
    g.soundscape.setLevel(rec.zone);
    rec.zone.updateWrap(g.player.x, g.player.z);
    rec.props.updateWrap(g.player.x, g.player.z);
    this.next = null;
    // the old zone goes once this frame has drawn without it
    requestAnimationFrame(() => {
      old.dispose();
      oldProps.dispose();
    });
    return true;
  }

  /** move the player (and the camera's springs) from frame a in zone `from`
   *  to frame b: the same place relative to the frame */
  reroot(from, a, b) {
    const g = this.g, p = g.player;
    const [sx, sy, sz, sa] = a, [tx, ty, tz, ta] = b;
    const dx = from.wrap ? wrapDelta(sx, p.x, from.size) : p.x - sx;
    const dz = from.wrap ? wrapDelta(sz, p.z, from.size) : p.z - sz;
    // world = R(yaw) local with R(a)(x, z) = (x cos a + z sin a, -x sin a + z cos a)
    const lx = dx * Math.cos(sa) - dz * Math.sin(sa);
    const lz = dx * Math.sin(sa) + dz * Math.cos(sa);
    const c = Math.cos(ta), s = Math.sin(ta);
    p.x = tx + lx * c + lz * s;
    p.z = tz - lx * s + lz * c;
    p.y += ty - sy;
    const da = ta - sa;
    p.yaw += da;
    const vx = p.vx, vz = p.vz;
    p.vx = vx * Math.cos(da) + vz * Math.sin(da);
    p.vz = -vx * Math.sin(da) + vz * Math.cos(da);
    g.rig.yawS.v += da;
    g.rig.prevYaw += da;
  }
}
