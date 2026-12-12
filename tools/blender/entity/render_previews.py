"""
Cheap Cycles preview renders of the Tall One in a plain yellow office room.

  blender -b -P tools/blender/entity/render_previews.py -- [--glb public/models/entity/tall_one.glb | --blend file.blend]
          [--out DIR] [--samples 20] [--threads 2] [--res 640x480] [--camcorder]
          [--hero [--hero-action idle] [--hero-frame 0] [--shots front6,q45,side,far8,close]]
          [--sheets idle:q45,walk:side,run:side,peek:front6,scream:front6,lunge:side [--frames 8] [--sheet-res 320x240]]
          [--action NAME --frame F[,F...] [--shots ...]] [--list action:frame:shot,...]

  --camcorder also writes *_cam.png (320x240, blurred, desaturated, noisy) next to hero/list shots.
  Shots: front6 q45 side far8 close back q45l legs upper face (camera at 1.6 m eye height).

Imports the exported GLB (so what is rendered is exactly what the game gets), builds a
box room (2.75 m ceiling, 1.2 m warm ceiling panels on a 2.4 m grid), renders hero shots
from a 1.6 m eye height and per-animation contact sheets (ImageMagick `montage`).
Output goes to --out (default: <system temp dir>/tall_one_preview); nothing is written into the repo.
"""
import bpy
import math
import os
import subprocess
import sys
import tempfile

from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def arg(name, default=None):
    if name in argv:
        i = argv.index(name)
        return argv[i + 1] if i + 1 < len(argv) and not argv[i + 1].startswith('--') else True
    return default


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
GLB = arg('--glb', os.path.join(ROOT, 'public', 'models', 'entity', 'tall_one.glb'))
BLEND = arg('--blend', None)
OUT = os.path.abspath(arg('--out', os.path.join(tempfile.gettempdir(), 'tall_one_preview')))
SAMPLES = int(arg('--samples', 20))
THREADS = int(arg('--threads', 2))
NFR = int(arg('--frames', 8))
RES = tuple(int(v) for v in arg('--res', '640x480').split('x'))
SRES = tuple(int(v) for v in arg('--sheet-res', '320x240').split('x'))
os.makedirs(OUT, exist_ok=True)

# camera shots: (location, look-at, vertical fov deg)
SHOTS = {
    'front6': ((0.0, -6.0, 1.6), (0.0, 0.0, 1.38), 46),
    'q45': ((2.7, -3.6, 1.6), (0.0, 0.0, 1.38), 56),
    'side': ((5.4, -0.25, 1.6), (0.0, -0.2, 1.3), 46),
    'far8': ((-1.2, -8.0, 1.6), (0.0, 0.0, 1.4), 40),
    'close': ((0.7, -2.4, 1.6), (0.0, -0.1, 2.05), 50),
    'back': ((-2.5, 4.0, 1.6), (0.0, 0.0, 1.38), 52),
    'q45l': ((-3.0, -4.6, 1.6), (0.0, -0.4, 1.38), 52),
    'legs': ((2.0, -1.4, 0.9), (0.0, -0.15, 0.75), 50),
    'upper': ((-1.2, -2.6, 1.6), (-0.3, -0.2, 2.0), 52),
    'face': ((0.35, -1.7, 2.2), (0.0, -0.15, 2.45), 42),
}


def mat(name, rgb, rough=0.85, emit=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1)
    b.inputs['Roughness'].default_value = rough
    if emit:
        b.inputs['Emission Color'].default_value = (*emit[0], 1)
        b.inputs['Emission Strength'].default_value = emit[1]
    return m


def quad(name, verts, material):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], [(0, 1, 2, 3)])
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(material)
    return ob


def build_room():
    X0, X1, Y0, Y1, H = -6.0, 6.0, -10.0, 5.0, 2.75
    wall = mat('wall', (0.58, 0.48, 0.20), 0.8)
    carpet = mat('carpet', (0.26, 0.21, 0.11), 0.95)
    ceil = mat('ceiling', (0.70, 0.67, 0.58), 0.9)
    quad('floor', [(X0, Y0, 0), (X1, Y0, 0), (X1, Y1, 0), (X0, Y1, 0)], carpet)
    quad('ceiling', [(X0, Y0, H), (X0, Y1, H), (X1, Y1, H), (X1, Y0, H)], ceil)
    quad('wall_n', [(X0, Y1, 0), (X1, Y1, 0), (X1, Y1, H), (X0, Y1, H)], wall)
    quad('wall_s', [(X0, Y0, 0), (X0, Y0, H), (X1, Y0, H), (X1, Y0, 0)], wall)
    quad('wall_e', [(X1, Y0, 0), (X1, Y0, H), (X1, Y1, H), (X1, Y1, 0)], wall)
    quad('wall_w', [(X0, Y0, 0), (X0, Y1, 0), (X0, Y1, H), (X0, Y0, H)], wall)
    panel = mat('panel', (1, 1, 1), 1.0, ((1.0, 0.92, 0.78), 9.0))
    for gx in (-4.8, -2.4, 0.0, 2.4, 4.8):
        for gy in (-8.4, -6.0, -3.6, -1.2, 1.2, 3.6):
            if (gx, gy) in ((2.4, -6.0), (-4.8, 1.2)):
                continue    # a couple of dead fixtures
            ld = bpy.data.lights.new(f'L{gx}_{gy}', 'AREA')
            ld.shape = 'SQUARE'
            ld.size = 1.2
            ld.energy = 95.0
            ld.color = (1.0, 0.9, 0.74)
            lo = bpy.data.objects.new(ld.name, ld)
            lo.location = (gx, gy, H - 0.02)
            bpy.context.scene.collection.objects.link(lo)
            p = quad(f'P{gx}_{gy}', [(gx - 0.6, gy - 0.6, H - 0.005), (gx - 0.6, gy + 0.6, H - 0.005),
                                     (gx + 0.6, gy + 0.6, H - 0.005), (gx + 0.6, gy - 0.6, H - 0.005)], panel)
            p.visible_diffuse = False
            p.visible_glossy = False
            p.visible_shadow = False
    w = bpy.data.worlds.new('w')
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.02, 0.018, 0.01, 1)
    bpy.context.scene.world = w


def setup_render(res):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = SAMPLES
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.05
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 0
    sc.cycles.transparent_max_bounces = 2
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.render.threads_mode = 'FIXED'
    sc.render.threads = THREADS
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = float(arg("--exposure", -1.3))
    sc.render.image_settings.file_format = 'PNG'


def make_camera():
    cd = bpy.data.cameras.new('cam')
    cd.sensor_fit = 'VERTICAL'
    co = bpy.data.objects.new('cam', cd)
    bpy.context.scene.collection.objects.link(co)
    bpy.context.scene.camera = co
    return co


def aim_camera(co, shot):
    loc, tgt, fov = SHOTS[shot]
    co.location = loc
    d = Vector(tgt) - Vector(loc)
    co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    co.data.angle = math.radians(fov)


def load_creature():
    if BLEND:
        with bpy.data.libraries.load(os.path.abspath(BLEND)) as (src, dst):
            dst.objects = [n for n in src.objects if n.startswith('TallOne')]
        for o in dst.objects:
            bpy.context.scene.collection.objects.link(o)
    else:
        bpy.ops.import_scene.gltf(filepath=os.path.abspath(GLB))
    arm = next((o for o in bpy.context.scene.objects if o.type == 'ARMATURE'), None)
    return arm


def set_action(arm, name):
    if arm is None:
        return None
    ad = arm.animation_data or arm.animation_data_create()
    for tr in ad.nla_tracks:
        tr.mute = True
    act = None
    for a in bpy.data.actions:
        if a.name == name or a.name.split('_')[0] == name or a.name.startswith(name + '_') or a.name.startswith(name + '.'):
            act = a
            break
    if act is None:
        print('no action', name, [a.name for a in bpy.data.actions])
        return None
    ad.action = act
    try:
        if ad.action_slot is None and len(act.slots):
            ad.action_slot = act.slots[0]
    except AttributeError:
        pass
    return act


def camcorder(path):
    """rough 1990s camcorder/VHS degradation (ImageMagick) to judge readability when blurry:
    ~240-line luma resolution, soft chroma, desaturation, noise"""
    out = path.replace('.png', '_cam.png')
    w, h = RES
    subprocess.run(['convert', path, '-resize', '320x240!', '-blur', '0x0.9', '-resize', f'{w}x{h}!',
                    '-modulate', '95,80', '-attenuate', '0.35', '+noise', 'Gaussian', '-blur', '0x0.6', out], check=False)
    print('wrote', out, flush=True)


def render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print('wrote', path, flush=True)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = 24
    build_room()
    arm = load_creature()
    co = make_camera()
    print('actions:', [a.name for a in bpy.data.actions])
    if arm is not None and arm.animation_data:
        for tr in arm.animation_data.nla_tracks:
            tr.mute = True
        arm.animation_data.action = None
    sc = bpy.context.scene

    if arg('--list'):
        # explicit list of stills: "action:frame:shot,action:frame:shot,..."
        setup_render(RES)
        for spec in str(arg('--list')).split(','):
            a, f, shot = spec.split(':')
            set_action(arm, a)
            sc.frame_set(int(f))
            aim_camera(co, shot)
            path = os.path.join(OUT, f'{a}_f{int(f):03d}_{shot}.png')
            render(path)
            if arg('--camcorder'):
                camcorder(path)

    if arg('--action'):
        act = set_action(arm, arg('--action'))
        frames = [int(v) for v in str(arg('--frame', '0')).split(',')]
        setup_render(RES)
        for shot in str(arg('--shots', 'front6')).split(','):
            aim_camera(co, shot)
            for f in frames:
                sc.frame_set(f)
                render(os.path.join(OUT, f'{arg("--action")}_{shot}_f{f:03d}.png'))

    if arg('--hero'):
        setup_render(RES)
        pose_act = arg('--hero-action', 'idle')
        pose_frame = int(arg('--hero-frame', 0))
        if arm is not None and arm.animation_data is not None and pose_act != 'rest':
            set_action(arm, pose_act)
        sc.frame_set(pose_frame)
        for shot in str(arg('--shots', 'front6,q45,side,far8,close')).split(','):
            aim_camera(co, shot)
            path = os.path.join(OUT, f'hero_{pose_act}_{shot}.png')
            render(path)
            if arg('--camcorder'):
                camcorder(path)

    if arg('--sheets'):
        setup_render(SRES)
        for spec in str(arg('--sheets')).split(','):
            name, _, shot = spec.partition(':')
            shot = shot or 'q45'
            act = set_action(arm, name)
            if act is None:
                continue
            f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])
            n = NFR
            frames = sorted(set(round(f0 + (f1 - f0) * i / (n - (0 if name in ('idle', 'walk', 'run') else 1))) for i in range(n)))
            aim_camera(co, shot)
            files = []
            for f in frames:
                sc.frame_set(f)
                p = os.path.join(OUT, f'_{name}_{shot}_{f:03d}.png')
                render(p)
                files.append(p)
            sheet = os.path.join(OUT, f'sheet_{name}_{shot}.png')
            cmd = ['montage']
            for f, p in zip(frames, files):
                cmd += ['-label', f'{name} f{f}', p]
            cmd += ['-tile', f'{min(4, len(files))}x', '-geometry', '+2+2', '-pointsize', '12', sheet]
            subprocess.run(cmd, check=False)
            print('sheet', sheet, flush=True)


main()
