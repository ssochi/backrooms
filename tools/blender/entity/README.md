# The Tall One (main entity)

Output: `public/models/entity/tall_one.glb`, one skinned mesh, one armature, eight animations.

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
/opt/blender/blender-4.5.17-linux-x64/blender -b --factory-startup -P tools/blender/entity/render_previews.py -- \
    --out /tmp/tall_one_preview --sheets sleep:front6,sleep:q45,wake:front6,wake:side --frames 8
/opt/blender/blender-4.5.17-linux-x64/blender -b --factory-startup -P tools/blender/entity/render_previews.py -- \
    --out /tmp/tall_one_preview --hero --hero-action sleep --hero-frame 0 --shots front6,q45,legs --camcorder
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
| File | about 930 KiB: about 500 KiB mesh (float32 attributes), 240 KiB animation, 185 KiB glTF JSON. |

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
`hips` carries a translation track; the hips bob, shift and, in the lunge and wake, travel forward.
Looping clips repeat their first pose on the last frame, so `THREE.LoopRepeat` is seamless.

| Name | Frames | Duration | Loop | Stride / cycle | Natural ground speed | Max height | Notes |
|---|---|---|---|---|---|---|---|
| `idle`   | 96 | 4.000 s | yes | none | none | 2.72 m | Bowed under the ceiling, almost still: slow sway, a sharp head snap at f30, a small jerk at f74, a right-shoulder hitch at f63, a left-hand finger clench at f52. |
| `walk`   | 38 | 1.583 s | yes | 1.2 m | **0.758 m/s** | 2.66 m | Slow, stooped, limping. The right leg steps high and hard. The left leg drags its toes (toes about 3 mm below the floor at f19). The torso drops and jerks forward when the weak leg lands. The arms hang and drag, swinging against the legs with a lag. |
| `run`    | 19 | 0.792 s | yes | 2.7 m | **3.41 m/s** | 2.56 m | Loping charge: torso pitched forward, long arms flailing forward (hands up to about 2.4 m ahead of the origin), jerky. |
| `peek`   | 48 | 2.000 s | no | none | none | 2.70 m | Leans out to **its right (-X)**. The right hand comes up first (f3-13) and grips as if around a corner edge. The body creeps out slowly (f7-22), the head snaps to a tilt at f21-23 and the fingers tap at f28. The hand lets go at f32-36 and the body snaps back at f34-38, ending back in its starting stance. |
| `scream` | 36 | 1.500 s | no | none | none | 2.72 m | Straightens fast (f2-7) with knees bent so it stays under the ceiling. The arms spread into a wide inverted V (up to about 3.0 m wide). The head knot convulses and pulses in scale (f8-27), with shuddering fingers. It ends leaning forward, ready to go into `run`. |
| `lunge`  | 22 | 0.917 s | no | none | none | 2.70 m | Short anticipation (f1-4), then the right foot steps 0.8 m forward and the hips travel about 0.45 m forward. Both arms shoot straight at the viewer, with a small overshoot at f12. In the last pose the fingertips are about 3.15 m in front of the origin at 1.56-1.60 m height (player eye height is 1.62 m) and the head knot is at about 2.25 m. |
| `sleep`  | 108 | 4.500 s | yes | none | none | 1.10 m | Asleep, folded into a room corner behind it (its local -Z in three.js). Pelvis on the floor, back against the corner, knees drawn up (0.77 m), feet planted 0.6 m in front. The upper arms hang outside the legs to the elbows, held low beside the feet (about 0.2 m above the floor). The forearms cross over the front of the shins up to the opposite knees, and the hands hang over the knees with the long fingers draped down the shins. The shoulders are hunched up around the head, which is bowed onto the knees, tilted to its right, face hidden, head knot on top. One slow breath per loop: the inhale peaks at f40, the shoulders rise about 1.5 cm and the head knot swells 3 %. A finger twitch on the right hand (f29-42) and a small head shift (f64-68, drifting back by f108). |
| `wake`   | 76 | 3.167 s | no | none | none | 2.70 m | Starts on the exact `sleep` f0 pose and ends on the exact `stand_pose()` (the first frame of `scream`, `peek` and `lunge`). Fingers twitch (f1-5). The head lifts off the knees on its neck and stares at the viewer (f0-20, held with a shiver), then jerks into a tilt (f24-26). The hands snap down onto the floor (f31-35), it snaps off the corner into a spider-like squat over its feet with the head still staring (f35-39, held), then the legs snap straight with the hips hoisted, torso hanging and head down (f42-47) while the feet snap back to the stance one after the other (left f42-46, right f45-49). The spine unrolls bottom-up, one segment every 3 frames (f50-67), the head comes up last with an overshoot (f65-69), then it settles (f70-76). |

Heights are measured on the skinned mesh imported back from the GLB, over every frame.

### Using the clips in the game

* **Matching movement speed.** While a foot is planted it slides backwards at exactly stride / duration.
  Move the entity forward (along its local +Z) at `clipSpeed × timeScale` and the feet stay locked:
  * walk: `timeScale = speed / 0.758`. For the DESIGN.md walk speed of 1.2 m/s that is about 1.58 (a 1.0 s cycle).
  * run: `timeScale = speed / 3.41`. The DESIGN.md chase speed of 3.4 m/s needs about 1.0.
* **One-shot clips** (`peek`, `scream`, `lunge`, `wake`): use `LoopOnce` with `clampWhenFinished = true`.
  * `scream` ends leaning forward, so cross-fade it into `run` over about 0.1-0.2 s.
  * `lunge` is meant as the catch / jump-scare, so hard-cut on its last frames. The body has moved
    about 0.45 m forward of the origin by then, which is not root motion.
  * `sleep` is a seamless loop (`LoopRepeat`; its last frame equals its first). Cross-fade from it
    into `wake` (0.2-0.3 s): `wake` starts on exactly `sleep` f0, and the breathing differs from it
    by only about 1.5 cm.
  * `wake` ends on exactly the first frame of `scream` (and `peek` / `lunge`), so `wake` -> `scream`
    -> `run` works with short cross-fades. `idle` f0 differs from it by its small sway (about 1 degree,
    a few mm), which a 0.2 s cross-fade hides. The body stays in place (no root motion): during
    the squat the hips go about 0.3 m forward of the origin and come back. The planted hands are
    about 1.0 m in front and 0.5 m to each side (fingertips up to 1.5 m in front), and the bent
    elbows stick out to about 1.1 m on each side.
* **Corner placement (`sleep` / `wake`).** Put the origin on the corner's diagonal, facing out of
  the corner (the corner is behind it, toward local -Z in three.js). Every vertex of both clips
  satisfies |x| + (distance behind the origin) <= 0.41 m. So with the corner 0.42-0.45 m behind
  the origin (the origin 0.30-0.32 m from each wall), nothing goes into the walls and the back and
  shoulders almost touch both walls. In `sleep` the pelvis joint is 0.085 m above the floor and
  0.08 m behind the origin (the lowest pelvis vertex is at 0.013 m). The back reaches 0.26 m behind
  the origin, the toes 0.83 m in front, and the body spans x -0.53 to +0.51 m.
* **Peek placement.** Hide the entity behind a wall with the wall edge about 0.4-0.6 m to its right
  (-X) and a little in front of it. During the hold (f22-34) the head knot is about 0.7 m to its right
  at 1.95-2.0 m height. The right hand is about 0.9 m to its right at 1.3-1.4 m height with the fingers
  pointing forward, and the bent "mantis" elbow sticks out to about 1.45 m at 2.1 m height.
* **Culling.** The arms reach far outside the bind-pose bounds: about 3.2 m forward in the lunge,
  3 m ahead in the run, 3 m wide in the scream and 2.3 m wide (1.5 m forward) in the `wake` crouch.
  Set `frustumCulled = false` on the SkinnedMesh, or give it a generous bounding sphere.

## Limitations / notes

* It never stands at its full 2.88 m in any clip. Every clip is stooped or knee-bent so it fits under
  Level 0's 2.75 m ceilings. In higher spaces (the Chapter 3 pillar hall) it still reads as hunched.
* `sleep` is 1.10 m tall. With the pelvis on the floor, the knees cannot go higher than about 0.85 m,
  because the thigh is only 0.72 m long. The torso (0.9 m) with the head bowed onto the knees then ends
  at about 1.1 m. A taller folded silhouette (1.5-1.8 m) is only possible with the elbows pointing up
  above the head like a mantis. That was tried and rejected: it reads as alert, not asleep.
* `sleep` / `wake` use two optional pose keys of the solver: `arm_ik` (2-bone arm IK to a wrist target,
  with the elbow bent toward a target point, slerp-blended with the arm aims by a weight) and
  `knuckle_floor` (lets a hand planted on the floor go lower than the default 0.13 m elbow fix). The
  other six clips do not use them, and their exported keys are unchanged.
* `walk` is the slow lurch from the brief (0.76 m/s). The design document's 1.2 m/s needs about 1.58×
  playback, which makes the lurch quicker but keeps the feet planted.
* Durations are whole frames at 24 fps: walk 38 f = 1.583 s, run 19 f = 0.792 s, lunge 22 f = 0.917 s,
  wake 76 f = 3.167 s.
* The `scream` arm span (about 3 m) and the `run` arm flail can poke through walls in narrow corridors.
  The right `peek` elbow sticks about 1.45 m out to the side.
* Fingers and toes are kept above the floor by the pose solver. The lowest vertex in any clip is the
  dragging left toe in `walk`, 3 mm below the floor plane. Every other clip stays above it.
* There are no morph targets and no root motion. The file uses no Draco/meshopt compression or
  quantization. Most of the 930 KiB is float32 mesh data, so `gltf-transform` quantize/meshopt
  would shrink it a lot if download size matters.
