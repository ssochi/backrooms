// First-person player: movement, collision, stamina, footsteps, and the
// handheld camcorder rig (spring-damped look, sway, bob, breathing, zoom).
import * as THREE from 'three';
import { clamp, damp, lerp, mod, fbm1, Spring, smoothstep } from '../core/util.js';
import { CROUCH as LOW_CELL } from '../world/grid.js';

const RADIUS = 0.2;
const EYE = 1.6;
const EYE_CROUCH = 1.05;
const EYE_LOW = 0.45; // on hands and knees, under something (raster CROUCH)
const WALK = 1.45;
const RUN = 3.6;
const CROUCH = 0.8;

export class Player {
  constructor(level) {
    this.level = level;
    this.x = 0;
    this.z = 0;
    this.y = 0;
    this.yaw = 0;
    this.pitch = 0;
    this.vx = 0;
    this.vz = 0;
    this.speed = 0;
    this.stamina = 1;
    this.exhausted = false;
    this.staminaDelay = 0;
    this.crouch = 0;
    this.crouching = false;
    this.low = 0; // 0..1 down on hands and knees (a low opening)
    this.running = false;
    this.stepDist = 0;
    this.stepPhase = 0;
    this.steps = []; // step events this frame: {loud, run, crouch}
    this.squeeze = 0;
    this.fear = 0; // 0..1 (drives shake, breathing)
    this.lampOn = false;
    this.battery = 1;
    this.zoom = 0;
    this.frozen = false; // scripted control lock
    this.lookLocked = false;
    this.distanceTravelled = 0;
    this.lastNoise = 0; // loudness of last noise, decays
    this.timeSinceRun = 99;
  }

  spawn(x, z, yaw) {
    this.x = x;
    this.z = z;
    this.y = this.level && this.level.grid && this.level.grid.heightAt ? this.level.grid.heightAt(x, z) : 0;
    this.yaw = yaw;
    this.pitch = 0;
    this.vx = this.vz = 0;
    this.stamina = 1;
    this.exhausted = false;
  }

  /** a scream close by: the body finds a little more, so a chase never
   *  starts with you already out of breath */
  adrenaline(min) {
    if (this.stamina < min) this.stamina = min;
    this.exhausted = false;
  }

  update(dt, input, settings) {
    this.steps.length = 0;
    const lv = this.level;
    // look
    if (!this.lookLocked) {
      const [dx, dy] = input.consumeLook();
      const zf = lerp(1, 0.45, this.zoom);
      this.yaw -= dx * zf;
      this.pitch = clamp(this.pitch - dy * zf, -1.35, 1.35);
    } else input.consumeLook();

    // movement intent
    let fx = 0, fz = 0;
    if (!this.frozen) {
      if (input.down('KeyW') || input.down('ArrowUp')) fz -= 1;
      if (input.down('KeyS') || input.down('ArrowDown')) fz += 1;
      if (input.down('KeyA') || input.down('ArrowLeft')) fx -= 1;
      if (input.down('KeyD') || input.down('ArrowRight')) fx += 1;
      // (not Ctrl: Ctrl+W would close the tab mid-sneak)
      if (input.hit('KeyC')) this.crouching = !this.crouching;
    }
    const len = Math.hypot(fx, fz);
    if (len > 0) {
      fx /= len;
      fz /= len;
    }
    // wading: the deeper the water, the slower; no running once it is past the knees
    const wd = lv.waterDepth ? lv.waterDepth(this.x, this.z) : 0;
    this.wade = damp(this.wade || 0, wd, 5, dt);
    const wantRun = !this.frozen && (input.down('ShiftLeft') || input.down('ShiftRight')) && fz < 0 && len > 0 && this.wade < 0.45;
    if (wantRun && this.crouching) this.crouching = false;
    if (this.wade > 0.5) this.crouching = false;
    this.running = wantRun && !this.exhausted && this.stamina > 0;
    let target = this.crouching ? CROUCH : this.running ? RUN : WALK;
    if (this.wade > 0.03) target *= 1 - 0.58 * clamp(this.wade / 0.9, 0, 1);
    // squeezing through narrow wall gaps
    const clr = lv.grid.clearance(this.x, this.z, 0.5);
    this.squeeze = damp(this.squeeze, clr < 0.62 ? 1 : 0, 8, dt);
    target = lerp(target, Math.min(target, 0.75), this.squeeze);
    // a low opening (boards across a doorway): down on hands and knees a
    // little before you get to it, up again once you are through
    let low = (lv.grid.flagsAt(this.x, this.z) & LOW_CELL) !== 0;
    const vl = Math.hypot(this.vx, this.vz);
    if (!low && vl > 0.05) {
      const ux = this.vx / vl, uz = this.vz / vl;
      for (const a of [0.25, 0.5, 0.75]) if ((lv.grid.flagsAt(this.x + ux * a, this.z + uz * a) & LOW_CELL) !== 0) low = true;
    }
    this.low = damp(this.low, low ? 1 : 0, low ? 7 : 4, dt);
    if (this.low > 0.4) this.running = false;
    target = lerp(target, Math.min(target, 0.5), this.low);
    // world-space wish velocity
    const s = Math.sin(this.yaw), c = Math.cos(this.yaw);
    const wx = (fx * c + fz * s) * target;
    const wz = (-fx * s + fz * c) * target;
    const accel = len > 0 ? (this.running ? 5 : 9) : 11;
    this.vx = damp(this.vx, wx, accel, dt);
    this.vz = damp(this.vz, wz, accel, dt);

    // stamina
    if (this.running) {
      this.stamina -= dt / 12.0;
      this.staminaDelay = 1.0;
      this.timeSinceRun = 0;
      if (this.stamina <= 0) {
        this.stamina = 0;
        this.exhausted = true;
      }
    } else {
      this.timeSinceRun += dt;
      this.staminaDelay -= dt;
      if (this.staminaDelay <= 0) this.stamina = Math.min(1, this.stamina + dt / 6.0);
      if (this.exhausted && this.stamina > 0.4) this.exhausted = false;
    }

    // collide + move
    const ox = this.x, oz = this.z;
    let [nx, nz] = lv.grid.move(this.x, this.z, this.vx * dt, this.vz * dt, RADIUS);
    // corner assist: pushing into a wall end or the lip of a narrow crack
    // slides us sideways (up to 16 cm) to where the way forward is clear
    const want = Math.hypot(this.vx, this.vz) * dt;
    if (len > 0 && want > 1e-4 && Math.hypot(nx - ox, nz - oz) < want * 0.35) {
      const fxn = this.vx / (want / dt), fzn = this.vz / (want / dt);
      const gx = -fzn, gz = fxn;
      search: for (const off of [0.04, 0.08, 0.12, 0.16]) {
        for (const sg of [1, -1]) {
          const qx = ox + gx * off * sg, qz = oz + gz * off * sg;
          if (!lv.grid.hitsCircle(qx, qz, RADIUS) && !lv.grid.hitsCircle(qx + fxn * 0.06, qz + fzn * 0.06, RADIUS)) {
            const st = Math.min(off, want * 1.2);
            [nx, nz] = lv.grid.move(ox, oz, gx * st * sg + fxn * want * 0.25, gz * st * sg + fzn * want * 0.25, RADIUS);
            break search;
          }
        }
      }
    }
    const moved = Math.hypot(nx - ox, nz - oz);
    this.speed = moved / Math.max(dt, 1e-4);
    if (moved < Math.hypot(this.vx, this.vz) * dt * 0.5) {
      // blocked: bleed velocity
      this.vx *= 0.5;
      this.vz *= 0.5;
    }
    this.x = nx;
    this.z = nz;
    if (lv.wrap) {
      this.x = mod(this.x, lv.size);
      this.z = mod(this.z, lv.size);
    }
    // floor height (stairs are ramps in the height raster): follow it with a
    // little lag, quicker going down than up, like a body on steps
    const fy = lv.grid.heightAt ? lv.grid.heightAt(this.x, this.z) : 0;
    this.y = Math.abs(fy - this.y) > 1.2 ? fy : damp(this.y, fy, fy < this.y ? 14 : 10, dt);
    this.distanceTravelled += moved;

    // footsteps
    const stepLen = this.crouching ? 0.55 : this.running ? 1.2 : 0.74;
    this.stepDist += moved;
    this.stepPhase += (moved / stepLen) * Math.PI;
    if (this.stepDist >= stepLen) {
      this.stepDist -= stepLen;
      const wading = this.wade > 0.12;
      const soft = this.crouching || this.low > 0.5;
      const loud = wading ? 0.55 : soft ? 0.08 : this.running ? 1.0 : 0.32;
      this.steps.push({ loud, run: this.running, crouch: soft, wade: wading ? this.wade : 0 });
      this.lastNoise = Math.max(this.lastNoise, loud);
    }
    this.lastNoise = Math.max(0, this.lastNoise - dt * 0.8);

    // crouch height
    this.crouch = damp(this.crouch, this.crouching ? 1 : 0, 7, dt);
    // zoom (right mouse)
    // zoomHold: something else (reading a note) drives the zoom
    const wantZoom = this.zoomHold != null ? this.zoomHold : !this.frozen && input.mouse(2) ? 1 : 0;
    this.zoom = damp(this.zoom, wantZoom, 2.6, dt);
    // lamp + battery
    if ((!this.frozen || this.lampWhileFrozen) && input.hit('KeyF')) {
      if (this.battery > 0.01) this.lampOn = !this.lampOn;
      this.lampToggled = true;
    }
    if (this.lampOn) {
      this.battery = Math.max(0, this.battery - dt / (settings.batterySeconds || 600));
      if (this.battery <= 0) this.lampOn = false;
    }
  }

  get eye() {
    return lerp(lerp(EYE, EYE_CROUCH, this.crouch), EYE_LOW, this.low);
  }
}

/** handheld camera rig producing the final camera transform each frame */
export class CameraRig {
  constructor(camera) {
    this.camera = camera;
    this.yawS = new Spring(0, 28);
    this.pitchS = new Spring(0, 28);
    this.t = 0;
    this.kick = 0;
    this.kickV = 0;
    this.prevYaw = 0;
    this.prevPitch = 0;
    this.blur = new THREE.Vector2();
    this.baseFov = 52;
    this.zoomFov = 20;
    this.shake = 0; // transient shake (scares)
    this.extraRoll = 0;
    this.extraPitch = 0;
    this.extraY = 0; // scripted (camera drop etc.)
    this.reach = 0; // 0..1 bending down to pick something up
    this.override = null; // {pos, quat} for cutscenes
    this.lampDir = new THREE.Vector3(0, 0, -1);
    this.lampPos = new THREE.Vector3();
    this._q = new THREE.Quaternion();
    this._e = new THREE.Euler(0, 0, 0, 'YXZ');
    this.initialized = false;
  }

  snap(p) {
    this.yawS.v = p.yaw;
    this.yawS.vel = 0;
    this.pitchS.v = p.pitch;
    this.pitchS.vel = 0;
    this.prevYaw = p.yaw;
    this.prevPitch = p.pitch;
  }

  update(dt, p) {
    if (!this.initialized) {
      this.snap(p);
      this.initialized = true;
    }
    this.t += dt;
    const t = this.t;
    const yaw = this.yawS.update(p.yaw, dt);
    const pitch = this.pitchS.update(p.pitch, dt);
    const sp = clamp(p.speed / 3.6, 0, 1);
    const moving = smoothstep(0.1, 0.6, p.speed);
    // hand sway: slow, keyframe-like drift; more when afraid / exhausted
    const tired = 1 - p.stamina;
    const nerv = 1 + p.fear * 1.5 + tired * 0.8;
    const swayP = fbm1(t * 0.31 + 3.1) * 0.006 * nerv;
    const swayY = fbm1(t * 0.27 + 11.7) * 0.008 * nerv;
    const swayR = fbm1(t * 0.22 + 21.3) * 0.012 * nerv;
    // walking bob (phase driven by distance)
    const ph = p.stepPhase;
    const runK = p.running ? 1 : 0;
    const bobA = lerp(0.016, 0.042, runK) * moving * (p.crouching ? 0.6 : 1);
    const bobY = -Math.abs(Math.sin(ph)) * bobA;
    const bobX = Math.sin(ph) * bobA * 0.45;
    const bobRoll = Math.sin(ph) * lerp(0.009, 0.024, runK) * moving;
    const bobPitch = Math.cos(ph * 2) * lerp(0.003, 0.012, runK) * moving;
    // footstep kick
    if (p.steps.length) this.kickV -= p.steps[0].run ? 0.9 : 0.35;
    this.kickV += (-this.kick * 220 - this.kickV * 22) * dt;
    this.kick += this.kickV * dt;
    // running shake
    const runShake = runK * moving;
    const rsP = (fbm1(t * 7.3 + 1.0) * 0.012 + fbm1(t * 2.1) * 0.01) * runShake;
    const rsY = fbm1(t * 6.1 + 5.0) * 0.012 * runShake;
    // breathing when exhausted
    const breath = Math.sin(t * (1.6 + tired * 1.8)) * 0.006 * (tired * tired + p.fear * 0.3);
    // transient shake
    this.shake = Math.max(0, this.shake - dt * 1.2);
    const sh = this.shake * this.shake;
    const shP = fbm1(t * 13.1 + 40) * 0.03 * sh;
    const shY = fbm1(t * 11.7 + 70) * 0.03 * sh;

    const cam = this.camera;
    const fy = yaw + swayY + rsY + shY + bobX * 0.15;
    const fp = pitch + swayP + bobPitch + rsP + breath + shP - runShake * 0.05 + this.kick * 0.01 + this.extraPitch - this.reach * 0.2;
    const fr = swayR + bobRoll + this.extraRoll + fbm1(t * 9 + 90) * 0.02 * sh;
    this._e.set(fp, fy, fr, 'YXZ');
    cam.quaternion.setFromEuler(this._e);
    const sx = Math.cos(yaw), sz = -Math.sin(yaw);
    cam.position.set(p.x + sx * bobX, p.y + p.eye + bobY + this.kick * 0.005 + this.extraY - this.reach * 0.24, p.z + sz * bobX);
    if (this.override) {
      // a scripted eye somewhere else (looking through a keyhole): it keeps
      // a little of the hand's drift and breathing
      const o = this.override;
      this._e.set(o.pitch + swayP * 0.6 + breath * 0.5, o.yaw + swayY * 0.6, swayR * 0.4, 'YXZ');
      cam.quaternion.setFromEuler(this._e);
      cam.position.copy(o.pos);
      const ofov = o.fov || this.baseFov;
      if (Math.abs(cam.fov - ofov) > 0.01) {
        cam.fov = ofov;
        cam.updateProjectionMatrix();
      }
      cam.updateMatrixWorld();
      this.prevYaw = fy;
      this.prevPitch = fp;
      this.blur.set(0, 0);
      return;
    }
    // fov / zoom
    const fov = lerp(this.baseFov, this.zoomFov, p.zoom);
    if (Math.abs(cam.fov - fov) > 0.01) {
      cam.fov = fov;
      cam.updateProjectionMatrix();
    }
    cam.updateMatrixWorld();
    // motion blur vector from angular velocity (1/60 s shutter)
    const dyaw = (fy - this.prevYaw) / Math.max(dt, 1e-3);
    const dpit = (fp - this.prevPitch) / Math.max(dt, 1e-3);
    this.prevYaw = fy;
    this.prevPitch = fp;
    const vfov = THREE.MathUtils.degToRad(cam.fov);
    const hfov = 2 * Math.atan(Math.tan(vfov / 2) * cam.aspect);
    const shutter = 1 / 60;
    this.blur.set(clamp((dyaw * shutter) / hfov, -0.06, 0.06), clamp((-dpit * shutter) / vfov, -0.06, 0.06));
    // lamp (mounted on the camcorder, slightly right/below)
    const fwd = new THREE.Vector3(0, 0, -1).applyQuaternion(cam.quaternion);
    const right = new THREE.Vector3(1, 0, 0).applyQuaternion(cam.quaternion);
    const up = new THREE.Vector3(0, 1, 0).applyQuaternion(cam.quaternion);
    this.lampPos.copy(cam.position).addScaledVector(right, 0.07).addScaledVector(up, 0.06).addScaledVector(fwd, 0.1);
    this.lampDir.lerp(fwd, 1 - Math.exp(-dt * 18)).normalize();
  }
}
