# The Tall One (main entity)

Output: `public/models/entity/tall_one.glb`, one skinned mesh, one armature, six animations.

The model is built entirely by `build_tall_one.py`. It is procedural and deterministic: running
the script again produces a byte-identical GLB. Nothing is hand-modelled or stored as a .blend
file. The script avoids `mathutils.noise.noise_vector()`, which gives different values between
Blender runs in 4.5, and builds vector noise from scalar `noise.noise()` lookups instead.

```
# build, animate, check and export the GLB (a few seconds, prints QA per animation)
/opt/blender/blender-4.5.17-linux-x64/blender -b --factory-startup -P tools/blender/entity/build_tall_one.py
#   options after "--": --out path.glb  --save-blend path.blend  --no-anim  --no-export  --no-qa

# check the exported file (plain Python 3, no dependencies)
python3 tools/blender/entity/verify_glb.py public/models/entity/tall_one.glb

# cheap Cycles previews of the exported GLB in a yellow office room (640x480, 20 spp, OIDN, 2 threads)
/opt/blender/blender-4.5.17-linux-x64/blender -b --factory-startup -P tools/blender/entity/render_previews.py -- \
    --out /tmp/tall_one_preview --hero --hero-action idle --hero-frame 20 --shots front6,q45,far8,face --camcorder
/opt/blender/blender-4.5.17-linux-x64/blender -b --factory-startup -P tools/blender/entity/render_previews.py -- \
    --out /tmp/tall_one_preview --sheets idle:q45,walk:side,run:side,peek:front6,scream:front6,lunge:side --frames 8
#   --camcorder also writes *_cam.png (320x240 blur, desaturated, noisy) to judge the silhouette through the camcorder
#   --list action:frame:shot,...  renders single frames; shots: front6 q45 side far8 close back q45l legs upper face
```

The preview script imports the exported GLB, so the renders show exactly what the game loads.
Contact sheets need ImageMagick (`montage`, `convert`). Previews are never written into the repo.
The default output folder is `<system temp>/tall_one_preview`.

## Conventions

| | |
|---|---|
| Units | metres |
| Facing | Blender -Y, which is glTF/three.js **+Z**. Its left side is +X and its right side is -X. |
| Origin | on the floor between the feet. The root bone sits at the origin and is never animated. |
| Height | bind (rest) pose 2.88 m to the top of the head knot. Every animation stays at or below 2.72 m so it fits under 2.75 m ceilings (table below). |
| Body | hip height 1.56 m (legs about 1.6 m including the feet). Shoulders are at 2.46 m. In the bind pose the fingertips touch the floor. |
| Mesh | `TallOneMesh`: 14,808 triangles, 7,510 vertices. Attributes are POSITION, NORMAL, COLOR_0, JOINTS_0 and WEIGHTS_0 (4 influences). There are no UVs. |
| Material | `TallOneSkin`, a Principled/glTF metal-rough material: base colour = vertex colour (COLOR_0, linear, about 0.025 near-black with red-brown about 0.058/0.026/0.018 in the crevices), roughness 0.45, metallic 0. The GLTFLoader turns `vertexColors` on automatically. |
| File | about 800 KiB: about 500 KiB mesh (float32 attributes), 155 KiB animation, 145 KiB glTF JSON. |

### Skeleton (37 joints, names exactly as in the GLB)

```
root
└ hips
  ├ spine1 ─ spine2 ─ spine3
  │   ├ neck ─ head ─ knotA, knotB          (knotA/B: two lumps of the head knot, also scale-keyed)
  │   └ shoulder_L/R ─ upper_arm_L/R ─ forearm_L/R ─ hand_L/R
  │                         hand ─ fingerA1─fingerA2─fingerA3 (front finger pair)
  │                         hand ─ fingerB1─fingerB2─fingerB3 (back finger pair)
  └ thigh_L/R ─ shin_L/R ─ foot_L/R ─ toe_L/R
```

Bones use `_L`/`_R` suffixes with no dots, because three.js PropertyBinding would strip dots.
Each hand has 4 long fingers (2 strands per finger chain) plus a short thumb strand.
Skin weights are computed analytically from each strand's position along its bone chain,
blended smoothly across the joints. They are not automatic heat weights. The build's QA pass
evaluates every frame of every clip: lowest and highest vertex, foot IK reach and the lunge end
pose. Deformation was checked in the rendered previews.

## Animations

All animations are 24 fps, keyed on every frame and in place: the root never moves.
`hips` carries a translation track; the hips bob, shift and, in the lunge, travel forward.
Looping clips repeat their first pose on the last frame, so `THREE.LoopRepeat` is seamless.

| Name | Frames | Duration | Loop | Stride / cycle | Natural ground speed | Max height | Notes |
|---|---|---|---|---|---|---|---|
| `idle`   | 96 | 4.000 s | yes | none | none | 2.72 m | Bowed under the ceiling, almost still: slow sway, a sharp head snap at f30, a small jerk at f74, a right-shoulder hitch at f63, a left-hand finger clench at f52. |
| `walk`   | 38 | 1.583 s | yes | 1.2 m | **0.758 m/s** | 2.66 m | Slow, stooped, limping. The right leg steps high and hard. The left leg drags its toes (toes about 3 mm below the floor at f19). The torso drops and jerks forward when the weak leg lands. The arms hang and drag, swinging against the legs with a lag. |
| `run`    | 19 | 0.792 s | yes | 2.7 m | **3.41 m/s** | 2.56 m | Loping charge: torso pitched forward, long arms flailing forward (hands up to about 2.4 m ahead of the origin), jerky. |
| `peek`   | 48 | 2.000 s | no | none | none | 2.70 m | Leans out to **its right (-X)**. The right hand comes up first (f3-13) and grips as if around a corner edge. The body creeps out slowly (f7-22), the head snaps to a tilt at f21-23 and the fingers tap at f28. The hand lets go at f32-36 and the body snaps back at f34-38, ending back in its starting stance. |
| `scream` | 36 | 1.500 s | no | none | none | 2.72 m | Straightens fast (f2-7) with knees bent so it stays under the ceiling. The arms spread into a wide inverted V (up to about 3.0 m wide). The head knot convulses and pulses in scale (f8-27), with shuddering fingers. It ends leaning forward, ready to go into `run`. |
| `lunge`  | 22 | 0.917 s | no | none | none | 2.70 m | Short anticipation (f1-4), then the right foot steps 0.8 m forward and the hips travel about 0.45 m forward. Both arms shoot straight at the viewer, with a small overshoot at f12. In the last pose the fingertips are about 3.15 m in front of the origin at 1.56-1.60 m height (player eye height is 1.62 m) and the head knot is at about 2.25 m. |

Heights are measured on the skinned mesh imported back from the GLB, over every frame.

### Using the clips in the game

* **Matching movement speed.** While a foot is planted it slides backwards at exactly stride / duration.
  Move the entity forward (along its local +Z) at `clipSpeed × timeScale` and the feet stay locked:
  * walk: `timeScale = speed / 0.758`. For the DESIGN.md walk speed of 1.2 m/s that is about 1.58 (a 1.0 s cycle).
  * run: `timeScale = speed / 3.41`. The DESIGN.md chase speed of 3.4 m/s needs about 1.0.
* **One-shot clips** (`peek`, `scream`, `lunge`): use `LoopOnce` with `clampWhenFinished = true`.
  * `scream` ends leaning forward, so cross-fade it into `run` over about 0.1-0.2 s.
  * `lunge` is meant as the catch / jump-scare, so hard-cut on its last frames. The body has moved
    about 0.45 m forward of the origin by then, which is not root motion.
* **Peek placement.** Hide the entity behind a wall with the wall edge about 0.4-0.6 m to its right
  (-X) and a little in front of it. During the hold (f22-34) the head knot is about 0.7 m to its right
  at 1.95-2.0 m height. The right hand is about 0.9 m to its right at 1.3-1.4 m height with the fingers
  pointing forward, and the bent "mantis" elbow sticks out to about 1.45 m at 2.1 m height.
* **Culling.** The arms reach far outside the bind-pose bounds: about 3.2 m forward in the lunge,
  3 m ahead in the run and 3 m wide in the scream. Set `frustumCulled = false` on the SkinnedMesh,
  or give it a generous bounding sphere.

## Limitations / notes

* It never stands at its full 2.88 m in any clip. Every clip is stooped or knee-bent so it fits under
  Level 0's 2.75 m ceilings. In higher spaces (the Chapter 3 pillar hall) it still reads as hunched.
* `walk` is the slow lurch from the brief (0.76 m/s). The design document's 1.2 m/s needs about 1.58×
  playback, which makes the lurch quicker but keeps the feet planted.
* Durations are whole frames at 24 fps: walk 38 f = 1.583 s, run 19 f = 0.792 s, lunge 22 f = 0.917 s.
* The `scream` arm span (about 3 m) and the `run` arm flail can poke through walls in narrow corridors.
  The right `peek` elbow sticks about 1.45 m out to the side.
* Fingers and toes are kept above the floor by the pose solver. The lowest vertex in any clip is the
  dragging left toe in `walk`, 3 mm below the floor plane. Every other clip stays above it.
* There are no morph targets and no root motion. The file uses no Draco/meshopt compression or
  quantization. Most of the 800 KiB is float32 mesh data, so `gltf-transform` quantize/meshopt
  would shrink it a lot if download size matters.
