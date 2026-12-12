"""
Build the Backrooms props (Blender 4.5, headless, re-runnable):

  blender -b -P tools/blender/props/build_props.py -- [--only troffer_1200,exit_door]
        [--no-preview] [--build-only] [--work DIR] [--previews DIR] [--samples 32] [--threads 2]

Each prop lives in prop_<name>.py and exposes build() -> spec dict:
  objects      list of finished (joined) objects to export, first = main
  special      material names whose faces carry their own 0..1 UV panel (no AO)
  keep_uv      material names whose UVs the builder set itself (no atlas, no AO)
  uv_fixed     material names whose UV layout the builder set (e.g. a cloth's flat sheet):
               packed into the atlas as is (scaled to its texel density), baked like the rest
  env          'floor' | 'ceiling' | 'wall' | 'door' | 'boxes'  (AO occluders + preview staging)
  hole         opening in the ceiling/wall occluder: (xmin, xmax, ymin|zmin, ymax|zmax)
  env_boxes    for env 'boxes': [(xmin, xmax, ymin, ymax, zmin, zmax, 'floor'|'wall'|'ceiling'), ...]
               (e.g. a pool deck edge, a room corner, a wall / ceiling junction)
  ao_dist      AO ray distance (m)
  ao_size      AO atlas size (px), default 512
  uv_margin    island gap as a fraction of the atlas (default: 3 px of the smaller bake)
  albedo_size  bake procedural base colours (wear/grime) into an atlas of this size
  preview      {'views': [{'az': deg, 'el': deg, 'zoom': 1, 'target': (x,y,z),
                            'emit': {mat: ('#hex', strength)}}], 'floor_z': float,
                'world': strength, 'light_below': bool (key/fill from below, as for 'ceiling')}

Pipeline per prop: build -> smart-UV atlas -> albedo bake -> AO bake -> GLB export
(public/models/props/<name>.glb) -> the GLB is re-imported into a small studio
scene and rendered with Cycles (OIDN) as a preview PNG.
"""
import importlib
import json
import math
import os
import sys
import tempfile
import time
import traceback

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True     # keep __pycache__ out of the repo
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import inspect_glb  # noqa: E402
import props_lib as L  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT_DIR = os.path.join(ROOT, 'public', 'models', 'props')

ALL = ['troffer_1200', 'exit_door', 'exit_sign', 'tripod_camcorder', 'flight_case', 'rope_spool',
       'office_chair', 'cardboard_box', 'air_vent', 'wall_outlet', 'breaker_panel', 'portal_frame',
       'desk_crt',
       # store prologue (Halvorsen Home Furnishings)
       'sheet_sofa', 'sheet_armchair', 'sheet_table', 'sheet_dresser', 'floor_lamp', 'price_tag', 'sign_closing',
       'wall_poster_closing', 'shelf_rack', 'checkout_counter', 'radio_portable', 'filing_cabinet',
       # A3 "the house"
       'grandfather_clock', 'bookshelf', 'tv_stand', 'sideboard', 'armchair', 'rug', 'portrait', 'backpack',
       'pool_ladder', 'interior_door', 'growth_a', 'growth_b', 'growth_c',
       # A4 the pits / the offices / the red street
       'cubicle_panel', 'cubicle_post', 'desk_phone', 'whiteboard', 'plank', 'plank_snap', 'suitcase',
       'plastic_chair', 'house_facade', 'street_lamp', 'mailbox', 'water_cooler',
       'copier', 'office_plant', 'wastebin', 'vent_grille', 'carpet_hill']

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def arg(name, default=None):
    if name in argv:
        i = argv.index(name)
        return argv[i + 1] if i + 1 < len(argv) and not argv[i + 1].startswith('--') else True
    return default


ONLY = arg('--only')
TODO = ONLY.split(',') if ONLY else ALL
WORK = os.path.abspath(arg('--work', os.path.join(tempfile.gettempdir(), 'backrooms_props_work')))
PREV = os.path.abspath(arg('--previews', os.path.join(WORK, 'previews')))
DO_PREVIEW = not arg('--no-preview', False)
BUILD_ONLY = bool(arg('--build-only', False))      # geometry + UVs only (quick check, nothing written)
SAMPLES = int(arg('--samples', 32))
THREADS = int(arg('--threads', 2))
os.makedirs(WORK, exist_ok=True)
os.makedirs(PREV, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    L.cycles_setup(SAMPLES, THREADS)


# -----------------------------------------------------------------------------
# occluder / staging geometry (never exported)
# -----------------------------------------------------------------------------
def slab(axis, lo, hi, ext, hole=None, mat=None, center=(0.0, 0.0)):
    """Thick slab perpendicular to `axis` ('x','y','z') between lo..hi along it,
    covering +-ext around center in the other two axes, minus `hole`
    (a0, a1, b0, b1) in those two axes."""
    a0, a1 = center[0] - ext, center[0] + ext
    b0, b1 = center[1] - ext, center[1] + ext
    rects = [(a0, a1, b0, b1)]
    if hole:
        h0, h1, k0, k1 = hole
        rects = [(a0, a1, b0, k0), (a0, a1, k1, b1), (a0, h0, k0, k1), (h1, a1, k0, k1)]
    obs = []
    for (r0, r1, s0, s1) in rects:
        if r1 - r0 < 1e-4 or s1 - s0 < 1e-4:
            continue
        if axis == 'z':
            ob = L.env_box(r0, r1, s0, s1, lo, hi, mat)
        elif axis == 'y':
            ob = L.env_box(r0, r1, lo, hi, s0, s1, mat)
        else:
            ob = L.env_box(lo, hi, r0, r1, s0, s1, mat)
        obs.append(ob)
    return obs


def build_env(spec, mats=None):
    mats = mats or {}
    env = spec.get('env', 'floor')
    hole = spec.get('hole')
    if env == 'floor':
        slab('z', -0.05, 0.0, 6.0, None, mats.get('floor'))
    elif env == 'ceiling':
        slab('z', 0.0, 0.05, 6.0, hole, mats.get('ceiling'))
        if 'floor_z' in spec.get('preview', {}) and mats:
            fz = spec['preview']['floor_z']
            slab('z', fz - 0.05, fz, 8.0, None, mats.get('floor'))
    elif env in ('wall', 'door'):
        slab('y', 0.0, 0.15, 4.0, hole, mats.get('wall'), center=(0.0, 1.0))
        fz = spec.get('preview', {}).get('floor_z', 0.0 if env == 'door' else None)
        if fz is not None:
            slab('z', fz - 0.05, fz, 6.0, None, mats.get('floor'))
    elif env == 'boxes':
        # custom staging: spec['env_boxes'] = [(xmin, xmax, ymin, ymax, zmin, zmax, 'floor'|'wall'|'ceiling'), ...]
        for b in spec.get('env_boxes', ()):
            L.env_box(*b[:6], mats.get(b[6]) if len(b) > 6 else None)


# -----------------------------------------------------------------------------
# build + bake + export
# -----------------------------------------------------------------------------
def export(objs, path):
    L.select_only(objs)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True,
                              export_apply=True, export_yup=True,
                              export_image_format='AUTO', export_jpeg_quality=90,
                              export_cameras=False, export_lights=False, export_extras=False,
                              export_animations=False)


def run(name):
    t0 = time.time()
    reset()
    mod = importlib.import_module('prop_' + name)
    importlib.reload(mod)
    L.WORK = os.path.join(WORK, name)          # scratch dir for generated textures
    os.makedirs(L.WORK, exist_ok=True)
    spec = mod.build()
    objs = spec['objects']
    special = tuple(spec.get('special', ()))
    keep = tuple(spec.get('keep_uv', ()))
    for o in objs:
        for m in o.modifiers:
            raise RuntimeError(f'{o.name}: unapplied modifier {m.name}')
    tris = sum(L.tri_count(o) for o in objs)
    print(f'[{name}] built {[o.name for o in objs]} tris={tris}')
    # island gap ~3 px of the smallest baked atlas (a fixed large fraction wastes most of the
    # atlas on props with hundreds of small islands such as bolts)
    px = min(spec.get('ao_size', 512), spec.get('albedo_size') or 4096)
    L.uv_atlas(objs, special=special, margin=spec.get('uv_margin', min(0.012, max(0.003, 3.0 / px))), keep=keep,
               fixed=tuple(spec.get('uv_fixed', ())))
    special = special + keep
    if BUILD_ONLY:
        for o in objs:
            lo = [min(v.co[i] for v in o.data.vertices) + o.location[i] for i in range(3)]
            hi = [max(v.co[i] for v in o.data.vertices) + o.location[i] for i in range(3)]
            print(f'[{name}] {o.name}: tris={L.tri_count(o)} mats={[m.name for m in o.data.materials]} '
                  f'bounds x {lo[0]:.3f}..{hi[0]:.3f} y {lo[1]:.3f}..{hi[1]:.3f} z {lo[2]:.3f}..{hi[2]:.3f}')
        return {}
    build_env(spec)
    wd = os.path.join(WORK, name)
    os.makedirs(wd, exist_ok=True)
    if spec.get('albedo_size'):
        L.bake_albedo(objs, spec['albedo_size'], os.path.join(wd, f'{name}_albedo.jpg'), special=special,
                      samples=spec.get('albedo_samples', 8))
    L.bake_ao(objs, spec.get('ao_size', 512), spec.get('ao_dist', 0.2), os.path.join(wd, f'{name}_ao.jpg'),
              samples=spec.get('ao_samples', 64), special=special)
    L.remove_env()
    path = os.path.join(OUT_DIR, f'{name}.glb')
    export(objs, path)
    if spec.get('save_blend'):
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(wd, f'{name}.blend'))
    s = inspect_glb.summarize(path)
    print(inspect_glb.report(s))
    s['build_seconds'] = round(time.time() - t0, 1)
    s['notes'] = spec.get('notes', '')
    if DO_PREVIEW:
        preview(name, spec, path)
    return s


# -----------------------------------------------------------------------------
# preview studio
# -----------------------------------------------------------------------------
def grid_material():
    m = L.material('_floor', '#8c8a86', rough=0.8)
    nb = L.NB(m)
    co = nb.xyz(nb.coord('Object'))

    def lines(v, freq, width):
        f = nb.math('FRACT', nb.mul(v, freq))
        d = nb.mn(f, nb.sub(1.0, f))
        return nb.math('LESS_THAN', d, width)
    l10 = nb.mx(lines(co[0], 10.0, 0.025), lines(co[1], 10.0, 0.025))
    l1 = nb.mx(lines(co[0], 1.0, 0.006), lines(co[1], 1.0, 0.006))
    c = nb.mix(l10, '#8c8a86', '#74726e')
    c = nb.mix(l1, c, '#4a4846')
    L.set_base_color(m, c)
    return m


def look_at(ob, target):
    d = (Vector(target) - ob.location).normalized()
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def fit_distance(cam_dir, target, corners, hfov, vfov, margin=0.88):
    fwd = -cam_dir
    up = Vector((0, 0, 1))
    if abs(fwd.dot(up)) > 0.98:
        up = Vector((0, 1, 0))
    right = fwd.cross(up).normalized()
    upv = right.cross(fwd).normalized()
    kh = math.tan(hfov / 2) * margin
    kv = math.tan(vfov / 2) * margin
    d = 0.0
    for c in corners:
        p = Vector(c) - Vector(target)
        x, y, z = p.dot(right), p.dot(upv), p.dot(fwd)
        d = max(d, abs(x) / kh - z, abs(y) / kv - z)
    return d


def area_light(name, loc, target, size, power, color=(1.0, 0.97, 0.92)):
    ld = bpy.data.lights.new(name, 'AREA')
    ld.size = size
    ld.energy = power
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(lo)
    lo.location = loc
    look_at(lo, target)
    return lo


def preview(name, spec, glb):
    reset()
    sc = bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=glb)
    objs = [o for o in sc.objects if o.type == 'MESH']
    pv = spec.get('preview', {})

    def set_emit(emit):
        for mname, (hexc, strength) in emit.items():
            m = bpy.data.materials.get(mname)
            if m:
                b = m.node_tree.nodes.get('Principled BSDF')
                b.inputs['Emission Color'].default_value = L.col4(hexc)
                b.inputs['Emission Strength'].default_value = strength
    lo = Vector((1e9, 1e9, 1e9))
    hi = -lo
    corners = []
    for o in objs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            corners.append(w)
            lo = Vector(map(min, lo, w))
            hi = Vector(map(max, hi, w))
    target = (lo + hi) / 2
    mats = {'floor': grid_material(), 'wall': L.material('_wall', '#b9b2a0', rough=0.85),
            'ceiling': L.material('_ceiling', '#d8d4c8', rough=0.9)}
    build_env(spec, mats)
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.cycles.max_bounces = 6
    sc.render.resolution_x = 640
    sc.render.resolution_y = 480
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = pv.get('exposure', 0.0)
    w = sc.world
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs[0].default_value = (0.55, 0.57, 0.6, 1.0)
    bg.inputs[1].default_value = pv.get('world', 0.25)
    cd = bpy.data.cameras.new('cam')
    cd.lens = pv.get('lens', 50.0)
    cd.sensor_width = 36.0
    cam = bpy.data.objects.new('cam', cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    hfov = 2 * math.atan(18.0 / cd.lens)
    vfov = 2 * math.atan(18.0 * 0.75 / cd.lens)
    env = spec.get('env', 'floor')
    views = pv.get('views', [{}])
    radius = (hi - lo).length / 2
    for vi, v in enumerate(views):
        az, el = math.radians(v.get('az', -35)), math.radians(v.get('el', 22))
        zoom = v.get('zoom', 1.0)
        tgt = Vector(v['target']) if 'target' in v else target
        set_emit(v.get('emit', {}))
        for o in objs:
            o.rotation_mode = 'XYZ'
            o.rotation_euler = (0, 0, 0)
        for oname, (axis, deg) in v.get('pose', {}).items():
            o = sc.objects.get(oname)
            if o:
                e = [0.0, 0.0, 0.0]
                e['XYZ'.index(axis)] = math.radians(deg)
                o.rotation_euler = e
        cdir = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
        dist = fit_distance(cdir, tgt, corners, hfov, vfov) / zoom
        cam.location = tgt + cdir * dist
        look_at(cam, tgt)
        cd.clip_start = 0.01
        cd.clip_end = 100
        for o in [o for o in sc.objects if o.type == 'LIGHT']:
            bpy.data.objects.remove(o, do_unlink=True)
        ld = max(2.0, radius * 3.0)
        kdir = Matrix.Rotation(math.radians(-55), 3, 'Z') @ cdir
        kdir.z = 0
        kdir.normalize()
        fdir = Matrix.Rotation(math.radians(70), 3, 'Z') @ cdir
        fdir.z = 0
        fdir.normalize()
        if env == 'ceiling' or pv.get('light_below'):
            kpos = target + (kdir * 0.8 + Vector((0, 0, -1.2))).normalized() * ld
            fpos = target + (fdir * 0.8 + Vector((0, 0, -0.6))).normalized() * ld
        else:
            kpos = target + (kdir * 0.8 + Vector((0, 0, 1.0))).normalized() * ld
            fpos = target + (fdir * 1.0 + Vector((0, 0, 0.4))).normalized() * ld
        P = pv.get('key', 1.0)
        area_light('key', kpos, target, max(1.0, radius), 45.0 * ld * ld * P)
        area_light('fill', fpos, target, max(1.5, radius * 1.5), 12.0 * ld * ld * P, (0.9, 0.95, 1.0))
        sc.render.filepath = os.path.join(PREV, f'{name}.png' if vi == 0 else f'{name}_{vi + 1}.png')
        t = time.time()
        bpy.ops.render.render(write_still=True)
        print(f'[{name}] preview {sc.render.filepath} {time.time() - t:.1f}s')


# -----------------------------------------------------------------------------
summary_path = os.path.join(WORK, 'summary.json')
summary = json.load(open(summary_path)) if os.path.exists(summary_path) else {}
failed = []
for n in TODO:
    try:
        s = run(n)
        if s:
            summary[n] = s
            json.dump(summary, open(summary_path, 'w'), indent=1)
    except Exception:
        traceback.print_exc()
        failed.append(n)
print('DONE', 'failed:' if failed else '', failed)
