// Set dressing and interactive props: expedition camp, guide rope, tape
// arrows, exit door + sign, outlets, vents, chairs, boxes. Every object keeps
// a map-space anchor and is moved to the wrap copy nearest the player.
import * as THREE from 'three';
import { rng, wrapDelta } from '../core/util.js';
import { NoteSheet, loadPaperDetail } from '../game/notes.js';
import { buildLobbyProps, LOBBY_MODELS } from './lobbyprops.js';
import { buildA2Props } from './a2props.js';
import { buildStoreProps } from './storeprops.js';
import { buildGalleryProps, batteryPack } from './galleryprops.js';
import { buildHouseProps } from './houseprops.js';
import { buildPitsProps } from './pitsprops.js';
import { buildCopyProps } from './copyprops.js';
import { FireDoors } from './doors.js';

const PROP_FILES = {
  tripod: 'models/props/tripod_camcorder.glb',
  case: 'models/props/flight_case.glb',
  spool: 'models/props/rope_spool.glb',
  chair: 'models/props/office_chair.glb',
  box: 'models/props/cardboard_box.glb',
  vent: 'models/props/air_vent.glb',
  outlet: 'models/props/wall_outlet.glb',
  door: 'models/props/exit_door.glb',
  sign: 'models/props/exit_sign.glb',
  bulkhead: 'models/props/bulkhead.glb',
  ceiling_dish: 'models/props/ceiling_dish.glb',
  linear_strip: 'models/props/linear_strip.glb',
  work_lamp: 'models/props/work_lamp.glb',
};

// light fixture kinds -> model key (see tools/blender/props/README.md)
const FIXTURE_MODELS = { bulkhead: 'bulkhead', round: 'ceiling_dish', linear: 'linear_strip', work_lamp: 'work_lamp', bulb: 'bulb_socket', lamp: 'floor_lamp' };
const FIXTURE_GAIN = { bulkhead: 2.2, round: 2.0, linear: 2.4, work_lamp: 6.0, bulb: 4.0, lamp: 1.6 };

/** three.js yaw so that local +Z (model front) faces direction (dx,dz) */
export const faceYaw = (dx, dz) => Math.atan2(dx, dz);

/** zone props drawn instanced (no script looks one of them up) */
const BULK_MODELS = new Set(['cardboard_box', 'shelf_rack', 'cubicle_panel', 'cubicle_post', 'wall_poster_closing']);

export function canvasTex(w, h, draw, srgb = true) {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  const g = c.getContext('2d');
  draw(g, w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
  t.anisotropy = 4;
  return t;
}

function tapeArrowTexture() {
  return canvasTex(256, 256, (g, w, h) => {
    g.clearRect(0, 0, w, h);
    const R = rng(77);
    const strip = (x0, y0, x1, y1, width) => {
      const dx = x1 - x0, dy = y1 - y0;
      const len = Math.hypot(dx, dy);
      g.save();
      g.translate(x0, y0);
      g.rotate(Math.atan2(dy, dx));
      // torn ends + slight wrinkles
      g.beginPath();
      g.moveTo(0, -width / 2);
      for (let i = 1; i <= 8; i++) g.lineTo((len * i) / 8, -width / 2 + (R() - 0.5) * 2);
      for (let i = 0; i <= 4; i++) g.lineTo(len + (R() - 0.5) * 6, -width / 2 + (width * i) / 4);
      for (let i = 8; i >= 0; i--) g.lineTo((len * i) / 8, width / 2 + (R() - 0.5) * 2);
      for (let i = 4; i >= 0; i--) g.lineTo((R() - 0.5) * 6, -width / 2 + (width * i) / 4);
      g.closePath();
      g.fillStyle = 'rgb(64,118,182)';
      g.fill();
      g.globalAlpha = 0.18;
      for (let i = 0; i < 6; i++) {
        g.fillStyle = R() < 0.5 ? '#fff' : '#000';
        g.fillRect(R() * len, -width / 2, 2 + R() * 6, width);
      }
      g.globalAlpha = 1;
      g.restore();
    };
    // shaft (pointing to +y in texture = forward)
    strip(128, 236, 128, 70, 30);
    strip(128, 44, 70, 112, 28);
    strip(128, 44, 186, 112, 28);
  });
}

export function tapeSquareTexture() {
  return canvasTex(256, 256, (g, w, h) => {
    const R = rng(12);
    g.clearRect(0, 0, w, h);
    g.fillStyle = 'rgb(64,118,182)';
    const t = 20;
    const jitter = () => (R() - 0.5) * 3;
    g.fillRect(14 + jitter(), 14, w - 28, t);
    g.fillRect(14, h - 14 - t + jitter(), w - 28, t);
    g.fillRect(14 + jitter(), 14, t, h - 28);
    g.fillRect(w - 14 - t, 14 + jitter(), t, h - 28);
    // scuffs and lifted edges
    g.globalCompositeOperation = 'source-atop';
    for (let i = 0; i < 40; i++) {
      g.globalAlpha = 0.08 + R() * 0.14;
      g.fillStyle = R() < 0.55 ? '#fff' : '#000';
      g.fillRect(R() * w, R() * h, 3 + R() * 10, 3 + R() * 10);
    }
    g.globalAlpha = 1;
    g.globalCompositeOperation = 'source-over';
  });
}

function exitSignTexture() {
  return canvasTex(256, 128, (g, w, h) => {
    g.fillStyle = '#1a0503';
    g.fillRect(0, 0, w, h);
    g.fillStyle = '#ff2a12';
    g.font = 'bold 84px Arial, Helvetica, sans-serif';
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    g.fillText('EXIT', w / 2, h / 2 + 4);
  });
}

export class Props {
  constructor(level, mats, assets) {
    this.level = level;
    this.mats = mats;
    this.assets = assets;
    this.root = new THREE.Group();
    this.root.name = 'props';
    this.items = []; // {obj, x, z}
    this.interactables = [];
    this.models = {};
    this.door = null;
    this.doors = null;
    this.fixtures = []; // {f (light-field fixture), mat, color, gain}
    this.notes = {}; // id -> NoteSheet
    // the rebuilt Level 0 has its own notes and set dressing
    this.lobby = !!(level && level.id === 'lobby');
    this.a2 = !!(level && level.id === 'a2');
    this.store = !!(level && level.id === 'store');
    this.gallery = !!(level && level.id === 'gallery');
    this.house = !!(level && level.id === 'house');
    this.pits = !!(level && level.id === 'pits');
    this.copy = !!(level && level.id === 'copy');
    this.noteIds = this.lobby ? { camp: 'lobby_camp', cut: 'lobby_cut' } : { camp: 'camp_note', cut: 'cut_note' };
    this.ready = Promise.resolve();
  }

  /** no props (zones without a story yet) */
  static empty() {
    const p = new Props({ wrap: false, size: Infinity, grid: null }, null, null);
    p.writeNotes = async () => {};
    p.pick = () => null;
    return p;
  }

  async load() {
    const files = this.lobby ? { ...PROP_FILES, ...LOBBY_MODELS } : { ...PROP_FILES };
    if (this.lobby || this.store || this.a2 || this.copy) files.radio_portable = 'models/props/radio_portable.glb';
    if (this.copy) {
      files.tv = 'models/props/tv_cart.glb';
      files.vent_grille = 'models/props/vent_grille.glb';
    }
    if (this.store) {
      files.wall_poster_closing = 'models/props/wall_poster_closing.glb';
    }
    if (this.gallery) {
      for (const k of ['bulb_socket', 'light_switch', 'recorder', 'kitchen_chair']) files[k] = `models/props/${k}.glb`;
    }
    // the models of the zone's light fixtures (a floor lamp, a bulb socket...)
    for (const L of (this.level.layout && this.level.layout.lights) || []) {
      const m = FIXTURE_MODELS[L.fixture || L.kind];
      if (m && !files[m]) files[m] = `models/props/${m}.glb`;
    }
    // the zone's own library props (furniture...), by model name
    for (const r of (this.level.layout && this.level.layout.props) || []) {
      if (!files[r.model]) files[r.model] = `models/props/${r.model}.glb`;
    }
    const entries = Object.entries(files);
    const [res, detail] = await Promise.all([
      Promise.all(entries.map(([, f]) => this.assets.modelOptional(f))),
      loadPaperDetail(this.assets),
    ]);
    entries.forEach(([k], i) => (this.models[k] = res[i]));
    this.paperDetail = detail;
  }

  /** a note sheet lying (or taped) at x,z: the sheet sits in a holder group
   *  that follows the wrap, so a reader can take the sheet out and put it back */
  addNote(id, x, z, y, yaw) {
    const sheet = new NoteSheet(id, this.mats, this.paperDetail);
    sheet.mesh.rotation.x = -Math.PI / 2;
    const holder = new THREE.Group();
    holder.add(sheet.mesh);
    this.add(holder, x, z, y, yaw);
    this.notes[id] = sheet;
    return sheet;
  }

  /** a note stuck flat on a wall (or a fridge door) facing (nx, nz); light
   *  scales the room light on it to match the baked face it is taped to */
  addWallNote(id, x, z, y, nx, nz, tilt = 0, light = 1) {
    const sheet = new NoteSheet(id, this.mats, this.paperDetail);
    // the floor-light probe is dark under the wall (or inside the fridge) the
    // sheet is taped to: light it from in front, as the posters and the
    // cabinet fronts are
    sheet.material.uniforms.uProbeOff.value = 0.25;
    sheet.material.uniforms.uLightGain.value = light;
    sheet.mesh.rotation.z = tilt;
    const holder = new THREE.Group();
    holder.add(sheet.mesh);
    this.add(holder, x + nx * 0.006, z + nz * 0.006, y, faceYaw(nx, nz));
    this.notes[id] = sheet;
    return sheet;
  }

  /** write every note's page (and the wall writing) in a language */
  writeNotes(lang, strings) {
    const notes = strings[lang].notes;
    if (this.writeWallMap && strings[lang].wallMap) this.writeWallMap(strings[lang].wallMap);
    if (this.writeGalleryMap && strings[lang].galleryMap) this.writeGalleryMap(strings[lang].galleryMap, lang);
    if (this.writeBoardMap && strings[lang].boardMap) this.writeBoardMap(strings[lang].boardMap, lang);
    if (this.writeAdvert && strings[lang].advert) this.writeAdvert(strings[lang].advert);
    if (this.writeMissing && strings[lang].missing) this.writeMissing(strings[lang].missing);
    const jobs = Object.values(this.notes).map((n) => n.write(lang, notes[n.id] ? notes[n.id].hand : ''));
    if (this.writeWallWriting) jobs.push(this.writeWallWriting(strings[lang].wallWriting, lang));
    return Promise.all(jobs);
  }

  /** clone a prop model (or a fallback box) with probe-lit materials */
  make(kind, fallback) {
    const m = this.models[kind];
    let obj;
    if (m) {
      obj = m.scene.clone(true);
      this.mats.convert(obj);
    } else {
      const [w, h, d, color] = fallback || [0.5, 0.5, 0.5, 0x777777];
      const geo = new THREE.BoxGeometry(w, h, d);
      geo.translate(0, h / 2, 0);
      obj = new THREE.Mesh(geo, this.mats.dynamic(null));
      obj.material.uniforms.uColor.value.set(color);
    }
    return obj;
  }

  add(obj, x, z, y = 0, yaw = 0) {
    obj.position.set(x, y, z);
    obj.rotation.y = yaw;
    this.root.add(obj);
    const it = { obj, x, z, y };
    this.items.push(it);
    return it;
  }

  build() {
    const lv = this.level;
    const R = rng(4242);
    // --- the zone's library props (baked into its light as shadow casters) -----
    // (repeated plain furniture no script looks for is drawn instanced: one
    // draw per mesh of the model, not one per copy)
    const bulk = new Map();
    for (const r of (lv.layout && lv.layout.props) || []) {
      if (BULK_MODELS.has(r.model) && this.models[r.model] && (!r.scale || r.scale === 1) && !r.tilt) {
        if (!bulk.has(r.model)) bulk.set(r.model, []);
        bulk.get(r.model).push({ x: r.pos[0], z: r.pos[2], y: r.pos[1], yaw: r.yaw || 0 });
        continue;
      }
      const obj = this.make(r.model, [0.6, 0.8, 0.6, 0x8a8478]);
      if (r.scale && r.scale !== 1) obj.scale.setScalar(r.scale);
      // a tilt: about the model's own x after its yaw (the bake does the same)
      if (r.tilt) {
        obj.rotation.order = 'YXZ';
        obj.rotation.x = r.tilt;
      }
      const it = this.add(obj, r.pos[0], r.pos[2], r.pos[1], r.yaw || 0);
      it.zoneProp = r;
    }
    for (const [model, list] of bulk) {
      const made = this._instanced(model, list);
      // (a zone that wraps places them as you move; one that does not, now)
      if (!lv.wrap) for (const inst of made) this._placeInstances(inst, 0, 0, 0);
    }
    // --- expedition camp ------------------------------------------------------
    const camp = lv.feature('camp');
    if (camp) {
      const [cx, cz] = camp.pos;
      // three.js yaw so the model front (+Z) faces along the generator yaw (dx,dz)
      const yaw = camp.yaw;
      const fx = Math.sin(yaw), fz = Math.cos(yaw);
      const rx = Math.cos(yaw), rz = -Math.sin(yaw);
      const P = (f, r) => [cx + fx * f + rx * r, cz + fz * f + rz * r];
      // blue tape square on the carpet
      const sq = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 1.3), this.mats.decal(tapeSquareTexture(), new THREE.Color(1, 1, 1), { gloss: 0.5 }));
      sq.rotation.x = -Math.PI / 2;
      const sqi = this.add(sq, ...P(0.2, 0.0), 0.004);
      sq.rotation.z = yaw;
      // tripod with the dead camcorder, looking back at where you came from
      const tri = this.make('tripod', [0.3, 1.6, 0.3, 0x222222]);
      this.add(tri, ...P(0.2, 0.0), 0, yaw + Math.PI + 0.3);
      // flight cases
      const c1 = this.make('case', [0.6, 0.25, 0.4, 0x9a9a9a]);
      this.add(c1, ...P(-0.9, 0.7), 0, yaw + 0.25);
      const c2 = this.make('case', [0.6, 0.25, 0.4, 0x9a9a9a]);
      this.add(c2, ...P(-0.75, -0.75), 0, yaw - 1.2);
      // rope spool at the rope start
      const sp = this.make('spool', [0.45, 0.45, 0.35, 0xaa2222]);
      this.add(sp, ...P(0.85, 0.55), 0, yaw + Math.PI / 2);
      // the note, lying on the first flight case
      const [nx, nz] = P(-0.9, 0.7);
      const campNote = this.addNote(this.noteIds.camp, nx, nz, 0.262, yaw + 0.5);
      this.interactables.push({ id: 'camp_note', note: this.noteIds.camp, x: nx, z: nz, y: 0.26, r: 1.9, prompt: 'read', sheet: campNote });
      // cardboard box
      const bx = this.make('box', [0.5, 0.35, 0.4, 0x8a6a40]);
      this.add(bx, ...P(-1.3, -0.1), 0, yaw + 0.1);
      // the camp radio you hear from far off: on the carpet where its sound
      // is, so there is something to switch off
      const rs = ((lv.layout && lv.layout.sounds) || []).find((s) => s.id === 'radio');
      if (rs) this.add(this.make('radio_portable', [0.3, 0.18, 0.1, 0x8a8a88]), rs.pos[0], rs.pos[2], 0, yaw + 0.5);
      this.campPos = [cx, cz];
    }

    // --- guide rope -------------------------------------------------------------
    const rope = lv.feature('rope');
    if (rope) this._buildRope(rope.points, R);

    // note taped to the floor at the rope cut
    const cutF = lv.feature('rope_cut');
    if (cutF) {
      const off = 0.35;
      const cut = this.addNote(this.noteIds.cut, cutF.pos[0] + off, cutF.pos[1] + off * 0.3, 0.003, 0.4);
      this.interactables.push({ id: 'cut_note', note: this.noteIds.cut, x: cutF.pos[0] + off, z: cutF.pos[1] + off * 0.3, y: 0.0, r: 1.9, prompt: 'read', sheet: cut });
    }

    // --- tape arrows --------------------------------------------------------------
    const arrowTex = tapeArrowTexture();
    const arrowMat = this.mats.decal(arrowTex, new THREE.Color(1, 1, 1), { gloss: 0.6 });
    for (const f of lv.features('tape_arrow')) {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(0.62, 0.62), arrowMat);
      m.rotation.order = 'YXZ';
      m.rotation.x = -Math.PI / 2;
      const it = this.add(m, f.pos[0], f.pos[1], 0.003);
      // texture +v points forward: rotate around world Y
      m.rotation.y = f.yaw + Math.PI;
      it.yawFixed = true;
    }

    // --- exit door + sign ----------------------------------------------------------
    const ex = lv.feature('exit_door');
    if (ex) {
      const [nx, nz] = ex.normal;
      const yaw = faceYaw(nx, nz);
      let door;
      if (this.models.door) {
        door = this.models.door.scene.clone(true);
        this.mats.convert(door);
      } else {
        door = new THREE.Group();
        const frame = new THREE.Mesh(new THREE.BoxGeometry(1.05, 2.2, 0.06), this.mats.dynamic(null));
        frame.position.set(0, 1.1, 0.0);
        frame.material.uniforms.uColor.value.set(0x55504a);
        const leaf = new THREE.Mesh(new THREE.BoxGeometry(0.91, 2.13, 0.045), this.mats.dynamic(null));
        leaf.geometry.translate(0.455, 1.065, 0);
        leaf.position.set(-0.455, 0, 0.03);
        leaf.name = 'door_leaf';
        leaf.material.uniforms.uColor.value.set(0x8a8478);
        door.add(frame, leaf);
      }
      // the wall continues behind the door: cover the opening with a black
      // void so the open door shows darkness, not wallpaper
      const voidMat = new THREE.MeshBasicMaterial({ color: 0x000000, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
      const voidQuad = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 2.12), voidMat);
      voidQuad.position.set(0, 1.07, -0.012); // just behind the leaf panel (front face at z 0)
      door.add(voidQuad);
      // the model's leaf is flush with its wall plane; our wall has no hole,
      // so stand the door 3 cm proud of it (no z-fighting)
      this.add(door, ex.pos[0] + nx * 0.03, ex.pos[1] + nz * 0.03, 0, yaw);
      this.door = { obj: door, leaf: door.getObjectByName('door_leaf'), open: 0, x: ex.pos[0], z: ex.pos[1], nx, nz };
      this.interactables.push({
        id: 'exit_door',
        x: ex.pos[0] + nx * 0.35,
        z: ex.pos[1] + nz * 0.35,
        y: 1.0,
        r: 1.6,
        prompt: 'open',
        prompt0: 'open',
      });
      // exit sign above the door
      let sign;
      const signEmit = new THREE.Color(0, 0, 0);
      if (this.models.sign) {
        sign = this.models.sign.scene.clone(true);
        this.mats.convert(sign, {
          // the model carries its own letter mask (emissiveTexture); without
          // one fall back to the canvas lettering
          exit_letters: (m) => {
            const mm = this.mats.dynamic(m, { emissive: signEmit });
            if (!m.emissiveMap) {
              mm.uniforms.uMap.value = exitSignTexture();
              mm.uniforms.uHasMap.value = 1;
            }
            return mm;
          },
        });
      } else {
        sign = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.19, 0.06), this.mats.dynamic(null, { emissive: signEmit }));
        sign.geometry.translate(0, -0.095, 0);
        sign.material.uniforms.uMap.value = exitSignTexture();
        sign.material.uniforms.uHasMap.value = 1;
      }
      const sx = ex.pos[0] + nx * 0.03, sz = ex.pos[1] + nz * 0.03;
      this.add(sign, sx, sz, 2.62, yaw);
      this.exitSign = { obj: sign, emit: signEmit };
      signEmit.setRGB(3.2, 0.25, 0.1);
    }

    // --- fire doors in real openings (the v2 zones) ------------------------------
    this.doors = new FireDoors(this);
    this.doors.build();

    // --- light fixtures other than the lobby's troffers --------------------------
    this._fixtures();

    // --- decor -----------------------------------------------------------------------
    // (f.y: the floor they stand on, for zones with floors below 0)
    for (const f of lv.features('chair')) this.add(this.make('chair', [0.45, 0.85, 0.5, 0x6a4020]), f.pos[0], f.pos[1], f.y ?? 0, f.yaw);
    for (const f of lv.features('chair_fallen')) {
      const c = this.make('chair', [0.45, 0.85, 0.5, 0x6a4020]);
      const it = this.add(c, f.pos[0], f.pos[1], f.y ?? 0, f.yaw);
      c.rotation.order = 'YXZ';
      c.rotation.x = -Math.PI / 2 + 0.06;
      c.position.y = (f.y ?? 0) + 0.02;
      it.y = c.position.y;
      it.yawFixed = true;
      c.rotation.y = f.yaw;
      // lift so it rests on its back
      c.translateZ(0);
    }
    for (const f of lv.features('box')) this.add(this.make('box', [0.5, 0.35, 0.4, 0x8a6a40]), f.pos[0], f.pos[1], f.y ?? 0, f.yaw);
    // ceiling diffusers: the generator gives a point on a wall face and the
    // wall's normal; the diffuser goes in the ceiling tile clear of that wall
    // (not straddling its top), and not over a troffer's lens
    const LF = lv.lights;
    const ventAt = (f) => {
      const [nx, nz] = f.normal || [0, 0];
      const tile = (v) => (Math.floor(v / 0.6) + 0.5) * 0.6;
      let x = tile(f.pos[0] + nx * 0.65), z = tile(f.pos[1] + nz * 0.65);
      if (LF && LF.lensGrid) {
        const cx = Math.floor(x / 2.4), cz = Math.floor(z / 2.4);
        const ccx = (cx + 0.5) * 2.4, ccz = (cz + 0.5) * 2.4;
        const i = LF.byCell[(((cz % LF.cells) + LF.cells) % LF.cells) * LF.cells + (((cx % LF.cells) + LF.cells) % LF.cells)];
        if (i >= 0 && Math.abs(x - ccx) < 0.6 && Math.abs(z - ccz) < 0.6) {
          // one tile along the wall, away from the lens
          const tx = -nz, tz = nx;
          const s = (x - ccx) * tx + (z - ccz) * tz >= 0 ? 1 : -1;
          x += tx * s * 0.6 * 2;
          z += tz * s * 0.6 * 2;
        }
      }
      return { x, z, y: (f.y ?? 0) + lv.wallH, yaw: 0 };
    };
    this._instanced('vent', lv.features('vent').map(ventAt));
    this._instanced(
      'outlet',
      lv.features('outlet').map((f) => ({ x: f.pos[0], z: f.pos[1], y: (f.y ?? 0) + 0.3, yaw: faceYaw(f.normal[0], f.normal[1]) }))
    );

    // --- the rebuilt Level 0 ---------------------------------------------------------
    if (this.lobby) {
      const fn = lv.feature('fridge_note');
      if (fn) {
        // (the floor probe misses most of the kitchen's ceiling light on the
        // upright door: 2.2 matches the paper to the baked white door around it)
        const sh = this.addWallNote('fridge_note', fn.pos[0], fn.pos[1], fn.y ?? 1.38, fn.normal[0], fn.normal[1], 0.06, 2.2);
        this.interactables.push({ id: 'fridge_note', note: 'fridge_note', x: fn.pos[0] + fn.normal[0] * 0.2, z: fn.pos[1] + fn.normal[1] * 0.2, y: fn.y ?? 1.38, r: 1.6, prompt: 'read', sheet: sh });
      }
      const cache = lv.feature('cache');
      if (cache) {
        const [cx, cz] = cache.pos;
        const bat = batteryPack(this);
        this.add(bat, cx, cz, 0, 0.4);
        const note = this.addNote('cache_note', cx + 0.22, cz + 0.05, 0.004, 0.9);
        this.interactables.push({ id: 'cache_note', note: 'cache_note', x: cx + 0.22, z: cz + 0.05, y: 0.0, r: 1.9, prompt: 'read', sheet: note });
        this.interactables.push({ id: 'battery', x: cx, z: cz, y: 0.05, r: 1.8, prompt: 'take', obj: bat });
      }
      this.ready = buildLobbyProps(this);
    }
    if (this.a2) this.ready = buildA2Props(this);
    if (this.store) buildStoreProps(this);
    if (this.gallery) this.ready = buildGalleryProps(this);
    if (this.house) this.ready = buildHouseProps(this);
    if (this.pits) buildPitsProps(this);
    if (this.copy) buildCopyProps(this);
  }

  _instanced(kind, list) {
    const m = this.models[kind];
    if (!m || !list.length) return [];
    const made = [];
    const meshes = [];
    m.scene.updateMatrixWorld(true);
    m.scene.traverse((o) => {
      if (o.isMesh) meshes.push(o);
    });
    for (const src of meshes) {
      const mat = this.mats.dynamic(src.material);
      const inst = new THREE.InstancedMesh(src.geometry, mat, list.length);
      inst.frustumCulled = false;
      inst.userData.list = list;
      inst.userData.local = src.matrixWorld.clone();
      this.root.add(inst);
      this.instanced = this.instanced || [];
      this.instanced.push(inst);
      made.push(inst);
    }
    this._lastWrapKey = null;
    return made;
  }

  /** an instanced mesh's matrices, each copy at its wrap copy nearest (px, pz)
   *  (S: the zone's size; 0 for a zone that does not wrap) */
  _placeInstances(inst, px, pz, S) {
    const m = new THREE.Matrix4();
    const q = new THREE.Quaternion();
    const one = new THREE.Vector3(1, 1, 1);
    const up = new THREE.Vector3(0, 1, 0);
    const p = new THREE.Vector3();
    inst.userData.list.forEach((e, i) => {
      const x = S ? e.x + Math.round((px - e.x) / S) * S : e.x;
      const z = S ? e.z + Math.round((pz - e.z) / S) * S : e.z;
      q.setFromAxisAngle(up, e.yaw);
      m.compose(p.set(x, e.y, z), q, one).multiply(inst.userData.local);
      inst.setMatrixAt(i, m);
    });
    inst.instanceMatrix.needsUpdate = true;
  }

  _buildRope(points, R) {
    const lv = this.level;
    // split into ~16 m pieces so each piece can be wrap-placed on its own
    const pts = points.map(([x, z]) => new THREE.Vector3(x, 0.012, z));
    const pieces = [];
    let cur = [pts[0]];
    for (let i = 1; i < pts.length; i++) {
      cur.push(pts[i]);
      if (cur.length >= 14 && i < pts.length - 2) {
        pieces.push(cur);
        cur = [pts[i]];
      }
    }
    pieces.push(cur);
    const mat = this.mats.dynamic(null, { rough: 0.85 });
    mat.uniforms.uColor.value.setRGB(0.55, 0.04, 0.03);
    this.ropePieces = [];
    for (const pc of pieces) {
      if (pc.length < 2) continue;
      const cx = pc.reduce((a, p) => a + p.x, 0) / pc.length;
      const cz = pc.reduce((a, p) => a + p.z, 0) / pc.length;
      // densify with slack wiggle, keep away from walls
      const curve = new THREE.CatmullRomCurve3(pc.map((p) => new THREE.Vector3(p.x - cx, p.y, p.z - cz)));
      const n = Math.max(8, Math.round(curve.getLength() * 5));
      const dense = curve.getSpacedPoints(n).map((p, i) => {
        const w = Math.sin(i * 0.37 + R() * 0.2) * 0.04;
        return new THREE.Vector3(p.x + w, 0.011 + Math.abs(Math.sin(i * 0.9)) * 0.004, p.z - w);
      });
      const c2 = new THREE.CatmullRomCurve3(dense);
      const geo = new THREE.TubeGeometry(c2, dense.length * 2, 0.011, 5, false);
      const mesh = new THREE.Mesh(geo, mat);
      this.add(mesh, cx, cz, 0, 0);
      this.ropePieces.push(mesh);
    }
    // frayed cut end
    const end = pts[pts.length - 1];
    const fray = new THREE.Group();
    for (let i = 0; i < 6; i++) {
      const g = new THREE.CylinderGeometry(0.002, 0.003, 0.08 + R() * 0.06, 3);
      g.rotateZ(Math.PI / 2);
      g.translate(0.05, 0, 0);
      const m = new THREE.Mesh(g, mat);
      m.rotation.y = (R() - 0.5) * 1.2;
      m.position.y = 0.01;
      fray.add(m);
    }
    const prev = pts[pts.length - 2] || end;
    this.add(fray, end.x, end.z, 0, Math.atan2(-(end.z - prev.z), end.x - prev.x));
  }

  /** move props to the wrap copy nearest the player */
  updateWrap(px, pz) {
    const lv = this.level;
    if (!lv.wrap) return;
    const S = lv.size;
    for (const it of this.items) {
      const ox = Math.round((px - it.x) / S) * S;
      const oz = Math.round((pz - it.z) / S) * S;
      it.obj.position.x = it.x + ox;
      it.obj.position.z = it.z + oz;
    }
    // instanced decor: rebuild matrices when the player changes chunk
    const key = Math.floor(px / 9.6) + ',' + Math.floor(pz / 9.6);
    if (this.instanced && key !== this._lastWrapKey) {
      this._lastWrapKey = key;
      for (const inst of this.instanced) this._placeInstances(inst, px, pz, S);
    }
  }

  /** interactable the camera is aimed at (within reach), or null */
  pick(camPos, camDir, px, pz) {
    let best = null, bd = 1e9;
    const S = this.level.size;
    for (const it of this.interactables) {
      if (it.disabled) continue;
      // a door's handle on the far side of the leaf is not yours to use: up
      // close and at an angle it was nearer the centre of the picture than
      // the push bar in front of you (and the far side may be the locked one)
      if (it.plane) {
        const [cx, cz, nx, nz] = it.plane;
        if (wrapDelta(cx, px, S) * nx + wrapDelta(cz, pz, S) * nz < 0) continue;
      }
      const dx = wrapDelta(px, it.x, S), dz = wrapDelta(pz, it.z, S);
      const dy = it.y - camPos.y;
      const d = Math.hypot(dx, dy, dz);
      // reach: how far it is from you, not counting the first 0.9 m of
      // height (a thing on the floor is in reach when you stand over it)
      const reach = Math.hypot(dx, dz, Math.max(0, Math.abs(dy) - 0.9));
      if (reach > it.r) continue;
      const dot = (dx * camDir.x + dy * camDir.y + dz * camDir.z) / d;
      if (dot < 0.86) continue;
      if (!this.level.grid.los(px, pz, px + dx * 0.85, pz + dz * 0.85)) continue;
      // the one you are looking at, then the nearer one (by the angle off
      // the centre of the picture, not its cosine: small angles count)
      const score = Math.acos(Math.min(1, dot)) * 2 + d * 0.15;
      if (score < bd) {
        bd = score;
        best = it;
      }
    }
    return best;
  }

  /** free what this zone's props own (canvas textures, converted materials);
   *  model geometry and model textures are shared with the asset cache */
  dispose() {
    if (this.root.parent) this.root.parent.remove(this.root);
    const seen = new Set();
    this.root.traverse((o) => {
      const mats = o.material ? (Array.isArray(o.material) ? o.material : [o.material]) : [];
      for (const m of mats) {
        if (seen.has(m)) continue;
        seen.add(m);
        if (m.uniforms) {
          for (const k in m.uniforms) {
            const v = m.uniforms[k].value;
            if (v && v.isCanvasTexture) v.dispose();
          }
        }
        if (m.map && m.map.isCanvasTexture) m.map.dispose();
        m.dispose();
      }
    });
    this.items.length = 0;
    this.interactables.length = 0;
  }

  /** a model for each light whose fixture has one; its lens follows the light */
  _fixtures() {
    const lv = this.level;
    if (!lv.layout || !lv.layout.lights) return;
    const LF = lv.lights;
    for (const L of lv.layout.lights) {
      const kind = L.fixture || L.kind;
      const f = LF.fixtures[L.id];
      if (!f) continue;
      const d = L.dir || [0, -1, 0];
      if (kind === 'exit_sign_pendant') {
        const emit = new THREE.Color(0, 0, 0);
        let sign;
        if (this.models.sign) {
          sign = this.models.sign.scene.clone(true);
          this.mats.convert(sign, {
            exit_letters: (m) => {
              const mm = this.mats.dynamic(m, { emissive: emit });
              if (!m.emissiveMap) {
                mm.uniforms.uMap.value = exitSignTexture();
                mm.uniforms.uHasMap.value = 1;
              }
              return mm;
            },
          });
        } else {
          sign = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.19, 0.06), this.mats.dynamic(null, { emissive: emit }));
          sign.geometry.translate(0, -0.125, 0);
        }
        this.add(sign, L.pos[0], L.pos[2], L.ceil ?? lv.wallH, faceYaw(d[0], d[2]));
        const rec = { f, emit, color: [3.2, 0.25, 0.1], mod: 1 };
        this.fixtures.push(rec);
        this.exitSign = rec;
        continue;
      }
      if (kind === 'exit_sign') {
        // the same sign on a wall over a door: its face at the light, 3 cm
        // off the wall behind it (the light sits 0.1 m out from the wall)
        const emit = new THREE.Color(0, 0, 0);
        let sign;
        if (this.models.sign) {
          sign = this.models.sign.scene.clone(true);
          this.mats.convert(sign, {
            exit_letters: (m) => {
              const mm = this.mats.dynamic(m, { emissive: emit });
              if (!m.emissiveMap) {
                mm.uniforms.uMap.value = exitSignTexture();
                mm.uniforms.uHasMap.value = 1;
              }
              return mm;
            },
          });
        } else {
          sign = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.19, 0.06), this.mats.dynamic(null, { emissive: emit }));
          sign.geometry.translate(0, -0.095, 0);
          sign.material.uniforms.uMap.value = exitSignTexture();
          sign.material.uniforms.uHasMap.value = 1;
        }
        this.add(sign, L.pos[0] - d[0] * 0.07, L.pos[2] - d[2] * 0.07, L.pos[1] + 0.095, faceYaw(d[0], d[2]));
        this.fixtures.push({ f, emit, color: [3.2, 0.25, 0.1], mod: 1 });
        continue;
      }
      const model = this.models[FIXTURE_MODELS[kind]];
      if (!model && kind === 'bulb') {
        // no model yet: a bare bulb on its cord
        const emit = new THREE.Color(0, 0, 0);
        const g = new THREE.Group();
        const cord = new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.004, 0.22, 5), this.mats.dynamic(null));
        cord.material.uniforms.uColor.value.set(0x1a1a1a);
        cord.position.y = -0.11;
        const sock = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.02, 0.05, 10), this.mats.dynamic(null));
        sock.material.uniforms.uColor.value.set(0x2a2622);
        sock.position.y = -0.245;
        const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.03, 12, 10), this.mats.dynamic(null, { emissive: emit }));
        bulb.material.uniforms.uColor.value.set(0x8a8478);
        bulb.position.y = -0.295;
        g.add(cord, sock, bulb);
        const cy = L.ceil ?? L.pos[1] + 0.3;
        this.add(g, L.pos[0], L.pos[2], cy, 0);
        const c = L.color || [1, 0.82, 0.58];
        this.fixtures.push({ f, emit, color: [c[0] * 4, c[1] * 4, c[2] * 4] });
        continue;
      }
      if (!model && (kind === 'recessed' || kind === 'pool_light')) {
        // no model: a flush downlight (steel ring, frosted lens) or a round
        // lens set in a pool wall
        const emit = new THREE.Color(0, 0, 0);
        const g = new THREE.Group();
        const r = kind === 'recessed' ? 0.095 : 0.13;
        const ringMat = this.mats.dynamic(null, { rough: 0.35, metal: 0.7 });
        ringMat.uniforms.uColor.value.setRGB(0.72, 0.72, 0.7);
        const ring = new THREE.Mesh(new THREE.RingGeometry(r, r + 0.025, 24), ringMat);
        const lensMat = this.mats.dynamic(null, { emissive: emit, rough: 0.2 });
        lensMat.uniforms.uColor.value.setRGB(0.55, 0.57, 0.56);
        const lens = new THREE.Mesh(new THREE.CircleGeometry(r, 24), lensMat);
        lens.position.z = -0.002;
        g.add(ring, lens);
        const c = L.color || [1, 1, 1];
        const gain = kind === 'recessed' ? 3.0 : 2.4;
        if (kind === 'recessed') {
          g.rotation.x = Math.PI / 2;
          const holder = new THREE.Group();
          holder.add(g);
          this.add(holder, L.pos[0], L.pos[2], (L.ceil ?? lv.wallH) - 0.004, 0);
        } else {
          const m = L.mount || L.pos;
          this.add(g, m[0] + d[0] * 0.006, m[2] + d[2] * 0.006, m[1], faceYaw(d[0], d[2]));
        }
        this.fixtures.push({ f, emit, color: [c[0] * gain, c[1] * gain, c[2] * gain] });
        continue;
      }
      if (!model) continue;
      const obj = model.scene.clone(true);
      const emit = new THREE.Color(0, 0, 0);
      // (a floor lamp: its shade and bulb glow with the light)
      const glow = (m) => this.mats.dynamic(m, { emissive: emit });
      this.mats.convert(obj, { lens: glow, shade: glow, lamp_bulb: glow });
      const c = L.color || [1, 0.95, 0.85];
      const gain = FIXTURE_GAIN[kind] || 2;
      if (L.mount) {
        // wall-mounted: origin on the wall, front along the light's direction
        this.add(obj, L.mount[0], L.mount[2], L.mount[1], faceYaw(d[0], d[2]));
      } else if (kind === 'work_lamp') {
        this.add(obj, L.pos[0] - d[0] * 0.1, L.pos[2] - d[2] * 0.1, 0, faceYaw(d[0], d[2]));
      } else if (kind === 'lamp') {
        // stands on the floor under its light
        this.add(obj, L.pos[0], L.pos[2], L.floor ?? 0, L.yaw || 0);
      } else {
        // ceiling-mounted (on the ceiling it hangs from; zones with several
        // floors say which)
        this.add(obj, L.pos[0], L.pos[2], L.ceil ?? lv.wallH, L.yaw || 0);
      }
      this.fixtures.push({ f, emit, color: [c[0] * gain, c[1] * gain, c[2] * gain] });
    }
  }

  update(dt, player) {
    if (this.doors) this.doors.update(dt, player);
    this.time = (this.time || 0) + dt;
    if (this.houseUpdate) this.houseUpdate(dt, this.time);
    if (this.zoneUpdate) this.zoneUpdate(dt, this.time);
    for (const x of this.fixtures) {
      const s = (x.f.present === false ? 0 : x.f.s) * (x.mod ?? 1);
      x.emit.setRGB(x.color[0] * s, x.color[1] * s, x.color[2] * s);
    }
    if (this.door && this.door.leaf && this.door.opening) {
      this.door.open = Math.min(1, this.door.open + dt * 0.9);
      const t = this.door.open;
      const e = t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
      this.door.leaf.rotation.y = e * 1.6; // +y swings away from the push bar
    }
  }
}
