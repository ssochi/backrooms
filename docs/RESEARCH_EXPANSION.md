# BACKROOMS — LOST TAPE · Research: growing Tape 1 to ten times its size

> Synthesis of three research passes run on 12 Dec 2026 for the user's direction: **one tape must
> hold at least ten times the current content.** More tapes may follow, but each must be big; take
> the time, nothing shoddy; fix the reported problems first. The passes covered (a) how Kane chains
> areas, with build specs for zones beyond plain Level 0, (b) long-form structure and pacing, and
> (c) scaling the pipeline and engine. v1 canon stays in [`RESEARCH.md`](RESEARCH.md) (cited [R]).
> The design that uses this file is [`DESIGN_V2.md`](DESIGN_V2.md).
>
> 中文摘要：用户要求一盘录像带的内容至少是现在的 10 倍。三份调研的结论：
> - "10 倍"按内容算，不按面积算。首次游玩中位约 100 分钟（现在约 10 分钟），机器人通关 25–35 分钟（现在不到 3 分钟），
>   关键路径约 1.8–2.5 公里（现在约 230 米），约 45–60 个不同的空间、12 个大场面。现在的 Level 0（13,271 m²）
>   已经是电影全部后室布景（约 2,800 m²）的 4.7 倍。
> - 顺序照 K 版自己的串联：大厅 → 箭头和涂鸦房 → 楼梯间 → 白色画廊 → 骗人的消防出口 → 住宅和巢穴 → 瓷砖泳池
>   → 深坑房和办公室 → 扭曲房 → 家具店复制品。一条单向链，每段一个地标、一个声音信标、一个玩法动作；
>   段与段之间用坠落、洞口、防火门、墙缝、滑道连接，顺便把加载藏起来。
> - 恐怖：只有一个怪物，加上模仿声音，由"威胁值导演"调度。事件是等时机触发，不是踩地板触发；行为按幕解锁，
>   被抓不会解锁任何东西；整盘清楚露面的时间约 3 分钟。
> - 红绳贯穿全盘：引路 → 被割断 → 被人重新系好 → 被什么东西拉紧 → 最后沿着它跑出去。
> - 先修问题：门洞净宽只有 0.9 米（生成器把每段墙两端各多画了 0.15 米）；暗部光照贴图编码误差大（改成对数编码，
>   暗部误差降到约三分之一，文件大小不变）；地标和厨房之类的变体；一直在播的电视等声音引导；导演系统。
> - 技术：按区域加载和释放，GPU 峰值约 200–280 MiB，跟录像带多长无关；整盘下载约 30–55 MB；
>   约 200 个区块按 64 采样烘焙约 1.2–5 小时。

---

## 0. Read this first

### 0.1 The answer in nine lines
1. **Count 10× in content, not floor area.** Target ≈95–100 min for a median first play (v1 ≈ 10 min),
   a bot run of 25–35 min (v1 < 3 min), a critical path of ≈1.8–2.5 km (v1 ≈ 230 m), about 45–60
   distinct spaces and 12 major set pieces (§4.0). Level 0 alone (13,271 m²) is already 4.7× the
   film's entire Backrooms set (≈2,800 m², [W-Film]) (§2.6).
2. **Shape: a one-way chain of small pocket hubs** in four acts. Each has one landmark, one sound
   beacon, one verb and one main obstacle. They are joined by Kane's own connectors (falls, holes,
   fire doors, gaps, chutes), which also hide loading (§2.1, §4.2.1, §5.2.3).
3. **Order: Kane's own chains.** Lobby → arrows and writing room → Staircase Room → white gallery →
   lying fire exit → household and nest → tiled pool → pillar array and pit room → offices with the
   red window → warped room → store copy (§1, §4.3).
4. **Threat: one Tall One plus mimicry under a menace-gauge director.** Beats are opportunities, not
   floor triggers. Behaviours unlock by act, never by captures. About 3 min of clear on-screen time per
   tape (§4.5).
5. **The red rope is the spine of the tape:** guide → cut → found re-tied → pulled taut → the final run
   back along it (§4.5.5).
6. **Sound guides.** Steady mechanical sounds (TV, radio, phone, fridge) guide and mean safety; human,
   intermittent sounds from dead ends are lures. From Act 3, beacons can die near the Tall One (§2.5,
   §4.5.5).
7. **Fix first, in Level 0:**
   - openings that are 0.9 m clear (§3.0);
   - lightmap encoding that triples dark-texel error (§5.4.2);
   - no landmarks or variants: kitchen stamps, pillar hub (§3.8, §3.1);
   - no sound guidance (TV, radio);
   - floor-triggered scares, to be replaced by the director (§6, tier 0).
8. **Tech: a zone graph** (10–14 zones of ≤ 36 chunks) that streams and frees zones inside
   connectors.
   - GPU peak 200–280 MiB, whatever the tape's length.
   - Download ≈30–55 MB.
   - ≈200 chunks bake in 1.2–4.9 h at 64 samples (§5).
9. **Build in spine order, every milestone playable.** Start with the Level 0 fix pass, then the
   `World`/`Zone` refactor, then one zone kind at a time (§6).

### 0.2 Tags and keys
- **[K]**: Kane canon as reported by Wikipedia, press or interviews.
- **[KW]**: Kane canon as described by the fan wikis. These were read only through search-engine
  extracts: Fandom, Miraheze, IMDb, TV Tropes and Medium refused direct loads (402/403 or a JS wall),
  and nothing was done to get around that. Treat them as probably right and check against the video
  before modelling.
- **[Rev]**: blog or review summary.
- **[ext]**: a non-Kane claim seen only in a search extract.
- **Other tags**
  - (meas) = measured in this repo by the scaling pass at commit `e2e8734`, unless another commit is
    named.
  - (est) = estimate. (inf) = inference.
  - (ours) = a design proposal, to tune in playtest.
  - [unverified] = general knowledge not checked (stair and rail norms).
- **Timings.** No video was watched. Times written `@m:ss` are sourced anchors; every other per-area
  time is an (est) split of the known runtime.
- **Source keys.**
  - Kane: [W-…] Wikipedia; [KW Page] Fandom page; [TH-…], [BRM] etc. blogs.
  - Pacing: S1–S51.
  - Tech: T1–T13.
  - All keys resolve in §7. [R] = `docs/RESEARCH.md`.

### 0.3 Map of this file
| Asked for | Here | Notes |
|---|---|---|
| (1) Kane's area sequences and the lessons for a long tape | §1 routes, §2 lessons | §1–§3 keep the area-chaining pass's numbering. Its §2.7 example spine is now §4.3.1 (a); its §4 ranking is §3.0.1 |
| (2) Zone build specs, ranked | §3 (ranked table first, then specs §3.1–§3.19) | |
| (3) Long-form structure, pacing chart, escalation rules | §4 | §4.*n* = the pacing pass's §*n* |
| (4) Technical architecture and budgets | §5 | §5.*n* = the scaling pass's §*n* |
| (5) Consolidated, ranked recommendations | §6 | |
| (6) Sources | §7 | |

`DESIGN_V2.md` cites this file with these keys:

| Key in `DESIGN_V2.md` | Section here |
|---|---|
| [EXP §2.1] | §2.1 connectors |
| [EXP §3] | §3 zone specs |
| [EXP pacing §0] | §4.0 content budget |
| [EXP pacing §2.3] | §4.2.3 mystery layers |
| [EXP pacing §5.1] | §4.5.1 director and per-act settings |
| [EXP scaling-tech] | §5 |

### 0.4 Repo state
The scaling pass measured commit `e2e8734`. Commits that landed while this file was written:
- **`046e9b6`.** Auto-exposure now stops at +18 dB, sensor noise is applied after gamma, and fog fades
  to black. Light-state lookups now stay 0.3 m clear of walls via a per-half-cell wall-edge texture
  (`uEdges`, `fieldAt()` in `src/render/shaders.js`). A neighbourhood term in `src/world/lightfield.js`
  makes corners go dark in a blackout.
  - The field leak in §5.4.3 is therefore addressed, by a different method; re-measure it.
  - LightField build cost (351 ms (meas)) has changed.
- **`6b5d918`.** The exit-door maglock holds until the blackout.
- **`4af1230`.** Pause, resume, notes, replay and resize fixes.

Unchanged at `4af1230` (checked in the code):
- square-root lightmap encoding (`tools/level/encode_lightmaps.py:39`);
- unclamped probe lookups (`uProbe` in `src/render/shaders.js`);
- every chunk loaded and never disposed (`src/world/level.js` `load()`);
- 160-sample bakes (`tools/blender/build_level0.py:42`);
- the generator's opening widths (§3.0).

When this file was written, uncommitted v2 work was in the working tree and was not reviewed here:
- `src/world/zone.js`, `src/world/surfaces.js`;
- `tools/blender/build_zone.py`, `tools/zones/`, `public/zones/`;
- edits to the light field, shaders, grid, nav and assets.

Check the "Status" notes in §5 and §6 against `git log` before acting on them.

---

## 1. Kane's area sequences, episode by episode

The keys in brackets resolve in §7. Times are (est) unless written `@m:ss`.

### 1.1 Found Footage #1: "The Backrooms (Found Footage)", 9:14, Jan 2022 [W-WS][W-FF1]
| # | Space and look | In → out | What happens | Sound | Why it sticks |
|---|---|---|---|---|---|
| 0 | Outdoor amateur film shoot: a container, a friend in an ape suit. The clapper reads "SCENE 7A / TAKE 4 / CAMERA: Kane Pixels / 7/4/91" [KW FF1 Transcript] | Told to "back up for a wider shot", he trips and phases through the ground [W-FF1][KW Kane_Pixels_(character)] | Setup, 0:00–0:45 | Outdoor ambience | The entry is an accident while filming |
| 1 | Yellow rooms; the landing hall looks like the pillared Main Chamber [R] | Falls in, walks | Calls "Hello?". A gangly figure is seen watching `@1:12` and peeks round a corner `@2:42–2:55` [KW The_Lifeform]; screams [W-FF1] | Hum; the screams were edited chimpanzee audio [TH-pre] | The first glimpse is far away and brief |
| 2 | Ladder Room [KW Ladder_Room] | Climbs a ladder into a new room [W-FF1] | An early change of level | — | Verticality from the start |
| 3 | Arrows painted across several rooms [W-FF1][TH-pre] | Follows them (~1 min) | Led by a stranger's trace | — | Wayfinding by a dead person |
| 4 | Wide open room of wall drawings: a face under a drawn window with a sun in clouds, handprints. Writing includes "don't move stay still", "God closed his eyes" and "It hears me" (several times) [KW The_Wall_Drawings][KW The_Wall_Writing]. Other summaries give "I'M STILL ME" and "IT'S HERE IT HEARS" [TH-pre][R] (unresolved) | The arrows end here; he leaves by jumping into a hole in the floor [W-FF1] | A roar behind him, the figure far off; it pursues [W-FF1] | Silence, then a roar | The warning comes seconds before the threat |
| 5 | **Staircase Room**: "empty and dark, with just an illuminated staircase and a few dimly lit doorways"; doors on the left, an opening on the right; recreates a well-known liminal-space photo [KW Staircase_Room]. Wikipedia: "a house basement" [W-FF1] | Drops in; leaves up the stairs | Decompression (~1 min) | (inf) no fluorescent hum | One lit staircase in black |
| 6 | **Empty Gallery Area**: white walls, hardwood floors, long rectangular ceiling lights, a covered courtyard that is probably not enterable; a stray chair, dumpster, rope, filing cabinets [KW Empty_Gallery_Area]. "Indoor courtyard lined with windows" [W-FF1]; "white office-like series of hallways" [KYM]. One blog says "Level 1" and "Level 2 across a chasm" [GIMM]; the wiki lists a "Maintenance Chasm" [KW Category:Locations] (unresolved) | Up the stairs; out through the fire door | Wandering, oddities (~1 min) | (inf) hard-floor steps | The palette flips from yellow to white |
| 7 | Door marked "Fire exit – Keep clear", a large concrete stairwell, another door [KW-T1b] | Climbs | The door opens back into the same yellow area [GIMM][KW-T1b] | — | The exit lies |
| 8 | Yellow rooms again | — | Round a corner the figure hurls a chair at a wall (Kane's original test shot); he flees into a narrow gap in the wall [W-FF1] | Crash | The entity acts on the world |
| 9 | Narrow hallway ending in an angled square hole / steep edge [KW FF1 Transcript][W-FF1] | Through the gap to the edge | He hesitates and turns; the figure grabs and lifts him; the camera falls over the edge [W-FF1] | — | Point of no return |
| 10 | Sky over a backyard, 23 Sep 1996 [W-FF1] | The camera noclips back and falls from a great height | Birds; footsteps approach (last ~30 s) | Birds | The camera survives; he doesn't |

**Shape:** about 10 spaces in 9 minutes. The route goes down, up, back to the start, then off an edge.
There are four creature beats: glimpse, peek, charge, then chair throw and grab.

### 1.2 Found Footage #2, 13:22 (13:23 in some listings), Aug 2022 [W-WS][KW Found_Footage_2]
| # | Space and look | In → out | What happens | Sound | Why it sticks |
|---|---|---|---|---|---|
| 0 | **Garage**: a taped square on the floor. Woodchips and a baseball vanish into it; a tape measure lowered in vibrates at ~28 in, then the anomaly widens [KW FF2 Transcript][TH-11-17] | She falls in with camera, tripod, a clock and a bag of balls [KW] | Experiment turns into accident | Garage room tone | Scientific curiosity |
| 1 | Yellow rooms with household items: a small kitchen set, a couch, "Virco chairs" (gallery file names) [KW]. Uneven architecture, elongated furniture, disrepair [W-WS]. Cabinets with a hood but no stove; mismatched chairs [R] | Lands, walks | Exploring | Hum | Domestic objects in office-like rooms |
| 2 | Locked brown interior door. Through the keyhole: a corridor with light walls, doors and small brown stairs going up [R][KW]; the wiki ties it to the white gallery [KW FF2 Transcript] | Can't get through | Tease of a later space | — | The keyhole view |
| 3 | Dark hallway | — | She switches the camera to night vision [KW Found_Footage_2] | — | The image mode changes |
| 4 | An old car smashed into a wall, black mould, signs of fire, a trail of blood [KW][TH-11-17]; the car from "9780415263573" [R] | — | Discovery | — | A whole car indoors |
| 5 | **Household Area**: plain beige walls, large rooms, sparse furniture, outlets, switches, small round lights [KW Household_Area]. Fans describe a split level with a white banister; the transcript says blue walls and wood floors (conflict) [KW] | Follows handprints and blood [KW] | Dread | — | An apartment where an office should be |
| 6 | **Nest**: a room overtaken by black growth, with a framed painting of a woman [KW][R] | — | The Lifeform wakes and chases her [KW][TH-11-17] | Scream | A sleeping monster in a decorated room |
| 7 | A hallway with green-glowing walls, then the **tiled pool**: white tile on every surface, murky water; she climbs a ledge and a ladder up to another hallway [KW Tiled_Pool_Area][KW FF2 Transcript]. The household's hole leads to the pool [KW] | Drops through a hole; climbs the ladder | The chase continues; she hears it close | Water | The colour switches to green and white |
| 8 | A gap separates the tiled rooms from the Common Backrooms [KW FF2 Transcript] | Jumps it | — | — | A physical leap |
| 9 | Dead end. The Lifeform echoes her cries from the dark ahead [TH-11-17]; green cracks spread across the walls [W-WS] | Cornered | "NO SIGNAL", then the shot pulls back to a TV [W-WS][KW] | Her voice, mimicked | The dead end is the ending |

**Shape:** about 10 spaces in 13 minutes. Two thirds exploration; one long chase in the last third.

### 1.3 Found Footage #3, 45:01, Sep 2024 [W-WS]
The order is reconstructed from Wikipedia plus wiki extracts; placement within a sequence is partly
uncertain.

| # | Space and look | In → out | What happens; sound |
|---|---|---|---|
| 0 | **Ravi's house**: a noise below while he is on the phone; a shattered patio door; a hole in the basement cinder-block wall glowing green [KW Ravi's_House][TH-18-22] | Lights flicker, the ground shakes, he is knocked through [TH-18-22] | A real-world break-in |
| 1 | Falls down a long tunnel and drops **out of a cabinet** into the **Classroom Area**, "rooms that presumably try to resemble classrooms" [KW Classroom_Area]; a user synopsis says "empty meeting office room with a slide-cupboard" [IMDb3] | Chute, then cabinet | School bells play [BARLETTA] |
| 2 | Mezzanine where a cabinet hides a long dark hallway [KW FF3 Transcript] | Pushes the cabinet aside | Hidden door |
| 3 | Maze of rooms and halls [W-WS], including Classic Backrooms (paler chevron paper, wooden baseboards [R]). **Creaky Residence**: a small ceilingless room with a creaky floor and a bathroom; a step ladder up to an attic holding a Guanyin statue [KW Creaky_Residence] | A doorway behind the bathroom leads to the Foreign Music Area [KW] | Creaking floor |
| 4 | **Furniture Store Room**: a door with an EXIT sign above it [KW Furniture_Store_Room] | "This better be an exit." It opens into the **Still Life Area**: dark rooms of trash and mould with an intercom speaker [KW Still_Life_Area][KW FF3 Transcript] | A creature stalks him. He shuts the door; it knocks, then breaks the door off its hinges [KW]. Wikipedia: "a dark, messy room, where an unidentified creature starts chasing him" [W-WS] |
| 5 | **Skywalk** over a city lit in red: frozen, windows like glowing pictures, trees, a road with a turn sign, nothing moving [W-WS][TH-18-22]; a yellow blur like a hazmat suit in one window [TVT] | Flees across [W-WS] | A vista |
| 6 | **Playroom**: a raised platform and a light switch. Lights on, a speaker plays music loudly; lights off, it stops; the creature flips the switch [KW Playroom_Area]. **Speaker Room**: a mirror on the left wall, PA speakers, wires, a large rotating ceiling fan, three passages, an EXIT sign pointing to the studio [KW Speaker_Room]. Both are in the **Foreign Music Area**: oak floors, white walls, drop ceilings with square and rectangular tiles [KW Foreign_Music_Area] | Through openings | Navigation by light and music; a phone call heard from another room [KW] |
| 7 | **Recording Studio**: a radio rig wired to a miniature radio tower; a ramp up to a raised floor with a crawl tunnel beneath [KW Recording_Studio] | Uses the radio | Chatter, then the song "Do You Like Air Conditioning?" starts. Back at the transmitter, a humanoid rushes him [W-WS]. The wiki says Kane's "Still Life" track also plays from speakers [KW] |
| 8 | **Old Living Room / Old Attic**: floral wallpaper, oak floor, a wardrobe, a grandfather clock lying on the floor, armchairs, sofas, a stool. A staircase at one end; at the other a low crawl tunnel and a small high tunnel inside a picture frame [KW Old_Living_Room][KW Old_Attic] | Crawls in, drags a club chair over the tunnel, drops the wardrobe on it, goes upstairs [KW] | An active escape |
| 9 | **Maintenance Area**: mostly concrete, a large fan at the far end, closet doors [KW Maintenance_Area] | Stairs in, closets out | Industrial breather |
| 10 | **Conference Office Area**: tables, chairs, whiteboards, metal shelves, desks, filing cabinets, scattered papers; a long window onto the red city; a green light appears [KW Conference_Office_Area][KW The_Green_Light] | Closets in, skyway out [KW] | The window |
| 11 | Second skywalk, then rooms with yellow floral wallpaper; a nook (desk lamp, wall lamp, microwave, couch) reached by crawling through a tunnel [KW FF3 Transcript] | Crawl | Rest |
| 12 | "Hours later": **a house standing in the middle of a large room** [W-WS] | — | A man (late 2000s; a FreeCreditReport.com ad plays on his TV [KW Found_Footage_3_Father]) talks with Ravi through a wall; neither can see the other. He tears off loose wainscoting; a loud rushing noise shakes the room; he cries out; silence [W-WS][KW]. A picture of a man and child falls [BARLETTA] |
| 13 | A red-lit place in or near the red city [TH-18-22], "9 hours" in [IMDb3] | — | Ravi talks to the failing camera about the sky and a summer with friends Gary and Linda [W-WS]; the "Still Life" track plays nearby [KW FF3 Transcript] |

**Shape:** about 20 spaces in 45 minutes, with 2–3 creature beats and one real-world contact beat.
- It is "mostly just the build-up" [LMO]; the "music adds to each setting" [BARLETTA].
- A fan calls it the series' "most environmentally unique" episode [X-fan].

### 1.4 Pitfalls, 14:04, May 2022 [W-WS], plus *Report* and *Reunion*
| # | Space | In → out | What happens |
|---|---|---|---|
| 0 | **Room 14D**: Common-style, a 5×7 grid of square pits, a wooden door on the far side [KW Room_14D] with a faint green glow [KW Pitfalls] | The team crosses; Mark reaches the door first [W-WS] | Procedure and banter |
| 1 | Marvin trips into **pit 22**, a chute in the wall dropping into **Room 14D-22A**: Classic-style near the chute, office-like further on [KW Room_14D-22A][W-WS] | Falls in | Alone |
| 2 | A twisted hall, then a small gap under a wall [KW Room_14D-22A] | Squeezes under | — |
| 3 | **Red Neighborhood**: a street linked by tunnels; 4 houses on each side, white fences, concrete platforms, cobra-head streetlights, hydrants, sewer lids; red light; a dark "sky" dotted with white [KW The_Red_Neighborhood] | Walks to the house at the end [W-WS] | Follows distant cries for help [W-WS] |
| 4 | **House**: inverted traffic signs stuck in the carpeted floor [KW Inverted_Traffic_Signs]; a "lived-in" room with scraped walls, flattened boxes, a backpack, chairs [AA] | Goes inside | The "person" is a Lifeform mimicking a voice; a chase cut with surveillance-camera angles [KW][TH-pre] |
| 5 | Back at the chute | Runs back and falls; a suitcase on a rope tether is sent down; he is pulled up, coughing [KW Pitfalls Transcript][KW Marvin_E._Leigh] | Rescue |

**Afterwards**
- *Report* (6:21): Division 14 is sealed and boarded [W-WS][TH-11-17].
- *Reunion* (13:12): a walkway is built over the pits and the team enters the large, mostly dark Room
  14C. They find a drawn map; Tench ambushes them and Mark is shot [W-WS][KW Reunion].

### 1.5 Static Dead End, 4:02, Feb 2025 [W-WS]
1. Marvin and George argue about Tench's death [W-WS].
2. Room 14D has been rebuilt: the walkway is finished, and a metal frame with a winch stands over pit
   22 [KW Room_14D].
3. The far door opens onto the warped room (§3.15).
4. A screech `@3:58`, and the video ends [KW Static_Dead_End_(room)].

**Shape:** one space, pure wrongness, one sound.

### 1.6 Everything Must Go, 16:04 [W-WS][GIGA][DREAD]
Released in the film's extended cut on 3 Jul 2026 and on YouTube on 18 Aug 2026 [R].
1. **Kelowna Branch**: Classic décor, raised trim, 1×2 ft ceiling tiles (the store basement's tiles)
   [KW Kelowna_Branch]. Photo slides show a very low archway and a three-handled door; the hazmat team's
   voices are muffled [BRM].
2. An **open circular area**, later the KLWNA Outpost (folding tables, supplies) [BRM][KW KLWNA_Outpost].
   Three "EVERYTHING MUST GO" signs; two are clipped into the floor [BRM][KW].
3. **Day 2.** The signs are exact copies, down to their blemishes; a sample shows they are
   screen-printed. One is cut free, but its remnant is encased in concrete under the carpet [BRM].
4. Triangulation predicts another sign beyond a wall. A removed panel reveals a person-sized cavity
   holding a sign. A hand is seen in the wall, so the panel on the other side comes off too [BRM].
5. The hand belongs to a pirate mannequin holding a ship's wheel. Beyond it is a **dark maze copying the
   store**: tiled floors, carpeted sections, large poles, blue and white walls, signs hanging from the
   ceiling, lawn furniture, ladders, boxes, mannequins clipped into the floor. The team needs
   flashlights [BRM].
6. An empty room holds a **TV** showing rapid cuts and a blue "No Signal" screen in Chinese [BRM] (or "a
   Japanese broadcast" [NSC]), with a distorted piano tune [W-WS].
7. Banging grows louder; a tall figure stands in shadow; Naren runs; cut [BRM].

### 1.7 The film *Backrooms* (A24; 110 min [W-Film]; US release 29 May 2026 [W-Film])
**Cold open (Naren's tape).** A seagull flies in and he follows it. Half-formed shop signs, furniture
clipping into walls, a door creaking open behind him; a giant chases him into a dead end [TH-Film].

**Clark's first trip**
- Odd red switches have appeared at the breaker box, and there is a glowing slit in the wall
  [MUSE][W-Film].
- The first room: yellow walls, buzzing lights, a pile of furniture in the middle, two chairs fused
  together. A standee greets him in many languages [TH-Film].
- A room watched by a wall-mounted CCTV camera [TH-Film]. A square crawlspace behind a fake wall panel
  leads to a duffle bag holding Naren's ID [KW CCTV-Monitored_Room].
- **Throne Room**: a purple throne; shoes fused into the carpet; a parrot; a hole in front of the throne
  with chairs at the bottom [KW Throne_Room].
- A shadow drags the standee past an opening. He flees with a chair as proof and tapes off the portal
  [TH-Film][MUSE].

**The expedition**
- A rope is tied to a bed and Bobby is lowered down "The Verticality", a 20-ft slide tunnel [WRAP-PD],
  also described as a "24.5° declining trash chute" [KW Piled_Laundry_Area].
- At the bottom is a **sideways laundry/trash room**: ceiling tile and carpet on the walls, wallpaper on
  the floor and ceiling [WRAP-PD]. It holds a copy of Clark's shirt and a shattered caveman cutout
  [TH-Film][TVT-film].
- Bobby is dragged into a sideways door. The bed is pulled across and knocks Clark and Kat down a ramp
  [KW Clark].

**Separation**
- Clark runs through a **Christmas-tree room** (lights out, entered from a yellow chevron room [KW
  Christmas_Area]; a half-formed woman shuffles toward him [TH-Film]), then through **pool rooms**
  [TH-Film].
- Kat sees him through a wall; he cannot see her. He sets the camera down and something tall picks it
  up [TH-Film][W-Film].

**Mary**
- In the store: a whiteboard map with a door drawn on it, and a mural of a giant on a throne with
  "tables don't bleed" [TH-Film]. Clark chokes her unconscious.
- She wakes in a **dining room and kitchen** with three seated Still Lifes and a fridge
  [TH-Film][MUSE].
- Pirate Clark kills Clark. Mary runs up a "tower of wall-less rooms" [TH-Film], with stairs to a **door
  on the ceiling** [MUSE]. The **Vertigo Room** is a large atrium with a pit and a song playing from
  down the pit [KW The_Vertigo_Room].
- She passes a multi-storey copy of the store and a copy of her childhood home, and grabs a piece of
  concrete [MUSE].
- She sets off a gas trap, breaks the giant's peg leg and crawls into a gap too narrow for it
  [TH-Film][R].
- Async takes her to an interview room, yellow below and white above; the yellow line rises during the
  scene [TH-Film][R]. The film ends on a montage of copied spaces [TH-Film].

**Production facts that matter for us**
- **Set size.** "More than 30,000 square feet (2,800 m²) of Backrooms sets were built across four sound
  stages" [W-Film], mostly "hallways and skewed rooms" [DEZEEN][WRAP-PD]. Kane's wish-list map was about
  100,000 sq ft, ≈9,300 m² [MPA-PD].
- **Linear build.** "Lighting and set breakpoints had to unfold in a linear sequence" [MPA-PD]. The
  store basement and the Backrooms adjoined on stage, with two portals cut in the shared wall
  [DEZEEN][MPA-PD].
- **Colour.** The carpet tone switches at a corner [GALERIE]. The palette steps from the store's greys
  and blues, to the basement's neutral beige, to yellow [WMAG].
- **Ceiling.** A 2'×4' grid with 180 fixtures holding 360 Astera Titan tubes [ASC, extract only].
- **Pacing.** The editor calls the YouTube videos "very slow and kind of hypnotic", with "long takes
  where nothing's happening" [S38]. In the film, about 20–25 minutes pass after the pre-title before it
  goes back into the Backrooms [S38].

### 1.8 Side routes worth taking from
- **Informational Video (8:01).**
  - Tench loses the group and, "without the red tether", gets lost [KW Peter_Tench].
  - He passes a room with an unknown substance on the floor, then the Cottage-Forest Area [KW
    Peter_Tench], then a large room with railings and a recessed shelf [W-WS] (earlier research: risers
    and rubble [R]).
  - There is a wall with voices conversing behind it [TVT].
  - At the outpost door he unlocks it, motion sensors trip, an alarm sounds and the lights turn red [KW
    Peter_Tench][R].
- **Motion Detected (4:07).** Seven motion cameras stand along the row of cells nearest the Threshold [KW
  Motion_Detected]. At `@03:53` camera 5 catches a dark mass behind a far wall or pillar [W-WS][R].
- **Damage Control** ends on a phone ringing in an empty room [W-WS].

---

## 2. How Kane chains areas: lessons for one long tape

### 2.1 Connector vocabulary
The "Kind (§5.2.3)" column gives the streaming connector each Kane device maps to.

| Connector | Kane examples | Use for us (ours) | Kind (§5.2.3) |
|---|---|---|---|
| Involuntary fall through a floor or wall | FF1 film set; FF2 garage; FF3 basement wall → tunnel → cabinet; the film's wall slit | Tape start; one mid-tape "shift" | `drop` |
| Jump down a hole | FF1 escape from the charge; FF2 household floor → pool | An escape that commits the player one way | `drop` |
| Pit or chute | Pitfalls pit 22; the film's 20-ft / 24.5° slide | A fall that opens a detour instead of killing | `drop` |
| Ladder or stairs up | FF1 ladder, Staircase Room, fire stair; FF2 pool ladder; FF3 attic stairs; the film's tower stairs to a ceiling door | Relief, vistas, a "return" | `stairs` (a ladder with a hatch is a short flight) |
| A door that lies | FF1 fire exit back to yellow; FF3 EXIT sign into the Still Life room | False hope, 2–3 per tape | `door_airlock` |
| Locked door with a keyhole | FF2 | Foreshadows a later zone | none (a peek) |
| Hidden door | FF3 cabinet over a hallway, closets to the maintenance area; the film's fake wall panel | Rewards discovery | `door_airlock` or `tunnel` |
| Squeeze | FF1 wall gap; Pitfalls gap under a wall; FF3 crawl tunnels; the film's escape gap | Escape from big threats; rare set pieces | `squeeze`, `tunnel` |
| Cut through | EMG drywall panels; FF3 wainscoting; Async boards and blast doors [R] | A player action that opens a zone | in-zone, or `door_airlock` |
| Bridge or jump over a void | FF3 skywalks; the 14D walkway; FF2 gap jump | Vista plus tension | in-zone |
| Peek | FF3 office window; the film's see-through wall; CCTV | Foreshadowing; the horror of a shared space | none |
| Rope | Async red tether; Pitfalls rescue suitcase; the film's rope tied to a bed | Guidance and lifeline (the user liked the rope) | none |

### 2.2 Rhythm
Space counts are from the §1 tables.

| Video | Runtime | Spaces | Creature beats | Ends on |
|---|---|---|---|---|
| FF1 | 9:14 | ~10 | 4 | The camera falls from the sky |
| FF2 | 13:22 | ~10 | 1 long chase | A dead end, then the TV reveal |
| FF3 | 45:01 | ~20 | 2–3, plus the house shaking | A quiet monologue |
| Pitfalls | 14:04 | ~6 | A lure, then a chase | The rope pull |
| EMG | 16:04 | ~6 | 1 | Flight, then a cut |

- A new space roughly every 1–2.5 minutes.
- About one threat sequence per 10–15 minutes.
- At least half of every runtime is threat-free exploration.
- Kane's narrow spots (FF1 gap and edge, Pitfalls under-wall gap, FF3 crawls, the film's last gap) are
  always story beats, never the default width of a route.

### 2.3 Ten beats every tape has
1. A real-world prologue.
2. An involuntary entry.
3. An early trace of people: arrows, a camp, writing, an outpost.
4. Domestic objects in the wrong place.
5. A colour or material shift: the white gallery, tile, red, green.
6. A change of level.
7. A sound that lures.
8. A wrong exit.
9. A last squeeze, edge or dead end.
10. An outro beat: sky, TV, monologue.

### 2.4 Light and colour by depth
| Zone type | Kane examples |
|---|---|
| Real world | Greys and blues, then beige [WMAG] |
| Yellow fluorescent | The default zone [R] |
| White or cool | FF1 gallery [KW Empty_Gallery_Area] |
| Dark: lamp or practical lights only | Staircase Room, 14C, Cottage-Forest, the EMG maze, the Christmas room [KW] |
| Green | Portals and danger: FF3 hole, FF2 hall and cracks, the 14D door, the office light [KW] |
| Red | Outdoors and endings: the neighbourhood, the city, the FF3 ending; the Async alarm [KW][R] |

Kane warns against default zones that get "too dark… too green" [R Part 2 A1]. Keep green a rare
signal.

### 2.5 Kane's sound guidance, usable as mechanics
| Cue | Where | What it does | Source |
|---|---|---|---|
| Cries for help | Pitfalls | Lure; it is the entity | [W-WS][KW Pitfalls] |
| Her own voice echoed ahead | FF2 | Lure into a dead end | [TH-11-17] |
| School bells | FF3 landing | Says what kind of space this is | [BARLETTA] |
| Intercom or PA music | FF3 | Leads on; switching lights on triggers it | [KW Playroom_Area][W-WS] |
| Radio chatter; a phone call from another room | FF3 | Hope; bleed from the real world | [KW Speaker_Room][W-WS] |
| A voice through a wall | FF3 house | Contact that fails | [W-WS] |
| TV with "No Signal" and piano | EMG | Marks a room in a dark maze | [BRM][W-WS] |
| Banging that grows louder | EMG | The threat approaching | [BRM] |
| Music box, "Feliz Navidad" | Film, Christmas room | Marks a dark room | [KW Christmas_Area] |
| Song from down a pit | Film, Vertigo Room | Pulls attention downward | [KW The_Vertigo_Room] |
| Multilingual greeter | Film | The wrong voice in a store | [TH-Film] |
| Breathing | Cottage-Forest | Unseen presence | [KW Cottage-Forest_Area] |
| Voices behind a wall | Informational Video | Mystery | [TVT] |
| Threshold ringing | Async | Distance to the exit | [R] |
| Phone ringing in an empty room | Damage Control | Dread | [W-WS] |
| Peg-leg thud | Film | Identifies the threat | [R] |

### 2.6 The scale lesson
- The film's whole Backrooms set was ≈2,800 m² and carried a feature film [W-Film][DEZEEN][WRAP-PD].
- Our Level 0 is already 115.2² = 13,271 m² (`tools/level/gen_level0.py`), larger than Kane's ≈9,300 m²
  wish list [MPA-PD].
- So count "10×" in **distinct authored spaces and beats**: about 45–60 spaces and 12 major set pieces
  for ≈100 minutes, of which 6–8 involve the threat. Do not count it in floor area.
- The film's sets were a **linear chain with breakpoints** [MPA-PD], not an open maze.

The area-chaining pass also built a 7-segment example spine from these lessons. It is merged with the
pacing pass's template in §4.3.

---

## 3. Zone build specs, ranked

### 3.0 Common rules, fitted to the repo
**What the generator does today** (`tools/level/gen_level0.py`):

| Item | Value | Code |
|---|---|---|
| Collision raster | 0.15 m pixels | `PX`, :29 |
| Nav half-cells | 1.2 m (8 px) | `HC`, :30 |
| Light cells | 2.4 m | `CELLS`, :33 |
| Chunks | 19.2 m | `CHUNK_HC`, :34 |
| Ceiling height | 2.75 m | `WALL_H`, :37 |
| Walls | 2 px (0.3 m) thick, centred on half-cell lines; each 1.2 m segment rasterised 10 px (1.5 m) long, a **0.15 m overhang at both ends** | `rasterize()`, :379–404 |
| Corridors | 2 half-cells with p = 0.8, otherwise 1 | `gen_corridors()`, :125 |
| Room doorways | 1 segment, unless the side has ≥ 5 segments and a 40 % roll gives 2 | `gen_rooms()`, :178 |
| Wall gaps | 3 px = 0.45 m, 14 placed | `cut_gap()`, :531; :585 |
| Pillars | Cruciform, 1.5 m tip to tip, 0.6 m thick, on a 4.8 m lattice | `gen_open()`, :200 |

**Clear widths that result** (derived from the code):

| Opening or corridor | Nominal | Clear |
|---|---|---|
| 1-segment opening | 1.2 m | **0.9 m** |
| 2-segment opening | 2.4 m | 2.1 m |
| 1-half-cell corridor | 1.2 m | 0.9 m |
| 2-half-cell corridor | 2.4 m | 2.1 m |

Most room doorways are therefore 0.9 m clear: the "too narrow everywhere" complaint. `DESIGN_V2.md`
§0 reaches the same diagnosis.

**Rules for v2** (ours, from §1, §2.2 and the pacing pass's chase lanes):
- **Modules.**
  - Hand-authored footprints in multiples of 2.4 m.
  - Doorway "ports" 1.2 m or 2.4 m on grid lines.
  - Remove the wall-end overhang (fill only true corners), so openings are their nominal width.
- **Widths.**
  - Main routes ≥ 2.4 m nominal (≥ 2.1 m clear), or open wall ends.
  - Chase lanes and long halls 3.6 m nominal (3.3 m clear).
  - 1.2 m only for doorways or stretches under 6 m.
  - Squeezes of 0.45–0.6 m only as authored, lit, marked set pieces, at most one per ~10 minutes
    (§2.2).
- **Ceiling height is a landmark tool.**
  - 2.4 m for residential rooms and 14C (Kane lowers 14C's ceiling [KW Path_14]).
  - 2.75 m for Level 0.
  - 3.0–3.6 m for the gallery and pool.
  - ≥ 4.5 m for warped rooms and atria.
- **Material changes** happen at corners or doorframes [GALERIE].
- **Preventing light leaks** in new modules.
  - Walls ≥ 0.2 m thick (lobby walls are 0.3 m).
  - Closed ceiling slabs, with floors and ceilings running under walls.
  - Include blocker geometry from neighbouring modules in every bake.
- **No pure-black rooms.** Every dark room gets ≥ 1 motivated practical light (EXIT sign, TV, window,
  lamp, dropped flashlight), so auto-exposure never stares into pure black.
- **Darkness levels:** L3 = ≥ 80 % of fixtures on; L2 = mixed; L1 = practicals only; L0 = lamp required.
- **Scores:** K = Kane-recognisability, B = buildability, each 1–5.

### 3.0.1 Ranked list
"K+B rank" is the area-chaining pass's order: K + B, ties broken by how much the zone fixes the user's
complaints (landmarks, sound guidance, variety). "Batch" is this synthesis's build order, which follows
the spine (§4.3) so that every milestone plays end to end (§5.11).

| K+B rank | Batch | § | Zone | K | B | Place in the spine (§4.3) | Answers |
|---|---|---|---|---|---|---|---|
| 1 | A | 3.1 | Main Chamber pillar hall | 5 | 5 | Lobby spawn hub; later a dark pillar array (revisit) | Landmarks; chase arena |
| 2 | B | 3.2 | Writing room, arrows, ladder | 5 | 5 | Act 2: first chase | Variety; trace wayfinding |
| 3 | D | 3.6 | Pit room | 5 | 4 | Act 3 | Falls become routes |
| 4 | E | 3.16 | Furniture-store maze | 5 | 3 | Act 4 finale; its kit is shared with the prologue store | TV beacon; finale |
| 5 | A | 3.17 | Expedition outpost and camp | 4 | 4 | Lobby camp (Rest 1) | The red rope; TV beacon; checkpoints |
| 6 | B | 3.3 | Staircase Room | 4 | 4 | Rest 3 | Iconic single image |
| 7 | B | 3.4 | White gallery and fire stair | 4 | 4 | Act 3 opener | Palette break; "the exit lies" |
| 8 | A | 3.5 | Room 14C-like dark rooms | 4 | 4 | Act 2 dark sector | Lamp gameplay; dark-rendering showcase |
| 9 | A | 3.8 | Half-kitchen inserts | 3 | 5 | Every 60–90 m in the lobby; kitchen pocket = Rest 2 | The user's request; cheapest landmark |
| 10 | C | 3.13 | Tiled pool | 4 | 3 | Act 3 chase | Strong set piece |
| 11 | D | 3.9 | Offices with the red window | 3 | 4 | Act 3, below the pit room | Vista; phone beacon |
| 12 | R | 3.12 | Living room, studio, speaker room | 3–4 | 3 | Reserve (Tape 2) | Best sound-guidance sequence |
| 13 | R | 3.10 | Classroom | 2–3 | 4 | Reserve | Bell beacon; cabinet entry |
| 14 | R | 3.14 | Cottage-forest and risers | 2–3 | 4 | Optional side rooms | Pure dread |
| 15 | C | 3.7 | Household and nest | 3 | 3 | Act 3 | Nest set piece; keyhole payoff |
| 16 | D | 3.15 | Warped dead end | 3 | 3 | Act 4 opener | Wrongness peak |
| 17 | R | 3.11 | Playroom | 2 | 4 | Reserve | Light/music trade-off |

**Batches**

| Batch | Contents | In §6.2 |
|---|---|---|
| A | The Level 0 fix pass inside today's lobby zone: stamps and districts, no new zone | Tier 0 |
| B | The FF1 chain: the first new zones | Item 13 |
| C | The FF2 chain, plus the crashed-car side room (§3.18) | Item 14 |
| D | The Division 14 chain | Item 15 |
| E | The finale and the prologue | Item 16 |
| R | Reserve for Tape 2, or optional side rooms | — |

The area-chaining pass suggested ranks 1–3 and 5–9 as the first batch, because they reuse the Level 0
kit and fix the landmark and monotony complaints first. Batch A plus B keeps that intent, except the
pit room, which waits for the zone system.

### 3.1 Main Chamber pillar hall (K5 B5)
- **Kane:**
  - An ~100×100 m hall just past the Threshold, with a uniform grid of cruciform pillars; the layout
    turns irregular beyond it [KW Main_Chamber][KW The_Complex].
  - Seven motion cameras stand along "lateral division A", the row of cells nearest the Threshold;
    camera 1 faces north down the centre [KW Motion_Detected].
  - Division 14 is entered at the "14th row" [KW Path_14]. FF1's landing room looks almost the same
    [R].
- **Size (est):**
  - Full size 100.8×100.8 m with a 7.2 m pillar pitch (14 rows × 7.2 m = 100.8 m, which fits "row 14"
    (inf)). Budget version 57.6×57.6 m (3×3 chunks).
  - Pillars 3.6 m tip to tip with 1.2 m arms; today's are 1.5 m on a 4.8 m lattice (§3.0).
  - Ceiling 2.75 m; Kane gives no figure [R].
- **Materials:** the Level 0 set, including Kane's oversized 1.27×1.14 m ceiling tiles [R]; wallpapered
  pillars with corner guards (ours).
- **Light:** the full troffer grid (L3). Kill 2–3 far rows and 10–15 % of fixtures at random, so the
  distance falls into darkness (ours).
- **Model:**
  - An outpost booth (§3.17) and 7 tripod cameras with cable runs.
  - Cell numbers in floor tape (ours).
  - Boards over one perimeter opening, after *Report*'s sealing [TH-11-17].
- **Sound:** dense hum, a portal distance tone [R], camera relay clicks (ours).
- **Threats:** the Tall One peeking from behind a far pillar, or a dark mass between a pillar and the
  ceiling (Motion Detected). The pillars make this the best arena for breaking line of sight.
- **Connects:** a hub with perimeter ports every 2–3 cells; one boarded port leads to §3.5.

### 3.2 Wall-writing room, arrow trail and ladder room (K5 B5)
- **Kane:**
  - Ladder up; arrows painted across several rooms.
  - A wide open room with a face, a drawn window with a sun, handprints and imperative text.
  - Roar, charge, drop through a hole [W-FF1][KW The_Wall_Drawings].
- **Size (est):**
  - Ladder room 4.8×4.8 m, with a 0.9 m hatch and a 3 m ladder.
  - Writing room 9.6×12 m with few internal walls, so the charge is visible from the far end.
  - Exit hole 1.2×1.2 m.
- **Materials:** Level 0 plus decals.
  - Black and red arrows, 0.4–0.8 m long, at 1.2–1.6 m height; some scratched so the gypsum shows
    through torn paper.
  - A 4–5 m mural cluster.
- **Light:** L3, with the fixture over the mural flickering (ours).
- **Model:** aluminium ladder, hatch, and a corner camp of whoever was here (bag, cans) (ours).
- **Sound:** the hum ducks out while the player reads (FF1 goes silent near its end [R]), then a roar
  behind.
- **Threats:** a Tall One charge, escaped by dropping through the hole.
- **Connects:** the arrows start 40–80 m earlier, in normal yellow rooms; the hole leads to §3.3.
- **Writing:** our own phrases in the same imperative, repetitive register (follow `docs/WRITING.md`).

### 3.3 Staircase Room (K4 B4)
- **Kane:**
  - Dark and empty, one illuminated staircase, dim doorways (doors on the left, an opening on the
    right); it recreates a liminal-space photo [KW Staircase_Room].
  - "A house basement" [W-FF1]. A working light switch [R]. The stairs lead to the gallery [KW].
- **Size (est):** 8.4×10.8 m, ceiling 2.4 m. A straight stair 1.2 m wide with 14 risers of ~0.19 m
  [unverified norms], rising 2.7 m.
- **Materials:** dirty off-white painted drywall, dark carpet, a wooden stair with a rail.
- **Light:** L0/L1. Only the stair head is lit, by a warm bare bulb; the doorways carry faint spill. The
  switch lights one fixture (ours).
- **Model:** rubble and carpet scraps under the ceiling hole, 3 interior doors, a switch plate.
- **Sound:** no fluorescent hum; near silence; a distant scream from above (ours).
- **Threats:** none (decompression). Optionally, a Copy stands in a doorway after the switch is used
  (ours).
- **Connects:** a one-way drop of ~2.7 m in, with a camera dip on landing; out up the stairs.

### 3.4 White gallery hallway and fire-exit stair (K4 B4)
- **Kane:**
  - White walls, hardwood floors, long rectangular lights, an indoor courtyard lined with windows, a
    stray chair, dumpster, rope and filing cabinets [KW Empty_Gallery_Area][W-FF1].
  - "Fire exit – Keep clear" leads to a large concrete stairwell and back into the yellow rooms
    [KW-T1b][GIMM].
- **Size (est):**
  - Corridors 3.0 m wide, ceiling 3.3 m, runs of 15–25 m.
  - A 9.6×9.6 m courtyard behind a window band (sill 0.9 m, head 2.4 m).
  - Stair core 3.0×6.0 m: two 1.2 m flights per storey, steel rail.
- **Materials:**
  - Matte white paint, oak strip floor, thin black window frames.
  - Stairwell: painted concrete, yellow nosings, a steel fire door with a push bar.
- **Light:** L3. Continuous linear fixtures at a cooler ~4000 K, against Level 0's yellow; a caged
  bulkhead light on each landing.
- **Model:** chair, dumpster, rope coil, filing cabinets, picture rails, an extinguisher cabinet (ours).
- **Sound:** hard-floor footsteps, longer reverb, a softer hum.
- **Threats:** a relief zone. The trap is the return: the fire door opens into yellow, and the entity
  throws something [W-FF1].
- **Connects:** stairs up from §3.3; a one-way fire door into a different yellow sector.

### 3.5 Room 14C-like dark rooms (K4 B4)
- **Kane:**
  - Reached through an array of pillars [KW Division_14].
  - Lower ceiling, no working lights, epoxy floor, white walls, black vinyl trim, smaller ceiling tiles,
    some fallen [KW Path_14][KW Mark_Blume]; fixtures whiter than the Common zone's [KW Path_14].
  - A crude map drawn on a wall [KW Reunion].
  - The team uses flashlights and is ambushed by a person [W-WS].
- **Size (est):** 19.2×28.8 m, partitioned into 4.8–9.6 m rooms and 2.4 m corridors. Ceiling 2.4 m;
  tiles 0.61 m (2×2 ft [WIKI-DC]).
- **Materials:**
  - Scuffed white drywall, a 10 cm black cove base.
  - Grey semi-gloss epoxy floor, which catches the lamp's specular.
  - A white T-bar grid; fallen tiles expose a black plenum with ducts.
- **Light:** L0. Practicals only: an EXIT sign, a lit doorway back to yellow, a dropped flashlight still
  on, chem lights (all ours).
- **Model:**
  - Broken tiles and dead troffers hanging by one corner.
  - A wall map that doubles as the zone's real map.
  - Expedition debris, folding chairs.
- **Sound:** no hum; ticking, drips, squeaky footsteps.
- **Threats:** Copies that freeze in the lamp beam (DESIGN.md chapter 2); knocking; a human-like ambush.
- **Connects:** off the pillar hall through a boarded opening; out to §3.6.

### 3.6 Room 14D-like pit room (K5 B4)
- **Kane:**
  - A 5×7 grid of square pits and a wooden far door with a faint green glow; the 22nd pit is a chute
    [KW Room_14D][KW Pitfalls][KW Room_14D-22A].
  - Later additions: a walkway, railings, a steel frame and winch over pit 22, scaffolding, a modified
    golf cart [KW Room_14D].
  - The rescue is a suitcase on a tether [KW Pitfalls Transcript].
- **Size (est):** 1.2×1.2 m pits with 0.6 m strips give a 9.6×13.2 m pit field (5 × 1.2 + 6 × 0.6 =
  9.6 m; 7 × 1.2 + 8 × 0.6 = 13.2 m) inside a 14.4×18 m room; ceiling 2.75 m.
- **Materials:** Level 0. The wallpaper continues 1–2 m down each pit, then fades to void; frayed carpet
  lips.
- **Light:** L3, with no bounce from the pits.
- **Model:**
  - Pit numbers in floor tape (ours).
  - Suitcase and rope; a red rope spool.
  - A 0.6 m plank walkway with a timber rail; an A-frame winch; scaffolding.
  - A door with green light at the cracks.
- **Sound:** air rumble from the pits (ours), rope creak, a thud.
- **Threats:** a fall is a detour, not a death. The pit drops to a chute, then to office-like rooms
  (§3.9), then through a gap under a wall to a red street, with a voice lure. The way back is a rope pull
  or a winch (ours).
- **Connects:** between yellow sectors; the far door leads to §3.15.

### 3.7 Household area and nest (K3 B3)
- **Kane:**
  - Beige walls, large rooms, switches, small round lights [KW Household_Area].
  - The keyhole door [R]; a night-vision hallway [KW Found_Footage_2]; a blood trail and handprints
    [KW].
  - A split level with a white banister, or blue walls (conflict) [KW].
  - The nest with a portrait [KW][R]; a hole down to the pool [KW].
- **Size (est):** rooms 3.6×4.8 m to 6×7.2 m, ceiling 2.4 m. Split-level flights of 5–6 steps (~1 m)
  [WIKI-SPLIT]; rail at ~0.9 m [unverified]; doors 0.8–0.9 m.
- **Materials:** beige eggshell paint, white trim, beige carpet and oak, brown six-panel doors.
- **Light:** L1/L2: warm round flush fixtures, many off. No fluorescents, which is the contrast.
- **Model:**
  - Sofa, armchair, coffee table, bookshelves, lamps, a clock.
  - Banister and newel posts; our own portrait.
  - Vine-growth meshes for the nest; restrained blood decals.
- **Sound:** room tone, a clock, a muffled TV behind a wall as a beacon (ours), creaks.
- **Threats:** the Tall One asleep in the nest, woken by light or noise; voice mimicry; a Copy on the
  sofa.
- **Connects:** the keyhole is seen early; entry later along the blood trail; exit through a floor hole
  to §3.13.

### 3.8 Half-kitchen inserts (K3 B5)
- **Kane:**
  - FF2 has a small kitchen set, a couch and Virco chairs [KW]; cabinets with a hood but no stove [R].
  - The film has a dining room and kitchen with seated Still Lifes and a fridge [TH-Film][MUSE].
- **Size (est):**
  - A 2.4×4.8 m nook inside any yellow room.
  - Base cabinets 0.6 m deep × 0.9 m high; uppers from 1.4 m; a 0.76 m gap under the hood.
  - Fridge 0.75×0.75×1.7 m.
- **Materials:** oak or almond laminate; a linoleum rectangle that ends in carpet; the wallpaper continues
  behind.
- **Light:** the room's troffers (office light on domestic objects feels wrong), plus a flickering
  under-cabinet tube (ours).
- **Model:**
  - Cabinets with some doors missing; a sink with no tap; a fridge ajar spilling light.
  - A dinette table with mismatched and school chairs; a calendar.
- **Sound:** a fridge compressor cycle as a beacon (ours); a dripping tap.
- **Threats:** Copies seated at the table; the fridge as a reveal.
- **Connects:** a drop-in stamp about every 60–90 m (ours). The cheapest landmark there is; cost in
  §5.2.5.

### 3.9 Offices: commercial and conference (K3 B4)
- **Kane:**
  - Commercial office: objects littered around [R]; 14D-22A turns office-like further from the chute
    [KW Room_14D-22A].
  - Conference office: tables, chairs, whiteboards, metal shelves, desks, filing cabinets, papers; a
    long window onto the red city; closet doors to the maintenance area; a skyway out; a green light
    [KW Conference_Office_Area][KW The_Green_Light].
- **Size (est):**
  - Conference room 7.2×12 m with a 4.8×1.2 m table; a window band 1.2 m high × 9.6 m long.
  - Open office 14.4×19.2 m with 1.5 m partitions; ceiling 2.75 m.
- **Materials:** grey-blue carpet tiles, beige vinyl wallcovering, 2×4 ft tiles and troffers [WIKI-DC].
- **Light:** L2 cool troffers; the red window light cuts across the table.
- **Model:**
  - Chairs, some tipped; whiteboards with our institute's diagrams; binders.
  - Filing cabinets with one drawer open; CRT desks; desk phones.
  - Paper decals; a dead plant.
- **Sound:** HVAC; a ringing phone as a beacon; radio squelch.
- **Threats:** Copies switching rooms off one by one (the FF3 creature flips switches [R]); the Tall One
  seen outside on the skywalk.
- **Connects:** closets as hidden doors to a concrete stair; a skywalk onward.

### 3.10 Classroom (K2–3 B4)
- **Kane:** arrival by dropping out of a cabinet; a series of classroom-like rooms; school bells; a
  mezzanine with a cabinet hiding a hallway [KW Classroom_Area][KW FF3 Transcript][BARLETTA]. No
  chalkboard is confirmed.
- **Size (est):** rooms 8.4×9.6 m, ceiling 3.0 m; a mezzanine at +2.7 m with a guard rail of ~1.1 m
  [unverified].
- **Materials:** cream VCT tile, painted block walls, corkboard strips, troffers (L3).
- **Model:**
  - 20–24 chair-desks, a teacher's desk, a whiteboard, a clock, a PA speaker, faded posters.
  - Cubby cabinets: one is the entry, one hides the exit.
- **Sound:** a bell (beacon or timer); PA hiss.
- **Threats:** low; a Copy in the back row (ours).
- **Connects:** a chute into a cabinet; a cabinet-hidden hallway out.

### 3.11 Playroom (K2 B4)
- **Kane:**
  - A raised platform and a wall switch. Lights on makes a nearby speaker play music loudly; off stops
    it; the entity flips the switch.
  - It sits near the skyway, next to the speaker room [KW Playroom_Area].
- **Size (est):** 7.2×9.6 m; a 4.8×4.8 m platform at +0.6 m with 3 steps.
- **Model:** foam mats, low shelves, a small table and chairs, toy bins (contents ours, not confirmed), a
  wall speaker, the switch.
- **Light:** L0 by default; the switch brings harsh light and the music.
- **Mechanic:** a trade-off between seeing and being heard, which the threat can also use.
- **Connects:** a door to §3.12.

### 3.12 Old living room, recording studio and speaker room (K3–4 B3)
- **Kane:**
  - §1.3 rows 6–8 [KW Foreign_Music_Area][KW Speaker_Room][KW Recording_Studio][KW Old_Living_Room][KW
    Old_Attic][W-WS].
  - The Creaky Residence (ceilingless, creaky floor, bathroom) is the way in [KW Creaky_Residence].
- **Size (est):**
  - Speaker room 9.6×12 m, ceiling 3.0 m.
  - Studio 7.2×8.4 m: a +0.9 m platform reached by a 1:8 ramp, and a 0.75 m crawl tunnel 4.8 m long.
  - Living room 6×7.2 m, ceiling 2.6 m.
- **Materials:** oak floors, white walls, mixed square and rectangular tiles; floral wallpaper in the
  living room.
- **Light:** speaker room L2 troffers; studio lit by equipment glow plus one lamp; living room by a
  single table lamp (ours).
- **Model:**
  - PA stacks, cable snakes, a mirror, an animated ceiling fan.
  - A radio rack with a mini tower; a mic stand.
  - A wardrobe that can be toppled; a grandfather clock on its side; armchairs, a sofa; the
    picture-frame tunnel.
- **Sound:** a diegetic song as the beacon (our own track); radio static and chatter; a phone heard from
  another room [KW]; creaking boards.
- **Threats:** a Copy chase from the studio, through the crawl, into the living room. The barricade
  (push a chair, topple the wardrobe) is an active escape [KW].
- **Connects:** an opening behind a bathroom; stairs up to a concrete maintenance hall with a big fan [KW
  Maintenance_Area]; closets into §3.9.

### 3.13 Tiled pool (K4 B3)
- **Kane:** a green-glowing hall; tile on every surface; murky water; a ledge, a ladder, then a gap jump
  into the yellow rooms [KW Tiled_Pool_Area][KW FF2 Transcript]. The film has pool rooms too [TH-Film].
- **Size (est):**
  - Hall 9.6×19.2 m, ceiling 3.6 m.
  - Basin 6×14.4 m, 1.2–2.4 m deep, with a 1.2 m deck.
  - End ledge +1.2 m, a 2.4 m ladder, a 1.2–1.5 m jump gap over black.
- **Materials:** glossy white 15 cm tile, grey grout, stainless rails, green-brown water.
- **Light:** L2. 4–6 recessed squares (2 of them dead), animated caustics, green spill from the hall
  (ours).
- **Sound:** lapping, drips, a long reverb (~2–3 s, ours), pump hum.
- **Threats:** a chase set piece across the deck, the ledge, the ladder and the jump. Water slows the
  player (ours).
- **Connects:** a one-way hole from §3.7; the gap jump lands in yellow.
- **Pipeline:** a water shader, with runtime specular on top of the baked diffuse.

### 3.14 Cottage-forest room and risers room (K2–3 B4)
- **Kane:**
  - Cottage-forest: no lights, forest wallpaper, a wooden floor, an axe, three wheelbarrows (one
    stretched vertically), a life-size Normandy cottage facade, breathing [KW Cottage-Forest_Area].
  - Risers room: a large room with railings and a recessed shelf [W-WS], or risers and rubble [R]
    (unresolved).
- **Size (est):** forest room 6×8.4 m. Risers room 12×14.4 m: 4 tiers of 0.45 × 1.2 m, a top rail, a
  3 m rubble mound, a 2.4 m niche.
- **Materials:** our own CC0 tree-photo wallpaper, our own 4.8×2.75 m cottage mural, a plank floor.
- **Light:** L0, with spill from one doorway.
- **Model:** an axe; 3 wheelbarrows, one scaled ×2 in height; rubble.
- **Sound:** breathing from a smeared source; a music box [GIMM].
- **Threats:** the unseen breather, ideally never revealed; or the Tall One crouched behind the rubble.
- **Connects:** a doorway from yellow; on to an outpost door that trips the alarm [KW Peter_Tench].

### 3.15 Warped dead-end room (K3 B3)
- **Kane:**
  - Almost a copy of 14D, with one accessible pit. One wall's texture is stretched horizontally.
  - A low opening into a smaller, taller room.
  - Tables, plastic chairs, a soccer ball and a couch fused into walls and carpet; a carpet hill with a
    monobloc chair on top; a tiled wall section.
  - A screech `@3:58` [KW Static_Dead_End_(room)]; the floor dips and bulges [R].
- **Size (est):** 14.4×18 m; ceiling uneven from 2.75 to 4.5 m; the hill 3.6 m wide × 1.2 m high.
- **Materials:** Level 0, with the wallpaper UVs stretched 3–4× on one wall; one wall half paper, half
  tile.
- **Light:** the fixture grid with gaps; fixtures tilt with the warped ceiling.
- **Model:** furniture fused by boolean intersection; the chair on the hill; a vent hole.
- **Sound:** a detuned hum and one screech.
- **Threats:** none on screen. This is the peak of wrongness; the screech can start the next chase.
- **Connects:** the pit room's far door; a dead end with an optional hidden squeeze.

### 3.16 Furniture-store maze (K5 B3)
- **Kane:**
  - §1.6 [BRM][KW Kelowna_Branch].
  - The film's store: grey and blue upstairs, a beige basement [WMAG], floating furniture and sale
    signs [DEZEEN], a multi-storey copy [MUSE].
- **Size (est):** a 28.8×38.4 m floor (2×2 chunks), ceiling 3.6 m, 0.45 m columns on a 7.2 m grid, aisles
  2.4–3.6 m.
- **Materials:** blue and white walls, a VCT checker with carpet islands, 1×2 ft tiles (shared with our
  prologue store basement [KW Kelowna_Branch]).
- **Light:** L0/L1. About 1 in 8 fixtures on (ours), the TV's glow, flashlights.
- **Model:**
  - Sale signs on wires with our own slogan and store name.
  - Recliners, sofas, lawn furniture, ladders, boxes.
  - Mannequins fused into the floor; our own mascot display; a CRT TV on a cart.
- **Sound:** the TV's static and piano (the beacon), banging that grows, heavy thuds.
- **Threats:** a big original entity too large for gaps (DESIGN.md logic [R]); mannequins as Copies
  (ours).
- **Connects:** player-driven: read the sign pattern, then cut a drywall panel.
- **IP:** no Cap'n Clark or pirate likeness.

### 3.17 Expedition outpost and camp (K4 B4)
- **Kane:**
  - Threshold Outpost: control panels, two desks at observation windows, a blast door with a shutter,
    a keycard door. Lights dim when the barrier closes; motion sensors turn the lights red with an alarm
    [KW Threshold_Outpost][R].
  - KLWNA Outpost: folding tables and supplies in an open circular area [KW KLWNA_Outpost][BRM]; Naren
    tries the radio [KW].
  - Gear: the red tether, spool, suitcase, hazmat suits [R].
- **Size (est):** a 12 m circle or a 7.2×9.6 m room; booth 4.8×7.2 m.
- **Light:** 2 warm halogen work lights on tripods, CRT glow; a red alarm state.
- **Model:**
  - A radio, logbook, tripods and cameras, rope spool, suitcase, battery packs.
  - Cots, a first-aid box, a hanging hazmat suit, a map board.
- **Sound:** radio static (beacon), generator hum (ours), motion-camera beeps.
- **Threats:** a safe checkpoint; an alarm beat when a motion sensor trips.
- **Connects:** on the red rope, several per tape (ours).

### 3.18 Extras worth adding
| Extra | Source | K | B | Use (ours) | Keys |
|---|---|---|---|---|---|
| Red-city skywalk: a 30 m glazed bridge over a low-poly city with emissive "picture" windows and red fog | FF3 | 4 | 3 | Reserve with the FF3 chain; the city can be the vista in the offices' window | [W-WS][TH-18-22] |
| Christmas room: lights out, the tree as the only light, a music box, fused bodies | Film | 4 | 3 | Optional dark side room with a music-box beacon | [KW Christmas_Area] |
| CCTV room → fake-wall crawlspace → throne room | Film | 4 | 4 | Optional side chain; the crawlspace rewards discovery | [KW CCTV-Monitored_Room][KW Throne_Room] |
| Sideways laundry room reached by a 24.5° slide | Film | 4 | 3 | A `drop` connector as a set piece | [KW Piled_Laundry_Area][WRAP-PD] |
| Vertigo atrium with a pit and stairs to a ceiling door | Film | 4 | 2 | Reserve: needs real vertical traversal | [KW The_Vertigo_Room][GALERIE] |
| Car crashed into a wall | FF2 | 3 | 4 | The household's approach, as in FF2 | [KW][TH-11-17] |
| Red neighbourhood | Pitfalls | 4 | 2 | Seen through the office window or a gap; not walked in Tape 1 | [KW The_Red_Neighborhood] |

### 3.19 Support spaces the pacing plan needs
All ours unless tagged.
- **Rest pocket.**
  - A 2.4–4.8 m room behind a 0.45 m gap the Tall One cannot pass, with a steady sound (TV, radio,
    fridge) that means "safe" [S8].
  - It recharges the lamp and is a mark.
  - The template is FF3's nook (desk lamp, wall lamp, microwave, couch, reached by a crawl tunnel [KW
    FF3 Transcript]).
- **Long halls with half-height walls.**
  - "Some areas have half-height walls topped with wooden trim" [R §2.1].
  - 1.1–1.2 m high (est) with a wood cap; Classic chevron paper with a wooden baseboard [R §2.4].
  - They give see-over sightlines for glimpses at ≥ 25 m (§4.5.3).
- **Breaker set piece (once).** Trace a ceiling conduit to a breaker; rows of lights clunk on.
  - Throwing it is the set piece; there is no fetching of parts. Outlast was criticised for "flip three
    switches to turn on the power" [S18].
  - It fits the dark pillar array before the pit room, a revisit of §3.1 in a changed state (G3 in
    §4.5.6).
- **Anomaly loop (optional, one district at most).**
  - P.T./Exit 8 rules [S24][S27]: go on, or turn back when something has changed.
  - The FF2 household is a natural set for it.
- **Forward camp.** A second, smaller §3.17 on the re-tied rope.

---

## 4. Long-form structure, pacing chart and escalation rules

Sub-section numbers follow the pacing pass, so §4.*n* here is its §*n*.

### 4.0 Bottom line
- **Target length** (inf):
  - ≈95 min on the critical path for a median first-time player, plus 10–25 min of optional side
    rooms. The acceptable range is 70–120 min.
  - Today it is ≈10 min, and the critical path is ≈230 m: route legs A/B/C/D = 46.8 / 69.6 / 70.8 /
    40.8 m (`route` in `public/levels/level0/layout.json`, from `tools/level/place_features.py`).
  - The bot finishes in under 3 min, so humans take ≈3.5× as long. That makes the **bot target 25–35
    min** and the **critical path ≈1.8–2.5 km**.
- **Length comes from new places and beats, not longer walks in one maze.**
  - Escape the Backrooms had "no real form of direction" [S35c].
  - "Whenever players repeatedly die or spend too long struggling with navigation, frustration replaces
    fear" [S41].
- **Structure: a one-way chain of ≈12 small pocket hubs in 4 acts.**
  - Each has one main obstacle, a landmark, a sound beacon and 1–2 optional side rooms. This is Amnesia
    TDD's model: "one overall obstacle" per section, and you never need to return [S13].
  - Hubs, because Amnesia's hub maps raised anxiety while SOMA's streamlined maps caused "a
    considerable drop in scariness" [S11].
- **Threat: one Tall One plus mimicry, run by a menace-gauge director.**
  - It combines L4D's build-up / sustain-peak / peak-fade / relax cycle [S1] with Alien: Isolation's
    visible and offstage modes, whose behaviours unlock over the game and never because the player died
    [S2].
  - Budget about 3 min of clear on-screen time outside chases (inf).
  - Every appearance adds one new thing: "The death of horror is repetition" [S5].

**Content budget**

| Item | Now | Target |
|---|---|---|
| Distinct spaces | ~6 (inf) | 45–60 (§2.6) |
| Major set pieces | 4 | 12 |
| Hard scares (stinger plus shock) | ~3 | 7–8 |
| Chases | 1 | 3 scripted + ≤ 2 from the director |
| Sightings | 1 | 6 |
| Mimicry events | 2 | 7 + 1 real voice (≤ 8 fakes in all) |
| Documents | 2 | 23–28 |
| Found tapes | 0 | 6 (2 playable) |
| Wall maps | 0 | 3–4 |
| Rest rooms | 1 | 4 |
| Rewind marks (checkpoints) | 4 | 16–20 |

### 4.1 Benchmarks
| Game | Length / size | Structure | Threat, saving, rest | Lesson for us |
|---|---|---|---|---|
| Amnesia: The Dark Descent | 21 notes plus diary pages [ext S14] | Hub sections, "one overall obstacle" each, no backtracking [S13] | Slow monsters, hiding; sanity recovers on progress [S13] | The study section's jumpscares were cut to "a couple" and players got "much more scared" [S11]. Late encounters "not supported by any other aspects" went flat [S11]. Respawning with the monster gone "stops being scary" [S13]. |
| Amnesia: The Bunker | "around 4-6 hours" [S7] | Hub around a central safe room (save, store, refuel); most of the map open; required tasks in any order [S7] | One stalker that "prefers darkness over light and can hear the player" and needs "uncertainty, variation, or escalation" [S7]; "very rare that it pops up in the same place" [S8]; hunts when the fuel runs out [S10] | One systemic monster plus a light economy carries 4–6 h. A Shepard tone plays while the generator runs and stops when it dies: sound as a safety meter [S8]. Scares are tied to player actions, not floor triggers [S8]. |
| Alien: Isolation | 12–18 h [S2] | Station areas, revisited | Director + menace gauge; 100+ node behaviour tree, locked at the start, unlocked by conditions (never by deaths), with forced unlocks at campaign points; only two teleports, both in cutscenes [S2]; manual save terminals, "Saving became tense" [S3] | Too long: "could have been twice the game if it were half the length" [S5]. First real look at the alien ≈30 min in [ext S6]. |
| Outlast | "a short campaign"; the vertical slice ran 40 min [S17] | Linear chain of areas | Several pursuers; night vision drains batteries [S19] | Testers "weren't scared early enough", so Act 1 material moved to an Act 3 revisit [S17]. Critics: "flip three switches to turn on the power", "same water pump for the fourth time", battery scavenging [S18]. |
| Resident Evil 7 | — | Estate hubs, then linear | Safe rooms enemies "cannot enter"; tape-recorder saves; a recurring Jack [S20] | **VHS tapes are short sections played "as the character filming"**, giving story and sometimes puzzle answers [S20]. The Happy Birthday tape previews a room the hero is later trapped in [ext S21]. Late boss fights "interrupted the suspense" [S20]. |
| Silent Hill 2 | — | Town, then a chain of buildings | Radio static near creatures (it doesn't "pinpoint" them [S23]); James marks his maps; Pyramid Head at the apartments, the hospital and the end [S22] | Few, meaningful stalker appearances; a map the hero annotates himself. |
| P.T. | Built to take "at least a week", solved in hours [S24]; a 13-min clear [ext S25] | One L-shaped corridor that changes every loop; only walk and **zoom** [S24] | Being caught restarts the loop | Variation inside repetition is the content; it "never gets a chance to outstay its welcome" [S26]. |
| The Exit 8 | 15–30 min for a good run [S27] | Corridor loop: turn back if there is an anomaly; 8 correct calls in a row; a mistake resets [S27] | Some anomalies chase | Inspired by liminal spaces such as the Backrooms [S27]; monotony works when players **hunt for differences**. |
| Visage | — | Semi-open house plus chapters [S28] | Sanity drains in the dark; bulbs repair lights [S28] | Switches and bulbs are good small objectives. Critics disliked the "repetition of the same places" and the lack of instructions [S28]. |
| Iron Lung | ≈1 h [S29] | One room; steer by map to marked points and photograph them [S29] | One climax at the last point | A one-hour, single-action chain with one big peak. |
| Firewatch | — | Areas open as the story moves; plot points on given days [S30] | No monster | The map is an object the hero writes on. Optional exploration was cut because out-of-order play broke dialogue [S30]. |
| Gone Home | House "no more than 100 metres across" [S31b] | Found objects unlock parts of the house; lights you switched on show where you have been [S31] | None; early tension from "the semantics of horror" [S31b] | The story is "like a puzzle that you're putting back together" [S31b]. |
| Still Wakes the Deep | First real encounter ≈1 h in [ext S32] | Linear | Chases | The slow opening was praised; later a "repetitive slog" whose tricks "don't fundamentally change" [ext S32]. |
| The Backrooms 1998 | "only an hour or two long" [S33b] | Maze plus item hunt | One enemy that hears you, including through your microphone; limited saves at a VHS in a safe room; spray paint to mark paths [S33] | "Frequent and excessively loud jumpscares" with "little build-up" [S33b]. |
| Inside / Escape / Enter the Backrooms | 5 huge + 2 secret levels [S34]; 30+ levels, ≈9 h main story [S35][ext S35b]; 34 + 20 secret levels [ext S36] | Level chains | Many entities; respawns | Variety "kept things fresh", but there was "no real form of direction" [S35c]. |
| POOLS | 6 chapters of 10–30 min, ≈1–2 h [ext S37] | Chapters | No monsters | Chapter breaks "ruin the flow" [ext S37]. |
| Kane | FF3 ≈45 min [W-WS]; the film 110 min [W-Film] | — | — | "Very slow and kind of hypnotic", "little puzzles", "long takes where nothing's happening"; the audience is "waiting expectantly, nervously" [S38]. The film has "well-orchestrated jumps", but not many [ext S39]. |

### 4.2 Lessons by question

#### 4.2.1 Overall structure
- **Linear chain.** Easiest to pace (Outlast, later RE7), but less frightening than hubs [S11].
- **Hub and spoke.** Choice creates anxiety [S11][S7], but it needs a safe centre and tasks that cannot
  turn into padding; Alien's fetch quests and backtracking "sap the tension" [S5].
- **Open maze.** Authentic to the Backrooms, but risks navigation frustration [S41]. Slender reuses set
  pieces so players get lost [S45]; use that only in short doses.
- **Recommendation: a string of pockets.**
  - Linear at large scale for pacing control, small hubs inside for agency. Frictional: players should be
    able to "skip certain areas" [S12].
  - One-way joins between pockets via Kane connectors (§2.1).
  - This matches the film's sets, which unfold "in a linear sequence" [MPA-PD].

#### 4.2.2 Objectives that suit the Backrooms
One verb per district; never the same verb in two districts in a row.

| Verb | Precedent | Use here |
|---|---|---|
| Follow a line | Kane's red guide rope [R]; Firewatch ropes open new areas [S30] | The red rope as the spine of the tape, with states (§4.5.5) |
| Follow a sound | SH radio gives closeness, not position [S23]; the Bunker's tone gives state [S8]; Threshold ringing gives distance [R]; a phone ringing unanswered [W-WS] | A camp TV left playing; a kitchen TV; the radio; the exit ringing in Act 4 |
| Restore power | The Bunker's generator [S10]; Outlast's switch fatigue [S18] | **Once**; throwing the breaker is the set piece |
| Light switches and bulbs | Visage [S28]; a Still Life flips switches [KW Playroom_Area] | Small goals inside dark districts |
| Read wall maps | 14C's hand-drawn map [KW Reunion]; SH2 [S22]; Firewatch [S30] | 3–4 maps, read with the camcorder zoom (P.T. also has only walk and zoom [S24]) |
| Find a lost teammate | Kane's rule "never go alone" [R] | The spine of Acts 3–4; mimicry plays on it |
| Collect tapes | RE7 [S20]; Visage's VHS chapter [S28]; Backrooms 1998 [S33] | The reward for side rooms |
| Spot the anomaly in a loop | P.T. [S24]; The Exit 8 [S27] | One district at most |

- At most **one "collect N" goal**, with N ≤ 2 [S18].
- Objectives should **expose** the player to danger; the Amnesia analysis regrets keeping puzzles and
  horror apart [S13].

#### 4.2.3 Notes, tapes and how the mystery unfolds
- **Density.** Amnesia TDD has 21 notes plus diary pages [ext S14]. For ≈95 min, plan **23–28
  documents**, about one per 4 min (inf). Write them by `docs/WRITING.md`.
- **Hold back.**
  - "Information is not your friend with horror" (Levine) [S44].
  - Kane "doesn't tell you a lot" [S38] and chooses carefully which mysteries matter [ext S49].
  - Tim Cain: "if you tell everything, players will want nothing" [ext S49].
- **Three layers of mystery** (inf):
  1. What happened to the expedition: fully solvable by the end.
  2. The Tall One's rules: taught in the world, **2–10 min before each rule is first tested**.
  3. What the place is: never explained.
- **Reveals.** Something new every 8–12 min, and one big turn at 65–70 % of the tape. Give each critical
  fact three ways: note, tape, environment (inf).
- **Tapes.**
  - Two are **playable flashbacks** in an already-built space in another state (lit, earlier, with the
    previous team). The per-fixture light field can switch fixtures, so this needs no new geometry.
  - One tape **previews a later solution**, like RE7's Happy Birthday tape [ext S21].

#### 4.2.4 Rest
- **Why rest is needed.**
  - Horror "is not enjoyable" on its own [S11].
  - In a haunted-house field study, enjoyment rose with fear only up to ≈6 on a 0–9 scale, then fell
    [S40].
- **Precedents.**
  - RE7 safe rooms that enemies "cannot enter" [S20].
  - The Bunker's central safe room and the Chapel [S7][S8].
  - In Alien, finding a save point is itself a relief [S3].
- **Plan.**
  - **4 rest rooms**, one every 15–25 min, each 2–5 min of play.
  - Each is reachable only through a gap the Tall One cannot fit through.
  - Each has a steady sound (TV, radio, fridge). **A steady sound means safe; silence means danger**
    [S8].
- **Break the safety exactly once, late.** "Identify spaces that the player considers safe, and then you
  can invade that" (FAITH's developer) [S44]. The Tall One *reaches through* the gap but cannot enter;
  `reachThrough()` already exists in `src/ai/tallone.js`.

#### 4.2.5 Variety with one monster
- **Passive encounters** [S15]:
  - glimpses "walking by a window" or "lurking at the end of an alley";
  - secondary behaviours unlock with progress;
  - "you shouldn't tease people forever";
  - pressure drops after a load.
- **Slender.** With one page found, Slender Man "always watches you from a distance"; later teleports grow
  more aggressive [S45].
- **The Coma.** The stalker's footsteps say "she is near – not where she is"; she never goes far and
  transforms as you progress [S46].
- **Outlast 2** [S16]:
  - vary what starts a chase (sudden attacks, silences, the player's own actions);
  - "Knowing that a chase sequence is coming ruins that initial shock";
  - players "follow the light" and avoid cluttered paths.
- **First contact.** "The first confrontation is almost always the scariest"; "Familiarity with enemies
  renders them less scary" [S41].

#### 4.2.6 Resources
- **Precedents.**
  - Outlast's battery adds tension, but scavenging for it tires [S18].
  - The Bunker's fuel is a clock, and refuelling happens at the hub [S7][S10].
  - Visage repairs lights with bulbs [S28].
- **Plan** (inf):
  - One consumable: the lamp battery, **5–7 min of continuous light per cell**.
  - Dark districts are ≈35 % of play. Place **8–10 cells** at sensible spots (camps, desks, lockers),
    2–3 of them in side rooms.
  - Rest rooms recharge the lamp.
  - Leave the player low before two set pieces, but always keep a visible way forward (a lit fixture, a
    glowing gap).
  - Stamina is unchanged. No timer.

#### 4.2.7 Checkpoints and failure
- **Risks.**
  - Respawning with the monster gone kills fear [S13].
  - Respawning with it present makes death loops or a sprint-to-checkpoint exploit [S3].
  - Pressure should drop after a reload [S15].
- **Rules** (inf):
  - Marks at every district entry and after every set piece, **one per 5–8 min**.
  - Never respawn inside a danger radius.
  - Unlocked behaviours survive a rewind, and captures never unlock anything [S2].
  - Tape damage builds after each rewind; Kane adds distortion at story beats [R Part 2].
  - Keep the current fallback that gets gentler after 2 captures at a beat (`gentle` in
    `src/game/chapter1.js`).

#### 4.2.8 Timing
**Reference numbers**
- L4D: relax 30–45 s, mobs every 90–180 s, for an action game [S1].
- Horror films average ≈10 jump scares [S42]; a larger sample gives ≈8 [S42b].
- Frictional: "three hours or less", around "a single (or just few) peaks of terror" [S12].

**Our cadence** (inf)

| Event | Timing |
|---|---|
| Hook | Within 3 min |
| First sign of something wrong | 5–7 min |
| First sighting | 20–25 min |
| First chase | 45–50 min |
| Major set piece | Every 8–12 min |
| Minor beat | Every 2–4 min |
| Ambient event | Every 20–120 s, by act |
| Hard scare | About one per 12 min, ≥ 5 min apart except inside one sequence |
| Rest | Every 15–25 min |
| New area | Every 6–12 min |
| New mechanic | About every 10 min in the first hour; **none in the last 15 min** |

#### 4.2.9 Fatigue
- **Common failures**
  - Running past the natural ending (Alien) [S5].
  - Repetitive middle hours (Outlast) [S18].
  - Repetition after hour 2 (Still Wakes) [ext S32].
  - The same places again (Visage) [S28].
  - Chapter cards breaking the flow (POOLS) [ext S37].
  - Jumpscare spam (Backrooms 1998) [S33b].
- **Rules**
  - End before the player masters the Tall One.
  - Put the climax within 15 min of the last new mechanic.
  - No chapter cards inside a tape; only in-world VHS glitch transitions.

### 4.3 The spine

#### 4.3.1 Two candidate spines from the research
**(a) The Kane-chain spine (area-chaining pass, ≈102 min)**

| # | Segment | Min | Content |
|---|---|---|---|
| 1 | Prologue | 5 | Store at night, its basement, a slit in the wall |
| 2 | Lobby | 15 | Pillar hall (§3.1); yellow rooms with kitchen inserts (§3.8); camp and red rope (§3.17); howl, sighting, rope cut. This is the existing chapter. |
| 3 | Arrows | 12 | Ladder, writing room (§3.2), charge, hole, Staircase Room (§3.3), gallery (§3.4), lying fire exit, chair throw, gap |
| 4 | Household | 15 | Keyhole door seen earlier, blood trail (§3.7), nest, chase, hole, pool (§3.13), ladder, jump |
| 5 | Division | 20 | Boarded opening, pillar array, dark rooms (§3.5), pit room (§3.6); a fall leads to the office detour (§3.9) and a red-street glimpse, then a rope pull; the warped dead end (§3.15) |
| 6 | Music | 20 | Creaky residence, speaker room and playroom (§3.11, §3.12), studio radio, chase, crawl, barricade, maintenance, conference window, skywalk |
| 7 | Store | 15 | Sign pattern, cut the wall, the dark store maze (§3.16) with the TV beacon, the big entity, a squeeze, the exit, NO SIGNAL |

**(b) The district template (pacing pass, ≈100 min)**

| # | Min | District (Kane reference) | Verb | Landmark / beacon | Stage, mimic | Rest |
|---|---|---|---|---|---|---|
| P | 0–3 | Furniture-store prologue ("Normality" [S12]) | Film, back into a wall, fall | Store radio | S0 | Mark |
| 1 | 3–7 | Pillar hall | Wake, learn the controls | Dead row of lights; hum | S0 | Mark |
| 2 | 7–14 | Lobby maze, widened | Find the TV sound | Phone ringing unanswered; TV through walls | S1 | — |
| 3 | 14–18 | Expedition camp, entered through a gap | Watch T1, take a battery, pick up the rope | Camp TV with the orientation tape | S1 | Rest 1 |
| 4 | 18–25 | Rope line (long halls, half walls) | Follow the rope | Rope, blue tape arrows | S1→S2 | Mark |
| 5 | 25–31 | Office strip (FF3 offices) | Rope cut → arrows and radio | Radio | S2 | Mark |
| 6 | 31–36 | Embedded kitchen (FF2) | Rest, watch T2 | Fridge hum, radio | S2 glimpse | Rest 2 |
| 7 | 36–49 | Dark rooms (14C) | Lamp; wall map 1 to the crack | Lamp beam | S3→S4; mimics 1–2; chase 1 | 2 marks |
| 8 | 49–55 | Crawlspace | Rest; play T3 (the same rooms, lit, with the previous team) | Dripping | S4 offstage | Rest 3 |
| 9 | 55–63 | Household loop (FF2; P.T./Exit 8 rules) | Go on, or turn back if something changed | Living-room TV | S4; mimic 3 | Mark every 3 loops |
| 10 | 63–70 | Breaker hub → lit pillar hall | Trace the cable, throw the breaker | Rows of lights clunk on | S5 | Mark |
| 11 | 70–85 | Stalk halls → forward camp | Follow the re-tied rope | Camp radio | S5; mimics 4–5, the real voice; chase 2 | Rest 4 |
| 12 | 85–100 | Pit rooms → great hall → fire exit | Follow the ringing, choose the real voice, run the rope | Exit ringing; EXIT sign | S6; mimics 6–7; final chase | Marks per phase |

**Documents per district in (b).** This is a usable split of the 23–28 documents: 23 notes plus 6 tapes
and 3 wall maps.

| District | Documents |
|---|---|
| 1 | Graffiti |
| 2 | 1 note; side phone room |
| 3 | 4 notes; T1, watched |
| 4 | 2 notes; side storage room (T5, optional) |
| 5 | 3 notes; side conference room with a whiteboard map |
| 6 | 2 notes; T2 |
| 7 | 2 notes; wall map 1 |
| 8 | 1 note; T3, playable |
| 9 | 2 notes; side playroom (T6, optional) |
| 10 | 2 notes; wall map 2 |
| 11 | 2 notes; T4; side sideways room (from the film) |
| 12 | 2 notes; wall map 3; side pit-bottom camera (optional) |

#### 4.3.2 Reconciled spine (ours)
This merges (a)'s order and Kane set pieces with (b)'s anchors, verbs, rests and stage caps.
- ★ marks a hard scare; SP*n* marks a major set piece.
- Zones and connector kinds are those of §5.2. Chunk counts are (est).
- Each district differs from its neighbours on six points: layout and ceiling, lighting state, sound,
  objective verb, the Tall One's main behaviour, and story content. Main lanes are ≥ 2.4 m for chases
  (pacing pass).

| # | Min | Spaces (§) | Zone / connector in | Verb | Guide | Cap | Beats | Rest / mark |
|---|---|---|---|---|---|---|---|---|
| P | 0–4 | Store showroom and stockroom basement (kit of §3.16) | Z0 store: finite, ~4–9 chunks | Film: frame shots with the zoom | Store radio | S0 | Radio warps @2; **SP1** the fall @3, backing up for a wider shot [W-FF1] | Mark |
| 1 | 4–7 | Pillar hall spawn (§3.1) | Z1 lobby: wraps, 36 chunks / `drop` | Wake; walk to the lamp | Hum; camp radio audible from spawn | S0 | Hook @6: the hum drops out for 2 s | Mark |
| 2 | 7–14 | Lobby rooms with half-kitchen inserts (§3.8) | Z1 | Follow a sound | A phone ringing unanswered that stops as you near it @11 [W-WS]; TV through the walls @13 | S1 | Distant thud @9 | — |
| 3 | 14–18 | Expedition camp (§3.17), entered through a gap | Z1 | Watch T1; read; take a battery; pick up the rope | Camp TV playing T1 | S1 | T1 teaches: stay on the rope, walk, "it hears" | **Rest 1**, mark |
| 4 | 18–29 | Long halls with half-height walls (§3.19) | Z1 | Follow the line | Red rope; blue tape arrows | S2 | Howl and flicker wave @19; a note, "walk, don't run" @22; ★ **SP2** first sighting @23 (≥ 25 m; walks off when zoomed); scratches @28; **SP3** rope cut @29 | Mark at the cut |
| 5 | 29–36 | Kitchen pocket (§3.8) | Z1 | Follow a sound | TV playing T2; fridge cycle | S2 | T2 @33–34; a silent glimpse through the pass-through @35 | **Rest 2** |
| 6 | 36–44 | Dark sector (§3.5) | Z1, dark district | Lamp; read wall map 1 | Lamp; EXIT-sign practicals | S3 | **SP4** blackout wave @37; mimics 1–2 @39–40; ★ whisper 1 m behind @41; wall map 1 marks the cracks "IT CAN'T FIT" @43; steps in a parallel corridor @44 | 2 marks |
| 7 | 44–48 | Ladder room → arrow halls → writing room (§3.2) | Z2 arrows: ~9–16 / `stairs` (ladder and hatch) | Follow the arrows | Painted arrows; the hum ducks while you read | S4 | Dead silence @46; ★ **SP5** the charge = chase 1 @47 (≤ 45 s); drop through the floor hole @48 | Mark before the room |
| 8 | 48–55 | Staircase Room (§3.3) | Z3: 1–4 / `drop` | Rest; light switch; play T3 | One lit staircase; near silence | S4, offstage | **SP6** T3, a playable flashback @51–54; a note teaches the mimicry rule | **Rest 3**, mark |
| 9 | 55–61 | White gallery and fire stair (§3.4) | Z4 gallery: ~9–16 / `stairs` | Read wall map 2 with the zoom | Hard-floor acoustics; cool light | S4 | Mimic 3 @59: your own footsteps one room behind | Mark |
| 10 | 61–63 | Lying fire exit → a new yellow sector | Z5: lobby kind, 16–36 / `door_airlock` | Flee to a gap | The EXIT sign (it lies) | S5 | ★ **SP7** a chair thrown past you @62 [W-FF1] | Mark |
| 11 | 63–70 | Crashed car (§3.18) → furnished rooms → household → nest (§3.7) | Z5 | Follow the trail; zoom the keyhole | Grandfather clock; muffled TV behind a wall | S5 | Mimic 4 @65: a name from T2, word for word, from the nest room; ★ **SP8** the nest wakes @68 → chase 2 (≤ 45 s) → floor hole | Mark |
| 12 | 70–72 | Tiled pool (§3.13) | Z6 pool: 4–9 / `drop` | Escape: deck, ledge, ladder, gap jump | Water, long reverb | S5 | Heard close, then a ≤ 30 s pursuit on the deck | Mark |
| 13 | 72–75 | Crawl → nook (§3.19 rest pocket) | Z6 / `tunnel` | Rest | Steady radio | S5, offstage | — | **Rest 4**, mark |
| 14 | 75–79 | Dark pillar array → boarded opening → pit room (§3.1 revisited, §3.19 breaker, §3.6) | Z7 Division: ~16 / `tunnel` | Throw the breaker (once); pry the boards (this teaches "cut through"); cross the walkway | Rows of lights clunk on; the rope, found re-tied @75 | S5 | A full-light reveal far off among the pillars @76 (it walks away, no stinger); the rope goes taut and slides @77; the plank gives → **SP9** a fall into the chute @79 | Mark |
| 15 | 79–85 | Chute → offices with the red window (§3.9, the 14D-22A detour) | Z8 offices: ~9–16 / `drop` | Follow the phones, then the radio | Phones ringing in turn; radio | S5 | Mimic 5 @80: it answers the radio with the radio's own line; ★ @81 the radio dies, silence, it reaches through the office's gap (the one broken safe place); T4 @81–83 ("follow the ringing"); the **real voice** on the radio @82; rope pull back up into the pit room @84 (Z7 again, from the LRU cache, §5.3.1) | Mark |
| 16 | 85–88 | Warped room (§3.15), through the pit room's far door | Z9: 1–4 / `door_airlock` | Find the vent | Detuned hum; the exit ringing, faint | S6 | **SP10** the wrongness peak; one screech @88 | Mark |
| 17 | 88–91 | Sign wall (§3.16, after EMG) | Z10 store copy: ~16–25 / `squeeze` (vent) | Count the signs → cut the panel | — | S6 | Mimic 6 @89: the teammate's voice from two directions, one repeating a T4 line (the fake) | Mark |
| 18 | 91–97 | Store copy, a dark maze (§3.16) | Z10 | Follow the TV, then the exit ringing | TV static and piano; the exit ringing (never faked) | S6 | Sighting @91 (it follows at a distance); lights die behind you, row by row; ★ **SP11** final chase phase 1 @92; ★ trip @94 (the camera lands on the floor; it looms); mimic 7 @95 (your own prologue words: the one break of its rule); phase 2 back along the red rope | Marks per phase |
| 19 | 97–100 | Fire door → NO SIGNAL → epilogue | `tapecut` | — | — | — | **SP12** the exit @97; NO SIGNAL @98; epilogue @99: the tape playing on a TV in another room (FF2's ending [W-WS]) | — |

**The 12 set pieces**
1. The fall.
2. The first sighting.
3. The rope cut.
4. The blackout and the voices.
5. The charge and the drop.
6. The playable flashback.
7. The lying exit and the chair.
8. The nest and the pool chase.
9. The pit fall, the offices, the breach and the rope pull.
10. The warped room and the sign wall.
11. The two-phase final chase.
12. The exit and the epilogue.

The pacing pass's list differed at 7–10: the anomaly loop, the breaker reveal, the broken safe room
with chase 2, and real versus fake voices.

**About 35 minor beats**, one every 2–4 min (pacing pass). Examples:
- a flicker wave; hum dropouts;
- a distant door; falling ceiling tiles;
- a chair that has moved when you look back (once only);
- footsteps in a parallel corridor; lights dying behind you;
- a TV changing channel; the rope twitching; wet carpet underfoot.

#### 4.3.3 What the reconciliation changed, and the checks it passes
**From (a)**
- **Kept:** Kane's order, FF1 → FF2 → Division 14 → EMG, with his connectors and set pieces.
- **Dropped:** the FF3 "Music" segment (§3.11, §3.12), held in reserve for Tape 2 with FF3's classroom
  (§3.10). These rank 12, 17 and 13 on K+B, and the studio sequence is B3.
- **Kept from FF3:** the offices and red window (rank 11), placed in the Pitfalls detour, which turns
  office-like [KW Room_14D-22A]. Also FF3's crawl-in nook, as Rest 4.

**Kept from (b)**
- The act boundaries (§4.4) and stage caps.
- The anchors: first sighting @23, rope cut @29, blackout @37, chase 1 @47, real voice @82, final chase
  @92, exit @97.
- 4 rests, the rope states, the beacons, tapes T1–T4, and the ★ spacing.

**Moved**

| Item | (b) | Reconciled |
|---|---|---|
| Chase 1 | Dark rooms | Writing-room charge, same minute |
| Chase 2 | Forward camp @76 | The nest @68 |
| Safe-place breach | @76 | The offices @81 |
| Breaker reveal | @67–68 | Pillar array @75–76 |
| Anomaly loop | 55–63 | Optional (§3.19) |
| Crawlspace rest | Rest 3 | Becomes the Staircase Room (Rest 3) and FF3's nook (Rest 4) |
| Great-hall finale | Pit rooms → great hall | Becomes the store copy |

**Checks against §4.2 and §4.5**
- **Verbs:** no verb in two adjacent districts; no "collect N" goal.
- **Hard scares:** ★ at 23, 41, 47, 62, 68, 81, 92 and 94. That is 8, all ≥ 5 min apart except 92/94
  inside one sequence.
- **Sightings:** 6, at 23, 35, 62, 68, 76 and 91.
- **Mimicry:** 7 fakes plus 1 real voice.
- **Chases:** 3 scripted (47, 68, 92–97), plus ≤ 2 from the director (dark sector, offices).
- **Rests:** start at 14, 31, 48 and 72, so 17–24 min apart.
- **Mechanics:** the last new mechanic is the real-versus-fake voice @82, and the climax comes @92.
  "Cut through" is taught @75–79 before the sign wall needs it @89 (G5).
- **Size:** 11 zones, ≈150 chunks plus connectors and side rooms, ≈180–200 chunks in all (§5.9).

### 4.4 Tension chart
0–10 per minute for a median first play, from the pacing pass for template (b). The director may shift
beats by ±3 min.

| Min | +0 | +1 | +2 | +3 | +4 | +5 | +6 | +7 | +8 | +9 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 1 | 1 | 2 | 3 | 2 | 2 | 3 | 2 | 2 | 3 |
| 10 | 3 | 3 | 3 | 3 | 2 | 1 | 1 | 2 | 3 | 5 |
| 20 | 4 | 4 | 5 | **7** | 5 | 4 | 4 | 4 | 5 | 6 |
| 30 | 5 | 4 | 3 | 2 | 2 | 4 | 4 | 6 | 6 | 7 |
| 40 | 7 | **8** | 6 | 6 | 7 | 6 | 7 | **9** | 9 | 6 |
| 50 | 4 | 3 | 3 | 4 | 3 | 3 | 4 | 4 | 5 | 6 |
| 60 | 5 | 7 | 5 | 4 | 5 | 5 | 6 | 7 | **8** | 6 |
| 70 | 6 | 7 | 7 | 6 | 7 | 6 | **9** | 9 | 5 | 3 |
| 80 | 3 | 3 | 5 | 4 | 4 | 5 | 5 | 6 | 7 | 6 |
| 90 | 7 | 8 | **9** | 9 | **10** | 9 | 9 | 6 | 3 | 2 |

**Acts** (boundaries derived here from the averages):

| Act | Minutes | Average tension |
|---|---|---|
| Act 1 | 0–24 | ≈2.9 |
| Act 2 | 25–54 | ≈5.1 |
| Act 3 | 55–84 | ≈5.5 |
| Act 4 | 85–99 | ≈6.7 |

The floor rises with rests between peaks, which is the shape Schell's interest curve calls for: a hook,
rising peaks with rests, a finale [S43].

**Where the reconciled spine (§4.3.2) departs from the chart.** Everything else stays within ±3 min.

| Minutes | Chart (template b) | Reconciled spine (est) |
|---|---|---|
| 61–62 | 7, 5 (a silent sighting in the loop) | ≈6, 8 (the chair throw ★ @62) |
| 68–71 | 8, 6, 6, 7 (breaker reveal ★, re-tied rope) | ≈9, 9, 7, 6 (nest ★, chase 2, the pool) |
| 72–75 | 7, 6, 7, 6 (rope taut, forward camp) | ≈3, 2, 2, 3 (the nook rest) |
| 76–77 | 9, 9 (★ breach, chase 2) | ≈6, 6 (breaker reveal, the rope goes taut) |
| 81 | 3 | ≈9 (★ the breach) |

Re-derive the per-minute values once `DESIGN_V2.md`'s timeline is final, and log them from the director
(§4.6).

### 4.5 Escalation rules for the Tall One and its mimicry

#### 4.5.1 Director
**Menace gauge M (0–1)** (inf, shaped on [S1][S2]):

| Situation | Change to M |
|---|---|
| On screen within 10 m | +0.5/s |
| On screen at 10–25 m | +0.25/s |
| Unseen, within 12 m by path | +0.15/s |
| Footsteps audible | +0.1/s |
| Otherwise | −0.04/s |

**The cycle**
- No decay while it is engaging the player [S1].
- **Sustain:** once M ≥ 0.8, hold for 3–5 s [S1].
- **Peak fade:** wait for a natural break: line of sight broken for ≥ 2 s, or the player in a gap or a
  lit safe spot [S1].
- **Offstage:** it then stays offstage until the relax time has passed or the player has moved 60 m
  along the critical path. This mirrors L4D's "travelled far enough" [S1] and Alien's retreat to the
  vents [S2].

**Per-act settings** (inf):

| Setting | Act 1 | Act 2 | Act 3 | Act 4 |
|---|---|---|---|---|
| Highest stage allowed | S2 | S4 | S5 | S6 |
| Relax after a peak | 240–360 s | 150–240 s | 90–180 s | 60–120 s |
| Ambient event interval | 60–120 s | 45–90 s | 30–75 s | 20–60 s |
| Minimum sighting distance | 25 m | 12 m | 6 m | any |
| Lost-player assist after | 150 s | 180 s | 180 s | 120 s |
| Longest chase | — | 45 s | 45 s | 150 s in 2 phases |

**Beats are opportunities, not floor triggers.** This is the answer to "stiff scripting".
- Each authored beat has conditions (is the player looking, in the dark, lamp state, distance, time
  since the last beat) and an earliest and latest time.
- The director fires a beat at the best moment, and **forces it at the latest time**, as Alien forces
  unlocks at campaign points [S2].
- Trigger mix: ≈40 % location, ≈30 % player action (open a door, pick up a tape, throw the breaker) [S8],
  ≈30 % systemic.
- The same kind of start never comes twice in a row [S16].
- **After a capture:** M = 0; the Tall One stays offstage ≥ 90 s and comes back a little gentler [S15];
  unlocks stay [S2].

#### 4.5.2 Behaviour ladder
Stages are forced at act boundaries. Extra unlocks come from how the player plays, never from captures
[S2].

| Stage | Name | What it does |
|---|---|---|
| S0 | Absent | Traces only: scratches, displaced tiles, mould, far thumps |
| S1 | Distant | Muffled howls 30–60 m away; dips in the hum |
| S2 | Watcher | Passive glimpses at ≥ 25 m [S15][S45]; withdraws when filmed or zoomed (the current `walkoff` state in `src/ai/tallone.js`) |
| S3 | Voice | Generic mimicry; a close whisper; footsteps in parallel corridors |
| S4 | Hunter | Investigates running and doors within 25 m; searches likely spots in a deliberately imperfect order [S2]; chases on sight. Never enters gaps; loses you after > 5 s without line of sight and > 12 m by path (the existing values) |
| S5 | Stalker | Waits ahead of where the player is going [S2]; peeks for ≤ 2 s; **turns off lights and TVs near the player**, as Kane's Still Life flips switches [KW Playroom_Area]; reaches through gaps; specific mimicry; tugs the rope |
| S6 | Pursuer | Short relax windows; may be met ahead of you, but never teleports in view (Alien teleports twice in 12–18 h [S2]) |

**Unlocks from how the player plays** (examples, inf)

| If the player… | Then |
|---|---|
| Has used ≥ 3 gaps | It waits beside a gap, then leaves noisily |
| Sprints a lot | Sightings where it stops and turns its head, so its hearing is visible |
| Keeps the lamp on | Silhouettes at the edge of the beam |
| Keeps the lamp off | Breathing close by in the dark |
| Reads everything | Extra "it was here" traces |

#### 4.5.3 How much to show
- **E1.** No clear sighting before ≈20 min (Alien holds back ≈30 min [ext S6]; Frictional argues for a
  long build-up [S12]). Show **signs** by 6 min, because Outlast's testers "weren't scared early enough"
  [S17].
- **E2.** Clear-view budget (inf): Act 1 ≤ 5 s, Act 2 ≤ 30 s, Act 3 ≤ 60 s, Act 4 ≤ 90 s. "The alien
  didn't need to be on the screen the entire time" [S4].
- **E3.** Every appearance changes at least one of:
  - the distance band;
  - how it is lit (lamp, fixture, silhouette, zoom);
  - what it is doing (standing, crossing, peeking, reaching, following);
  - which sense reports it (seen, heard, **felt** through the rope);
  - the kind of place (hall, kitchen, safe room).
- **E4.** No close, well-lit view of the "head" until the finale, and even then the tape breaks up over it
  ("keep it vague" [S11]; SH2's hidden faces [S22]).
- **E5.** Chases last ≤ 45 s, each in new geometry. A lit escape must be visible within 10–15 s, and each
  chase has one beat inside it: a trip, silence, a collapsing path [S16].
- **E6.** Never repeat a scare type in consecutive major beats [S16].
- **E7.** Never break the escape rule: it can never pass a gap. Only the comfort of a safe place is
  broken, and only once.

#### 4.5.4 Mimicry
Kane's Lifeform mimics voices to lure people into dead ends, sometimes reversed [R].

**The rule** (inf): **it can only repeat sounds it has heard, word for word, sometimes reversed.**
- A note teaches the rule around minute 50, after T2 has shown the team hearing "hello?".
- **Fakes** use the identical recording every time and have no device crackle.
- **Real voices** come through a radio or TV, say new words and react to the player.
- Following a fake leads to a dead end with a near encounter or a lost battery.
- Ignoring the real voice costs optional content (the teammate's tape). The doubt runs both ways: the
  fear of ignoring a real cry for help [ext S51].
- **Limits:** at most one event per 90 s outside a sequence, and **8 fakes in all**.

| Stage | Min (b) | Min (§4.3.2) | Event | Distance |
|---|---|---|---|---|
| 0 | 0–38 | 0–38 | None. Only real devices play, which teaches that devices are real | — |
| 1 | 39 | 39 | A generic "hello?" from a side room | 15–25 m |
| 2 | 40–41 | 40–41 | "help", then a whisper behind you | 1 m |
| 3 | 59 | 59 | Your own footsteps, a step late, one room behind | Close |
| 4 | 72 | 65 | A name, word for word from T2 | Ahead |
| 5 | 75–76 | 80–81 | It answers the radio with the radio's own line; then the radio dies | In the dark |
| Real | 82 | 82 | The lost teammate on the radio | Device |
| 6 | 88 | 89 | The teammate's voice from two directions; the fake repeats a T4 line | Two sources |
| 7 | 95 | 95 | Your own prologue words: the one break of its rule, at the climax | Ahead, where you must go |

#### 4.5.5 The rope and the beacons as escalation tracks
**The rope** (the user liked it): it is the visible thread of the whole tape.

| State | (b) | §4.3.2 |
|---|---|---|
| Guide | @18 | @18 |
| Cut | @29 | @29 |
| Found re-tied | @70 | @75 |
| Pulled taut | @74 | @77 |
| Rope pull up the chute (Pitfalls' rescue [KW Pitfalls Transcript]) | — | @84 |
| The final run back along it | @95 | @95 |

**The beacons**
- Reliable in Acts 1–2.
- From Act 3 they can **die near the Tall One**, so silence becomes the warning, as with the Bunker's
  tone [S8].
- One deceptive duplicate (mimic 5).
- The exit ringing in Act 4 is never faked.

#### 4.5.6 Guard rails
- **G1. Lost-player assist.** No progress for the act's assist time → the beacon gets +6 dB, lights
  flicker along the path, the Tall One is held back [S41].
- **G2. Verbs.** No objective verb in two districts in a row; at most one "collect N" goal [S18][S5].
- **G3. Revisits.** Go back only through spaces that have **changed**. Outlast moved Act 1 material into
  an Act 3 revisit [S17]; P.T. changes its corridor every loop [S24].
- **G4. Transitions.** No chapter cards [ext S37].
- **G5. Endings.** No new mechanics in the last 15 min; end before the player masters it [S5].
- **G6. Captures.** On average ≤ 1 per set piece. After 2 at one beat, go gentle (already in the code).
- **G7. Scare spacing.** Hard scares ≥ 5 min apart except inside one sequence [S42][S11]. Backrooms
  1998's spam is the counter-example [S33b].
- **G8. Fairness.** Tell the player every rule before it is tested, and tie scares to the player's own
  actions where possible [S8].

### 4.6 How to check the pacing
- **Bot timeline.** Extend `tools/test/playthrough.mjs` to log the time of every beat, and check:
  - a 25–35 min critical path;
  - hard scares ≥ 5 min apart;
  - each beat within ±3 min of the plan;
  - clear-view seconds per act within the E2 budget.
- **Tension log.** The director logs M and a tension estimate every minute, to compare with §4.4.
- **Playtests** with ≥ 5 fresh players.
  - Ask them to draw their own interest curve [S43].
  - Record time lost (> 3 min without progress), captures per set piece, and the answer to "when did it
    stop being scary?" [S5].

### 4.7 Not verified
- Whether the Bunker's monster grows more aggressive after each objective. Only fan speculation was
  found; the developer confirmed only a cut bait mechanic meant to grow likelier later in the game [S9].
- How many times Pyramid Head appears in all.
- Length figures for Amnesia: The Dark Descent, RE7, SH2, Visage and SOMA.
- All timings marked (inf) are proposals. Every Kane fact used here is tagged in §1 or [R].

---

## 5. Technical architecture and budgets for 10× content

Sub-section numbers follow the scaling pass, so §5.*n* here is its §*n*. Everything marked (meas) was
measured at `e2e8734`. The scripts and raw outputs are under
`/tmp/claude-0/s/966232576945/scratchpad/research_expansion/scaling/`:

| Path | What it holds |
|---|---|
| `bench/` | Cycles benchmarks from a scratch copy of `build_level0.py` |
| `lmenc*.py` | Lightmap encoding tests |
| `leakcheck.mjs` | Light-leak measurement |
| `lfbench.mjs` | Light-field build timing |
| `measure.py` | Memory and size accounting |
| `sbxtest/` | Sandbox tests |

That folder is scratch space and may be cleared. External claims come from pages fetched directly (§7,
T1–T13). docs.blender.org and registry.khronos.org refused the fetcher (403).

### 5.0 Decisions
1. **Build the tape as a graph of zones, not one bigger map.**
   - 10–14 zones of 4–36 chunks each. Chunks stay 19.2 m, so a zone is ≤ 115.2 m across.
   - Each zone has its own coordinate frame, generator kind, surface textures, sound set,
     collision/nav rasters, lights and lightmaps. Lobby kinds keep the wrap-around.
   - Zones are joined by connector pieces (§5.2.3). The next zone is made ready while the player is in
     the current one, the player is moved into the new zone's coordinates, and the old zone is freed.
2. **GPU memory stays bounded at ≈200–280 MiB peak**, whatever the tape's length.
   - Today one zone already uses ≈240 MiB, because all 36 lightmaps (144 MiB) load and are never freed.
3. **Change the lightmap encoding.** Replace `sqrt(L/6)` with a log curve (A0 = 0.02), and fill the empty
   atlas space before lossy WebP.
   - Same size: 29 KB per chunk vs 31.6 KB.
   - Dark-texel error drops ≈3×: median 9.8 % → 3.0 %, p99 82 % → 26 % (meas).
   - This targets the ugly low-light frames directly. **Open** at `4af1230`.
4. **The runtime light leak.**
   - At `e2e8734`, after the scripted blackout, 15 % of wall-base floor points that should be dark got
     10–52 % of their baked light back. The 0.6 m light field was blended across walls.
   - Blending only field cells visible from the shaded point removed ≈90 % of it (meas).
   - **Since `046e9b6`** an edge clamp addresses this (§5.4.3); re-measure. The probe leak is still
     **open**.
5. **Baking.**
   - Cost is linear in samples × texels: ≈12.5 CPU-µs per texel-sample (meas).
   - Density tiers cut texels by 44 %; 64 samples plus denoising instead of 160 cuts samples by 60 %.
   - Adaptive sampling and Fast GI do not help (meas). Hashing each chunk's inputs makes rebakes
     incremental.
   - ≈200 new chunks take **1.2–4.9 h at 64 samples**, against 5–22 h with today's settings, on this
     shared 4-core box.
6. **Downloads.**
   - ≈30–55 MB in all, 2–5 MB per zone change, ≈8–10 MB before the title screen. Today all 17 MB load up
     front.
   - Publishing takes 2–3 calls.
7. **Sandbox facts that shape the code** (meas in the repo's artifact-viewer harness):
   - a worker loaded from a URL throws, but a Blob-URL worker works;
   - WebAssembly is blocked by the CSP (no Draco, meshopt or Basis/KTX2 decoders);
   - localStorage throws;
   - an `<audio>` element routed into Web Audio is silent unless `crossOrigin='anonymous'` is set.

### 5.1 Baseline (meas at `e2e8734`)

#### 5.1.1 What ships
`dist/` is 17 MB in 227 files; `public/` is 15 MB.

| Part | `dist` | Files | Notes |
|---|---|---|---|
| Audio | 5.4 MB | 118 mp3 | 361 s in all. The Level 0 set is 36 ids / 85 files / 263.5 s / 3.45 MB |
| Models | 5.8 MB | 14 `.gltf.json` | 4.4 MB as GLB; the base64 step in `tools/build/gltf-json.mjs` adds 33 %. Most bytes are embedded JPEGs (a 1024² albedo plus a 512² AO per prop). ≈1.9 MB of models (portal_frame, desk_crt, breaker_panel, troffer_1200) are not in `PROP_FILES` (`src/world/props.js`) and never load |
| Level 0 | 2.4 MB | 75 | Lightmaps 36 × ~37 KB = 1.33 MB. Chunk shells 0.92 MB (0.75 MB as GLB) for only 16k vertices / 8k triangles. `layout.json` 124 KB, collision 5 KB, nav 2 KB, probe 19 KB |
| Textures | 2.5 MB | 13 | 1.17 MB of them (the `l1_*` textures and troffer PNGs) never load |
| JS bundle | 0.76 MB | 1 | |

#### 5.1.2 What stays in memory
`Level.load()` loads all 36 chunks and nothing is disposed.

| Item | Size |
|---|---|
| 36 lightmaps, 1024² RGBA8, no mipmaps | **144 MiB GPU** |
| Level 0 surface textures (5 × 1024² + 512², with mipmaps) | ≈28 MiB |
| 9 prop models in use | ≈46 MiB |
| Camcorder render targets (640×480 half-float, 4× MSAA scene) | ≈22 MiB (est) |
| **GPU total** | **≈240 MiB** |
| Decoded audio, Level 0 set (float32 PCM) | 63–69 MiB at 44.1–48 kHz; all 118 files ≈96 MiB |
| Grid + LightField + layout (in Node) | 32 MB of JS heap. The LightField build took **351 ms** (249k kernel entries, 1,707 fixtures); `046e9b6` changed it since |
| Decoding one 1024² lightmap WebP | 11.4 ms on the main thread, 15.9 ms in a worker (headless Chromium) |

#### 5.1.3 Bake
**Atlas use.** Each chunk has a 1024² atlas of which 693k texels (66 %) are used on average:

| Surface | Texels | Note |
|---|---|---|
| Floor | 212k | 24 texels/m |
| Ceiling | 212k | 24 texels/m |
| Walls | ≈270k | ≈170 m of wall face per chunk |

**The original bake** (`tools/level/out/logs/bake_level0.log`):
- 36 chunks at 160 samples, 4 diffuse bounces, ≈270 area lights per chunk: 6,083 s in all.
- The first 18 chunks took 77–100 s each; later ones up to 383 s.
- Intermediate files take 433 MB (raw plus denoised float16 `.npy`); that would be 4.3 GB at 10×.

**Test runs** on chunk 2,2 (658k texels, 261 lights). The error is luminance after OIDN, against a
different-seed 160-sample + OIDN bake, as medians.

| Run | Wall | CPU | Mean | Error dark / mid / bright |
|---|---|---|---|---|
| 1 sample | 2.6 s | – | – | Scene setup only |
| 16 samples | 36 s | 133 s | 0.486 | 14.7 / 2.0 / 1.1 % |
| 32 samples | 65–69 s | 249–259 s | 0.486 | 7.3 / 1.6 / 0.8 % |
| **64 samples** | 140–195 s | 504–525 s | 0.486 | **5.6 / 1.3 / 0.6 %**; dark p95 55 % |
| 160 samples (today) | 338–369 s | 1,262 s | 0.486 | 4.6 / 1.05 / 0.48 %; dark p95 27 % (the run-to-run noise floor) |
| 160, adaptive, threshold 0.01 | 412 s | 1,276 s | 0.486 | Identical to plain 160: it never stops early |
| 64, adaptive, threshold 0.1, min 8 | 87 s | 219 s | 0.486 | 14.7 / 2.1 / 1.0 %: 16-sample quality at 25-sample cost |
| 64, 3 diffuse bounces | 141 s | 488 s | 0.479 | −7 % CPU, but mids 3.6 % darker |
| 64, Fast GI | 73 s | 169 s | **0.235** | Halves the light: the empty world is black |
| 64, 512² atlas (12 texels/m) | 33 s | 128 s | 0.487 | 4.1× cheaper: linear in texels |
| OIDN (`tools/blender/denoise_bakes.py`) | 8.7 s for 11 atlases | | | Under 1 s per atlas |

**What the runs show**
- **Cost model:** ≈8 CPU-s per sample for this chunk, ≈12.5 CPU-µs per texel-sample.
- **Wall time varies ≈4.5× on this box.** The same 160-sample chunk took 82 s in the original log and
  369 s now, because other agents' headless Chromium runs competed for the CPU.
- **Bakes are deterministic.** Cycles' seed is fixed: identical inputs give identical lightmaps (a
  64-sample rerun matched exactly), which suits content hashing.

#### 5.1.4 Host and sandbox
- **Host limits (given).** Each file ≤ 32 MiB; each publish call ≤ 256 files and ≤ 64 MiB; later calls
  can add files; no KTX2.
- **The harness.** The iframe sandbox is `allow-scripts allow-pointer-lock allow-popups`, and the CSP
  includes `script-src 'self' 'unsafe-inline'; worker-src 'self' blob:`.
- **Workers.**
  - `new Worker(url)` throws `SecurityError … cannot be accessed from origin 'null'`.
  - A **Blob-URL** worker works, including `fetch` + `createImageBitmap` inside it.
  - Vite's recommended `new Worker(new URL(...))` is a URL worker and would fail. Vite's
    `?worker&inline` produces a Blob-URL worker ("If you wish to inline the worker as base64 strings,
    add the `inline` query" [T7]).
- **WebAssembly.** `WebAssembly.instantiate` gives a CompileError, because the CSP has no
  `unsafe-eval`. three.js' meshopt decoder (`examples/jsm/libs/meshopt_decoder.module.js` embeds WASM),
  Draco and Basis are all unusable.
- **localStorage** throws `SecurityError`. The game already wraps it in try/catch (`src/game/ui.js`,
  `src/game/strings.js`).
- **Audio elements.**
  - `<audio>` → `createMediaElementSource` → analyser reads RMS 0.00000 without `crossOrigin` and 0.031
    with `crossOrigin='anonymous'`.
  - The harness sends `Access-Control-Allow-Origin: *`. The real host must send it too, or `fetch()`
    from the opaque origin fails.

### 5.2 World structure

#### 5.2.1 One bigger map or a graph of zones
| | One 10× wrap-around map (19×19 chunks) | **Zone graph** |
|---|---|---|
| Lightmaps if all loaded | 1.4 GiB, so it needs streaming anyway | ≤ 36 chunks ≈ 81 MiB at 768² |
| Light field / layout | ≈3.5 s build, ≈2.5M kernel entries, ≈1.2 MB `layout.json` (scaled linearly) | ≤ 0.35 s per zone, off the main thread |
| Ceiling height, surface textures, light layout | One of each: `uWallH`, `mats.surfaceTex`, and the 2.4 m fixture grid hard-wired in `uFixtures`/`uCells` and `LightField.byCell` | One per zone kind |
| Height changes | None: `Grid` is 2D and `player.y` stays 0 | Stairs and holes become connectors; a per-zone height raster handles ramps and pits |
| Iteration and baking | One large job; every edit ripples | Per zone and per chunk hash |
| The source material | — | FF1 moves on by "a ladder to a new room", "a hole into a lower floor", "a door with a fire exit that leads him back to another section of yellow rooms", "a narrow gap in the wall" and "a steep edge" [W-FF1] |

A single map would also keep the one ceiling height, texture set and light grid that make Level 0 feel
monotonous.

#### 5.2.2 Zone format
- **Size:** 4–36 chunks.
  - Lobby kinds wrap. Today's `Level.updateWrap` (`src/world/level.js`), `Props.updateWrap` and
    `TallOne.updateTransform` already work per zone.
  - Zones that don't wrap treat everything outside the map as solid and clamp their field and probe
    lookups.
- **Files per zone:**
  - `zone.json`: lights, features, connectors, compact chunk geometry, module instances, and the
    lightmap list and encoding;
  - `collision.png`, `nav.png`, an optional `height.png`, `probe.webp`;
  - `lm/cX_Y.<hash>.webp`.
- **Zone kind:** a generator module, a surface texture set, a sound set, a prop palette and shader
  defines.
- **Load whole zones.** Keeping a zone ≤ 36 chunks means it can always load in full, with no streaming
  inside a zone at first. Files stay one per chunk, so a chunk window can be added later without a
  format change.

#### 5.2.3 Connectors: where the loading hides
| Kind | Time it gives | What hides the swap | If the next zone isn't ready |
|---|---|---|---|
| `door_airlock`: fire door + vestibule | 4–10 s | The first door shuts behind the player | The second door sticks (a rattle loop) |
| `stairs`: identical flights | 10–40 s | The swap happens on a landing | Move the player back up one identical flight; the stairs never end |
| `tunnel`: crawl tunnel or vent (crouch speed 0.8 m/s; the Tall One can't follow) | 10–20 s | A bend in the tunnel, in the dark | Move the player back to the first segment |
| `squeeze`: wall squeeze | 3–6 s | Side-stepping through the slit | None: the zone must already be fetched |
| `drop`: hole or chute | 2–5 s plus the pick-up | The fall, then the camera lies on its side (reuse the intro choreography in `src/game/chapter1.js`) | The camera stays down longer |
| `tapecut` | Unlimited | ■ STOP → no signal → ▶ PLAY (`ui.osd` and `uNoSignal` already exist) | Use at most twice per tape |

Precedent for continuous play without loading screens: God of War (2018) "is presented in a continuous
shot, with no camera cuts or loading screens" [T11]. Loading screens otherwise come back "only when
teleporting further than the load distance" [T12].

#### 5.2.4 The swap ("re-root")
- **Anchors.** Each connector has an anchor position and facing in both zones; the transform T maps zone
  A's anchor onto zone B's.
- **Swap only when all of these hold:**
  - the player is inside the swap volume;
  - the destination is READY: its arrival window is uploaded, `compileAsync` has finished and its sounds
    are decoded;
  - the space is sealed, so nothing outside the connector is visible;
  - the chase rules allow it.
- **In a single frame:**
  - apply T to the player (x, y, z, yaw), `rig.snap`, the positional voices, and the entity if it may
    follow;
  - call `setZone()` on `Player`, `TallOne`, `Props`, `Soundscape` and `AudioEngine`;
  - re-point the per-zone uniforms.
- **No visible pop.** The connector's geometry and lightmap are one shared asset referenced by both
  zones.

#### 5.2.5 Set pieces inside a zone, such as a whole kitchen in Level 0
These are prefab **stamps**, not separate zones. A stamp has:
- a 0.15 m collision mask, reserved maze cells and doorways;
- floor and ceiling cut-outs;
- its own lights, with circuit ids;
- static props, and 3D modules baked into the chunk's lightmap atlas.

Cost (est): +10–15 % texels in its chunk, and 0.3–0.7 MB of meshes and textures.

### 5.3 Streaming and unloading in three.js

#### 5.3.1 Zone lifecycle
| State | Meaning |
|---|---|
| UNLOADED | Nothing held |
| FETCHED | Compressed bytes held in JS |
| DECODED | ImageBitmaps, rasters and the light-field kernel are ready |
| READY | The arrival window (≤ 9 chunks) is uploaded and shaders are compiled |
| ACTIVE | The player is in it |
| RETIRED | GPU resources freed; the compressed bytes stay in an LRU cache of up to 2 zones (≈10 MB) |

A retired zone eventually returns to UNLOADED.
- **Prefetch** when the nav path distance to a connector is under 40 m, or when the story script names
  the next zone. Cancel with `AbortController` if the player walks away.
- **After the swap**, the remaining chunks upload at ≤ 2 per frame (≈0.5 s).
- **Peak lightmap memory** is 36 + 9 chunks ≈ 100 MiB at 768².

#### 5.3.2 Avoiding hitches
- **Decoding.** `createImageBitmap(blob, {imageOrientation:'none', premultiplyAlpha:'none',
  colorSpaceConversion:'none'})` [T3] in a Blob-URL worker, with a main-thread fallback that is still
  asynchronous.
  - three.js ignores `flipY`/`premultiplyAlpha` for ImageBitmaps (`ImageBitmapLoader.js`) [T13].
    Lightmaps already use `flipY=false`, so `'none'` matches.
- **Uploading.** `renderer.initTexture(tex)` for at most 2 textures per frame. The r187 docs call it
  "Useful for preloading a texture rather than waiting until first render (which can cause noticeable
  lags due to decode and GPU upload overhead)" [T13].
  - Then `bitmap.close()`, which "disposes of all graphical resources" [T4].
  - On `webglcontextlost`, reload the active zone, because closed bitmaps cannot be uploaded again.
- **Shader compilation.** `renderer.compileAsync(zoneRoot, camera)` inside the connector. It uses
  `KHR_parallel_shader_compile`, which MDN recommends [T1].
- **Texture formats.** r187 allocates image textures with `texStorage2D`, so a lightmap without mipmaps
  costs exactly w × h × 4 bytes [T13]. RGB8 may be emulated as RGBA8 [T1], so keep RGBA8.

#### 5.3.3 Disposal checklist (make it a unit test)
- **Per chunk:**
  - `geometry.dispose()`;
  - every ShaderMaterial made by `mats.world()`, one per mesh (108 for Level 0);
  - the lightmap texture, plus `ImageBitmap.close()`. r187 never calls `close()` itself, and in `src/`
    the only bitmap `close()` is for the collision and nav rasters (`Assets.imageData()` in
    `src/core/assets.js`).
- **Per zone:**
  - probe, field and fixture textures;
  - `InstancedMesh.dispose()`;
  - rope tubes and decal canvases;
  - Props and interactables;
  - references to LightField, Grid and Nav;
  - the zone's AudioBuffers.
- **Pitfalls.** Removing objects from the scene frees nothing, and `console.log` of an object keeps it
  alive [T8].
- **Test.** `renderer.info.memory.geometries` and `.textures` must return to their pre-zone baseline,
  and the JS heap must stay flat over 20 swaps.

#### 5.3.4 CPU-side zone data
- **Light-field kernel.** It took 351 ms (meas) and was stored as 36,864 small JS arrays (192² field
  cells).
  - Build it as typed arrays instead: Uint32 offsets, Uint16 fixture ids, Uint8 weights, ≈0.75 MB.
  - Do it in the worker, or spread it at 2,000 texels per frame.
  - `046e9b6` added three visibility points per panel and a neighbourhood term, so re-measure first.
- **Rasters** load as today (blob → ImageBitmap → canvas).

#### 5.3.5 Audio
- **The limit.** AudioBuffers hold 32-bit float PCM and are meant for sounds under ≈45 s; longer sounds
  should use `MediaElementAudioSourceNode` [T2].
- **Sound sets** are per zone, reference-counted, decoded during prefetch and released when the zone
  retires.
- **Short sounds.** Spatial one-shots go mono, which halves the PCM memory. Ambience beds of ≤ 25 s stay
  as buffers.
- **Long streams** (the TV that keeps playing, the radio, music) go `<audio crossOrigin="anonymous">` →
  `MediaElementAudioSourceNode` → the existing panner, occlusion and microphone chain. Without
  `crossOrigin` they are silent (§5.1.4).
- **Budget:** ≈20 MiB global plus ≤ 40 MiB per zone. Today one zone uses 63–69 MiB.

### 5.4 Lightmaps

#### 5.4.1 Texel density and atlas size
- **Density tiers:** floor 20, walls 20, ceiling 12 texels/m. Large halls use 16/16/8; prefab modules
  24–32.
- **Effect on Level 0:** the average falls from 693k to 387k texels per chunk (−44 %):

| Surface | Texels at the new tiers |
|---|---|
| Floor | 147k |
| Ceiling | 53k |
| Walls | 187k |

- **Atlas size.** Choose it per chunk from {512, 640, 768, 896, 1024}, with a skyline packer and 4-texel
  padding. That gives ≈768², or **2.25 MiB of GPU memory per chunk instead of 4 MiB**.
- **Never shrink finished atlases.** A naive 512² downscale bled across UV islands (p99 error 400–1000 %).
  Bake at the lower density instead.

#### 5.4.2 Encoding
Measured on chunks 0_2, 2_2 and 4_1, as luminance error over island texels.

| WebP encoding | KB / chunk | Dark texels (L < 0.05): median / p99 | Mid (0.05–0.5): median / p99 |
|---|---|---|---|
| Today: sqrt, quality 90 | 26–32 | 7.8–10.5 % / 60–82 % | 1.7–2.0 % / 14–15 % |
| Log (A0 = 0.02), quality 90 | 33–43 | 3.9–4.8 % / 29–50 % | 1.3 % / 9 % |
| Sqrt + fill, quality 90 | 23 | 6.2–7.2 % / 54–58 % | 1.8 % / 15 % |
| **Log + fill, quality 90** | **29** | **3.0–3.6 % / 26–28 %** | 1.3 % / 9–10 % |
| Log + fill, quality 95 (dark zones) | 45 | 2.6–3.3 % / 19–23 % | 1.2 % / 6.5 % |
| Lossless WebP | 280–330 | 0.7–2.4 % | — |
| PNG | 380–430 | Same as lossless | — |

- **Today.** The encoder writes `sqrt(L/LMAX)` with LMAX 6 (`tools/level/encode_lightmaps.py:24,39`);
  the shaders decode `s*s*uLmax` (`src/render/shaders.js`).
- **Log decode.** `L = A0*(exp(s*K)-1)`, with `K = ln(1+LMAX/A0) = ln 301 = 5.707`.
- **Step between adjacent codes.** At L = 0.01 it is 6.7 % with the log curve but **20 %** with sqrt; at
  L = 1 it is ≈2 % for both.
- **The fill.** Before encoding, fill every texel outside the UV islands from a masked mipmap pyramid
  (push-pull). Lossy WebP codes in blocks (VP8-style prediction with 8×8 chroma blocks [T6]), so this
  stops blocks from straddling a lit island and the black background.
- **Probe.** Use the same encoding for `probe.webp`.
- **Why it matters.** Today the encoding adds more dark-texel error (8–10 %) than the gap between 64 and
  160 samples (5.6 vs 4.6 %). Fix the encoding first.

#### 5.4.3 Light leaks in the runtime
**Measured at `e2e8734`** (`src/world/lightfield.js` + `src/render/shaders.js`):
- Floors and ceilings sampled the 0.6 m field bilinearly with no offset; walls used `+N·0.3`.
- After the scripted blackout (267 fixtures off), 647 of 4,268 wall-base floor points whose own field
  cell was dark got M > 0.10, and 526 got M > 0.20 (max 0.52), from cells across the wall. The result
  was bright strips along walls and pillars in the dark sector.
- Blending only field cells whose centre is visible from the shaded point left 69 points above 0.10 and
  37 above 0.20 (−89 % / −93 %).
- The proposed runtime form was a 2-bit "open east / open south" mask texture at field resolution, baked
  by the generator, plus a 4-tap filter in `fieldAt()`.

**Status at `4af1230`**
- `046e9b6` implemented a related fix. A per-1.2 m-half-cell wall-edge texture (`uEdges`) keeps every
  field lookup 0.3 m clear of walls. Because field texel centres sit 0.3 m off the wall lines, the
  bilinear footprint stays on its own side.
- A neighbourhood term makes corners that see no fixture go dark in a blackout.
- **To do:** re-run the wall-base measurement against it, using the scratch `leakcheck.mjs` method or
  the new `tools/test/probe.mjs`.
- **Still open:** the probe has the same problem. It uses 0.3 m cells for the rope, entity and decals, its
  in-wall cells are filled from both sides, and `texture(uProbe, P.xz / uSize)` is sampled unclamped.

### 5.5 Reuse

#### 5.5.1 Chunk shells as compact data
- The shells are axis-aligned quads that the generator already describes in
  `tools/level/out/level0_geometry.json`.
- Packed as uint16 raster coordinates plus UV rectangles, all 36 chunks take **67 KB raw / 89 KB base64
  / 38 KB deflated**, against 920 KB of chunk `.gltf.json` today.
- Build the BufferGeometry in JS. Blender still builds the same quads for the bake but stops exporting
  shell GLBs.

#### 5.5.2 Modules with per-instance lightmap rectangles
- **What:** pillars, stair flights, door frames, counters, shelving.
- **Runtime:**
  - one mesh per module, downloaded once;
  - each instance is a transform plus a lightmap scale/offset into its chunk's atlas;
  - instances are merged per chunk at load time, at most one draw call per material per chunk, which
    keeps the scene under 150 draw calls (DESIGN.md §8).
- **Blender:** instances must be separate single-user copies with their UVs moved into their own
  rectangle. Linked duplicates share UVs and would overlap in the atlas.

#### 5.5.3 Shared prop library; static props in the bake
- **Today** `tools/level/place_features.py` places chairs, boxes and the camp after the bake, so they cast
  no baked contact shadows.
- **New pipeline.** Static props are bake occluders. Linked duplicates are fine here, since they are not
  bake targets. They stay probe-lit at runtime; movable props stay as they are.
- **Library format:**
  - one `.gltf.json` per prop with external WebP textures. GLTFLoader supports `EXT_texture_webp` [T13],
    and WebP lossy is "25-34% smaller than comparable JPEG" [T5];
  - for static props, fold AO into the albedo;
  - shared trim sheets per kit (office, domestic, infrastructure, expedition, pool), deduplicated by
    hash;
  - repeated props within a zone as an `InstancedMesh`.

#### 5.5.4 Texture resolution vs what the camcorder can show
- **The camcorder.** The image renders at 640×480. The VHS pass blurs luma by ≈1 px ("tape bandwidth",
  `src/render/camcorder.js`), and chroma is at 160 px. That is ≈320 effective samples per line.
- **What a wall needs.** At 1 m, the ≈66° horizontal field of view covers 1.3 m of wall, so ≈250
  samples/m are needed. A 512² texture per 1.2 m tile gives 427 px/m; 1024² gives 853 px/m.
- **So** 512² should look the same except in zoomed close-ups (est; check with an A/B screenshot using
  `tools/test/shot.mjs`).
- **Measured:** the Level 0 surface set shrinks from **1,333 KB to 320 KB (JPEG) or 273 KB (WebP)**, and
  its GPU memory from 28 to 7 MiB.

### 5.6 Bake time

#### 5.6.1 Settings
- **Samples.** 64 + OIDN by default. Use 128–160 for dark zones: the dark p95 error is 55 % at 64 samples
  against 27 % at 160, and the camera's auto-gain amplifies it.
- **Keep:** 4 diffuse bounces, the light tree, glossy and transmission bounces at 0, indirect clamp at 6,
  and the 14 m light margin.
- **Don't use:** adaptive sampling (Cycles does not switch it off for baking [T9]; no saving at threshold
  0.01, and at 0.1 it starves the dark texels), or Fast GI.
- **Density:** the tiers of §5.4.1, plus a per-zone multiplier.

#### 5.6.2 Incremental, resumable baking
- **A hash per chunk** covers:
  - its own and its 8 neighbours' geometry within the margin;
  - lights within half a chunk + 14 m;
  - static props and stamps within the margin;
  - material albedos, the bake settings and the generator version.
- **Manifest.** `bake/<zone>/manifest.json` maps each chunk to its hash, file and timing. An edit dirties
  at most 9 chunks.
- **Running it.** Run under `nice -n 10`. It must resume after restarts; this box rebooted during the
  session.
- **Disk.** Keep only the denoised float16 atlas, cropped to its size (≈3.4 MiB at 768²): 0.7–1.2 GB in
  all instead of 2.5–4.3 GB.

#### 5.6.3 Projections
387k texels per chunk. "Fast" is the original log's speed, "slow" today's contended speed.

| Settings | Per chunk | Level 0 (36) | ≈200 chunks | 360 chunks (10× area) |
|---|---|---|---|---|
| Today: 160 samples, 693k texels | 89–390 s | 0.9–3.9 h | 5–22 h | 9–39 h |
| **64 samples, density tiers** | 22–89 s | 13–53 min | **1.2–4.9 h** | 2.2–8.9 h |
| 64 / 160 mixed (25 % dark zones) | 29–122 s | — | 1.6–6.8 h | 2.9–12 h |
| 32 samples, density tiers | 12–46 s | 7–28 min | 0.7–2.6 h | 1.2–4.6 h |

Add OIDN (< 1 s) and WebP encoding (≈1–2 s) per chunk.

### 5.7 Game state across zones
- **`TapeState`** (`src/game/tapestate.js`, new) holds:
  - `tape` and `zone`;
  - `checkpoint {zone, id, snapshot}`;
  - `flags` (global story flags);
  - `zones[id] {visited, lightOverrides, doors, pickups}`;
  - `player {battery, items}`;
  - `entity {stage, cooldown, zone}`;
  - `stats {captures, tapeSeconds}`.
- **Zone scripts.** Today's `Chapter1` (`src/game/chapter1.js`) splits into one script per zone, each
  reading and writing `TapeState`.
- **Checkpoints** at every connector arrival and every major story beat. A capture rewinds to the last
  one. If it lies in another zone, the existing 2.4 s rewind effect covers re-entry from the cache;
  extend the ◀◀ until the zone is READY.
- **Persistence.** localStorage throws in the viewer, so show a "tape counter" resume code on the pause
  screen: zone + checkpoint + up to 24 flag bits + battery + captures + checksum, ≈10 base32 characters.
  Still write localStorage inside try/catch, as `ui.js` already does.

### 5.8 Packaging and publishing
- **File counts.** ≈450–750 files: lightmaps 200–360, ≈5 per zone, ≈2 per prop, plus audio.
  - That is 2–3 publish calls by file count, 1–2 by size.
  - Publish the core and the first zones first, so the game is playable early.
- **Fewer files.**
  - One `zone.json` per zone, merging `layout.json`, `lightmaps.json`, shells and modules.
  - Audio sprites per sound set (one-shots concatenated and sliced by offset): 118 files → ≈20.
- **Cache-safe names.** Hashed file names (`lm/c2_2.<hash8>.webp`) listed in `zones.json`, which is
  fetched with `cache:'no-cache'`.
- **`tools/build/gltf-json.mjs`.** Move embedded images out to sibling files, which saves the 33 % base64
  overhead on most model bytes. Then pass the model's folder as the resource path to `gltf.parse` in
  `_packedModel()` (`src/core/assets.js`, which passes `''` today).
- **Not usable:** Draco and meshopt (WebAssembly is blocked), and KTX2 (not served).
- **File-size cap:** never an issue; the largest file today is 1.04 MB.

### 5.9 Budget

**Whole tape**

| | Today (1 zone) | ≈200-chunk tape | 360-chunk tape (10× area) |
|---|---|---|---|
| Level data | 2.4 MB | 6–9 MB | 11–15 MB |
| Surface texture sets | 1.4 MB used | 2–4 MB (6–8 sets at 512²); 8–11 MB at 1024² | same |
| Props and set-piece modules | 3.6 MB GLB (4.9 MB JSON) | 6–12 MB (50–60 models, external WebP) | same |
| Entities | 1.0 MB | 1–3 MB | same |
| Audio | 5.4 MB | 13–20 MB | same |
| JS + fonts | 0.8 MB | 1.3 MB | same |
| **Total download** | **17 MB, all at start** | **≈30–50 MB** | **≈35–55 MB** |
| Before the title screen | 17 MB | 8–10 MB | same |
| Per zone change | — | Lobby 2–5 MB, special 2–4 MB, connector ≤ 0.5 MB | same |
| GPU peak | ≈240 MiB | ≈200–280 MiB | same |
| Decoded audio | 63–69 MiB | ≤ 60 MiB | same |
| Bake (64 samples, tiers) | 0.9–3.9 h (today's settings) | 1.2–4.9 h | 2.2–8.9 h |
| Files / publish calls | 227 / 1 | ≈450–600 / 2–3 | ≈600–750 / 3 |

The reconciled spine (§4.3.2) has 11 zones and ≈180–200 chunks, so the middle column applies.

**Per zone type**

| Zone type | Chunks | Download | Lightmap GPU | Bake (64 samples) |
|---|---|---|---|---|
| Lobby | 36 | 2–5 MB (0.8–1.2 MB level data) | 81 MiB | 13–53 min |
| Special | 16–25 | 2–4 MB | 36–56 MiB | 6–37 min |
| Connector | 1–4 | ≤ 0.5 MB | ≤ 9 MiB | 0.4–6 min |

**Loading during a zone change**
- 2–5 MB takes 2.7–6.7 s at 6 Mbit/s and under 1.6 s at 25 Mbit/s.
- Decoding 36 lightmaps takes ≈0.5 s (from the measured per-file rate).
- Uploads take ≈0.3 s (est).

### 5.10 Code changes, file by file

**New files (src)**

| File | What it holds |
|---|---|
| `src/world/world.js` | `World`: loads `tapes/<tape>/zones.json`; `enter(zoneId, anchor)`; `update(dt, player)` runs the prefetch policy (nav BFS to connectors every 0.5 s), a priority fetch queue, ≤ 2 uploads per frame, the transition state machine, the swap via T, retire/LRU; `stats()` |
| `src/world/zone.js` | `Zone` replaces `Level` with the same public API (`size`, `wallH`, `wrap`, `grid`, `nav`, `lights`, `layout`, `feature(s)`, `wrapOffset`, `updateWrap`, `root`) and adds `fetch`, `decode`, `build(mats)`, `uploadStep(renderer, n)`, `activate`, `deactivate`, `dispose`, `gpuBytes` |
| `src/world/shells.js` | BufferGeometry from the compact shell records, with cut-outs; merges modules using per-instance lightmap rectangles |
| `src/world/connectors.js` | `door_airlock`, `stairs`, `tunnel`, `squeeze`, `drop`, `tapecut`, each with `canSwap()`, `holdWhileLoading()`, `onSwap()` |
| `src/core/decode.worker.js` | Imported with `?worker&inline`: fetch → `createImageBitmap` (transferred); builds the light-field kernel as typed arrays; main-thread fallback |
| `src/game/tapestate.js` | `TapeState` and the resume code |
| `src/game/zones/*.js` | One script per zone; Chapter 1's logic moves into the first lobby zone's script |
| `public/tapes/tape1/zones.json` | The generated manifest |

**Changed files (src)**

| File | Changes |
|---|---|
| `src/core/assets.js` | `bytes(path, {priority, signal})` with a concurrency-limited priority queue and `AbortController`; `bitmap()` through the worker; progress per zone; model-cache reference counts and `release()`; `_packedModel()` passes the model folder as the resource path |
| `src/game/game.js` | `load()` creates the World and loads only the first zone, dropping the hard-coded `l0_*` texture list; `startGame()` loads the zone's sound set plus the global set and creates or continues a `TapeState`; `frame()` calls `world.update()` before the zone script; `_autofocus` and `isOnScreen` respect `wrap=false`; `toTitle()` keeps the current zone as the backdrop; URL parameters `?zone=<id>&at=<anchor>` and `?mem` |
| `src/render/materials.js` | Split `shared` into global uniforms (lamp, fog, time, camera, extra light) and per-zone groups (`uField`, `uEdges`, `uFixtures`, `uCells`, `uSize`, `uWallH`, `uProbe`, `uLmLog`, field mode); `surfaceTex` becomes texture sets loaded and released by id with reference counts; track every material per chunk for disposal |
| `src/render/shaders.js` | Log decode in `decodeLM` and for the probe; per-zone clamp or repeat in `fieldAt()` (the edge clamp exists since `046e9b6`); `SURF_*` defines per zone kind; the ceiling-lens code behind `FIXTURE_GRID` |
| `src/world/lightfield.js` | Accept a typed or precomputed kernel; fixtures at any position, kind and circuit, indexed by spatial buckets instead of the 2.4 m `byCell`; a wrap flag; `dispose()`; the edge texture per zone |
| `src/world/grid.js` | Maps that don't wrap (outside = solid); an optional height raster with `heightAt()` |
| `src/ai/nav.js` | Map bounds for zones that don't wrap |
| `src/world/props.js` | One `Props` per zone; a `props.json` library replaces `PROP_FILES`; static props as `InstancedMesh`; placements from `zone.json`; `dispose()` |
| `src/player/player.js` | `setZone`; `y` from `heightAt()`; crouch-only volumes; `applyTransform(T)` |
| `src/ai/tallone.js` | `setZone`; an `offstage` state; following through connectors that allow it |
| `src/audio/audio.js` | `release(ids)` with reference counts; mono spatial one-shots; `stream()` through a `crossOrigin` media element |
| `src/audio/soundscape.js` | `LEVEL0_SOUNDS` becomes per-zone sound sets and bed configurations; `setZone()` |
| `src/game/chapter1.js` | Becomes the first lobby zone script on `TapeState`; checkpoints carry the zone id |
| `src/game/ui.js`, `index.html` | Continue button and resume-code entry; a progress hook for long holds; a debug memory overlay |

**Tools**

| File | What changes |
|---|---|
| `tools/level/lib/` (new, split out of `gen_level0.py`) | `lattice.py`, `raster.py`, `shells.py` (faces, cut-outs, compact export), `atlas.py` (density tiers, skyline packer, atlas size, 4-texel padding), `lights.py` (fixture grids plus arbitrary fixtures with circuits), `nav.py`, `stamps.py`, `zonefile.py` |
| `tools/level/kinds/*.py` | One generator per zone kind. The lobby kind is today's generator, with wider passages and no wall-end overhang (§3.0) |
| `tools/level/tape1.json` | The zone graph: zones, kinds, seeds, sizes, links |
| `tools/level/build_tape.py` | Replaces `finish_level0.sh`: generate → place what affects the bake → hash → bake dirty chunks → denoise → encode → place what doesn't → write the manifest |
| `tools/level/place_features.py` | Split into before-bake placement (static props, stamps) and after-bake placement (route, events, rope, arrows, checkpoints); routes planned per zone between its connectors |
| `tools/blender/build_zone.py` (from `build_level0.py`) | Shells, modules (single-user copies), static-prop occluders (linked duplicates), any light type; images sized per chunk; hash manifest and `--only-dirty`; no shell GLB export |
| `tools/blender/denoise_bakes.py` | Batch per zone, crop, delete raw files after success |
| `tools/level/encode_lightmaps.py` | Log encoding, push-pull fill, quality 90/95, the probe in the same encoding, hashed names |
| `tools/build/gltf-json.mjs` | Move images out to separate files and deduplicate them |

**Tests**
- `tools/test/playthrough.mjs`: walk across zones; assert time-to-ready under a throttled network via
  CDP.
- `tools/test/zones_smoke.mjs` (new): load, screenshot and unload each zone; check memory returns to
  baseline and the heap stays flat over 20 swaps.
- `tools/test/sandbox_smoke.mjs` (new): worker, WebAssembly, localStorage and media checks in the
  harness, from the scratch `sbxtest/run.mjs`.

`DESIGN_V2.md` §9.2 names the authoring layer differently (`tools/zones/<zone>.py` on a `zonekit`
library); the split above is the scaling pass's proposal, and either fits the same data flow.

### 5.11 Order of work
1. **Fix today's Level 0, with no new content:**
   - the encoding plus fill;
   - the probe leak; verify the field fix;
   - density tiers, the packer and compact shells;
   - static props as bake occluders;
   - the 512² texture A/B;
   - hash-based baking;
   - a Level 0 rebake at 64 samples (13–53 min).
2. **Refactor to `World`/`Zone`** with Level 0 as the only zone. The playthrough bot must still pass.
3. **Add one stairwell connector and one small zone.** Test the swap, unloading, memory and a throttled
   network.
4. **Add zone kinds one at a time** (generator, texture and prop kit, sounds, bake). Each lands
   playable.

### 5.12 Not verified, and risks
- **The real viewer** may have a different CSP or sandbox from the harness. Run the sandbox smoke test
  against the published artifact.
- **GPU upload cost** on weak integrated GPUs is unmeasured; SwiftShader is not representative. Keep
  ≤ 2 uploads per frame.
- **Bake wall time** varies ≈4.5× on this box, which is why ranges are given.
- **Quality numbers** compare against a 160-sample + OIDN bake, not ground truth.
- **512² textures and 12 texels/m ceilings** need A/B screenshots through the camcorder chain.
- **The leak** was measured in the field data, not by eye. Whether it was exactly what the user reported
  needs a visual check, and since `046e9b6` the field has changed.

---

## 6. Consolidated recommendations, ranked

The ranking follows the user's order: fix the reported problems first, then grow the tape. Within a tier,
items are ranked by impact per cost. "Status" is at `4af1230`.

### 6.1 What the player reported, and where the research answers it
| Reported problem | Research answer | Sections |
|---|---|---|
| Passages too narrow, everywhere | The generator's 0.15 m wall-end overhang makes every 1.2 m opening 0.9 m clear, and most room doorways are a single segment. The fix is a width hierarchy plus authored squeezes | §3.0, §2.2 |
| Ugly low-light frames, visible light leaks | Log + fill lightmap encoding (dark error ÷3); 128–160 samples for dark zones; motivated practicals, never pure black; the field edge clamp (landed) plus a probe fix | §5.4, §3.0 |
| Stiff scripted horror | A menace-gauge director; beats as opportunities with earliest/latest times; a stage ladder by act; mimicry with a learnable rule | §4.5 |
| Monotonous Level 0, no landmarks | Pillar hub, half-height long halls, kitchen stamps every 60–90 m, ceiling heights and material seams as landmarks; districts that differ on six points | §3.1, §3.8, §3.19, §4.3 |
| Kane-like variants (a whole kitchen in Level 0) | Stamps inside lobby zones; 17 ranked Kane zones plus extras | §3.0.1, §5.2.5 |
| Guidance by sound (a TV that keeps playing) | Kane's sound cues as mechanics; TV, radio, phone and fridge beacons as streamed audio; safe-vs-lure grammar | §2.5, §4.5.5, §5.3.5 |
| The red rope (liked) | The rope as the spine of the tape, with five states | §4.5.5 |
| One tape ≥ 10× | ≈100 min, 45–60 spaces, 12 set pieces, 11 zones, ≈200 chunks | §2.6, §4.0, §4.3.2, §5.9 |

### 6.2 The ranked list

#### Tier 0: fix Level 0 before any new zone
1. **Open the openings.** Status: open.
   - Remove the wall-end overhang in `rasterize()` (`tools/level/gen_level0.py:379–404`) so openings are
     their nominal width.
   - Main routes ≥ 2.4 m nominal (≥ 2.1 m clear), or open wall ends; chase lanes and long halls 3.6 m.
   - Single-segment openings only for side doors or stretches < 6 m.
   - Replace the 14 random 0.45 m slits (`cut_gap()`) with authored, lit, marked escape cracks: ≤ 1 per
     ~10 min on the critical path, plus the rest-room gaps.
   - Evidence: §3.0, and §2.2: Kane's narrow spots are always story beats.
2. **Fix the dark at the source.** Status: open.
   - Switch the lightmap and probe encoding from sqrt to log (A0 0.02) with push-pull fill, at the same
     size, for ≈3× less dark-texel error (`tools/level/encode_lightmaps.py:39`, `decodeLM` and the probe
     decode in `src/render/shaders.js`).
   - Bake dark zones at 128–160 samples, with WebP q95.
   - Give every dark space a motivated practical light.
   - Evidence: §5.4.2, §5.6.1, §3.0.
3. **Close the remaining leaks.** Status: field done in `046e9b6`; probe and bake hygiene open.
   - Re-measure the field leak after `046e9b6` (§5.4.3).
   - Clamp the probe lookups the same way.
   - For new modules: closed slabs, floors and ceilings under walls, neighbour blockers in every bake.
   - Make static props bake occluders, so the camp and chairs get contact shadows (§5.5.3).
4. **Replace floor triggers with a director.** Status: open.
   - Menace gauge M, with sustain, peak fade and offstage.
   - Every authored beat gets conditions and an earliest/latest time.
   - Trigger mix ≈40/30/30 (location / player action / systemic); never the same start twice in a row.
   - The stage ladder S0–S6 is capped per act; captures never unlock anything.
   - Stretch v1's ten beats over minutes 4–48 of the spine (§4.3.2 rows 1–7).
   - Build on `walkoff`, `reachThrough()` and `gentle`, which already exist (§4.5).
5. **Make sound guide.**
   - The camp TV and kitchen TV keep playing their tapes, plus radio, phone and fridge.
   - Long streams go through `<audio crossOrigin="anonymous">` into the existing spatial chain; the host
     must send `Access-Control-Allow-Origin` (§5.3.5, §5.1.4).
   - Steady mechanical sound means safe; human, intermittent sound from a dead end is a lure.
   - Beacons are reliable in Acts 1–2; the exit ringing is never faked (§2.5, §4.5.5).
6. **Give Level 0 landmarks and Kane variants.**
   - Kitchen stamps every 60–90 m (cost +10–15 % texels in their chunk, 0.3–0.7 MB).
   - A pillar hub with a dead far row.
   - Half-height long halls with Classic chevron paper.
   - Ceiling height and material seams at corners.
   - Wall maps read with the zoom.
   - Evidence: §3.1, §3.8, §3.19, §5.2.5.
7. **Make the red rope the spine:** guide → cut → re-tied → taut → rope pull → the final run back
   (§4.5.5).

#### Tier 1: architecture before content (§5.11)
8. **Refactor `Level` into `World`/`Zone`,** with Level 0 as the only zone.
   - The playthrough bot must still pass.
   - Add the disposal checklist as a unit test, and stream lightmaps per zone, so the GPU peak stays at
     ≈200–280 MiB (§5.2, §5.3).
9. **Bake pipeline v2** (§5.4.1, §5.6).
   - Density tiers (−44 % texels) and a per-chunk atlas size (≈768²).
   - 64 samples + OIDN by default.
   - Per-chunk content hashes, resumable, under `nice`.
   - Keep only the cropped, denoised float16 atlases.
   - Rebake Level 0: 13–53 min.
10. **Packaging** (§5.5.1, §5.5.3, §5.8, §5.1.4).
    - Compact shells (920 KB → 38 KB deflated).
    - External WebP model textures (no 33 % base64).
    - Audio sprites (118 → ≈20 files) and hashed names.
    - Blob-URL workers (`?worker&inline`); no WebAssembly decoders.
    - Publish the core and the first zones first.
11. **`TapeState`, checkpoints and the resume code.** Marks every 5–8 min (16–20 in all), never inside a
    danger radius; a pause-screen tape counter, because localStorage throws (§5.7, §4.2.7).
12. **One stairwell connector and one small zone.** Test the swap, unloading, memory and a throttled
    network before building content (§5.11).

#### Tier 2: content, in spine order, each milestone playable (§3.0.1 batches, §4.3.2)
13. **Batch B, the FF1 chain.** Ladder, arrow halls and writing room (charge = chase 1); Staircase Room
    (Rest 3, playable flashback T3); white gallery; the lying fire exit and the chair throw.
14. **Batch C, the FF2 chain.** Crashed car; furnished rooms, household, keyhole, nest (chase 2); tiled
    pool; the crawl-in nook (Rest 4).
15. **Batch D, the Division 14 chain.**
    - The dark pillar array with the breaker (once), and boards to pry.
    - The pit room with the walkway and the fall into the chute.
    - The offices and red window, with the safe place broken once, the real voice and the rope pull.
    - The warped room.
16. **Batch E, the finale and prologue.** The sign wall and panel cut; the dark store copy with the TV
    beacon and the two-phase final chase; the exit, NO SIGNAL and the epilogue. The prologue store shares
    the store kit (§3.16).
17. **Found text and tapes.**
    - 23–28 documents written by `docs/WRITING.md`; 6 tapes (2 playable flashbacks, 1 previewing a later
      solution); 4 wall maps.
    - Three layers of mystery; each rule taught 2–10 min before it is tested (§4.2.3).
18. **Lamp economy.** 5–7 min per cell, 8–10 cells, rests recharge, low battery before two set pieces
    with a visible way forward (§4.2.6).

#### Tier 3: verification
19. **Pacing.** Bot beat timeline (critical path 25–35 min, hard scares ≥ 5 min apart, beats ±3 min,
    E2 clear-view budget). The director logs tension against §4.4. Playtests with ≥ 5 fresh players
    (§4.6).
20. **Platform.** A sandbox smoke test against the published artifact; zone swaps on a throttled
    network; memory flat over 20 swaps; A/B shots of 512² textures and 12 texels/m ceilings through the
    camcorder (§5.10, §5.12).

### 6.3 Do not
- **Structure and pacing**
  - Chapter cards inside a tape [ext S37].
  - Hard scares closer than 5 min outside one sequence [S42][S33b].
  - More than one "collect N" goal, or N > 2 [S18].
  - New mechanics in the last 15 min [S5].
- **The Tall One**
  - Teleporting in view [S2].
  - Letting it pass a gap, ever (E7).
- **Building**
  - Pure-black frames (§3.0).
  - 0.9 m openings on main routes (§3.0).
- **Tech**
  - Shrinking finished atlases (§5.4.1).
  - Adaptive sampling or Fast GI for bakes (§5.1.3).
  - URL workers or WebAssembly decoders (§5.1.4).
- **IP:** Kane's likenesses or text: no Cap'n Clark or pirate likeness, no copied wall phrases; write our
  own in his register (§3.2, §3.16).

### 6.4 Checks for `DESIGN_V2.md`
These are research rules that the draft, as read on 12 Dec 2026, does not yet meet.

1. **Chases.** The draft budgets "3 authored + ≤ 2 from the director", but its areas script four
   authored chases: the writing-room charge, the nest and pool, the offices' lure back to the chute, and
   the finale. Keep the A1 blackout chase director-driven, and make the A4 lure an optional short
   pursuit (§4.0, E5).
2. **Rest spacing.** The draft's rests (kitchen, Staircase Room, offices) leave ≈35 min without one
   between A2 and A4. Add one after the pool, such as FF3's crawl-in nook (§4.2.4, §3.19).
3. **The real-versus-fake voice.** The draft first asks the player to choose Marta's real voice in A5,
   inside the last 15 min (G5). Introduce that choice by ≈80–85 min, for example on the offices' radio,
   so the finale reuses it (§4.5.4).
4. **Act 1.** The first sighting "20 m away" is inside Act 1's 25 m minimum (§4.5.1). The A1 "rope tug"
   is an S5 behaviour (§4.5.2); in Act 1, keep it to an ambiguous twitch, or move it to Act 3.

### 6.5 Check by watching before modelling
These [KW] or [Rev] points conflict or are thin (see also [R] §7).
- FF1's wall phrases: two versions (§1.1).
- Whether FF1's lower floors are a gallery or "Level 1/Level 2 across a chasm" (§1.1).
- The household's wall colour: beige or blue (§1.2).
- The Informational Video's risers room (§1.8).
- The language on EMG's TV (§1.6).
- Exact dimensions of every Kane space: all sizes in §3 are (est).

---

## 7. Sources

Every external page below was read directly, unless it is marked "extract only" (seen only in a search
result). Fandom, Miraheze, TV Tropes, IMDb and Medium refused direct loads, and nothing was done to get
around that.

### 7.1 Project files
- `docs/RESEARCH.md` [R], `docs/DESIGN.md`, `docs/DESIGN_V2.md` (draft), `docs/WRITING.md`.
- **Level tools:** `tools/level/gen_level0.py`, `tools/level/place_features.py`,
  `tools/level/encode_lightmaps.py`, `tools/level/finish_level0.sh`,
  `tools/level/out/level0_geometry.json`, `tools/level/out/logs/bake_level0.log`.
- **Blender and build tools:** `tools/blender/build_level0.py`, `tools/blender/denoise_bakes.py`,
  `tools/build/gltf-json.mjs`.
- **Tests:** `tools/test/playthrough.mjs`, `tools/test/shot.mjs`, `tools/test/probe.mjs`.
- **Game code:**
  - `src/world/level.js`, `src/world/lightfield.js`, `src/world/grid.js`, `src/world/props.js`;
  - `src/render/shaders.js`, `src/render/materials.js`, `src/render/camcorder.js`;
  - `src/ai/tallone.js`, `src/ai/nav.js`;
  - `src/game/chapter1.js`, `src/game/game.js`, `src/game/ui.js`, `src/game/strings.js`;
  - `src/core/assets.js`, `src/audio/audio.js`, `src/audio/soundscape.js`, `src/player/player.js`.
- **Level data:** `public/levels/level0/layout.json`.
- **Research scratch** (may be cleared):
  - `/tmp/claude-0/s/966232576945/scratchpad/research_expansion/area_chaining_zone_specs/notes.md`
  - `/tmp/claude-0/s/966232576945/scratchpad/research_expansion/structure_pacing/notes.md`
  - `/tmp/claude-0/s/966232576945/scratchpad/research_expansion/scaling/`

### 7.2 Kane's series and film
**Wikipedia**
- [W-WS] https://en.wikipedia.org/wiki/Backrooms_(web_series)
- [W-FF1] https://en.wikipedia.org/wiki/The_Backrooms_(Found_Footage)
- [W-Film] https://en.wikipedia.org/wiki/Backrooms_(film). Fetched again for this synthesis on 12 Dec
  2026: the infobox gives "110 minutes" and a US release of "May 29, 2026"; the article says "More than
  30,000 square feet (2,800 m2) of Backrooms sets were built across four sound stages".
- [WIKI-DC] https://en.wikipedia.org/wiki/Dropped_ceiling
- [WIKI-SPLIT] https://en.wikipedia.org/wiki/Split-level_home

**Blogs and reviews [Rev]**
- [TH-pre] https://taylorholmes.com/2026/05/29/explaining-the-backrooms-youtube-videos-prior-to-watching-the-movie/
- [TH-11-17] https://taylorholmes.com/2026/05/30/explaining-the-backrooms-youtube-episodes-11-17/
- [TH-18-22] https://taylorholmes.com/2026/06/02/explaining-the-backrooms-youtube-episodes-18-22/
- [TH-Film] https://taylorholmes.com/2026/06/03/the-backrooms-movie-what-actually-happens-and-ending-explained/
- [GIMM] https://theghostinmymachine.com/2022/02/14/the-weird-part-of-youtube-unraveling-the-story-and-universe-of-backrooms-found-footage/
- [BARLETTA] https://a-barletta.github.io/2024/09/13/Backrooms-Found-Footage-3-Analysis.html
- [LMO] https://lastmovieoutpost.com/backrooms-kane-pixels/
- [BRM] https://backroomsmovie.com/2026/07/everything-must-go-spoiler-review/
- [NSC] https://noscoopsclub.com/2026/07/03/decoding-backrooms-everything-must-go/
- [GIGA] https://gigazine.net/gsc_news/en/20260821-backrooms-everything-must-go/
- [DREAD] https://www.dreadcentral.com/streaming-home-video/585773/backrooms-everything-must-go-bonus-footage-is-now-streaming-free-on-youtube/
- [MUSE] https://musingsofamiddleagedgeek.blog/2026/10/07/backrooms-2026-explores-other-dimensions-of-horror/

**Production design and cinematography**
- [WRAP-PD] https://www.thewrap.com/industry-news/awards/backrooms-production-designer-danny-vermette-interview/
- [DEZEEN] https://www.dezeen.com/2026/05/29/backrooms-production-design-danny-vermette-interview/
- [GALERIE] https://galeriemagazine.com/how-horror-hit-backrooms-terrorizes-viewers-with-design/
- [WMAG] https://www.wmagazine.com/culture/backrooms-a24-movie-set-design-details-interview
- [MPA-PD] https://www.motionpictures.org/2026/06/how-production-designer-danny-vermette-made-backrooms-real-portals-platforms-practical-terror/
- [ASC] https://theasc.com/article/backrooms-cinematography-cox/ (extract only)
- Consulted, not cited above:
  - [SHOTDECK] https://community.shotdeck.com/articles/an-interview-with-backrooms-cinematographer-jeremy-cox/
  - [FANGORIA] https://www.fangoria.com/director-kane-parsons-bizarre-backrooms-interview/

**Extract only**
- [KYM] https://knowyourmeme.com/memes/the-backrooms-found-footage
- [TVT] https://tvtropes.org/pmwiki/pmwiki.php/WebVideo/KanePixelsTheBackrooms
- [TVT-film] https://tvtropes.org/pmwiki/pmwiki.php/NightmareFuel/Backrooms
- [IMDb3] https://www.imdb.com/title/tt32151211/plotsummary/ (a direct load returned 403)
- [X-fan] https://x.com/KaneHypeGuy/status/2065878118125142106
- [AA] https://async-archives.fandom.com/wiki/Pitfalls
- [KW-T1b] https://kgeroerg0ogrkreog34grerg.fandom.com/wiki/The_Backrooms_(Found_Footage)/Transcript

**[KW Page]** means `https://kane-pixels-backrooms.fandom.com/wiki/<Page>`, read through search extracts
only. "[KW FF1/FF2/FF3/Pitfalls Transcript]" means the `…/Transcript` page of that episode.

| Group | Pages |
|---|---|
| Found Footage #1 | The_Backrooms_(Found_Footage)/Transcript, Kane_Pixels_(character), The_Lifeform, Ladder_Room, The_Wall_Drawings (also `kanepixelsbackrooms.fandom.com/wiki/The_Wall_Writing`), Staircase_Room, Empty_Gallery_Area |
| Found Footage #2 | Household_Area, Found_Footage_2, Found_Footage_2/Transcript, Tiled_Pool_Area |
| Found Footage #3 | Found_Footage_3/Transcript, Ravi's_House, Classroom_Area, Creaky_Residence, Furniture_Store_Room, Still_Life_Area, Playroom_Area, Speaker_Room, Foreign_Music_Area, Recording_Studio, Old_Living_Room, Old_Attic, Maintenance_Area, Conference_Office_Area, The_Green_Light, Found_Footage_3_Father |
| Division 14 | Room_14D, Room_14D-22A, The_Red_Neighborhood, Inverted_Traffic_Signs, Pitfalls, Pitfalls/Transcript, Marvin_E._Leigh, Path_14, Division_14, Reunion, Mark_Blume, Static_Dead_End_(room) |
| Everything Must Go | Kelowna_Branch, KLWNA_Outpost |
| Async and the Main Chamber | Main_Chamber, Motion_Detected, Threshold_Outpost, The_Complex, Peter_Tench, Cottage-Forest_Area |
| Film | Christmas_Area, Throne_Room, CCTV-Monitored_Room, Piled_Laundry_Area, The_Vertigo_Room, Clark |
| Index | Category:The_Backrooms:_Locations |

### 7.3 Structure and pacing (S1–S51)
"[ext]" marks extract-only sources.

**AI directors and stalker AI**
- S1 Valve, Booth, GDC 2009: https://cdn.fastly.steamstatic.com/apps/valve/2009/ai_systems_of_l4d_mike_booth.pdf
- S2 https://www.gamedeveloper.com/design/the-perfect-organism-the-ai-of-alien-isolation
- S3 https://gamedeveloper.com/design/game-design-deep-dive-the-save-system-of-i-alien-isolation-i-
- S4 https://www.gamedeveloper.com/design/fear-in-unpredictability-i-alien-isolation-i-s-brand-of-survival-horror
- S5 https://www.pcgamesn.com/alien-isolation/runtime
- S6 [ext] https://www.nme.com/features/alien-isolation-is-a-too-perfect-organism-3337829

**Frictional and Amnesia**
- S7 https://gamingbolt.com/amnesia-the-bunker-interview-semi-open-world-structure-stalker-and-more
- S8 https://superjumpmagazine.com/the-making-of-amnesia-the-bunker
- S9 https://www.escapistmagazine.com/amnesia-the-bunkers-monster-used-to-be-an-even-bigger-nightmare/
- S10 https://en.wikipedia.org/wiki/Amnesia:_The_Bunker
- S11 https://frictionalgames.blogspot.com/2019/10/9-years-9-lessons-on-horror.html
- S12 https://frictionalgames.blogspot.com/2012/04/10-ways-to-evolve-horror-games.html
- S13 https://gamedeveloper.com/design/-quot-try-to-set-the-night-on-fire-quot-amnesia-the-dark-descent-analysis
- S14 [ext] https://www.trueachievements.com/game/Amnesia-Collection/walkthrough/2

**Encounters, chases and Outlast**
- S15 https://www.gamedeveloper.com/design/the-enduring-horror-of-monster-encounters-in-saturnalia
- S16 https://www.gamedeveloper.com/audio/the-art-of-the-chase-level-design-and-player-orientation-in-i-outlast-2-i-
- S17 https://gamedeveloper.com/design/horror-in-the-making-how-red-barrels-outlasted-i-outlast-i-
- S18 https://gameinformer.com/games/outlast/b/pc/archive/2013/09/06/red-barrels-delivers-an-endurance-test-in-terror.aspx
- S19 https://en.wikipedia.org/wiki/Outlast

**RE7, Silent Hill 2, P.T., The Exit 8**
- S20 https://en.wikipedia.org/wiki/Resident_Evil_7:_Biohazard
- S21 [ext] https://primagames.com/tips/resident-evil-7-how-solve-happy-birthday-tape-out-dessert-trophy
- S22 https://en.wikipedia.org/wiki/Silent_Hill_2 ; https://en.wikipedia.org/wiki/Pyramid_Head
- S23 https://www.gosugamers.net/entertainment/news/77521-halloween-gaming-an-ode-to-silent-hill-s-unsung-hero-creepy-radio-static
- S24 https://en.wikipedia.org/wiki/P.T._(video_game)
- S25 [ext] https://www.gamespark.jp/article/2014/08/14/50817.html
- S26 https://www.cgmagonline.com/articles/columns/p-t-brings-value-to-short-horror/
- S27 https://en.wikipedia.org/wiki/The_Exit_8

**Other games**
- S28 https://en.wikipedia.org/wiki/Visage_(video_game)
- S29 https://en.wikipedia.org/wiki/Iron_Lung_(video_game) ; https://www.gog.com/en/game/iron_lung
- S30 https://en.wikipedia.org/wiki/Firewatch
- S31 https://en.wikipedia.org/wiki/Gone_Home
- S31b https://www.pcgamesn.com/indie/interview-fullbrights-steve-gaynor-what-made-gone-home-work
- S32 [ext] https://www.inverse.com/gaming/still-wakes-the-deep-review ; https://dotesports.com/?p=1258512 ; https://www.gamereactor.eu/still-wakes-the-deep-1401193/

**Backrooms games and POOLS**
- S33 https://store.steampowered.com/app/1985930
- S33b https://www.gamegrin.com/reviews/the-backrooms-1998-found-footage-backroom-survival-horror-game-review
- S34 https://store.steampowered.com/app/1987080/
- S35 https://store.steampowered.com/app/1943950/
- S35b [ext] https://www.dekudeals.com/items/escape-the-backrooms
- S35c https://www.pushsquare.com/reviews/ps5/escape-the-backrooms
- S36 [ext] https://store.steampowered.com/app/1511670
- S37 [ext] https://en.wikipedia.org/wiki/Pools_(video_game) ; https://www.gamespew.com/2024/04/pools-review-a-liminal-hidden-gem/ ; https://cdn.gamegrin.com/reviews/pools-review

**Kane's pacing**
- S38 https://borisfx.com/blog/aotc/art-of-the-cut-backrooms/
- S39 [ext] https://techradar.com/streaming/entertainment/backrooms-review-a24s-liminal-horror-is-the-perfect-adaptation-of-the-creepypasta-and-die-hard-fans-will-adore-it ; https://www.34st.com/article/2026/06/backrooms-a24-creepypasta-kaneparsons

**Psychology, film statistics and design craft**
- S40 https://www.bps.org.uk/research-digest/not-too-scary-not-too-tame
- S41 https://gamedeveloper.com/design/scary-game-findings-a-study-of-horror-games-and-their-players
- S42 https://wheresthejump.com/do-modern-horror-movies-contain-more-jump-scares-than-older-movies/
- S42b https://www.viget.com/articles/behind-the-jumpscare-the-spooky-statistics-in-horror-movie-rankings
- S43 https://gamefroot-developer.gitbooks.io/jesse-schell-the-art-of-game-design-lenses-1-to-1/content/061.html
- S44 https://gamedeveloper.com/design/10-horror-game-design-tips
- S45 https://gamedev.net/articles/game-design/game-design-and-theory/taking-slender-apart-an-introduction-to-horror-games-r3030/
- S46 https://gamedeveloper.com/design/fright-lessons-creating-a-nemesis-in-i-the-coma-cutting-class-i-
- S48 https://gdcvault.com/play/1027206/contactUs (as recorded by the pacing pass; not cited above)
- S49 [ext] https://www.gamesradar.com/games/fallout/fallout-co-creator-tim-cain-says-leaving-some-mystery-and-undeveloped-lore-in-games-is-important-so-players-are-keen-to-play-follow-ups-and-sequels-if-you-tell-everything-players-will-want-nothing ; https://thetab.com/filmshrine/2026/05/29/why-kane-parsons-refuses-to-shut-down-your-backrooms-theories-interview/
- S51 [ext] https://www.newpages.com/blog/writing-prompts/writing-voice-mimicry-guide/

### 7.4 Engine, pipeline and platform (T1–T13)
**MDN**
- T1 WebGL best practices: https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API/WebGL_best_practices
- T2 AudioBuffer: https://developer.mozilla.org/en-US/docs/Web/API/AudioBuffer
- T3 createImageBitmap: https://developer.mozilla.org/en-US/docs/Web/API/Window/createImageBitmap
- T4 ImageBitmap.close: https://developer.mozilla.org/en-US/docs/Web/API/ImageBitmap/close

**Google, Vite and three.js**
- T5 Google, WebP: https://developers.google.com/speed/webp
- T6 Google, WebP compression: https://developers.google.com/speed/webp/docs/compression
- T7 Vite, features (workers): https://vite.dev/guide/features
- T8 three.js forum, disposing objects (2019, r102): https://discourse.threejs.org/t/dispose-things-correctly-in-three-js/6534

**Cycles source**
- T9 `integrator.cpp` (adaptive sampling is not switched off for baking):
  https://projects.blender.org/blender/blender/raw/branch/blender-v4.5-release/intern/cycles/scene/integrator.cpp
- T10 `sync.cpp` (consulted):
  https://projects.blender.org/blender/blender/raw/branch/blender-v4.5-release/intern/cycles/blender/sync.cpp

**Wikipedia**
- T11 God of War (2018): https://en.wikipedia.org/wiki/God_of_War_(2018_video_game)
- T12 Loading screen: https://en.wikipedia.org/wiki/Loading_screen

**T13 Local sources**
- three.js r187 in `node_modules/three/`:
  - `src/loaders/ImageBitmapLoader.js`;
  - `src/renderers/WebGLRenderer.js` (`initTexture`, `compileAsync`);
  - `src/renderers/webgl/WebGLTextures.js` (`texStorage2D`);
  - `src/textures/Texture.js`;
  - `examples/jsm/libs/meshopt_decoder.module.js`;
  - `examples/jsm/loaders/GLTFLoader.js` (`EXT_texture_webp`).
- Blender 4.5.17's setting descriptions, printed by the scratch `scaling/rna.py`.
