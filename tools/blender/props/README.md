# Backrooms props (Blender 4.5, headless)

Scripts that build the game's props and export them to `public/models/props/<name>.glb`.

```
blender -b --factory-startup -P tools/blender/props/build_props.py -- \
    [--only troffer_1200,exit_door] [--no-preview] [--build-only] \
    [--work DIR] [--previews DIR] [--samples 32] [--threads 2]
python3 tools/blender/props/inspect_glb.py public/models/props/*.glb     # check the GLBs
python3 tools/blender/props/contact_sheet.py PREVIEW_DIR sheet.png         # needs Pillow
```

* `build_props.py` - driver: build -> UV atlas -> albedo bake -> AO bake -> GLB export -> Cycles
  preview of the re-imported GLB (640x480, 32 samples, OIDN). Re-runnable; each prop is independent.
* `prop_<name>.py` - one builder per prop (`build()` returns the objects and bake/preview settings).
* `props_lib.py` - shared modelling, material/wear, UV and bake helpers.
* `sheet_drape.py` - dust-sheet helper for the `sheet_*` props: a subdivided sheet (UV = its flat
  layout) laid on a collision model of the furniture, Blender cloth simulation stepped with
  `scene.frame_set`, optional rising floor (spare cloth piles up in folds instead of sliding out
  flat), hem-height report, smoothing + collapse decimation to the budget; the shared unbleached
  cotton material (dust on top, grime in the folds, seed flecks, faint stains).
* `poster_closing.py`, `price_tag_art.py`, `radio_dial_art.py` - Pillow scripts that draw the
  CLOSING DOWN poster, the price tag face and the radio dial scale. Blender's Python has no PIL,
  so the builders run them with the system `python3` (needs Pillow + numpy).
* `props_lib_house.py` - helpers for the A3 house props (built on `props_lib` and `props_lib_cellar`):
  moulding sweeps with mitred corners, veneer material with a per-part grain direction, thin glass,
  triplanar upholstery projection, boolean keyhole cutter, and the metaballs -> voxel remesh -> noise
  relief -> decimate pipeline with the shared `growth` material for `growth_a/b/c`.
* `house_art.py` - Pillow + numpy script (system `python3`, like the ones above) that draws the house
  textures: the clock dial, the portrait painting, the rug, the armchair floral, the book-spine sheet and
  the lace tile.
* `inspect_glb.py` - stand-alone GLB summary (tris, bounds, materials, textures).
* `contact_sheet.py` - tiles the preview PNGs into one labelled image.

## Conventions (all props)

* Metres, real-world scale, transforms applied. Front faces Blender -Y = glTF **+Z**; up = glTF +Y.
* One mesh per prop; props with moving parts have a second node whose origin is the pivot.
* Materials are Principled/glTF metal-rough. Procedural wear (edge chips, grime in cavities,
  floor dirt, mottling) is baked into one `<name>_albedo` JPEG atlas (base colour texture of the
  textured materials; other materials use flat factors).
* Every material except the game-driven ones (`lens`, `exit_letters`, `screen`, `paper`, `poster`,
  `shade`, `price_tag`, `radio_dial`, `register_display`, `clock_face`, `portrait`) has an
  `occlusionTexture` (`<name>_ao`, Cycles AO bake, JPEG, red channel) on TEXCOORD_0, the same UV set
  as the albedo atlas (three.js r187 GLTFLoader uses it directly, no `uv2` needed).
* Metal parts (metallic 0.7-1) need an environment map (or at least bright surroundings) to read.
* Textures are embedded JPEGs, max 1024 px.

## Props

Dimensions are W x D x H in metres (X, front-back, up) from the exported bounds; all props face +Z
(glTF) and stand on / hang from their origin as listed. Triangle budgets: 4k (door 6k, portal 8k).
The store prologue props (Halvorsen Home Furnishings, an invented store) start at `sheet_sofa`. The A3 house
props start at `grandfather_clock`.

| file | W x D x H | origin | tris | notes |
|---|---|---|---|---|
| `troffer_1200.glb` | 1.20 x 1.20 x 0.14 | ceiling plane, centre | 374 | Hangs down (-Y): white frame flange 2.5 cm wide, 1.0 cm below the ceiling; acrylic lens recessed 1.5 cm (flat colour, no prism texture). Housing box hidden above the ceiling up to +0.125. Materials `frame`, `lens` (UV 0..1 across the lens, no AO; drive `lens` emissive). |
| `exit_door.glb` | 0.99 x 0.25 x 2.18 | floor, door centre; z = 0 is the wall surface = leaf front face | 2740 (door_frame 1080 + door_leaf 1660) | Nodes `door_frame` and `door_leaf` (36" x 84" leaf, 45 mm). Leaf pivot = hinge axis at (-0.4565, 0, -0.0505); `door_leaf.rotation.y > 0` swings it away from the push-bar side (opens away from the player). Casing 5 cm, 2 cm proud; jambs/back casing assume a 15 cm wall (glTF z -0.166). Push bar at 1.0 m, parallel-arm closer. |
| `exit_sign.glb` | 0.30 x 0.13 x 0.22 | top centre at the ceiling plane | 1400 | Pendant (canopy + stem) double-faced box 0.30 x 0.19 x 0.06, bottom at -0.22. `exit_letters`: baseColorTexture = unlit face, emissiveTexture = letter mask, UV 0..1 per face; set `material.emissive` to green/red. |
| `tripod_camcorder.glb` | 0.92 x 0.87 x 1.62 | floor, centre between the legs | 3648 | Camera base at 1.45 m, lens faces +Z. Small red `cam_tally` lamp on the front (game may light it). |
| `flight_case.glb` | 0.62 x 0.43 x 0.25 | floor, centre | 3572 | 0.60 x 0.40 x 0.25 case, lid seam at 0.168 m, latches on the front (+Z). |
| `rope_spool.glb` | 0.53 x 1.09 x 0.38 | floor contact, reel centre | 3732 | Plywood reel 0.45 dia lying flat on one flange, wound red rope (`rope_wound`) + loose tail (`rope`). Tail ends on the floor at (0.30, 0.005, 0.86) heading +Z: continue the guide rope from there. |
| `office_chair.glb` | 0.46 x 0.52 x 0.82 | floor, centre | 3132 | Chrome-tube stacking chair, seat top ~0.48 m, black back cover behind the backrest pad. |
| `cardboard_box.glb` | 0.52 x 0.42 x 0.35 | floor, centre | 1200 | Taped, slightly crushed, marker label "FILES 2" on the front (+Z). |
| `air_vent.glb` | 0.60 x 0.60 x 0.19 | ceiling plane, centre | 470 | Face hangs 2.9 cm below the ceiling; dark plenum box above the ceiling up to +0.16 (seen through the slots). |
| `wall_outlet.glb` | 0.07 x 0.01 x 0.12 | wall surface, plate centre | 980 | Duplex receptacle plate, 7.4 mm proud. Typical centre height 0.30-0.45 m above the floor. |
| `breaker_panel.glb` | 0.60 x 0.21 x 1.55 | wall surface, bottom centre of the box | 2248 (breaker_panel 1596 + breaker_lever 652) | Box 0.50 x 0.10 x 0.75 + conduits rising to +1.55 (mount the bottom at 1.20 m for a 2.75 m ceiling). Node `breaker_lever` pivots at (0.262, 0.52, 0.045), modelled OFF (down); `rotation.x = -PI/2` = ON (up). |
| `portal_frame.glb` | 3.56 x 0.79 x 2.69 | floor, centre of the opening | 7092 | Empty 1.20 x 2.40 opening, frame top 2.686 m (fits under a 2.75 m ceiling); junction boxes reach x = +-1.78. `indicator` = 5 lamp lenses (drive their emission). |
| `desk_crt.glb` | 1.40 x 0.76 x 1.13 | floor, centre under the desk | 3372 | Desk top at 0.74 m. `screen` = CRT glass with UV 0..1 across the visible screen (no AO; can show an image); `paper` sheets carry their own UVs/texture. |
| `bulkhead.glb` | 0.30 x 0.10 x 0.35 | wall surface, fixture centre | 2916 | Caged oval stair bulkhead, light out of the front (+Z): painted cast base 0.30 x 0.16 x 0.045, frosted dome `lens` 0.24 x 0.10 from z 0.044 to 0.090 (UV 0..1 across the dome, no AO; drive `lens` emissive), wire guard to z 0.100 held by two hex screws. 20 mm conduit rises from the top boss and turns into the wall at y = +0.255 (bounds top +0.27). |
| `ceiling_dish.glb` | 0.37 x 0.37 x 0.13 | ceiling plane, centre | 1640 | Domestic flush dome ("boob light"), hangs down (-Y): frosted glass `lens` 0.354 dia from -0.013 to -0.103 (UV 0..1 across the dome seen from below, no AO; drive `lens` emissive), white steel canopy lip 0.37 dia, brass finial nut down to -0.127. |
| `linear_strip.glb` | 1.50 x 0.18 x 0.08 | ceiling plane, centre | 902 | 1.5 m surface fluorescent wrap, long axis X, hangs down (-Y): white steel body 2.5 cm deep, opal wrap diffuser `lens` down to -0.078 (U 0..1 along X, V 0..1 around the wrap from side to side, no AO; drive `lens` emissive), end caps with a screw. |
| `work_lamp.glb` | 0.85 x 1.29 x 1.90 | floor, centre of the stand | 2882 | Yellow 500 W halogen head (0.25 x 0.20 x 0.12, wire guard, handle) in a U-yoke on a black telescoping tripod (feet on a 0.47 m radius, one leg under the beam). Head centre / tilt pivot (0, 1.75, 0); beam axis (0, -0.292, 0.956) = +Z tilted 17 deg down. `lens` = front glass 0.22 x 0.17, centre (0, 1.737, 0.043) (UV 0..1, no AO; drive `lens` emissive). Orange cable runs down the back of the mast and ends on the floor at (0.13, 0.0045, -0.80) heading -Z. |
| `sheet_sofa.glb` | 2.73 x 1.26 x 0.86 | floor, centre of the sofa | 3632 | Three-seat sofa (2.1 x 0.9 x 0.85: rolled arms, back cushions) under an unbleached cotton dust sheet (Blender cloth sim, `sheet_drape.py`): hem 3-8 cm above the floor at the front, back and left, the spare cloth piled in folds on the floor on the right (+X, the bounds reach x = +1.51). Walnut feet peek out under the hem; nothing else inside but the dark frame underside. |
| `sheet_armchair.glb` | 1.26 x 1.26 x 0.92 | floor, centre of the chair | 3632 | Armchair (0.85 x 0.85 x 0.9, rolled arms, matching feet) under the same kind of sheet thrown on a little askew: hem a few cm above the floor at the front and left, the spare cloth runs out onto the floor on the right and at the back. |
| `sheet_table.glb` | 1.76 x 1.30 x 0.94 | floor, centre of the table | 3921 | Teak dining table 1.60 x 0.90 x 0.75 with two chairs pushed in facing each other at the +X end (one per long side) under one sheet: it lies on the top, hangs to 0.15-0.45 m above the floor and tents over the two chair backs (0.94). Table legs, chair legs and seats show below the hem (real geometry). |
| `sheet_dresser.glb` | 1.53 x 0.82 x 1.12 | floor, centre of the chest | 3960 | Teak chest of drawers 1.20 x 0.50 x 1.10 on tapered legs with brass ferrules; the sheet stops about 0.33 m above the floor at the front (corners lower, clear of the floor), so the bottom drawer with its brass pulls, the plinth rail and the legs show. |
| `floor_lamp.glb` | 0.45 x 1.08 x 1.64 | floor, centre of the base | 3392 | Brass floor lamp, off and unplugged: weighted base 0.30 dia, drum shade 0.45 dia from 1.30 to 1.60, finial to 1.64. `shade` = the fabric (outside + inside), own linen texture, UV U around (seam at +X) / V up, no AO: drive its emissive to light the lamp; `lamp_bulb` = frosted bulb inside (flat factors). Cord out of the back of the base, plug on the floor at z = -0.85. |
| `price_tag.glb` | 0.05 x 0.02 x 0.19 | top of the string | 692 | Manila card tag 5 x 8 cm on a cotton string loop, hangs down (-Y): card top 0.105 below the origin, turned 15 deg. `price_tag` = the front (printed store name, $249 struck through, $99 in red marker; `price_tag_art.py`), UV 0..1, own texture, no AO; plain back. |
| `sign_closing.glb` | 0.62 x 0.50 x 1.22 | floor, centre between the feet | 972 | Wooden A-frame sign (dark green paint, hand-hole, side stays), hinge knuckles at 1.21. `poster` on both faces (0.50 x 0.71, UV 0..1 each, own texture `poster_closing`, no AO): CLOSING DOWN / LAST DAYS · EVERYTHING MUST GO / HALVORSEN HOME FURNISHINGS on yellow paper, sun-faded and quarter-folded, masking tape at the corners (`poster_closing.py`). |
| `wall_poster_closing.glb` | 0.47 x 0.01 x 0.64 | wall surface, poster centre | 608 | The same poster as a loose A2 sheet (0.42 x 0.594) with masking tape over the corners; fold creases, pillows up to 1 cm off the wall, bottom edge curls out. `poster` UV 0..1, own texture, no AO. Typical centre height 1.5 m. |
| `shelf_rack.glb` | 1.20 x 0.45 x 1.80 | floor, centre | 928 | Grey boltless steel stockroom shelving: 38 mm angle posts (keyhole slots baked into the albedo), step beams, four particle-board decks with tops at 0.10 / 0.66 / 1.22 / 1.78 (rings, an oil patch on the bottom one); scraped, chipped paint, rust at the feet. |
| `checkout_counter.glb` | 1.61 x 0.71 x 1.34 | floor, centre | 1852 | Oak-laminate counter 1.60 x 0.70, grey laminate worktop at 0.96, recessed kick plate, open back with shelves and paper bags (the cashier stands at -Z). On the top: beige 1990s cash register on its drawer (keyboard + VFD facing -Z, pole display facing +Z; top 1.34), pen pot with pens, loose receipts. `register_display` = the two VFD windows (UV 0..1 each, no AO; drive emissive). |
| `radio_portable.glb` | 0.36 x 0.15 x 0.70 | bottom centre | 2130 | Silver-grey portable AM/FM radio, body 0.30 x 0.095 x 0.175 on rubber feet (louvred grille, two knobs, AM/FM switch, flat carry handle); the telescopic antenna is pulled out leaning back-right (in the bounds, top 0.70). `radio_dial` = the dial scale behind the window (UV 0..1, own texture, no AO; may glow). |
| `filing_cabinet.glb` | 0.47 x 0.74 x 1.32 | floor, centre | 3744 (filing_cabinet 3048 + cabinet_drawer 696) | Four-drawer grey steel filing cabinet 0.47 x 0.62 x 1.32: dents in the left side, the top and the bottom drawer, chipped paint, rust at the base. Node `cabinet_drawer` (second from the top) is pulled out 9 cm, hanging files inside: origin = centre of its front face, translation (0, 0.848, 0.418); z = 0.328 is shut, about 0.83 fully out. |
| `grandfather_clock.glb` | 0.50 x 0.29 x 2.05 | floor, centre | 3948 (grandfather_clock 3632 + clock_pendulum 316) | Dark walnut longcase clock, back flat at z = -0.135 (stands against a wall): glazed trunk door showing the brass pendulum and two brass weights on chains, hood with turned columns, break-arch cornice and three brass finials (top 2.05). `clock_face` = the painted arched dial behind the hood glass (0.28 x 0.42: Roman hours, seconds dial, moon in the arch, maker's name; `house_art.py` dial, 682 x 1024), UV 0..1 across it, own texture, no AO; the blackened steel hands are geometry just in front of it, fixed at 11:52. Node `clock_pendulum`: origin = suspension pivot at (0, 1.625, -0.075), bob 0.965 below it; swing it side to side with `rotation.z` (about the front-back axis, like a real longcase pendulum), +-5 deg max. `clock_glass` alpha blend. |
| `bookshelf.glb` | 0.90 x 0.30 x 1.80 | floor, centre | 3252 | 1970s teak-veneer bookcase, back flat at z = -0.15. Five book levels (tops at 0.09 / 0.44 / 0.76 / 1.09 / 1.42, the shelves sag a few mm): encyclopaedias and a flat stack of big books at the bottom, paperbacks, cloth hardbacks, leaning books (spines from `house_art.py` spines, invented titles); a china spaniel on the middle shelf and a small photo frame lying face-down on the top shelf. All one mesh. |
| `tv_stand.glb` | 0.75 x 0.51 x 1.03 | floor, centre of the cabinet | 3660 | 1980s 20" CRT set (wood-grain vinyl, silver front, control column on the right) on a walnut-effect cabinet with a smoked-glass door (`stand_glass`, alpha blend) and a VCR and VHS tapes inside; power lead down the back to the floor. `screen` = the bulged CRT glass, UV 0..1 across the visible screen (0.40 x 0.30, centre about (-0.05, 0.82, 0.21)), dark grey, no AO: drive it (image / emissive) to switch the set on. |
| `sideboard.glb` | 1.60 x 0.47 x 0.87 | floor, centre | 3640 | Low 1970s teak sideboard (carcass top 0.78, back flat at z = -0.225) on four splayed tapered legs: two doors with brass keyhole escutcheons either side of three drawers, teak pulls (fronts are not separate nodes). A crocheted lace runner (scalloped, rucked) and a speckled studio-pottery bowl on the top. |
| `armchair.glb` | 0.87 x 0.85 x 0.95 | floor, centre | 2968 | Worn 1970s armchair in a faded floral (`house_art.py` floral, projected and baked): teak arm caps rubbed through where hands rest, a loose seat cushion sagged in the middle (top ~0.50, 0.46 in the dip) and slid forward, a slumped back cushion, short teak legs. Threadbare, grubby, a tea stain, dusty on top. |
| `rug.glb` | 2.16 x 1.40 x 0.07 | floor, centre of the rug | 1852 | Hand-knotted rug 2.0 x 1.4 x 0.01 (original pattern, `house_art.py` rug: brick-red field, navy medallion and border, cream lozenges; faded, a worn walking path, stains) baked through each vertex's flat position, so the pattern follows the folds. The front-right corner is turned up (the bounds height), 7 cm warp fringes on the short ends (in the width). Underside at y = 0. |
| `portrait.glb` | 0.62 x 0.07 x 0.80 | wall surface, bottom centre of the frame | 662 | Oil portrait in a heavy gilt frame 0.62 x 0.80 (8 cm moulding, cast shell ornaments; rubbed gilding, red bole, gesso chips), 6 cm off the wall. `portrait` = the canvas 0.46 x 0.64, UV 0..1 (upright), own texture (an original painting by `house_art.py`: a head-and-shoulders figure in a dark coat whose pale face is dragged and smeared, darkened varnish, craquelure), no AO; swap it freely. Hang the bottom edge ~1.25 m above the floor (canvas centre ~1.65 m). |
| `backpack.glb` | 0.41 x 0.40 x 0.52 | floor, centre of the base | 3268 | 1990s red / navy internal-frame expedition pack standing slumped (half empty, the lid flopped forward): compression straps and buckles, a coil of red climbing rope strapped to the front, a small yellow headlamp clipped to the left lid strap. The harness side (-Z) is flat enough to lean on a wall. |
| `pool_ladder.glb` | 0.60 x 0.56 x 2.12 | deck edge at deck level, centred between the rails | 3004 | Chrome pool ladder: 48 mm rails anchored (escutcheon plates) 0.30 m back from the edge (z = -0.30), arching ~1.0 m above the deck, dropping into the pool 0.155 m in front of the wall; three treads with ribbed non-slip pads, tops 0.28 / 0.56 / 0.84 below the deck; rubber bumpers on the rail ends against the wall 1.08 down. The pool wall is the plane z = 0 below the deck (deck at z < 0, the pool toward +Z). Limescale, waterline film. Needs an environment map to read as chrome. |
| `interior_door.glb` | 0.96 x 0.23 x 2.09 | floor, door centre; z = 0 is the wall's front surface | 3912 (door_frame 1376 + door_leaf 2536) | Four-panel stained pine door (leaf 0.80 x 2.00 x 0.04, raised-and-fielded panels on both faces) in a white frame for a 15 cm wall (z 0 to -0.15; 70 mm casings on both faces, 18 mm proud). Nodes `door_frame` and `door_leaf`: leaf pivot = hinge axis at (-0.402, 0, -0.150), hinges on the left seen from the front; `door_leaf.rotation.y > 0` swings it away from the front (opens away from the player), clear of the back casing to ~100 deg. Brass knob at 0.95 m; below it a separate brass escutcheon with a real bit-key keyhole (10 mm round top over a tapered slot; centre x 0.34, 0.878 m up) cut through the escutcheons and the leaf: you can see through it. |
| `growth_a.glb` | 1.24 x 0.56 x 1.59 | floor, in the corner | 3580 | Black growth filling a 90-degree inside corner: knobbed mass climbing the corner to ~1.6 m, a thinning root mat along the back wall, roots creeping on both walls and the floor. Back wall = the plane z = 0 behind it, side wall = the plane x = 0 on its left; it spreads along +X (1.2 m) and +Z (0.5 m) from the corner, so it looks out of the corner along the +X/+Z diagonal. Faces lying on the walls / floor are dropped. |
| `growth_b.glb` | 1.51 x 1.24 x 0.24 | floor, centre of the patch | 3849 | Black growth floor patch: a lumpy knobbed dome (up to 0.24) with smaller domes, root ridges and sheets thinning to islands at the edge, roots creeping out over the floor. No particular front. |
| `growth_c.glb` | 1.02 x 0.62 x 1.13 | wall surface at the wall / ceiling junction, centred | 3729 | Black growth hanging from the top of a wall: the mass packed into the junction, a knobbed sheet over the ceiling (to ~0.6 m out), lobes and tarry drips down the wall, viscous strands with drops hanging free. Wall = the plane z = 0, ceiling = the plane y = 0; it hangs down (-Y) and stands out toward +Z. |

Wall-mounted items: `wall_outlet`, `breaker_panel`, `bulkhead` and `wall_poster_closing` have their origin
on the wall surface (y = 0 in Blender = glTF z = 0), so placing the origin on the wall plane with the
prop's +Z along the wall normal mounts them flush; mounting heights above are suggestions.
The house's `portrait` (bottom centre of the frame) and `growth_c` (its top edge, at the wall / ceiling
junction) also have their origin on the wall surface (glTF z = 0, +Z out of the wall).

Light fixtures (`troffer_1200`, `bulkhead`, `ceiling_dish`, `linear_strip`, `work_lamp`): the emitting
surface is always the material `lens` (flat factors, no AO, UV 0..1 across it); the game sets its emissive
colour / strength at runtime. The store's `floor_lamp` glows through its fabric instead: material `shade`
(own linen texture, no AO); `lamp_bulb` is the bulb inside.

## Notes

* Previews are rendered in a neutral studio (AgX), so colours read lighter/less saturated there
  than they will under the game's own lighting.
* Not modelled: the optional wired-glass vision panel on the exit door.
* Dust sheets (`sheet_*`): real Blender cloth simulations (about 25 s of cloth per prop, 3-4 min per
  build with the bakes). Rebuilds have reproduced the same drape so far; the builders print a hem-height
  report per sheet edge to check it against (`[sheet_sofa] hem ...`). The sheet is a single
  cloth surface drawn double-sided (glTF `doubleSided`, the exporter default here) whose UVs are its
  flat layout (spec key `uv_fixed`), so the cotton texture runs across the folds without seams. Bounds
  include the cloth spread out on the floor, not just the furniture. Under the sofa and armchair
  sheets there is no furniture, only the feet and the dark underside of the frame; the table, chairs
  and chest of drawers are real geometry because they show below the hem.
* `sign_closing` and `wall_poster_closing` embed the same poster artwork (`poster_closing`, 724 x 1024,
  regenerated on each build) in a material named `poster` with UV 0..1 across the sheet, so the game
  can swap the texture on either.
* House props: the textures that need artwork (clock dial, portrait, rug, floral, book spines, lace) are
  original, drawn by `house_art.py` on each build into `--work` and embedded in the GLB. `growth_a/b/c`,
  `pool_ladder` use staging env `'boxes'` (spec `env_boxes`: a room corner, a wall / ceiling junction, a
  pool deck edge) for their AO occluders and previews. The three growths share the `growth` material
  (glossy black-brown, roughness 0.4, a faint red-brown in the fissures and crevices baked into the albedo);
  they are metaball masses (deterministic seeds) remeshed, displaced and decimated into the budget.
* Bake intermediates (JPEG atlases, label/text textures) go to `--work` (default
  `<tmp>/backrooms_props_work`), preview PNGs to `--previews` (default `<work>/previews`).
