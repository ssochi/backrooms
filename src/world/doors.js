// Fire doors: a real door in a real opening (zone feature 'fire_door'). The
// zone bakes the door shut (a bake occluder) and blocks its opening in the
// rasters; this draws the door, swings its leaf, opens and shuts the opening
// in the grid, and lets the closer pull it back once you are through.
import * as THREE from 'three';

const SWING = 1.6; // fully open (rad), away from the push bar

const ease = (t) => (t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2);

const SIGNS = { staff: 'STAFF ONLY' };

/** a printed steel sign on a fire door: FIRE EXIT / KEEP CLEAR */
function firePlate(P) {
  const c = document.createElement('canvas');
  c.width = 384;
  c.height = 256;
  const g = c.getContext('2d');
  g.fillStyle = 'rgb(234,230,218)';
  g.fillRect(0, 0, 384, 256);
  g.strokeStyle = 'rgb(168,30,26)';
  g.lineWidth = 10;
  g.strokeRect(14, 14, 356, 228);
  g.fillStyle = 'rgb(168,30,26)';
  g.font = 'bold 74px Arial, "Helvetica Neue", sans-serif';
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  g.fillText('FIRE EXIT', 192, 100);
  g.fillStyle = 'rgb(30,30,32)';
  g.font = 'bold 40px Arial, "Helvetica Neue", sans-serif';
  g.fillText('KEEP CLEAR', 192, 176);
  // scuffs, a sticker's ghost, rust at the screw holes
  for (let i = 0; i < 160; i++) {
    g.fillStyle = `rgba(90,80,60,${Math.random() * 0.08})`;
    g.fillRect(Math.random() * 384, Math.random() * 256, 2 + Math.random() * 10, 1 + Math.random() * 3);
  }
  for (const [x, y] of [[30, 30], [354, 30], [30, 226], [354, 226]]) {
    g.fillStyle = 'rgba(120,70,30,0.5)';
    g.beginPath();
    g.arc(x, y, 9, 0, Math.PI * 2);
    g.fill();
    g.fillStyle = 'rgb(150,148,140)';
    g.beginPath();
    g.arc(x, y, 5, 0, Math.PI * 2);
    g.fill();
  }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.2), P.mats.decal(tex, null, { normal: [0, 0, 1], gloss: 0.35 }));
  m.position.set(0.4565, 1.5, 0.054);
  m.userData.leafDecal = true;
  return m;
}

/** an engraved plastic plate screwed to the door at eye height */
function signPlate(P, kind) {
  if (kind === 'fire') return firePlate(P);
  const c = document.createElement('canvas');
  c.width = 256;
  c.height = 80;
  const g = c.getContext('2d');
  g.fillStyle = 'rgb(214,210,198)';
  g.fillRect(0, 0, 256, 80);
  g.strokeStyle = 'rgba(60,58,52,0.6)';
  g.lineWidth = 4;
  g.strokeRect(5, 5, 246, 70);
  g.fillStyle = 'rgb(36,36,38)';
  g.font = 'bold 40px Arial, "Helvetica Neue", sans-serif';
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  g.fillText(SIGNS[kind] || kind, 128, 42);
  for (const x of [16, 240]) {
    g.fillStyle = 'rgb(150,148,140)';
    g.beginPath();
    g.arc(x, 40, 4, 0, Math.PI * 2);
    g.fill();
  }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(0.25, 0.078), P.mats.decal(tex, null, { normal: [0, 0, 1], gloss: 0.4 }));
  // leaf space: origin on the hinge, the leaf runs along +x, its push face at +z 0.0505
  m.position.set(0.4565, 1.56, 0.054);
  m.userData.leafDecal = true;
  return m;
}

export class FireDoors {
  constructor(props) {
    this.props = props;
    this.list = [];
    this.byId = new Map();
    this.onLatch = null; // (door) => void, when a closing door clicks shut
  }

  build() {
    const P = this.props;
    const lv = P.level;
    for (const f of lv.features('fire_door')) {
      const [nx, nz] = f.normal;
      const yaw = Math.atan2(nx, nz);
      let obj;
      if (P.models.door) {
        obj = P.models.door.scene.clone(true);
        P.mats.convert(obj);
      } else {
        obj = new THREE.Group();
        const leaf = new THREE.Mesh(new THREE.BoxGeometry(0.91, 2.13, 0.045), P.mats.dynamic(null));
        leaf.geometry.translate(0.455, 1.065, -0.0225);
        leaf.position.set(-0.456, 0.01, -0.0505);
        leaf.name = 'door_leaf';
        leaf.material.uniforms.uColor.value.set(0x9d9682);
        obj.add(leaf);
      }
      const y = f.y || 0;
      if (f.void) {
        // nothing is built behind this door: show darkness when it opens
        const m = new THREE.MeshBasicMaterial({ color: 0x000000 });
        const q = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 2.2), m);
        q.position.set(0, 1.08, -0.2);
        obj.add(q);
      }
      P.add(obj, f.pos[0], f.pos[1], y, yaw);
      // a plate on the push side of the leaf ("STAFF ONLY")
      const leafNode = obj.getObjectByName('door_leaf');
      if (f.sign && leafNode) leafNode.add(signPlate(P, f.sign));
      const d = {
        id: f.id,
        f,
        obj,
        leaf: obj.getObjectByName('door_leaf'),
        nx,
        nz,
        x: f.pos[0],
        z: f.pos[1],
        y,
        rect: f.rect,
        open: 0,
        target: 0,
        speed: 1,
        locked: !!f.locked,
        locked0: !!f.locked,
        blocked: true,
        closer: false, // pull shut once you are through
        closing: false,
      };
      this.list.push(d);
      this.byId.set(f.id, d);
      // a handle on each side (the push bar in front, a pull handle behind)
      const front = { id: 'door_' + f.id, door: f.id, side: 1, x: d.x + nx * 0.45, z: d.z + nz * 0.45, y: y + 1.0, r: 1.5, prompt: 'open', prompt0: 'open' };
      const back = { id: 'door_' + f.id, door: f.id, side: -1, x: d.x - nx * 0.6, z: d.z - nz * 0.6, y: y + 1.0, r: 1.5, prompt: 'open', prompt0: 'open' };
      // (each handle is only for the side of the door it is on: see Props.pick)
      for (const h of [front, back]) h.plane = [d.x, d.z, nx * h.side, nz * h.side];
      P.interactables.push(front, back);
      d.handles = [front, back];
    }
  }

  get(id) {
    return this.byId.get(id);
  }

  /** swing it open (the latch has already been pushed) */
  open(id, speed = 0.9) {
    const d = this.byId.get(id);
    if (!d) return null;
    d.target = 1;
    d.speed = speed;
    d.closing = false;
    return d;
  }

  /** let the closer pull it shut (slowly; it clicks at the end) */
  shut(id, speed = 0.33) {
    const d = this.byId.get(id);
    if (!d) return;
    d.target = 0;
    d.speed = speed;
    d.closing = true;
  }

  setLocked(id, on) {
    const d = this.byId.get(id);
    if (d) d.locked = on;
  }

  /** which side of the door is a point on (+1: the push-bar side) */
  side(d, x, z) {
    const S = this.props.level.size;
    const dx = x - d.x, dz = z - d.z;
    const wx = S < 1e8 ? dx - Math.round(dx / S) * S : dx;
    const wz = S < 1e8 ? dz - Math.round(dz / S) * S : dz;
    return wx * d.nx + wz * d.nz;
  }

  reset() {
    const grid = this.props.level.grid;
    for (const d of this.list) {
      d.open = d.target = 0;
      d.closing = false;
      d.closer = false;
      d.locked = d.locked0;
      if (d.leaf) d.leaf.rotation.y = 0;
      if (!d.blocked) {
        grid.setBlocked(d.rect[0], d.rect[1], d.rect[2], d.rect[3], true);
        d.blocked = true;
        this._nav(d);
      }
    }
  }

  _nav(d) {
    const nav = this.props.level.nav;
    if (nav && nav.refresh) nav.refresh(d.rect[0], d.rect[1], d.rect[2], d.rect[3]);
  }

  update(dt, player) {
    const grid = this.props.level.grid;
    for (const d of this.list) {
      if (d.open !== d.target) {
        const k = d.speed * dt;
        d.open = d.target > d.open ? Math.min(d.target, d.open + k) : Math.max(d.target, d.open - k);
        if (d.closing && d.open === 0) {
          d.closing = false;
          if (this.onLatch) this.onLatch(d);
        }
      }
      if (d.leaf) d.leaf.rotation.y = ease(d.open) * SWING;
      // the opening is passable once the leaf is well out of the way
      const passable = d.open > 0.4;
      if (passable === d.blocked) {
        grid.setBlocked(d.rect[0], d.rect[1], d.rect[2], d.rect[3], !passable);
        d.blocked = !passable;
        this._nav(d);
      }
      // the closer: once you are through and clear of the leaf's swing
      if (d.closer && d.target === 1 && d.open >= 1 && player) {
        if (this.side(d, player.x, player.z) < -1.25) this.shut(d.id);
      }
    }
  }
}
