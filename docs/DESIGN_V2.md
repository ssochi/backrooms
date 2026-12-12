# BACKROOMS — LOST TAPE · Tape 1, full length (design v2)

> v1 was a 10–15 minute chapter in one yellow maze. v2 keeps its look and
> camcorder, fixes what playing it showed, and grows the tape to about
> **95–110 minutes** for a first-time player: a real-world prologue and five
> areas, about 45 distinct spaces, 12 major set pieces.
>
> Inputs: `RESEARCH.md` (v1 canon), `RESEARCH_V2.md` (Level 0 variants, horror
> craft, wayfinding, dark rendering, geometry), `RESEARCH_EXPANSION.md` (Kane's
> area chains, long-form pacing, scaling tech). Section numbers in [brackets]
> point at those reports.
>
> 中文摘要：第一盘录像带扩展到约 95–110 分钟：现实世界序章 + 五个区域，约 45 个
> 不同空间、12 个大场面。修复：通道太窄、暗处画面和漏光、恐怖生硬、单调无记忆点；
> 加入 K 版的变体空间（厨房、电视、白色走廊、楼梯间、泳池、深坑房……）、
> 声音和光的引导（电视一直在播）、会自己行动的怪物和"导演"节奏系统。

---

## 0. What the player told us, and the answer

| # | Feedback | Answer in v2 |
|---|---|---|
| 1 | Door-like passages are too narrow, everywhere | An opening hierarchy. Main routes open 2.1–3.6 m or are simply wall ends; side rooms 1.5 m; 0.9 m doors only as named features; 0.45 m cracks are rare, authored escape set pieces. The generator's 0.15 m wall-end overhang (which turned every 1.2 m gap into a 0.9 m slot) is gone. [V2 geometry; V2 Kane §3] |
| 2 | Low light looks terrible; light leaks are obvious | Fixed in v1.1 (AGC ceiling +18 dB, real sensor-noise model, fog that fades to black, light-state field that cannot bleed under walls or keep light in a blackout). v2 adds: every dark space has a motivated practical light (EXIT sign, TV, work lamp, dropped flashlight); the camera lamp is the core dark-space tool. [V2 dark rendering] |
| 3 | The horror is stiff | No floor triggers, stingers, heartbeat or UI hints in scares. A pacing **director** (calm → unease → contact → aftermath), a **systemic stalker** that exists between scenes, honest physical tells, encounters timed to where you look, a capture that changes the world instead of replaying it. [V2 horror] |
| 4 | Kane's Level 0 has variants (a kitchen inside it…) | Districts with their own wallpaper, floor, light and sound; set pieces drawn from Kane's vocabulary but built as our own: half-kitchen nook, TV beacon, half-wall halls, wet rooms, white gallery, staircase room, household rooms, tiled pool, pit room, offices with a red window, the store copy. [V2 Kane; EXP §3] |
| 5 | Monotonous; needs landmarks and guidance beyond arrows; a TV that keeps playing | A guidance **relay** (line → sound → light), sound beacons that travel along the halls, not through walls (TV, radio, phone, fridge, drips), landmarks at decision points, wall maps you read with the zoom. The red line stays the spine of the whole tape. [V2 wayfinding] |
| 6 | Study Kane's Backrooms first | Three research passes (v1, v2, expansion). |
| — | One tape must hold ≥ 10× the content | ~100 min median first play (v1 ≈ 10 min); bot critical path 25–35 min (v1 ≈ 3 min). [EXP pacing] |

---

## 1. Pillars

1. **It must look real through the camcorder.** Unchanged. Baked GI, scanned
   CC0 materials and models, correct scale, an accurate camcorder + VHS chain.
2. **Dread over difficulty.** Long quiet stretches; rare, strong scares; every
   threat has an escape the player has already seen. Failure changes the
   world, it does not replay it.
3. **Found footage, all the way.** No HUD. Every sound and every glitch has a
   cause the camera could have recorded.
4. **A building built by people.** Kane's rule: oddities are the builders'
   mistakes (a hallway slightly too narrow, a kitchen with no stove), not
   non-euclidean tricks. Plain yellow stays dominant; variants are islands.
5. **Runs in a browser** on ordinary laptops, inside a sandboxed frame.

---

## 2. Story

### 2.1 What happened (the solvable layer)

- **1994.** Theo Lindqvist, night stock clerk at Halvorsen Home Furnishings,
  goes missing from the store's basement. The police find nothing.
- **Spring 1995.** His sister **Marta ("M.")** and her friend **Dan Okoye**, both
  cave divers, come back to the basement at night with gear: two spools of
  red line, a camcorder on a tripod, radios, a portable TV/VCR to review tapes,
  battery packs. They find the soft spot in the wall and go through on purpose.
  They camp, mark where they land with blue tape, and run line like divers do.
- They learn the place by losing things: Dan's camcorder, a radio, then Dan.
  Marta goes after him. Their notes, tapes, line and camps are what the player
  follows. Marta's last tape is in the store copy at the very end.
- **November 1996.** The store is closing down. **You** (a film student; the
  tape's owner, never named on camera) go in after hours to film it empty for
  a class project, because your mother worked there. You back into the
  basement wall and fall through it.
- **March 1997.** The tape is found in a stairwell bricked over since 1981.

### 2.2 The three layers of mystery [EXP pacing §2.3]

1. **The expedition** — fully solvable by the end (notes, tapes, camps, the
   line, Marta's voice).
2. **The tall one's rules** — taught in the world, each 2–10 minutes *before*
   it is tested, never all at once (v1's camp note front-loaded everything).
3. **What the place is** — never explained.

### 2.3 Voice and documents

- Notes keep the v1 voice (`WRITING.md`): tired, practical, misspelt, crossed
  out, no exposition, no lore dumps. Each note names the next landmark.
- Tapes carry almost no dialogue. All audio is downloaded recordings, never
  generated: voices are short CC0 lines ("hello?", "help", "over here",
  breathing, a scream). The tapes are told in pictures: rendered in-engine
  from scripted cameras through the real level, so they always match it.
- Wall maps are marker drawings on wallpaper, read with the zoom.
- **Counts:** 26 documents (notes, cards, a logbook, a whiteboard, wall
  writing), 6 tapes (2 played on TVs in the world, 2 found as cassettes and
  watched on a camp TV/VCR, 2 heard only), 4 wall maps.

---

## 3. The tape, end to end

Times are for a median first play. The director (§5) moves beats by ±3 min.
"Mark" = a rewind point (checkpoint). "Rest" = a space the tall one cannot
enter (reached through a gap) with a steady safe sound.

| Area | Minutes | Spaces | Set pieces |
|---|---|---|---|
| **P · The store** (real world) | 0–4 | showroom, stockroom basement | the fall |
| **A1 · The lobby** (Level 0, wraps) | 4–36 | pillar hall, lobby rooms, camp, long halls, wet rooms, kitchen, dark rooms, white exit pocket | first sighting; rope cut; blackout & chase 1 |
| **A2 · The stairwell** | 36–55 | fire stair, arrow halls, writing room, staircase room, white gallery, false fire exit | the charge & the drop; the lying exit |
| **A3 · The house** | 55–74 | furnished rooms, keyhole door, household, nest, tiled pool | the nest; the pool escape |
| **A4 · The pits** | 74–92 | pillar array, pit room, offices with the red window, warped room | the fall into pit 9; the rope pull |
| **A5 · The copy** | 92–107 | sign wall, the store copy (dark), the exit | Marta's voice; the final chase; the exit |

Areas join with Kane's connectors [EXP §2.1]: a fall, a fire door, a drop
through a hole, a gap, a chute. Each join is a one-way load point dressed as a
physical event (the tape glitches only when something physical happens).

### P · The store (0–4 min) — "Normality"
- **Space.** Halvorsen Home Furnishings after close: showroom (grey-blue
  carpet, display furniture under dust sheets, our own "CLOSING DOWN — LAST
  DAYS" signs), stairs to the stockroom basement (concrete, steel shelving,
  boxes, one buzzing tube).
- **Plays.** Teaches look, walk, zoom (frame shots for the project), lamp (the
  basement tube dies). A radio in the office plays. In the basement the wall
  has a soft seam lit faintly yellow from inside. Backing up for a wider shot,
  you fall through it: picture tears, black, the hum.
- **Build.** Finite map, 2 small modules, Poly Haven furniture under cloth.
  The same sign and furniture reappear in A5, wrong.

### A1 · The lobby (4–36 min) — Level 0, rebuilt
One 115 m wrap-around map, now laid out as districts [V2 wayfinding §5]:

| District | Look | Sound | Landmark |
|---|---|---|---|
| Pillar hall (spawn) | base yellow, brightest, cruciform pillars | full hum | blue tape square; tally marks on a pillar |
| Lobby rooms | yellow; wide openings; partition stubs | hum | a lone couch; a stopped wall clock |
| Expedition camp | blue tarp, white work-lamp pool | radio loop | camp, wall map 1 |
| Long halls | chevron "classic" paper, wood baseboard, half-height walls with wood cap, warmer dimmer tubes | ballast buzz at another pitch | rope round a pillar; the sighting hall |
| Wet rooms | darker carpet, tide-marked tiles, buckets | drips, squelching steps | collapsed tile over a puddle |
| Kitchen pocket | linoleum, cabinets with a hood but no stove, stretched chairs | TV programme, fridge cycle | **the TV** |
| Dark rooms | white drywall, black base, epoxy floor, fallen tiles | silence, ticking | retroreflective arrows; the red crack |
| Exit pocket | white walls | phone ringing | EXIT sign, fire door |

**Route and beats**
1. **Wake (B0).** On a blue tape square in the pillar hall. When the camera
   comes up, the frame looks down the longest pillar vista at the camp's work
   lamp; the camp radio is already audible. No entity.
2. **Lobby (B1).** Follow the radio. Wide rooms, a couch alone in a room, a
   kitchen-like insert (two cabinets, no stove). One innocent anomaly (a
   panel humming at the wrong pitch). A phone rings somewhere and stops when
   you get close (it is in the exit pocket; you will not reach it yet).
3. **Camp (B2) · Mark.** Marta's camp note, **rewritten vague**: follow the
   line; Dan went ahead; one rule only ("if someone calls you, don't
   answer"). Wall map 1 drawn on the wallpaper: LINE → "TV / kitchen",
   hatched "DARK", "DOOR?". The rope spool; a battery pack. The TV/VCR here is
   dead (it needs a tape; Dan took the tape — it plays in the kitchen).
4. **Long halls (B3–B4).** The rope runs 60–80 m through the long-halls
   district, taped at doorways, round a pillar, over a chair. Direction clips
   numbered D-1…D-6 (divers' habit); two clips = a branch to a cache room
   (battery, note). After ≥ 45 s on the line: a distant howl from the line's
   far end; later the **rope tug** (a segment ahead jerks toward the far end).
   **First sighting** at the longest straight: it steps out of a side opening
   20 m away, stands, lights sag around it, and walks off toward the cut.
5. **The cut (B5) · Mark.** The line ends, chewed. An orange extension cord
   runs from a live outlet here, taped down, toward the TV sound.
6. **Wet rooms → kitchen (B6) · Rest 1.** Drips mark the district; your own
   wet footprints mark where you've been. The kitchen pocket: the TV on a cart
   is playing **Dan's tape (T2)**: his footage of the route ahead (kitchen →
   a hall with a chair → white rooms → a red slit of light in a wall), his
   breathing, his "hello?" into the dark. It ends with something tall in his
   frame and a blue NO SIGNAL. Note on the fridge (Marta): "door's past the
   dark. look for the red light".
7. **Blackout (B7).** Leaving the kitchen into the dark-rooms district, the
   lights die in a wave that travels toward you; the panel above you goes last;
   1–2 s of silence. The TV keeps playing behind you (Backrooms power needs no
   supply). The lamp is now the tool; Dan's floor arrows are retroreflective
   and only show in its beam. The tall one is now **stage 2** (stalks, mimics,
   hunts).
8. **Stalked (B8) · Mark after the first close call.** Menace-gauged: a
   mimic "hello?" (Dan's exact clip from the TV) from a dead-end room;
   footsteps in a parallel corridor; maybe a near miss if you stand still in
   the dark with the lamp off. If it detects you: **chase 1**, escape through
   the red crack (light behind it) which it cannot fit through. It reaches
   through after you.
9. **Exit pocket (B9).** A white corridor, the EXIT sign lit red, the phone
   ringing 2 s on / 4 s off; it stops when you touch the push bar. The fire
   door's maglock let go in the blackout. The door opens onto a concrete
   stairwell going **down**. (Kane's lesson: the exit lies.)

### A2 · The stairwell (36–55 min)
1. **Fire stair.** Two flights of painted concrete, caged bulkhead lights, a
   landing door. Relief: a new acoustic (hard steps, long reverb). The bottom
   door opens into yellow rooms again — a different, dimmer sector.
2. **Arrow halls.** Arrows scratched into the wallpaper by someone before the
   expedition (not Dan; different hand) lead through 40–60 m of rooms.
3. **Writing room.** A wide room, 10 × 12 m, walls covered in marker and
   scratched writing (our own phrases, Kane's imperative register: "IT LEARNS
   YOUR VOICE", "DON'T ANSWER", "COUNT THE LIGHTS", "I WAS HERE FIRST"), a
   drawn window with a sun. The hum ducks out while you read. A roar behind;
   the **charge** across the open room; the only way out is the jagged hole
   in the floor you walked past (seeded on the way in). **Set piece.**
4. **Staircase room · Rest 2.** You drop into a dark, home-like basement: one
   lit staircase, dim doorways, a light switch that works (one bulb). No hum.
   A cassette on a shelf (**T3**: Marta's, audio only: her breathing, line
   reeling, "Dan?" — the real voice, never repeated by the mimic until A5).
5. **White gallery.** Up the stairs: white walls, oak floor, long cool linear
   lights, a courtyard behind windows you cannot enter. Palette flip;
   relief. Marta's second camp: a logbook, a battery, wall map 2 (gallery and
   "FIRE EXIT ← don't").
6. **False fire exit.** "FIRE EXIT — KEEP CLEAR". Concrete stair up, a door…
   back into yellow, a sector you have never seen. Turning a corner, a chair
   comes flying past (the tall one acting on the world). A gap → A3.

### A3 · The house (55–74 min) — as built (zone `house`, `src/game/house.js`)
0. **Crawl.** The split at the end of the gallery's yellow rooms lets you out
   into a low panelled crawl under one bare bulb; it opens into yellow rooms.
1. **Furnished rooms (F1–F5).** Five yellow rooms in a row that get more
   domestic as you go: a lamp plugged into the wall and on (F2); a rug and an
   armchair turned to face a corner (F3); a TV on a stand, armchair, sideboard,
   wall clock and floor lamp (F4); a doormat (F5). Side rooms hold odd single
   things (a kitchen chair facing the wall, a lamp, a rug). **The TV:** once
   you have been in F4 and are 5–14 m away with the set off screen, it comes
   on by itself (static, its light on the walls); look at it from inside the
   room and it is off again. The grandfather clock's tick carries this far
   (beacon, 48 m) and pulls you on.
2. **The brown door.** A locked panelled door in F5's south wall. E at the
   keyhole: you bend down and look through (keyhole mask, narrow lens) into a
   pale hall with a short brown stair. The first look: a light comes on at the
   top, seven footsteps come down, a door shuts, the light goes out. In front
   of it, a **jagged hole** in the floor (torn carpet, snapped joists, water
   somewhere below). While it is asleep the hole is only a hole.
3. **Household.** A doorway in the yellow rooms' east wall opens into a front
   hall (oak boards, beige walls, a sideboard, a light switch), then a big
   living room (3.5 m ceiling, beige carpet) with a **split level**: four steps
   up to an oak platform behind a white banister. Bookshelves along the north
   wall, a reading chair, a sofa and armchair round a rug and a second TV, the
   **grandfather clock** on the platform. Small round ceiling lights, most of
   them off, one flickering. A **drag trail** runs from the doorway across
   the room, up the steps and along the upper hall.
4. **The nest · Set piece.** The last room, a step up off the upper hall.
   Black growth in the south-west corner, up the walls, along the ceiling.
   The tall one asleep, folded into that corner, breathing (a long breath
   every 4–5 s). Marta's pack where the trail ends: at the top of it, a page
   torn out of a book (flyleaf note, "don't wake it up"). Her headlamp on the
   floor, still on, pointed at it; a camcorder on a tripod pointed at it; a
   rope spool; a portrait with the faces rubbed out. **It wakes** if your
   light is on it from within 8.5 m for 1.7 s, if you run within 12 m of it,
   or when the clock strikes after you have left the nest (or a minute after
   you first saw it): 2.4 s later it is up, knocks the headlamp aside,
   screams, and comes.
5. **The chase back.** Down the steps, through the front hall, back through
   the yellow rooms to the hole by the brown door: now you fall through it.
6. **Tiled pool · Mark.** Green murk, then you surface standing in water to
   the chest. A white-tiled hall (deck 3 m below the house, basin 1.2 m
   deeper, shallow steps at the west end, a ladder at each long side),
   24 recessed lights (two dead) and six underwater lights. **Water slows
   you** (to about 40 % in deep water, no running past waist depth, no
   crouching). 4.5–6 s after you land it drops through the same hole in the
   ceiling, stands up in the water and comes. The way out is an alcove in the
   east wall: a rung ladder under a bulb, up into a narrow service passage;
   at its end a split in the wall with yellow light behind it (→ A4,
   connector `house_pits`).
7. **Failure.** The first time it reaches you here it knocks you down and
   walks off (in the pool it comes back 16–24 s later if you are still in the
   water); after that, a catch rewinds to the last checkpoint (house,
   household, where you were when it woke, pool, passage). The Director keeps
   its own scares out of the crawl, the nest, the pool and the passage.

### A4 · The pits (74–92 min) — as built (zone `pits`, `src/game/pits.js`)
Zone 76.8 × 76.8 m (`tools/zones/pits.py`). Levels never overlap in plan (2D
collision): vestibule, pillar hall, pit room and warped room at y = 0 in the
north half; the offices and the street at y = −6 in the south half; the chute
and the haul are sequences, not places. Entered from the house's passage end
through connector `house_pits` (the house prefetches the zone on the climb out
of the pool and swaps it in while the picture is black).

1. **Vestibule** (x 2.4–7.2, z 4.8–8.4): a small lit room; the split you came
   through is a hand wide in its west wall. It opens east onto the dark.
2. **Pillar hall** (x 7.2–40.8, z 2.4–31.2; ceiling 3.0). Square papered
   pillars on a 4.8 m grid (one missing, some 1.2 wide). Nearly all of it is
   dark: three tubes still burn far off and one flickers. **Guidance:** the
   expedition's green glow sticks on the floor (some dimmer than others), a
   short false branch that ends at her dropped glove and a spare battery.
   **Fear:** footsteps among the pillars that keep pace with yours, off to one
   side, and stop when you stop (the first 28 s in the hall); at the trigger
   halfway, something tall stands between two pillars at the edge of the light,
   facing you; once you have seen it (or come within 7 m, or 10 s pass) it
   steps behind a pillar and is gone. Nothing comes.
3. **Boarded doorway** (x 40.8, z 18.6–19.8): boards nailed across it, the
   bottom one gone. Coming up to it you go down on hands and knees (any cell
   marked CROUCH in the move raster lowers the eye to 0.45 m) and under. The
   tall one does not fit.
4. **Pit room** (x 40.8–60, z 9.6–28.8). Lit, humming. The floor is a grid of
   7 × 9 square pits (1.8 × 1.85 m, 3.4 m deep), 0.3 m of floor between them
   (too narrow to walk), five islands, floor tape and marker numbers. The
   expedition's walkway: pairs of scaffold boards over six pits, zigzagging
   between the islands; a work lamp, a rope spool and a flight case at its
   start. Across the room the green door, light at its cracks, and Marta's red
   rope tied to a filing cabinet and over the edge of pit 12. Now and then a
   phone rings once, far down one of the pits. On the board over **pit 9** you
   look down as it flexes and creaks; it snaps.
5. **The chute** (sequence, 6 s): black, scraping, a second slide, a hard
   landing on carpet tiles in a supply closet in the offices' north-east corner.
6. **Offices · Rest 3** (x 2.4–31.2, z 40.8–60, y −6; ceiling 2.7). Grey-blue
   carpet tiles, five cubicle pods, private offices with CRT desks and filing
   cabinets, a copier, a water cooler, plants. At the chute's foot her rope
   comes down out of the dark with an old suitcase tied to it as a weight: in
   it her note and her last cassette (**T4**). The rope creaks and takes a
   little weight, then nothing. **Guidance:** a desk phone rings; within 3 m in
   sight of it, it stops and the next one starts further on (four in a row),
   the last by **Marta's whiteboard** (wall map 3: the hall, her sticks, the
   pits, the offices, the street; "rope = mine / can't climb it", "the house
   across the street is NOT THEM"). A long window wall with glass doors looks
   out onto the street.
7. **The street** (x 2.4–40.8, z 60–76.8, y −6). Indoors and wrong:
   pavements and kerbs, asphalt, three house fronts, sodium street lamps gone
   red (one out), a sky that is a dark red self-lit ceiling, red haze (zone
   atmos area). Nothing moves. **The lure:** a few seconds after you step back
   from the board, voices from the middle house ("hello?", "help") every 7–11
   s; its door stands open onto a short dark hall. On the porch the voice once
   more, right in front of you; 1.5 s later it is standing in the hall; 0.8 s
   after that it comes. **Set-piece chase:** back across the street, through
   the glass doors, through the cubicles (every phone ringing at once) to the
   closet and the rope. E on the rope: it goes taut, you are dragged into the
   chute as its hand comes through behind you, and pulled up in the dark by
   something you never see. (Never going: it stops calling after 80 s and
   comes out looking. Never reading the board: the calling starts after 150 s
   on the floor anyway. Pulling the rope before then: two tries hurry it.)
8. **Far landing → warped room** (x 60–74.4, z 7.2–31.2): you come up out of
   pit 12 onto the far side, by the green door, which now opens (pushed, it
   swings away into the room beyond). A room that went wrong: the same
   wallpaper stretched sideways, a ceiling that rises and slopes, a hill of
   carpet with one white plastic chair on top, a sofa and a kitchen chair half
   sunk into the walls, a sideboard sunk into the floor, a bulb on a long flex.
   A screech from somewhere behind the walls a few seconds after you enter. A
   wall vent, its grille taken off and leant against the wall beside it: crawl
   in → A5 (connector `pits_copy`).

Checkpoints: vestibule, hall, pit room, offices, the street (where the lure
sprang), far landing, warped room. Rooms' reverb: hall and pit room `ir_hall`,
offices `ir_office`, closet `ir_cellar`, the street its own `acoustic` area.

### A5 · The copy (92–107 min) — finale — as built (zone `copy`, `src/game/copy.js`)
Zone 57.6 × 57.6 m (`tools/zones/copy.py`; props in `src/world/copyprops.js`),
one level (y = 0) except the stair down. Entered from the warped room's vent
through connector `pits_copy`: the pits prefetch the zone once the rope has
hauled you up, and the vent crawl's end swaps it in in the dark. You arrive
still on hands and knees.

1. **The duct** (x 0.6–12, z 3.85–9.6; 0.6 m high, 0.7 wide, two dog-legs).
   Every cell is CROUCH (eye 0.45 m); galvanised steel, the camera light the
   only light. The duct pops and ticks every few seconds; halfway something
   knocks on it from outside, twice. Ahead, faint, the jingle. The grille at
   the end is loose: E pushes it out, it tips over and clangs onto carpet.
2. **Sign room · Rest 4** (x 12–31.2, z 4.8–14.4; lit, two tubes flicker).
   24 identical CLOSING DOWN A-boards in four rows, all facing the duct;
   posters of the same sign every 1.2 m along both walls; two boards sunk to
   their hinges in the carpet. One board stands alone in the aisle facing the
   other way; once you are past it and not looking, it has turned to face you
   (a scrape). The jingle is behind the east wall; one drywall sheet there is
   loose: one side has come away from the wall and blue light spills round it
   (the two tubes beside it are dead). E: you push it, it swings flat and
   falls away into the dark beyond.
3. **The store copy** (x 31.2–56.4, z 1.2–34.8; ceiling 3.0; blue-grey haze).
   The prologue's showroom made by something that never saw it lit:
   dust-sheeted sofas, armchairs, tables and dressers, some sunk into the
   floor; the checkout counter in the middle of the floor facing the wall;
   papered windows; glass doors opening onto brick. **Beacon:** a TV on a cart
   plays the store's advert (drawn in-engine: HALVORSEN HOME FURNISHINGS, the
   closing-down banner, a sofa and its price, 40–70% OFF, LAST DAYS) over and
   over; its flicker is most of the light. Marta's radio hisses on a sheeted
   table beside it, her last note by it ("if you hear me on it, that's me. if
   you hear me anywhere else it isn't"; the crack, the phone, the fire door).
4. **The radio.** Within 2.8 m of it in sight (or E) it tunes and finds her:
   four lines in her voice through the radio's band (the only time she is
   filtered like that). Static; it dies. Then, from the dark by the shelving
   at the back, the same voice unfiltered, with her old words. The TV whines
   and goes black. The line of tubes still burning along the cross aisle goes
   out one after another, the far end first, towards you; the hum goes with
   them. Footsteps. At 30 s it comes: it appears 10–16 m off where you are not
   looking (behind you, or round the shelving), never nearer the crack than
   you are, and walks to where you are; when it sees you, the scream, the
   chase, and you run the right way. A phone starts ringing behind the back
   wall.
5. **Final chase · Set piece.** The ring of shelving loops (you can run round
   and round the island: back to back with hardboard between and stock on the
   decks, it blocks sight both ways). The way out is the crack in the back
   wall next to the locked staff door, a hole broken through the board between
   two studs: wide enough for you, not for it. Its arm comes
   through after you; it screams and gives up. The first time it catches you,
   you come to where you fell; after that, at the last checkpoint. Either way
   it comes looking again 9–13 s later until you are through.
6. **Back corridor** (x 42–49.2, z 34.8–37.2): tiles, block walls, one
   bulkhead flickering. The ringing wall phone: E answers — her breathing, one
   word, a whisper, the line. The fire door with its lit EXIT sign: push bar.
7. **The exit.** A stairwell (x 49.2–56.4, z 34.8–45.6) going down two flights
   round a core to y −3, bulkheads on the landings. At the bottom the door is
   bricked up from the inside. The camera turns to it and the light comes on;
   that picture is kept (rendered into a small target). The battery warning,
   the stair lights die, the picture breaks up, black, hiss.
8. **Epilogue** (x 2.4–9.6, z 40.8–48.0, a sealed room in the same zone): a
   dim living room, an armchair, a rug, a sideboard, a lamp that is off. The
   camera sits looking at a TV on a stand that plays the tape's last picture,
   the bricked doorway, under the set's hiss. Ten seconds later the tape runs
   out: snow and static. Fade, end card.

Checkpoints: duct, sign room, store, back corridor, stair. Rooms' reverb: duct
`ir_cellar`, sign room `ir_room`, store `ir_hall`, back corridor `ir_cellar`,
stairwell `ir_stair`, epilogue `ir_room`.

### 3.1 Content budget [EXP pacing §0]

| Item | v1 | v2 |
|---|---|---|
| Distinct spaces | ~6 | ~45 |
| Major set pieces | 4 | 12 |
| Hard scares (total) | ~3 | 7–8 (≥ 5 min apart) |
| Chases | 1 | 3 authored + ≤ 2 from the director |
| Sightings | 1 | 6 |
| Mimicry events | 2 | ≤ 8 |
| Documents | 2 | 26 |
| Tapes | 0 | 6 |
| Wall maps | 0 | 4 |
| Rests | 0 | 3–4 |
| Marks | 4 | 18 |

---

## 4. Level grammar

### 4.1 Openings and walls [V2 Kane §3; V2 geometry]
- Partitions read as drywall: thinner in the look, ends finished.
- **Opening widths:** main route 2.1–3.6 m or open wall ends; side rooms 1.5 m;
  0.9 m doors only at named spots (a service door, the brown house door);
  cracks 0.45 m, at most one per ~10 min, always lit from behind and marked.
- **Real doors only at landmarks** (fire doors, the brown door, office doors).
- Half-height walls (1.1–1.2 m with a wood cap) in the long halls give
  see-over sightlines for glimpses.
- Ceiling height is a landmark tool: 2.4 m household and dark rooms, 2.75 m
  Level 0, 3.0–3.6 m gallery and pool, 4.5 m+ warped room.

### 4.2 Districts
Each district changes one palette element (wallpaper, floor, light colour),
one sound signature and has one signature landmark; its edge is a visible seam
at a doorframe or corner (a carpet-tone line, a baseboard change). The
camcorder's lagging white balance re-balancing at a light-colour edge sells
"you entered somewhere else".

### 4.3 Darkness levels
L3 ≥ 80 % fixtures on · L2 mixed · L1 practicals only · L0 lamp required.
Never pure black on screen: some motivated light is always in frame or one
turn away [V2 dark rendering].

---

## 5. Fear systems [V2 horror §3]

### 5.1 Director
Phases **CALM** (90–240 s; the first ≥ 150 s) → **UNEASE** (60–150 s; 2–4 small
actions 15–40 s apart) → **CONTACT** (≤ 60 s; one encounter) → **AFTERMATH**
(60–120 s, or 40 m of progress; nothing from the entity; lights steady).
- **Intensity** rises on noticing it (+0.30, +0.08/s while noticed ≤ 20 m), its
  sounds ≤ 15 m (+0.10), mimic calls (+0.25), the blackout wave (+0.15), chase
  start (+0.5, +0.15/s within 10 m); capture sets 1.0. Decays −0.03/s only
  when nothing is near.
- **Menace gauge** sends the entity backstage after a peak (≥ 35 m, 60–120 s).
- **Beats are opportunities, not tiles:** each authored beat has conditions
  (gaze, light, distance, phase, time since last) and an earliest/latest time;
  forced at the latest time.
- **Lost-player rule:** no progress for 150 s → no scares; the active beacon
  gets louder, a doorway's tube flickers the right way; text only after 300 s.
- **Per-area settings** (stage ceiling, relax time, ambient interval, sighting
  distance) follow [EXP pacing §5.1].

### 5.2 The tall one
- **Backstage** (simulated on the nav graph, never rendered, ≥ 25 m away by
  path, never in line of sight; hints from the director with an error radius
  of 18 m in unease, 8 m in contact, 3 m in the finale).
- **Frontstage** (physical movement only; never appears or vanishes while it
  could be seen; searches 3–5 points in a slightly wrong order).
- **Awareness** accumulates (lit, walking, 4 m → 0.6 s … 30 m → 5 s), scaled by
  lamp, darkness, running, crouching, peripheral cone; ≥ 0.45 investigate,
  ≥ 1.0 chase (stage ≥ 4) or leave (earlier stages).
- **Hearing:** running 24 m, walking 6 m, crouching 1.5 m, heavy breathing 5 m,
  lamp click 5 m, zoom motor 3 m.
- **Stage ladder** (unlocked by progress, never by captures): S0 absent
  (traces) · S1 distant (howls, hum dips) · S2 watcher (glimpses ≥ 25 m;
  leaves when filmed) · S3 voice (mimicry, parallel steps) · S4 hunter
  (investigates, chases on sight) · S5 stalker (waits ahead, peeks, turns
  lights and TVs off near you, reaches through gaps, tugs the rope) · S6
  pursuer (finale).
- **Speeds:** chasing on screen within 12 m: 3.3–3.45 m/s (≈ 0.93 of your
  sprint); up to 4.2 m/s only when far and occluded. It loses you after ≥ 4 s
  without line of sight and ≥ 10 m by path, through a crack, or after 40 s.
- **It can never pass a crack.** That rule is never broken.

### 5.3 Tells (always mean it during contact; with innocent look-alikes in calm)
1. Lights sag near it (fixtures within ~4.8 m to 50–75 %, 8–15 Hz flutter).
2. The building's air hum ducks (−6 dB within 15 m, −12 dB within 6 m).
3. Real footsteps and rattle from its real position, through the occlusion.
4. Camera interference (after the first close encounter): more sensor noise
   within 8 m, tracking jitter within 4 m, mic crackle within 2 m.
5. Autofocus hunting toward something in an "empty" dark hall.

### 5.4 Mimicry
It can only repeat what it has heard, word for word, from the same clip. The
player first hears every line as real (Dan's tape on the TV, Marta's cassette).
Fakes come from dead-end rooms, stop when you approach, have no device
crackle. Real voices come through a device, say new words, react. ≤ 8 total,
≤ 1 per 90 s outside a sequence. One break of the rule, at the climax.

### 5.5 Failure
- **First capture in an area:** knock-down, no rewind. The camera lies on its
  side filming its legs walking away; 4–6 s of black and noise; tracking damage
  for the rest of the area; you come to near the spot; the entity stays
  backstage ≥ 120 s; forced aftermath.
- **Later captures:** rewind to the last mark (the VCR idea), with the
  encounter re-rolled (position, type, ±40 % timing), noticed one-time beats
  replaced by echoes, and after 2 captures in one section an invisible assist
  (awareness −25 %, chase speed −8 %).

### 5.6 Audio and camera rules
- Removed: stingers, heartbeat loop, glitch at chase start, flicker at the
  player for a far howl, script-set fear.
- Breathing follows real exertion and real threat; one sharp inhale when the
  player first notices it in an encounter. The operator never talks.
- Glitches only for physical causes: a fall, an impact, near-field
  interference, tape damage.
- Ambience every 60–150 s from 8–12 sound types; while the entity is
  backstage within 40 m, a quarter of them come from its real position.
- 1–3 s of hum drop before every encounter.

---

## 6. Guidance [V2 wayfinding]

- **Relay:** each leg has one primary channel (line, sound, sight); hand-offs
  are story beats (rope cut: line → sound; blackout: sound → light; chase:
  light → crack). Losing a guide is itself the scare.
- **Coverage:** ≥ 1 channel on every metre of the critical path, ≥ 2 at
  decision points, all three on ≤ 20 % (no "architecture of reassurance").
  A generator report checks it.
- **Safe vs unsafe sounds:** safe guides are mechanical, continuous,
  rhythmic (radio hiss, TV programme, phone cadence, drips, fridge, clock);
  the lure is human, intermittent, from a dead end, and stops when approached.
- **Beacons travel along paths:** the audible source is placed at the last
  visible cell along the shortest path to it, with a quiet low-passed copy
  through walls; level 3–5 dB above the local hum at the edge of range, so
  "stop and listen" is the navigation verb.
- **Line grammar:** reflective band every 7.6 m that flares in the lamp,
  numbered direction clips every ~30 m, two clips = a branch ahead.
- **Landmarks** sit at decision points and are visible from ≥ 2 approaches.

---

## 7. The camcorder (additions)
- **Lamp battery:** 5–7 min of continuous light per pack; 8–10 packs in the
  tape (camps, desks, lockers; 2–3 in side rooms). Rests recharge it.
- **Zoom** is the reading tool (wall maps, the keyhole, notes on walls).
- **Glance back** (hold Q while running): the camera swings back on a spring.
  (Q stays "text" while reading a note.)
- **Tape damage** builds after rewinds; extra distortion at story beats only.

---

## 8. Build order (milestones)

Each milestone is playable, tested (bot + shots) and republished.

| M | Contents |
|---|---|
| **M0** | v1.1: notes in the hands, dark/leak fixes, door gating, audit fixes. |
| **M1** | Systems + A1 rebuilt: area loader, generator v2 (widths, districts, set-piece modules), director + tall-one brain + tells, beacon audio, TV with in-engine tapes, kitchen, camp, wet rooms, dark rooms, exit pocket, new notes; rebake. |
| **M2** | P (store prologue) + A2 (stairwell, arrows, writing room, staircase room, gallery, false exit). |
| **M3** | A3 (house, nest, pool). |
| **M4** | A4 (pits, offices, red window, warped room). |
| **M5** | A5 (sign wall, store copy, finale, epilogue); full-tape pacing pass. |

---

## 9. Technical architecture [EXP scaling-tech]

### 9.1 Zones, not one big map
The tape is a graph of **zones** (an area is 1–4 zones), each with its own
coordinate frame, size (≤ 6×6 chunks of 19.2 m), wrap flag, ceiling heights,
surface kit, sound set, rasters, lights and lightmaps. Zones are joined by
**connectors** that hide loading: fire door + vestibule, stairwell of
identical flights (re-rooted on a landing), crawl tunnel, wall squeeze, hole /
chute (the camera falls and lies on its side), tape cut. While the player is
in a zone, the next one is fetched and decoded; the swap ("re-root") happens
in one frame inside a sealed connector, then the old zone is freed. GPU memory
stays at ~200–280 MiB however long the tape is.

### 9.2 Authoring → bake → runtime
- **Zone scripts** (`tools/zones/<zone>.py`) use `zonekit` (Python): floors and
  ceilings (any height), walls (full, half with cap, with openings), boxes,
  stairs, pits, **modules** (procedural Blender meshes: counters, cabinets,
  door frames, shelving, banisters…), **static props** (Poly Haven CC0, bake
  occluders, probe-lit at runtime), **fixtures** of any kind with circuits,
  features and story points. Output: `src.json` + rasters.
- **Lobby kind** keeps the lattice generator, rewritten for v2 (no wall-end
  overhang; opening hierarchy; districts; stamps for set pieces).
- **Rasters** at 0.15 m: `move` (bit flags: wall, crack = player-only, water,
  pit edge, crouch-only), `sight` (what blocks line of sight; half walls do
  not), `height` (floor height in cm: stairs as ramps, split levels, pool,
  pits). Shipped as deflated bytes inside `rasters.json` (no canvas
  readback: anti-fingerprinting noise cannot flip nav bits).
- **Blender** (`build_zone.py`): one object per chunk from quads + modules;
  lightmap UVs by Blender unwrap + uniform-scale packing with **density
  tiers** (floor/wall 20 t/m, ceiling 12, modules 24–32); static props as
  occluders; lights by kind; **64 samples + OIDN** (128–160 for dark zones);
  a **hash per chunk** (its geometry, neighbours, lights in reach, settings)
  so rebakes only redo what changed; chunk glTF with UV0 (material) + UV1
  (lightmap) and named materials.
- **Lightmap encoding:** log curve (A0 0.02, LMAX 6) + push-pull fill of the
  empty atlas before WebP q90 (q95 dark zones): 3× less error in the dark.

### 9.3 Runtime
- `World` (zone graph, prefetch at < 40 m from a connector, swap, dispose),
  `Zone` (replaces `Level`: chunks, rasters, lights, nav, features; disposal
  checklist tested by `renderer.info.memory`).
- **Surfaces** by material name → kit (floor / wall / ceiling variants keep
  v1's look; a generic UV0 variant for modules).
- **Light field** generalised: fixtures anywhere (spatial buckets), circuits,
  visibility from the sight raster, wall-aware 4-tap lookup (open-edge mask at
  field resolution), non-wrapping zones. Fixture meshes read their state from
  a fixture-state texture; the lobby keeps the procedural troffer lenses.
- **Nav:** grid A* at 0.6 m on the dilated `move` raster (cracks closed for
  the entity), path smoothing by sight; height-aware.
- **Player / entity:** y from the height raster (step ≤ 0.35 m), falls at pit
  edges, water slows, crouch-only volumes.
- **TapeState** (zone, mark, flags, battery, captures, entity stage) and one
  script per zone on top of a shared **director** (§5). A pause-screen tape
  counter gives a resume code (localStorage is not available in the viewer).
- **Audio:** sound sets per zone (decoded on prefetch, released on retire);
  long streams (TV programme, radio) through `<audio crossOrigin>` →
  MediaElementSource → the existing spatial chain; beacon propagation along
  paths (§6).
- **Workers** only from Blob URLs (`?worker&inline`); no WebAssembly (CSP), so
  no Draco/meshopt/KTX2.

### 9.4 Budget
~30–50 MB download for the whole tape (8–10 MB before the title; 2–5 MB per
zone change); ≈ 200 chunks ≈ 1.2–5 h of baking at 64 samples; 450–750 files,
published in 2–3 calls per release.
