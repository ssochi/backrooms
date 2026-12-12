// Set dressing for the rebuilt Level 0 (zone 'lobby', tools/zones/lobby.py):
// the TV on its cart, the orange extension cord, the rope's direction clips,
// Dan's retroreflective floor arrows, the camp's wall map, tally marks, the
// stopped clock, the wall phone, puddles, buckets, fallen ceiling tiles and
// the stretched kitchen chairs. Called from Props.build().
import * as THREE from 'three';
import { rng } from '../core/util.js';
import { canvasTex, tapeSquareTexture } from './props.js';
import { loadHandFont } from '../game/handwriting.js';

export const LOBBY_MODELS = {
  tv: 'models/props/tv_cart.glb',
  phone: 'models/props/wall_phone.glb',
  clock: 'models/props/wall_clock.glb',
  bucket: 'models/props/bucket.glb',
  tile: 'models/props/ceiling_tile.glb',
  kchair: 'models/props/kitchen_chair.glb',
  schair: 'models/props/stretched_chair.glb',
};

const yawOf = (nx, nz) => Math.atan2(nx, nz);

function arrowTexture(retro) {
  return canvasTex(256, 256, (g, w, h) => {
    g.clearRect(0, 0, w, h);
    const R = rng(retro ? 5 : 9);
    g.save();
    g.translate(w / 2, h / 2);
    // an arrow cut from tape strips (pointing up = +v)
    g.beginPath();
    g.moveTo(0, -104);
    g.lineTo(62, -30);
    g.lineTo(22, -30);
    g.lineTo(22, 100);
    g.lineTo(-22, 100);
    g.lineTo(-22, -30);
    g.lineTo(-62, -30);
    g.closePath();
    g.fillStyle = retro ? 'rgb(206,208,200)' : 'rgb(64,118,182)';
    g.fill();
    // the prismatic tape's diamond grid, dirt, scuffs
    g.globalCompositeOperation = 'source-atop';
    g.strokeStyle = 'rgba(0,0,0,0.10)';
    g.lineWidth = 1;
    for (let i = -260; i < 260; i += 9) {
      g.beginPath();
      g.moveTo(i, -130);
      g.lineTo(i + 260, 130);
      g.stroke();
      g.beginPath();
      g.moveTo(i, 130);
      g.lineTo(i + 260, -130);
      g.stroke();
    }
    for (let i = 0; i < 40; i++) {
      g.fillStyle = `rgba(40,34,26,${0.05 + R() * 0.12})`;
      g.beginPath();
      g.arc((R() - 0.5) * 140, (R() - 0.5) * 220, 2 + R() * 12, 0, 7);
      g.fill();
    }
    g.restore();
  });
}

function puddleTexture(seed) {
  return canvasTex(256, 256, (g, w, h) => {
    const R = rng(seed);
    g.clearRect(0, 0, w, h);
    const pts = [];
    const n = 18;
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2;
      const r = 70 + R() * 50;
      pts.push([w / 2 + Math.cos(a) * r, h / 2 + Math.sin(a) * r * (0.7 + R() * 0.3)]);
    }
    // soft wet edge, then the water
    for (let k = 0; k < 6; k++) {
      g.beginPath();
      pts.forEach(([x, y], i) => {
        const sx = w / 2 + (x - w / 2) * (1.08 - k * 0.04), sy = h / 2 + (y - h / 2) * (1.08 - k * 0.04);
        i ? g.lineTo(sx, sy) : g.moveTo(sx, sy);
      });
      g.closePath();
      g.fillStyle = `rgba(28,26,18,${0.12 + k * 0.05})`;
      g.fill();
    }
  });
}

function tallyTexture(seed) {
  return canvasTex(256, 128, (g, w, h) => {
    const R = rng(seed);
    g.clearRect(0, 0, w, h);
    g.strokeStyle = 'rgba(30,30,34,0.85)';
    g.lineCap = 'round';
    let x = 18;
    for (let grp = 0; grp < 3; grp++) {
      const n = grp < 2 ? 5 : 3;
      for (let i = 0; i < Math.min(n, 4); i++) {
        g.lineWidth = 4 + R() * 1.5;
        g.beginPath();
        g.moveTo(x + i * 14 + (R() - 0.5) * 3, 22 + R() * 6);
        g.lineTo(x + i * 14 + (R() - 0.5) * 5, 100 + R() * 8);
        g.stroke();
      }
      if (n === 5) {
        g.lineWidth = 4;
        g.beginPath();
        g.moveTo(x - 6, 86 + R() * 6);
        g.lineTo(x + 52, 36 + R() * 6);
        g.stroke();
      }
      x += 78;
    }
  });
}

/** the camp's map, drawn in marker straight on the wallpaper */
function wallMapTexture(labels) {
  const fam = 'Caveat';
  return canvasTex(1024, 640, (g, w, h) => {
    const R = rng(31);
    g.clearRect(0, 0, w, h);
    const ink = 'rgba(24,26,40,0.88)';
    const red = 'rgba(150,24,20,0.9)';
    g.lineCap = 'round';
    g.lineJoin = 'round';
    const wob = (pts, width, col) => {
      g.strokeStyle = col;
      g.lineWidth = width;
      g.beginPath();
      pts.forEach(([x, y], i) => {
        const jx = (R() - 0.5) * 3, jy = (R() - 0.5) * 3;
        i ? g.lineTo(x + jx, y + jy) : g.moveTo(x + jx, y + jy);
      });
      g.stroke();
    };
    // camp box, the line going right then down, the cut, a wavy dashed
    // way on to "TV", a hatched dark patch, a door with a question mark
    wob([[120, 120], [200, 116], [204, 190], [122, 194], [120, 120]], 6, ink);
    g.font = `52px "${fam}", cursive`;
    g.fillStyle = ink;
    g.fillText('X', 146, 172);
    wob([[204, 150], [420, 156], [428, 330], [560, 336], [566, 470]], 7, red);
    g.font = `40px "${fam}", cursive`;
    g.fillStyle = red;
    g.fillText(labels.line, 300, 140);
    wob([[548, 456], [584, 486]], 6, ink);
    wob([[584, 456], [548, 486]], 6, ink);
    // dashed: the way Dan went
    g.setLineDash([16, 14]);
    wob([[566, 480], [500, 520], [380, 520], [300, 470]], 5, ink);
    g.setLineDash([]);
    g.fillStyle = ink;
    g.font = `50px "${fam}", cursive`;
    g.fillText(labels.tv, 210, 470);
    wob([[200, 480], [292, 486], [296, 430], [206, 426], [200, 480]], 4, ink);
    // hatched dark area
    for (let i = 0; i < 9; i++) wob([[40 + i * 18, 560], [90 + i * 18, 500]], 4, ink);
    g.font = `44px "${fam}", cursive`;
    g.fillText(labels.dark, 60, 610);
    // door?
    wob([[700, 520], [700, 600], [760, 600], [760, 520], [700, 520]], 5, ink);
    g.fillText(labels.door, 780, 580);
    // spawn-side note
    g.font = `34px "${fam}", cursive`;
    g.fillText(labels.here, 96, 90);
  });
}

function clipTagTexture(n) {
  return canvasTex(256, 128, (g, w, h) => {
    g.fillStyle = '#e8e4d6';
    g.fillRect(0, 0, w, h);
    // thick marker strokes: thin handwriting melts into the tape's blur
    g.fillStyle = g.strokeStyle = 'rgba(16,16,24,0.95)';
    g.lineWidth = 7;
    g.lineJoin = 'round';
    g.font = 'bold 108px "Caveat", cursive';
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    g.strokeText('D-' + n, w / 2, h / 2 + 4);
    g.fillText('D-' + n, w / 2, h / 2 + 4);
  });
}

export async function buildLobbyProps(P) {
  const lv = P.level;
  const mats = P.mats;
  const R = rng(9191);
  await loadHandFont('Caveat');

  // --- blue tape square at the spawn ----------------------------------------
  for (const f of lv.features('tape_square')) {
    const sq = new THREE.Mesh(new THREE.PlaneGeometry(f.size || 1.2, f.size || 1.2), mats.decal(tapeSquareTexture(), null, { gloss: 0.5 }));
    sq.rotation.order = 'YXZ';
    sq.rotation.x = -Math.PI / 2;
    const it = P.add(sq, f.pos[0], f.pos[1], 0.004);
    sq.rotation.y = 0.07;
    it.yawFixed = true;
  }

  // --- wall decals: tally marks, the wall map --------------------------------
  const wallDecal = (tex, w, h, f, opts = {}) => {
    const [nx, nz] = f.normal;
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mats.decal(tex, null, { normal: [nx, 0, nz], gloss: 0, ...opts }));
    P.add(m, f.pos[0] + nx * 0.004, f.pos[1] + nz * 0.004, f.y ?? 1.4, yawOf(nx, nz));
    return m;
  };
  for (const f of lv.features('tally')) wallDecal(tallyTexture(5), 0.36, 0.18, f);
  const wm = lv.feature('wall_map');
  if (wm) {
    P.wallMap = { f: wm, mesh: null };
    P.writeWallMap = (labels) => {
      if (P.wallMap.mesh) P.root.remove(P.wallMap.mesh);
      P.wallMap.mesh = wallDecal(wallMapTexture(labels), 1.6, 1.0, wm);
    };
  }

  // --- the rope's direction clips -------------------------------------------
  const clipShape = new THREE.Shape();
  clipShape.moveTo(0, 0.05);
  clipShape.lineTo(0.03, 0.0);
  clipShape.lineTo(0.012, 0.0);
  clipShape.lineTo(0.012, -0.04);
  clipShape.lineTo(-0.012, -0.04);
  clipShape.lineTo(-0.012, 0.0);
  clipShape.lineTo(-0.03, 0.0);
  clipShape.closePath();
  const clipGeo = new THREE.ExtrudeGeometry(clipShape, { depth: 0.008, bevelEnabled: false });
  clipGeo.rotateX(-Math.PI / 2); // the tip (shape +y) now points to local -z
  const clipMat = mats.dynamic(null, { rough: 0.5 });
  clipMat.uniforms.uColor.value.setRGB(0.85, 0.62, 0.05);
  // the tag: a white plastic plate across the line behind the arrow, numbered
  // in thick marker so it reads from standing height with the zoom
  const tagGeo = new THREE.BoxGeometry(0.1, 0.003, 0.05);
  // the rope as drawn (props.js lays a slack curve through the route points),
  // sampled from the camp outward so a clip can sit on it and point onward
  const line = [];
  // (a piece's own x, z, not its mesh position: wrap placement may have moved it)
  for (const it of P.items.filter((it) => (P.ropePieces || []).includes(it.obj))) {
    const path = it.obj.geometry.parameters.path;
    for (const p of path.getSpacedPoints(Math.ceil(path.getLength() / 0.02))) line.push([p.x + it.x, p.y, p.z + it.z]);
  }
  if (!line.length) {
    const pts = (lv.feature('rope') || {}).points || [];
    for (let i = 0; i + 1 < pts.length; i++) {
      const [ax, az] = pts[i], [bx, bz] = pts[i + 1];
      const n = Math.max(1, Math.ceil(Math.hypot(bx - ax, bz - az) / 0.02));
      for (let k = 0; k <= n; k++) line.push([ax + ((bx - ax) * k) / n, 0.012, az + ((bz - az) * k) / n]);
    }
  }
  for (const f of lv.features('clip')) {
    let x = f.pos[0], z = f.pos[1], ry = 0.012, yaw = f.yaw + Math.PI;
    if (line.length > 1) {
      let bi = 0, bd = Infinity;
      for (let i = 0; i < line.length; i++) {
        const d = (line[i][0] - x) ** 2 + (line[i][2] - z) ** 2;
        if (d < bd) {
          bd = d;
          bi = i;
        }
      }
      // where the line runs into a wall or furniture, slide along it to the
      // nearest clear spot so the arrow and its tag are not buried
      const clear = (i) => !lv.grid || !lv.grid.hitsCircle(line[i][0], line[i][2], 0.12);
      for (let k = 1; k < 100 && !clear(bi); k++) {
        if (bi + k < line.length && clear(bi + k)) bi += k;
        else if (bi - k >= 0 && clear(bi - k)) bi -= k;
      }
      const p0 = line[Math.max(0, bi - 2)], p1 = line[Math.min(line.length - 1, bi + 2)];
      [x, ry, z] = line[bi];
      // the arrow's tip (local -z) along the route, away from the camp
      yaw = Math.atan2(-(p1[0] - p0[0]), -(p1[2] - p0[2]));
    }
    const g = new THREE.Group();
    const a = new THREE.Mesh(clipGeo, clipMat);
    // threaded on the line: the rope's top runs inside the arrow's thickness
    a.position.y = ry + 0.006;
    g.add(a);
    const tagMat = mats.dynamic(null, { rough: 0.6 });
    tagMat.uniforms.uColor.value.setRGB(1, 1, 1);
    tagMat.uniforms.uMap.value = clipTagTexture(f.n);
    tagMat.uniforms.uHasMap.value = 1;
    const tag = new THREE.Mesh(tagGeo, tagMat);
    // upright for someone walking out along the rope (text top = arrow tip)
    tag.position.set(0, ry + 0.0125, 0.075);
    g.add(tag);
    P.add(g, x, z, 0, yaw);
  }

  // --- the orange extension cord, taped down ---------------------------------
  const cord = lv.feature('cord');
  if (cord) {
    const cmat = mats.dynamic(null, { rough: 0.55 });
    cmat.uniforms.uColor.value.setRGB(0.78, 0.26, 0.03);
    const tapeTex = canvasTex(64, 32, (g, w, h) => {
      g.fillStyle = 'rgb(150,150,146)';
      g.fillRect(2, 0, w - 4, h);
      g.fillStyle = 'rgba(0,0,0,0.15)';
      for (let i = 0; i < 6; i++) g.fillRect(4 + i * 10, 0, 2, h);
    });
    const tapeMat = mats.decal(tapeTex, null, { gloss: 0.4 });
    const pts = cord.points;
    const pieces = [];
    let cur = [pts[0]];
    for (let i = 1; i < pts.length; i++) {
      cur.push(pts[i]);
      if (cur.length >= 8 && i < pts.length - 1) {
        pieces.push(cur);
        cur = [pts[i]];
      }
    }
    pieces.push(cur);
    for (const pc of pieces) {
      const cx = pc.reduce((a, p) => a + p[0], 0) / pc.length;
      const cz = pc.reduce((a, p) => a + p[1], 0) / pc.length;
      const dense = [];
      for (let i = 0; i < pc.length - 1; i++) {
        const [ax, az] = pc[i], [bx, bz] = pc[i + 1];
        const L = Math.hypot(bx - ax, bz - az);
        const n = Math.max(2, Math.round(L / 0.25));
        for (let k = 0; k < n; k++) {
          const t = k / n;
          const w = Math.sin((i * 13 + k) * 0.7) * 0.025 * Math.min(1, t * (1 - t) * 8);
          const nx = -(bz - az) / L, nz = (bx - ax) / L;
          dense.push(new THREE.Vector3(ax + (bx - ax) * t + nx * w - cx, 0.006, az + (bz - az) * t + nz * w - cz));
        }
      }
      const last = pc[pc.length - 1];
      dense.push(new THREE.Vector3(last[0] - cx, 0.006, last[1] - cz));
      const curve = new THREE.CatmullRomCurve3(dense);
      const geo = new THREE.TubeGeometry(curve, dense.length * 2, 0.0045, 5, false);
      P.add(new THREE.Mesh(geo, cmat), cx, cz, 0, 0);
      // tape across it every ~2.4 m
      const len = curve.getLength();
      for (let s = 1.0; s < len; s += 2.2 + R() * 0.6) {
        const p = curve.getPointAt(s / len), t = curve.getTangentAt(s / len);
        const tp = new THREE.Mesh(new THREE.PlaneGeometry(0.06, 0.13), tapeMat);
        tp.rotation.order = 'YXZ';
        tp.rotation.x = -Math.PI / 2;
        const it = P.add(tp, p.x + cx, p.z + cz, 0.0105);
        tp.rotation.y = Math.atan2(t.x, t.z) + (R() - 0.5) * 0.3;
        it.yawFixed = true;
      }
    }
    // the plug in the outlet at the cut
    const o = lv.features('outlet').find((f) => f.live);
    if (o) {
      const plug = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.05, 0.035), cmat);
      P.add(plug, o.pos[0] + o.normal[0] * 0.02, o.pos[1] + o.normal[1] * 0.02, 0.33, yawOf(o.normal[0], o.normal[1]));
      const drop = new THREE.CatmullRomCurve3([
        new THREE.Vector3(0, 0.33, 0), new THREE.Vector3(0.0, 0.2, 0.03), new THREE.Vector3(0, 0.02, 0.12),
        new THREE.Vector3(0, 0.006, 0.3),
      ]);
      const dm = new THREE.Mesh(new THREE.TubeGeometry(drop, 16, 0.0045, 5, false), cmat);
      P.add(dm, o.pos[0] + o.normal[0] * 0.02, o.pos[1] + o.normal[1] * 0.02, 0, yawOf(o.normal[0], o.normal[1]));
    }
  }

  // --- Dan's retroreflective arrows (they only show in the camera light) ------
  const retroMat = mats.decal(arrowTexture(true), new THREE.Color(0.55, 0.55, 0.53), { retro: 1, gloss: 0.1 });
  for (const f of lv.features('refl_arrow')) {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.42), retroMat);
    m.rotation.order = 'YXZ';
    m.rotation.x = -Math.PI / 2;
    const it = P.add(m, f.pos[0], f.pos[1], 0.004);
    // (f.yaw is a view yaw along Dan's route: laid flat, the texture's up
    // points along it as it is; they lead from the kitchen to the crack)
    m.rotation.y = f.yaw + (R() - 0.5) * 0.12;
    it.yawFixed = true;
  }

  // --- the TV on its cart ---------------------------------------------------
  const tvF = lv.feature('tv');
  if (tvF) {
    const tv = P.make('tv', [0.6, 1.3, 0.46, 0x333333]);
    const screenTex = new THREE.DataTexture(new Uint8Array([10, 14, 40, 255]), 1, 1);
    screenTex.needsUpdate = true;
    const emit = new THREE.Color(1, 1, 1);
    let screenMat = null;
    tv.traverse((o) => {
      if (o.isMesh && o.material && /screen/.test(o.material.name || '')) {
        screenMat = mats.dynamic(null, { rough: 0.1, emissive: emit });
        screenMat.uniforms.uColor.value.setRGB(0.02, 0.02, 0.02);
        screenMat.uniforms.uEmMap.value = screenTex;
        screenMat.uniforms.uHasEmMap.value = 1;
        // (its pictures are canvases and render targets: v runs up, the model's v down)
        screenMat.uniforms.uEmFlipY.value = 1;
        o.material = screenMat;
      }
      if (o.isMesh && o.material && /vcr_display/.test(o.material.name || '')) {
        o.material.uniforms && o.material.uniforms.uEmissive && o.material.uniforms.uEmissive.value.setRGB(0.1, 0.9, 0.3);
      }
    });
    // the model faces -Y in Blender = +Z here; the feature yaw is the facing
    P.add(tv, tvF.pos[0], tvF.pos[1], 0, tvF.yaw + Math.PI);
    P.tv = { obj: tv, x: tvF.pos[0], z: tvF.pos[1], yaw: tvF.yaw + Math.PI, screenMat, emit, setTexture: (t) => screenMat && (screenMat.uniforms.uEmMap.value = t) };
  }

  // --- chairs: the kitchen's stretched ones, the chair under the rope --------
  for (const f of lv.features('stretched_chair')) P.add(P.make('schair', [0.45, 1.9, 0.45, 0x6d6a35]), f.pos[0], f.pos[1], 0, f.yaw);
  for (const f of lv.features('kitchen_chair')) P.add(P.make('kchair', [0.45, 0.85, 0.45, 0x6d6a35]), f.pos[0], f.pos[1], 0, f.yaw);
  for (const f of lv.features('rope_chair')) P.add(P.make('chair', [0.45, 0.85, 0.5, 0x6a4020]), f.pos[0], f.pos[1], 0, f.yaw);

  // --- the stopped clock ------------------------------------------------------
  for (const f of lv.features('clock')) {
    const c = P.make('clock', [0.3, 0.3, 0.05, 0x181818]);
    const [nx, nz] = f.normal;
    // (the model's back is on its wall and its face toward +z: face the room)
    P.add(c, f.pos[0], f.pos[1], f.y ?? 2.0, yawOf(nx, nz));
    // 4:47 and 31 s, and it stays there
    const set = (name, frac) => {
      const h = c.getObjectByName(name);
      if (h) h.rotation.z = -frac * Math.PI * 2;
    };
    set('hand_hour', (4 + 47 / 60) / 12);
    set('hand_minute', 47.5 / 60);
    set('hand_second', 31 / 60);
    P.clock = c;
  }

  // --- the phone in the exit pocket ------------------------------------------
  const ph = lv.feature('phone');
  if (ph) {
    const c = P.make('phone', [0.11, 0.22, 0.06, 0xcbbd9c]);
    const [nx, nz] = ph.normal;
    // (back on the wall, keypad toward +z: face the room)
    P.add(c, ph.pos[0], ph.pos[1], ph.y ?? 1.4, yawOf(nx, nz));
    P.phone = { obj: c, x: ph.pos[0], z: ph.pos[1], y: ph.y ?? 1.4 };
  }

  // --- wet rooms: puddles and buckets; fallen ceiling tiles ---------------------
  const puddleTexs = [puddleTexture(1), puddleTexture(2), puddleTexture(3)];
  const puddleMats = puddleTexs.map((t) => mats.decal(t, null, { gloss: 1.6 }));
  for (const f of lv.features('puddle')) {
    const s = (f.r || 1) * 2;
    const m = new THREE.Mesh(new THREE.PlaneGeometry(s, s), puddleMats[Math.floor(R() * 3)]);
    m.rotation.order = 'YXZ';
    m.rotation.x = -Math.PI / 2;
    const it = P.add(m, f.pos[0], f.pos[1], 0.003);
    m.rotation.y = R() * 6.28;
    it.yawFixed = true;
  }
  // buckets (you can knock one over)
  P.buckets = [];
  for (const f of lv.features('bucket')) {
    const it = P.add(P.make('bucket', [0.3, 0.3, 0.3, 0x5f7584]), f.pos[0], f.pos[1], 0, f.yaw);
    P.buckets.push({ it, x: f.pos[0], z: f.pos[1], down: false });
  }
  for (const f of lv.features('fallen_tile')) P.add(P.make('tile', [1.2, 0.03, 1.2, 0xd9d2bf]), f.pos[0], f.pos[1], 0, f.yaw);
}
