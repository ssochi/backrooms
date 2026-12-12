# BACKROOMS — LOST TAPE

A first-person found-footage escape game set in the Backrooms, styled after Kane Pixels'
(Kane Parsons) *The Backrooms* series. Everything you see goes through a simulated 1990s
camcorder and VHS tape. The level is modelled in Blender, and its lighting is baked with
Cycles. It runs in real time in the browser (three.js).

This is a fan-inspired original: its own story, entity and notes. It is not affiliated with
Kane Parsons or A24.

**Playable now:** Tape 1 — *The Lobby* (Level 0). Wake up in the yellow rooms, find the
expedition camp, follow the guide rope and the blue tape, survive the blackout and the chase,
and reach the fire exit. A first run takes roughly 10 minutes. You can always escape: being caught
rewinds the tape to the last mark. Chapters 2–3 are designed in [docs/DESIGN.md](docs/DESIGN.md)
but not built yet.

中文：以 K 版后室为风格参照的"逃离后室"第一人称恐怖游戏，画面经过 90 年代摄像机和 VHS 录像带的模拟处理。
目前可玩第 1 卷《大厅》（Level 0）：找到营地，跟着绳子和蓝色胶带，熬过停电和追逐，找到消防出口。
被抓住只会倒带回到上一个记号，总有办法逃掉。

## Run

```bash
npm install
```

```bash
npm run dev
```

Then open the printed local URL in a desktop browser with WebGL2 (Chrome, Edge or Firefox).
Use a keyboard and mouse. Headphones are recommended.

```bash
npm run build
```

`npm run build` writes a static site to `dist/` that works from any static file host.

## Controls

| Key | Action |
| --- | --- |
| Mouse | Look |
| W A S D | Move |
| Shift | Run |
| C | Crouch |
| F | Camera light |
| E | Interact / read |
| Right mouse | Zoom |
| Esc | Pause |

The settings menu has mouse sensitivity, invert Y, volume, brightness and language (English / 中文).

URL option: `?q=low` turns off multisampling for slower GPUs.

## How it is made

* **Research and design:** [docs/RESEARCH.md](docs/RESEARCH.md) and [docs/DESIGN.md](docs/DESIGN.md).
* **Level:** `tools/level/gen_level0.py` generates the 115 m wrap-around Level 0 layout.
  `tools/blender/build_level0.py` builds it in Blender and bakes the lightmaps with Cycles,
  then `tools/blender/denoise_bakes.py` and `tools/level/encode_lightmaps.py` denoise and
  encode them. `tools/level/finish_level0.sh` runs those last steps.
* **Models:** the entity and props are built by Blender scripts in `tools/blender/entity/`
  and `tools/blender/props/`, exported as GLB to `public/models/`. The build rewrites every
  GLB as standard glTF JSON (`.gltf.json`, `tools/build/gltf-json.mjs`), so the game can be
  served by hosts that only serve common web file types.
* **Camcorder:** `src/render/camcorder.js` renders at 640×480. It adds auto exposure,
  autofocus, bloom and CCD smear, lens blur, chromatic aberration, noise, reduced colour
  resolution and VHS playback.
* **Audio:** every sound is a real recording from Freesound.org (CC0 or CC BY 4.0). Each one
  is credited in [AUDIO_CREDITS.md](AUDIO_CREDITS.md) and on the in-game Credits screen.
* **Tests:** `tools/test/playthrough.mjs` is a bot that plays Tape 1 from start to finish
  without rendering. `tools/test/shot.mjs` takes headless screenshots of the camcorder image.
