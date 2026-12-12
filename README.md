# BACKROOMS — LOST TAPE

A first-person found-footage escape game set in the Backrooms, styled after Kane Pixels'
(Kane Parsons) *The Backrooms* series. Everything you see goes through a simulated 1990s
camcorder and VHS tape. The level is modelled in Blender, and its lighting is baked with
Cycles. It runs in real time in the browser (three.js).

This is a fan-inspired original: its own story, entity and notes. It is not affiliated with
Kane Parsons or A24.

**Playable now:** the whole of Tape 1, one continuous tape. You walk it; the tape never cuts to a
menu between places. The test bot, which knows the way and never stops to read or look around,
needs about 14 minutes of game time from the store to the end; a first play takes several times
that:

| | Place | What happens there |
| --- | --- | --- |
| P | **The store** | A furniture shop closing down, after hours. Down in the stockroom you step back through a seam in the wall. |
| A1 | **The lobby** (Level 0) | The yellow rooms, rebuilt with wide openings, districts and landmarks: the expedition camp, its red guide line, a kitchen inside the rooms with a TV that keeps playing, the blackout, the first chase, the fire exit. |
| A2 | **The stairwell** | The long fire stair down, the writing room, the drop into a basement, the white gallery, a fire exit that goes up. |
| A3 | **The house** | Yellow rooms turning into someone's home, a keyhole, the household, the nest where it sleeps, the chase to the tiled pool. |
| A4 | **The pits** | A pillar hall in the dark, a walkway of boards over square pits, the chute, offices where the phones ring one after another, an indoor street where a voice calls you in, the rope. |
| A5 | **The copy** | A crawl through a duct, a room of CLOSING DOWN signs, the store again as something that never saw it lit, Marta on the radio, the last chase, the stair down. |

Being caught is never the end: the first time it knocks you down and leaves; after that it rewinds
the tape to the last mark. Every chase has a way out it cannot follow.

中文：以 K 版后室为风格参照的"逃离后室"第一人称恐怖游戏。画面经过 90 年代摄像机和 VHS 录像带的模拟处理。
现在整盘第 1 卷可以一口气玩完，中间没有菜单切换。认得路、从不停下来看纸条的测试机器人从商店走到结尾也要约 14 分钟（游戏内时间），第一次玩会长好几倍：
- **商店**：倒闭清仓的家具店；
- **大厅**（Level 0，重建）：营地和它的红色引路绳、房间里嵌着一个电视一直在放的厨房、停电和第一次追逐、消防出口；
- **楼梯间**：长长的消防楼梯、写满字的房间、掉进地下室、白色画廊、往上走的"消防出口"；
- **房子**：黄色房间渐渐变成别人的家，锁孔、一家人、它睡觉的巢，追逐一直到瓷砖泳池；
- **坑洞区**：黑暗的柱厅、搭在方坑上的木板、滑道、电话一个接一个响的办公室，室内街道上有声音叫你进去；
- **复制品**：通风管、一屋子"CLOSING DOWN"告示牌、像是没见过它开灯样子的东西仿造的那家店、收音机里的 Marta、最后一次追逐、往下的楼梯。

被抓住不会结束：第一次只会把你撞倒然后走开，之后会倒带回到上一个记号。每次追逐都有它跟不进来的出路。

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
| E | Interact / read / put a note down |
| Q | While reading: show the typed transcript |
| Right mouse | Zoom |
| Esc | Pause |

The settings menu has mouse sensitivity, invert Y, volume, brightness and language (English / 中文).

URL option: `?q=low` turns off multisampling for slower GPUs.

## How it is made

* **Research and design:** [docs/RESEARCH.md](docs/RESEARCH.md), [docs/RESEARCH_V2.md](docs/RESEARCH_V2.md),
  [docs/RESEARCH_EXPANSION.md](docs/RESEARCH_EXPANSION.md) and [docs/DESIGN_V2.md](docs/DESIGN_V2.md)
  (the tape place by place, as built). The notes' writing: [docs/WRITING.md](docs/WRITING.md).
* **Places (zones):** each place is a Python script in `tools/zones/` (`store.py`, `lobby.py`, `a2.py`,
  `gallery.py`, `house.py`, `pits.py`, `copy.py`) on `tools/zones/zonekit.py`. It writes the walls,
  floors and ceilings, the lights, the props, the collision, sight and height rasters and the
  features the game scripts use. `tools/blender/build_zone.py` builds each zone in Blender and bakes
  its lightmaps with Cycles (with the props as shadow casters), and `tools/zones/encode.py` denoises
  and encodes them. The game loads the next zone while you play and swaps it in at a physical
  join: a fall, a fire door, a gap, a vent.
* **Models:** the entity and the props are built by Blender scripts in `tools/blender/entity/`
  and `tools/blender/props/`, exported as GLB to `public/models/`. The build rewrites every
  GLB as standard glTF JSON (`.gltf.json`, `tools/build/gltf-json.mjs`), so the game can be
  served by hosts that only serve common web file types. It also joins the sounds of each
  audio folder into one MP3 stream with an index of byte ranges (`tools/build/pack-audio.mjs`),
  which keeps the site to about 340 files for hosts that cap how many files one site can hold.
* **Camcorder:** `src/render/camcorder.js` renders at 640×480. It adds auto exposure,
  autofocus, bloom and CCD smear, lens blur, chromatic aberration, noise, reduced colour
  resolution and VHS playback.
* **Audio:** every sound is a real recording from Freesound.org (CC0 or CC BY 4.0), including
  the rooms' reverb, which is convolution with claps and impulses recorded in real rooms (a pool,
  stairwells, halls, offices). Each one is credited in [AUDIO_CREDITS.md](AUDIO_CREDITS.md) and on
  the in-game Credits screen.
* **Notes:** handwritten pages drawn in the browser from real handwriting fonts on scanned-looking
  paper (`src/game/handwriting.js`, `src/game/notes.js`); you pick them up and hold them up to read.
* **Tests:** `tools/test/playthrough.mjs` is a bot that plays the tape from start to finish (or one
  place with `Q=zone=<name>`; `--lazy` walks instead of running; `AUDIO=1` plays it with sound on,
  which is the only way the audio code runs in a test), and `tools/test/probe.mjs` takes
  scripted screenshots of the camcorder image.
