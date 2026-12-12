# BACKROOMS — LOST TAPE · Research v2 (Tape 1 redesign)

> This document merges five research passes made on 2026-12-12, after the user's first play of Tape 1:
> **Kane's Level 0 variants** · **horror craft** · **wayfinding** · **low-light rendering and light leaks** · **level geometry**.
> It extends `RESEARCH.md` (v1: Kane canon, camcorder look) and is the research input to `DESIGN_V2.md`.
> Its sibling `RESEARCH_EXPANSION.md` covers the 10× expansion: Kane's area chains, long-form pacing, scaling tech.
> v1 material is repeated only where a decision needs it.
>
> **Follow-up pass (later on 2026-12-12).** A critic asked eight questions about this document. The answers are in
> §1.10 (which kitchen, and how Kane embeds domestic pieces), §2.9 (cadence), §2.10 (staging for a hand-held camera),
> §3.10 (the TV beacon on laptop speakers), §3.11 (anomalies players notice), §4.5 (the denoiser, measured),
> §4.6 (darkest frames and calibration) and §6.4 (questions for the user), plus corrections in place, marked **(F)**.
> That pass had **no web search** (the shared budget was used up). It worked from direct page loads, DOI/PMID
> lookups and local measurements only.
>
> **中文摘要。** 本文汇总五项研究，并在第 6 部分给出第一盘录像带 v2 的改进清单，按影响排序。
> ① **窄门**来自生成器：每段墙两端各多画 0.15 m，所以 1.2 m 的门洞只剩 0.9 m 净宽，占全部开口的 42%，而 0.9 m 和 2.1 m 之间没有任何宽度。
> 改法：宽度分级。主路 ≥ 1.8 m；窄缝只作为设计好的逃生点，并且要少。
> ② **漏光**来自运行时的光照场：看不到灯的格子默认全亮，而且双线性插值会穿过墙。
> 06:01 的提交已经把停电区内部地面的漏光从 41.5 m² 降到 0（本文复测）。
> 仍未解决：暗处光照贴图的黑斑、WebP 编码误差、噪点的结构、灯光颜色和反射补光、停电区边缘的渗光。
> ③ **恐怖生硬**：每个事件都是固定位置的地面触发，再加音乐刺激音、心跳和界面提示。
> 改法：用"导演"安排节奏；怪物在事件之间也一直存在；只用摄像机真能录到的声音和画面作线索；被抓之后世界会变化，而不是原样重放。
> ④ **K 版 Level 0 的变体**是"建造者犯的错误"，不是换一种几何结构：嵌在黄色房间里的半套厨房、一直开着的电视、撞进墙里的汽车、纸板人像、陷进地板的促销牌……
> ⑤ **引导用"接力"**：红绳 → 一直在播的电视声 → 红色的光。出口只能穿过一道缝进入。

**How to read**
- **Tags**
  - **[K]** a source that watched the episode or film.
  - **[x]** a fan-wiki, TV Tropes or Know Your Meme search extract: probably right, check against the video.
  - **[P]** a production interview.
  - **[Ph]** our own reading of the public-domain original photos.
  - **[Inf]** inference; **[Est]** estimate; **(ext)** the claim rests on a search-result extract.
  - **(?)** and **UNVERIFIED** mark uncertain points.
- **Citation keys** (full list in Part 7)
  - **K**: Kane canon and Backrooms coverage. **H**: horror design and games. **W**: wayfinding, perception and standards. **V**: camcorders and video. **G**: level-design metrics and generation.
  - **RES §n** = `docs/RESEARCH.md`; **DES** = `docs/DESIGN.md`; **DV2** = `docs/DESIGN_V2.md`.
- **Code references** are `file:line` at commit **7288047 (HEAD)** unless marked `@623578b`, the build the research passes read.
  - `chapter1.js`, `tallone.js`, `camcorder.js`, `audio.js`, `strings.js` and `tools/level/*` are unchanged since 4af1230.
  - Others keep editing the working tree, so read files with `git show HEAD:<file>`.
- **Level measurements** use the shipped level (seed 19960713, a 115.2 m wrap-around map with 0.15 m raster pixels and a 1.2 m wall lattice). Its geometry has not changed since the passes ran.
- **Limits**
  - The shared web-search budget ran out early in most passes, so sources were mostly fetched directly.
  - Fandom, TV Tropes, Know Your Meme, Reddit, IMDb, namu.wiki, Miraheze, Medium and Domus refused direct loads. They appear only through search extracts, tagged [x].
  - Nobody accessed YouTube or watched footage.
  - Nothing else in the repo was edited.

**Report sections cited by `DESIGN_V2.md` → where they are here**

| DV2 cites | Here |
|---|---|
| [V2 Kane], [V2 Kane §3] (openings) | Part 1; openings: §1.6, generator rules §5.3 |
| [V2 horror], [V2 horror §3] (redesign) | Diagnosis §2.3; redesign §2.4–§2.8 |
| [V2 wayfinding], [V2 wayfinding §5] (districts) | Part 3; districts: §5.4 (with §3.5) |
| [V2 dark rendering] | Part 4 |
| [V2 geometry] | Part 5 |

## 0. The user's six points, and the extra finding

| # | The user said | What we found (key numbers) | What to do (rank in §6.1) | Parts |
|---|---|---|---|---|
| 1 | Many door-like passages are far too narrow. A few are fine, not all. | **Cause.** Each wall segment is rasterised 0.15 m past both ends (`gen_level0.py:384`), so a one-segment (1.2 m) gap is **0.9 m** clear.<br>**Share.** 213 of 503 passable openings (42%) are 0.9 m, and no width exists between 0.9 and 2.1 m.<br>**Seen in play.** 59% of the 139 door-like openings visible from the route are under 1 m, and 72% of random trips cross at least one 0.9 m opening.<br>**Kane.** Narrowness is an accent ("a hallway that's slightly too narrow") [K25]. | **#1** Opening hierarchy:<br>• main route ≥ 1.8 m;<br>• ordinary openings 2.1–3.6 m, or simply open wall ends;<br>• 1.05–1.2 m doors with lintels, only at named places;<br>• 0.45 m cracks, authored only;<br>• no accidental 0.5–1.0 m full-height slots. | §1.6, Part 5 |
| 2 | In low light the picture is very bad, and light leaks are obvious. | **Leaks** come from the runtime light field:<br>• "No fixture in sight" texels defaulted to fully lit: 1,633 of 36,864.<br>• Bilinear sampling crossed 0.3 m walls.<br>**Murk:**<br>• a fake ambient term;<br>• fog coloured from the player's position;<br>• auto-exposure pinned at ×10.5 the lit-room value;<br>• noise added in linear light, then pow 0.45, giving grey sparkle.<br>**Spots in dim rooms:**<br>• the denoise mask forces 37% of texels below 0.01 to black;<br>• lossy 8-bit WebP.<br>**(F)** The denoiser itself does not carry light across island padding (measured, §4.5). |  **Done in 046e9b6 and 7288047.** The leak core: the blackout interior now has 0.0 m² of floor above 1% (was 79.8 m²; re-measured at both commits, §4.1).<br>**#4 (open):**<br>• lightmap holes and encoding;<br>• noise structure;<br>• lamp colour and bounce;<br>• exposure floor;<br>• rim bleed (134 m²).<br>**#13 and #14** cover the v2 pipeline and the bake. | Part 4 |
| 3 | The horror is stiff and forced. Study how other horror games do it. | **Triggers.** Every beat is a floor tile at a fixed fraction along one route.<br>**Over-announced:**<br>• stinger, fear=1 and camera shake on the first frame the entity is visible;<br>• 20 s of heartbeat;<br>• a flicker *at the player* for a howl 38 m away;<br>• a whisper, a bang and footsteps with no body behind them.<br>**No ambient threat.** The entity is despawned between beats.<br>**Chase:**<br>• forced 0.9 s after it starts;<br>• 5.0 m/s catch-up while the player sprints at 3.6 m/s;<br>• replayed identically after a capture.<br>**The note** explains every rule before the first sighting. | **#2** Diegetic-only cues.<br>**#6** Staging on conditions and gaze.<br>**#9** Director with real calm phases + systemic stalker + physical tells.<br>**#10** Fair chases; a capture changes the world.<br>**#11** Mimicry of lines the player has learned; a vague note. | Part 2 |
| 4 | Kane's Level 0 has variants: a whole kitchen embedded in it, and other things. | Kane varies Level 0 with rare "builder mistakes", not a different geometry. Examples:<br>• the FF2 half-kitchen (hood, no stove) with stretched chairs and a lone couch, inside the yellow rooms;<br>• a car crashed into a wall;<br>• a cardboard greeter with a cassette player;<br>• sale signs sinking into the floor;<br>• a TV showing "no signal";<br>• an arrow trail to a writing room;<br>• a staircase room;<br>• a white hallway whose fire exit leads back in.<br>20 candidates are ranked (23 after the follow-up).<br>**(F)** Which scene the user means is unconfirmed. FF2's half-kitchen is the only sourced kitchen standing in the yellow rooms. The film's dining room with a fridge is a captivity set (§1.10). Ask the user (§6.4). | **#3** The kitchen and TV pocket first.<br>**#7** Districts.<br>**#16** Further set pieces. | Part 1 |
| 5 | It is monotonous. Players need memorable places and guidance that is not only arrows. The red line was good; a TV that keeps playing could guide. | **Districts.** Zones differ only in wall pattern.<br>**Props.** 14 props over 13,271 m².<br>**Arrows.** After the rope cut a tape arrow is in view on 98–100% of the path.<br>**Camp radio:**<br>• a one-shot every 7–11 s;<br>• nearly inaudible for the first ~30 m;<br>• direction taken through walls (median error 16°, max 45°). | **#3** A TV beacon whose sound travels along the halls.<br>**#5** The exit sealed behind a crack.<br>**#7** Districts.<br>**#8** Camp in the spawn view; a wall map; a red line with marker grammar.<br>**#12** Sparse in-world markers.<br>**#15** Coverage test. | Part 3, §5.4 |
| 6 | First research Kane's Backrooms thoroughly. | Part 1, with v1 `RESEARCH.md`:<br>• 39 Kane sources;<br>• 7 rules of variation;<br>• a catalogue;<br>• route and sound analyses;<br>• the points still to check by watching (§1.9). | — | Part 1, §7.1 |
| + | (Found) The exit door worked at any time. | **Distance.** The door is 55.6–61 m by path from spawn (depending on the path metric). The route is about 228–250 m.<br>**Accidental finds.** 5.9% of 4,000 simulated 10-minute wanders touched the door before reaching the camp. | **Partly fixed by 6b5d918.** The maglock now holds until the blackout.<br>**Still open.** After the blackout the climax can be skipped. **#5** seals the exit pocket behind the crack. | §3.1, §3.8 |

**Code changes after the research snapshot** (all in this session; they change some findings below)

| Commit | What changed | Effect on findings |
|---|---|---|
| **046e9b6** (06:01) "dark that looks like dark" | **Auto-exposure:**<br>• cap +18 dB: `uMaxExp` 2.8 against `uE0` 0.35 for a lit room (`camcorder.js:443–466`); it was 5.0;<br>• metering is now the geometric mean of the log average and the clipped linear average (`camcorder.js:94`).<br>**Noise:** added after the gamma, σ ≈ 0.5% × gain (at most 4%), then a black clip (`camcorder.js:222–231`).<br>**Fog** colour is scaled by the local light (`shaders.js:79`).<br>**Brightness fill** falls off as exp(−0.35 d) (`shaders.js:87–88`, `game.js:98`).<br>**Lamp** rings are faint and uneven (`shaders.js:72`).<br>**Light field:**<br>• a neighbourhood term (`REG_R` 9.6 m, `REG_W` 0.06) replaces default-to-1 (`lightfield.js:28–30, 226–240, 314–325`);<br>• visibility is tested at 3 points across each panel;<br>• lookups stay 0.3 m clear of walls on the 1.2 m lattice (superseded by 7288047). | Root causes 1a and 1b (§4.2) are fixed. Causes 2, 3, 5 and 6 are partly fixed. Causes 4 and 7 are open. |
| **6b5d918** (06:03) | The exit maglock holds until the blackout (`chapter1.js:520–533`). The notes say so. | The "exit at any time" break is fixed *before* the blackout (§3.8). |
| **4af1230** (06:21) | UX fixes. The camp checkpoint moved 2.6 m back from the camp (`place_features.py:419–425`). | None |
| **7288047** (06:52) "Zone engine" | **Zone engine:** `tools/zones/zonekit.py`, `tools/blender/build_zone.py`, `tools/zones/encode.py`; `src/world/zone.js` replaces `level.js`. Level 0 now runs as zone `l0_v1`.<br>**Light field for any layout:** each 0.6 m texel stores whether it connects to its +x and +z neighbours (`lightfield.js:277–300`), and `fieldAt` blends only the texels reachable from the shaded point (`shaders.js:31–60`). Walls sample 0.12 m off the surface (`shaders.js:254`).<br>Also commits `DESIGN_V2.md` and `RESEARCH_EXPANSION.md`. | The lattice clamp is replaced by a rule that works for **any geometry**, so rank #13 is partly done.<br>Re-measured: same result as at 4af1230 (§4.1). |

---

# Part 1 — Kane's Level 0: variants, set pieces, routes, sound landmarks  (User #4, #6; feeds #1, #5)

Scope: the default yellow zone ("Level 0", the "Lobby") as Kane Parsons shows it in the web series (2022–2025) and the A24 film (2026), plus the zones that branch off it. Locations already listed in RES §2 are not re-described except where new detail changes a design decision.

## 1.1 How Kane varies Level 0: seven rules

| # | Rule | Evidence | Consequence for us |
|---|---|---|---|
| 1 | **The plain yellow stays dominant. Oddities are rare "mistakes by builders", not a different geometry.** | Kane (Dead Meat, quoted by BuzzFeed) likes "the backrooms feeling like a building built by people":<br>• "a hallway that's slightly too narrow or a crevice that you couldn't even fit a desk in, so why is it there in the first place?"<br>• He objects to the "inclusion or over-reliance on non-euclidean geometry". [K25] | Narrowness is an accent, never the normal grammar (User #1).<br>No impossible geometry in Level 0. |
| 2 | **Don't reshuffle the world. Being lost with the option to backtrack is the fear.** | • "if the environment is immediately changing all around you, you lose the game too quickly"; "it's scarier… getting lost in there wandering for a while, knowing that you can backtrack" [K25].<br>• Small displacements are deliberate: "an object or a light switch or a pillar or something moves over a few feet to the right" "because the building shifted" [K26]. | A static map.<br>Use at most one deliberate "moved" landmark on a revisit (§5.6). |
| 3 | **Familiar first, then escalate step by step toward the domestic.** | • Production designer Danny Vermette: "Once you realize you are in Wonderland, that's the moment you're like, 'Uh-oh…'" [K21].<br>• Found Footage #2 (FF2) escalates in order: plain yellow → household fixtures → mould streaks → crashed car → a "house trying to be a house" → blood trail → nest [K2]. | Order the set pieces along the critical path from the barely-wrong to the domestic. |
| 4 | **Darkness is a separate place with its own single light source, not a dimmed yellow zone.** | Examples:<br>• FF1's staircase room with one lit stair [K9];<br>• Room 14C, flashlights only [K2];<br>• the forest room [K1];<br>• the Christmas room "lit by a Christmas tree" [K33];<br>• the dark showroom with a TV [K1].<br>Kane: "the lights get too dark, it gets too green… If it's trying to be like a dark haunted house or a dungeon, it just falls apart"; "It can't be in the inherent visual. It's the context that does it." [K26] | Every dark space gets one motivated light: the TV, the EXIT glow, a work lamp (User #2, #3). |
| 5 | **"Sterile, not abandoned, but definitely neglected"** (Kane) [K27] | — | No trash-strewn rooms. |
| 6 | **Each tape is a vignette: a short chain of distinct set pieces separated by plain yellow.** | • "The shorts have their arcs. They're very vignette driven" [K26].<br>• Each chain ends in a forced vertical or narrow transition: a hole, stairs, rungs, a crawlspace or a chute.<br>• An early set piece is often reused on the way back. In FF2 she escapes through the hole she bypassed earlier; in *Pitfalls* Marvin runs back to the spot where he fell [K2][K4]. | Seed the escape early.<br>The chase returns through ground the player has already seen (matches §2.4 S7, "fairness"). |
| 7 | **Painted arrow trails appear only in FF1.** | Every other lure is a sound, a voice, an object or a light (§1.5).<br>**(F) Signs that point do exist, and they mislead.** In FF3 a door with an EXIT sign above it opens into the Still Life Area, and the Speaker Room has "an EXIT sign pointing to the studio" (EXP §1.3, both [x]). | Our blanket blue-tape arrows are off-canon (§3.1, rank #12).<br>An EXIT sign that points somewhere wrong is canon, and cheap. |

## 1.2 Catalogue A: embedded in, or directly off, the yellow rooms

| Set piece | Tape | What exactly | How it sits in Level 0 and its role | Tag · source |
|---|---|---|---|---|
| **Household fixtures: the "kitchen in Level 0"** | FF2, early | **[K2]:** "partial kitchen cabinets with an exhaust hood, but no stove; oddly-proportioned chairs set at an equally oddly-proportioned table; a random couch".<br>**Extracts [K17]:** "a room with a small kitchen set first", "three vertically-stretched chairs and a coffee table", "a large room containing a single couch".<br>**Wikipedia [K1]:** "elongated furniture, and vast, dilapidated open spaces". | She sees them "as she wanders the yellow rooms and corridors" [K2], so there is **no transition**: life-size domestic pieces, sometimes stretched, standing in ordinary yellow rooms.<br>**(F) Re-checked:** K2's wording is confirmed verbatim. ScreenCrush: "rooms with furniture of abnormal dimensions, and increasingly bizarre architecture like cavernous atriums and inexplicable ramps" [K12]. ComicBook: "half-furnished and oddly elongated rooms" [K13]. No source gives a number for the stretch, the minute, the lighting, or a sound.<br>"One cluster per room, no lighting change" is **our inference**, not a finding (§1.10). | [K] / [x] |
| **Locked brown door, keyhole view, jagged hole** | FF2 | An interior house door, brown and locked. Through the keyhole: "another corridor, with light-colored walls, doors going off it, and a small set of brown stairs leading up".<br>A "jagged hole directly in the floor leading to a lower level" sits right in front of the door. | A curiosity hook. She bypasses the hole at first, then drops into it during the chase. | [K] K2 |
| **Black mould** | FF2; *Missing Persons* | **FF2:** black fungus "streaked across walls and ceilings", building up toward the car and the nest [K2].<br>**Missing Persons:** a corpse slumped against a wall, with dark mould-like growth spreading up the walls and across the floor [K1][K3]. | A gradient that works as a trail toward the threat. | [K] |
| **Crashed car** | FF2 (the car from episode 13) | "an old car smashed headlong into the wall, covered with black mold"; an "open doorway immediately next to the car"; a smeared handprint nearby [K2].<br>It is the car that fell through a night highway in episode 13 [K7]; RES says a Chevrolet [x]. | A full-scale landmark that marks the gateway into the Household Area. | [K] |
| **Arrow trail → writing room** | FF1 | Arrows "scratched into the walls" lead to "a wide, open room with frantic writing": "I'M STILL ME", "IT'S HERE IT HEARS", "God closed his eyes", "don't move stay still" [K5].<br>Also: "arrows begin to appear on the walls, pointing toward a path", "menacing eyes are drawn" [K10]; "a mustard-colored wall covered in black scrawls" [K9].<br>RES adds a face under a drawn window with a sun, handprints, and the red "don't move stay still" [x]. | The payoff room is **wider** than the corridors that lead to it. | [K] |
| **Square hole, narrow gap, chute** | FF1 ending | He hides in "a narrow gap in a wall that opens onto a steep slope", is grabbed, and his camera is knocked down a chute [K1].<br>"While hiding, he finds a square hole in the ground"; around 8:29 the creature holds Kane aloft [K4]. | Narrowness used as the hide and escape moment. | [K] |
| **Pillared hall** | FF1 landing; Main Chamber; *Motion Detected* | About 100 × 100 m with a grid of cross-shaped pillars; FF1's landing looks almost identical [RES §2.2, x].<br>*Motion Detected:* seven tripod cameras. At 3:53 am (in-world clock, **(F)** not a video time) "something peeks around the corner of the hallway on the left-hand side… Then it pulls back" [K4]. One noise is logged as "TBD" [K12]. | The start hub; log-style scares. | [x] / [K] |
| **Cardboard caveman greeter** | FF3; film | FF3's maze includes "a cardboard standee of a caveman" [K12].<br>**Film:** "Turning a corner, he sees a silhouette standing in a hallway". It is a cutout of a shirtless, scraggly-bearded caveman with a long walking stick, and "an audio player attached to it" plays greetings in many languages (the Voyager Golden Record). It recurs, and Mary knocks one over while fleeing [K29].<br>"a cardboard cutout with a cassette player saying hello in different languages" [K30]. Async placed cameras next to the cutouts [K31].<br>A shot down a long hallway "to the silhouette of a cardboard cutout" while "the carpet transitions from one tone to the next" [K21]. | A false person at the end of a hall, and a sound lure. | [K] / [P] |
| **Sale signs sinking into the floor** | *Everything Must Go* (Kelowna Branch) | "a room covered in sale placards" reading "EVERYTHING MUST GO! ENTIRE STORE ON SALE". Several hang so low that their "bottom edges disappear into the carpet and concrete".<br>The crew measure the signs, infer a fourth sign behind a wall and cut the drywall. They find the sign and "a mannequin hand protruding out of a beam"; a second cut shows a ship's steering wheel, coat hooks and lawn furniture [K18].<br>Beyond the wall is a dark, empty, furniture-store-like space [K18][K19] with a TV showing no-signal text and playing a warped piano tune [K1].<br>Ceiling tiles here are 1 × 2 ft [RES, x]. | Repetition anxiety, then an investigation, then a dark space lit by one TV. | [K] |
| **Film oddities inside the yellow zone** | Film | • Cold-open tape: "half-formed shop signs and furniture clipping through the walls"; a seagull the cameraman follows, "maybe hoping it's a way out" [K8].<br>• Two chairs melded into one; "a hole stuffed with discarded chairs"; a copy of Clark's shirt in a pile of clothes [K8].<br>• "piles of furniture, shrunken doors and… a stop sign" [K30].<br>• An Async duffel bag with VHS tapes behind a hole in a wall [K31].<br>• "doorways halfway up the wall, sometimes with raked floors", "furniture sinking into the carpet", "a tight crevasse or crawling through a tunnel" [K22].<br>• "bits of architecture sunken into the ground, rooms connected in abnormal ways" [K23].<br>• "misaligned floors, intersecting arches, and objects clipping through walls" [K20].<br>• "a variety of sizes, shapes, narrow spaces, and inclines"; "a tiny door at the end of a vanishing point"; "nautical steering wheels embedded in the walls and ceilings" [K32].<br>• Missing-person posters on spiralling electric posts [K31].<br>• A crude mural of the pirate lifting someone toward a window: "The floor plan changed again. Roof is wrong, roof is wrong." / "I don't know who signed the plans but the handwriting looks like mine." [K31][K8]<br>• A CCTV room, and a TV showing a CCTV feed of the Backrooms [K8].<br>• A steeply sloped corridor [K20]; "the Verticality", a 20-ft slide [K23].<br>• Kat sees Clark through a wall, but he sees only wall [K8]. | Cheap curiosities; "wrong" architecture. | [K] / [P] |
| **Ceiling survey site** | *Lighting and Tile Survey* | Staff remove a tile and a troffer and find no apparent external power source [K1]. | [Inf] A prop: open ceiling, ladder, notes. | [K] |

## 1.3 Catalogue B: zones reached through a transition

| Zone | Tape · entry | What exactly | Light | Tag · source |
|---|---|---|---|---|
| **Staircase room** | FF1; drop through a hole | **[K9]:**<br>• "a jutting staircase descending from hidden darkness into a vast, cream-tinged area";<br>• "a light switch being toggled repeatedly - off, on, off, on - until it settles on off";<br>• a "dark patch… serving as a bridge between distinct realms".<br>**[K16, x]:** home-like, with an odd stairway, "a kitchen to the right and closet door with a dark hallway to the left", based on a known liminal photo.<br>**[K11]:** "a flight of stairs leading into darkness".<br>**Unresolved:** one blog calls it "Level 1", with "Level 2 stretching across some kind of chasm" [K3]. | One lit stair | [K] / [x] |
| **White hallway and fire exit** | FF1; up the stairs | "a white office-like series of hallways" [K15, x].<br>"a door marked 'fire exit', which leads to a short flight of stairs and another door, which… deposits him back at Level 0" [K3].<br>**In canon the fire exit leads back in.** | White | [K] / [x] |
| **Household Area** | FF2; the doorway beside the car | "a space that… looks as if it's trying, unsuccessfully, to be a house":<br>• bookshelves;<br>• "a split-level living area with a white banister";<br>• a blood trail through furnished rooms;<br>• a portrait of a rosy-cheeked woman in equestrian gear (black helmet, red jacket);<br>• the last room, covered in mould, is the nest with the painting and the Lifeform [K2].<br>Smooth beige walls [RES, x]. | Small round ceiling lights [x] | [K] / [x] |
| **Pool, rungs, dead end** | FF2; down the seeded hole | • "an area that looks like it wants to be a swimming pool";<br>• "steel rungs embedded in the wall";<br>• "an extremely narrow passage";<br>• a dead-end room whose walls glow green and crack;<br>• a blue "NO SIGNAL" screen, then the shot pulls back to a TV on a small table with a VCR, two houseplants and a red light, while wind chimes sound [K2].<br>"a tiled, green-lit area" [K12]. | Green | [K] |
| **Forest room and risers** | *Informational Video*; a hallway | **[K1]:**<br>• "a small dark room at the end of a hallway with tree wallpaper and a wall with a house-like decal";<br>• "a large room with railings and a deep recessed shelf".<br>**[K2]:**<br>• a hallway "wallpapered in a green, leafy print, with… wheelbarrows and a sledgehammer strewn around, and the façade of a barn";<br>• risers with "something crumbled in the middle of the floor";<br>• "a door that looks like an exit door" opens onto a dark, empty observation room; red lights come on and an alarm sounds. | None, then red | [K] |
| **Room 14D, the pit room** | *Pitfalls*, *Reunion*, *Static Dead End* | "rows and rows of large, square holes", and "a platform with a door" on the far side [K4].<br>Later boarded up with a walkway. By *Static Dead End* there is a steel frame and winch over Marvin's pit [K4][K6]. | — | [K] |
| **Red-lit street under 14D** | *Pitfalls*; reached by following cries for help | "a recreation of a suburban street, complete with a paved road and a starry night sky" [K12].<br>A house whose interior is "not what should be inside a house". The creature had been "imitating the sound of a human voice" [K4]. | Red | [K] |
| **Room 14C** | *Reunion* | "vast, dark, and filled with thick column structures" [K13].<br>White drywall with black vinyl baseboards, smaller floor tiles, displaced ceiling tiles.<br>A **hand-drawn map on the wall** of the very area being mapped. Radios are out of range [K2]. | Flashlights only | [K] |
| **Static Dead End room** | Behind 14D's far door, with "the green light behind it" | **[K6]:**<br>• "wallpaper that is stretched horizontally";<br>• "Ceilings that are too high";<br>• "a hill of carpet with a single plastic chair sitting on top of it";<br>• "An unknown screeching sound".<br>**[K12]:** furniture and sports equipment stuck into the walls and floor. | Green | [K] |
| **FF3 chain** | A green-glowing hole in a basement cinder-block wall [K6] | • A fall through a cupboard into a classroom-like area [K17, x].<br>• "classic yellow office corridors, a classroom-style space", "a lived-in residence someone abandoned mid-life", "a skywalk bridging over an open space" [K6].<br>• A maintenance-like space; a conference office whose window looks out on the Red City [x].<br>• The Red City: "bathed entirely in red light", windows that "glow like pictures", trees, "a straight road with a turn sign"; nothing moves [K6].<br>• A house "in the middle of a large room" [K1], with "walls, furniture, a creaky staircase" [K6]. **(F)** ScreenCrush: "a house that seems to exist inside a room whose walls are painted like the sky" [K12].<br>• A messy kitchen, a living room with a fish on the wall, footprints [K38, unverified].<br>• **(F)** A crawl-in nook with a desk lamp, a wall lamp, a microwave and a couch, off rooms with yellow floral wallpaper (EXP §1.3 row 11, [x]).<br>• FF3's "Classic Backrooms": chevron wallpaper and wooden baseboards [RES, x]. | Red | [K] / [x] |
| **(F) FF3 office, classroom and playroom pockets** | FF3; a fall out of a cabinet, then closets and openings | • Classroom-like rooms entered by dropping out of a cabinet; school bells; a mezzanine whose cabinet hides a hallway.<br>• A conference office: tables, whiteboards, filing cabinets, papers, and a long window onto the red city.<br>• A playroom: a light switch that also starts loud music from a speaker; the creature flips it.<br>(EXP §1.3 rows 1–2, 6, 10; build specs in EXP §3.9–§3.11; all [x] except "a classroom-style space" [K6].) | Troffers; the red window; switch-driven | [K] / [x] |
| **Film zones** | Film | • Christmas room: "a series of Still Lifes in a dark room lit by a Christmas tree" [K33]; a half-formed woman zombie-walks toward Clark [K8].<br>• "the infamous pool rooms" [K8].<br>• A dining room or kitchen with simulacra seated "like a family", and a fridge [K8][K20]. **(F)** It is a captivity set: "Mary awakens tied to a chair in a space resembling a dining room", and the fridge holds "Kat's severed head" [K20].<br>• **(F)** Pieces of the characters' own homes are "swallowed up and reconfigured", "many part-consumed by the carpet, the wall, or the ceiling" [K24].<br>• A "vertigo-inducing tower of wall-less rooms" [K8]; the Vertigo Room's "Escher-esque staircase to the ceiling" [K21].<br>• Sideways rooms: "The ceiling tile is on a wall, the carpet is on a wall, the wallpaper is on the floor and ceiling" [K23].<br>• A copy of Clark's store; a mural of a giant on a throne [K8].<br>• A final room with the tropical backdrop from Clark's commercial on all four walls [K32]. | Tree, TV | [K] / [P] |

## 1.4 Material and light variants: cheap ways to mark districts

| Channel | Variants in canon |
|---|---|
| Wallpaper | • Chevron: FF3 Classic Backrooms [x], the film [K21], the original photo [Ph].<br>• Forest print (*Informational Video*).<br>• White drywall (14C).<br>• Beige paint (Household Area [x]).<br>• Tile (pool).<br>• "Half wallpaper, half tile" (*Static Dead End* [x]).<br>• Slightly greener paper past the pits [x]. |
| Floor | • Two carpet tones down one hallway (film [K21]).<br>• Wood floor (forest room [x]).<br>• Small tiles (14C).<br>• A hill of carpet (*Static Dead End*). |
| Ceiling | • Displaced tiles (14C).<br>• 1 × 2 ft tiles (Kelowna [x]).<br>• Too high and uneven (*Static Dead End*). |
| Light | • Standard troffers.<br>• None: the staircase room, 14C, the forest room.<br>• Small round lights (Household Area [x]).<br>• Green (pool).<br>• Red: the street under 14D, the Red City, FF2's last shot.<br>• A Christmas tree.<br>• TV glow. |

## 1.5 Route structure: how Kane's explorers are guided or lured

**FF1**
1. A live-action shoot. He steps back for a wider shot and falls through the ground [K5][K14].
2. Yellow rooms, with a pillared landing [x]. "The camera catches something hiding around a corner" [K5].
3. Arrows on the walls lead to the writing room [K5][K10].
4. A bleat echoes; a silhouette stands at the far end on the left [K9]; the scream and charge [K10].
5. He drops into a pit or hole [K5][K3].
6. The dark staircase room with its light switch [K9][K16]. He climbs up into the dark [K11].
7. White hallways [x], a "fire exit" door, a short stair and another door: back in the yellow rooms [K3].
8. Chased again. He hides in a gap or finds a square hole, and is grabbed [K1][K4]. The camera goes down a chute and later falls from the sky [K1].
- **Devices:** a visual trail with a payoff; a sound behind him; a single lit staircase as a beacon; a sign that lies; forced vertical transitions.

**FF2** [K2]
1. The taped square in the garage. Wood chips and a baseball vanish; she falls.
2. She calls for help; nobody answers.
3. Household fixtures in the yellow rooms.
4. The locked door, the keyhole view and the hole, which she bypasses.
5. Mould streaks grow.
6. The car, the handprint and the open doorway.
7. The house-like area. She follows the blood trail and lingers on the painting.
8. The nest. The Lifeform wakes and echoes her cries and voice [K7].
9. She runs back and drops into the seeded hole: the green-lit pool, the rungs, the narrow passage, the dead end with green cracks, "NO SIGNAL", and the TV tableau with wind chimes.
- **Devices:** curiosity objects that grow more domestic; mould and blood as trails toward the threat; an early hole that becomes the escape. **There are no arrows.**

**FF3** (about 45 minutes)
1. The green hole in the basement wall [K6].
2. The cupboard into the classroom [x]; office corridors, a maintenance space, a conference window onto the Red City [x]; the caveman standee [K12].
3. A dim room of books and garbage where an **intercom plays the song "Still Life"**. He tries to shut it off and runs into the Still Life [x]. The chase goes through a speaker room and hatches [K6]. He escapes through a crawlspace and blocks it with a couch and a shelf [x].
4. The skywalk over the red city [K1].
5. A **radio transmitter**: chatter, then a Kane song. A humanoid lunges at him when he returns to it [K1].
6. The house inside a large room. A man speaks from behind a wall and tears it down; a rushing noise; contact is lost [K1]. A voice tells him he is trespassing [K12].
7. He talks to the dying camera [K1]. The song plays again [x].
- **Devices:** media and voices; views onto distant landmarks; a domestic island.

**Other tapes**
- *Pitfalls:* a voice "calling for help" lures Marvin to the red street, the house and the chase, then back to where he fell, where a rope is waiting [K4].
- *Informational Video:* "a crowd, music, perhaps" lures Tench down a hallway; a glitch leaves him alone; rooms; an exit-like door; an alarm [K2].
- Film: "a crack of light coming through a wall" (Clark leans in to listen and falls through); the cutout's greetings; the seagull [K8][K29].

| Device | Where |
|---|---|
| Arrows or writing | The FF1 trail; the film mural; the 14C wall map |
| Trails | The FF2 mould gradient and blood; Async's rope; the line that pulls Marvin up in *Pitfalls* |
| Voices | Cries in *Pitfalls*; FF2 mimicry; the man behind the wall in FF3; the *Informational Video* crowd |
| Media | The FF3 intercom and radio; the *Everything Must Go* TV; the film's cassette greeter |
| Light | FF1's lit stair; green cracks in FF2 and FF3; the film's crack of light |
| Forced transitions | Holes, stairs, rungs, crawlspaces, the chute, the slope |

## 1.6 Openings, rooms and narrowness in canon (input to Part 5)

**Open space dominates**
- The fan wiki describes "randomly segmented" rooms and "doorless openings" [x].
- Large spaces are common:
  - the pillared hall [x];
  - FF2's "vast, dilapidated open spaces" [K1];
  - 14C is "vast" [K13];
  - the film's "huge empty rooms surrounded by vast expanses of yellow carpet, where there's no place to hide boom mics" [K28].
- Height varies: "Ceilings that are too high" [K6]; raked floors and 20-ft risers [K22].
- The film's sets used "angles, tight corners, and half walls" [K21]. The fan wiki mentions half-height walls with wooden trim [x].

**Narrow passages in canon**
- FF1: the gap at the end [K1].
- FF2: "an extremely narrow passage" at the climax [K2].
- FF3: a crawlspace and hatches during the chase [K6][x].
- *Pitfalls*: strips of floor between the pits [x].
- Film: a crevasse and a crawl tunnel [K22]; Mary escapes through gaps the pirate cannot follow [RES, x].
- **[Inf] In every case narrowness is a hide, escape or climax moment. No source describes narrow passages as the ordinary link between rooms.**

**Doors are rare, and each one is an event**
- FF2's locked brown door; FF1's "fire exit"; 14D's far door; the *Informational Video* door that "looks like an exit door"; the *Static Dead End* door with green light behind it.
- The film's "shrunken doors", "tiny door" and doorways halfway up a wall [K2–K6][K30][K32][K22].

**The original photo (public domain [K35])**
- The blog that first posted it says the floor was "a former furniture store with plenty of partitions and fake inner walls", "old display walls".
- **DSC00161** (the famous photo):
  - a full-height gap between two partition ends, with no lintel;
  - [Est] ~~about 2–3 m wide~~ **(F) about 1.5–1.7 m clear (range 1.45–1.8 m)**, measured with the troffers as rulers (§5.2); partitions about 10 cm thick;
  - two wallpapers: chevron on the right, small dots on the left;
  - [Est] a wooden rail about 0.4–0.5 m above the floor on the left partition;
  - a free-standing partition beyond, with a sightline through two rooms;
  - rows of 1 × 4 ft linear troffers, and a low outlet.
- **DSC00159** (east room): a long run of half-height walls with arched openings above, separated by square piers.
- **DSC00164** (west room): a wide hall with steel columns, square troffers, a ceiling fan and a red EXIT sign over a door.

**Target closer to Kane [Inf]**
- Partitions 0.10–0.15 m thick.
- Most openings 1.8–3.6 m wide, or simply open wall ends and stubs, full height. 1.2 m openings only occasionally.
- At most 5–10% "slightly too narrow" (0.6–0.9 m), used as named features and escape gaps.
- Real doors only at landmarks.
- Part 5 turns this into generator rules.
- No Kane source gives real widths. Check by hand in frames, using the 1.27 × 1.14 m ceiling tiles of *Lighting and Tile Survey* (RES §2.1) as a ruler. Do not scrape video.
- **(F) Real-world anchors now exist** (§5.2): 1991 US accessibility rules, standard kitchen cabinets, and the measured photo. The photo's famous opening (≈1.5–1.7 m) falls in our "side opening" class (§5.3), not the "wide opening" class.

## 1.7 Sound landmarks in canon

| Sound | Where | Function | Source |
|---|---|---|---|
| Fluorescent hum: "faulty ballasts… humming at this constant frequency seemingly forever"; "almost threatening but there's no clear threat" | Everywhere | Baseline. The fan wiki says it varies by area [x]. | K27; RES §5 |
| Near-total silence | Late in FF1 [x] | Before a scare | RES §5 |
| Bleating, screaming, a "horrible dial-up sound" | FF1 | Entity cue | K9, K14, K39 |
| Calls for help that nobody answers; mimicry | FF2 (her own calls, echoed by the Lifeform); *Pitfalls* (a lure) | Lure or false hope | K2, K7, K4 |
| Crowd or music, moaning; "music box-like music" | *Informational Video* | A lure that splits the team | K2, K12, K3. Where the music box sits is unclear. |
| Alarm with red lights | *Informational Video* observation room | Ending | K2 |
| Intercom song "Still Life" | FF3, a dim cluttered room; heard again as the camera dies [x] | A lure that also draws the entity | K17, K34 (the track is on Kane's score Vol. 3) |
| Radio transmitter: chatter, then a song | FF3 | Hope, then an ambush | K1 |
| A man's voice behind a wall; a "you're trespassing" voice; a rushing roar | FF3 | Contact, then loss | K1, K12 |
| TV with no-signal text and a warped piano tune | *Everything Must Go* dark showroom | Landmark before the attack | K1 |
| TV showing "NO SIGNAL", a VCR, wind chimes | End of FF2 | Coda | K2 |
| Cassette greetings in many languages, on the cutout | Film (the standee is also in FF3) | False person; lure | K29, K30, K12 |
| A seagull; the shriek of a bird | Film cold open | Something to follow | K8, K28 |
| Peg-leg thump | Film | "the auditory cue… telling you some entity is coming" | K28 |
| Screech | *Static Dead End* | Unexplained | K6 |
| Radio noise muffled under hazmat hoods | *Everything Must Go* | Texture | K18 |
| A noise logged as "TBD"; a microphone failing into "fuzzy feedback" | *Motion Detected* | Log-style scares | K12, K4 |
| Threshold ringing whose loudness gives distance | *Informational Video* [x, unverified] | Navigation | RES §5. Kane's Vol. 1 track title "Auditory Guidepost" hints at it [K34].<br>**(F)** Still a fan-wiki claim (RES §2.10 tags it [x]); no loadable source confirms it. The beacon design no longer leans on it: Walker & Lindsay's study and Gears 5's ping are the precedents now (§3.10). |
| Telephone | Async-side calls (*Report*, *_recording014*) and the film's answering machine [K7][K8]. *Damage Control* "ends with brief flashing images and a phone ringing in an empty room" [K1]. Wikipedia does not say whether that room is inside the Complex; checked 2026-12-12. **No verified ringing phone inside Level 0.** | Coda | K7, K8, K1 |

## 1.8 Ranked candidate set pieces for our Level 0

All of these can be built as Blender props with baked light. Text, art and music must be our own (§3.2 IP note). **In** = embedded in yellow rooms. **Off** = a pocket or zone reached through a transition (DV2 may place these in later areas).

| # | Set piece (canon) | In/Off | Why | Build spec |
|---|---|---|---|---|
| 1 | **Half-kitchen nook** (FF2) | In | Probably the "kitchen inside Level 0" the user remembers (**(F)** unconfirmed, §1.10). Reads well in full light. | • An ordinary yellow room of about 4.8 m.<br>• A 2.4–3.6 m run of upper and lower cabinets with a counter, and a range hood over an empty stove gap.<br>• **(F) Real sizes before any distortion:** counter 0.91 m high; base cabinets 0.61 m deep; wall cabinets 0.30 m deep, starting 0.46 m above the counter [W63].<br>• A table with 2–3 vertically stretched chairs (1.4–1.8× height; **(F)** our number, no source gives one).<br>• A lone couch in the next large room.<br>• **(F) Option, the film's logic [K24]:** the pieces come from the operator's own world, i.e. a showroom kitchen from our furniture store (price tags, a "SOLD" sticker), partly swallowed by the carpet or a wall.<br>• All baked into the chunk; can be named in notes as a waypoint. |
| 2 | **TV beacon** (*Everything Must Go*; FF2 coda) | In/Off | The user asked for it, and it is canon. | • A CRT on a small table with a VCR, two plants and a small red lamp.<br>• An emissive blue "NO SIGNAL" or snow screen.<br>• Looping warped piano and static, audible 30–40 m away along paths, muffled by walls.<br>• Placed where paths branch, with a tape or clue as the reward.<br>• Spec in §3.6. |
| 3 | **FF1 arrow trail → writing room** | In | The one canonical arrow device, with a payoff. A second "voice" (a previous victim) beside the Async tape. | • Scratched or marker arrows on 10–15 walls.<br>• A wide room of at least 7 × 7 m with scrawls and drawn eyes.<br>• A long sightline beyond it, set up for a sighting. |
| 4 | **Brown door, keyhole and jagged hole** (FF2) | In | A curiosity hook, plus an escape seeded early. | • A domestic door that stays locked.<br>• A keyhole close-up showing a tiny pale corridor with small brown stairs.<br>• A 1.2–1.8 m floor hole into a lower module, used in the chase. |
| 5 | **Crashed car in a wall** (FF2, ep. 13) | In | A landmark visible from rooms away; something from our world. | • A public-domain 1980s sedan model.<br>• Crumpled wall geometry; mould decals; a handprint smear.<br>• An open doorway beside it into a variant pocket. |
| 6 | **Cardboard greeter standee** (FF3, film) | In | A sound lure and a false person at the end of a hall: a natural scare that needs no entity. | • Original cutout art and a cassette-player prop.<br>• A self-recorded multilingual "hello" loop (check the licence before using any Golden Record audio).<br>• At the end of a 25–40 m straight hall; optional tripod camera. |
| 7 | **Staircase room** (FF1) | Off | Darkness done Kane's way: one bright subject the camcorder can expose for. | • A cream-toned domestic module reached through a floor hole.<br>• A single lit stair; a kitchen on one side, a closet with a dark hall on the other.<br>• A light switch with two baked states or a runtime light. |
| 8 | **White fire-exit hallway that loops back** (FF1) | Off | Canon. Turns the EXIT sign into a false exit early, while the true exit stays gated (§3.8). | • A white corridor module with strip lights.<br>• A "FIRE EXIT" door, a short stair, and a one-way door back into the yellow rooms. |
| 9 | **Sale-sign room** (*Everything Must Go*) | In | Repetition anxiety; echoes our own furniture-store opening. | • 6–12 hanging signs on wires with our store's slogan, some sunk into the floor.<br>• A pre-cut drywall patch revealing the "missing" sign and a mannequin hand. |
| 10 | **Mould wall with a seated hazmat body** (*Missing Persons*) | In | Landmark, lore, maybe an item. Mould thickening over 2–3 rooms works as a trail. | • A 3–4 m mould decal spreading up the wall and floor.<br>• A seated figure in a yellow suit; a dropped camera or tape. |
| 11 | **Household pocket with a trail to a nest** (FF2) | Off | A variant zone with its own lighting; guidance without arrows. | • Beige walls and small round ceiling lights.<br>• Bookshelves; a 0.4–0.6 m split level with a white banister.<br>• A drag-trail decal; a mouldy nest room with an original portrait. |
| 12 | **Tiled green pool room** (FF2) | Off | An escape route with a strong colour change and vertical travel. | Tile material, a still water plane, green strip lights, steel rungs, a narrow gap at the top. |
| 13 | **Pit room** (14D) | Off | An icon of the series; narrowness used as a set piece. | A grid of 1.2–1.8 m square voids, a far platform with a wooden door, optional planks. |
| 14 | **Half-wall gallery or arcade** (photo DSC00159; fan wiki; film) | In | See-over sightlines for glimpses of the entity and for orientation. | Modular half walls of 1.1–1.2 m with a wooden cap; optional arched partitions. Needs a separate sight raster (§5.4). |
| 15 | **Sunk furniture and a carpet hill** (*Static Dead End*, film) | In | Cheap, memorable waypoints. | A couch half-sunk into the floor; two chairs melded together; a 1–1.5 m carpet mound with one plastic chair on top. |
| 16 | **Hand-drawn wall map** (*Reunion*) | In | A map inside the world instead of a HUD; it can be truthful or subtly wrong. | A marker decal near the camp (§3.4, node 1). |
| 17 | **Christmas-tree room** (film) | Off | A dark room lit by coloured bulbs, which looks good through the VHS look. | Tree and presents props; 20–40 small baked lights with a runtime twinkle; optional pale seated figures. |
| 18 | **Intercom or radio song room** (FF3) | In/Off | A sound lure with a cost: leave it on and it draws the entity; turn it off and there is silence. | A ceiling speaker or desk radio; a dim room of books and junk; an original song; a rule that the sound attracts the entity. |
| 19 | **Forest-wallpaper room** (*Informational Video*) | Off | A canon variant that changes colour and material. | Original leaf-print paper; a wood floor; wheelbarrows (one stretched); a sledgehammer; a life-size house-front picture. |
| 20 | **"Wrong" architecture** (film) | In | Cheap curiosities that make doors meaningful again. | A doorway 1.5 m up a wall; a child-size door; a stair that ends at the ceiling; one "slightly too narrow" hallway (the authored narrow feature of User #1). |
| 21 | **(F) Office pocket with a window** (FF3 conference office) | Off (or In as a small pocket) | Grey-blue carpet tiles and cool troffers make a district edge; a window onto a red glow is a vista; a ringing desk phone is a safe beacon. | EXP §3.9: a 7.2 × 12 m room, a 4.8 × 1.2 m table, a 1.2 m-high window band; filing cabinets, whiteboards, CRT desks. |
| 22 | **(F) Classroom behind a cabinet** (FF3) | Off | An arrival "out of a cabinet"; a school bell as a sound landmark. | EXP §3.10: 8.4 × 9.6 m, ceiling 3.0 m; 20–24 chair-desks; a PA speaker; one cubby cabinet is the way out. |
| 23 | **(F) Playroom with the light-and-music switch** (FF3) | Off | One switch trades light for noise; the entity can flip it. | EXP §3.11: 7.2 × 9.6 m; a 0.6 m platform; a wall speaker; the switch. |

## 1.9 Still to check by watching (do not scrape)

- **FF1**
  - Is the staircase room home-like with a kitchen (TV Tropes extract), or industrial with a "chasm" [K3]?
  - Know Your Meme has him "thrown down a flight of stairs"; Wikipedia has a gap, a slope and a chute.
  - Were the arrows scratched or drawn?
- **FF2**
  - The stretched chairs and the couch room come only from a Fandom extract. **(F)** K2 confirms "oddly-proportioned chairs" and "a random couch"; only the word "stretched" (and "vertically") rests on the extract.
  - Is there a night-vision mode? Wikipedia's synopsis does not mention one. **(F)** Only a Fandom extract says so (EXP §1.2 row 3). RES §4 tags it [K] but names no source. Wikipedia, K2, K12 and K13 do not mention it. Treat it as unverified, and do not base the dark look on it.
- **FF3**
  - The intercom-song room, the cupboard entry and the couch-and-shelf block are Fandom extracts.
  - The house interior (kitchen, fish on the wall) is an IMDb extract.
- ***Informational Video***
  - Where does the music box play?
  - The Threshold's "ringing" is unverified.
- **Not found anywhere**
  - A ringing phone or wet carpet inside Kane's episodes. "Moist carpet" comes from the original 4chan post.
  - Published corridor widths or ceiling heights. All widths here are estimates.
- **Timestamps** are known only for FF1 (~8:29) and the in-world times in *Motion Detected*.
  - **(F)** K4 writes "around the 8:29 mark" but links t=506, i.e. 8:26.
  - **(F)** *Motion Detected*'s "3:53" is the in-world clock ("at 3:53 am, Camera 5 begins recording" [K4]), not a video time. EXP §1.8's `@03:53` misreads it. Wikipedia only says "the final clip" [K1].
  - Fan-wiki video times (EXP, [x]): FF1 @1:12 and @2:42–2:55; *Static Dead End* @3:58. §2.9 builds the beat sheets from these and from event order.
- **For Part 4**
  - Black level and noise in Room 14C and the FF3 dark room.
  - Beam shape (hotspot size, rings, colour).
  - Whether gain pumping is visible when the lights go out.

## 1.10 (F) Which "whole kitchen"? Candidates, and how Kane embeds domestic pieces

The user remembers "a whole kitchen" (整个厨房) appearing inside Level 0. Every candidate the sources describe is below. Minutes are not sourced for any of them; positions come from the order of events.

| Candidate | Tape · position | Present / missing | Surroundings | Scale | Sound, and what happens | Sources |
|---|---|---|---|---|---|---|
| **FF2 kitchen set** | FF2 (13:23). Before the locked door and the car, i.e. early [Est: first third]. | **Present:** "partial kitchen cabinets with an exhaust hood"; "oddly-proportioned chairs set at an equally oddly-proportioned table"; "a random couch" [K2]. A "small kitchen set" and "Virco chairs" in gallery file names [x, EXP §1.2].<br>**Missing:** the stove ("but no stove" [K2]). No fridge, sink or lighting change is reported. | "as she wanders the yellow rooms and corridors" [K2]: the yellow rooms continue around it. Ceiling and lights are not described anywhere. | "oddly-proportioned" [K2]; "furniture of abnormal dimensions" [K12]; "half-furnished and oddly elongated rooms" [K13]; "elongated furniture" [K1]. No numbers. | None reported. Nothing happens there. Next come "cavernous atriums and inexplicable ramps" [K12], then the door and the car. | K2, K12, K13, K1 |
| **FF2 "abandoned home"** | FF2, after the car | "hardwood floors stained with blood" [K12]; bookshelves; a split-level living area with a white banister [K2] | A separate zone through the doorway beside the car [K2] | — | The blood trail leads to the nest. The vines "come to life and begin chasing her back through the way she came" [K12]. | K2, K12 |
| **FF3 crawl-in nook** | FF3 (45:01), after the second skywalk [Est: second half] | A desk lamp, a wall lamp, a microwave, a couch | Off rooms with yellow floral wallpaper; reached by crawling through a tunnel | — | A rest | EXP §1.3 row 11 [x] |
| **FF3 house in a room** | FF3, "hours later" (near the end) | "walls, furniture, a creaky staircase" [K6]; "a messy kitchen" [K38, unverified] | "a room whose walls are painted like the sky" [K12]: not yellow | — | A man behind a wall says Ravi is trespassing; a rushing noise; silence [K1][K12] | K1, K6, K12, K38 |
| **FF3 Creaky Residence** | FF3, middle | A small ceilingless room, a creaky floor, a bathroom; an attic with a Guanyin statue | Inside the maze of rooms | — | Creaking floor | EXP §1.3 row 3 [x] |
| **FF1 staircase room** | FF1, after the first drop (middle) | "a kitchen to the right and closet door with a dark hallway to the left" [K16, x] | Dark; one lit stair. Wikipedia: "a house basement" (EXP §1.1) | — | The light switch toggling [K9] | K16, K9 |
| **Film dining room / kitchen** | Film (110 min), Mary's captivity, late | A dining room, three seated Still Lifes, a fridge (EXP §1.7, [P]) | Not described. K21, K22, K23 and K24 were checked, and none covers this set. | — | "Mary awakens tied to a chair in a space resembling a dining room"; the fridge holds "Kat's severed head" [K20] | K20, EXP |
| **Film: the characters' own furniture** | Film, throughout | "the architecture of Clark and Mary's lives", reconfigured into "abstract, distorted versions of the characters' environments" [K24]. (The article also names Mary's couch as a key piece, without saying where it appears.) | "many part-consumed by the carpet, the wall, or the ceiling" [K24]; "furniture sinking into the carpet" [K22] | "shrunken doors" [K30] | — | K24, K22, K30 |

**The 煤气灶 ("gas stove") lead.**
- Track 11 of Kane's *Backrooms (Original Score) Vol. 3* is 煤气灶 (7:42). The album came out on 17 Sep 2024 [K34], four days after FF3 (13 Sep 2024 [K1]).
- Bandcamp names no scene for any track, and no supporter comment mentions this one [K34].
- The album also holds "Still Life", "Still Life, Pt. 2" and "Do You Like Air Conditioning", which FF3 uses (§1.5, EXP §1.3). So it is FF3's score.
- [Inf] A Chinese title fits FF3's "Foreign Music Area", named after the music its speakers play, and the Guanyin statue next door (EXP §1.3, [x]). So the track is more likely in-world speaker music than a kitchen scene. **Unconfirmed.**
- [Inf] Vol. 2 (26 Jan 2023, after FF2) has "Old Objects in Quiet Rooms" (6:58) and "Hanging Frame" (6:14). The titles fit FF2's household objects and the nest's portrait. **Unconfirmed** [K42].

**Verdict**
- The only sourced kitchen *standing in the yellow rooms* is FF2's half-kitchen. Plan #1 and #3 (§1.8, §6.1) stay right for it.
- A "whole" kitchen with a fridge and a table is the film's dining room. No source places it among yellow rooms, and it is a captivity set with a reveal, not a curiosity.
- **Cheapest fix:** ask the user (§6.4).

**How Kane embeds domestic pieces** (each rule cites its evidence)
1. **No transition.** The pieces stand in ordinary yellow rooms and corridors [K2].
2. **Incomplete sets.** A hood without a stove [K2]; "half-furnished" rooms [K13].
3. **Wrong proportions, never quantified.** "oddly-proportioned", "abnormal dimensions", "elongated" [K2][K12][K13][K1]. Our 1.4–1.8× chair stretch is a design choice.
4. **Escalation.** Fixtures come first; a whole house comes later in the same tape (FF2 [K2]), or near the end (FF3 [K1]).
5. **The film's version is personal.** The pieces are copies from the protagonists' own lives, "part-consumed by the carpet, the wall, or the ceiling" [K24]. For us, the pieces should come from the operator's world: the furniture store's showroom (DV2 P).
6. **Unknown:** whether the troffers continue over the pieces, and whether any sound is attached. Check by watching (§1.9).

---

# Part 2 — Horror craft: principles, techniques, diagnosis  (User #3)

## 2.1 Bottom line

**Why ours feels stiff**
- **Floor triggers.** Every beat is a trigger tile on one fixed line. It fires the moment you step on it, wherever you are looking.
- **Over-announced.** Each beat is signalled through things a camcorder could never record:
  - a music stinger and a heartbeat loop;
  - VHS glitches;
  - UI hints;
  - a script-set fear value that shakes the camera.
- **No monster between beats.** The Tall One is despawned, so there is nothing to anticipate.
- **The note explains everything.** The camp note lays out the monster's rules before you meet it.
- **The chase is fixed.** It always happens, from the same place, and replays identically after a capture.

**What the best horror games do instead**
- A pacing director with real quiet phases [H1][H3].
- One systemic stalker that knows only roughly where you are, and backs off when a menace gauge fills [H3][H4].
- You hear it before you see it, from a body that is really there [H6][H16].
- Big reveals are timed to where the player is looking, and each is used once [H14][H19][H40].
- Failing changes the world instead of replaying it [H8][H11].

**Target shape for Level 0:** 15–25 min, 5–7 encounters with the entity, 1–2 optional chases plus the finale chase. If DV2's A1 runs longer, scale the CALM phases, not the number of scare types.
**(F) Cadence caps (§2.9):** most of those encounters must be minor (sounds, sags, glimpses). Allow at most one hard scare per ~7 min, none in the first quarter of the runtime, and at most one optional chase. Staging patterns and motion rules are in §2.10.

## 2.2 Research digest (what makes fear feel natural)

1. **Anticipation beats shock; less is more.**
   - Hitchcock's bomb under the table: suspense needs the audience to know the threat exists. Surprise lasts seconds, suspense lasts minutes. The exact wording of the quote is disputed [H41].
   - Jaws: the broken shark pushed Spielberg to "the less-you-see-the-more-you-get" (ext) [H42].
   - Thomas Grip: very little time is spent facing the horror; the dread is in what comes before. Amnesia's study scene had many jump scares. Cut to a few, spaced out, it made players *more* scared: "In horror, less is often more" [H7].
2. **Startle physiology** [H44].
   - Startle is exaggerated when a threat is already present (fear-potentiated startle).
   - A weak cue 30–480 ms before a loud event *reduces* the startle (prepulse inhibition). With more than about 500 ms of lead it tends to *increase* it.
   - Startle size falls with repetition (ext).
   - → Build dread first. Keep the last ~0.5 s before a scream clean: silence, not a soft pre-sound. Never repeat the same bang.
3. **Pop-outs sparingly.**
   - "Too many pop-out scares and the tension you've worked so hard to coil is prematurely released"; "boomy stingers with a lot of bass worked better than stingers with lots of treble" [H20].
   - Use any given scare pattern "once or twice a game" [H22].
4. **What players fear most.** Lynch & Martins (2015, n = 269): darkness, the unknown and disfigured humans; graphic realism increases fright [H45].
   - → Low-light picture quality *is* fear design. Muddy blacks and visible leaks break both realism and the fear of darkness (Part 4).
5. **Pacing in spikes and valleys.** Left 4 Dead's AI Director (Booth, GDC 2009 slides) [H1]:
   - Per-survivor **intensity** goes up when the survivor is:
     - injured (in proportion to damage);
     - incapacitated;
     - pulled off a ledge;
     - near an enemy that dies (more the closer it was).
   - Intensity decays toward zero, but not while enemies are attacking.
   - **Cycle:**
     - *Build Up* to the peak threshold;
     - *Sustain Peak* 3–5 s;
     - *Peak Fade*;
     - *Relax* 30–45 s, or until the team has travelled far enough.
   - **Spawning:** mobs every 90–180 s, "behind" the team; specials only in areas no survivor can see.
   - "Algorithm adjusts pacing, not difficulty."
   - Modelled on Counter-Strike: "Constant, unchanging combat is fatiguing; long periods of inactivity are boring."
   - **Dramatic anticipation** [H2]:
     - "Set up moments where event X implies interesting event Y after a short delay."
     - The Witch's "sobbing in the distance creates anticipation, particularly when her position is unknown."
     - The Tank: distant yelling and pounding footsteps.
6. **Menace gauge and overexposure.**
   - Alien: Isolation's gauge rises when the alien is close, faster when heard, faster still when seen. At the threshold the alien goes "backstage" (into the vents) for a while. Designers tune cooldowns, time to peak, and menaces per front-stage sequence [H3][H4].
   - Overexposure: "By the 300th time I dived under a table or into a locker, I wasn't scared anymore — I was annoyed" [H5].
   - The back half needs "new challenges or situations … not about throwing more combat at them" [H24]. Every build-up needs a release [H23].
7. **A systemic stalker, not scripts.**
   - **Alien: Isolation** [H3][H4][H5]:
     - **Two tiers.** The director always knows where you are but only "advises it to head towards your general [area]"; the alien must find you with its own senses.
     - **Learning.** 100+ behaviour-tree nodes; some unlock after you escape repeatedly with the same trick, giving an "illusion that the creature is learning". Unlocks are not tied to deaths.
     - **Search.** It checks nearby points in a deliberately suboptimal order.
     - **No unfair ambushes, no scripted jump scares.** Unfair ambush spots are blocked. Only two teleports in the whole campaign, both for cutscenes.
     - **Senses.** Four sight cones; detection builds up over time.
     - **Tracker.** The motion tracker cannot see still targets, and its beeping attracts the alien.
     - Gary Napper: "if the Alien was scripted, you'd see the same behaviour."
     - **Audio (ext) [H6]:** the alien is physically simulated in the vents, so you can trust what you hear; audio gives distance and whether it is in the vents or on your level; because it isn't scripted, you never feel fully safe.
   - **RE2 remake's Mr. X** [H16]: footsteps and music grow with proximity; there is only one of him. **(F) Checked:** "moving at about four times his standard walk speed when he was not visible to the player", from an independent level designer's noclip investigation cited by Wikipedia, which also found that he "did not 'cheat' by using teleportation" [H16].
   - **Amnesia: The Bunker** [H13]: one ever-present Beast and few scripted moments. When the generator's fuel runs out the base goes dark and the Beast "will actively hunt". Light scares it; the dynamo flashlight is noisy.
   - **Lethal Company's Bracken** [H27] "stalks its prey before snapping its neck, but runs away when spotted."
   - **SOMA** [H10][H11]:
     - Each monster type has different rules: punished for looking, reacting to speed, to sound, or one that will "just stand and stare at you for a while".
     - Few appearances per type; unpredictable damage.
     - Ambiguous monsters were ignored by testers, so they were polarised into "really docile or pretty aggressive". Too mechanical and they become gameplay objects; too random and they become "an annoyance".
   - **Penumbra's dogs** could not reach a player standing on a box; once players found that out, the dogs stopped being threats. "The world must feel real" [H7].
8. **Sound before sight; silence as a signal.**
   - Silent Hill's radio bursts static near creatures. Yamaoka: "selecting moments of silence is another way of producing sound" [H15].
   - Dead Space puts a "fear emitter" with up to four music layers, chosen by distance, on every enemy and on some spots. A "creepy ambi-patch" drifts small sounds through space so the ambience never repeats. Don Veca on the gaps: "that's when there is nothing there" [H17].
   - Darkwood: "seeing (or hearing) objects move without knowing what caused the motion (or sound) was eerily appealing" [H18].
   - Amnesia's Let's Play viewers reacted strongly to "a vague footstep" [H7].
   - Kane: long quiet wandering under the hum, then dead silence, a scream and a charge [RES §3–5].
9. **Ambiguity, gaze, things that change when you look away.**
   - **P.T.** [H14]: walk and zoom only. Lisa is "tethered directly behind the protagonist away from the direction he is looking"; scares fire on camera turns.
   - **Layers of Fear** [H19]:
     - "We used lighting or sounds to entice the player into triggering those effects."
     - The house changes behind you.
     - "We left hints like 'don't look back' knowing that almost every player will do just the opposite."
   - **Perception hacks** [H20]: objects moving while unobserved are "most effective when used infrequently"; leave negative space.
   - **Gaze triggers.** Valve's `trigger_look` fires after a set look time inside a field-of-view threshold (ext) [H40].
   - **Look-away monsters:**
     - SCP-173 moves only when unseen [H33];
     - Slender: TV-noise distortion is the tell; you "must actively look away" [H32];
     - Marble Hornets: tearing and audio distortion when the Operator appears [H39].
   - **The Exit 8** [H26]:
     - Anomalies in a realistic, looping corridor; "borderline horror" with no deaths.
     - Platform 8 added an anomaly "that moves when it is discovered".
     - An anomaly where the lights go out and a chaser appears was cut as "too difficult".
     - A warning sign was added because one anomaly felt "a little mean-spirited".
   - **Iron Lung**: only occasional photos, so you interpret vague shapes [H35] (?).
10. **False alarms, trust and betrayal, voice mimicry.**
    - The "Lewton bus" (Cat People, 1942): quiet suspense broken by a harmless, loud bus [H43].
    - **FAITH** [H21]:
      - "Earn the player's trust, so you can shatter it." One random tree demon makes players distrust every tree.
      - Tell players what will happen, "not telling them when, how, or where".
      - Spawn points move after repeated deaths.
    - Lethal Company's **Skinwalkers** mod replays players' exact voice-chat clips through monsters (ext) [H27].
    - Kane's Lifeform mimics "Hello?" and pleas, sometimes reversed, to lure prey into dead ends [RES §3].
    - → The horror is an **exact copy of something you heard earlier**.
11. **The player's own tools.**
    - **Outlast** [H29]: night vision drains scarce batteries; the image flickers before a battery dies (ext); you can look back while running (Outlast 2, ext).
    - **Light against safety:**
      - Silent Hill: flashlight off is darker, but fewer monsters find you [H15].
      - Alien's tracker trades information for noise [H5].
      - The Bunker's dynamo is noisy [H13].
    - **Cameras that pull you toward danger:**
      - Fatal Frame: most damage when the ghost is very close [H30].
      - Content Warning: views scale with the danger filmed [H31].
      - Blair Witch (2019): rewinding found tapes changes the world (ext) [H37].
    - **Your body and voice:**
      - Phasmophobia ghosts react to speech; lights flicker and electronics fail near them [H28].
      - The Backrooms 1998's monster hears your microphone [H46].
      - Until Dawn: "Don't Move" (ext) [H38].
    - **A character who reacts.** SOMA's silent protagonist distanced players; a reacting character makes it personal [H7]. → Our operator breathes and gasps; he does not narrate.
12. **First encounters.**
    - Pyramid Head is first seen standing still at the far end of a hallway; the closet scene, where bullets do nothing, comes later [H15].
    - The Cursed Forest's chase failed because the monster had never been shown as a threat [H22].
    - → **Order:** hear it far away → evidence → see it at a distance, safely → see what it does → a near miss → the chase.
13. **Fair chases** [H22][H8].
    - SOMA lets you walk the route first: "if the player keeps moving forward, they will most likely succeed."
    - Amnesia's water chase has two converging choice points: "uninformed and ultimately meaningless choices under pressure."
    - Barricades and doors trade time for space.
    - Grip: chases should feel like nightmares, "running and not going anywhere."
    - Kane: it runs at about its victim's speed [RES §3]. **(F)** RES gives no source for this, and none was found. Treat it as our design choice, not canon.
14. **Failure without repetition.**
    - Grip: trial and error ruins horror; replay drains impact and "threatens to expose the machinery behind the game" [H8]. Amnesia replaced death with waking up into different events.
    - SOMA: you black out and wake at the same spot with the monster nearby; only the final death sends you to a checkpoint (ext) [H11].
    - Alien's unlocks ignore deaths [H3]. FAITH moves spawns [H21].
15. **Stories of earlier victims.**
    - Grip: "A big part of horror takes place inside a player's head" [H7].
    - RE7's found VHS tapes were "a new angle" (Nakanishi, ext) [H36].
    - FF2 ends on NO SIGNAL, then pulls back to the TV and VCR [K2].
16. **What other Backrooms games got wrong.**
    - The Backrooms 1998: "frequent and excessively loud jumpscares quickly ruined the spooky atmosphere"; "there's little build-up of tension between each one"; hints reduce tension (ext) [H46].
    - Escape the Backrooms: scares "often with no audio warning or visual build-up"; AI called predictable or inconsistent; monsters chase through walls (ext) [H47].

## 2.3 Diagnosis: why our beats feel forced (code, HEAD line numbers)

| # | What happens now | Where | Why it reads as forced | HEAD status |
|---|---|---|---|---|
| 1 | Every beat is a proximity tile (radius 1.6–3 m) at a fixed fraction of one route:<br>• howl at 25% of the rope;<br>• sighting somewhere in 35–85%;<br>• blackout at 22% of the next leg;<br>• voice at 48%;<br>• footsteps at 72%;<br>• then the chase.<br>Each fires the instant you enter it. | `place_features.py:320–412`; `chapter1.js:162–253` | A metronome, identical every play, firing whatever you look at. Players learn "walking is safe until the next trigger". Contrast:<br>• L4D's random intervals [H1];<br>• Alien's lack of scripted scares [H3];<br>• Doom 3's monster closets, which became predictable [H25]. | open |
| 2 | The entity is despawned between beats. The `'stalk'` state is never entered. | `tallone.js:266`; `chapter1.js:309, 314` | No ambient threat, nothing to anticipate. | open |
| 3 | Over-announced:<br>• stinger + fear=1 + shake on sighting;<br>• lights flicker around the entity at spawn;<br>• lights flicker **at the player** for a howl 38 m away;<br>• glitch + audio duck + fear=1 + shake + clearing a hint at chase start;<br>• heartbeat loop for ~17–20 s after any fear ≥ 0.17 (fear decays 0.05/s). | `chapter1.js:294–296`, `:180`, `:170`, `:357–365`; `soundscape.js:110–111` | Signals a camcorder could not record. The game panics before the player does. Kane's pattern is silence, then a scream [H7][H46]. | open |
| 4 | The stinger fires on the first frame the entity is inside ±0.92 of the screen with line of sight, however small or dark it is. | `chapter1.js:290`; `game.js:481–486` | The music "sees" it before the player does, and points at it. | open |
| 5 | Sounds with no body:<br>• six footsteps approach in a line, then a rattle, and nothing is there;<br>• a whisper 1.2 m behind the camera with no source;<br>• a bang at a fixed world offset (+20, −14 m). | `chapter1.js:229–243`, `:224`, `:225` | Players test the world. Finding nothing behind a sound exposes the machinery [H7][H8]. | open |
| 6 | The sighting is a pose:<br>• the entity spawns already visible at the end of the hall, facing you;<br>• it walks off 1.7 s after being seen;<br>• it is despawned 0.8 s after leaving view;<br>• it ignores zoom and approach. | `chapter1.js:178`, `:299`, `:306–311` | A statue on rails. Compare:<br>• Pyramid Head's stand [H15];<br>• the Bracken, which flees when spotted [H27];<br>• Platform 8's anomaly, which moves when found [H26]. | open |
| 7 | `lights.blackout(p.x, p.z, 36, 8)` starts the wave *at the player*, so the panel above you dies first. Then a UI hint, "F camera light". | `chapter1.js:197`, `:204–205` | No anticipation [H2]; the UI breaks the moment. | open |
| 8 | The camp note front-loads every rule:<br>• callers aren't us;<br>• it copies voices;<br>• it can't fit through cracks;<br>• turn corners;<br>• it sees the light. | `strings.js:53` (`camp_note`) | The monster is explained before you meet it, and the climax mechanic is spoiled. "Keep it vague" [H7]; negative space [H20]; "what, not when" [H21]. | open (6b5d918 only adds the door line) |
| 9 | The chase always happens:<br>• the entity spawns ~13 m behind you, out of sight;<br>• it is forced to start after 0.9 s, even unseen;<br>• speed bands: > 10 m away **5.0 m/s**, 6–10 m 3.75, closer 3.15–3.45, against the player's 3.6 m/s sprint;<br>• it hears a running player within 24 m without line of sight. | `chapter1.js:319–331`, `:375`; `tallone.js:204, 217–223`; `player.js:10` | A scream from nowhere, and catch-up that feels like cheating (cf. [H47]). RES says it runs at its victim's speed (**(F)** unsourced). | open |
| 10 | Capture → rewind → the *identical* chase restarts 2.2 s after respawn. After two captures:<br>• UI hint "SHIFT RUN. FOLLOW THE BLUE TAPE TO THE CRACK";<br>• speed ×0.88 (×0.8 after three). | `chapter1.js:478–486`, `:349` | Trial and error [H8]. The visible hint breaks the fiction. The speed assist is good, but it should be invisible. | open |
| 11 | Script-set `fear` drives camera sway, breathing and heartbeat even when the player saw nothing. | `game.js:574`; `player.js:236, 257` | Forced panic: the body reacts to the script, not the screen. | open |
| 12 | The exit door worked at any time. | `chapter1.js:520–533` | The whole arc was optional. | **fixed before the blackout** (6b5d918); see §3.8 for after it |
| 13 | A distant bang or creak every 35–85 s, unrelated to the entity. | `soundscape.js:112–123` | It becomes wallpaper and never pays off. | open |

## 2.4 Redesign: rules and systems for the Tall One

### Seven rules for natural fear
1. **Causality.** Every cue has an in-world source the camera mic or lens could record. No stinger, heartbeat or UI hint during scares.
2. **Consistency.**
   - During an encounter, the tells always mean the entity.
   - It is never spawned or despawned while it could be seen. Spawn only when it is out of view, > 15 m away by path and with line of sight blocked.
   - Every sound it makes comes from its real position.
3. **Contingency.** Events depend on gaze, position, light, noise, phase and history. Never on "stepped on tile X".
4. **Uncertainty.**
   - Timing and placement are random within designer bounds (L4D's "structured unpredictability" [H1]).
   - In calm phases, 15–25% of tells are innocent look-alikes.
   - Notes stay vague.
5. **Scarcity and rhythm.**
   - Long calm stretches.
   - At most one encounter every ~2–3 min.
   - A guaranteed recovery phase after every peak.
   - Each scare type used at most twice.
6. **Escalation.** New situations each act; behaviours unlock. No scare repeats, even after a rewind.
7. **Fairness.**
   - A chase starts only where an escape exists that the player has already walked or seen.
   - The entity is always seen or heard before it can catch you.
   - Failing changes the world.

### S1. Director (L4D cycle [H1] + Alien's menace gauge [H3][H4])

| Phase | Duration | Allowed | Exit |
|---|---|---|---|
| CALM | 90–240 s (the first ≥ 150 s) | Ambience, innocent anomalies, guidance | Timer done **and** progress gate met |
| UNEASE | 60–150 s | 2–4 small actions, 15–40 s apart (random) | → CONTACT when a valid staging opportunity exists; on timeout, a sound-only encounter |
| CONTACT | ≤ 60 s (a chase ≤ 40 s) | One encounter action from the current stage | Resolved, or intensity ≥ 0.85 for 4–8 s → the entity withdraws |
| AFTERMATH | 60–120 s (min 45 s), or 40 m of progress | No entity actions; lights steady, hum returns; ideally lands on a discovery | → CALM |

- **Intensity I** goes up by:
  - +0.30 when the player first *notices* the entity (S4), then +0.08/s while it is noticed and within 20 m;
  - +0.10 per entity sound within 15 m;
  - +0.25 per mimic call;
  - +0.15 when the blackout wave reaches the player;
  - +0.5 at chase start, then +0.15/s while it is within 10 m;
  - a capture sets I to 1.0;
  - +0.005/s in the dark with the lamp off.
- **Decay:** −0.03/s, only while no entity is within 20 m by path and no chase is running.
- **Lost-player rule.** After 150 s without progress (no drop in path distance to the goal and no new landmark), no scares fire. The director raises guidance instead: the TV louder, a lit stretch of rope, a line of lights toward the route. Visage's developers: "there's a limit to a player's patience" [H34]. Ties to §3.7.

**Scare actions ("verbs")**

| Action | Stage ≥ | Phase | Cooldown | Max | Preconditions |
|---|---|---|---|---|---|
| Distant entity sound (howl, rattle) | 0 | UNEASE | 90 s | 3 | Played at the entity's real backstage position, ≥ 35 m, muffled. No flicker at the player. |
| Innocent anomaly (Exit 8-style) | 0 | CALM / UNEASE | 120 s | 4 | An odd prop or a bad tube. |
| Rope tug | 0 | UNEASE | — | 1 | Player within 2 m of the rope, segment in view (≤ 25° off centre). |
| Look-away change | 1 | UNEASE | 150 s | 3 | Target out of view ≥ 2 s, > 6 m away, on screen ≥ 1 s before. Examples: a light behind you has died; a tile lies on the floor; the rope has been dragged into a side room. |
| End-of-hall watch (first sighting) | 0→1 | CONTACT | — | 1 (+1 retry if unnoticed) | Beat B4 in §2.5. |
| Junction crossing (a glimpse) | 1 | UNEASE / CONTACT | 180 s | 2 | Junction 14–28 m away, 15–35° off centre. The crossing lasts 0.6–1.2 s and it keeps walking. |
| Light-sag trail | 1 | UNEASE | 120 s | 3 | It walks through distant lit halls 25–35 m away; only the lights sagging along its path are seen. |
| Parallel footsteps | 1 | UNEASE | — | 1 | A corridor beside yours, 3–6 m away. It really walks there, matching your steps with a 0.25–0.45 s lag. It stops 0.3–0.6 s after you stop, then takes one more step after 3 s of stillness. |
| Mimic call | 2 (only after Dan's real voice has been heard) | UNEASE / CONTACT | 90 s | 3 | See S5. |
| Blackout wave | 1→2 | CONTACT | — | 1 + finale | Player inside the dark sector, which must have loops. |
| Stalk (front stage, menace-gauged) | 2 | CONTACT | — | — | Dark sector. |
| Near-miss pass | 2 | CONTACT | — | 2 | Player still or crouched, lamp off, awareness < 0.5. Its path passes within 3–6 m. |
| Corner ambush | 2 | CONTACT | 180 s | 2 | A corner on the predicted path. It must be visible from ≥ 4 m before it can reach you; never at corners marked unfair [H3]. |
| Turn-around reveal | 2 | CONTACT | — | 1 | Player still ≥ 3 s in the dark. It stands 5–7 m behind, docile for 1.5–2 s; it leaves if you back away (a fair P.T. [H14]). |
| Chase | 2 | CONTACT | 240 s | 2 + finale | See S7. |
| Hunt (finale) | 3 | CONTACT | — | 1 | Progress gate. |
| Guidance boost | any | CALM / AFTERMATH | — | ∞ | Lost-player rule. |

### S2. Tall One brain
- **Backstage mode** (not rendered; simulated on the nav graph).
  - Always ≥ 25 m by path from the player and never in line of sight.
  - Off-screen catch-up up to 3.0 m/s, only when > 25 m away and occluded (Mr. X precedent [H16]; **(F)** verified: about 4× walk speed while unseen, never a teleport).
  - Every 10–20 s the director sends it the player's position plus a random error: **18 m** in UNEASE, **8 m** in CONTACT, **3 m** in the finale ("general area" [H3]).
- **Frontstage mode.**
  - Physical movement only; no teleport while it could be seen ([H3]: two teleports in a whole campaign).
  - It searches 3–5 nearby points in a shuffled, slightly wrong order [H3].
- **Awareness A (0–1.2)**, accumulated over time [H4]. Base time to reach 1.0 (player lit, walking, inside its 70° primary cone):

| Distance | 4 m | 10 m | 20 m | 30 m |
|---|---|---|---|---|
| Time to detect | 0.6 s | 1.5 s | 3 s | 5 s |

  - Multipliers on that time:
    - lamp on and toward it ×0.5 (seen to 34 m, as `tallone.js:154` does now);
    - dark, lamp off ×5 (range 9 m, as now);
    - running ×0.5;
    - crouched and still ×4;
    - its 140° peripheral cone ×3.
  - Inside 1.5 m it senses you in any direction. Decay −0.25/s.
  - **A ≥ 0.45:** it turns its head and walks toward the point (investigate).
  - **A ≥ 1.0:** at stage ≥ 2 during CONTACT it starts a chase; otherwise it leaves (docile at stages 0–1, following SOMA's polarisation [H10]).
- **Hearing ranges:**
  - running footsteps 24 m (as `tallone.js:204`);
  - walking 6 m;
  - crouching 1.5 m;
  - heavy breathing after a sprint 5 m;
  - lamp click 5 m and zoom motor 3 m (Alien's tracker trade-off [H5]).
- **Menace gauge M** (director side) [H3][H4]:
  - +1/s within 12 m by path; +2/s while noticed; +0.5/s within 20 m and audible.
  - Threshold 10 in UNEASE, 16 in CONTACT, off in the finale.
  - At the threshold it withdraws to ≥ 35 m and stays backstage 60–120 s; M decays 0.5/s.
  - At most 3 encounters per front-stage stretch.
- **Unlock ladder** (tied to progress, never to deaths [H3]):
  - **Stage 0:** distant wandering only.
  - **Stage 1** (after the sighting): watch, cross, leave. It freezes 0.5–1.5 s when the lamp hits it, then retreats (Bracken [H27]).
  - **Stage 2** (after the blackout): stalk, mimic, investigate, ambush, chase.
  - **Stage 3** (finale): hunt; the lamp no longer freezes it ("turn mechanics against the player" [H21]).
- **Body language** as in DES §5: jerky motion, freezes, finger drag. **(F)** Motion rules (stillness ratio, speed changes, gait, screen time) are in §2.10.

### S3. Physical tells (always true during CONTACT; innocent look-alikes in calm phases)
1. **Light sag.** Fixtures within 4.8 m (about two panels) drop to 0.5–0.75 of baked brightness with 8–15 Hz flutter, and recover 1.5–3 s after it passes.
   - Seen from afar, a sag travelling along a hall reads as "something is walking there".
   - The hum follows for free, because hum-slot gain already scales with fixture brightness (`soundscape.js`).
   - Needs `lightfield.sag(x, z, r, amount, hold)` using `target` (`setFixture`, `lightfield.js:393`).
2. **Silence.** Building HVAC hum −6 dB within 15 m of it, −12 dB within 6 m. "Dead silence" then means it is close.
3. **Real footsteps and rattle** from its actual position through the existing occlusion low-pass (`tallone.js:315–319`). They stop when it stops.
4. **Camera interference** (unlocks after the first close encounter), precedents [H32][H39]:
   - within 8 m: sensor noise +0.15;
   - within 4 m: noise +0.4 and tracking jitter 0.15;
   - within 2 m: mic crackle.
5. **Autofocus.** It already locks onto the entity when on screen (`game.js:523`). AF hunting toward something nearer in an "empty" dark hall is an early tell. Part 4 P2 adds slow, hunting AF in low light.

### S4. Gaze utilities
- `viewAngle(p)`: the angle between the camera forward vector and point p.
- `apparentPx = 480·h / (2·d·tan(vFOV/2))`, adjusted for zoom (vFOV 52°, `game.js:39`).
- **`noticed`** requires all of these, accumulated for ≥ 0.35 s:
  - inside the frustum and less than half the horizontal FOV off centre;
  - line of sight clear;
  - apparentPx ≥ 18;
  - lit ≥ 0.3, or within 8° of the lamp beam.
- `lookAt(p, 10°, 0.5 s)`: the equivalent of Valve's `trigger_look` [H40].
- `offscreen`: more than half the horizontal FOV + 15° off centre, or line of sight blocked.

### S5. Mimicry (Kane [RES §3] + Skinwalkers [H27])
- **Vocabulary.** 3–5 lines from Dan (and M.) that the player first hears as *real* recordings, on the camp radio and Dan's tape. The entity later replays the *exact* clips, with the same tape hiss, in random order; optionally with a reversed tail or −3% pitch.
- **Source.** A dead-end side room 6–14 m away by path, off the route, with no line of sight (`place_features.py` can already find such cells). It fires only while the player faces > 60° away from the room, so the sound pulls the gaze [H19].
- **On approach** (within 6 m) the voice stops. After 2–4 s of silence:
  - 60%: nothing;
  - 20%: one knock inside the wall;
  - 20%, once only: it stands 5–7 m inside the dark room, docile if you back away within 2 s.
- **Finale betrayal.** One fake TV or radio source plays from a wrong direction and stops within 8 m, while the real one keeps playing, so navigation never breaks [H21].
- **Delete** the sourceless whisper and bang (`chapter1.js:224–225`).

### S6. Darkness, lamp, battery
- **Blackout wave.** It starts 30–40 m away and travels toward the player at 6–8 m/s; `blackout(originX, originZ, r, speed)` already takes an origin and speed (`lightfield.js:401`). You hear the clunks approach, the panel above you dies last, then 1–2 s of silence.
- **Lamp hint.** Show "F camera light" only if F has not been pressed within 20 s, and never during an encounter.
- **Battery.**
  - About 300–420 s of lamp for the chapter, with a spare battery in Dan's pocket as an exploration reward.
  - The low-battery flicker below 15% already exists (Outlast precedent [H29]).
- **The core trade-off.** Lamp off: hidden but blind. Lamp on: it sees you at 34 m [H15].
- **Requirement for Part 4.** Darkness stays readable, with silhouettes against distant lit zones. Never flat black or blotchy, never leaking [H45][H7].

### S7. Chases
- **When.** Only during CONTACT at stage ≥ 2, when awareness reaches 1 with line of sight at 8–25 m; or in the finale hunt.
- **Fairness gate.** A crack or a loop must be within 40 m by path, **and** the player must have walked it or seen it (on Dan's tape, §3.4) [H22]. Otherwise the entity investigates instead.
- **Start.** It freezes 0.6–1.0 s; lights sag around it; hum and HVAC duck. Then a bass-heavy scream *while it is visible*, after ≥ 0.6 s of silence ([H44] prepulse inhibition; bass beats treble [H20]).
- **Speed.**
  - On screen and within 12 m: 3.3–3.45 m/s (0.92–0.96 of the 3.6 m/s sprint).
  - Up to 4.2 m/s only beyond 12 m **and** occluded. **Remove the 5.0 m/s band** (`tallone.js:219`).
  - Player sprint 9–10 s with 6 s recovery (code: 12 s and 6 s, `player.js:100, 110`; DES says ~7 s). A diegetic gasp below 25% stamina warns the player.
- **It loses you when:**
  - line of sight has been broken ≥ 4 s and you are ≥ 10 m away by path (code: 6 s and 12 m, `tallone.js:227`); or
  - you get through a crack (keep the reach-through and scream); or
  - 40 s have passed (code: 50 s, `chapter1.js:350`).
- **Then it searches** for 8–15 s, passing within 3–6 m of a still, dark player (the near miss), and leaves.
- **Glance back.** Hold Q: the camera swings ~150° back on a spring while you keep running (Outlast 2 [H29]). This is the found-footage shot of it behind you.
- **Narrow passages.** Cracks are rare and readable: light behind them, Dan's marks. Ordinary doorways are normal width, so narrow ones read as special (User #1, Part 5).

### S8. Failure that changes the world
- **First capture in the chapter: knock-down, no rewind** [H8][H11].
  - The camera falls on its side and films the entity's legs walking away (Kane's dropped camera).
  - 4–6 s of black and noise; the tape counter jumps.
  - Tracking damage stays for the rest of the chapter.
  - You wake near the same spot. The entity stays backstage ≥ 120 s, and the director forces AFTERMATH.
- **Later captures: rewind** (keep the VCR idea), but:
  - (a) re-roll the entity's position, the next encounter type and its timing (±40%);
  - (b) consume one-time beats already *noticed* and replace them with echoes (§2.6);
  - (c) optional: on rewind, play the last ~8 s backwards from a ring buffer (192×144 at 10 fps ≈ 9 MB), so what was behind you becomes visible (Blair Witch tapes [H37]);
  - (d) after 2 captures in one section, an invisible assist: awareness −25%, chase speed −8% (FAITH [H21]). Replaces the visible hint at `chapter1.js:486`; keeps the existing `gentle` idea (`:349`).

### S9. Audio and camera mix
- **Remove:** the sighting stinger (`chapter1.js:294`); the heartbeat (`soundscape.js:37, 109–111`); the chase-start glitch (`chapter1.js:359–360`); the howl flicker at the player (`:170`); script-set `fear = 1`.
- **Breathing** is driven by real exertion and real threat (distance, noticed, chase). One sharp inhale per encounter when `noticed` fires; no spoken lines [H7].
- **Glitches** only for physical causes: falls, impacts, the near-field interference tell, tape damage.
- **Capture:** the scream, mic clipping and a thud. At most one bass "boom".
- **Ambience:**
  - every 60–150 s, from 8–12 sound types;
  - while the entity is backstage within 40 m, 25% of them come from its real position;
  - pitch and volume drift (Dead Space ambi-patch [H17]).
- **Before every encounter:** 1–3 s of hum drop.

### S10. Story hooks
- **Rewrite the camp note.** Keep "follow the line", "Dan went ahead" and one cryptic rule ("if someone calls, don't answer").
- **Spread the other rules as Dan's scrawls, placed after the player has experienced them:**
  - "IT CAN'T FIT" beside a crack with drag marks;
  - "LIGHTS GO DIM WHEN IT'S CLOSE" after ≥ 2 sags have been seen.
- **Exit gating.** At HEAD the maglock already holds until the blackout. Extend it to the sealed-pocket rule in §3.8. Dan's line "dead without power" fits the HEAD maglock story.
- **Optional.**
  - A **footage log** on the end card: seconds of footage of the subject with zoom ≥ 0.5 (Fatal Frame and Content Warning [H30][H31]).
  - An opt-in, local-only **microphone** for which loud speech is heard within 6 m [H28][H46].

## 2.5 Beat sheet (horror pass; §6.2 merges it with the guidance chain)
Times are targets. Every beat fires on conditions, never on a tile.

| Act | Beat | Content |
|---|---|---|
| I Arrival 0:00–4:00 | B0 Wake | Keep the current intro. |
| | B1 Baseline (CALM) | • Hum and rope teach what is normal; the radio leads to the camp.<br>• One innocent anomaly around 1:30 (a panel humming at a different pitch).<br>• No entity. |
| II The line 4:00–10:00 | B2 Camp | Rewritten note. Checkpoint. |
| | B3 Unease on the rope | Starts after ≥ 45 s of following the rope:<br>• a distant howl from the entity's real direction;<br>• **rope tug**: a segment 5–8 m ahead jerks 4–8 cm toward the far end with a scrape, in view (something is on the other end);<br>• one look-away change. |
| | B4 First sighting (7–10 min; stage 0→1; **(F)** in general ≥ 25–35% of the planned runtime, §2.9) | **Needs:** a straight hall ≥ 18 m with a side opening at the far end, and the player looking down it (≤ 12° off centre) for 0.5 s.<br>**Staging:**<br>• it steps out of the side opening at 16–24 m and stands still;<br>• if zoom > 0.6 for 1 s, it tilts toward the camera;<br>• the lights around it sag (the first tell);<br>• the operator inhales sharply; no stinger.<br>**Exit:** it steps back out sideways when the player looks away ≥ 0.6 s, comes within 12 m, or after 5–8 s. It walks away; it never vanishes.<br>**Fallbacks:** if unnoticed within 6 s it leaves and one retry is allowed; with no valid hall within 90 s, use a junction crossing. |
| III Cut 10:00–14:00 | B5 The cut | • The rope end is cut, with drag marks into the first crack.<br>• Squeezing through, in calm, teaches the crack before any chase [H22].<br>• Behind it: Dan's camcorder and a spare battery.<br>• Dan's tape: his voice lines, the mimic's vocabulary; his last footage shows the Tall One taking him (where it plays: §6.2).<br>• AFTERMATH. Checkpoint. |
| | B6 Tells start (UNEASE, stage 1→2) | • A light-sag trail in the distance.<br>• Parallel footsteps behind a wall.<br>• A first mimic call with Dan's *exact* line from a dead-end room; random outcome on approach.<br>• The "LIGHTS GO DIM" scrawl. |
| IV Lights out 14:00–20:00 | B7 Blackout wave | The player is inside the looped dark sector (≥ 2 cracks). The wave travels toward the player. Stage → 2. |
| | B8 Stalked in the dark | Menace-gauged:<br>• stalking at 12–20 m, out of sight;<br>• mimic calls;<br>• a near-miss pass if the player stays still;<br>• at most one corner ambush and one turn-around reveal;<br>• a short chase only if detected, escaping via a crack or loop.<br>Checkpoint "dark" after the first near miss or mimic. |
| | B9 Relief | Leaving the dark sector: lights restart panel by panel in a wave *from the exit side* (light as guidance), and the EXIT glow shows red in the distance. |
| V Run 20:00–24:00 | B10 Finale (stage 3) | • Hum drop → lights die in a line behind you, approaching → footsteps → ≥ 0.6 s of silence → a scream once in line of sight.<br>• The chase runs on a route already walked, with a loop and a crack.<br>• It reaches through the crack; the powered door opens; end. |

A fast player takes ~12 min. Lost players are capped by the lost-player rule.

## 2.6 After a rewind: never the same scare twice

| Beat already *noticed* | What replaces it on replay |
|---|---|
| Sighting | An empty hall, but the far lights are sagging |
| Rope tug | The rope lies slack |
| Mimic | A different line from a different room |
| Parallel footsteps | A single knock |
| Chase | The entity starts backstage with a hint error of 6–10 m; first contact is by sound; a chase only if it detects you |

Log every event signature (action + position bucket + timing bucket). Assert that no signature repeats within one playthrough.

## 2.7 Code change map
- **`chapter1.js`**
  - Replace the `near()` tile triggers (`:162–253`) with `Director.update` plus beat cards. Each card has: stage, phase, `pre()`, `stage()`, `echo()`, and `consumed` / `noticed` flags.
  - Delete `:170, 180, 204–205, 224–225, 229–243, 294–296, 359–361, 375 (forced start), 478–486 (identical replay and hint)`.
  - `restoreCheckpoint`: re-roll, echo, invisible assist.
- **`tallone.js`**
  - Add a backstage sim and the states `watch`, `cross`, `stalk`, `investigate`, `ambush`, `mimic`, `hunt`.
  - An awareness accumulator (`canSee` stays as the line-of-sight test).
  - A per-frame light-sag request.
  - The new speed band, and the off-screen catch-up rule.
- **`lightfield.js`:** `sag()` with partial `target` and flutter; wave origin as a parameter (it already is).
- **`soundscape.js`:**
  - Remove the heartbeat.
  - Breathing driven by threat and exertion.
  - HVAC duck near the entity.
  - Ambience scheduler.
- **`game.js` / renderer:** gaze helpers (S4); glance-back input; the optional rewind ring buffer.
- **`place_features.py`:** emit *candidate sets* instead of single points, and remove the fixed-fraction event tiles:
  - 3–5 sighting halls with side openings;
  - 6–10 mimic dead ends;
  - 6 ambush corners;
  - 2–3 crack pockets;
  - the dark-sector polygon;
  - the finale loop.

## 2.8 Playtest instrumentation and acceptance targets
- **Log per session:** intensity curve, phase timeline, every event signature with its `noticed` flag, captures per section, time spent lost.
- **Targets:**
  - ≥ 80% of players notice the first sighting.
  - Median gap between encounters ≥ 120 s; every peak followed by ≥ 45 s of recovery.
  - Median captures ≤ 1.5 per playthrough; no section > 3 (the assist triggers).
  - Zero UI hints during encounters; zero repeated signatures.
  - < 10% of playtime spent in stretches of > 150 s without progress.
- **Ask players:**
  - "Did anything feel scripted?" (1–5)
  - "When were you most scared?" Expected answers: the near miss, the mimic or the sighting, rather than the chase.

## 2.9 (F) Cadence: Kane's tapes and found-footage films as timed scripts

**Why this matters.** Three cadences disagreed:
- this document: 5–7 encounters in 15–25 min, first sighting at 7–10 min (§2.1, §2.5);
- EXP: one threat sequence per 10–15 min, at least half the runtime threat-free, first sighting at 20–25 min (EXP §2.2, §4.2.8);
- DV2: this document's beats spread over A1 = 4–36 min.

Beats that are too dense would earn the "stiff" verdict again. Few Kane timestamps are sourced, so the sheets below combine sourced order with estimated positions.

**Kane, tape by tape** (sourced order; times [x] = fan wiki via EXP; [Est] = position estimated from the order)

| Tape (runtime) | New spaces | Lures | Creature beats | Squeeze / forced transition | Backtrack | First contact |
|---|---|---|---|---|---|---|
| FF1 (9:14) | ~10 | Arrow trail; the single lit stair; a "fire exit" sign that lies | Glimpse @1:12 [x]; peek @2:42–2:55 [x]; a roar and charge after the writing room [K1]; chair throw, then the grab @8:26–8:29 [K4]. **4 beats, one per ~2.3 min.** | A hole (middle); the narrow gap and square hole at the end (~85–92%) | The fire exit returns him to the yellow rooms [K3] | 1:12 = 13% [x] |
| FF2 (13:23) | ~10 | Household objects (curiosity); the keyhole; mould and blood (trail) | One: the nest wakes and the vines chase her "back through the way she came" [K12] [Est: last third] | The hole she bypassed earlier [K2]; "an extremely narrow passage" [K2] | **Yes**: the chase runs back over walked ground to the seeded hole | [Est] ~65% |
| FF3 (45:01) | ~20 | Speaker music, a radio, a voice through a wall, views of the red city | 2–3, plus the house shaking (EXP §2.2). **One per 15–22 min.** | Crawl tunnels and hatches [K6] | — | [Est] after the first third |
| *Pitfalls* (14:04) | ~6 | Cries for help (a voice) | A lure, then a chase [K1] [Est: second half] | The pit chute; a gap under a wall [x] | **Yes**: back to the pit, where the rope waits [K4] | [Est] second half |
| *Everything Must Go* (16:04) | ~6 | The TV (no-signal text, piano); banging that grows louder | One: a tall figure in shadow, at the very end (EXP §1.6) | A cut through drywall | — | Final minute |
| *Motion Detected* (4:07) | 1 | — | "the final clip shows a dark mass peering from behind a distant wall" [K1] | — | — | Final clip |
| *Static Dead End* (4:02) | 1 | — | A screech @3:58 [x] | — | — | 98% |

- **Encounters per minute.** The 9-minute FF1 shows the creature early and often (0.43 beats/min). Every tape of 13 min or longer holds contact back: about one creature sequence per 13–22 min, usually in the last third.
- **Squeezes** come at the climax (FF1, FF2, FF3). **Backtracks** turn the early part of the route into the escape (FF2, *Pitfalls*).

**Found-footage features** (wheresthejump.com counts "jump scares"; **major** = the site's bold entries)

| Film | Runtime | Jumps (major) | First jump | Majors at | Site's note |
|---|---|---|---|---|---|
| *The Blair Witch Project* (1999) [H48] | 81 min | 0 | — | — | "quite tense towards the end however there are no jump scares" |
| *Lake Mungo* (2008) [H52] | 87 min | 1 (1) | 70:49 (81%) | 70:49 | "One jump scare near the end that is quite effective due to some excellent build up" |
| *Paranormal Activity* (2007) [H49] | 86 min | 10 (2) | 26:56 (31%) | 84:00, 84:33 (98%) | "quite light on jumps" until the final night |
| *[REC]* (2007) [H50] | 79 min | 11 (1) | 18:00 (23%) | 65:51 (83%) | "The final 10 minutes are very intense and scary." |
| *Grave Encounters* (2011) [H51] | 92 min | 12 (4) | 29:12 (32%) | 61:55–89:39 (67–97%) | — |

- No film has a jump in its first 18 min (23%). In the three with several jumps, the first comes at 23–32% of the runtime.
- Major scares sit in the last third (67–98%).
- Averages are at most one jump per 7.2–8.6 min; two of the five films manage with 0–1.
- Short-form games fit the same shape: *P.T.* is a 13-min clear, *The Exit 8* 15–30 min, *Iron Lung* about 1 h with one climax (EXP §4.1).

**Reconciliation: express caps as fractions of the planned runtime**

| Item | Cap | Basis |
|---|---|---|
| First sign of the threat (sound, sag, trace) | By 5–7 min | EXP §4.5.3 E1 (Outlast's testers "weren't scared early enough") |
| First clear sighting | ≥ 25–35% of the planned runtime, and not before ~8 min | The films (23–32%); EXP E1 |
| Hard scares (a scream, lunge or slam within 10 m) | On average ≤ 1 per 7 min; none in the first 25% of the runtime; ≥ 5 min apart except inside one sequence | The films; EXP §4.2.8 |
| Chases | One optional chase per ~15 min, plus the finale; the main chase in the last third | Kane: one chase per 13–16-min tape; the films' majors at 67–98% |
| Minor tells | The director's UNEASE budget (2–4 per phase, §2.4 S1) | — |
| Threat-free share | ≥ 50% of the runtime | EXP §2.2 |
| New space or landmark | Every 1–2.5 min of play; ≈ 40–100 m at an exploring pace of 0.6–0.7 m/s [Est] | EXP §2.2. The ~60 m of §5.5 sits inside this range. |

- **Level 0 as a 15–25-min chapter.** The sighting at 7–10 min (30–40%) passes. Of the 5–7 encounters, at most 2–3 may be hard scares.
- **DV2's 107-min tape.** The caps apply to the whole tape: no clear sighting before ~20 min (EXP E1). If DV2's long-halls sighting lands earlier, keep it as a *sign* (sagging lights, a shape at 40 m or more that is gone on a second look), and move the first clear sighting later.
- **The user's own run.** Before 6b5d918 the exit opened at any time (§3.1), so the "stiff" verdict may rest on only a few beats. Ask which beats they saw (§6.4).

## 2.10 (F) Staging the Tall One for a hand-held camera

**Rationale.** In found footage "the limits of the frame leave viewers watching for threats that may remain unseen" (Sayad, quoted in https://en.wikipedia.org/wiki/Found_footage_(film_technique)). Kane's work "is built to be paused and analyzed" [K26]. *[REC]*'s cinematographer: "at no stage could the camera be one second ahead of events" [H54].

**Sizes on our camera.** vFOV is 52° on a 480-line frame (`game.js:39`), and the entity is 2.9 m tall. Its apparent height is about 1,430 / d px: 32 px at 45 m (7% of the frame height), 57 px at 25 m, 95 px at 15 m, 180 px at 8 m, and the whole frame at 3 m.

| # | Pattern | Precedent | Distance · size | On screen | Rule |
|---|---|---|---|---|---|
| 1 | **Background figure**, never centred | *Lake Mungo*: the scares lurk "in the background for only the most observant to notice" [H53]; *It Follows*: wide lenses [H56] | 25–45 m · 32–57 px, 12–30° off centre | 2–6 s | Still. It leaves while unobserved. |
| 2 | **The peek** | *Motion Detected*: "something peeks around the corner… Then it pulls back" [K4]; FF1's peek [x] | 15–30 m · only the head and shoulders (15–30 px) | 1–3 s | It pulls back once the player has looked at it for 0.5 s. |
| 3 | **Sound first, then the pan** | *Blair Witch*: night sounds, cairns by the tent, the witch never shown [H58]; FF1's roar behind him (EXP §1.1) | The sound comes from 60–150° off axis | Visible only if the player turns within ~3 s | It stays where the sound was. It is never moved into the new view. |
| 4 | **The camera is never ahead of events** | *[REC]* [H54] | — | — | It enters the frame from an edge or from behind cover. It never appears at a spot the player is already looking at. |
| 5 | **The camera finds it** (autofocus, exposure) | Our tell S3.5; *[REC]*'s night-vision finale was shot with an amateur MiniDV camera [H54] | 12–25 m in the dark · 57–120 px | 1–3 s | The autofocus racks to its distance before it can be recognised, or the auto-exposure dips as its silhouette crosses a lit doorway. |
| 6 | **Static frame, moving world** | *Paranormal Activity*: a tripod camera records "minor noises, flickering lights, and door movements"; Katie "stands beside the bed staring at Micah for two hours" [H55] | A wide frame | ≥ 10 s | After the knock-down (S8) and on the tripod cameras (EXP §3.1): a door swings, a tube dies, a figure stands. |
| 7 | **Backlit silhouette** in a lit doorway at the end of a dark hall | Kane's single-light rooms (§1.1 rule 4) | 15–30 m · 48–95 px | 2–5 s | It walks across the doorway, not toward the camera. |
| 8 | **Crossing at a walking pace** | *It Follows*: "It moves at a walking pace, but it always knows where she is" [H56]; S1's junction crossing | 14–28 m · 51–100 px | 0.6–1.2 s | 1.2–1.5 m/s. It never looks at the camera. |
| 9 | **A part at the frame edge** in a near miss | — | 3–6 m · only a leg or a hand inside the frame (the whole body would be 240–475 px) | ≤ 1 s | Dark, lamp off. |
| 10 | **Facing the wall** | *Blair Witch*'s last shot: Mike "stands facing a corner" [H58] | 6–10 m, in a dead-end room | Until the player looks away | It never turns while watched, and is gone after a look-away. |
| 11 | **Through a wall** | The film: Kat sees Clark through a wall [K8]; FF3's man behind a wall [K1] | — | Sound only | Voice or knocks; nothing to see. |
| 12 | **Seen only on replay** | *Lake Mungo*'s end-credit footage "depicts her elsewhere in the background" [H53]; "built to be paused and analyzed" [K26] | ≤ 40 px | 1–2 replay clips on the end card | Built only from the entity's real logged positions (S8c, S10), so a viewer stepping frame by frame finds a consistent world. |

**Motion rules**
1. **In view it stands still or walks** (≤ 1.5 m/s). It runs only after the chase scream (S7). Precedents: Pyramid Head stands first [H15]; SOMA's monster that will "just stand and stare at you for a while" [H10]; *It Follows* [H56].
2. **Speed changes happen out of view.** It never teleports in view; unseen it moves at up to ~4× walking speed (Mr. X [H16]; our cap is 3.0 m/s, S2).
3. **Stillness ratio** (share of on-screen time spent still; our numbers, tune in playtest): stage 0–1 ≥ 70%, stage 2 ≥ 40%, finale ≤ 20%.
4. **Small motions first.** A head tilt toward the zoom (B4), or a hand on a door frame; whole-body motion later.
5. **A body, not a model on rails.**
   - Creature performer Javier Botet (2.01 m and 56 kg, with Marfan syndrome) played *[REC]*'s Medeiros, *Mama* and *It*'s Leper [H57]. Directors cast a real thin body.
   - For us: motion-capture a person moving slowly, as Kane's later characters were captured with a Rokoko suit (RES Part 2). Keep weight shifts, pauses mid-step, and a head that leads or lags the body.
   - How Kane animated the first Lifeform is still undocumented (K14 only guesses "Blender and Adobe After Effects").
6. **Screen-time budget.** EXP E2 for the full tape. For Level 0 as a chapter, ≤ 20 s of clear view outside the finale chase (ours).
7. **The operator reacts after, never before.** The inhale fires on `noticed` (S4), never on spawn ([REC]'s rule).

---

# Part 3 — Wayfinding: principles and the guidance chain  (User #5; the exit finding; part of #1)

Measurement scripts (scratch, may be cleared): `/tmp/claude-0/s/966232576945/scratchpad/research_v2/guidance/`
- `analyze.py`, `wander.py`, `coverage.py`, `tvspot.py`, `pathaudio.py`, `pathaudio_radio.py`
- `campspot.py`, `newroute.py`, `doors_on_path.py`, `routelen.py`

All of them read `public/levels/level0`.

## 3.1 What the current build does (measured)

1. **The exit was close and open.**
   - **Distances from spawn.**
     - The door is **55.6 m by path** (8-connected nav), 41.0 m in a straight line, 57.0 m on the entity graph, and 61 m with 4-connected BFS (geometry pass).
     - The scripted route is about 250 m measured with diagonal steps (A 53.1, B 78.5, C 72.1, D 46.6 m). `layout.json` `route` counts 190 cells × 1.2 m = 228 m.
     - The chase start (39.9 m) and the crack (45.5 m) are nearer to spawn than the camp (53.1 m).
   - **Distance cannot hold anything back.**
     - On the 115.2 m torus, 65% of walkable cells lie within 60 m of spawn and 99.8% within 90 m.
     - 49% of the floor is farther from spawn than the exit.
   - **Topology does not either.** The door cell is reachable without the crack, and `interact()` did not check story flags.
   - **Simulated wanders.** 4,000 ten-minute wanders (momentum random walk on `nav.png`, no audio):
     - 5.9% touched the door before reaching the camp; 11.1% found the camp first;
     - the median time to stumble on the door was 5.2 min.
   - **HEAD.** The maglock now holds until the blackout (6b5d918), so a wanderer hears a rattle and sees LOCKED. That works as "show the lock before the key" [W27].
   - **Still open.** After the blackout the door is reachable without the crack, so voice, footsteps and chase can be skipped (§3.8).
2. **The first beacon is almost inaudible for the first half of leg A.**
   - **Cadence.** The camp radio is one `radio_static` one-shot every 7–11 s (ref 2.5 m), stopping once the camp is found (`chapter1.js:148–160`).
   - **Range.** For the first ~30 m the camp is 40–61 m away by path and 4–6 walls away in a straight line.
   - **Occlusion.** `audio.js:232–238` maps ≥ 4 walls to a 480 Hz low-pass at ×0.2 gain, on top of inverse distance.
   - **Direction.** It is taken *through walls*. Against the real route the bearing error on this leg is a median 16°, up to 45°.
   - **For a TV.** At the kitchen spot proposed below, the error would be 59–68° at the cut, exactly where the hand-off happens. Path-based audio is therefore required (§3.6).
3. **After the cut, the game is "follow the arrows".**
   - A tape arrow is in view (≤ 9 m, line of sight) on 98% of leg C and 100% of leg D, about 110 m in all.
   - The EXIT sign is visible only on the last 27% of D.
4. **Door widths remove the route-choice signal.**
   - The shortest nav paths between beat points cross about 23 openings of 0.9 m, 14 of them on the camp → cut leg.
   - The scripted rope route itself crosses only 4 (geometry pass, §5.1).
   - With no width hierarchy, width cannot say "this is the main way" [G2].
5. **Nothing is memorable.**
   - Zones (open, rooms, corridors, maze) change only the wall pattern; wallpaper, carpet, light colour and sound are identical everywhere.
   - 14 props, 77 outlets and 51 vents are scattered at random.
   - The route changes generator zone 15 times in 228 m, and none of it reads as a different place (§5.1).

## 3.2 Research findings

**How people build a mental map**
- **Lynch (1960):** the image of a city is made of paths, edges, districts, nodes and landmarks. "The most successful node" is unique while intensifying "some surrounding characteristic" [W1].
- **Wayfinding stages:** orientation, route decision, route monitoring, destination recognition. Colour coding is a standard aid [W2].
- **Light biases route choice.** At an unannounced left/right split, 111 people chose right about two-thirds of the time, unless the left was lit more brightly (Taylor & Sucov 1974) [W3].
- **Brighter beats wider** (Vilar et al. 2013; **(F)** verified from the PubMed abstract) [W4].
  - In VR, 30 volunteers walked 57 corridors during a simulated emergency.
  - People preferred "brighter pathways in 'T-type' and 'F-type' intersections, and wider corridors in 'T-type' intersections".
  - "where these variables are in conflict, there is a preference for brighter paths".
- **Objects at decision points are stored automatically** (Janzen & van Turennout 2004; **(F)** verified from the PubMed abstract) [W5].
  - People viewed a route through a virtual museum with objects at intersections or at simple turns.
  - Responses in the parahippocampal gyrus "were selectively increased for objects that occurred at decision points, independent of attentional demands", "for forgotten as well as remembered objects".

**Lines and trails people trust with their lives**
- **Ariadne's thread** let Theseus "retrace his way out of the labyrinth" [W6].
- **Cave diving** [W7]:
  - divers keep a continuous guideline to open water, and not using one is cited as the most frequent cause of fatality;
  - "If a silt out occurs, divers can find the line and follow it back";
  - "Line arrows are used to point towards the nearest exit";
  - these rules come from Exley's 1979 *Blueprint for Survival*.
- **Line markers form a small language** [W8]:
  - arrows show direction and can be read "by feel in low visibility";
  - cookies are round, directionless personal markers;
  - REMs give a direction to their owner and act as a cookie for everyone else.
- **US mine lifelines (30 CFR 75.380)** [W9]:
  - reflective material every 25 ft;
  - a direction cone at least every 100 ft;
  - **two cones = a branch line immediately ahead**; four cones = a branch to an SCSR cache; a coil = a branch to a refuge.
  - A modern rule, date unverified. In a 1996 setting, present it as the team's own habit.
- **Aircraft:** passengers must find exits using only floor-proximity markings 4 ft or less above the floor, with everything above that height obscured [W10].
- **Exit signs** are battery-lit in a power cut and traditionally red in the US [W11].
- **Retroreflectors** return light to its source and look "brightest to the observer when it is directly in line with the light source" [W12]. A lamp beside the lens therefore makes retroreflective tape blaze while everything else stays dim.

**Sound beacons people can home in on**
- **(F) Navigation by virtual sound was measured** (Walker & Lindsay 2006, n = 108) [W48]. Results, and what they change, are in §3.10.
- **Accessible pedestrian signals (MUTCD)** [W13]:
  - a locator tone of 0.15 s or less, repeating at 1 s intervals, with "intensity responsive to ambient sound", at most 5 dBA above ambient;
  - the walk indication is a percussive tone of 8–10 ticks/s with an 880 Hz dominant;
  - stated purpose: so pedestrians can "home in on the signal".
- **Reversing alarms:** with broadband alarms "one can more easily ascertain the distance and direction" than with monotone beeps [W14].
- **North American phone ring:** 2 s on, 4 s off [W15].
- **Localisation** [W16]:
  - interaural time differences work below ~1 kHz, level differences above ~1.5 kHz;
  - elevation needs energy above 7 kHz;
  - distance comes from loudness (for familiar sounds), the direct-to-reverberant ratio, high-frequency loss and the initial delay gap;
  - the first wavefront sets direction (precedence effect); head turns resolve front/back confusion.
- **Masking and walls:**
  - Masking is strongest in-band and spreads upward [W17]. Ballast hum sits at twice mains (120 Hz in a 60 Hz building) with heavy harmonics [W18], so the hum bed hides whatever sits just above it.
  - Light gypsum partitions isolate lows worst (resonance at 100–160 Hz) [W19]. Through a wall you hear the bass body of a sound; around a corner you hear its detail.
- **Games route sound along paths:**
  - Steam Audio's "pathing" lets sound "bend around corners, or pass through multiple openings", with transmission through walls as a separate 3-band EQ [W20].
  - *Thief*'s per-mission room database let sounds "travel around corners and through rooms" [W21].
  - *The Last of Us Part II*'s scan plays cues at the target and encodes height as pitch [W22].

**Level-design signposting** (The Level Design Book)
- **Attention** [W23]:
  - Players "focus on contrast (in color, shape, lighting, and movement)", "look in the direction they are moving" and "don't look upwards unless something draws their eye".
  - Examples: light paths in *Left 4 Dead*; "visibly lit entrances and exits"; *Half-Life 2*'s birds and the door frame aimed at the Citadel; *Doom*'s trail of blood; *BioShock*'s trail of destruction; *Skyrim*'s foxes.
  - In-world signage is "easily mistaken for irrelevant set dressing". Heavy signposting gives a Disneyland-like "architecture of reassurance".
- **Weenie:** Disney's term for "a large highly visible landmark with long sightlines that draws visitors toward it" [W24].
- **Composition** [W25]: landmarks must "feel relevant and useful"; "the existence of a sightline does not mean the player will use it"; a vista is "an overview of the next area".
- **Darkness** [W26]: "Feel dark, but don't actually make it dark." Under pitch-black lighting players can't see where to go and get frustrated.
- **Gates** [W27]: hard, soft, hidden, forward and backward (one-way). "Show the lock before the key", and remind the player of the lock when they get the key.
- **Critical path** [W28]: "Most players will wander, explore, linger, or even just get confused." *Deathloop* bans corridors "from which you cannot extricate yourself".
- **Cyclic generation (*Unexplored*)** [W29]:
  - the level is a loop whose two arcs join start and goal;
  - lock-and-key cycles and one-way valves "force progress along a set path";
  - the cycle "defines the narrative ebb and flow".

**Exploration and horror games**
- ***Journey*:** the glowing mountain is visible from the first dune and stays in view, with no words [W30].
- ***The Witness*:** you climb out of the bunker facing the mountain; regions are told apart by vegetation; lasers aimed at the mountain show progress; no text [W31].
- ***Firewatch*** [W32]:
  - map and compass are physical items;
  - the team avoided "a series of corridors" while balancing wandering against "the frustration of getting lost";
  - Metroidvania gating was cut because dialogue broke when events ran out of order;
  - Delilah can't comment on what she can't see.
- ***Gone Home*:** players switch lights on, which marks the rooms they have visited [W33].
- **Light, batteries and radios:**
  - *Amnesia*: darkness is the enemy; breaking line of sight ends a chase [H12].
  - *Outlast*: night vision drains batteries [H29].
  - *Silent Hill*: the radio bursts static near creatures; maps are readable only in enough light [H15].
  - *Alien: Isolation*: the tracker's own sound can attract the alien [H5].
- ***Dead Space*:** an in-world navigation line [W38]. ***Half-Life 2*:** Breen's broadcasts on City 17 screens [W39]. ***Dear Esther*:** narration fires as you reach new places; the remake aimed to "eliminate the confusion" [W40].

**Backrooms and liminal games**
- ***The Exit 8*** [W41]: a rules sign at the start; progress shown only by exit numbers 0–8; a wrong call resets you; the only directional rule is "turn back when you see an anomaly".
- ***POOLS*** (2024) [W42]: VHS look, no monsters; puddles "act as breadcrumbs to warn the player if they are going in circles"; death rewinds the tape.
- ***The Backrooms 1998*** [W43]: found-footage look; you mark your path with spray paint.
- ***Escape the Backrooms*** [W44]: every level has its own way out; the store page warns you can get lost easily.
- ***Inside the Backrooms*** [W45]: items unlock areas; radios and documents among them.
- ***Anemoiapolis***: no reachable source; left out.

**Kane devices we can legitimately use**
- **From Wikipedia [K1]:**
  - FF3: Ravi "uses a radio transmitter to call for help", later "runs back to the radio transmitter", and "after investigating radio chatter" a song starts.
  - *Everything Must Go*: "a television displaying the text '无信号' and playing a distorted song featuring a piano".
  - FF2: "Following bloodstains, she is led to a room full of dark plant-like growth"; a car "phased into the Complex before crashing into a wall"; "green cracks begin to glow in the walls".
  - *Informational Video*: Tench is separated "while investigating strange noises nearby", and finds "an observation room that was absent when he initially entered".
  - *Damage Control*: "a phone ringing in an empty room" (location unspecified, §1.7).
- **From RES:**
  - the red guide rope to the Threshold (§4);
  - a blue tape square marking a vanishing spot (§2.7);
  - the 14C wall map (§2.5);
  - FF1's arrows to the writing room (§2.3);
  - the Threshold's ringing as a distance cue (§5, fan wiki);
  - the music box and the intercom song;
  - the carpet changing tone partway down a hall (§2.11) and greener paper past the pits (§2.5);
  - chevron "Classic Backrooms" with wood baseboards (§2.4);
  - half-kitchens (§2.1, §2.7);
  - lights with no visible power supply (§2.1);
  - mimicry luring prey into dead ends (§3).
- **IP note.** Use these as devices, not content. Do not reproduce the *Everything Must Go* TV image or song, or the film's furniture-store commercial. Our premise already starts in a furniture store.

## 3.3 Principles for our Level 0

- **P1. Relay, not a trail.** There are three channels:
  - **LINE:** something physical to follow;
  - **SOUND:** a beacon to home in on;
  - **SIGHT:** a glow or landmark seen from afar.

  Each leg has one primary channel, and the hand-offs are story beats: the rope cut moves line → sound; the blackout moves sound → light; the chase moves light → crack. **Losing a guide is itself the scare.**
- **P2. Coverage without reassurance.**
  - At least 1 channel on every metre of the critical path, and at least 2 at decision points (cells with ≥ 3 exits).
  - All 3 at once on at most ~20% of the path, to avoid the "architecture of reassurance" [W23].
- **P3. Safe and unsafe sounds follow a rule.**
  - Safe guides are mechanical, continuous and rhythmic: radio hiss with squelch, a TV programme, a phone cadence, drips, a fridge.
  - The entity's lure is human and intermittent, comes from a dead end, and stops when you approach (canon mimicry [RES §3]; Tench lured by noises [K1]).
  - Teach the safe kind first, then subvert it with a voice the player has learned.
- **P4. Districts with visible edges.** One palette change, one sound signature and one landmark per district. The edge is a visible seam: a carpet-tone line or a baseboard change [W1][RES]. Table in §5.4.
- **P5. Landmarks sit at decision points.** Each is visible from ≥ 2 approaches and is "relevant and useful": it tells you where you are on the route [W5][W25]. **(F)** W5 is now verified: objects at intersections are stored even when not attended to. Salience rules are in §3.11.
- **P6. Width and light hierarchy.**
  - Critical-path openings 2.1–2.7 m; side rooms 1.2–1.5 m; 0.9 m only inside the claustrophobic pocket; cracks 0.45 m (Part 5 has the final numbers).
  - Side branches start with a dead or flickering fixture, so the critical branch is the brighter one [W3]. **(F)** When width and brightness disagree, brightness wins [W4], so light is the stronger of the two cues.
  - After the blackout, invert it: the only lights are the beacons.
- **P7. Gate by topology and story state, never by distance.** On this torus everything is within 90 m of everything else.
- **P8. The player chooses to follow.**
  - No arrows on screen.
  - At the edge of its range a beacon sits only 3–5 dB above the hum [W13], so footsteps mask it.
  - "Stop and listen" becomes the core navigation verb, and a tense one.
- **P9. Beacon sound and beacon glow both obey walls.** Sound travels along paths [W20][W21]. Beacon light must not leak through walls (User #2).

## 3.4 The guidance chain, spawn to exit

| # | Node (district) | Channel: what it is | Placement rule (generator) | Draws you on by | Horror use |
|---|---|---|---|---|---|
| 0 | **Drop point** (Pillar Hall) | **SIGHT + SOUND.**<br>• You wake on a blue tape square (the team marks where people fall in [RES §2.7]).<br>• When the camera is lifted (intro t = 6.8 s), the frame looks down the longest pillar vista at the camp's work lamp: a harder, whiter pool on a blue tarp, the complementary colour in a yellow world [W23].<br>• The radio is already audible. | Spawn yaw = bearing to the camp (not to `A[5]`). Camp 18–28 m by path, with ≥ 15 m line of sight from spawn (cf. *The Witness* bunker [W31]). | A weenie (contrast in colour, light, shape) + radio | None; a calm start |
| 1 | **Camp** (expedition rooms) | **SOUND:** a radio *loop*: carrier hiss, a squelch tail every 3–5 s, rare fragments of Dan's voice (cf. FF3's radio [K1]).<br>**SIGHT:** tarp, lamp, tripod.<br>**Note** (rewritten, §2.4 S10).<br>**Marker map drawn on the wallpaper** (14C [RES]): LINE → DOOR, "TV, kitchen, listen", a hatched "DARK", "crack?". Readable with the zoom (RMB), and lit, as maps need light [H15]. | A lit room with ≥ 2 exits. The line leaves through its widest opening. | The red line starts at the spool. The map names the next places ("show the lock before the key" [W27]). | Dan's real voice is learned here; it is mimicked later. |
| 2 | **Red line** (Long Halls; 55–80 m) | **LINE with a marker grammar:**<br>• a reflective band every 7.6 m that flares in the lamp [W9];<br>• a direction clip every ~30 m pointing to the door [W7][W8], numbered D-1 … D-n so progress is visible as in *Exit 8* [W41];<br>• **two clips = branch ahead** [W9]: a 6–12 m branch line into a dead-end cache room (lamp battery, second note). | The route crosses ≥ 2 districts. Every opening on it ≥ 2.1 m except one deliberate service door. Rope taped at doorways, tied round a cruciform pillar at one turn, slung over a chair once. Sighting on the longest straight (≥ 25 m). | The line itself. The howl comes from *behind the line's forward direction* (a push). The sighting ahead pulls, and the entity walks off **toward the cut**. | Foreshadows who cuts the line. |
| 3 | **The cut** (junction room) | **LINE ends, SOUND takes over.**<br>• The TV is already faint (≤ 35 m by path).<br>• A cold CRT flicker on the ceiling of one doorway.<br>• A new line: an **orange extension cord** runs from a live outlet here to the TV, taped down at doors. | A junction with ≥ 3 exits. The TV 25–35 m by path with ≥ 1 wall on the straight line, so only path-based audio points the right way. | Sound, flicker and cord all agree. | The card reads "the end looks chewed". Optional one-way valve: the doorway behind you is a wall when you look back ("the room that was absent" [K1]). |
| 4 | **Wet rooms** (10–20 m) | **SOUND:** drips into buckets at ~1/s, short and broadband like a locator tone [W13]; squelching steps.<br>**SELF-TRAIL:** your wet footprints last ~3 min (*POOLS* [W42]). | Between the cut and the kitchen. A carpet-tone seam at the edge. | The cord continues; the drips mark the district. | A second set of long, too-widely-spaced prints heading into the dark (FF2's bloodstains → nest [K1]). |
| 5 | **Kitchen** (household pocket): the signature landmark | **SOUND + SIGHT:**<br>• a CRT TV on a cart with a VCR; a fridge compressor cycling;<br>• linoleum, so the footsteps change;<br>• cabinets with a hood and no stove [RES].<br>**The TV plays Dan's tape:** shaky footage of the route ahead (kitchen → hall with a chair → red slit in a wall → white corridor). It is a vista in time [W25], for a maze that has no real vistas. | ~4.8 × 7.2 m room (or the larger household template, §5.4), with one 2.1 m opening facing the route, 2–5 half-cells off it. The tape is rendered in-engine from a scripted camera along the next ~40 m, so it always matches the generated level. | A note on the fridge: "door's past the dark, follow Dan's tape, look for the red light". | **The blackout lands on the way here.** The TV keeps running (Backrooms power needs no supply [RES §2.1]) and becomes the only light ahead. At the TV, the tape catches something tall in Dan's frame, then a blue NO SIGNAL. |
| 6 | **Dark rooms** (blackout; 30–45 m) | **SIGHT by lamp.**<br>• Dan's floor arrows are **retroreflective** [W12]: visible only inside the lamp cone, at floor level like aircraft path markings [W10]. Sparse: decision points only, 10–15 m apart.<br>• Far ahead, the **red glow of the crack** (the battery EXIT light behind it [W11]): a thin vertical red line visible from ≥ 15 m. | Arrows appear only after the blackout. Before it, the pocket's light is off, so nothing glows. | The red line of light, the only colour left. | **Anti-beacon:** Dan's voice ("hello?", "over here") from a dead end on the side away from the crack. It stops when approached; then the outcomes of §2.4 S5. |
| 7 | **Approach and chase** (maze edge) | **SIGHT:** the red crack. | A final straight of ≥ 12 m to the crack, so it reads at a run. The chase starts on first line of sight to the crack (§3.8). | Run to the light. | The finale (§2.5 B10); the reach-through. |
| 8 | **Exit pocket** ("white hallway": FF1's white hall and fire exit; 14C's white drywall and black base [RES]) | **SIGHT + SOUND:** the EXIT sign. Optional **phone ringing 2 s on / 4 s off** [W15], heard through the crack only after the blackout. | A sealed pocket; door 6–15 m from the crack (§3.8). | The door | The ringing stops when you touch the push bar. |

**Worked example on the shipped seed (metres)**
- **Spawn:** (61.8, 82.2).
- **Camp moved into the spawn vista:**
  - (61.8, 103.2): 21.6 m by path, 21 m line of sight; or
  - (52.9, 101.2): 27.6 m by path, 21 m line of sight.
- **Cut:** must move to 55–80 m along the rope (the current cut would be 92 m). A 36.5 m straight on that leg serves the sighting.
- **Kitchen:** (81.0, 52.2), 28.8 m by path from the current cut (99.0, 41.4), 4 half-cells off the route.
- **Blackout:** the current point (90.6, 47.4) is 14.4 m after the cut, so it already lands "on the way to the kitchen".
- **Crack and door:** the crack (24.6, 69.6) and door (21.0, 86.25) can stay once the pocket is sealed.
- **Length:** critical path ≈ 180–200 m. That is ~2.3 min of pure walking, or 10–15 min with beats and side rooms.

## 3.5 Districts

The merged district table (wayfinding identity + geometry spec) is in **§5.4**.
- **Implementation without a re-bake.** Runtime shading is albedo × lightmap × light field (DES §6). A per-cell district-id texture, like the light field, can switch wallpaper and carpet variants **without a re-bake**. Only the baked bounce tint stays yellow.
- **Light colour as a free cue.** Light-colour edges trigger the camcorder's lagging auto white balance (DES §4), which visibly re-balances as you cross, and reads as "you entered somewhere else".
- **Layout on the torus.** Lay districts out so the chain loops around it once. Make the Pillar Hall a hub that wanderers re-enter, so going in circles becomes reorientation.

## 3.6 Beacon content and mixing spec

| Beacon | Content | Audible range (by path) |
|---|---|---|
| Radio (camp) | Broadband carrier hiss (easy to localise [W14]), a squelch tail every 3–5 s, voice fragments. **A loop, not one-shots.** | ~30 m |
| TV (kitchen) | Programme audio: speech and music (~0.3–5 kHz, syllable transients), a ≥ 3 min loop with static gaps. **No test tone**: pure tones localise poorly [W14]. **(F)** In the only navigation study, a 1 kHz tone guided nearly as well as noise [W48]. Keep the rule for diegetic reasons only. Add ~250 ms static bursts with short silences between them (§3.10). | ~35 m |
| Drips | 0.8–1.5 s jittered intervals, < 0.15 s long, broadband [W13] | ~10 m |
| Fridge | Low compressor hum, with on/off clicks every 20–40 s | ~8 m |
| Phone | Bell, 2 s ring / 4 s silence [W15] | ~25 m, after the blackout |
| Anti-beacon voice | Dry, human, intermittent, no hiss | ~15 m |

**Mixing**
1. **Path propagation** (replaces straight-line occlusion for beacons; `audio.js:232–238` today counts walls on the straight line).
   - At load, compute one Dijkstra field per beacon on the 96 × 96 nav grid (the existing `Nav` code is enough).
   - About 8 times a second, walk from the listener's cell down the field while each cell stays in line of sight (`grid.ray`). The last visible cell is the virtual source P.
   - Place the panner at listener + unit(P − listener) × pathDist.
   - Take −1.5 dB above 2 kHz for each 90° turn.
   - Add a quiet **transmission copy** at the true position: 500–800 Hz low-pass, −8 to −10 dB per wall. Through walls you hear the body; around the corner, the intelligible part [W19][W20][W21].
2. **Level.** At the edge of its range, a beacon is **3–5 dB above the local hum bed** [W13]. Ride its gain against the hum: −2 dB under many lit fixtures, +2 dB in dead-light patches.
3. **Spectrum.** Keep each beacon's identity in 0.5–4 kHz, clear of the 120 Hz hum and its strong low harmonics (upward masking [W17][W18]).
   - **(F) On laptop speakers** the 120 Hz fundamental largely disappears ("Many computer sound systems are not capable of low bass" [W51]). The hum is then heard through its harmonics, which sit closer to the beacons. Check rules 2–3 through a laptop-like filter (§3.10).
4. **Distance cues.** Raise the reverb send and lower the treble with path distance [W16].
5. **Light at the source.**
   - Give the TV a CRT flicker: blue-white, with random 4–12 Hz luminance steps. (That a CRT reads bluish at night is an observation, not a sourced fact.)
   - **(F) Partly sourced.** TV norms call for a 6500 K white, but "On many consumer-grade televisions, there is a very noticeable deviation from this requirement"; NTSC-J recommends 9300 K, and TVs sold in Japan and much of East Asia "usually adopt 9300 K" [W64].
   - [Inf] The camcorder is white-balanced to the room's warm fluorescents, so any 6500–9300 K screen records blue. Keep blue-white.
   - Light only the surfaces visible from the TV (a 2D visibility test on the collision raster), so there are no leaks.
   - Seeing the light resolves front/back for the generic browser HRTF; head turns help too [W16].
6. **Camera AGC in silence.** After the blackout, raise mic gain and hiss so distant sounds come up. This is authentic found footage [K41]; the current chain only compresses.

## 3.7 Keeping the "lost" feeling while guaranteeing progress

- **Coverage test** (tooling in `place_features.py`, a pass/fail report).
  - For every metre of the critical path, list the active channels:
    - LINE: within 2 m of the rope, cord or tape;
    - SOUND: a beacon within its range, measured by path;
    - SIGHT: a glow in line of sight within its range.
  - Require ≥ 1 channel everywhere, ≥ 2 at decision points, and all 3 at once on ≤ 20% of the path.
  - For cells up to 20 m off the path, require ≥ 1 audible beacon, so lost players can recover.
- **Diegetic nudges** (a proposal; no source). Track path distance to the next node. If it has not dropped by 5 m within 90 s:
  - first, give the active beacon +3 dB and one attention event (a squelch burst, a TV volume pop, a tube flicker in the correct doorway);
  - at 180 s, play a distant sound on the *wrong* side, which herds the player the right way;
  - only at 300 s, a text hint.
  - This is the director's lost-player rule from §2.4 S1.
- **Self-made breadcrumbs:** wet footprints [W42]; the lamp, as in *Gone Home*'s lights [W33] and *The Backrooms 1998*'s spray paint [W43].
- **Progress visible in the world:** numbered rope clips [W41], the wall map, the TV preview, and notes that each name the next landmark (the job Delilah does in *Firewatch* [W32]).
- **Two arcs from the cut to the kitchen** [W29]: a short dark arc and a long lit arc that converge. The player gets a choice without getting lost.
- **Dead ends** are single side rooms, never inescapable corridors [W28].
- **Playtest with a Lynch sketch-map test** [W1]: after a run, testers draw the level. Pass if they recall ≥ 4 landmarks in order.

## 3.8 Preventing sequence breaks

| Step | What | Status at HEAD |
|---|---|---|
| 1 | **Seal an exit pocket in the generator before the bake.**<br>• Size: 2–4 × 5–12 half-cells.<br>• Every lattice edge into it is a wall; the only opening is the authored 0.45 m crack.<br>• Assert the pocket is unreachable from spawn on **both** nav graphs while the crack is closed.<br>• `connect_all()` currently guarantees no region depends on a gap, so this needs new code. | open |
| 2 | **Keep the crack closed until the blackout.**<br>• At load its 3 collision pixels are solid and the nav bit is cleared; patch both open at `F.blackout`.<br>• The pocket's EXIT light and emissive stay off until then.<br>• If the player watches it open, that is a scare, not a bug ("the room that was absent" [K1]). | open |
| 3 | **Trigger the finale chase** on `F.footsteps && (lineOfSight(crack) \|\| pathDist(crack) < 20 m)`, keeping the current chase point as a fallback. Subject to the fairness gate of §2.4 S7: the crack has been previewed on Dan's tape. | open |
| 4 | **Door belt and braces.** Interact only once the story allows (`flags.escaped`, or at least `flags.blackout`); otherwise play `door_locked_rattle` (already in `LEVEL0_SOUNDS`). | **partly done:** the maglock holds until `flags.blackout` (`chapter1.js:520–533`). After the blackout the door is still reachable without the crack. |
| 5 | **Show the lock before the key** [W27]. The camp map marks "DOOR" behind "crack?"; the TV tape shows the red slit; the rattle and LOCKED prompt at the door. | Rattle and LOCKED done (6b5d918); map and tape open |
| 6 | **Gate for narrative order, as *Firewatch* concluded** [W32]. Do not add more nonlinearity than the notes can survive. | — |

## 3.9 Implementation checklist
- **`gen_level0.py`** (or the v2 lobby generator)
  - District map and overlays (wet, dark, household, white).
  - Kitchen pocket and sealed exit pocket with the special crack.
  - Door widths per Part 5. The quick version: drop the 2 × 2 px vertex square at free wall ends, so a one-segment door goes from 0.9 to 1.5 m clear and a two-segment one from 2.1 to 2.7 m. Real corners keep their square, because another wall shares the vertex.
- **`place_features.py`**
  - Camp in the spawn vista; spawn yaw toward the camp.
  - Rope markers (band, clip, double clip) and a branch line to a cache.
  - Cord polyline, TV, drips.
  - A voice source in a dead end on the far side from the crack; the crack line-of-sight trigger point.
  - The coverage report.
- **`chapter1.js`**
  - Radio and TV loops; the TV tape render; the blackout leaves the TV on.
  - Crack gate, door check, nudges.
  - The howl placed relative to the line's forward direction.
- **`audio.js`:** beacon path propagation, the transmission copy, the reverb send, hum-aware gain, AGC gain-up in silence.
- **`props.js` / shaders**
  - Retroreflective tape: emissive ∝ lamp intensity × cone(angle) × facing the camera.
  - Cord mesh, wet-print decals, district material variants, and CRT glow with a visibility mask.

**Risks.**
- Over-guidance kills dread: enforce the ≤ 20% triple-cue cap.
- The TV preview must be rendered from the actual generated geometry.
- Keep the TV content original.
- ~~Vilar 2013 and Janzen 2004 are cited by title only~~ **(F)** Both are now verified from their PubMed abstracts (§3.2). The 30 CFR date is still unverified.

## 3.10 (F) Will players find "the TV that keeps playing" on laptop speakers?

**The one navigation study: Walker & Lindsay 2006** [W48] (full paper read from the lab's PDF)
- **Setup.**
  - 108 participants navigated 3 virtual maps by sound alone.
  - Audio used a non-individualised HRTF (OpenAL on a Creative Extigy), played on Sony MDR-7506 closed headphones with a head tracker. Participants could turn their heads, "which for some helped localize the sound".
  - Movement was 1.2 m/s.
  - The experimenters warned participants about "front-back confusions" with non-individualised HRTFs.
- **Beacons.**
  - Each was about 250 ms long, and all were "equated for loudness": a sonar ping, a 1000 Hz sine, or a pink-noise burst.
  - Each played "followed by 1 s of silence, then repeated". Closer to the waypoint "the silence was shortened", so proximity was mapped to tempo.
- **Beacon sound** (marginal effect):
  - path efficiency: noise 94%, tone 90%, sonar 83%;
  - time efficiency: 98 / 91 / 83%, not significant;
  - noise improved most with practice;
  - "performance with this system cannot be predicted solely on the basis of the spectrum of the beacons".
- **Capture radius** (0.5 / 1.5 / 15 m):
  - path efficiency 73 / **106** / 88%; time efficiency 90 / 63 / 120%;
  - small radii caused overshooting and "hunting"; the large one caused corner cutting;
  - verdict: "a capture radius of approximately 1.5 m should be optimal". At that radius the sonar ping is "likely preferred, being a more complex tone and less subject to masking from environmental noises".
- **Practice.** Time efficiency over maps 1–3 was 63 → 103 → 108%, and path efficiency 75 → 93 → 99%. The first route is the slow one.
- **Follow-ups** by the same lab (Georgia Tech Sonification Lab, unread): bone-conduction "bonephones" (ICAD 2005), a speech task during navigation (HFES 2006), and the wearable SWAN system (ISWC 2007) [W49].

**A shipped game does the same.** Gears 5's "Fabricator Ping" "emits a ping that increases in volume and frequency the closer the player gets to the fabricator" [W56].

**Laptop speakers**
- "Binaural recording is intended for replay using headphones and will not translate properly over stereo speakers": "the spatial cues that should only be heard by the left ear are heard by both ears" [W50].
- Our panner is Web Audio's 'HRTF' (`audio.js:209`), a convolution "with measured impulse responses from human subjects" [W52].
- [Inf] On laptop speakers the front/back and elevation cues mostly disappear, and only the left/right level difference survives.
- "Many computer sound systems are not capable of low bass"; "Most common telephones cannot reproduce sounds lower than 300 Hz" [W51].
- [Inf] Our 120 Hz hum bed is heard through its harmonics on such speakers, so the masking rules of §3.6 shift.
- Audio-navigation games demand headphones: Papa Sangre ("Headphones are required to play") [W53]; A Blind Legend "requires headphones to play and navigate" [W54].

**Never sound alone**
- Guideline: "Ensure no essential information is conveyed by sounds alone". The situational cases it lists include noisy rooms, poor speakers and muted sound. The test is a first play with the sound muted [W55].
- XAG 103 asks that critical audio also be "expressed by using at least one other sensory method" [W56].
- Outer Wilds' signalscope "can be used to scan for the source of audio transmissions" [W57]. It turns the view direction into a listening direction.

**Canon.** Kane's explorers come across TVs; they do not home in on them (*Everything Must Go* [K1]). Homing is our mechanic, so make it reliable.

**Spec changes** (replace or extend §3.6)
1. **Burst structure.** The TV programme loop carries a localisable element: ~250 ms bursts of static or snow between programme fragments, every 1–2 s at the edge of range. Speech and music keep the TV's identity, and loudness rises along the path field as specced.
2. **Teach it first.** The first beacon leg (camp radio, 18–28 m, in the spawn vista with line of sight, §3.4 node 0) is where players learn to home in on sound. The TV leg, out of sight, comes second. This matches the practice effect above.
3. **Arrival.** For audio-only nodes use a capture zone of ~1.5 m (one stride). The TV's arrival cue is visual: its CRT spill is visible from the doorway, and arrival counts at ≤ 6 m with line of sight.
4. **Headphones, and a speaker mode.**
   - The tape leader or start card says "best with headphones" (a 1990s home-video card is diegetic).
   - A "speakers" option switches the panners to 'equalpower', widens left/right level differences, and turns on the visual backups below.
5. **Visual backups.** Three, in order of strength:
   - the CRT's blue spill, visible down halls and on the ceilings of doorways 10–15 m away (light as a beacon; it also resolves front/back);
   - the orange cord from the cut;
   - **zoom to listen**: holding the zoom narrows the camcorder mic toward the frame and drives an on-camera audio-level LED. This is a diegetic signalscope. (That 1990s camcorders had zoom microphones is unverified here.)
6. **Captions option.** "[TV, faint, ahead-left]" for beacon sounds, following the guidelines above.
7. **Test on laptop-like output.**
   - Render the beacon mix through a ~250 Hz high-pass with crosstalk between channels, then re-check the 3–5 dB-over-hum rule of §3.3 P8.
   - Playtest one group on built-in speakers and one on headphones. Pass if ≥ 80% of each group reaches the TV within 3 min of the cut.

## 3.11 (F) Anomalies and landmarks players will actually notice

**Findings**
- **Change blindness (Rensink, O'Regan & Clark 1997)** [W58]:
  - with brief blanks between views, "Identification of changes becomes extremely difficult, even when changes are large and made repeatedly";
  - identification "is also faster for objects considered to be important in the scene";
  - "in the absence of localized motion signals attention is guided on the basis of high-level interest".
- **Simons & Levin 1997** [W59]: "unless a change to a visual scene produces a localizable change or transient at a specific position on the retina, generally, people will not detect it".
- **Out-of-place objects draw the eye (Loftus & Mackworth 1978)** [W60]: observers fixate "earlier, more often, and with longer durations" on objects "that have a low probability of appearing in a scene (e.g., an octopus in a farm scene)".
- **Decision points (Janzen & van Turennout 2004)** [W5] and **brightness (Vilar et al. 2013)** [W4]: see §3.2.
- ***The Exit 8*** [W41]:
  - anomalies "range from subtle differences such as different messages on signs, repeating poster designs";
  - in the VR version, anomalies "above and below the player were easier to spot compared to the ones on the player's sides", and "increased lighting helped make anomalies easier to notice";
  - the developers could not tell bug reports from players who had missed a subtle anomaly.
- **Outer Wilds:** "the art design is not uniformly detailed, with less detail present where there is nothing to find" [W57].
- **Sorrows & Hirtle 1999** [W61]: landmarks are visual, cognitive (semantic) or structural. Title only; the three categories are given from memory.
- **Kane's register:** "an object or a light switch or a pillar or something moves over a few feet", "because the building shifted" [K26].

**Salience rules**
1. **A look-away change is seen only on something the player attends to:** the rope, the cord, the TV, the camp, a landmark, or the path just ahead. Elsewhere, expect most players to miss it [Inf from W58, W59].
2. **A change meant to be seen needs a transient in view:** a door swinging, a tube dying with a clunk, the rope jerking [W59].
3. **Semantic misfit is the cheapest salience:** a kitchen hood in an office, a stop sign in a corridor [W60].
4. **Landmarks go at decision points** [W5] **and are the brightest thing there** [W4][W41].
5. **Screen position.** Floor or eye level straight ahead is best: players look where they move [W23]. The sides are worst. The ceiling works only when light or sound draws the eye [W23][W41].
6. **Size.** At first sight it fills ≥ 5% of the frame height (≥ 24 px of 480) [ours].
7. **Make the change legible.** Leave a trace of the old state, such as a tape outline where the pillar stood or a dust-free square where the chair was. Kane's moved pillar then reads as "the building shifted" rather than a bug.

**Catalogue, ranked by predicted notice rate** (H = most players; M = about half; L = few. Predictions are ours; check them with §3.7's sketch-map test and the §2.8 logs.)

| # | Anomaly or change | When / where | Why it gets noticed (or not) | Predicted |
|---|---|---|---|---|
| 1 | The rope jerks toward its far end | In view, 5–8 m ahead (S1 rope tug) | Attended object, motion, sound | H |
| 2 | A tube dies with a clunk over the path ahead | In view | Transient, light, centre of the frame | H |
| 3 | The TV changes picture as you approach | In view of the TV | Attended landmark, motion | H |
| 4 | A door on the route, open before, is now shut | On a revisit or backtrack | On the path; attended | H |
| 5 | The camp's work lamp is off when you come back | Revisit | Landmark, light | H |
| 6 | The rope has been re-tied, or dragged into a side room | Look-away, on the line | Attended object; Kane's register | H |
| 7 | A chair stands in the middle of the corridor ahead | On the path | Misfit, on the path, eye level | H |
| 8 | Wet prints that are not yours cross your path | Floor, on the path | On the path; the floor near the feet is watched | M–H |
| 9 | A pillar "moved a few feet", with a tape outline where it stood | Revisit of a landmark | Kane's register; the outline makes it legible | M |
| 10 | A ceiling tile on the floor | On the path | Floor, misfit | M |
| 11 | A light switch at 1.8 m, or upside down | Eye level, beside a door | Misfit, but small | M |
| 12 | A sign or the wall map says something different | Revisit; lit | *Exit 8*'s "different messages on signs" | M (only if read the first time) |
| 13 | The same sale poster twice in a row | Two rooms | *Exit 8*'s repeating posters | M |
| 14 | The rope's numbered clip is missing, or out of order (D-3 after D-4) | On the line | Attended; counting is taught (§3.4) | M |
| 15 | A doorway that was there is now wall | Look-away, on the path behind | Kane's "room that was absent" [K1]; only if the player turns back | M |
| 16 | The carpet changes tone at a doorway | A district edge | Noticed only when it lines up with a threshold [K21] | M |
| 17 | The chevron wallpaper runs upside down on one wall | Lit, close | Needs a close look | L |
| 18 | A light behind you has died | Look-away | Off screen unless the player turns | L |
| 19 | Furniture moved in a side room | Look-away, off the path | Not attended | L |
| 20 | An extra outlet or vent | Anywhere | Small, low misfit | L |

- **Use H items as beats** (each at most twice, §2.4 rule 5).
- **Use M items** at landmarks, where the trace makes them legible.
- **Use L items** only as texture for players who are looking. Never put a beat or a clue on an L item.

---

# Part 4 — Low-light rendering and light leaks: root causes, evidence, fix plan  (User #2)

**Evidence** (scratch, may be cleared): `/tmp/claude-0/s/966232576945/scratchpad/research_v2/lowlight/`, called `$D` below.
- **How it was gathered.**
  - The real `LightField` and `Grid` modules were run in Node, dumping the field before and after the blackout.
  - All 36 lightmap atlases (WebP and float bakes) were decoded into world-space floor and ceiling maps.
  - A browser harness (`$D/scripts/harness.mjs`, based on `tools/test/shot.mjs`) read back the linear HDR scene, the pre-VHS camera frame, the VHS frame and the exposure value.
  - Runtime-only prototype patches were injected into the page (`$D/scripts/proto_v3.js`).
- **Figures:** `$D/figs/before_after_v2.png`, `proto_v3_grid.png`, `blackout_floor_leaks.png`, `noise_crop.png`, `islands_dim49.png`.
- **Build.** Everything was measured **before commit 046e9b6**. §4.1 re-measures the leak part at HEAD.

## 4.1 Status at HEAD, and a re-measurement of the leaks

046e9b6 took a cheaper route than the plan in §4.4: a neighbourhood term, plus lookups clamped away from walls on the 1.2 m lattice. 7288047 then replaced the clamp with per-texel connectivity flags that work for any geometry.

To check whether the user-visible leak is gone, this synthesis re-ran the dark-render pass's own floor-leak metric (`$D/scripts/leak_map.py`) on the committed `LightField` of each build. The setup:
- the blackout at (90.6, 47.4), r = 36 m, all fixtures inside off;
- floor lightmap luminance × the field, sampled the way each build's `fieldAt` does it (the edge clamp at 4af1230; the connectivity blend at 7288047, on zone `l0_v1`);
- the same scripts for "before" and "after".

Scripts are in `/tmp/claude-0/s/966232576945/scratchpad/research_v2/synthesis/`: `leak_compare.py` and `head/` (4af1230); `leak_compare_7288047.py` and `h2/` (7288047).

| Measure (floor; % of the median lit floor) | Before 046e9b6 | 4af1230 | 7288047 (HEAD) |
|---|---|---|---|
| Blackout interior r < 28 m: area > 1% / > 3% / > 10% | 79.8 / 41.5 / 6.4 m² | 0.0 / 0.0 / 0.0 m² | **0.0 / 0.0 / 0.0 m²** |
| Rim 28–36 m: area > 3% | 591 m² | 587 m² | 591 m² (mostly legitimate spill from fixtures just outside the disk) |
| Field texels with no direct fixture in sight | 1,633 of 36,864, **M = 1** (fully lit forever) | 1,355 | 1,332. These now take **M = the neighbourhood term**; no cell lacks a baked fixture within 9.6 m. |
| Rim texels lit only through the neighbourhood term (no visible lit fixture) | — | 370 texels = 133 m² | **371 texels = 134 m²**; median M 0.22, p90 0.78. This term has **no visibility test** (`lightfield.js:226–240`), so these are candidates for bleed *through walls* at the blackout edge. |
| Inner texels with M > 0.03 | — | 18 (6 m²), M ≤ 0.086 | 14 (5 m²), M ≤ ~0.07; all from the neighbourhood term |

**Not re-measured.** Needs the browser harness:
- walls, wall end caps and cross-pillar arms (`gen_level0.py:402`);
- exposure, noise, lamp, and the dim-room spots.

**Verdict.**
- The user-visible leak *inside* a blackout is fixed.
- The field lookup no longer crosses walls for any wall thickness or angle (7288047), which covers the v2 zone kit's 0.15 m and diagonal walls.
- **Still open:**
  - the visibility-free neighbourhood term, which bleeds at blackout rims (134 m²);
  - the ratio method's structural limit (§4.2, 1c);
  - everything else in §4.2 marked "open".
- Remaining work is ranked #13 and #14.

## 4.2 Root causes, ranked (measured before 046e9b6), with HEAD status

**1. Light-field leaks: the "漏光" the user saw.** The field multiplies baked light by M = Σw·s / Σw over fixtures within 5 m that are in line of sight.
- **(a) Cells with no fixture defaulted to fully lit.**
  - The code: `lightfield.js:119 @623578b`, `const M = den > 1e-4 ? num / den : 1;`.
  - Affected: 1,633 of 36,864 cells (4.4%); 375 inside solid geometry and 1,258 in free space, 83% of those in passages ≤ 2.5 m wide.
  - Why: fixture sites sit on the wall-grid lines, and the generator drops any fixture whose centre is solid (`gen_level0.py:629–631`). So 597 of 2,304 cells (26%) have no fixture, and narrow corridors and closets get none at all.
  - **HEAD: fixed** by the neighbourhood term (`lightfield.js:314–325`).
- **(b) Bilinear filtering through walls.**
  - The field is 0.6 m per texel, linear-filtered. Floors and ceilings sampled it with zero offset, so at a wall face the sample took 25% of the cell on the far side of the 0.3 m wall. Result: glowing lines along wall bases and tops on the dark side.
  - Wall end caps sample 0.3 m in front of themselves and can land in a lit cell.
  - Props, decals and paper use the same field.
  - **Measured inside the blackout** (r < 28 m unless noted):
    - floor above 3% of lit: 41.5 m², 29.2 m² of it from (a);
    - wall length above 3% / 10%: 152 m / 37.5 m of 933 m (max 18%);
    - ceiling above 3% / 10%: 2.7% / 1.1%;
    - glowing wall-base lines over the whole r < 36 m disk: 109 m at ~7% of the lit floor level.
  - With exposure at ~×10.5 the lit level in the dark, **a 10% leak displayed about as bright as a normally lit wall.**
  - Shots: `$D/shots/m3/grid_c.png` (a full-width glowing line at a wall base; a lit wall rectangle in a closet) and `$D/shots/m2/grid_a.png`.
  - **HEAD: fixed.** 046e9b6 fixed it for walls on the lattice; 7288047 fixed it for any geometry, using connectivity flags (`lightfield.js:277–300`, `shaders.js:31–60`). Walls, end caps and pillar arms have not been re-measured in the browser.
- **(c) A structural limit of the ratio method.**
  - M rescales each cell's own bake, which came from fixtures that are now dead. It cannot represent light arriving from distant fixtures that are still lit, and the radius (5.5 m at HEAD) ignores anything further away.
  - Result: blocky rims instead of real spill through doorways.
  - **HEAD: still true.** The new visibility-free neighbourhood term adds a bleed path at the rim (§4.1). The fix is P1-6, or the geodesic weights of P0-1.

**2. Dark frames were a flat grey-olive murk.**
- **Causes:**
  - a fake ambient `uExtraLight` 0.0065 at the default brightness 0.35, added to every surface;
  - a fog colour taken from the light level at the player's position (density 0.009/m);
  - auto-exposure pinned at `uMaxExp` 5.0, ×10.5 the lit-room exposure of 0.474.
- **Measured:**
  - blackout, lamp off: Y′ p5 0.12 / p50 0.21 / p95 0.28; whole-scene HDR contrast p99/p1 = 4.8 (2.3 stops); **no black pixel**;
  - a dark doorway seen from a lit room reads as grey haze, Y′ 0.28 (`$D/shots/m4/grid_lit_into_dark.png`).
- **Green shift:**
  - hue 55–56°, saturation 0.27–0.30 when lit → hue 63–75°, saturation 0.15–0.22 in the dark;
  - cause: the white-balance gain (0.82, 1, 1) (`camcorder.js:497`) applied to ambient and fog light that is not warm-tinted; fog (0.42, 0.38, 0.22) × WB gives hue 74°;
  - Kane names this exact failure: when "the lights get too dark, it gets too green" [K26].
- **HEAD: partly fixed.**
  - The fill is 0.0012 + 0.004·brightness (0.0026 at default), fading as exp(−0.35 d) (`game.js:98`, `shaders.js:87–88`).
  - Fog is scaled by local light (`shaders.js:79`), and the cap is +18 dB (`camcorder.js:443–466`).
  - White balance is unchanged. Not re-measured.

**3. The noise model.**
- **What the code did:** per-pixel white noise added in linear light with a floor term, clipped at zero (only the positive half survives), then a pure pow 0.45 curve, whose slope is infinite at black.
- **Test:** with ambient and fog zeroed, the HDR frame is exactly 0 except one far wall end (288 px, max 0.026). Yet the camera stage outputs mean Y′ 0.054 with 27% of pixels above 0.1, and the final frame has mean 0.097, std 0.039.
- **Character:**
  - high-pass noise in dark blocks is 0.036, against 0.0095 in lit midtones;
  - vertical autocorrelation 0.07, i.e. purely per-pixel;
  - essentially no chroma noise (|IQ| 0.007–0.012).
- It looks like digital high-ISO sparkle, not analog video (`$D/figs/noise_crop.png`).
- **HEAD: partly fixed.** Noise is now added after the gamma, σ = 0.5% × gain with gain = e/`uE0` clamped to 1–8, followed by a black clip (`camcorder.js:219–231`); the grey snow is gone.
- **Still open:**
  - per-pixel structure instead of 2–3 px horizontal luma grain;
  - no chroma streaks;
  - pure pow 0.45 with no linear toe;
  - no gain-driven desaturation.

**4. Lightmap data in dim areas.** **HEAD: all open.**
- **(a) Black holes from the denoise mask.**
  - `tools/blender/denoise_bakes.py:58–59` keeps the denoised value only where the raw bake was non-zero, so texels that got zero samples are forced to black.
  - Share of visible texels forced black: 37.3% where local brightness < 0.01; 10.6% at 0.01–0.03; 1.3% at 0.03–0.1. **152k texels** in all.
  - Once gained up, they become "leopard spots" on walls and ceilings in dim rooms (`$D/shots/m2/dim49_lampoff.png`, `$D/figs/islands_dim49.png`).
  - **The v2 zone pipeline calls the same script** (`tools/zones/encode.py` step 1).
- **(b) Lossy WebP of sqrt 8-bit** (`tools/level/encode_lightmaps.py:39, 54`, q90, 4:2:0 chroma). Error grows as light falls (median / p95, in stops):

  | Light level | WebP now | Lossless 8-bit sqrt |
  |---|---|---|
  | 0.003–0.01 | 0.24 / 2.03, chroma-ratio error p95 1.05 (colour garbage) | 0.058 / 0.14 |
  | 0.01–0.03 | 0.13 / 0.84 | — |
  | 0.3–3 (lit) | 0.01–0.017 / 0.04–0.06 | — |

  The v2 zone encoder already uses a log curve with push-pull fill.
- **(c) A noisy bake.**
  - 160 samples per pixel, no adaptive sampling (`tools/blender/build_level0.py:42, 75–76`), and no albedo or normal guides for the denoiser. Indirect-only areas come out blotchy.
  - The v2 `build_zone.py` defaults to **64** samples, also without adaptive sampling (`:58, 83`).
- **(d) Chunk seams.** Chunks are baked and denoised separately. Jumps across chunk borders are median 0.045 / p95 0.20 stops, against 0.003 / 0.05 inside a chunk.

**5. Auto-exposure metering and gain staging.**
- **Metering on log-average luminance** with a 1e-3 floor is dominated by black pixels. In the blackout with the lamp on it metered 0.0145, wanted ×20 and was capped at 5.0, so everything outside the beam was gained up.
- **Near a wall it cannot stop down.** At 0.45 m from a wall with the lamp on: exposure 1.68, 37.6% of the frame clipped (`$D/shots/m2/bo_nearwall_lamp.png`). A linear meter would pick about 0.06, but `uMinExp` 0.35 blocks it.
- **One variable drives both brightness and noise.** There is no clean "iris fully open" range before gain starts.
- **HEAD: partly fixed.** Metering is now the geometric mean of the log and clipped-linear averages (`camcorder.js:94`), with the +18 dB cap.
- **Still open:**
  - `uMinExp` is 0.35, equal to the lit-room exposure (`camcorder.js:443`), so the camera still cannot stop down for very close lamp-lit walls;
  - iris and gain are still one variable.

**6. The lamp.**
- **Rings.** `0.88 + 0.12·sin(90a)` drew a ring every 4°, a bullseye on every wall.
- **No spill.** The cone fades between 11.5° and 29.8° (`materials.js:20`) with no light outside it.
- **No bounce.** Outside the cone there is only the fake ambient, so walls look like cardboard.
- **Grey-green colour.** The lamp colour (1, 0.93, 0.80) (`materials.js:21`) goes grey-green on carpet through WB 0.82.
- **HEAD:** rings are faint and uneven (`shaders.js:72`). Colour, spill and bounce are open.

**7. Minor** (open)
- Lightmaps have no mipmaps.
- CCD smear weights (0.012, 0.008, 0.006) are too small to ever show (`camcorder.js:211`).
- Autofocus is a perfect raycast and never hunts in the dark (`game.js:512–541`).
- The camera stage writes to an 8-bit buffer.

**Checked, and not a leak**
- **The lamp has no occlusion test**, but it sits 12 cm from the lens, so anything the camera sees is also in the lamp's line of sight.
- **The probe for dynamic objects**: its 0.3 m texel centres coincide with wall faces, so it never averages across a wall. It only inherits the field leak.
- **Dead fixture panels**: their emission follows the live intensity.

## 4.3 Reference target

**Real 1990s consumer CCD camcorders in low light**
- **Sensitivity.**
  - Sony CCD-TR82: minimum illumination 2–5 lx at F1.8, recommended above 100 lx (OCR-garbled spec table) [VD].
  - Hi8 TRV98: f/1.4, built-in light, NightShot infrared [VC]. NightShot uses an infrared LED and a movable IR filter, "0 lux" [VI].
  - Our blackout is far below the minimum, so a real camera would give near-black plus noise, except where the lamp lands (inf).
- **Noise.**
  - Gain amplifies shot noise, which grows with the square root of the signal. Colour noise is the more objectionable kind, and VHS shows "snow" [VE].
  - Structure (inf from VHS bandwidths [VG]: ~333 px of luma and ~40 px of chroma per line): luma grain ~2–3 px wide, independent per line; colour noise as long horizontal smears, not per-pixel speckle.
- **Colour** desaturates as gain rises, and auto white balance gives up (inf).
- **Black level.**
  - NTSC black sits ~54 mV above blanking; a mismatched black reads as grey [VF]. That fits the lifted blacks in Kane's lit rooms (p1 Y′ 0.13–0.31, RES Part 2).
  - **(F) Measured against EMG stills, that explanation does not hold** (§4.6). Frames with dark objects in them reach Y′ ≈ 0.01. The high p1 of lit rooms comes from evenly lit yellow rooms with nothing dark in view, not from a raised black level.
  - The camera's black clip keeps true black near the pedestal while noise shows in the dark greys (inf).
- **Smear.** "a bright column of pixels extending above and below", much worse above 700 nm, so reddish [VB]. Blooming also streaks vertically [VA].
- **No lag or comet tails.** That was a tube-camera trait which CCDs removed [VA], so do not add trails. DNR ghost trails: UNVERIFIED.
- **Autofocus.** "In low-light situations, the auto focus responded sluggishly" [VC].
- **Gain pumping.** The film's team modelled the audio version: "the camera had an inbuilt compressor or limiter. So when things are quiet, the noise level really kind of rises up" [K41]. The video equivalent: gain and noise climb in darkness.
- **Lamp or flashlight.**
  - A hot spot plus spill; orange-peel reflectors smooth the beam.
  - An incandescent bulb's colour temperature "rapidly declines as the battery discharges" [VH].
  - Kane's look: "The flash is always on" [RES §2.1], i.e. frontal, flat light with a fast falloff (inf).

**Kane's dark scenes** (text sources only; no footage viewed)
- **14C:** "far larger and mostly unlit" [K1]; flashlights only (RES §2.5, fan wiki).
- **FF3:** "a dark, disheveled room"; Ravi "talks to the dying camera" [K1].
- ***Everything Must Go*:** "a dark, mostly empty area resembling a furniture store" [K1].
- **FF2 night vision:** UNVERIFIED. **(F)** Only a Fandom extract says so (§1.9). Do not base the dark look on it.
- **Principles:**
  - Kane: avoid "too dark, too green"; "If it's trying to be like a dark haunted house or a dungeon, it just falls apart"; "the context that does it".
  - James Wan: "The key here is to not make it look like a horror movie" [K26].
- **Design consequence:**
  - Keep dark stretches short, and treat them as an event (a power-down, gain visibly climbing).
  - Lamp-lit walls stay warm yellow.
  - Dark openings read as black voids from lit rooms.
  - Every dark space gets one motivated light (§1.1, rule 4).

**Numeric targets** (est; verify by watching)

| Scene | Target |
|---|---|
| Lit rooms | Unchanged: p50 ≈ 0.52–0.55 |
| Real darkness, lamp off | Output at the VHS pedestal 0.045–0.06 plus grain; p95 ≤ 0.08 |
| Lamp scene | Hotspot 0.45–0.65; bounce fill 0.10–0.20; frame p50 0.10–0.15; hue 55–60°, saturation 0.2–0.3; no rings |
| Dim rooms in normal play | p50 0.25–0.35 with clean gradients |
| Noise | σY′ ≈ 0.006 at 0 dB, rising to ≈ 0.035 at +18 dB |

## 4.4 Fix plan, with status at HEAD

| Item | What | Cost | Prototype result | HEAD |
|---|---|---|---|---|
| **P0-1 Light field v2** | 1. **Geodesic weights.** On the 0.6 m cell graph, with edges only where the raster segment between cells is clear, run Dijkstra from each baked fixture up to 7.2 m of path; w = exp(−d²/2σ²), σ ≈ 2.4 m. Light goes around corners and never through walls.<br>2. **No default to 1.** Empty cells take M from the nearest connected non-empty cell (precomputed once).<br>3. **Display at raster resolution.** A 0.15 m R8 texture (768²). Each fine cell mixes only the coarse neighbours it can see (a 4-bit mask); solid cells take the minimum of their free neighbours.<br>4. **Shader.** Floors, ceilings, props and decals sample `fieldAt(P.xz)`; walls sample at P.xz + N.xz·0.08. | ~1 day; no re-bake.<br>Texture +443 KB.<br>Fine-field rebuild 0.44 s in Node (current field build 0.34–0.36 s).<br>A changed fixture touches ~146 coarse and ~2.4k fine cells, ~1–2 ms, uploaded as a dirty rectangle. | Lamp off:<br>• wall-base leak line p95 0.255 → **0.060**;<br>• closet p50 0.204 → **0.050**. | **Partly done.** 7288047's connectivity flags implement step 3's "mix only what you can see" at 0.6 m (`lightfield.js:277–300`, `shaders.js:31–60`).<br>**Open:** steps 1–2 (geodesic weights; the neighbourhood term still has no visibility test) and the 0.15 m display. These are what fix the rims (§4.1). |
| **P0-2 Exposure, gain, noise** | **Metering.** Meter the clipped video level v = Σw·min(Y·e_prev, 1)^0.45 / Σw (same 32×24 pass). Servo e ← e·(T/v)^1.6, smoothed in log space: closes in ~0.2 s, opens in 0.6–1.2 s (pumping for free). T = 0.54.<br>**Range.** Exposure 0.02–~0.9 is clean "iris"; above that is gain (prototype cap 3.2 ≈ +11 dB).<br>**Brightness setting.** Delete `uExtraLight`; the setting scales T or the gain cap, and never adds light.<br>**Noise:**<br>• remove the linear-light noise;<br>• a Rec.709-style curve with a linear toe;<br>• luma noise σ = 0.006 + 0.03·gainDb/18 as 2-px horizontal grains, new each field;<br>• chroma noise as 15–25 px horizontal streaks, σIQ = 0.003 + 0.05·gainDb/18, gated off below Y′ ≈ 0.03;<br>• clip at 0 after the noise;<br>• saturation × (1 − 0.3·gainDb/18).<br>**Fog.** Colour × the field at the fogged point, or replace fog with veiling glare (2–4% of a wide blur). | ~1 day | **Lit spawn:** p50 0.517, 8.0% clipped (was 0.549, 8.6%).<br>**Blackout, lamp off:** p50 0.206 → **0.048**, p95 0.281 → **0.054**.<br>**Near wall with lamp:** 37.6% clipped (e 1.68) → **0.5%** (e 0.18); chevron wallpaper visible in the beam.<br>**Lit → dark doorway:** Y′ 0.277 → **0.10–0.11**. | **Partly done:** metering mix, +18 dB cap, noise after gamma, local fog, local fill.<br>**Open:** iris/gain split and the exposure floor; noise structure; linear toe; desaturation by gain; the fill still *adds* light. |
| **P0-3 Lamp** | **Beam:** I = I0·(0.10 + 0.90·exp(−θ²/(2·0.15²))) with a smoothstep edge between cos 0.55 and cos 0.25; optionally a ±10% low-frequency "dirty reflector" texture instead of rings.<br>**Colour:** ≈ (1.0, 0.80, 0.55) before WB (halogen under fluorescent balance).<br>**Battery:** intensity ∝ V², redder as it drains.<br>**One-bounce fill:**<br>• each frame, raycast the lamp axis against the grid plus the floor and ceiling planes;<br>• place a point light 0.3 m off the hit, with flux I0·0.9 sr·0.55/π·0.45;<br>• it emits only into the hit surface's hemisphere (so nothing leaks behind it), falloff 1/(d² + 0.8). | ~0.5 day; ~15 shader operations per pixel + 3 uniforms | `$D/figs/before_after_v2.png`, `proto_v3_grid.png`. The prototype kept the old colour, and its lamp frames came out grey (saturation ≈ 0.10), so the colour change is needed. | Rings softened; the rest is open. |
| **P0-4 Denoise mask** | Build the mask from the UV rectangles in `level0_geometry.json` (and the free raster cells for floors and ceilings), not from `raw > 0`. Re-run the denoise on the existing raw `.npy` files and re-encode. | Minutes; no re-bake | Removes the 152k holes. | **Open, in both pipelines.** The cheapest high-value item left. |
| **P1-5 Encoding and bake quality** | **Encoding.** Log luminance L8 = 255·(log2 Y + 10)/13 as lossy WebP q92, plus chroma ratios at 256².<br>**Mipmaps.** Enable them; atlas padding 3 → ≥ 4. **(F) Caution:** mipmaps can "cause leaks across UV charts as atlases get smaller" [L4]. Cap the mip level, or split floor and ceiling islands at walls (§4.5).<br>**Bake.** Adaptive sampling (64–1024 samples) plus albedo and normal guides for the denoiser. **(F) Drop the guides:** OIDN's lightmap filter takes colour only, and an irradiance bake has no albedo (§4.5). Spend the budget on samples in dim chunks.<br>**Seams.** Bake one texel of overlap and average the shared border. | **Size per chunk:** 16–46 KB + 3–6 KB, against 21–53 KB now. Lossless sqrt would be ~250–280 KB per chunk (~9–10 MB total, p95 0.07–0.10 stops).<br>**Bake time:** 36 chunks at 77–383 s each = 1.7 h CPU; 4× the samples ≈ 7 h. | **Dim-band p95:** 0.26–1.16 → **0.10–0.20 stops** (chunks 2_2, 4_2, 0_3).<br>**Lit band:** ≈ 0.07 stops. | v1 open. The v2 encoder already log-encodes; sampling, guides and seams are open in v2 too (64 spp default). |
| **P1-6 Bake the blackout state** | Re-bake the 9–16 chunks the 36 m disk touches with those fixtures off. At runtime, L = L_off + (L_on − L_off)·M_blackout. | 0.5–1.5 h CPU | Correct spill through doorways at the rim, and true black inside. | Open. It fixes the rim bleed in §4.1. |
| **P2 Camcorder behaviours** | • Autofocus hunting above +6 dB: a slower spring (ω 8.5 → 3) plus search sweeps (also a horror tell, §2.4 S3).<br>• Red-tinted CCD smear proportional to over-exposure, so an EXIT sign or lit doorway in a dark frame shows a column [VB]. | Small | — | Open |

**Not solved even in the prototype**
- The dim-room spots remain until P0-4.
- The lamp colour needs warming.
- Faint far-rim light remains near the 28 m line; it needs P1-6.

**A follow-up search is still needed** for:
- camcorder gain ceilings in dB;
- chroma signal-to-noise specs;
- frame-level descriptions of Kane's dark scenes. **(F)** Partly done: four EMG stills were measured (§4.6). No dark-scene still was found without web search. Gain ceilings and S/N are still open.

## 4.5 (F) Does the denoiser leak? Lightmap-side mechanisms, measured

**The question.** The denoiser runs over each whole atlas, colour only. In v2, islands sit 2 + 2 texels apart, and a 0.15 m wall is 3 texels at 20 texels/m. Can a lit island bleed into its dark neighbour inside the denoiser's reach? EXP §3.0 asks for walls ≥ 0.2 m against leaks, and P1-5 asked for denoiser guides.

**What the tools are**
- **OIDN** [L1]:
  - It has a separate `RTLightmap` filter, "optimized for denoising HDR and normalized directional (e.g. spherical harmonics) lightmaps". It "does not support LDR images", and its only image parameters are `color` and `output`: no albedo or normal.
  - The filters are convolutional neural networks.
  - With HDR input, `inputScale` is computed implicitly unless set. For tiled denoising, "`inputScale` *must* be set by the user to avoid seam artifacts".
- **Blender 4.5.17's compositor Denoise node** (checked locally in its Python API):
  - properties `use_hdr`, `prefilter`, `quality`; inputs Image, Normal, Albedo, HDR;
  - no lightmap mode and no `inputScale`;
  - [Inf] so it runs OIDN's generic RT filter.
- **Our pipeline.**
  - `denoise_bakes.py` runs it with prefilter ACCURATE and HDR, colour only, over each whole atlas. It masks with raw > 0 (`:58–59`).
  - v2's `build_zone.py` pads each island by 2 texels (`:63`, `:217`), so islands sit 4 texels apart. It bakes with `margin=PAD+2`, EXTEND (`:475`), which fills the gap with each island's edge colour.

**Test 1: a synthetic atlas through the repo's own denoiser settings**
- Scripts: `followup/denoise_test/gen.py`, `dn.py`, `analyze.py`.
- **Setup.**
  - A lit island (1.0 ± 15%) sits beside a dark island at gaps of 0–32 texels. Both islands are 48 × 48 texels.
  - The dark island's true mean is 0.30% of the lit level. It is simulated as 64 samples per texel with rare hits, so 27% of its texels are exactly zero.
  - The gap is filled with zeros (like v1) or with the islands' edge colours (like v2's EXTEND).
  - The control is the same dark island alone.

| Gap (texels) | Excess in the dark island's first texel, % of the lit level: zero fill | EXTEND fill | How far it reaches |
|---|---|---|---|
| 0 (one continuous image) | +0.70% (≈ 2× the dark level) | +0.59% | The first texel only |
| 2, 3, 4, 8, 16, 32 | ≤ +0.02% | ≤ +0.03% | None |

- **Island edges** that face an empty, zero-filled gap come out darker than the island's interior: by 15–30% on the dark island, and by 2–8% on the lit one (1–5% with EXTEND fill). Both pipelines bake with an EXTEND margin that fills the padding (v1: 6 texels, `build_level0.py:256`; v2: 4 texels), so this applies only where an island borders unfilled atlas space.
- **The raw > 0 mask** then darkens the dark island by ~30%, because its zero-sample texels are forced to 0 (the known P0-4 problem).

**Test 2: the real bakes** (`real.py`)
- All 36 v1 chunks.
- **Dark texels** have a 9 × 9 local mean below 1% of the chunk's lit median. Distance is measured to the nearest bright texel (above 30%).

| Distance from a bright texel | Dark texels | Denoised / raw |
|---|---|---|
| 3–4 texels | 1,538 | 0.76 |
| 5–8 | 17,005 | 0.75 |
| 9–16 | 53,123 | 0.79 |
| 17–32 | 91,652 | 0.83 |
| > 32 | 100,321 | 0.90 |

- **Near bright texels nothing is brightened**, so there is no bleed.
- **Instead the denoiser removes 10–25% of the energy in dim areas**, more near bright regions. [Inf] It suppresses the rare bright samples that carry much of a dim texel's mean.
- **v2.** The `z_test` chunk agrees (0.73–0.81 within 16 texels). The `lobby` zone was still baking and had almost no dark texels.

**Test 3: atlas-wide brightness** (`gen2.py`)
- The same islands were placed in a dim atlas and in a bright one.
- The denoised dark island differs by −3.7% in mean (texel-wise median 8%). Mid and lit islands differ by ≤ 0.5% (texel-wise 2%).
- [Inf] Each chunk's implicit `inputScale` is therefore a small contributor to chunk seams (§4.2 4d: median 0.045 stops).

**Conclusions**
1. **The denoiser is not a leak path.**
   - Light does not cross v2's 4-texel padding, nor a 3-texel unlit strip under a 0.15 m wall.
   - The inferred mechanism does not occur with OIDN in Blender 4.5.17 at the repo's settings (synthetic data plus the real v1 bakes).
2. **Lightmaps do not need EXP's "walls ≥ 0.2 m"**, provided mipmaps stay off (point 4). The runtime field already copes with any wall thickness (7288047).
3. **What the denoiser does do.**
   - It darkens dim areas by 10–25%.
   - It darkens island edges that face unfilled atlas space, which shows as seams.
   - The mask punches holes (P0-4).
   - **Fixes:**
     - more samples in dim chunks;
     - an EXTEND margin at least as wide as the padding (both pipelines have one now);
     - P0-4.
   - **Drop the guides from P1-5.** OIDN's lightmap filter takes none. Our bakes are irradiance only (`pass_filter={'DIRECT','INDIRECT'}`, no colour, `build_zone.py`), so an albedo guide is meaningless. The islands are planar, so a normal guide adds nothing [Inf].
4. **Mipmaps would add a real leak path.**
   - Bakery's manual: mipmapping can "cause leaks across UV charts as atlases get smaller" [L4].
   - With 4 texels between islands, mip level 2 and up mixes neighbouring islands.
   - Floors and ceilings that run under a 0.15 m wall span it with only 1.2–3 texels at 8–20 texels/m, so mip level 1–2 mixes the two rooms.
   - **Rule.** Either leave lightmaps without mipmaps, or cap `TEXTURE_MAX_LEVEL` so that a mip texel never spans a wall, or split islands at walls with ≥ 2^level texels of padding.
5. **Texel validity is the bake-side leak to watch** (not measured yet).
   - Sample points inside geometry see backfaces.
   - *The Witness* tagged backfaces in each hemicube, discarded samples that saw too many, and rebuilt them "from the nearest valid samples" [L5]. Bakery's "Adjust sample positions" exists to "prevent lighting leaks" [L4].
   - **For zonekit:** count texels with raw = 0 that are not under a wall (wall stubs, diagonal walls, props against walls).
6. **Other engines.**
   - Godot: for "purely indoor scenes", disable the environment "to avoid light leaks". OIDN "better preserves detail and reduces seams across different objects" than its default JNLM denoiser [L2].
   - Unity's default chart padding is 2 texels. Its manual does not say whether its filters respect chart borders [L3].

**Not done.** These need the browser harness and a finished `lobby` bake:
- walls, end caps and pillar arms at HEAD;
- exposure, noise, the lamp, dim-room spots and white balance;
- any v2 zone in the dark;
- spill and seams where separately baked zones join (7288047).

Rerun `harness.mjs` on `lobby` once its bake has finished.

## 4.6 (F) What the darkest frames should measure, and a calibration step

**EMG stills**
- Four images from K18's article, JPEG 1280 × 960. They are re-encoded YouTube frames, so treat them as indicative.
- Rec. 601 luma; files in `followup/stills/`.

| Still | p1 Y′ | p5 | p50 | p99 | Hue / saturation |
|---|---|---|---|---|---|
| The sign room, wide and evenly lit | 0.21 | 0.32 | 0.59 | 0.88 | 56° / 0.54 |
| The hazmat crew at the cut wall | 0.024 | 0.23 | 0.82 | 0.87 | 48° / 0.35 |
| – the cavity behind the drywall: a dark void seen from a lit room | 0.001 | 0.005 | **0.047** | — | 27°, warm brown |
| The outpost desk, with a CRT and radio gear | 0.012 | 0.026 | 0.29 | 0.93 | 55° / 0.44 |

- A fifth image is an analysis graphic on a yellow card, so it is excluded.
- EMG is a film-era release (2026); the 2022 tapes may be graded differently.

**What this sets**
1. **Black is black in Kane's frames** whenever something dark is in view: p1 ≈ 0.01.
   - The lit-room p1 of 0.13–0.31 (RES) means nothing dark was in view; it is not a raised black level.
   - So the lamp-off target (0.045–0.06 plus grain, §4.3) is right for **voids**.
2. **Dark openings seen from a lit room:** median Y′ ≈ 0.04–0.06, warm, not grey. The prototype's 0.10–0.11 (§4.4 P0-2) is about twice too bright.
3. **Kane's "too dark… falls apart" is about spaces, not voids** [K26].
   - Keep the playable space readable: lamp scene p50 0.10–0.15 (§4.3), and keep dark stretches short.
   - Let openings and far rooms go black.

**Display variance: an in-world calibration step**
- **PLUGE.**
  - The PLUGE section of the SMPTE bars has three bars: 3.5 IRE (4% below black), 7.5 IRE (black) and 11.5 IRE (4% above black).
  - "When a monitor is properly adjusted, the rightmost pluge bar should be just barely visible", while "the left two should appear indistinguishable from each other and completely black" [VK].
  - PLUGE was "designed to ensure that the camera and monitors would not be calibrated too dark" [VJ].
- **Proposal.**
  - The tape opens on a leader: colour bars with PLUGE, then a slate. Both are objects a 1990s camcorder or VCR would show.
  - The player turns a **display** black-level control until the right bar just shows and the left two merge. It acts after the VHS chain, with noise off on this screen.
  - Store the setting. Offer the screen again from the pause menu ("picture / tracking").
- **What changes in P0-2.** Its brightness setting becomes this display-side calibration. Exposure targets stay fixed, and the scene is never brightened to compensate.
- **Other guidance.** XAG 102 links an external guideline, "Provide an option to adjust contrast" (unchecked). The Level Design Book gives no calibration guidance [W26].

**Still open:**
- camcorder gain-up ceilings in dB;
- chroma and VHS signal-to-noise specs;
- any measured dark scene from Kane (14C, the FF3 dark room).

---

# Part 5 — Level geometry: measured stats and generator changes  (User #1; feeds #4, #5)

**Method.**
- A copy of `tools/level/gen_level0.py` with its outputs redirected to scratch produced `collision.png` and `nav.png` **bit-identical** to `public/levels/level0`. Re-running `place_features.py` the same way gave identical features, which allowed exporting the wall lattice, the zones and the route.
- **Definitions:**
  - **Opening:** a free run along the 2-px wall band of a 1.2 m lattice line, with a wall on at least one side.
  - **Hole in a wall:** an opening with wall on both sides.
  - **Crossing width:** the width of the run that contains the crossing point.
  - **Paths:** BFS on the nav bits (player bits, cracks included).
  - **Local width:** morphological opening with discs.
  - **Sightline:** the longest of 4 cardinal rays from each 1.2 m cell centre.
- **Scripts:** `/tmp/claude-0/s/966232576945/scratchpad/research_v2/passage_widths/`
  - `scripts/metrics.py`: takes any lattice `.npz` and prints every metric below; a candidate build check.
  - `openings_map.png`: the current map, colour-coded by opening width.
  - `gen_patched.py` (the small patch) and `proto/gen_v2c_proto.py` (the district prototype).
  - Outputs: `metrics_final.txt`, `metrics_v2c.txt`.

## 5.1 The current map, measured

**Why widths come in fixed steps.**
- Every opening is one of 0.30, 0.45, 0.90, 1.50, 2.10, 2.70 or 3.30 m. The rule is *n* × 1.2 m − 0.3 m: each wall segment is rasterised 1 px (0.15 m) past both of its ends (`gen_level0.py:380–386`).
- **Nothing exists between a 0.9 m slot and a 2.1 m gap.**
- Wide holes in actual walls barely exist: there are only 4 holes of 3.3 m that are not pillar-to-pillar spans.

| Clear width | Door-like openings | Share of passable | Where they come from |
|---|---|---|---|
| 0.30 m | 95 | can't be passed | A cross-pillar arm next to a 1.2 m block (43), or a wall end (52) |
| 0.45 m | 14 | 3% | Cracks cut automatically wherever the path detour is ≥ 10 cells (`gen_level0.py:550–587`) |
| **0.90 m** | **213** | **42%** | One-segment gaps |
| 1.50 m | 78 | 16% | A block next to a cross pillar (pillar zone) |
| 2.10 m | 198 | 39% | Two-segment gaps (≥ 21 of them in the maze) |

- **Holes with wall on both sides, under 3.6 m:** 455 in all.
  - 0.3 m: 52 · 0.45 m: 14 · 0.9 m: 120 · 1.5 m: 48 · 2.1 m: 68 · 2.7 m: 12 · 3.3 m: 141.
  - The 3.3 m holes are almost all pillar-to-pillar spans.
  - Outside the maze, 0.9 m holes outnumber 2.1 m holes about **2 : 1** (102 vs 47 on the wall lattice).
- The wayfinding pass counted differently (all openings ≤ 2.4 m: 28% at 0.9 m, 54% at 2.1 m). Both counts agree there is no middle width.

**What the player passes and sees**
- **Along the scripted route:** the camera sees **139 distinct door-like openings** within 15 m line of sight, and **59% are under 1 m**:
  - 63 are 0.9 m slots;
  - 14 are 0.3 m slots nobody can pass;
  - 5 are 0.45 m cracks, only one of which belongs to the story.
- **The scripted route itself** (228 m):
  - crosses 4 × 0.9 m (2 in segment C, 2 in D), 1 × 0.45 m crack, 1 × 1.5 m and 5 × 2.1 m;
  - that is a doorway every 26 m and a 0.9 m one every 72 m;
  - the route is not the worst part; **the feeling comes from what is visible around it.**
- **250 random shortest paths** (11,654 m in all):
  - 9.0 doorways under 2.4 m per 100 m: 39% at 0.9 m, 44% at 2.1 m, 10% at 1.5 m, 6% cracks;
  - **narrow ones (< 1.3 m): 3.5 per 100 m**.
- **By zone** (narrow per 100 m, and the share of doorways crossed there that are narrow):

  | Rooms | Corridors | Open | Maze |
  |---|---|---|---|
  | 4.2 (49%) | 2.4 (53%) | 3.5 (37%) | 0, but 29 doorways per 100 m, all 2.1 m |

- **Random 25–60 m trips:**
  - a doorway every 11 m, and a 0.9 m one every 29 m (about every 20 s at walking pace);
  - **72% of trips pass at least one 0.9 m doorway**.

**Why they read as doors.**
- 0.9 m is exactly a real 36-inch door. But these are full height: 0.9 × 2.75 m with no lintel, because the Blender build extrudes every raster wall from floor to ceiling.
- Their jambs are 0.3 m deep.
- They are seen through a **52° vertical FOV** (`game.js:39`; DES still says 62°). Real 1990s camcorders were 31–37° vertical (RES B2), so **widening the FOV is not the fix.**

**Which generator stage makes the 0.9 m holes.** Counts are gaps in a wall line with wall continuing on both sides, after each stage.

| After stage | 0.9 m | 2.1 m | 3.3 m |
|---|---|---|---|
| Open (pillar) zones | 2 | 2 | 0 |
| + rooms | 80 | 36 | 1 |
| + corridors | 95 | 45 | 2 |
| + maze | 96 | 66 | 4 |
| + extra stubs | 98 | 66 | 4 |
| + `connect_all` (11 segments removed) | 102 | 68 | 4 |

**The rules responsible**
- **Room doors** (`gen_level0.py:178`): a one-segment door is forced on sides shorter than 5 segments and chosen 60% of the time otherwise, so about 66% of room openings are 0.9 m.
- **Corridor side gaps** (`:140–144`): a 10% chance per segment of a gap 1–2 segments long.
- **Corridor width** (`:125`): 20% of hallways are 1.2 m between walls, i.e. 0.9 m clear.
- **`connect_all`** (`:364–371`): joins areas by removing a single segment.
- **Pillar zone** (`:196–199`): 30% random 1.2 m blocks next to the crosses. Cross arms reach 0.75 m from the centre (`:402`) and walls overhang 0.15 m, leaving 1.2 − 0.75 − 0.15 = **0.3 m slots**.

**Corridors, rooms, sightlines, dead ends**
- **Corridors** (two parallel walls facing each other for ≥ 3.6 m):

  | Clear width | Total length | Runs | Longest |
  |---|---|---|---|
  | 0.9 m | 64 m | 8 | 15.6 m |
  | 2.1 m | 295 m | 46 | 16.8 m |
  | 3.3 m | 128 m | — | — |

  Plus 24 short 0.9 m slots, 1–2 segments long.
- **Rooms:**
  - 95 enclosed rooms of ≥ 6 m²; median 26 m² in the rooms zone; the largest 120 m²;
  - **28% have only 0.9 m exits**, and 10 have a single exit;
  - also 149 pockets under 6 m² (2.1 × 2.1 m maze cells and slivers).
- **Sightlines:**
  - median **17.3 m**; 28% of the floor has a view ≥ 25 m, **7% ≥ 40 m**;
  - the pillar zone median is only 13.7 m, because of clutter: 131 crosses plus 75 blocks;
  - corridors 23.3 m, maze 6.5 m;
  - in the pillar zone a 5 m disc fits on only 45% of the floor and a 7.35 m disc on 16%.
- **Dead ends:** 20 one-cell pockets.
- **Zone shares:** open 31%, rooms 46%, corridors 19%, maze 3%.

**The map is not cramped; it is two-sided.**
- Closing every opening under 2.4 m still leaves 76% of the floor connected, and a 5 m disc fits on 56% of the floor.
- So the map is either porous open area or closed boxes with door-holes. **The middle is missing:** rooms joined by wide openings, plus set pieces.
- There are **0 set pieces** and 14 props over 13,271 m².

## 5.2 References

- **Kane's spaces.** See §1.6: doorless openings, vast rooms, half walls, narrowness only as a hide, escape or climax moment, doors as events.
  - Film crew: "Our first AD got lost" [K23]; areas got names such as the "Vertigo Room"; crew needed maps [K21].
  - **No Kane source gives real widths.**
- **(F) Real-world anchors** (use these, then apply "slightly wrong" offsets)
  - **1991 US accessibility rules (ADAAG)** [W62]:
    - an accessible route is at least "36 in (915 mm)" clear, or "32 in (815 mm) at a point" for at most 24 in of depth (4.3.3, 4.2.1);
    - doorways have "a minimum clear opening of 32 in (815 mm) with the door open 90 degrees", "measured between the face of the door and the opposite stop" (4.13.5);
    - where a route is under 60 in wide, 60 × 60 in passing spaces are needed at most every 200 ft (4.3.4);
    - tables and counters stand 28–34 in high (4.32.4).
    - [Inf] So a 1990s door is ≈ 0.82–0.86 m clear: the 32 in minimum, or a 36 in leaf less its stops. Our 0.9 m slots are door-sized; they read wrong because they are full-height holes with no leaf or lintel.
  - **Kitchen cabinets** [W63]: base cabinets 24 in (610 mm) deep and 34½ in high; countertop 36 in (910 mm); wall cabinets 12 in (300 mm) deep, 30 or 42 in high, 18 in (460 mm) above the counter.
  - **The original photo, measured** (`followup/photo_measure/dsc00161.py`).
    - **Method.**
      - DSC00161's EXIF: a Sony Cyber-shot, 6.1 mm, 12 Jun 2002.
      - The four visible 4-ft linear troffers (96, 66, 50 and 42 px wide, seen broadside) fit one horizon at row ≈ 142 px and a ceiling 1.34 m above the lens; residuals ≤ 1.2 px. The focal length cancels out.
      - The partition ends meet the floor at rows ≈ 394 (left) and ≈ 424 (right).
    - **Result.**
      - The gap is 1.07 × the camera height across, and ~0.3 × the camera height deeper on the left side.
      - With the camera at 1.3–1.6 m (ceiling 2.6–2.9 m), the opening is **1.45–1.8 m**, most likely ≈ 1.5–1.7 m.
    - **Assumptions:** 4-ft fixtures, principal point at the image centre, no roll.
  - **Kane's offsets.** His ceiling tiles are 1.27 × 1.14 m (RES §2.1), against a standard 4 × 2 ft (1.22 × 0.61 m) tile: about 4% longer, and nearly square. [Inf] Keep ordinary items at real sizes ±5–10%, and keep the big distortions for authored set pieces.
  - **Not anchored:** the UBC corridor minimum (no source loaded), and 1990s CRT and VCR sizes.
- **Metrics (The Level Design Book)** [G1]:

  | | Door (W × H) | Minimum hallway | Player collision width |
  |---|---|---|---|
  | Unity | 1.25 × 2.5 m | 2.0 m | 1.0 m |
  | Unreal | 1.10 × 2.20 m | 1.50 m | 0.60 m |
  | Source | 56 × 112 in | 64 in | 32 in |
  | Real-life US | 36 × 80 in | 48 in | — |

  - "The minimum hallway width should be at least double the player width", and even then it "will feel a bit narrow and uncomfortable."
  - Ours: the player collider is 0.4 m (`player.js` radius 0.2); the entity's is 0.72 m (`tallone.js:7`, radius 0.36); the eye is at 1.6 m (`player.js:7`), so doors read at real size.
- **Circulation** [G2]: "Narrower areas will feel more like secondary circulation"; without a clear hierarchy a map "will function like a maze".
- **Generation.** Spelunky carves a guaranteed solution path first, then fills the rest with side rooms [G3]. Unexplored uses loops instead of trees, and one-way doors to cut backtracking [W29].

## 5.3 Width rules (clear widths)

| Class | Width | Above the opening | Where | Target share of wall holes |
|---|---|---|---|---|
| Crack | 0.45 m | Torn drywall, lit from behind | Authored only (see below) | ≤ 1% |
| *Not allowed* | 0.5–1.0 m, full height | — | **Nowhere.** A cleanup pass fills accidental slots. | 0 |
| Door | 1.05–1.2 m (0.9 m only as a framed door with a leaf) | Lintel at 2.1 m plus casing | Named doors (house, office, service), closets, an optional office pocket | ≤ 15% overall, ≤ 10% in ordinary rooms |
| Side opening | 1.5–1.8 m | Lintel 2.1–2.2 m, or none | Side rooms off halls | 25–30% |
| Wide opening | 2.1–3.6 m | Soffit at 2.4 m on about half; otherwise full height | Room to room; anything on the main route | 35–45% |
| Wall removed / wall end | ≥ 3.6 m | — | 15–20% of shared walls between ordinary rooms; district gates | (extra) |

- **Main route:** every opening ≥ 1.8 m, except named chokepoints (the crack, the house door).
- **Ordinary rooms:** 3–5 doorways per 100 m of walking, ≤ 0.6 of them narrow.
- **Corridors:**
  - halls 2.1–2.7 m clear, plus 3.3–4.5 m grand halls for sightings;
  - 1.5 m service links only up to 6 m long; **no 0.9 m hallways**;
  - at least 2 straight halls ≥ 40 m.

**Which openings stay narrow, and why.** This is the user's "some narrow is fine, but not all".
1. **Authored cracks** are the escape tool: the entity cannot pass them (DES §5), just as the film's pirate cannot follow through narrow gaps.
   - Today 14 random cracks plus 95 lookalike 0.3 m slots teach the player nothing. Cracks must be rare and marked the same way every time: light behind, Dan's marks.
   - **Budget (reconciled):** 1 teaching crack at the rope cut, 1–2 escape cracks in the dark sector (or loops instead), and 1 into the exit pocket. **3–4 per map, all authored.**
2. **Doors inside set pieces** use domestic or office sizes, so these copies of real places feel real.
3. **One "tight corners" pocket** (≤ 6–8% of the floor; the maze edge) for the voice-lure dead end. 0.9 m openings are allowed only here.
4. **One "slightly too narrow" hallway** as a named curiosity. This is Kane's own example [K25].
5. **Design suggestion:** make the 2.9 m entity stoop under 2.1 m lintels (about +0.5 s per door), which gives narrow doors a gameplay meaning.
- **Kane cross-check.** §1.6 suggests that at most 5–10% of openings be "slightly too narrow" (0.6–0.9 m) as named features. That is consistent with the above: the narrow ones exist, but only as authored items, never as the generator's default.
- `DESIGN_V2.md` §4.1 already proposes a similar hierarchy. These numbers support it, with one nuance: 0.9 m is acceptable only as a framed door, never as a full-height hole.

**The quickest patch** (both passes found it)
- Drop the 2 × 2 px vertex square at *free* wall ends. A one-segment door then goes from 0.9 to **1.5 m** clear, and a two-segment one from 2.1 to **2.7 m**.
- Real corners keep their square, because another wall shares the vertex.
- The geometry pass's "small patch" goes further (§5.8):
  - sampled opening widths, no 0.9 m hallways, no random pillar blocks;
  - `connect_all` cuts of 1.8 m;
  - a slot filler;
  - 3 cracks instead of 14.

## 5.4 Districts (merged: wayfinding identity + geometry spec)

Shares are of the 13,271 m² torus. Names follow DV2's A1 list.

| District | Share | Geometry | Palette | Sound | Landmark |
|---|---|---|---|---|---|
| **Pillar Hall** (spawn) | 12–15% (e.g. 57.6 × 28.8 m) | • Crosses 0.6 m thick with 1.5 m arms on a 4.8 m grid, all present except one deliberately offset.<br>• No random blocks; ≤ 4 partitions, run pillar to pillar.<br>• Gates 2.4–4.8 m.<br>• Prototype median view 29–34 m. | Base yellow, brightest | Full hum | Blue tape square; tally marks on a pillar; the camp's work lamp in the vista |
| **Ordinary yellow rooms** ("Lobby rooms") | 35–45% | • Rooms by recursive splitting (BSP), 3.6–19 m per side. Prototype: median 23 m², p90 96 m²; 48% of the area in rooms > 80 m².<br>• 15–20% of shared walls removed, giving L-shaped merged rooms.<br>• Partition stubs. | Base yellow | Hum | Embedded set pieces (§1.8: half-kitchen nook, greeter, sale signs…) |
| – Expedition rooms (camp) | (variant) | A lit room with ≥ 2 exits; the line leaves through the widest | Blue tarp, white work-lamp pool | Radio loop | Camp + wall map |
| – Wet rooms | (variant) | After the cut, between the cut and the kitchen | Darker carpet, tide-marked ceiling tiles, buckets | Drips, squelching steps | A collapsed tile over a puddle |
| **Long Halls** | 12–15% | • Three parallel halls (2.1 / 3.3 / 2.1 m clear), 40–58 m straight, lined up across two 28.8 m blocks.<br>• 1.1–1.2 m half walls with a wood cap, which need a **separate sight raster**: they block movement but not sight, audio occlusion or the light field.<br>• Side rooms 3.6–8 m with 1.2–2.4 m doors; cross-links every 10–15 m. | Chevron "classic" wallpaper with wood baseboard; older, warmer, dimmer tubes | Ballast buzz at a different pitch (e.g. `hum_loop_b` at rate 1.06) | The rope tied round a pillar; the sighting hall |
| **Household pocket / kitchen** | 6–8% | Template of ~12 × 14 m (est):<br>• living room 7–8 × 8–10 m;<br>• kitchen 3.6 × 4.8 m (cabinets and hood, no stove);<br>• closet 2.4 × 3.6 m;<br>• ceiling 2.4 m with a soffit at the edge;<br>• a 2.4 m front opening and a 1.05 m back door. | Linoleum, cabinets; beige walls and small round lights (FF2 [x]) | TV (audible 25–40 m along paths), fridge, clock | **The TV** |
| **Dark rooms** | 6–8% | • Rooms 3.6–10 m with 1.5–2.4 m openings.<br>• Bounded by walls, so the blackout edges sit on walls (which also helps the light field).<br>• Must contain loops and the escape cracks (§2.4). | White drywall with black base (14C) | Silence, low HVAC | **Before the blackout:** one working row of fixtures marks the way.<br>**After it:** retroreflective arrows and the red crack glow. |
| **Tight pocket** (maze edge) | ≤ 6–8% | 1.2 m cells; 0.9 m openings allowed **only here** | Close | Dry, close | None (claustrophobia); the voice-lure dead end |
| **Exit pocket** | 4–6%, sealed | • A white hallway 1.8–2.1 m wide, 20–30 m long, to the fire door.<br>• Its only entrance is the crack, on all four sides, including the ones that wrap around the torus. | White walls (FF1's white hall) | Phone (after the blackout) | EXIT sign |

## 5.5 Reserving space for set pieces and landmarks

1. **Macro plan as data.** District shapes on the 2.4 m cell grid with jittered borders (not straight 28.8 m walls), the main-route order, and set-piece anchor points.
2. **Stamp templates first.**
   - A template has:
     - a footprint in multiples of 1.2 m, with rotation and mirroring;
     - interior walls and openings, including lintels;
     - door slots (position, side, width);
     - props, a light-fixture override, a ceiling height, sound emitters.
   - Their cells are marked locked, plus a 1-cell apron in front of each door slot. The current generator already declares a `locked` array that nothing uses (`gen_level0.py:74`).
3. **Fill the rest of each district with rectangles,** split recursively to the district's room-size range.
4. **Every wall is the boundary between two rectangles.**
   - Openings are cut for each adjacent pair from a **policy table keyed by district and room kind**. This is what makes the width distribution controllable.
   - Template door slots are the only way into a template.
5. **Validate, and re-seed on failure:**
   - the main route exists;
   - the entity graph connects every non-sealed cell;
   - sealed pockets are reachable only through their cracks;
   - every landmark is visible from the main route at ≥ 15 m, or audible at 25–40 m;
   - a new landmark or space type appears at least every ~60 m of the main route (est).

## 5.6 Keeping the wrap-around map navigable
- **Main route first, loops elsewhere** (Spelunky [G3]).
  - Side areas are loops, not trees.
  - Only 2–4 authored dead ends, such as the voice-lure room: the Lifeform lures prey into dead ends [RES §3].
- **Width hierarchy:** the main route wide, side rooms narrower (§5.3).
- **District identity.**
  - Each district changes one palette element and one sound (§5.4).
  - Borders are long walls with 1–2 gates and a carpet-tone seam, as in the film [K21].
  - Junction rooms of at least 8 × 8 m each get a landmark.
- **Guide lines in sequence:** red rope → cord → TV sound → the EXIT glow behind the crack (§3.4).
- **Every landmark is unique on the torus.** Keep straight sightlines under ~60 m, so the 115.2 m repeat is never in view (the far plane is 80 m, `game.js:39`).
- **Use the loop once, on purpose:** a revisit past a known landmark with something moved (Kane's rule 2: "because the building shifted").

## 5.7 Problems found while prototyping (these apply whichever toolkit builds the next map)
1. **The nav rule can silently block the entity.**
   - Nav bits use the longest free run inside each 1.2 m cell edge: ≥ 6 px means the entity can pass; 3–5 px means player only (`gen_level0.py:823–841`).
   - An opening under 1.8 m centred on a lattice corner splits into two runs under 6 px, and quietly becomes player-only. The first prototype made **236 doors impassable for the entity** and broke its graph into 67 pieces.
   - Fix: centre such openings on segment midpoints, or compute the bits from the whole run.
   - **Always check connectivity on the entity graph**, not only the player graph.
2. **1.2 m contacts between two rooms** can only hold a 0.9–1.2 m slot. Keep them closed, or merge the rooms. There were about 125 such pairs per map.
3. **"Nearly the whole wall" openings need a minimum.** Without one, a 2-segment wall gets a 1.2 m door. Use at least 2.4 m, or merge.
4. **Run a slot filler** after cutting openings. It fills free runs of 0.15–0.6 m along walls unless they are authored cracks: 11–22 per map.
5. **Cross pillars:** either merge partitions into the pillar arms, or keep ≥ 1.2 m clearance from them.
6. **Every geometry change means a full re-bake.** The last bake took 6,083 s for 36 chunks (`tools/level/out/logs/bake_level0.log`).
7. **Light field with thin walls.** The geometry pass estimated that 0.6 m field texels would weight the far side of a wall at ~25% for 0.3 m walls and ~37% for zonekit's 0.15 m walls (unverified). 7288047's connectivity-aware `fieldAt` now avoids this for any wall thickness or angle (§4.1). What remains is the visibility-free neighbourhood term (P0-1, steps 1–2).

## 5.8 Measured results (same metrics script throughout)

| | Current map | Small patch | District prototype (3 seeds) |
|---|---|---|---|
| Wall holes under 1.0 m | 41% | 2% | 0% (+1 crack) |
| Wall holes ≥ 2.4 m | 34% (mostly pillar spans) | 63% | 56–58% |
| Narrow doorways per 100 m, whole map | 3.5 | 1.1 | 2.3–2.7 |
| — in ordinary rooms | 4.2 | 1.2 | **0.3–0.6** |
| — in the pillar hall | — | — | 0 |
| — excluding the narrow-door pocket | — | — | ≈ 1.2 (mostly 1.2 m side-room doors off the long halls) |
| — inside the narrow-door pocket (by design) | — | — | 17–20 |
| Doorways per 100 m | 9.0 | 5.5 | 6.1–6.4 |
| Cracks / impassable slots | 14 / 95 | 3 / 0 | 1 / 0 |
| Median view; share of floor with a view ≥ 40 m | 17.3 m; 7% | 16.1 m; 8% | 22–23 m; **20–22%** |
| Share of floor where a 5 m / 7.35 m disc fits | 56% / 34% | 60% / 33% | 62–64% / 30–33% |
| Dead-end pockets | 20 | 22 | 0 |
| Exit reachable without the crack | yes (61 m) | yes | **no**: the entity reaches 0 of 576 exit cells; the hall to the fire door is 115–130 m |

- The small patch cuts narrow doorways by **69%** (3.5 → 1.1 per 100 m).
- The prototype runs in **0.3 s** per map.

## 5.9 Acceptance checks (run `metrics.py` as a build check)
- **Slots and cracks:** 0 accidental runs of 0.15–0.6 m, and the set of cracks equals the authored list.
- **Narrow crossings:** ≤ 0.6 per 100 m in ordinary rooms; ≤ 1.2 per 100 m over the whole map, outside narrow-on-purpose pockets.
- **Wide holes:** ≥ 50% of wall holes are ≥ 2.4 m.
- **Views:** ≥ 40% of the floor with a ≥ 25 m view, and ≥ 15% with a ≥ 40 m view.
- **Open space:** a 5 m disc fits on ≥ 55% of the floor.
- **Connectivity:** the entity graph is one piece, apart from sealed pockets.
- **Main route:** exists, with minimum width ≥ 1.8 m except at chokepoints.
- **Exit:** reachable only through its crack.
- **Dead ends:** only where authored.
- **Uncertain:** the set-piece sizes, the ~60 m landmark spacing and the 6–8% pocket cap are estimates. The prototype used the old 1.2 m lattice with 2-px walls; with 0.15 m walls, author widths as clear widths.
- **(F)** Door, route and kitchen sizes are now anchored (§5.2). The ~60 m spacing matches Kane's "a new space every 1–2.5 min" at an exploring pace (§2.9). The pocket cap is still an estimate.

---

# Part 6 — Consolidated recommendations for Tape 1 v2

## 6.1 Ranked by impact on the player's experience

Ranking weighs how strongly each item answers the user's complaints, and how much of the game it touches. Cost: **S** ≤ 1 day, **M** 1–3 days, **L** > 3 days or new art and bakes.

| # | Recommendation | User | Evidence | Cost | HEAD |
|---|---|---|---|---|---|
| **1** | **Opening-width hierarchy and slot cleanup in the generator.**<br>• Main route ≥ 1.8 m; ordinary openings 2.1–3.6 m or open wall ends.<br>• 1.05–1.2 m doors with lintels only at named places; 0.9 m only as framed doors or inside the tight pocket.<br>• 3–4 authored 0.45 m cracks; no 0.9 m hallways; a slot filler.<br>• Drop the vertex square at free wall ends; fix the nav bits; validate on the entity graph.<br>**Interim:** the small patch (−69% narrow doorways) and a re-bake. | 1 (also 5: width marks the main way) | §5.1: 42% of openings are 0.9 m; 59% of those visible are < 1 m; 72% of trips cross one. §5.3, §5.8; §1.1 rule 1; §1.6 | Patch S + re-bake ~1.7 h CPU; district generator M (prototype: 0.3 s per map) | open |
| **2** | **Diegetic cues only.**<br>**Delete:**<br>• the sighting stinger, fear=1 and shake (`chapter1.js:294–296`);<br>• the heartbeat (`soundscape.js:37, 109–111`);<br>• the flicker at the player for the howl (`:170`);<br>• the chase-start glitch and duck (`:359–361`);<br>• the sourceless whisper and bang (`:224–225`);<br>• the body-less footsteps (`:229–243`), replaced by real steps from the entity;<br>• UI hints during scares (`:204–205`, `:486`).<br>**Change:** breathing follows real threat and exertion; one inhale when the entity is first noticed. | 3 | §2.3 rows 3–5, 7, 10–11; §2.2 items 1–3, 16 | S | open |
| **3** | **The TV that keeps playing.**<br>• A household / kitchen pocket: the FF2 half-kitchen (hood, no stove), stretched chairs, a couch.<br>• A CRT and VCR playing **Dan's tape**: a route preview rendered in-engine, ending on the tall figure and NO SIGNAL.<br>• A ≥ 3 min programme loop, audible ~35 m **along paths**: Dijkstra propagation plus a transmission copy, 3–5 dB over the hum at the edge of range.<br>• CRT light with a visibility mask; an orange cord from the cut.<br>• The blackout leaves it on, as the only light ahead.<br>• **(F) Make the sound leg reliable (§3.10):**<br>&nbsp;&nbsp;– ~250 ms static bursts between programme fragments;<br>&nbsp;&nbsp;– homing taught first on the visible camp leg;<br>&nbsp;&nbsp;– a "best with headphones" card, and a speakers mode (equal-power panning, wider left/right);<br>&nbsp;&nbsp;– visual backups: CRT spill, the cord, zoom to listen; captions;<br>&nbsp;&nbsp;– a test on laptop-like output.<br>• **(F)** Which kitchen the user means is unconfirmed; ask (§1.10, §6.4). | 4, 5 | §1.2; §1.7; §1.8 #1–2; §3.4 nodes 3–5; §3.6; §3.1 (straight-line audio misdirects by 59–68° at the cut); **(F)** §3.10 (Walker & Lindsay; headphones vs speakers) | L (props, template, bake); audio M; tape render M | open |
| **4** | **Finish the low-light picture.**<br>• P0-4: the denoise mask (removes 152k black texels).<br>• P0-3: lamp colour ≈ (1.0, 0.80, 0.55), beam profile, one-bounce fill.<br>• The rest of P0-2:<br>&nbsp;&nbsp;– an iris/gain split with a lower exposure floor;<br>&nbsp;&nbsp;– 2-px luma grain, chroma streaks, desaturation by gain, a linear toe;<br>&nbsp;&nbsp;– the brightness setting scales the target instead of adding light.<br>• P1-5: log-luminance encoding for the v1 lightmaps.<br>• Then re-run the harness against the §4.3 targets.<br>• **(F)** A PLUGE calibration leader at the start of the tape. It drives a display-side black level, not exposure (§4.6).<br>• **(F)** Dark openings seen from lit rooms at median Y′ ≈ 0.04–0.06, warm (Kane's EMG stills, §4.6). | 2 | §4.1–§4.4; **(F)** §4.6 | S–M; no re-bake | **partly done** (046e9b6 + 7288047: blackout-interior floor leak 41.5 → 0 m²; +18 dB cap; noise after gamma; fog to black) |
| **5** | **Make the story the only way out.**<br>• A sealed exit pocket, entered only through the crack (assert this on both nav graphs).<br>• The crack is closed (collision and nav) until the blackout.<br>• The door needs the finale flag.<br>• The finale chase starts on line of sight to the crack.<br>• The camp map and the TV tape show the lock before the key.<br>• Optional: FF1's false fire exit, which loops back. | extra; 5 ("play it through and escape") | §3.1: 55.6–61 m from spawn; 5.9% of wanders reach the door before the camp. §3.8; §5.8: the prototype entity reaches 0 of 576 exit cells. §1.3 | S–M (generator + flags; re-bake if geometry changes) | **partly done** (maglock until the blackout, 6b5d918) |
| **6** | **Stage the beats on conditions and gaze, not tiles.**<br>• The sighting is an end-of-hall watch when the player looks down an ≥ 18 m hall; the entity walks off and never vanishes in view.<br>• The blackout wave comes from 30–40 m toward the player at 6–8 m/s.<br>• The scream comes only when it is visible, after ≥ 0.6 s of silence.<br>• The rope tug happens in view; look-away changes.<br>• One-time beats are consumed, and replaced by echoes after a rewind.<br>• **(F)** Use the 12 staging patterns and 7 motion rules of §2.10: background figures, peeks, sound before the pan, the camera never ahead of events, the end-card replay. | 3 | §2.3 rows 1, 4, 6, 7, 9; §2.4 S4, S6; §2.5 B3–B4, B7; §2.6; **(F)** §2.10 | M | open |
| **7** | **Districts with visible edges, including the Long Halls.**<br>• Pillar-Hall hub; rooms with camp and wet variants; Long Halls (chevron paper, wood base, half walls, ≥ 40 m straights); household pocket; 14C-white dark rooms; tight pocket; exit pocket.<br>• A district-id texture switches wallpaper and carpet with no re-bake.<br>• Carpet seams; a hum pitch per district; the white-balance shift at light-colour edges. | 4, 5 | §1.4; §3.3 P4; §3.5; §5.4; §3.1 (zones differ only in wall pattern) | M; L with new geometry (half walls need a sight raster) | open |
| **8** | **Camp in the spawn view; a wall map; marker grammar on the rope.**<br>• Spawn faces the camp, 18–28 m away by path with ≥ 15 m line of sight. On the shipped seed: (61.8, 103.2) or (52.9, 101.2).<br>• The radio becomes a continuous loop carrying Dan's voice.<br>• A marker map drawn on the wallpaper.<br>• On the rope: a reflective band every 7.6 m; numbered clips every ~30 m; a double clip marks the branch to a cache room.<br>• The cut moves to 55–80 m along the rope. | 5 (the red line "was very interesting") | §3.1: the radio is nearly inaudible for the first ~30 m, with 16–45° bearing error. §3.2: cave lines, line markers, 30 CFR. §3.4 nodes 0–2 | S–M | open |
| **9** | **A systemic stalker, a pacing director and physical tells.**<br>• **Director:** CALM / UNEASE / CONTACT / AFTERMATH phases, an intensity value, and the lost-player rule.<br>• **Tall One:**<br>&nbsp;&nbsp;– backstage and frontstage modes, with a position-hint error of 18 / 8 / 3 m;<br>&nbsp;&nbsp;– awareness that builds up over time;<br>&nbsp;&nbsp;– a menace gauge (thresholds 10 / 16);<br>&nbsp;&nbsp;– behaviour stages 0–3.<br>• **Tells:**<br>&nbsp;&nbsp;– light sag (`lightfield.sag`);<br>&nbsp;&nbsp;– hum and HVAC duck (−6 / −12 dB);<br>&nbsp;&nbsp;– real footsteps;<br>&nbsp;&nbsp;– camera interference;<br>&nbsp;&nbsp;– autofocus hunting.<br>• A table of scare actions with cooldowns and use limits.<br>• **(F) Cadence caps** as fractions of the planned runtime (§2.9):<br>&nbsp;&nbsp;– the first clear sighting at ≥ 25–35%;<br>&nbsp;&nbsp;– hard scares ≤ 1 per ~7 min, none in the first 25%;<br>&nbsp;&nbsp;– one optional chase per ~15 min; ≥ 50% of the runtime threat-free. | 3 | §2.2 items 5–8; §2.4 S1–S3; §2.3 row 2; **(F)** §2.9 (Kane's tapes; five found-footage films) | L | open (the `'stalk'` state exists but is never entered) |
| **10** | **Fair chases, and a capture that changes the world.**<br>**Chases:**<br>• On screen 3.3–3.45 m/s; ≤ 4.2 m/s only beyond 12 m and occluded; remove the 5.0 m/s band (`tallone.js:219`).<br>• A fairness gate: the escape has been previewed.<br>• It loses you after 4 s out of sight at ≥ 10 m, and gives up at 40 s.<br>• It searches with a near miss. Hold Q to glance back.<br>• Sprint 9–10 s, with a gasp below 25%.<br>**Captures:**<br>• The first is a knock-down: the camera falls on its side and films the legs walking away; tracking damage stays.<br>• Later ones rewind, with a re-roll and echoes.<br>• An invisible assist replaces the UI hint. | 3 | §2.2 items 13–14; §2.3 rows 9–10; §2.4 S7–S8 | M | open (a hidden ×0.88 / ×0.8 speed assist exists, `chapter1.js:349`) |
| **11** | **Mimicry of learned lines; a vaguer note; rules as scrawls.**<br>• Record 3–5 lines from Dan and M. The player hears them first as real, on the radio and the tape.<br>• The entity replays the exact clips from dead ends 6–14 m away while the player faces away; approach outcomes 60 / 20 / 20; a fake source in the finale.<br>• The note keeps only "follow the line", "Dan went ahead", "if someone calls, don't answer".<br>• The scrawls "IT CAN'T FIT" and "LIGHTS GO DIM" appear after the player has experienced each rule. | 3 (and 5: safe vs unsafe sounds) | §1.7; §2.2 item 10; §2.3 row 8; §2.4 S5, S10; §3.3 P3 | M (voice recording, `strings.js`) | open |
| **12** | **Sparse in-world markers instead of blanket tape arrows.**<br>• Remove the arrow trail on legs C–D (an arrow is in view on 98–100% of them).<br>• Dan's retroreflective floor arrows only in the dark: lamp-lit only, 10–15 m apart, at decision points.<br>• Optional: the FF1 arrow trail to a writing room as a set piece.<br>• Wet footprints as a trail the player leaves.<br>• **(F)** A misleading EXIT sign is canon too (FF3, §1.1 rule 7). | 5 ("not only arrows") | §1.1 rule 7; §3.1 item 3; §3.2 (retroreflectors, aircraft floor markings); §3.4 node 6 | S | open |
| **13** | **Finish the light field and fix the lightmap pipeline for the v2 zones.**<br>• P0-1 steps 1–2: geodesic weights, and a visibility test for the neighbourhood term, which bleeds 134 m² at blackout rims.<br>• Optionally, a 0.15 m display field.<br>• Fix the shared denoise mask (`tools/blender/denoise_bakes.py`).<br>• Adaptive sampling in `build_zone.py` (64 spp by default); seam overlap.<br>• **(F)** Drop the denoiser guides: OIDN's lightmap filter takes none, and the bake is irradiance only.<br>• **(F)** No lightmap mipmaps beyond a level that stays inside a wall.<br>• **(F)** Measured: the denoiser does not leak across padding or under 0.15 m walls, but it removes 10–25% of the energy in dim areas.<br>• **(F)** Check texel validity: zero texels that are not under a wall (§4.5). | 2 (keeps the leak from returning in v2) | §4.1; §4.2 1c, 4a–4d; §5.7 item 7; **(F)** §4.5 | M | **partly done:** 7288047's connectivity-aware field works for any geometry. The rest is open. |
| **14** | **Bake quality, and the blackout state.**<br>• P1-6: bake the chunks inside the blackout disk with their lights off (0.5–1.5 h CPU), or rely on #13's geodesic weights for the rims.<br>• Seams and mipmaps for v1. | 2 | §4.1: 134 m² of rim lit only through the visibility-free term. §4.2 1c, 4c–4d | M (CPU hours) | open |
| **15** | **Coverage test, lost-player nudges, sketch-map playtest.**<br>• Coverage report: ≥ 1 guide channel everywhere, ≥ 2 at decision points, ≤ 20% with all three.<br>• A beacon audible from anywhere within 20 m of the path.<br>• Nudges at 90 / 180 / 300 s.<br>• Lynch sketch-map test: ≥ 4 landmarks recalled in order.<br>• **(F)** Anomalies and look-away changes follow the salience rules of §3.11. Beats go only on items players attend to: the rope, the TV, landmarks, the path ahead. | 5 | §3.7; §2.4 S1; **(F)** §3.11 (change blindness; Exit 8) | S–M | open |
| **16** | **More Kane set pieces, in this order** (§1.8).<br>**Inside the yellow rooms:**<br>• brown door, keyhole and hole (an escape seeded early);<br>• crashed car;<br>• cardboard greeter;<br>• FF1 arrow trail and writing room;<br>• sale-sign room;<br>• mould and hazmat body;<br>• sunk furniture and a carpet hill;<br>• "wrong" architecture.<br>**Off-zones** for later areas (DV2 A2–A5): staircase room, white fire-exit loop, pool, pit room, Christmas room, forest room, household nest; **(F)** FF3's office, classroom and playroom pockets (§1.8 #21–23). | 4, 5 | §1.1–§1.3, §1.8 | L each (S for decal-only items) | open |
| **17** | **Instrumentation and acceptance tests.**<br>• The §2.8 logs and targets: ≥ 80% notice the sighting; median gap ≥ 120 s; zero UI hints in encounters; zero repeated scares.<br>• The §5.9 geometry checks (move `metrics.py` from scratch into `tools/`).<br>• The §4.3 picture targets via the harness (also move `harness.mjs`; `tools/test/probe.mjs` exists since 046e9b6). | all | §2.8, §4.3, §5.9 | S–M | open |

## 6.2 One flow for Level 0 (synthesis of §2.5 and §3.4)

Times assume a 15–25 min chapter. If DV2's A1 runs longer, stretch the CALM and exploration stretches, not the number of scare types.

| Segment (time) | District | Guide channel | Set pieces | Fear beats (director phase) | Gates and checkpoints |
|---|---|---|---|---|---|
| **Drop point** (0:00–1:30) | Pillar Hall | SIGHT: the camp's work lamp in the vista. SOUND: radio loop. | Blue tape square; tally marks on a pillar | B0–B1 CALM (≥ 150 s); one innocent anomaly at ~1:30 | Spawn faces the camp |
| **Camp** (~2–4 min) | Expedition rooms | Radio (Dan's real voice); the wall map | Camp; the vague note | B2. Dan's voice is learned here. | Checkpoint "camp" |
| **The red line** (4–10 min) | Long Halls, plus one domestic-fixture room (stretched chairs, lone couch: FF2 foreshadowing) | LINE: bands, numbered clips; a double clip → cache room | Half-wall halls; rope round a pillar; cache room (battery, note 2) | B3 UNEASE: a howl from its real direction; the rope tug; a look-away change.<br>B4: the watch at the end of a ≥ 25 m straight; it walks off toward the cut. | — |
| **The cut** (10–12 min) | Junction room (≥ 3 exits) | LINE ends → SOUND (TV, faint); cord; CRT flicker in a doorway | The chewed rope end; drag marks into the **teaching crack**; Dan's camcorder (tape missing) and a spare battery behind it | B5 AFTERMATH; the crack learned in calm | Checkpoint "cut" |
| **Wet rooms** (12–14 min) | Wet variant | Drips, the cord, your own wet prints | Buckets; a collapsed tile; long, too-widely-spaced prints heading into the dark | B6 UNEASE: a light-sag trail; parallel footsteps; the first mimic (Dan's exact line) from a dead end; the "LIGHTS GO DIM" scrawl | — |
| **Blackout** (~14 min) | Edge of the dark sector | The wave comes from 30–40 m toward you; then the TV is the only light ahead | — | B7 CONTACT; stage → 2 | The maglock fails open; the exit crack opens |
| **Kitchen and TV** (14–16 min) | Household pocket | TV (sound and CRT light); fridge | Half-kitchen; the TV plays Dan's tape (route preview → red slit → white corridor; the tall figure; NO SIGNAL); the fridge note | A short AFTERMATH at the TV, then B8 | Checkpoint "dark" |
| **Dark rooms** (16–20 min) | Dark rooms (14C white), with loops and 1–2 escape cracks | Lamp-only retroreflective arrows; the red crack glow (≥ 15 m) | — | B8: stalking under the menace gauge; an anti-beacon mimic from the far side; a near miss; ≤ 1 ambush; ≤ 1 turn-around reveal | A chase only if detected |
| **Finale** (20–24 min) | Tight pocket / maze edge → crack | B9: the lights restart in a wave from the exit side (relief, ≥ 45 s). Then SIGHT: the red crack. | — | B10 hunt (stage 3): hum drop → lights die in a line behind you → ≥ 0.6 s of silence → a scream in line of sight; the chase on walked ground; the reach-through | Fairness gate: the crack was seen on Dan's tape |
| **Exit** (~24 min) | Exit pocket (white hallway) | The EXIT sign; the phone, 2 s on / 4 s off | The fire door | Relief; the ringing stops at the push bar | The door needs the finale flag |

## 6.3 Where the passes disagreed, and what this document recommends

1. **Where Dan's tape plays.** The horror pass puts Dan's camcorder and tape behind the first crack at the cut. The wayfinding pass has the kitchen TV playing his tape.
   - **Recommendation:** both. The camcorder lies behind the teaching crack with its tape *missing*; the tape is playing on the kitchen TV.
   - This raises the question of who put it in, and the mimic's vocabulary = camp-radio fragments + the TV tape.
2. **Kitchen scale.** Kane's "kitchen inside Level 0" is FF2's half-kitchen standing in ordinary yellow rooms, with no transition [K2]; the full "house" comes later in the episode.
   - **Recommendation:** one domestic-fixture room early on the line, as foreshadowing, and the TV in the household pocket (§5.4 template). That follows FF2's own escalation order.
3. **Narrowness.**
   - The Kane pass allows ≤ 5–10% "slightly too narrow" openings; the geometry pass forbids accidental 0.5–1.0 m full-height holes.
   - **Resolution:** narrow openings exist only as authored items: 3–4 cracks, framed 0.9 m doors, one tight pocket (≤ 6–8% of the floor) and one named narrow hallway (§5.3).
4. **How many cracks.**
   - The geometry pass allows 1 + ≤ 2. The horror pass wants a teaching crack, ≥ 2 in the dark sector and a finale crack.
   - **Resolution:** 3–4 authored cracks, with loops standing in for any extra escape. All are marked the same way.
5. **How the exit is gated.**
   - The horror pass: power (a dark sign and a jammed bar until the finale surge).
   - The wayfinding pass: a topological seal, the crack opening at the blackout, and a flag check.
   - HEAD: the maglock fails open at the blackout.
   - **Resolution:** keep HEAD's maglock fiction, which matches the notes. Add the seal and the closed crack, so the only way to the door is through the crack in the finale.
6. **What starts the chase.**
   - The wayfinding pass: line of sight to the crack, or within 20 m of it by path.
   - The horror pass: detection during CONTACT, a fairness gate, and the finale hunt.
   - **Resolution:** the finale uses the wayfinding trigger with the horror staging; chases in the dark sector happen only on detection.
7. **Blackout.** Both passes agree it must never start at the player. Place it on the approach to the kitchen, inside the looped dark sector, as a wave from 30–40 m.
8. **Arrows.** Kane uses them only in FF1. Our blanket tape arrows go; sparse retroreflective arrows in the dark stay, and the FF1 trail becomes an optional set piece.
9. **The phone.** The canon is ambiguous (*Damage Control*'s room is not located, and no ringing phone is verified inside Level 0). Keep it as our own optional device in the exit pocket.
10. **Sprint length.** The code says 12 s, DES says ~7 s, and the horror pass proposes 9–10 s. Use 9–10 s with the gasp cue, and tune it together with the chase speeds (#10).
11. **The light-leak fix.** HEAD's neighbourhood term and connectivity-aware lookups (046e9b6 + 7288047) fix the blackout interior for any geometry. For the rims, finish P0-1 (steps 1–2) or bake the blackout state, P1-6 (#13, #14).
12. **(F) Cadence.** This document (5–7 encounters in 15–25 min, a sighting at 7–10 min), EXP (one threat sequence per 10–15 min, a sighting at 20–25 min) and DV2 (beats over 4–36 min) disagreed.
    - **Resolution:** caps as fractions of the planned runtime (§2.9), taken from Kane's tapes and five found-footage films.
    - For DV2's full tape, no clear sighting before ~20 min; an earlier long-halls sighting becomes a sign.
13. **(F) Wall thickness.** EXP asks for walls ≥ 0.2 m against leaks; zonekit builds 0.15 m walls.
    - **Resolution:** 0.15 m is fine for both the denoiser (measured, §4.5) and the runtime field (7288047), as long as lightmap mipmaps never span a wall.
14. **(F) Denoiser guides.** P1-5 asked for albedo and normal guides; OIDN's lightmap filter has none.
    - **Resolution:** drop the guides, and spend the budget on samples in dim chunks.

## 6.4 (F) Two questions for the user (they settle open points cheaply)

1. **Which "whole kitchen"?** (§1.10)
   - 你说的"整个厨房出现在 Level 0 里"，是哪一集、哪个画面？
     - (a) **Found Footage #2**：黄色房间里的半套厨房：吊柜和抽油烟机，但没有灶台；比例怪异的桌椅；一张孤零零的沙发。
     - (b) **电影**：Mary 醒来被绑在椅子上的餐厅/厨房，有冰箱，坐着几个"静物人"。
     - (c) 其他（如果方便，发一张截图最好）。
   - (a) confirms the current plan (§1.8 #1, rank #3). (b) means a domestic island with a reveal, not a curiosity. (c) needs a screenshot.
2. **Which beats did you see in your run?** (§2.9)
   - 你那次通关时，下面哪些事件你确实遇到了？收音机把你引到营地；营地的纸条；远处的嚎叫；走廊尽头站着的高个子；红绳被割断；停电、开摄像机灯；有人喊"hello?"或"help"；越来越近的脚步声；尖叫和追逐；从墙缝挤出去；带 EXIT 标志的出口门。
   - Before 6b5d918 the door opened at any time (§3.1). If the user skipped most of these beats, the "stiff" verdict rests on a few of them, and the cadence caps (§2.9) matter more than any single beat.

---

# Part 7 — Sources

Notes on keys:
- **K** numbers match the Kane-pass notes (S1–S39) for traceability; K36 and K37 are unused.
- **H** and **W** numbers match the horror and wayfinding passes. Where both cite the same page, the line shows both keys.
- **(ext)** = only a search extract was available. **[x]** = fan-wiki, TV Tropes or Know Your Meme extract.
- **(F)** = added by the follow-up pass. It also added the **L** keys (lightmap baking and denoising, §7.7).

## 7.1 Kane canon and Backrooms coverage (K)
- **K1** (= W46) https://en.wikipedia.org/wiki/Backrooms_(web_series). *Damage Control* and *Everything Must Go* lines re-checked 2026-12-12.
- **K2** https://theghostinmymachine.com/2023/02/06/backrooms-found-footage-a-full-summary-of-the-kane-pixels-backrooms-universe-so-far/
- **K3** https://theghostinmymachine.com/2022/02/14/the-weird-part-of-youtube-unraveling-the-story-and-universe-of-backrooms-found-footage/
- **K4** https://theghostinmymachine.com/2022/06/13/backrooms-found-footage-an-updated-timeline-continued-exploration-of-kane-pixels-backrooms-universe/
- **K5** https://taylorholmes.com/2026/05/29/explaining-the-backrooms-youtube-videos-prior-to-watching-the-movie/
- **K6** https://taylorholmes.com/2026/06/02/explaining-the-backrooms-youtube-episodes-18-22/
- **K7** https://taylorholmes.com/2026/05/30/explaining-the-backrooms-youtube-episodes-11-17/
- **K8** https://taylorholmes.com/2026/06/03/the-backrooms-movie-what-actually-happens-and-ending-explained/
- **K9** https://electronicbookreview.com/essay/lost-in-the-backrooms-or-how-i-learned-to-love-the-liminal/
- **K10** https://eikonproject.substack.com/p/caught-in-a-backroom-nightmare
- **K11** https://slashfilm.com/2182592/backrooms-web-series-honest-thoughts
- **K12** https://screencrush.com/watch-backrooms-youtube-videos/
- **K13** https://comicbook.com/movies/list/5-best-backrooms-episodes-to-watch-after-the-movie-ranked-by-how-scary-they-are/
- **K14** https://nofilmschool.com/backrooms-short-film-explained
- **K15** Know Your Meme, search extract only [x]: https://knowyourmeme.com/memes/subcultures/the-backrooms-found-footage
- **K16** TV Tropes, search extract only [x]: https://tvtropes.org/pmwiki/pmwiki.php/WebVideo/KanePixelsTheBackrooms
- **K17** Kane Pixels Fandom, search extracts only [x]:
  - https://kane-pixels-backrooms.fandom.com/wiki/Found_Footage_2
  - https://kane-pixels-backrooms.fandom.com/wiki/Found_Footage_3
  - https://kane-pixels-backrooms.fandom.com/wiki/Still_Life_(song)
  - https://kanepixelsbackrooms.fandom.com/wiki/George_Levy
- **K18** https://www.techeblog.com/kane-parsons-backrooms-everything-must-go-footage/
- **K19** https://screencrush.com/watch-latest-backrooms-short/
- **K20** https://en.wikipedia.org/wiki/Backrooms_(film)
- **K21** https://galeriemagazine.com/how-horror-hit-backrooms-terrorizes-viewers-with-design/
- **K22** https://www.dezeen.com/2026/05/29/backrooms-production-design-danny-vermette-interview/
- **K23** https://www.thewrap.com/industry-news/awards/backrooms-production-designer-danny-vermette-interview/
- **K24** https://www.wmagazine.com/culture/backrooms-a24-movie-set-design-details-interview (**(F)** now cited: pieces of the characters' lives "part-consumed by the carpet, the wall, or the ceiling")
- **K25** https://www.buzzfeed.com/danielwelsh/backrooms-behind-the-scenes-making-of (quotes Kane from a Dead Meat interview)
- **K26** https://a24films.com/notes/2026/05/thirty-thousand-square-feet-with-kane-parsons-james-wan
- **K27** https://backroomsmovie.com/2026/04/kane-pixels-qa-summary-and-thoughts/ (fan site)
- **K28** https://www.motionpictures.org/2026/06/inside-the-sound-of-backrooms-how-camel-screams-clipped-audio-empty-rooms-fueled-the-fear/
- **K29** https://guides.justwatch.com/us/backrooms-weird-caveman-explained
- **K30** https://www.kqed.org/arts/13990220/backrooms-movie-review-a24-liminal-space-horror
- **K31** https://www.denofgeek.com/movies/backrooms-easter-eggs-important-details-set-up-more-stories/
- **K32** https://uk.complex.com/pop-culture/a/kevin-wong/backrooms-film-easter-eggs
- **K33** https://www.thewrap.com/creative-content/movies/backrooms-ending-lore-explained/
- **K34** https://kanepixels.bandcamp.com/album/backrooms-original-score-vol-1 ; https://kanepixels.bandcamp.com/album/backrooms-original-score-vol-3. **(F)** Vol. 3 was released on 17 Sep 2024 with 13 tracks, including track 11 煤气灶 (7:42). There are no liner notes, and no scene is named.
- **K35** https://archive.org/details/backrooms-photos (files 807OREGON/DSC00161.jpg, DSC00159.jpg, DSC00164.jpg; public domain) ; https://nimaid.github.io/backrooms/
- **K38** IMDb, search extract only, unverified: https://m.imdb.com/title/tt32151211/plotsummary
- **K39** https://www.shortoftheweek.com/2022/03/29/the-backrooms/
- **K40** https://en.wikipedia.org/wiki/The_Backrooms (general canon; list of Backrooms games)
- **K41** https://borisfx.com/blog/aotc/art-of-the-cut-backrooms/ (the film's editors on the camera's built-in compressor)
- **K42 (F)** https://kanepixels.bandcamp.com/album/backrooms-original-score-vol-2 (26 Jan 2023: "Old Objects in Quiet Rooms", "Hanging Frame"; no scene named)
- **(F) Re-checked 2026-12-12:** K1 (episode list, runtimes, dates); K2 (FF2 kitchen wording, verbatim); K4 (8:29 vs t=506; "3:53 am" is in-world); K12; K13; K14; K20; K22; K23; K26.

## 7.2 Horror design and games (H)
- **H1** https://cdn.fastly.steamstatic.com/apps/valve/2009/ai_systems_of_l4d_mike_booth.pdf
- **H2** https://cdn.fastly.steamstatic.com/apps/valve/2009/GDC2009_ReplayableCooperativeGameDesign_Left4Dead.pdf
- **H3** https://www.gamedeveloper.com/design/the-perfect-organism-the-ai-of-alien-isolation
- **H4** https://www.gamedeveloper.com/design/revisiting-the-ai-of-alien-isolation
- **H5** (= W37) https://en.wikipedia.org/wiki/Alien:_Isolation
- **H6** (ext) https://www.pcgamer.com/au/the-audio-of-alien-isolation/ ; https://audiotechnology.com/?p=29542 ; https://www.thesoundarchitect.co.uk/alienisolation/
- **H7** https://frictionalgames.blogspot.com/2019/10/9-years-9-lessons-on-horror.html
- **H8** https://gamedeveloper.com/business/gdc-europe-i-amnesia-i-s-grip-delivers-terrifying-tales-of-immersion
- **H9** https://gamedeveloper.com/design/four-ways-to-design-for-horror-from-i-amnesia-i-dev-frictional-games (read; not cited inline)
- **H10** https://gamedeveloper.com/design/the-tricky-design-problem-of-i-soma-i-s-memorable-monsters
- **H11** https://blog.playstation.com/archive/2015/09/10/5-ways-the-creatures-in-ps4-sci-fi-horror-soma-will-scare-you-witless/ ; (ext) https://www.supercheats.com/ps4/soma.htm
- **H12** (= W34) https://en.wikipedia.org/wiki/Amnesia:_The_Dark_Descent
- **H13** https://en.wikipedia.org/wiki/Amnesia:_The_Bunker ; (ext) https://pcgamer.com/amnesia-the-bunker-review
- **H14** https://en.wikipedia.org/wiki/P.T._(video_game)
- **H15** (= W36) https://en.wikipedia.org/wiki/Silent_Hill_(video_game) ; https://en.wikipedia.org/wiki/Silent_Hill_2 ; https://www.denofgeek.com/?p=791904
- **H16** https://en.wikipedia.org/wiki/Mr._X_(Resident_Evil) ; (ext) https://www.pcgamer.com/resident-evil-2s-director-talks-mr-xs-ai-scary-footsteps-and-the-dmx-mod. **(F)** Re-checked: "about four times his standard walk speed when he was not visible", and no teleport (from an independent noclip investigation).
- **H17** https://gameinformer.com/b/features/archive/2009/12/11/feature-noises-in-the-dark-exploring-the-sounds-of-dead-space
- **H18** https://gamedeveloper.com/design/how-i-darkwood-i-s-visibility-mechanics-create-a-new-kind-of-horror ; (ext) https://store.epicgames.com/news/darkwood-is-a-horror-masterpiece-viewed-from-an-atypical-perspective
- **H19** https://gamedeveloper.com/audio/terrifying-players-with-unstable-level-design-in-i-layers-of-fear-i-
- **H20** https://gamedeveloper.com/design/the-mechanics-of-tension
- **H21** https://www.gamedeveloper.com/design/eight-tools-for-creating-chilling-horror-from-the-maker-of-i-faith-i-
- **H22** https://gamedeveloper.com/design/creating-horror-through-level-design-tension-jump-scares-and-chase-sequences
- **H23** https://www.gamedeveloper.com/design/the-balancing-act-of-tension-in-horror-game-design
- **H24** https://www.gamedeveloper.com/design/the-back-half-problems-of-horror-design
- **H25** https://www.gamedeveloper.com/design/the-horror-lessons-learned-from-doom-3
- **H26** https://automaton-media.com/en/news/20240214-27192 ; https://automaton-media.com/en/interviews/interview-the-exit-8-developer-kotake-create-on-the-perks-of-being-a-solo-dev-and-how-platform-8-came-to-be/
- **H27** https://en.wikipedia.org/wiki/Lethal_Company ; https://thunderstore.io/c/lethal-company/p/RugbugRedfern/Skinwalkers ; (ext) https://www.destructoid.com/lethal-companys-skinwalkers-mod-mimics-your-friends-voices/
- **H28** https://en.wikipedia.org/wiki/Phasmophobia_(video_game)
- **H29** (= W35) https://en.wikipedia.org/wiki/Outlast ; (ext) https://outlast.fandom.com/wiki/Batteries ; (ext) https://twinfinite.net/guides/outlast-2-wiki-guides-tips-walkthroughs/twinfinite.net/2017/04/outlast-2-how-look-behind/
- **H30** https://en.wikipedia.org/wiki/Fatal_Frame_(video_game)
- **H31** https://en.wikipedia.org/wiki/Content_Warning_(video_game)
- **H32** https://en.wikipedia.org/wiki/Slender:_The_Eight_Pages
- **H33** https://en.wikipedia.org/wiki/SCP_%E2%80%93_Containment_Breach
- **H34** https://en.wikipedia.org/wiki/Visage_(video_game) ; https://wccftech.com/visage-interview-pt-influence-next-gen-ports-future-plans/
- **H35** https://en.wikipedia.org/wiki/Iron_Lung_(video_game)
- **H36** https://gamedeveloper.com/design/how-i-resident-evil-7-i-s-devs-cultivated-horror-from-reality ; (ext) https://www.gamesradar.com/heres-everything-the-resident-evil-7-guy-told-us-about-tapes-gameplay-and-the-finger
- **H37** (ext) https://www.gamewatcher.com/blair-witch/review
- **H38** (ext) https://www.gamesradar.com/games/horror/until-dawn-remake-is-out-right-before-halloween-and-itll-give-you-an-alternative-to-the-infamous-dont-move-moments
- **H39** https://en.wikipedia.org/wiki/Marble_Hornets
- **H40** (ext) https://developer.valvesoftware.com/wiki/Trigger_look
- **H41** https://www.futilitycloset.com/2023/12/20/hitchcocks-bomb-theory/ ; https://davidbordwell.net/blog/2013/11/29/hitchcock-lessing-and-the-bomb-under-the-table/
- **H42** (ext) https://www.mentalfloss.com/entertainment/movies/how-steven-spielbergs-malfunctioning-sharks-transformed-movie-business ; https://screenrant.com/jaws-how-a-malfunctioning-shark-created-a-classic-horror-movie-technique/
- **H43** https://en.wikipedia.org/wiki/Jump_scare
- **H44** https://en.wikipedia.org/wiki/Fear-potentiated_startle ; https://en.wikipedia.org/wiki/Prepulse_inhibition ; (ext) https://frontiersin.org/journals/human-neuroscience/articles/10.3389/fnhum.2024.1436156/pdf
- **H45** https://www.bps.org.uk/research-digest/how-do-horror-video-games-work-and-why-do-people-play-them
- **H46** https://www.gamegrin.com/reviews/the-backrooms-1998-found-footage-backroom-survival-horror-game-review ; (ext) https://www.psu.com/reviews/the-backrooms-1998-ps5-review
- **H47** (ext) https://www.thexboxhub.com/escape-the-backrooms-review/ ; https://vaporlens.app/app/1943950/escape_the_backrooms
- **H48 (F)** https://wheresthejump.com/jump-scares-in-the-blair-witch-project-1999/
- **H49 (F)** https://wheresthejump.com/jump-scares-in-paranormal-activity-2007/
- **H50 (F)** https://wheresthejump.com/jump-scares-in-rec-2007/
- **H51 (F)** https://wheresthejump.com/jump-scares-in-grave-encounters-2011/
- **H52 (F)** https://wheresthejump.com/jump-scares-in-lake-mungo-2008/
- **H53 (F)** https://en.wikipedia.org/wiki/Lake_Mungo_(film)
- **H54 (F)** https://en.wikipedia.org/wiki/REC_(film) (Pablo Rosso: "at no stage could the camera be one second ahead of events"; the night-vision finale)
- **H55 (F)** https://en.wikipedia.org/wiki/Paranormal_Activity
- **H56 (F)** https://en.wikipedia.org/wiki/It_Follows
- **H57 (F)** https://en.wikipedia.org/wiki/Javier_Botet
- **H58 (F)** https://en.wikipedia.org/wiki/The_Blair_Witch_Project
- Also cited in §2.10: https://en.wikipedia.org/wiki/Found_footage_(film_technique) (Sayad on the limits of the frame), and H39 (Marble Hornets: one Handycam throughout).

## 7.3 Wayfinding, perception and standards (W)
- **W1** https://en.wikipedia.org/wiki/The_Image_of_the_City
- **W2** https://en.wikipedia.org/wiki/Wayfinding
- **W3** Taylor & Sucov 1974: https://doi.org/10.1080/00994480.1974.10732257 ; https://api.semanticscholar.org/graph/v1/paper/DOI:10.1080/00994480.1974.10732257?fields=title,year,abstract,authors
- **W4** Vilar et al. 2013: https://doi.org/10.1016/j.apergo.2012.12.002 ; https://api.crossref.org/works/10.1016/j.apergo.2012.12.002 ; **(F)** abstract: https://pubmed.ncbi.nlm.nih.gov/23351607/
- **W5** Janzen & van Turennout 2004: https://doi.org/10.1038/nn1257 ; **(F)** abstract: https://pubmed.ncbi.nlm.nih.gov/15146191/
- **W6** https://en.wikipedia.org/wiki/Ariadne
- **W7** https://en.wikipedia.org/wiki/Cave_diving
- **W8** https://en.wikipedia.org/wiki/Line_marker
- **W9** https://www.law.cornell.edu/cfr/text/30/75.380
- **W10** https://www.law.cornell.edu/cfr/text/14/25.812
- **W11** https://en.wikipedia.org/wiki/Exit_sign
- **W12** https://en.wikipedia.org/wiki/Retroreflector
- **W13** https://mutcd.fhwa.dot.gov/htm/2009/part4/part4e.htm
- **W14** https://en.wikipedia.org/wiki/Back-up_beeper
- **W15** https://en.wikipedia.org/wiki/Ringing_signal
- **W16** https://en.wikipedia.org/wiki/Sound_localization
- **W17** https://en.wikipedia.org/wiki/Auditory_masking
- **W18** https://en.wikipedia.org/wiki/Mains_hum
- **W19** https://en.wikipedia.org/wiki/Sound_transmission_class
- **W20** https://valvesoftware.github.io/steam-audio/doc/capi/guide.html
- **W21** https://en.wikipedia.org/wiki/Thief:_The_Dark_Project
- **W22** https://blog.playstation.com/2020/06/09/the-last-of-us-part-ii-accessibility-features-detailed/
- **W23** https://book.leveldesignbook.com/process/blockout/wayfinding.md
- **W24** https://book.leveldesignbook.com/studies/irl/disneyland.md (cites https://gdcvault.com/play/1305/Everything-I-Learned-About-Level)
- **W25** https://book.leveldesignbook.com/process/blockout/massing/composition.md
- **W26** https://book.leveldesignbook.com/process/lighting/darkness.md
- **W27** https://book.leveldesignbook.com/process/layout/typology/gates.md
- **W28** https://book.leveldesignbook.com/process/layout/criticalpath.md
- **W29** https://www.boristhebrave.com/2021/04/10/dungeon-generation-in-unexplored/
- **W30** https://en.wikipedia.org/wiki/Journey_(2012_video_game)
- **W31** https://en.wikipedia.org/wiki/The_Witness_(2016_video_game)
- **W32** https://en.wikipedia.org/wiki/Firewatch
- **W33** https://en.wikipedia.org/wiki/Gone_Home
- **W34–W37** → H12, H29, H15, H5
- **W38** https://en.wikipedia.org/wiki/Dead_Space_(2008_video_game)
- **W39** https://en.wikipedia.org/wiki/Wallace_Breen
- **W40** https://en.wikipedia.org/wiki/Dear_Esther
- **W41** https://en.wikipedia.org/wiki/The_Exit_8 ; https://store.steampowered.com/api/appdetails?appids=2653790
- **W42** https://en.wikipedia.org/wiki/Pools_(video_game)
- **W43** https://www.pcgamesn.com/backrooms-1998-new-survival-horror-game ; https://www.techradar.com/news/best-backrooms-games-no-clipping-has-never-been-more-fun-or-terrifying
- **W44** https://store.steampowered.com/api/appdetails?appids=1943950
- **W45** https://store.steampowered.com/api/appdetails?appids=1987080
- **W46** → K1 (and K40). **W47** → RES.
- **W48 (F)** Walker & Lindsay 2006, *Human Factors* 48(2):265–278: https://doi.org/10.1518/001872006777724507 ; full text: http://sonify.psych.gatech.edu/publications/pdfs/2006HF-WalkerLindsay.pdf
- **W49 (F)** Georgia Tech Sonification Lab publications: http://sonify.psych.gatech.edu/publications/ (follow-ups listed; not read)
- **W50 (F)** https://en.wikipedia.org/wiki/Binaural_recording
- **W51 (F)** https://en.wikipedia.org/wiki/Missing_fundamental
- **W52 (F)** https://developer.mozilla.org/en-US/docs/Web/API/PannerNode/panningModel (fetched by the critic)
- **W53 (F)** https://en.wikipedia.org/wiki/Papa_Sangre
- **W54 (F)** https://en.wikipedia.org/wiki/A_Blind_Legend
- **W55 (F)** https://gameaccessibilityguidelines.com/ensure-no-essential-information-is-conveyed-by-sounds-alone/
- **W56 (F)** Xbox Accessibility Guideline 103: https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/103 (Gears 5's Fabricator Ping). XAG 102 (contrast): https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/102
- **W57 (F)** https://en.wikipedia.org/wiki/Outer_Wilds
- **W58 (F)** Rensink, O'Regan & Clark 1997: https://doi.org/10.1111/j.1467-9280.1997.tb00427.x ; abstract via https://api.openalex.org/works/doi:10.1111/j.1467-9280.1997.tb00427.x
- **W59 (F)** Simons & Levin 1997: https://doi.org/10.1016/S1364-6613(97)01080-2 ; abstract: https://pubmed.ncbi.nlm.nih.gov/21223921/
- **W60 (F)** Loftus & Mackworth 1978: https://doi.org/10.1037/0096-1523.4.4.565 ; abstract via https://api.openalex.org/works/doi:10.1037/0096-1523.4.4.565
- **W61 (F)** Sorrows & Hirtle 1999 (title only): https://doi.org/10.1007/3-540-48384-5_3
- **W62 (F)** ADAAG 1991–2002: https://www.access-board.gov/adaag-1991-2002.html (4.2.1, 4.3.3, 4.3.4, 4.13.5, 4.32.4)
- **W63 (F)** https://en.wikipedia.org/wiki/Kitchen_cabinet
- **W64 (F)** https://en.wikipedia.org/wiki/Color_temperature (TV white points)

## 7.4 Camcorders and video (V)
- **VA** https://en.wikipedia.org/wiki/Charge-coupled_device
- **VB** https://www.adimec.com/?p=1757
- **VC** https://www.videomaker.com/?p=15235 (Sony CCD-TRV98 Hi8 review)
- **VD** https://www.manualsdir.com/manuals/631535/sony-ccd-tr82.html?page=43
- **VE** https://en.wikipedia.org/wiki/Image_noise
- **VF** https://en.wikipedia.org/wiki/Black_level
- **VG** https://en.wikipedia.org/wiki/VHS
- **VH** https://en.wikipedia.org/wiki/Flashlight
- **VI** https://en.wikipedia.org/wiki/Handycam (NightShot)
- **VJ (F)** https://en.wikipedia.org/wiki/Picture_line-up_generation_equipment
- **VK (F)** https://en.wikipedia.org/wiki/SMPTE_color_bars
- **VL (F)** EMG stills from K18's article, measured in §4.6:
  - https://images.techeblog.com/wp-content/uploads/2026/08/20103651/kane-parksons-backrooms-everything-must-go-footage.jpg
  - https://images.techeblog.com/wp-content/uploads/2026/08/20104028/kane-parksons-backrooms-everything-must-go-footage-1.jpg
  - https://images.techeblog.com/wp-content/uploads/2026/08/20104034/kane-parksons-backrooms-everything-must-go-footage-2.jpg (an analysis graphic; excluded)
  - https://images.techeblog.com/wp-content/uploads/2026/08/20104039/kane-parksons-backrooms-everything-must-go-footage-3.jpg
- Also consulted, nothing on dark scenes: https://community.shotdeck.com/?p=43806

## 7.5 Level-design metrics and generation (G)
- **G1** https://book.leveldesignbook.com/process/blockout/metrics
- **G2** https://book.leveldesignbook.com/process/layout/flow/circulation
- **G3** http://tinysubversions.com/spelunkyGen/
- See also W1 (Lynch), W23–W29 (The Level Design Book; Unexplored).

## 7.6 Internal references and evidence

**Docs**
- `docs/RESEARCH.md` (RES): v1 canon §1–7; camcorder and VHS look in Part 2 (A1–B3).
- `docs/DESIGN.md` (DES).
- `docs/DESIGN_V2.md` (DV2, in progress at the time of writing).
- `docs/RESEARCH_EXPANSION.md`: the expansion research (DV2's [EXP] citations).

**Code** (line numbers at HEAD 7288047; `src/world/level.js` was replaced by `src/world/zone.js` in that commit)
- Game: `src/game/chapter1.js`, `src/game/game.js`, `src/game/strings.js`
- Actors: `src/ai/tallone.js`, `src/player/player.js`
- Audio: `src/audio/audio.js`, `src/audio/soundscape.js`
- Rendering: `src/render/camcorder.js`, `src/render/shaders.js`, `src/render/materials.js`
- World: `src/world/lightfield.js`
- v1 level tools: `tools/level/gen_level0.py`, `tools/level/place_features.py`, `tools/level/encode_lightmaps.py`
- Blender: `tools/blender/build_level0.py`, `tools/blender/denoise_bakes.py`
- v2 zone tools (committed in 7288047): `tools/zones/zonekit.py`, `tools/zones/encode.py`, `tools/blender/build_zone.py`; runtime `src/world/zone.js`

**Evidence** (session scratch, which may be cleared; copy anything worth keeping into `tools/`)
- Root: `/tmp/claude-0/s/966232576945/scratchpad/research_v2/`
- `level0_variants/notes.md`: Kane pass notes and the public-domain photo views.
- `horror_craft/notes.md`, `l4d.txt`, `l4d_coop.txt`: full text of Valve's two GDC 2009 decks.
- `guidance/*.py`: distances, wander simulation, beacon bearings, coverage.
- `lowlight/`:
  - `scripts/harness.mjs`: the browser measurement harness;
  - `scripts/proto_v3.js`: the runtime prototype;
  - `scripts/leak_map.py`;
  - `figs/`, `shots/`, `data/`.
- `passage_widths/`:
  - `scripts/metrics.py`: the proposed build check;
  - `gen_patched.py`, `proto/gen_v2c_proto.py`, `openings_map.png`, `metrics_final.txt`, `metrics_v2c.txt`.
- `synthesis/`: the HEAD leak re-measurement in §4.1 (`leak_compare.py`, `head/dump_head.mjs`, `head/dump_num.mjs`, `out/`).
- **(F)** `followup/`:
  - `denoise_test/`: `gen.py`, `gen2.py`, `dn.py` (the repo's denoiser settings, unmasked output too), `analyze.py`, `real.py` (§4.5);
  - `photo_measure/dsc00161.py` (§5.2);
  - `stills/` (EMG stills and measurements, §4.6);
  - `walker2006.txt` (the text of W48);
  - `openalex/` (abstracts by DOI and PMID);
  - `sec_*.md` (the inserted sections, as written).

## 7.7 (F) Lightmap baking and denoising (L)
- **L1** https://www.openimagedenoise.org/documentation.html (the RT and RTLightmap filters; `inputScale`; "based on a convolutional neural network")
- **L2** https://docs.godotengine.org/en/stable/tutorials/3d/global_illumination/using_lightmap_gi.html
- **L3** https://docs.unity3d.com/2019.4/Documentation/Manual/progressive-lightmapper.html
- **L4** https://geom.io/bakery/wiki/index.php?title=Manual (mipmaps leak across charts; "Adjust sample positions")
- **L5** http://the-witness.net/news/2010/09/hemicube-rendering-and-integration/ (tagged backfaces; invalid samples filled from valid ones)
- Local check: Blender 4.5.17's `CompositorNodeDenoise` exposes `use_hdr`, `prefilter`, `quality` and the inputs Image, Normal, Albedo, HDR.
