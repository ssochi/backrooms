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
* `inspect_glb.py` - stand-alone GLB summary (tris, bounds, materials, textures).
* `contact_sheet.py` - tiles the preview PNGs into one labelled image.

## Conventions (all props)

* Metres, real-world scale, transforms applied. Front faces Blender -Y = glTF **+Z**; up = glTF +Y.
* One mesh per prop; props with moving parts have a second node whose origin is the pivot.
* Materials are Principled/glTF metal-rough. Procedural wear (edge chips, grime in cavities,
  floor dirt, mottling) is baked into one `<name>_albedo` JPEG atlas (base colour texture of the
  textured materials; other materials use flat factors).
* Every material except the game-driven ones (`lens`, `exit_letters`, `screen`, `paper`) has an
  `occlusionTexture` (`<name>_ao`, Cycles AO bake, JPEG, red channel) on TEXCOORD_0, the same UV set
  as the albedo atlas (three.js r187 GLTFLoader uses it directly, no `uv2` needed).
* Metal parts (metallic 0.7-1) need an environment map (or at least bright surroundings) to read.
* Textures are embedded JPEGs, max 1024 px.

## Props

Dimensions are W x D x H in metres (X, front-back, up) from the exported bounds; all props face +Z
(glTF) and stand on / hang from their origin as listed. Triangle budgets: 4k (door 6k, portal 8k).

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

Wall-mounted items: `wall_outlet`, `breaker_panel` and `bulkhead` have their origin on the wall surface
(y = 0 in Blender = glTF z = 0), so placing the origin on the wall plane with the prop's +Z along the wall
normal mounts them flush; mounting heights above are suggestions.

Light fixtures (`troffer_1200`, `bulkhead`, `ceiling_dish`, `linear_strip`, `work_lamp`): the emitting
surface is always the material `lens` (flat factors, no AO, UV 0..1 across it); the game sets its emissive
colour / strength at runtime.

## Notes

* Previews are rendered in a neutral studio (AgX), so colours read lighter/less saturated there
  than they will under the game's own lighting.
* Not modelled: the optional wired-glass vision panel on the exit door.
* Bake intermediates (JPEG atlases, label/text textures) go to `--work` (default
  `<tmp>/backrooms_props_work`), preview PNGs to `--previews` (default `<work>/previews`).
