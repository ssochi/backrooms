// "The Tall One": stalks out of sight, peeks, mimics voices, charges screaming
// when it sees you, and loses interest when you break line of sight or slip
// through a gap it cannot fit through.
import * as THREE from 'three';
import { clamp, damp, angleDelta, wrapDelta, mod, rng } from '../core/util.js';

const RADIUS = 0.36;
const WALK = 1.0;
const RUN = 3.45;

export class TallOne {
  constructor(level, mats, assets, audio) {
    this.level = level;
    this.fy = 0; // floor height under it
    this.mats = mats;
    this.assets = assets;
    this.audio = audio;
    this.root = new THREE.Group();
    this.root.name = 'tall_one';
    this.root.visible = false;
    this.x = 0;
    this.z = 0;
    this.yaw = 0;
    this.speed = 0;
    this.state = 'hidden';
    this.stateT = 0;
    this.path = null;
    this.pathT = 0;
    this.target = null;
    this.seen = false; // sees the player
    this.lastSeen = null;
    this.lostT = 0;
    this.chaseT = 0;
    this.stepAcc = 0;
    this.actions = {};
    this.current = null;
    this.onCapture = null;
    this.R = rng(31337);
    this.visibleToPlayer = false;
    this.screamCooldown = 0;
    this.breathT = 0;
  }

  async load() {
    const gltf = await this.assets.modelOptional('models/entity/tall_one.glb');
    if (gltf) {
      this.model = gltf.scene;
      this.mats.convert(this.model, {});
      this.model.traverse((o) => {
        if (o.isMesh) {
          o.frustumCulled = false;
          const u = o.material.uniforms;
          if (u) {
            u.uRough.value = 0.42;
            u.uMetal.value = 0.0;
          }
        }
      });
      this.mixer = new THREE.AnimationMixer(this.model);
      for (const clip of gltf.animations) {
        const a = this.mixer.clipAction(clip);
        this.actions[clip.name.toLowerCase()] = a;
      }
    } else {
      this.model = this._fallback();
    }
    this.root.add(this.model);
    this.play('idle');
  }

  _fallback() {
    // crude stand-in: a stooped, very thin dark figure with long arms
    const g = new THREE.Group();
    const mat = this.mats.dynamic(null, { rough: 0.45 });
    mat.uniforms.uColor.value.setRGB(0.03, 0.025, 0.022);
    const limb = (len, r, x, y, z, rx, rz) => {
      const geo = new THREE.CylinderGeometry(r * 0.7, r, len, 5);
      geo.translate(0, -len / 2, 0);
      const m = new THREE.Mesh(geo, mat);
      m.position.set(x, y, z);
      m.rotation.set(rx, 0, rz);
      g.add(m);
      return m;
    };
    limb(1.55, 0.03, -0.09, 1.6, 0, 0, 0.03);
    limb(1.55, 0.03, 0.09, 1.6, 0, 0, -0.03);
    const torso = limb(1.0, 0.06, 0, 2.55, -0.05, -0.25, 0);
    torso.rotation.x = Math.PI - 0.25;
    torso.position.y = 1.6;
    limb(1.9, 0.022, -0.2, 2.45, 0.1, 0.1, 0.12);
    limb(1.9, 0.022, 0.2, 2.45, 0.1, 0.1, -0.12);
    const head = new THREE.Mesh(new THREE.IcosahedronGeometry(0.13, 1), mat);
    head.position.set(0, 2.62, 0.18);
    g.add(head);
    return g;
  }

  play(name, fade = 0.25, once = false) {
    const a = this.actions[name];
    if (!a || this.current === a) return;
    a.reset();
    a.setLoop(once ? THREE.LoopOnce : THREE.LoopRepeat, Infinity);
    a.clampWhenFinished = once;
    a.enabled = true;
    a.play();
    if (this.current) this.current.crossFadeTo(a, fade, false);
    this.current = a;
    this.currentName = name;
  }

  spawn(x, z, yaw, state = 'scripted') {
    [this.x, this.z] = this.level.grid.nearestFree(x, z, RADIUS);
    this.fy = this._floor();
    this.yaw = yaw;
    this.root.visible = true;
    this.setState(state);
  }

  despawn() {
    this.root.visible = false;
    this.setState('hidden');
    this.path = null;
  }

  /** asleep, folded into a corner: it does nothing until wake() */
  sleep(x, z, yaw) {
    this.x = x;
    this.z = z;
    this.fy = this._floor();
    this.yaw = yaw;
    this.speed = 0;
    this.root.visible = true;
    this.wakeTo = null;
    this.setState('sleep');
    this.play(this.actions.sleep ? 'sleep' : 'idle', 0);
  }

  /** it unfolds and gets up (the wake clip), then screams and comes */
  wake() {
    if (this.state !== 'sleep') return;
    this.setState('wake');
    this.play(this.actions.wake ? 'wake' : 'idle', 0.2, true);
  }

  /** another zone became current (it starts hidden there) */
  setLevel(lv) {
    this.level = lv;
    this.despawn();
  }

  /** the floor under it (zones with more than one floor level, stairs) */
  _floor() {
    const g = this.level && this.level.grid;
    return g && g.heightAt ? g.heightAt(this.x, this.z) : 0;
  }

  setState(s) {
    this.state = s;
    this.stateT = 0;
    this.path = null;
    this.pathT = 0;
  }

  /** walk / run along a nav path to (tx,tz) */
  goTo(tx, tz, run = false) {
    this.target = [tx, tz];
    this.running = run;
    this._repath();
  }

  _repath() {
    if (!this.target) return;
    const nav = this.level.nav;
    const res = nav.path(this.x, this.z, this.target[0], this.target[1], { partial: true, maxNodes: 5000 });
    if (!res) {
      this.path = null;
      return;
    }
    this.path = nav.smooth(res.points, this.x, this.z, true);
    this.pathCost = res.cost;
    this.pathFound = res.found;
  }

  canSee(px, pz, lit, lampOn) {
    const S = this.level.size;
    const dx = wrapDelta(this.x, px, S), dz = wrapDelta(this.z, pz, S);
    const d = Math.hypot(dx, dz);
    const range = lampOn ? 34 : lit > 0.3 ? 26 : 9;
    if (d > range) return false;
    return this.level.grid.los(this.x, this.z, this.x + dx, this.z + dz);
  }

  update(dt, player, ctx) {
    if (this.state === 'hidden') return;
    this.stateT += dt;
    // up and down stairs smoothly (the height raster steps)
    this.fy += (this._floor() - this.fy) * Math.min(1, dt * 8);
    this.screamCooldown -= dt;
    const S = this.level.size;
    const grid = this.level.grid;
    const pdx = wrapDelta(this.x, player.x, S), pdz = wrapDelta(this.z, player.z, S);
    const pd = Math.hypot(pdx, pdz);
    this.distToPlayer = pd;
    const lit = this.level.lights.litness(player.x, player.z);
    this.seen = this.canSee(player.x, player.z, lit, player.lampOn);

    let wantSpeed = 0;
    let face = null;

    switch (this.state) {
      case 'sleep':
        break;
      case 'wake': {
        const dur = this.actions.wake ? this.actions.wake.getClip().duration : 1.0;
        // it sleeps closer to the walls than it can walk: as it unfolds it
        // comes out of the corner onto open floor
        if (!this.wakeTo) this.wakeTo = this.level.grid.nearestFree(this.x, this.z, RADIUS);
        if (this.stateT > dur * 0.45) {
          const k = Math.min(1, dt * 2.2);
          this.x += (this.wakeTo[0] - this.x) * k;
          this.z += (this.wakeTo[1] - this.z) * k;
        }
        if (this.stateT > dur - 0.12) {
          [this.x, this.z] = this.wakeTo;
          this.wakeTo = null;
          this.setState('scream');
          if (this.audio) this.audio.play3D('entity_scream_near', this.x, this.fy + 2.4, this.z, { gain: 1.5, ref: 4 });
          this.screamCooldown = 8;
          if (ctx.onChase) ctx.onChase();
        }
        break;
      }
      case 'scripted':
      case 'walkoff': {
        wantSpeed = this.path ? (this.running ? RUN : WALK) : 0;
        if (!this.path && this.state === 'walkoff') this.despawn();
        break;
      }
      case 'stand': {
        face = [pdx, pdz];
        break;
      }
      case 'hunt': {
        // stride to the last noise; switch to chase on sight, or when it is
        // close enough to hear you breathe
        wantSpeed = WALK * (ctx.huntSpeed || 2.1);
        if ((this.seen && pd < 22) || (pd < 6 && ctx.allowChase !== false)) this._startChase(ctx);
        else if (!this.path && this.stateT > 1) this.setState('search');
        break;
      }
      case 'scream': {
        face = [pdx, pdz];
        // whoever hears it can run again, for a while: a player who ran
        // while it was only hunting is not caught for being out of breath
        if (player.adrenaline) player.adrenaline(0.7);
        if (this.stateT > 1.25) {
          this.setState('chase');
          this.chaseT = 0;
          this.lostT = 0;
        }
        break;
      }
      case 'chase': {
        this.chaseT += dt;
        // it hears a running player even without line of sight
        const hears = player.lastNoise > 0.5 && pd < 24;
        if (this.seen || hears) this.lastSeen = [player.x, player.z];
        if (this.seen) this.lostT = 0;
        else this.lostT += dt;
        // repath often; aim straight when visible
        this.pathT -= dt;
        if (this.pathT <= 0) {
          this.pathT = 0.3;
          this.target = this.seen || hears ? [this.x + pdx, this.z + pdz] : this.lastSeen || [this.x + pdx, this.z + pdz];
          this._repath();
        }
        // pacing (rubber band): closes in fast from afar, settles a few metres
        // behind a running player, and only catches one who stops or walks
        const prun = player.running || player.speed > 2.6;
        let sp;
        if (pd > 10) sp = 5.0;
        else if (pd > 6) sp = 3.75;
        else if (prun) sp = pd < 3 ? 3.15 : 3.45;
        else sp = 3.4;
        if (ctx.gentle) sp *= ctx.gentle;
        wantSpeed = sp;
        // the player slipped into a place we cannot follow (path cost explodes)
        const unreachable = this.pathFound === false || (this.pathCost && this.pathCost > pd * 2.6 + 12);
        if ((this.lostT > 6 && pd > 12 && !hears) || (unreachable && !this.seen && this.lostT > 1.5) || this.chaseT > (ctx.maxChase || 45)) {
          this.setState('search');
          this.searchT = 0;
          if (ctx.onLost) ctx.onLost();
        }
        // capture
        if (pd < 0.95 && this.seen) {
          this.setState('stand');
          if (this.onCapture) this.onCapture();
        }
        break;
      }
      case 'reach': {
        // came to a crack it cannot fit through: reach in, scream, give up
        if (this.path) wantSpeed = RUN * 0.92;
        else {
          face = [pdx, pdz];
          if (!this.reached) {
            this.reached = true;
            this.reachT = 0;
            if (this.audio) this.audio.play3D('entity_scream_near', this.x, this.fy + 2.4, this.z, { gain: 1.5, ref: 4 });
            if (ctx.onReach) ctx.onReach();
          }
          this.reachT += dt;
          if (this.reachT > 2.8) this._leave();
        }
        break;
      }
      case 'search': {
        wantSpeed = WALK * 0.8;
        if (!this.path) {
          if (this.lastSeen && this.stateT < 1) this.goTo(this.lastSeen[0], this.lastSeen[1]);
          else if (this.stateT > 7) {
            this._leave();
          }
        }
        if (this.seen && pd < 14 && this.stateT > 2 && !ctx.noReacquire) this._startChase(ctx);
        break;
      }
      case 'stalk': {
        // keep 12-25 m away, out of sight; occasionally move to a corner near the player
        wantSpeed = WALK;
        this.pathT -= dt;
        if (this.pathT <= 0) {
          this.pathT = 3 + this.R() * 3;
          const a = this.R() * Math.PI * 2;
          const r = 14 + this.R() * 8;
          let tx = player.x + Math.cos(a) * r, tz = player.z + Math.sin(a) * r;
          [tx, tz] = grid.nearestFree(tx, tz, RADIUS, true);
          this.goTo(tx, tz);
        }
        if (this.seen && pd < 18 && ctx.allowChase) this._startChase(ctx);
        break;
      }
    }

    // follow path
    let moving = false;
    if (this.path && this.path.length && wantSpeed > 0) {
      const [tx, tz] = this.path[0];
      const dx = tx - this.x, dz = tz - this.z;
      const d = Math.hypot(dx, dz);
      if (d < 0.35) {
        this.path.shift();
        if (!this.path.length) this.path = null;
      } else {
        face = [dx, dz];
        moving = true;
      }
    }
    // wading: the water holds it back too
    const wd = this.level.waterDepth ? this.level.waterDepth(this.x, this.z) : 0;
    if (wd > 0.05) wantSpeed *= 1 - 0.55 * clamp(wd / 1.1, 0, 1);
    this.speed = damp(this.speed, moving ? wantSpeed : 0, moving ? 4 : 8, dt);
    if (face) {
      const ty = Math.atan2(face[0], face[1]);
      this.yaw += angleDelta(this.yaw, ty) * (1 - Math.exp(-dt * (this.state === 'chase' ? 10 : 5)));
    }
    if (this.speed > 0.01) {
      const vx = Math.sin(this.yaw) * this.speed * dt, vz = Math.cos(this.yaw) * this.speed * dt;
      const [nx, nz] = grid.move(this.x, this.z, vx, vz, RADIUS);
      // pinned on a corner: find another way
      const moved = Math.hypot(nx - this.x, nz - this.z);
      if (wantSpeed > 0.5 && moved < this.speed * dt * 0.15) {
        this.pinT = (this.pinT || 0) + dt;
        if (this.pinT > 0.6) {
          this.pinT = 0;
          [this.x, this.z] = grid.nearestFree(this.x, this.z, RADIUS + 0.12, false, 1.2);
          this._repath();
        }
      } else this.pinT = 0;
      this.x = this.level.wrap ? mod(nx, S) : nx;
      this.z = this.level.wrap ? mod(nz, S) : nz;
      if (this.path && this.path.length) {
        // keep waypoints in the same wrap frame as the position
        for (const p of this.path) {
          p[0] = this.x + wrapDelta(this.x, p[0], S);
          p[1] = this.z + wrapDelta(this.z, p[1], S);
        }
      }
      // footsteps
      this.stepAcc += this.speed * dt;
      const stride = this.speed > 2 ? 1.35 : 0.6;
      if (this.stepAcc > stride) {
        this.stepAcc = 0;
        if (this.audio) {
          if (wd > 0.1) this.audio.play3D('step_water_wade', this.x, this.fy + 0.8, this.z, { gain: 1.1, ref: 2.5 });
          else this.audio.entityStep(this.x, this.z, this.speed > 2, this.fy);
        }
      }
    }

    // animation
    if (this.state === 'sleep') this.play(this.actions.sleep ? 'sleep' : 'idle', 0.3);
    else if (this.state === 'wake') this.play(this.actions.wake ? 'wake' : 'idle', 0.2, true);
    else if (this.state === 'scream') this.play('scream', 0.15, true);
    else if (this.state === 'reach' && this.reached) this.play('lunge', 0.1, true);
    else if (this.speed > 2.0) this.play('run', 0.2);
    else if (this.speed > 0.15) this.play('walk', 0.3);
    else if (this.state !== 'peek') this.play('idle', 0.4);
    if (this.current) {
      if (this.currentName === 'run') this.current.timeScale = clamp(this.speed / 3.375, 0.6, 1.4);
      else if (this.currentName === 'walk') this.current.timeScale = clamp(this.speed / 0.75, 0.6, 1.8);
      else this.current.timeScale = 1;
    }
    if (this.mixer) this.mixer.update(dt);

    // breathing / rattle when hunting nearby
    this.breathT -= dt;
    if (this.breathT <= 0 && this.audio && pd < 16 && this.state !== 'scripted' && this.state !== 'sleep' && this.state !== 'wake') {
      this.breathT = 2.5 + this.R() * 3;
      this.audio.play3D('entity_rattle', this.x, this.fy + 2.4, this.z, { gain: 0.8 });
    }
  }

  _startChase(ctx) {
    if (this.state === 'chase' || this.state === 'scream') return;
    this.setState('scream');
    if (this.audio && this.screamCooldown <= 0) {
      this.audio.play3D('entity_scream_near', this.x, this.fy + 2.4, this.z, { gain: 1.4, ref: 4 });
      this.screamCooldown = 8;
    }
    if (ctx.onChase) ctx.onChase();
  }

  startChase(ctx) {
    this._startChase(ctx);
  }

  /** the player squeezed through a gap: run to its near side (x,z) and reach through */
  reachThrough(x, z) {
    this.setState('reach');
    this.reached = false;
    this.goTo(x, z, true);
  }

  _leave() {
    // walk away from the player then vanish
    this.setState('walkoff');
    const a = this.R() * Math.PI * 2;
    let [tx, tz] = this.level.grid.nearestFree(this.x + Math.cos(a) * 25, this.z + Math.sin(a) * 25, RADIUS, true);
    this.goTo(tx, tz);
    this.leaveT = 0;
  }

  /** place the model at the wrap copy nearest the player */
  updateTransform(px, pz) {
    if (!this.root.visible) return;
    const S = this.level.size;
    const ox = this.level.wrap ? Math.round((px - this.x) / S) * S : 0;
    const oz = this.level.wrap ? Math.round((pz - this.z) / S) * S : 0;
    this.root.position.set(this.x + ox, this.fy, this.z + oz);
    this.root.rotation.y = this.yaw;
  }
}
