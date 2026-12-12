# BACKROOMS — LOST TAPE · Design Document

> A short (~30–40 min) first-person escape-horror game set in the Backrooms, styled after
> Kane Pixels' (Kane Parsons) found-footage *Backrooms* series: 1990s camcorder footage of
> photoreal Blender renders. A fan-inspired original — its own story, entity designs and
> institute — that follows the series' look, setting rules and pacing.
>
> 中文简介：一款以 K 版后室（Kane Pixels）为风格参照的"逃离后室"第一人称恐怖游戏。整个画面经过 90 年代
> 家用摄像机 + VHS 录像带的模拟处理；场景用 Blender 建模并用 Cycles 烘焙全局光照，实时运行。
> 有会追人的实体，但每一次都有办法逃掉；重点是吓人，不是战斗。

---

## 1. Research summary (what we follow)

Full notes: [`RESEARCH.md`](RESEARCH.md). Key decisions drawn from it:

| Reference (Kane's series) | How the game uses it |
|---|---|
| Default yellow zone: chevron/striped mono-yellow wallpaper, wall-coloured baseboards, brown/olive damp carpet, drop ceiling, very large (~1.2 m) 4-tube troffers, loud hum | Level 0 materials, 1.2 m square light panels on a 2.4 m grid, 2.75 m ceilings |
| "Main Chamber": huge hall with a grid of **cruciform pillars** where explorers land | Spawn hall in Level 0; finale hall in Chapter 3 |
| Room 14C: no working lights, flashlights only, white drywall + black vinyl base, smaller tiles, some fallen | Chapter 2 "Dark Rooms" |
| Blue tape square marking a spot, red guide rope back to the portal, tripod cameras, hazmat gear | Expedition camp, rope trail and tape arrows that guide the player |
| The Lifeform: very tall, wire/vine-thin, black, no face, arms to the floor; hides around corners then charges screaming; runs about as fast as its victim; mimics voices ("Hello?") | Our original entity **"the Tall One"** (see §5) |
| Still Lifes: imperfect, motionless copies of people; one flips light switches and knocks | Chapter 2 entity **"the Copies"** |
| Pirate Clark is too big to follow through narrow gaps | **Wall gaps**: narrow slits the Tall One can't pass — the core escape tool |
| Threshold ringing whose loudness tells explorers how far away it is | Chapter 2–3 audio navigation (the "beacon tone") |
| Footage is processed through real VHS; no burned-in REC/date overlay in the found-footage tapes | Full VHS emulation, **no REC overlay** in gameplay; VCR playback OSD (PLAY, NO SIGNAL) only at tape start/end |
| Quiet wandering under the hum → glimpse at the end of a hall → silence → scream → charge → hard cut | Pacing of every chapter (director system) |

---

## 2. Pillars

1. **It must look real through the camcorder.** Physically-based global illumination baked in
   Blender Cycles, scanned CC0 materials, correct real-world scale, then an accurate camcorder +
   VHS signal chain. At 480 lines nothing should give away that it's a game.
2. **Dread over difficulty.** Long quiet stretches, rare but strong scares. Every threat has an
   escape (sprint + break line of sight, wall gaps, doors, light). Being caught *rewinds the tape*
   to the last checkpoint instead of a death screen.
3. **Found footage, all the way.** No HUD. Stamina = breathing + camera shake; the lamp battery is
   a tiny camcorder icon only when low. Text appears like camcorder title-cards or paper notes.
4. **Runs in a browser at 60 fps** on ordinary laptops.

---

## 3. Story & structure

*November 1996.* A student filming in an emptied-out furniture store backs into a wall and
falls *through* it. The recovered tape shows what happened next.

| Ch. | Space | Goal | Main beats | Escape tools |
|---|---|---|---|---|
| 1 | **The Lobby** (Level 0) – 115 m wrap-around maze of yellow rooms, pillared halls, corridors | Find the fire-exit door | Wake up → expedition camp (dead camera on tripod, note, red guide rope) → follow rope → distant howl → **sighting** at the end of a hall → rope is cut → **blackout** in a dark sector (lamp) → voice mimicry from a side room → **chase** to the exit | Sprint, break line of sight, wall gaps |
| 2 | **The Dark Rooms** – unlit drywall offices, fallen tiles, emergency lights | Restore power at the breaker, reach the stairwell | Lamp only → knocking → figures that were not there before → breaker: lights clunk on row by row revealing many still figures → power fails again → run | Keep them in the lamp's beam (they freeze), doors |
| 3 | **The Main Chamber** – vast pillar hall, abandoned research outpost, the portal | Reach the portal | Beacon tone guides you → outpost logs → portal powering up → the Tall One returns → final chase between pillars → dive through | Pillars break line of sight, sprint |
| End | Tape cuts → "NO SIGNAL" → recovered-tape card | | | |

Checkpoints: chapter starts + after each major beat. Capture = VHS tracking collapse + rewind
whirr → back to the checkpoint (the entity backs off for a while afterwards).

---

## 4. Player & camera

* Height 1.62 m eye; walk 1.45 m/s, run 3.6 m/s (stamina ~7 s, recovers in ~6 s), crouch 0.8 m/s (silent).
* Handheld camcorder feel: look input goes through a spring-damper (slight lag/overshoot), constant
  low-frequency hand sway, breathing sway scaled by exertion, footstep jolts, run shake, landing dips.
* Camcorder features: **F** lamp (cone light, drains battery), **right mouse** optical zoom (FOV 62°→28°,
  motor whine), auto-exposure/AGC and auto white balance with lag.
* Controls: Mouse look · WASD · Shift run · C/Ctrl crouch · F lamp · E interact · RMB zoom · Esc pause.

---

## 5. Entities (original designs)

### The Tall One (Chapters 1 & 3)
* ~2.9 m tall, wire-thin limbs and torso like bundled black vines, arms hang to the floor, no face —
  a knotted cluster where a head should be. Moves in jerks; freezes; drags long fingers.
* **States:** dormant → *stalk* (wanders out of sight, occasionally peeks around corners) →
  *sighting* (scripted reveals) → *hunt* (walks to the last noise: running, doors) →
  *chase* (sees you: scream, charge) → *search* (lost you: slows, sniffs around last seen point) → *leave*.
* Speed: walk 1.2 m/s, chase 3.4 m/s (slightly slower than your sprint, but your stamina runs out).
* Loses you after ~5 s without line of sight and >12 m path distance; never enters **wall gaps**
  (0.45 m slits) — slipping through one is always a successful escape.
* Mimics voices ("hello?") from rooms near the player in Chapter 1.

### The Copies (Chapter 2)
* Pale, stuffed, faceless human copies; slightly wrong proportions. Motionless while in the lamp's
  light or a lit area *and* on camera; move (fast, silently, with fabric rustle) when unobserved.
  Knock on walls, flip light fixtures off. Touch = capture.

---

## 6. Rendering

### World & light (offline, Blender)
1. `tools/level/gen_*.py` generates layouts (toroidal for Level 0 so the rooms never end):
   0.15 m collision raster, merged wall faces, floor/ceiling rects, hand-packed lightmap atlas
   per 19.2 m chunk (24 texels/m), light fixtures with states, nav graph, gameplay features.
2. `tools/blender/build_*.py` builds every chunk in Blender, surrounds it with its (wrapped) neighbours
   and nearby fixture area lights, and bakes **Cycles diffuse GI (direct + 4 bounces)** per chunk;
   `denoise_bakes.py` runs Intel OIDN on the atlases; chunks are exported as GLB.
3. `tools/textures/make_textures.py` builds the surface set (wallpaper pattern, carpet, ceiling,
   grime, troffer lens) from CC0 scans (ambientCG).

### Runtime shading
`albedo(triplanar world-space textures) × lightmap × lightField + camcorderLamp`
* **lightField**: per-fixture intensity texture (one texel per 2.4 m cell, wraps) → lights can
  flicker, die, black out in waves. Fixture panels are instanced emissive meshes driven by the same data.
* Surface detail lighting from normal maps against the dominant (ceiling) light direction.
* Baseboard, ceiling T-bar grid, wallpaper seams and grime come from world-space shader masks.

### Camcorder + VHS chain (internal 640×480, 4:3)
Scene HDR → AGC auto-exposure (slow, gain noise in the dark) → highlight bloom & smear →
lens (barrel distortion, lateral CA, vignette, slight defocus) → camera DSP (edge enhancement,
knee/clip, white balance drift, green-yellow cast) → **VHS record**: YIQ, luma low-pass ≈ 3 MHz,
chroma low-pass ≈ 0.5 MHz + chroma delay, chroma phase noise, luma noise, line jitter, dropouts,
head-switching band → playback image with ghosting & overscan edges → upscale with pillarbox.

---

## 7. Audio
All recordings are free-licensed downloads (CC0 / CC-BY), credited in `AUDIO_CREDITS.md`.
Web Audio graph: 3D sources (HRTF, distance, **occlusion low-pass** via raycast on the collision grid)
→ camcorder mic (compressor = AGC pumping, band-limit, light saturation) → VHS (wow & flutter,
hiss) → out. Per-fixture hum sources near the player make the hum change room to room.

---

## 8. Tech
* three.js r187 + Vite, no other runtime deps. Static build in `dist/`.
* Budget: < 150 draw calls, < 200 k triangles, all post at 0.3 MP.
* Streaming: chunk GLBs + lightmaps (WebP) loaded around the player; wrap-around rendering by
  offsetting chunk instances by ±115.2 m.
