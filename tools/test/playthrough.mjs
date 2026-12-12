// Logic-only playthrough bot for Chapter 1 (no rendering: ?norender).
//   node tools/test/playthrough.mjs [--lazy] [--seed N]
// Drives the player through every beat (camp note, rope, cut note, blackout,
// voice, footsteps, chase, escape gap, exit door) with nav paths and prints a
// timeline. --lazy walks instead of running during the chase (tests the
// gentle fallback and capture/rewind loop).
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { chromium } = require('/opt/node22/lib/node_modules/playwright');

const lazy = process.argv.includes('--lazy');
const fromChase = process.argv.includes('--from-chase');
const trace = process.argv.includes('--trace');
const base = process.env.URL || 'http://127.0.0.1:5173/';
// AUDIO=1: with sound on (the audio code only runs then), started without a click
const audio = !!process.env.AUDIO;
const browser = await chromium.launch({
  args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', ...(audio ? ['--autoplay-policy=no-user-gesture-required'] : [])],
});
const page = await browser.newPage({ viewport: { width: 640, height: 480 } });
page.on('pageerror', (e) => console.log('[pageerror]', e.message));
page.on('console', (m) => {
  if (m.type() === 'error') console.log('[console.error]', m.text().slice(0, 300));
});
await page.goto(base + '?manual&norender' + (audio ? '' : '&noaudio') + (process.env.Q ? '&' + process.env.Q : ''));
await page.waitForFunction(() => window.__game && window.__game.state === 'title', null, { timeout: 180000 });
// headless pointer lock is granted and dropped at random, which pauses the game
await page.evaluate(() => {
  window.__game.input.requestLock = () => {};
  window.__game.startGame();
});
await page.waitForFunction(() => window.__game.state === 'play', null, { timeout: 120000 });

await page.evaluate(([lazy, fromChase, trace]) => {
  const g = window.__game;
  let L = g.level, S = L.size;
  const wd = (a, b) => {
    let d = b - a;
    if (Number.isFinite(S)) d -= Math.round(d / S) * S;
    return d;
  };
  const keys = new Set(), hits = new Set();
  g.input.down = (k) => keys.has(k);
  g.input.hit = (k) => hits.has(k);
  g.input.consumeLook = () => [0, 0];
  g.input.requestLock = () => {};
  const it = (id) => g.props.interactables.find((i) => i.id === id);
  const F = (t) => L.feature(t);
  const goals = [];
  const buildGoals = () => {
    goals.length = 0;
    L = g.level;
    S = L.size;
    if (g.level.id === 'a2') {
      // A2: down to the door, the vestibule, the rooms to the writing room;
      // stay there until it comes in, then over the edge of the hole
      const bd = it('door_stair_bottom');
      const st = F('stair');
      goals.push({ name: 'a2_stair_bottom', x: st.bottom[0], z: st.bottom[1], reach: 0.6 });
      goals.push({ name: 'a2_door', x: bd.x + 0.3, z: bd.z, interact: 'door_stair_bottom', reach: 0.7 });
      const vc = L.layout.features.find((f) => f.type === 'checkpoint' && f.id === 'vestibule');
      goals.push({ name: 'vestibule', x: vc.pos[0], z: vc.pos[1], reach: 0.8 });
      const wr = F('writing_room');
      goals.push({ name: 'wr_entrance', x: wr.entrance[0], z: wr.entrance[1], reach: 1.0 });
      const hole = F('floor_hole');
      goals.push({ name: 'wr_inside', x: hole.pos[0] + 2.6, z: hole.pos[1] + 1.2, reach: 0.8, until: 'charge' });
      goals.push({ name: 'hole', x: hole.pos[0], z: hole.pos[1], reach: 0.25, run: true });
      return;
    }
    const gallery = g.level.id === 'gallery';
    const store = g.level.id === 'store';
    const lobby = g.level.id === 'lobby' || gallery || store || ['house', 'pits', 'copy'].includes(g.level.id);
    if (store) {
      // the prologue: through the staff door, the note in the office, down to
      // the stockroom, back into the seam (the zone then becomes Level 0)
      const sd = it('door_staff');
      goals.push({ name: 'staff_door', x: sd.x, z: sd.z - 0.2, interact: 'door_staff', reach: 0.6 });
      const sn = it('store_note');
      goals.push({ name: 'store_note', x: sn.x - 0.6, z: sn.z - 0.5, interact: 'store_note', reach: 0.9 });
      const st = F('stair');
      goals.push({ name: 'stair_top', x: st.top[0], z: st.top[1] + 0.3, reach: 0.5 });
      goals.push({ name: 'stair_bottom', x: st.bottom[0], z: st.bottom[1], reach: 0.5 });
      const sm = F('seam');
      goals.push({ name: 'seam_near', x: sm.pos[0] + sm.normal[0] * 1.2, z: sm.pos[1] + sm.normal[1] * 1.2, reach: 0.4 });
      goals.push({ name: 'seam', x: sm.pos[0] + sm.normal[0] * 0.3, z: sm.pos[1] + sm.normal[1] * 0.3, reach: 0.2, exit: true });
    } else if (gallery) {
      // under the writing room: the switch, the tape, up the stair, her notes
      // and battery, the FIRE EXIT, up the fire stair, through the top door,
      // the yellow rooms (the chair, the hunt), the split at the far end
      const sw = it('switch_rec');
      goals.push({ name: 'switch', x: sw.x, z: sw.z, interact: 'switch_rec', reach: 0.6 });
      const rec = it('recorder');
      goals.push({ name: 'recorder', x: rec.x + 0.7, z: rec.z, interact: 'recorder', reach: 0.6 });
      const st = L.layout.features.find((f) => f.type === 'stair' && f.id === 'cellar');
      goals.push({ name: 'stair_foot', x: st.bottom[0], z: st.bottom[1], reach: 0.5 });
      goals.push({ name: 'stair_top', x: st.top[0] + 0.4, z: st.top[1], reach: 0.6 });
      const ln = it('marta_log');
      goals.push({ name: 'log', x: ln.x + 0.7, z: ln.z, interact: 'marta_log', reach: 0.9 });
      const bt = it('battery');
      goals.push({ name: 'battery', x: bt.x + 0.5, z: bt.z - 0.5, interact: 'battery', reach: 0.9 });
      const ge = it('door_gexit');
      goals.push({ name: 'fire_exit', x: ge.x, z: ge.z - 0.2, interact: 'door_gexit', reach: 0.6 });
      const fs = L.layout.features.find((f) => f.type === 'stair' && f.id === 'fire_up');
      goals.push({ name: 'fire_stair_foot', x: fs.bottom[0], z: fs.bottom[1] + 0.8, reach: 0.6 });
      goals.push({ name: 'fire_stair_top', x: fs.top[0] - 0.3, z: fs.top[1], reach: 0.6 });
      const gt = it('door_gtop');
      goals.push({ name: 'top_door', x: gt.x - 0.2, z: gt.z, interact: 'door_gtop', reach: 0.6 });
      const route = F('yellow_route').points;
      for (let i = 0; i < route.length; i++) goals.push({ name: 'y' + i, x: route[i][0], z: route[i][1], reach: 1.0 });
      const gp = F('gap');
      goals.push({ name: 'split_out', x: gp.pos[0] + 0.9, z: gp.pos[1], reach: 0.4 });
      goals.push({ name: 'split_in', x: gp.pos[0] - 0.6, z: gp.pos[1], reach: 0.3, exit: true });
    } else if (g.level.id === 'house') {
      // the house: through the furnished rooms (the TV comes on behind you),
      // the keyhole, the household, up the split level, along the upper hall
      // into the nest, her pack; out again (the clock strikes, it wakes); run
      // back to the hole; up out of the pool; the passage
      const route = F('house_route').points;
      for (let i = 0; i < route.length; i++) goals.push({ name: 'f' + (i + 1), x: route[i][0], z: route[i][1], reach: 1.0 });
      const kh = it('keyhole');
      goals.push({ name: 'keyhole', x: kh.x, z: kh.z - 0.35, interact: 'keyhole', reach: 0.5 });
      goals.push({ name: 'front_hall', x: 33.0, z: 18.0, reach: 0.8 });
      const sp = L.layout.features.find((f) => f.type === 'stair' && f.id === 'split');
      goals.push({ name: 'steps_foot', x: sp.bottom[0], z: sp.bottom[1], reach: 0.5 });
      goals.push({ name: 'steps_top', x: sp.top[0], z: sp.top[1], reach: 0.5 });
      goals.push({ name: 'upper_door', x: 48.7, z: 8.4, reach: 0.6 });
      goals.push({ name: 'upper_turn', x: 54.0, z: 8.6, reach: 0.6 });
      goals.push({ name: 'nest_door', x: 54.0, z: 14.9, reach: 0.5 });
      const pk = it('marta_pack');
      goals.push({ name: 'pack', x: pk.x + 0.6, z: pk.z - 0.6, interact: 'marta_pack', reach: 0.8 });
      goals.push({ name: 'nest_out', x: 54.0, z: 12.6, reach: 0.6, until: 'awake' });
      goals.push({ name: 'flee_turn', x: 54.0, z: 8.6, reach: 0.8, run: true });
      goals.push({ name: 'flee_door', x: 48.7, z: 8.4, reach: 0.7, run: true });
      goals.push({ name: 'flee_top', x: sp.top[0], z: sp.top[1], reach: 0.6, run: true });
      goals.push({ name: 'flee_foot', x: sp.bottom[0], z: sp.bottom[1], reach: 0.6, run: true });
      goals.push({ name: 'flee_hall', x: 33.0, z: 18.0, reach: 0.9, run: true });
      const hole = F('floor_hole');
      goals.push({ name: 'hole', x: (hole.rect[0] + hole.rect[2]) / 2, z: (hole.rect[1] + hole.rect[3]) / 2, reach: 0.25, run: true, until: 'poolFell' });
      const lad = L.layout.features.filter((f) => f.type === 'pool_ladder');
      goals.push({ name: 'pool_ladder', x: lad[0].top[0], z: lad[0].top[1], reach: 0.5, run: true });
      const el = F('exit_ladder');
      goals.push({ name: 'alcove', x: el.rect[0] + 0.3, z: (el.rect[1] + el.rect[3]) / 2, reach: 0.4, run: true, until: 'poolOut' });
      const pe = F('passage_end');
      goals.push({ name: 'passage_end', x: pe.rect[0] + 0.6, z: pe.pos[1], reach: 0.4 });
    } else if (g.level.id === 'pits') {
      // A4: out of the vestibule into the dark hall (her glove and a battery;
      // something stands between the pillars), under the boards, the plank
      // walkway (the board over pit 9 gives), down the chute; the suitcase on
      // her rope, the phones one after another to her map; across the street
      // to the voice at the open door; back to the rope, which pulls you up;
      // the green door, the room that went wrong, the vent
      goals.push({ name: 'hall_in', x: 8.6, z: 6.6, reach: 0.8 });
      const bt = it('battery');
      if (bt) goals.push({ name: 'battery', x: bt.x + 0.4, z: bt.z + 0.7, interact: 'battery', reach: 0.9 });
      goals.push({ name: 'sighting', x: 31.2, z: 16.8, reach: 1.0 });
      goals.push({ name: 'boards_hall', x: 39.6, z: 19.2, reach: 0.5 });
      goals.push({ name: 'boards_through', x: 41.8, z: 19.2, reach: 0.5 });
      const pl = F('planks').list;
      for (const k of pl) {
        const cx = (k.rect[0] + k.rect[2]) / 2, cz = (k.rect[1] + k.rect[3]) / 2;
        goals.push({ name: 'plank' + k.n, x: cx, z: cz, reach: 0.35, until: k.snap ? 'chute' : undefined });
        if (k.snap) break;
      }
      const sc = it('suitcase');
      goals.push({ name: 'suitcase', x: sc.x - 0.7, z: sc.z, interact: 'suitcase', reach: 0.9 });
      goals.push({ name: 'closet_door', x: 25.4, z: 42.5, reach: 0.7 });
      for (const ph of F('phones').list) goals.push({ name: 'phone' + ph.n, x: ph.pos[0], z: ph.pos[2] - 1.4, reach: 1.6 });
      const wb = it('whiteboard');
      goals.push({ name: 'whiteboard', x: wb.x + 1.0, z: wb.z, interact: 'whiteboard', reach: 1.4 });
      const ex = F('exit_doors');
      const exm = (ex.x[0] + ex.x[1]) / 2;
      goals.push({ name: 'window', x: exm, z: ex.z - 1.6, reach: 0.8, until: 'lure' });
      goals.push({ name: 'doors_out', x: exm, z: ex.z + 1.2, reach: 0.7 });
      const lf = F('lure');
      goals.push({ name: 'porch', x: lf.pos[0], z: lf.trigger[1] - 0.8, reach: 0.5 });
      goals.push({ name: 'door', x: lf.pos[0], z: lf.trigger[1] + 0.5, reach: 0.3, until: 'lured' });
      goals.push({ name: 'flee_street', x: exm, z: ex.z + 1.2, reach: 0.8, run: true });
      goals.push({ name: 'flee_doors', x: exm, z: ex.z - 1.2, reach: 0.8, run: true });
      goals.push({ name: 'flee_closet', x: 25.4, z: 42.5, reach: 0.8, run: true });
      const cr = it('chute_rope');
      goals.push({ name: 'rope', x: cr.x - 0.6, z: cr.z, interact: 'chute_rope', reach: 0.9, run: true, until: 'hauled' });
      const gd = it('green_door');
      goals.push({ name: 'green_door', x: gd.x - 0.5, z: gd.z, interact: 'green_door', reach: 0.9 });
      goals.push({ name: 'warped_in', x: 61.6, z: 19.2, reach: 0.6 });
      const vt = it('vent');
      goals.push({ name: 'vent', x: vt.x - 0.6, z: vt.z, interact: 'vent', reach: 0.9 });
    } else if (g.level.id === 'copy') {
      // A5: along the duct on hands and knees, the grille out, down the sign
      // room's aisle, the loose sheet in, to the radio (her voice; the other
      // one; the lights go), her note, wait for it, round the shelving to the
      // crack by the staff door, the phone, the fire door, down the stairs
      goals.push({ name: 'duct1', x: 6.95, z: 4.2, reach: 0.3 });
      goals.push({ name: 'duct2', x: 6.95, z: 9.25, reach: 0.3 });
      goals.push({ name: 'duct3', x: 11.3, z: 9.25, reach: 0.3 });
      goals.push({ name: 'grille', x: 11.5, z: 9.25, interact: 'grille', reach: 0.6 });
      const pn = F('panel');
      goals.push({ name: 'signs_in', x: 13.0, z: pn.pos[1], reach: 0.5 });
      goals.push({ name: 'aisle_end', x: pn.x - 1.0, z: pn.pos[1], reach: 0.5 });
      goals.push({ name: 'panel', x: pn.x - 0.8, z: pn.pos[1], interact: 'panel', reach: 0.6 });
      goals.push({ name: 'store_in', x: pn.x + 1.4, z: pn.pos[1], reach: 0.6 });
      const rd = it('radio');
      goals.push({ name: 'radio', x: rd.x - 1.3, z: rd.z - 0.4, reach: 0.8, until: 'radio' });
      goals.push({ name: 'last_note', x: rd.x - 1.0, z: rd.z, interact: 'marta_last', reach: 0.9 });
      goals.push({ name: 'wait_it', x: rd.x - 1.0, z: rd.z, reach: 1.5, until: 'hunted' });
      const ck = F('crack');
      goals.push({ name: 'crack_near', x: ck.pos[0], z: ck.pos[1] - 1.0, reach: 0.5, run: true });
      goals.push({ name: 'crack', x: ck.pos[0], z: ck.pos[1] + 0.9, reach: 0.4, run: true, until: 'crack' });
      const ph = it('wall_phone');
      goals.push({ name: 'phone', x: ph.x, z: ph.z - 0.8, interact: 'wall_phone', reach: 0.7 });
      const fd = it('door_exit_copy');
      goals.push({ name: 'fire_door', x: fd.x - 0.3, z: fd.z, interact: 'door_exit_copy', reach: 0.6 });
      const st = F('stair');
      goals.push({ name: 'stair_top', x: st.top[0], z: st.top[1], reach: 0.5 });
      goals.push({ name: 'stair_mid', x: (st.rect[0] + st.rect[2]) / 2, z: st.rect[3] - 1.6, reach: 0.8 });
      goals.push({ name: 'stair_bottom', x: st.bottom[0], z: st.bottom[1], reach: 0.5, until: 'end' });
    } else if (lobby) {
      // the rebuilt Level 0: camp -> the line -> the cut -> the cord to the TV
      // -> Dan's way through the dark rooms -> the crack -> the door
      const camp = it('camp_note');
      goals.push({ name: 'camp_note', x: camp.x, z: camp.z, interact: 'camp_note', reach: 0.9 });
      const rope = F('rope').points;
      for (let i = 2; i < rope.length; i += 3) goals.push({ name: 'rope' + i, x: rope[i][0], z: rope[i][1], reach: 1.3 });
      const cut = F('rope_cut').pos;
      goals.push({ name: 'rope_cut', x: cut[0], z: cut[1], reach: 1.0 });
      const cn = it('cut_note');
      goals.push({ name: 'cut_note', x: cn.x, z: cn.z, interact: 'cut_note', reach: 0.9 });
      const cord = F('cord').points;
      for (let i = 2; i < cord.length - 1; i += 2) goals.push({ name: 'cord' + i, x: cord[i][0], z: cord[i][1], reach: 1.3 });
      const tv = g.props.tv;
      goals.push({ name: 'tv', x: tv.x + Math.sin(tv.yaw) * 1.8, z: tv.z + Math.cos(tv.yaw) * 1.8, watch: true, reach: 0.6 });
      const fn = it('fridge_note');
      goals.push({ name: 'fridge_note', x: fn.x, z: fn.z, interact: 'fridge_note', reach: 0.9 });
      const dp = F('dan_path').points;
      for (let i = 1; i < dp.length; i += 1) goals.push({ name: 'dan' + i, x: dp[i][0], z: dp[i][1], reach: 1.2 });
      const ck = F('crack');
      goals.push({ name: 'crack_out', x: ck.pos[0], z: ck.pos[1] - 0.9, reach: 0.45, run: !lazy });
      goals.push({ name: 'crack_in', x: ck.pos[0], z: ck.pos[1] + 1.0, reach: 0.45, run: !lazy });
      const pd = it('door_pocket');
      goals.push({ name: 'pocket_door', x: pd.x + 0.5, z: pd.z, interact: 'door_pocket', reach: 0.7 });
      const st = g.level.feature('stair');
      goals.push({ name: 'stair_top', x: st.top[0], z: st.top[1], reach: 0.5 });
      goals.push({ name: 'stair_bottom', x: st.bottom[0] + 0.4, z: st.bottom[1], reach: 0.5 });
      const bd = it('door_stair_bottom');
      goals.push({ name: 'bottom_door', x: bd.x + 0.3, z: bd.z, interact: 'door_stair_bottom', reach: 0.7, exit: true });
    }
    const camp = lobby ? null : it('camp_note');
    if (!lobby) {
    goals.push({ name: 'camp_note', x: camp.x, z: camp.z, interact: 'camp_note', reach: 0.9 });
    const rope = F('rope').points;
    for (let i = 3; i < rope.length; i += 4) goals.push({ name: 'rope' + i, x: rope[i][0], z: rope[i][1], reach: 1.2 });
    const cut = F('rope_cut').pos;
    goals.push({ name: 'rope_cut', x: cut[0], z: cut[1], reach: 1.0 });
    const cn = it('cut_note');
    if (cn) goals.push({ name: 'cut_note', x: cn.x, z: cn.z, interact: 'cut_note', reach: 0.9 });
    for (const t of ['event_blackout', 'event_voice', 'event_footsteps', 'event_chase']) {
      const f = F(t);
      goals.push({ name: t, x: f.pos[0], z: f.pos[1], reach: 0.8 });
    }
    const gap = F('escape_gap');
    const hc = L.layout.hc * L.layout.px;
    goals.push({ name: 'gap_before', x: (gap.before[0] + 0.5) * hc, z: (gap.before[1] + 0.5) * hc, reach: 0.5, run: !lazy });
    goals.push({ name: 'gap_after', x: (gap.after[0] + 0.5) * hc, z: (gap.after[1] + 0.5) * hc, reach: 0.5, run: !lazy });
    const door = it('exit_door');
    goals.push({ name: 'exit_door', x: door.x, z: door.z, interact: 'exit_door', reach: 0.7, run: !lazy, exit: true });
    }
  };
  buildGoals();

  const wrapChapter = () => {
    const ch = g.chapter;
    if (ch.__bot) return;
    ch.__bot = true;
    const origInteract = ch.interact.bind(ch);
    ch.interact = (item) => {
      bot.lastInteract = item.id;
      return origInteract(item);
    };
  };
  const bot = {
    gi: 0,
    t: 0,
    path: null,
    pathT: 0,
    log: [],
    flags: '',
    estate: 'hidden',
    minDist: 1e9,
    chaseStart: null,
    stuckT: 0,
    lastPos: [0, 0],
    aimT: 0,
    done: false,
    captures: 0,
  };
  window.__bot = bot;
  bot.level = g.level;
  wrapChapter();
  const say = (s) => bot.log.push(`${bot.t.toFixed(1).padStart(6)}s  ${s}`);
  bot.tick = (dt) => {
    const p = g.player;
    keys.clear();
    hits.clear();
    bot.t += dt;
    // the tape moved on to another zone: that zone's route
    if (g.level !== bot.level) {
      bot.level = g.level;
      buildGoals();
      bot.gi = 0;
      bot.path = null;
      bot.lastInteract = null;
      say('ZONE ' + g.level.id + ' (' + goals.length + ' goals)');
    }
    wrapChapter();
    // observe
    const fl = Object.keys(g.chapter.flags).filter((k) => g.chapter.flags[k]).sort().join(',');
    if (fl !== bot.flags) {
      say('flags: ' + fl);
      bot.flags = fl;
    }
    const e = g.entity;
    if (e.state !== bot.estate) {
      say(`entity ${bot.estate} -> ${e.state} (dist ${e.distToPlayer?.toFixed(1)})`);
      bot.estate = e.state;
    }
    if (g.chapter.captures !== bot.captures) {
      bot.captures = g.chapter.captures;
      say('CAPTURED #' + bot.captures);
      bot.path = null;
    }
    if (e.state === 'chase' || e.state === 'scream') bot.minDist = Math.min(bot.minDist, e.distToPlayer);
    if (bot.trace && g.chapter.chase && (bot.traceT = (bot.traceT || 0) + dt) > 0.5) {
      bot.traceT = 0;
      say(`  trace d ${e.distToPlayer?.toFixed(1)} e.v ${e.speed.toFixed(2)} p.v ${p.speed.toFixed(2)} stam ${p.stamina.toFixed(2)} sq ${p.squeeze.toFixed(2)} run ${p.running} pathCost ${e.pathCost?.toFixed(1)}`);
    }
    if (g.modal) {
      say('note open: ' + g.modal.id);
      g.closeNote();
      return;
    }
    if (g.reader && g.reader.active) {
      // a note in the hands: read it for a moment, then E puts it down
      if (!bot.readT) say('note held: ' + (g.reading ? g.reading.id : '?'));
      bot.readT = (bot.readT || 0) + dt;
      if (bot.readT > 1.6 && g.reader.state === 'hold') hits.add('KeyE');
      return;
    }
    if (bot.readT) say('note put down');
    bot.readT = 0;
    if (g.state !== 'play') return;
    if (g.chapter.seq) return; // scripted sequence running
    // after a capture we are back at a checkpoint: re-target the nearest unmet goal
    if (bot.reseek) {
      bot.reseek = false;
    }
    const goal = goals[bot.gi];
    if (!goal) return;
    // what this goal waits for already happened on the way (fell in before
    // the middle of the hole, it woke before you were out of the room)
    if (goal.until && goal.skip !== false && g.chapter.flags[goal.until]) {
      say('passed ' + goal.name + ' (' + goal.until + ')');
      bot.gi++;
      bot.path = null;
      bot.untilSaid = false;
      return;
    }
    // like a person: the camera light on in the dark, off again in the light
    const lit = g.level.lights.sample(p.x, p.z);
    if ((lit < 0.18 && !p.lampOn) || (lit > 0.5 && p.lampOn)) hits.add('KeyF');
    const dx = wd(p.x, goal.x), dz = wd(p.z, goal.z);
    const d = Math.hypot(dx, dz);
    if (goal.watch && d < 1.0) {
      // stand and watch the TV until the tape has been seen
      const tv = g.props.tv;
      const ix = wd(p.x, tv.x), iz = wd(p.z, tv.z);
      p.yaw = Math.atan2(-ix, -iz);
      p.pitch = -0.15;
      if (!bot.watchSaid) {
        bot.watchSaid = true;
        say('watching the TV');
      }
      if (g.chapter.flags.tapeSeen) {
        say('tape seen');
        bot.gi++;
      }
      return;
    }
    if (goal.interact) {
      // close enough once the game would actually offer it (what the player
      // sees as the E prompt); keep walking in until then
      const item = it(goal.interact);
      let offered = false;
      if (d < 1.1) {
        const fwd = new g.camera.position.constructor(0, 0, -1).applyQuaternion(g.camera.quaternion);
        const pk = g.props.pick(g.camera.position, fwd, p.x, p.z);
        offered = !!pk && pk.id === goal.interact;
      }
      if (d < 1.1 && (offered || d < 0.3 || bot.aimT > 0)) {
        // aim at it and press E
        const ix = wd(p.x, item.x), iz = wd(p.z, item.z);
        p.yaw = Math.atan2(-ix, -iz);
        const camY = g.camera.position.y;
        p.pitch = Math.atan2(item.y - camY, Math.hypot(ix, iz));
        bot.aimT += dt;
        // done with it already (a note goes back down where it was)
        const done = !goal.exit && bot.lastInteract === goal.interact;
        if (bot.aimT > 0.4 && !done) {
          hits.add('KeyE');
          if (bot.aimT > 0.45) {
            bot.aimT = 0;
            bot.tries = (bot.tries || 0) + 1;
          }
        }
        if (goal.exit && g.chapter.seq && g.chapter.seq.name === 'exit') {
          say('exit door opened');
          bot.gi++;
        } else if (!goal.exit && bot.lastInteract === goal.interact) {
          say('interacted ' + goal.interact);
          bot.gi++;
          bot.tries = 0;
        } else if ((bot.tries || 0) > 12) {
          say('FAILED to interact with ' + goal.interact + ' (d ' + d.toFixed(2) + ')');
          bot.gi++;
          bot.tries = 0;
        }
        return;
      }
    } else if (d < goal.reach) {
      if (goal.until && !g.chapter.flags[goal.until]) {
        if (!bot.untilSaid) say('waiting at ' + goal.name + ' for ' + goal.until);
        bot.untilSaid = true;
        return;
      }
      bot.untilSaid = false;
      if (!goal.name.startsWith('rope')) say('reached ' + goal.name);
      bot.gi++;
      bot.path = null;
      return;
    }
    // path
    bot.pathT -= dt;
    if (!bot.path || bot.pathT <= 0 || bot.pathGoal !== bot.gi) {
      const r = L.nav.path(p.x, p.z, goal.x, goal.z, { player: true, partial: true, maxNodes: 9000 });
      bot.path = r && r.points ? r.points.slice() : null;
      if (bot.path) bot.path.push([p.x + dx, p.z + dz]);
      bot.pathT = 0.6;
      bot.pathGoal = bot.gi;
      if (!r || !r.found) say('no full path to ' + goal.name);
    }
    if (!bot.path) return;
    // drop reached points, steer to the first one at least 0.5 m away with LOS
    while (bot.path.length > 1) {
      const q = bot.path[0];
      if (Math.hypot(wd(p.x, q[0]), wd(p.z, q[1])) < 0.45) bot.path.shift();
      else break;
    }
    let tgt = bot.path[0];
    for (let k = Math.min(bot.path.length - 1, 4); k > 0; k--) {
      const q = bot.path[k];
      const ex = wd(p.x, q[0]), ez = wd(p.z, q[1]);
      const el = Math.hypot(ex, ez) || 1;
      const ox = (-ez / el) * 0.22, oz = (ex / el) * 0.22;
      // (what stops walking, not what stops the eye: shelves are low)
      if (
        L.grid.los(p.x, p.z, p.x + ex, p.z + ez, 'walk') &&
        L.grid.los(p.x + ox, p.z + oz, p.x + ex + ox, p.z + ez + oz, 'walk') &&
        L.grid.los(p.x - ox, p.z - oz, p.x + ex - ox, p.z + ez - oz, 'walk')
      ) {
        tgt = q;
        break;
      }
    }
    const tx = wd(p.x, tgt[0]), tz = wd(p.z, tgt[1]);
    p.yaw = Math.atan2(-tx, -tz);
    p.pitch = 0;
    keys.add('KeyW');
    const chasing = g.chapter.chase && (e.state === 'chase' || e.state === 'scream' || e.state === 'hunt');
    // (--lazy: walks whenever it is being chased, even where the route runs)
    if ((goal.run && !(lazy && chasing)) || (chasing && !lazy)) keys.add('ShiftLeft');
    // stuck detection
    const mv = Math.hypot(wd(bot.lastPos[0], p.x), wd(bot.lastPos[1], p.z));
    bot.lastPos = [p.x, p.z];
    if (mv < 0.2 * dt) {
      bot.stuckT += dt;
      if (bot.stuckT > 3) {
        say(`STUCK near ${p.x.toFixed(1)},${p.z.toFixed(1)} going to ${goal.name}`);
        bot.stuckT = 0;
        bot.path = null;
        [p.x, p.z] = L.grid.nearestFree(p.x + (Math.random() - 0.5) * 0.3, p.z + (Math.random() - 0.5) * 0.3, 0.2);
      }
    } else bot.stuckT = 0;
  };
  bot.run = (frames) => {
    for (let i = 0; i < frames; i++) {
      // the game runs far faster than real time here: wait for a zone that is
      // loading in the background instead of playing on past it
      if (g.world && g.world.next && !g.world.next.done && !g.world.next.error) return { loading: true, t: bot.t, gi: bot.gi, n: goals.length, done: bot.done, goal: goals[bot.gi]?.name };
      bot.tick(1 / 30);
      g.step(1, 1 / 30);
      if (g.chapter.captures >= (bot.maxCaptures || 1e9)) {
        if (!bot.done) say('STOP after ' + g.chapter.captures + ' captures');
        bot.done = true;
        break;
      }
      if (g.state === 'ending' || g.state === 'title') {
        if (!bot.done) say('STATE ' + g.state);
        bot.done = true;
        break;
      }
    }
    return { t: bot.t, gi: bot.gi, n: goals.length, done: bot.done, goal: goals[bot.gi]?.name };
  };
  bot.goals = goals;
  if (fromChase) {
    // skip the intro and jump to the chase checkpoint with every earlier beat done
    g.chapter.seq = null;
    g.player.frozen = g.player.lookLocked = false;
    g.rig.extraY = g.rig.extraRoll = g.rig.extraPitch = 0;
    Object.assign(g.chapter.flags, { campFound: 1, noteRead: 1, howl: 1, sighting: 1, cut: 1, blackout: 1, voice: 1, footsteps: 1 });
    g.chapter.setCheckpoint('chase');
    const ch = F('event_chase');
    g.player.spawn(ch.pos[0], ch.pos[1], 0);
    bot.gi = goals.findIndex((q) => q.name === 'event_chase');
  }
  bot.trace = trace;
  bot.maxCaptures = +(new URLSearchParams(location.search).get('maxcap') || 0) || (fromChase ? 4 : 12);
}, [lazy, fromChase, trace]);

const t0 = Date.now();
const LIMIT = +(process.env.WALL || 900) * 1000;
let res, printed = 0;
const flush = async () => {
  const lines = await page.evaluate((n) => window.__bot.log.slice(n), printed);
  printed += lines.length;
  if (lines.length) console.log(lines.join('\n'));
};
for (let k = 0; k < 4000; k++) {
  res = await page.evaluate(() => window.__bot.run(600));
  await flush();
  if (res.done || Date.now() - t0 > LIMIT) break;
  if (res.loading) await page.waitForTimeout(250);
}
await flush();
const out = await page.evaluate(() => ({ minDist: window.__bot.minDist, captures: window.__game.chapter.captures }));
console.log('result', JSON.stringify(res), 'min chase distance', out.minDist.toFixed(2), 'captures', out.captures, 'wall', ((Date.now() - t0) / 1000).toFixed(1) + 's');
await browser.close();
