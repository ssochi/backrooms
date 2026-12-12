// Headless screenshots of the camcorder output (SwiftShader).
//   node tools/test/shot.mjs <outDir> [views.json | -]
// Each view is [x, z, yaw, pitch, lampOn, jsSnippet(g), name?]. Every view runs
// in a fresh browser: headless SwiftShader leaks memory per rendered frame, so
// long sessions crash the page. Frames are read back from an offscreen target
// (?offscreen) instead of screenshotting the presented canvas.
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { chromium } = require('/opt/node22/lib/node_modules/playwright');
import fs from 'node:fs';

const out = process.argv[2] || '/tmp/shots';
const viewsArg = process.argv[3];
const base = process.env.URL || 'http://127.0.0.1:5173/';
const VW = +(process.env.VW || 800), VH = +(process.env.VH || 600);
const STEPS = +(process.env.STEPS || 20);
fs.mkdirSync(out, { recursive: true });
let views = [['spawn']];
if (viewsArg && viewsArg !== '-') views = JSON.parse(fs.readFileSync(viewsArg, 'utf8'));
else if (process.env.VIEWS) views = JSON.parse(process.env.VIEWS);

async function shoot(v, i) {
  const browser = await chromium.launch({
    args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'],
  });
  try {
    const page = await browser.newPage({ viewport: { width: VW, height: VH }, deviceScaleFactor: 1 });
    page.on('console', (m) => {
      if (m.type() === 'error') console.log('[console]', m.text().slice(0, 400));
    });
    page.on('pageerror', (e) => console.log('[pageerror]', e.message));
    await page.goto(base + '?debug&manual&noaudio&offscreen' + (process.env.Q ? '&q=' + process.env.Q : ''));
    await page.waitForFunction(() => window.__game && window.__game.state === 'title', null, { timeout: 180000 });
    // headless pointer lock is granted and dropped at random, which pauses the game
await page.evaluate(() => {
  window.__game.input.requestLock = () => {};
  window.__game.startGame();
});
    await page.waitForFunction(() => window.__game.state === 'play', null, { timeout: 120000 });
    // skip the intro
    await page.evaluate(() => {
      const g = window.__game;
      g.chapter.seq = null;
      g.player.frozen = false;
      g.player.lookLocked = false;
      g.rig.extraY = g.rig.extraRoll = g.rig.extraPitch = 0;
      g.cam.mCamera.uniforms.uFade.value = 0;
      g.soundscape.start();
    });
    if (v[0] !== 'spawn') {
      await page.evaluate((v) => {
        const g = window.__game;
        g.player.x = v[0];
        g.player.z = v[1];
        g.player.yaw = v[2];
        g.player.pitch = v[3] || 0;
        g.rig.snap(g.player);
        g.player.lampOn = !!v[4];
        g.cam.resetExposure = true;
        if (v[5]) new Function('g', v[5])(g);
      }, v);
    }
    const t0 = Date.now();
    await page.evaluate((n) => window.__game.step(n, 1 / 20), STEPS);
    const data = await page.evaluate(() => {
      const g = window.__game;
      g.step(1, 1 / 60);
      return g.renderer.capture();
    });
    const name = v[6] || (v[0] === 'spawn' ? 'spawn' : 'view' + i);
    fs.writeFileSync(`${out}/${name}.png`, Buffer.from(data.split(',')[1], 'base64'));
    console.log('shot', name, ((Date.now() - t0) / 1000).toFixed(1) + 's');
  } catch (e) {
    console.log('view', i, 'failed:', e.message.split('\n')[0]);
  } finally {
    await browser.close().catch(() => {});
  }
}

for (const [i, v] of views.entries()) await shoot(v, i);
