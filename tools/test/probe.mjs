// Scripted probe of the running game (one browser, SwiftShader):
//   node tools/test/probe.mjs <outDir> <script.json | ->
// The script is a list of steps run in order on a game that has just started
// (intro skipped):
//   { "js": "...", "steps": 20, "dt": 0.05, "shot": "name", "wait": ms,
//     "until": { "js": "g.world.next.done", "ms": 60000 } }
// js runs with `g` (the Game) and its return value is printed (JSON);
// steps advances the game that many frames of dt; shot saves the camcorder
// output as <outDir>/<name>.png. Any field may be left out.
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { chromium } = require('/opt/node22/lib/node_modules/playwright');
import fs from 'node:fs';

const out = process.argv[2] || '/tmp/probe';
const arg = process.argv[3] || '-';
const script = JSON.parse(arg === '-' ? fs.readFileSync(0, 'utf8') : fs.readFileSync(arg, 'utf8'));
const base = process.env.URL || 'http://127.0.0.1:5173/';
const VW = +(process.env.VW || 800), VH = +(process.env.VH || 600);
fs.mkdirSync(out, { recursive: true });

const browser = await chromium.launch({
  args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'],
});
try {
  const page = await browser.newPage({ viewport: { width: VW, height: VH }, deviceScaleFactor: 1 });
  page.on('console', (m) => {
    if (m.type() === 'error') console.log('[console]', m.text().slice(0, 400));
  });
  page.on('pageerror', (e) => console.log('[pageerror]', e.message));
  await page.goto(base + '?debug&manual&noaudio&offscreen' + (process.env.Q ? '&' + process.env.Q : ''));
  await page.waitForFunction(() => window.__game && window.__game.state === 'title', null, { timeout: 180000 });
  await page.evaluate(() => {
    window.__game.input.requestLock = () => {};
    window.__game.startGame();
  });
  await page.waitForFunction(() => window.__game.state === 'play', null, { timeout: 120000 });
  await page.evaluate(() => {
    const g = window.__game;
    g.chapter.seq = null;
    g.player.frozen = false;
    g.player.lookLocked = false;
    g.rig.extraY = g.rig.extraRoll = g.rig.extraPitch = 0;
    g.cam.mCamera.uniforms.uFade.value = 0;
    g.soundscape.start();
  });
  for (const [i, s] of script.entries()) {
    if (s.js) {
      const r = await page.evaluate((code) => {
        const g = window.__game;
        try {
          const v = new Function('g', code)(g);
          return JSON.stringify(v === undefined ? null : v);
        } catch (e) {
          return JSON.stringify({ error: String(e && e.stack ? e.stack : e) });
        }
      }, s.js);
      if (r !== 'null') console.log(`#${i}`, r.slice(0, 2000));
    }
    if (s.steps) await page.evaluate(([n, dt]) => window.__game.step(n, dt), [s.steps, s.dt || 1 / 20]);
    // let real time pass (animation frames run: background zone loads move on)
    if (s.wait) await page.waitForTimeout(s.wait);
    // or until a condition holds (js expression on g), up to s.until.ms
    if (s.until) {
      await page
        .waitForFunction((c) => new Function('g', 'return (' + c + ')')(window.__game), s.until.js, { timeout: s.until.ms || 60000, polling: 200 })
        .catch(() => console.log(`#${i} until: timed out`));
    }
    if (s.shot) {
      const data = await page.evaluate(() => {
        const g = window.__game;
        g.step(1, 1 / 60);
        return g.renderer.capture();
      });
      fs.writeFileSync(`${out}/${s.shot}.png`, Buffer.from(data.split(',')[1], 'base64'));
      console.log('shot', s.shot);
    }
  }
} catch (e) {
  console.log('probe failed:', e.message.split('\n')[0]);
} finally {
  await browser.close().catch(() => {});
}
