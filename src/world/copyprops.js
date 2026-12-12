// The copy (zone 'copy'): the set dressing that is not baked. The grille at
// the duct's mouth (you push it out), the loose sheet of drywall with the
// TV's light at its edges (you push it in), the TV on its cart playing the
// store's advert, Marta's radio and her last note, the glass in the
// storefront doors (brick behind), the TV in the room at the end.
import * as THREE from 'three';
import { rng } from '../core/util.js';
import { canvasTex, faceYaw } from './props.js';
import { addGlass } from './galleryprops.js';

const ease = (t) => (t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2);

/** the store's advert, as a local station ran it in its last weeks: a few
 *  cards in turn, a slow roll, a logo. Our own store and our own words. */
export class Advert {
  constructor(w = 160, h = 120) {
    this.c = document.createElement('canvas');
    this.c.width = w;
    this.c.height = h;
    this.g = this.c.getContext('2d');
    this.tex = new THREE.CanvasTexture(this.c);
    this.tex.colorSpace = THREE.SRGBColorSpace;
    this.t = 0;
    this.acc = 0;
    this.light = 0.5;
    this.lines = null; // localised text
  }

  /** text for the cards (strings[lang].advert) */
  setText(lines) {
    this.lines = lines;
  }

  update(dt) {
    this.t += dt;
    this.acc += dt;
    if (this.acc < 1 / 15) return;
    this.acc = 0;
    this._draw();
    this.tex.needsUpdate = true;
  }

  _draw() {
    const g = this.g, w = this.c.width, h = this.c.height;
    const L = this.lines || {
      name: 'HALVORSEN', sub: 'HOME FURNISHINGS', closing: 'CLOSING DOWN', must: 'EVERYTHING MUST GO',
      sofas: 'SOFAS FROM', price: '$199', was: '$449', off: '40-70% OFF', open: 'OPEN TILL 9 EVERY NIGHT', last: 'LAST DAYS',
    };
    const T = this.t % 30;
    const card = T < 5 ? 0 : T < 10 ? 1 : T < 15.5 ? 2 : T < 21 ? 3 : T < 25.5 ? 4 : 0;
    const k = (T % 5.5) / 5.5;
    let light = 0.5;
    g.save();
    if (card === 0) {
      // the logo: navy, a gold rule, the name
      const bg = g.createLinearGradient(0, 0, 0, h);
      bg.addColorStop(0, '#16224a');
      bg.addColorStop(1, '#0b1028');
      g.fillStyle = bg;
      g.fillRect(0, 0, w, h);
      g.fillStyle = '#d8b25a';
      g.fillRect(w * 0.12, h * 0.6, w * 0.76, 2);
      g.textAlign = 'center';
      g.fillStyle = '#f1e6c4';
      g.font = `bold ${Math.round(h * 0.2)}px Georgia, "Times New Roman", serif`;
      g.fillText(L.name, w / 2, h * 0.5);
      g.font = `${Math.round(h * 0.09)}px Georgia, "Times New Roman", serif`;
      g.fillStyle = '#d8b25a';
      g.fillText(L.sub, w / 2, h * 0.75);
      light = 0.35;
    } else if (card === 1) {
      // CLOSING DOWN: a red banner across yellow
      g.fillStyle = '#e8c838';
      g.fillRect(0, 0, w, h);
      g.save();
      g.translate(w / 2, h / 2);
      g.rotate(-0.12);
      g.fillStyle = '#c4161c';
      g.fillRect(-w * 0.7, -h * 0.17, w * 1.4, h * 0.34);
      g.fillStyle = '#ffffff';
      g.textAlign = 'center';
      g.font = `bold ${Math.round(h * 0.17)}px Impact, "Arial Black", sans-serif`;
      g.fillText(L.closing, 0, h * 0.06);
      g.restore();
      g.fillStyle = '#1a1a1a';
      g.textAlign = 'center';
      g.font = `bold ${Math.round(h * 0.09)}px Arial, sans-serif`;
      g.fillText(L.must, w / 2, h * 0.88 - Math.sin(this.t * 6) * 1.5);
      light = 0.9;
    } else if (card === 2) {
      // a sofa on a showroom floor (a shape, at this size), the price
      g.fillStyle = '#6a5a48';
      g.fillRect(0, 0, w, h);
      g.fillStyle = '#857160';
      g.fillRect(0, h * 0.62, w, h * 0.38);
      const sx = w * (0.18 + 0.05 * k);
      g.fillStyle = '#5c2f2a';
      g.fillRect(sx, h * 0.36, w * 0.5, h * 0.18);
      g.fillRect(sx - w * 0.04, h * 0.44, w * 0.58, h * 0.16);
      g.fillStyle = '#3a1c18';
      g.fillRect(sx, h * 0.6, w * 0.03, h * 0.05);
      g.fillRect(sx + w * 0.47, h * 0.6, w * 0.03, h * 0.05);
      g.textAlign = 'left';
      g.fillStyle = '#ffffff';
      g.font = `bold ${Math.round(h * 0.1)}px Arial, sans-serif`;
      g.fillText(L.sofas, w * 0.08, h * 0.18);
      g.fillStyle = '#ffe14a';
      g.font = `bold ${Math.round(h * 0.2)}px Impact, "Arial Black", sans-serif`;
      g.fillText(L.price, w * 0.56, h * 0.9);
      g.fillStyle = '#e0e0e0';
      g.font = `${Math.round(h * 0.09)}px Arial, sans-serif`;
      g.fillText(L.was, w * 0.6, h * 0.3);
      g.strokeStyle = '#d01818';
      g.lineWidth = 2;
      g.beginPath();
      g.moveTo(w * 0.58, h * 0.27);
      g.lineTo(w * 0.86, h * 0.25);
      g.stroke();
      light = 0.55;
    } else if (card === 3) {
      // the percentage, on a starburst
      g.fillStyle = '#0f3a8c';
      g.fillRect(0, 0, w, h);
      g.save();
      g.translate(w / 2, h / 2);
      g.rotate(this.t * 0.6);
      g.fillStyle = '#ffd21a';
      g.beginPath();
      for (let i = 0; i < 24; i++) {
        const a = (i / 24) * Math.PI * 2, r = i % 2 ? h * 0.3 : h * 0.46;
        g.lineTo(Math.cos(a) * r, Math.sin(a) * r);
      }
      g.closePath();
      g.fill();
      g.restore();
      g.fillStyle = '#c4161c';
      g.textAlign = 'center';
      g.font = `bold ${Math.round(h * 0.16)}px Impact, "Arial Black", sans-serif`;
      g.fillText(L.off, w / 2, h * 0.56);
      light = 0.8;
    } else {
      // the hours, white on black, LAST DAYS blinking
      g.fillStyle = '#080808';
      g.fillRect(0, 0, w, h);
      g.textAlign = 'center';
      g.fillStyle = '#ffffff';
      g.font = `bold ${Math.round(h * 0.1)}px Arial, sans-serif`;
      g.fillText(L.open, w / 2, h * 0.42);
      if ((this.t * 2) % 2 < 1.3) {
        g.fillStyle = '#ff3a2a';
        g.font = `bold ${Math.round(h * 0.15)}px Impact, "Arial Black", sans-serif`;
        g.fillText(L.last, w / 2, h * 0.7);
      }
      light = 0.25;
    }
    g.restore();
    // the station's picture: a slow roll bar, noise, soft
    const roll = ((this.t * 0.11) % 1) * h;
    g.fillStyle = 'rgba(255,255,255,0.06)';
    g.fillRect(0, roll, w, 6);
    g.fillStyle = 'rgba(0,0,0,0.18)';
    g.fillRect(0, roll + 6, w, 3);
    for (let i = 0; i < 90; i++) {
      g.fillStyle = `rgba(${Math.random() < 0.5 ? '0,0,0' : '255,255,255'},${Math.random() * 0.12})`;
      g.fillRect(Math.random() * w, Math.random() * h, 1 + Math.random() * 3, 1);
    }
    this.light = light;
  }
}

/** a sheet of drywall, taped at its edges, a corner pulled out */
function drywallTexture(seed) {
  return canvasTex(256, 512, (g, w, h) => {
    const R = rng(seed);
    g.fillStyle = 'rgb(214,212,204)';
    g.fillRect(0, 0, w, h);
    for (let i = 0; i < 500; i++) {
      g.fillStyle = `rgba(${R() < 0.5 ? '120,118,110' : '240,238,232'},${0.03 + R() * 0.05})`;
      g.fillRect(R() * w, R() * h, 1 + R() * 6, 1 + R() * 2);
    }
    // the joint tape at the edges, half torn away
    g.fillStyle = 'rgba(236,232,220,0.9)';
    for (const x of [6, w - 18]) g.fillRect(x, 0, 12, h * (0.4 + R() * 0.6));
    // screw heads, a pencil line, a dirty hand mark near the edge
    g.fillStyle = 'rgba(80,80,80,0.5)';
    for (let i = 0; i < 10; i++) {
      g.beginPath();
      g.arc(w * (R() < 0.5 ? 0.08 : 0.92), (i + 0.5) * (h / 10), 2.2, 0, Math.PI * 2);
      g.fill();
    }
    g.strokeStyle = 'rgba(70,70,70,0.35)';
    g.beginPath();
    g.moveTo(w * 0.2, h * 0.3);
    g.lineTo(w * 0.75, h * 0.31);
    g.stroke();
    g.fillStyle = 'rgba(60,52,40,0.18)';
    g.beginPath();
    g.ellipse(w * 0.86, h * 0.52, 14, 26, 0.2, 0, Math.PI * 2);
    g.fill();
  });
}

/** the zone's props: called from Props.build() */
export function buildCopyProps(P) {
  const lv = P.level, mats = P.mats;
  const R = rng(1996);

  // --- the grille at the duct's mouth -----------------------------------------
  const gf = lv.feature('grille');
  if (gf) {
    const g = new THREE.Group();
    let model = null;
    if (P.models.vent_grille) {
      // (the model lies flat: stand it up in the mouth, its face to the room)
      model = P.make('vent_grille');
      model.rotation.x = Math.PI / 2;
      model.position.set(0, 0.3, 0);
      model.scale.set(1.15, 1, 1.3);
      g.add(model);
    } else {
      const m = mats.dynamic(null, { rough: 0.5 });
      m.uniforms.uColor.value.setRGB(0.5, 0.51, 0.5);
      const frame = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.6, 0.025), m);
      frame.position.set(0, 0.3, 0);
      g.add(frame);
      const slat = new THREE.BoxGeometry(0.66, 0.02, 0.04);
      const sm = mats.dynamic(null, { rough: 0.6 });
      sm.uniforms.uColor.value.setRGB(0.36, 0.37, 0.37);
      frame.visible = false;
      for (let i = 0; i < 9; i++) {
        const s = new THREE.Mesh(slat, sm);
        s.position.set(0, 0.05 + i * 0.062, 0);
        s.rotation.x = 0.6;
        g.add(s);
      }
      for (const x of [-0.34, 0.34]) {
        const side = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.6, 0.04), sm);
        side.position.set(x, 0.3, 0);
        g.add(side);
      }
    }
    // the group's local +z faces the room (the feature's normal); it tips
    // over about its bottom edge (local x, after the yaw)
    g.rotation.order = 'YXZ';
    const it = P.add(g, gf.pos[0] - 0.02, gf.pos[1], 0, faceYaw(gf.normal[0], gf.normal[1]));
    P.grille = { g, f: gf, it, t: -1 };
    P.interactables.push({ id: 'grille', grille: true, x: gf.pos[0] - 0.35, z: gf.pos[1], y: 0.3, r: 1.3, prompt: 'push' });
  }

  // --- the loose sheet in the wall, the TV's light at its edges ---------------------
  const pf = lv.feature('panel');
  if (pf) {
    const w = pf.z[1] - pf.z[0];
    const m = mats.dynamic(null, { rough: 0.9 });
    m.uniforms.uMap.value = drywallTexture(41);
    m.uniforms.uHasMap.value = 1;
    m.uniforms.uColor.value.setRGB(1, 1, 1);
    const sheet = new THREE.Mesh(new THREE.BoxGeometry(w - 0.02, pf.h - 0.01, 0.0125), m);
    // hinge it at its bottom edge on the far side, so it can fall away
    sheet.position.set(0, (pf.h - 0.01) / 2, 0.006);
    const pivot = new THREE.Group();
    pivot.add(sheet);
    // a corner pulled out towards you
    sheet.rotation.set(0.0, 0.0, 0.0);
    const g = new THREE.Group();
    g.add(pivot);
    // light strips at the edges (on the sign room side)
    const emit = new THREE.Color(0, 0, 0);
    const cm = mats.dynamic(null, { emissive: emit });
    cm.uniforms.uColor.value.setRGB(0, 0, 0);
    const strips = new THREE.Group();
    const mk = (sw, sh, x, y) => {
      const s = new THREE.Mesh(new THREE.PlaneGeometry(sw, sh), cm);
      s.position.set(x, y, -0.02);
      s.rotation.y = Math.PI;
      strips.add(s);
    };
    mk(0.012, pf.h - 0.1, -w / 2 + 0.006, pf.h / 2);
    mk(0.012, pf.h * 0.6, w / 2 - 0.006, pf.h * 0.35);
    mk(w * 0.7, 0.01, 0.0, pf.h - 0.006);
    g.add(strips);
    // the group's +z points into the store copy (away from you)
    const [nx, nz] = pf.normal;
    P.add(g, pf.x + nx * 0.07, pf.pos[1], 0, faceYaw(-nx, -nz));
    P.panel = { g, pivot, sheet, f: pf, emit, strips, t: -1 };
    P.interactables.push({ id: 'panel', panel: true, x: pf.x + nx * 0.35, z: pf.pos[1], y: 1.2, r: 1.5, prompt: 'push' });
  }

  // --- the TV on its cart: the store's advert ---------------------------------------
  const tf = lv.feature('tv');
  if (tf) {
    const tv = P.make('tv', [0.6, 1.3, 0.46, 0x333333]);
    P.advert = new Advert();
    const emit = new THREE.Color(1, 1, 1);
    let screenMat = null;
    tv.traverse((o) => {
      if (o.isMesh && o.material && /screen/.test(o.material.name || '')) {
        screenMat = mats.dynamic(null, { rough: 0.1, emissive: emit });
        screenMat.uniforms.uColor.value.setRGB(0.02, 0.02, 0.02);
        screenMat.uniforms.uEmMap.value = P.advert.tex;
        screenMat.uniforms.uHasEmMap.value = 1;
        o.material = screenMat;
      }
    });
    // (the model faces -Y in Blender = +Z here; the feature yaw is the facing)
    P.add(tv, tf.pos[0], tf.pos[1], 0, tf.yaw + Math.PI);
    const L = (lv.layout.lights || []).find((l) => l.kind === 'tv' && l.circuit === 'tv');
    const f = L && lv.lights.fixtures[L.id];
    P.tvCopy = { obj: tv, x: tf.pos[0], z: tf.pos[1], emit, f, on: 1 };
  }

  // --- Marta's radio, her last note beside it ---------------------------------------
  const rf = lv.feature('radio');
  if (rf) {
    const radio = P.make('radio_portable', [0.3, 0.18, 0.1, 0x9a9a9a]);
    const dial = new THREE.Color(0, 0, 0);
    radio.traverse((o) => {
      if (o.isMesh && o.material && /radio_dial/.test(o.material.name || '')) {
        const m = mats.dynamic(null, { emissive: dial });
        m.uniforms.uColor.value.setRGB(0.5, 0.42, 0.3);
        o.material = m;
      }
    });
    P.add(radio, rf.pos[0], rf.pos[1], rf.y ?? 0.78, rf.yaw ?? 0);
    P.radio = { obj: radio, x: rf.pos[0], z: rf.pos[1], y: (rf.y ?? 0.78) + 0.12, dial, on: 1 };
    P.interactables.push({ id: 'radio', radio: true, x: rf.pos[0], z: rf.pos[1], y: (rf.y ?? 0.78) + 0.1, r: 1.6, prompt: 'listen' });
    if (rf.note) {
      const nx = rf.pos[0] + 0.32, nz = rf.pos[1] + 0.18;
      const sheet = P.addNote(rf.note, nx, nz, (rf.y ?? 0.78) + 0.004, (rf.yaw ?? 0) + 0.3);
      P.interactables.push({ id: rf.note, note: rf.note, x: nx, z: nz, y: (rf.y ?? 0.78), r: 1.6, prompt: 'read', sheet });
    }
  }

  // --- the storefront doors' glass (brick right behind it) ---------------------------
  addGlass(P, lv, { seed: 61, opacity: 0.18, color: [0.5, 0.52, 0.55] });

  // --- the wall phone by the fire door --------------------------------------------
  const wp = lv.feature('wall_phone');
  if (wp) {
    P.wallPhone = { x: wp.pos[0], y: wp.pos[1], z: wp.pos[2] };
    P.interactables.push({ id: 'wall_phone', x: wp.pos[0], z: wp.pos[2], y: wp.pos[1], r: 1.5, prompt: 'answer' });
  }

  // --- the room at the end: its TV shows whatever the game gives it ------------------
  const ef = lv.feature('epilogue');
  if (ef) {
    const it = P.items.find((x) => x.zoneProp && x.zoneProp.model === 'tv_stand');
    const emit = new THREE.Color(0, 0, 0);
    let screen = null;
    if (it) it.obj.traverse((o) => {
      if (o.isMesh && o.material && /screen/.test(o.material.name || '')) screen = o;
    });
    if (screen) {
      const m = mats.dynamic(null, { rough: 0.08, emissive: emit });
      m.uniforms.uColor.value.setRGB(0.02, 0.02, 0.02);
      screen.material = m;
    }
    const L = (lv.layout.lights || []).find((l) => l.kind === 'tv' && l.circuit === 'ep_tv');
    const f = L && lv.lights.fixtures[L.id];
    P.endTv = {
      f: ef, screen, emit, fixture: f,
      show(tex, k = 1) {
        if (!screen) return;
        screen.material.uniforms.uEmMap.value = tex;
        screen.material.uniforms.uHasEmMap.value = tex ? 1 : 0;
        emit.setRGB(1.4 * k, 1.45 * k, 1.5 * k);
      },
    };
  }

  // the advert's words (Props.writeNotes, strings[lang].advert)
  P.writeAdvert = (L) => P.advert && P.advert.setText(L);

  P.zoneUpdate = (dt, t) => copyUpdate(P, dt, t);
}

/** per frame: the grille and the sheet falling, the advert, the radio's dial */
function copyUpdate(P, dt, t) {
  const gr = P.grille;
  if (gr && gr.t >= 0 && gr.t < 1.5) {
    // pushed: it tips over outwards and lands flat on the carpet
    gr.t += dt;
    const k = Math.min(1, gr.t / 0.55);
    // (about its bottom edge, the top towards the room; a little bounce)
    const a = k * k * (Math.PI / 2);
    gr.g.rotation.x = a - (k >= 1 ? Math.max(0, Math.sin((gr.t - 0.55) * 18) * 0.06 * Math.exp(-(gr.t - 0.55) * 8)) : 0);
    gr.g.position.y = Math.sin(a) * 0.015;
  }
  const pn = P.panel;
  if (pn) {
    if (pn.t >= 0 && pn.t < 2) {
      // pushed: the sheet falls away into the dark, flat on its face
      pn.t += dt;
      const k = Math.min(1, pn.t / 0.9);
      pn.pivot.rotation.x = (k * k) * (Math.PI / 2 - 0.02);
    }
    // the TV's light at its edges while it stands
    const tv = P.tvCopy;
    const b = tv && tv.on > 0 && P.advert ? P.advert.light * (0.7 + 0.3 * Math.sin(t * 13.0) * Math.sin(t * 3.1)) : 0;
    const s = pn.t < 0 ? 1 : Math.max(0, 1 - pn.t * 3);
    pn.emit.setRGB(0.55 * b * s, 0.65 * b * s, 1.0 * b * s);
  }
  if (P.advert && P.tvCopy && P.tvCopy.on > 0) {
    P.advert.update(dt);
    const k = P.tvCopy.on * (0.85 + P.advert.light * 0.4);
    P.tvCopy.emit.setRGB(1.3 * k, 1.35 * k, 1.45 * k);
  } else if (P.tvCopy) P.tvCopy.emit.setRGB(0, 0, 0);
  if (P.radio) {
    const on = P.radio.on;
    P.radio.dial.setRGB(0.9 * on, 0.55 * on, 0.18 * on);
  }
}
