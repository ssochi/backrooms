"""
Blender (4.5) build + bake script for Level 0.

  blender -b -P tools/blender/build_level0.py -- [--chunks all|cx,cy;cx,cy] [--samples 160]
                                                  [--no-bake] [--no-export] [--save-blend]

* Builds one mesh per 19.2 m chunk (floor, ceiling, walls) from the generator output
  with a hand-packed lightmap UV atlas ("lm").
* Surrounds the map with a ring of linked "ghost" copies (the map wraps around),
  so light and bounce light cross the seams correctly.
* Places one area light per working ceiling fixture and bakes Cycles global
  illumination (direct + indirect diffuse, no albedo) into a float atlas per chunk:
  tools/level/out/bake/level0_c{cx}_{cy}.npy  (float16, H x W x 3)
* Exports each chunk as GLB to public/levels/level0/chunks/c{cx}_{cy}.glb
"""
import bpy
import bmesh
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
GEO = os.path.join(ROOT, 'tools', 'level', 'out', 'level0_geometry.json')
BAKE_DIR = os.path.join(ROOT, 'tools', 'level', 'out', 'bake')
CHUNK_DIR = os.path.join(ROOT, 'public', 'levels', 'level0', 'chunks')

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def arg(name, default=None):
    if name in argv:
        i = argv.index(name)
        return argv[i + 1] if i + 1 < len(argv) and not argv[i + 1].startswith('--') else True
    return default


SAMPLES = int(arg('--samples', 160))
DO_BAKE = not arg('--no-bake', False)
DO_EXPORT = not arg('--no-export', False)
SAVE_BLEND = arg('--save-blend', False)
LIGHT_W = float(arg('--light-watts', 55.0))   # power of one 1.2 m square 4-tube troffer

geo = json.load(open(GEO))
LAY = geo['layout']
SIZE = LAY['size']
H = LAY['wallHeight']
ATLAS = LAY['atlas']
CS = LAY['chunkSize']
NCH = LAY['nChunk']

sel = arg('--chunks', 'all')
if sel == 'all':
    TARGET = [(c['cx'], c['cy']) for c in geo['chunks']]
else:
    TARGET = [tuple(int(v) for v in p.split(',')) for p in sel.split(';')]


def bl(x, y, z):
    """three.js (x, y-up, z) -> blender (x, -z, y)"""
    return (x, -z, y)


# -----------------------------------------------------------------------------
# scene setup
# -----------------------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = SAMPLES
scene.cycles.use_adaptive_sampling = False
scene.cycles.max_bounces = 6
scene.cycles.diffuse_bounces = 4
scene.cycles.glossy_bounces = 0
scene.cycles.transmission_bounces = 0
scene.cycles.transparent_max_bounces = 0
scene.cycles.sample_clamp_indirect = 6.0
scene.cycles.use_light_tree = True
scene.render.threads_mode = 'AUTO'
scene.world = bpy.data.worlds.new('void')
scene.world.use_nodes = True
scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.0


def srgb_to_lin(c):
    return tuple(((v / 255.0 + 0.055) / 1.055) ** 2.4 if v / 255.0 > 0.04045 else v / 255.0 / 12.92 for v in c)


def make_mat(name, srgb, rough=0.95):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']
    lin = srgb_to_lin(srgb)
    bsdf.inputs['Base Color'].default_value = (*lin, 1.0)
    bsdf.inputs['Roughness'].default_value = rough
    if 'Specular IOR Level' in bsdf.inputs:
        bsdf.inputs['Specular IOR Level'].default_value = 0.15
    img_node = nt.nodes.new('ShaderNodeTexImage')
    img_node.name = 'BAKE_TARGET'
    uvn = nt.nodes.new('ShaderNodeUVMap')
    uvn.uv_map = 'lm'
    nt.links.new(uvn.outputs[0], img_node.inputs[0])
    nt.nodes.active = img_node
    return m


# average albedos of the in-game materials (sRGB) - these colour the bounce light
MAT_FLOOR = make_mat('L0_floor', (150, 136, 84))      # damp olive carpet
MAT_CEIL = make_mat('L0_ceiling', (196, 190, 160))    # yellowed acoustic tiles
MAT_WALL = make_mat('L0_wall', (206, 192, 118))       # mono-yellow wallpaper
MATS = [MAT_FLOOR, MAT_CEIL, MAT_WALL]


# -----------------------------------------------------------------------------
# geometry
# -----------------------------------------------------------------------------
def quad(bm, uvl, pts, uvs, mat_index, want_normal):
    """pts: 4 three.js points; uvs: 4 (u,v) texel coords"""
    vs = [bm.verts.new(bl(*p)) for p in pts]
    f = bm.faces.new(vs)
    f.material_index = mat_index
    f.normal_update()
    wn = bl(*want_normal)
    if f.normal.dot(wn) < 0:
        f.normal_flip()
        # keep uv order consistent with vertex order after flip
        loops = list(f.loops)
        # after flip, loop order reverses; map uvs by vertex
    vmap = {v: uv for v, uv in zip(vs, uvs)}
    for loop in f.loops:
        u, v = vmap[loop.vert]
        loop[uvl].uv = (u / ATLAS, v / ATLAS)
    return f


def build_chunk(ch):
    cx, cy = ch['cx'], ch['cy']
    ox, oz = ch['origin']
    S = ch['size']
    me = bpy.data.meshes.new(f'L0_c{cx}_{cy}')
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new('lm')
    # floor (+Y)
    u0, v0, u1, v1 = ch['floor_uv']
    quad(bm, uvl, [(ox, 0, oz), (ox + S, 0, oz), (ox + S, 0, oz + S), (ox, 0, oz + S)],
         [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], 0, (0, 1, 0))
    # ceiling (-Y)
    u0, v0, u1, v1 = ch['ceiling_uv']
    quad(bm, uvl, [(ox, H, oz), (ox + S, H, oz), (ox + S, H, oz + S), (ox, H, oz + S)],
         [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], 1, (0, -1, 0))
    # walls
    for w in ch['walls']:
        (ax, az), (bx, bz) = w['a'], w['b']
        nx, nz = w['n']
        u0, v0, u1, v1 = w['uv']
        quad(bm, uvl, [(ax, 0, az), (bx, 0, bz), (bx, H, bz), (ax, H, az)],
             [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], 2, (nx, 0, nz))
    bm.to_mesh(me)
    bm.free()
    for m in MATS:
        me.materials.append(m)
    ob = bpy.data.objects.new(f'L0_c{cx}_{cy}', me)
    scene.collection.objects.link(ob)
    return ob


t0 = time.time()
objs = {}
for ch in geo['chunks']:
    objs[(ch['cx'], ch['cy'])] = build_chunk(ch)

print(f'[build] {len(objs)} chunk meshes in {time.time() - t0:.1f}s', flush=True)

MARGIN = float(arg('--margin', 14.0))   # include lights this far beyond the baked chunk
ACTIVE_LIGHTS = [L for L in geo['lights'] if L['state'] in ('on', 'flicker')]


def wrapd(d):
    return (d + SIZE / 2) % SIZE - SIZE / 2


def setup_neighbourhood(cx, cy):
    """temporary linked copies of the 3x3 chunk neighbourhood (wrapped) + nearby lights"""
    temps, tlights = [], []
    for o in objs.values():
        o.hide_render = True
    objs[(cx, cy)].hide_render = False
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if dx == 0 and dy == 0:
                continue
            nx, ny = (cx + dx) % NCH, (cy + dy) % NCH
            offx = ((cx + dx) - nx) * CS
            offz = ((cy + dy) - ny) * CS
            g = bpy.data.objects.new(f'tmp_{nx}_{ny}', objs[(nx, ny)].data)
            g.location = bl(offx, 0, offz)
            scene.collection.objects.link(g)
            temps.append(g)
    ccx, ccz = (cx + 0.5) * CS, (cy + 0.5) * CS
    lim = CS / 2 + MARGIN
    for L in ACTIVE_LIGHTS:
        dx, dz = wrapd(L['x'] - ccx), wrapd(L['z'] - ccz)
        if abs(dx) > lim or abs(dz) > lim:
            continue
        ld = bpy.data.lights.new('tr', 'AREA')
        ld.shape = 'RECTANGLE'
        ld.size = L['w']
        ld.size_y = L['d']
        ld.energy = LIGHT_W
        ld.color = (1.0, 0.962, 0.875)
        lo = bpy.data.objects.new('tr', ld)
        lo.location = bl(ccx + dx, H - 0.012, ccz + dz)   # area lights emit along local -Z (down)
        scene.collection.objects.link(lo)
        tlights.append(lo)
    return temps, tlights


def teardown(temps, tlights):
    for o in temps:
        bpy.data.objects.remove(o, do_unlink=True)
    for o in tlights:
        ld = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.lights.remove(ld)


# -----------------------------------------------------------------------------
# bake
# -----------------------------------------------------------------------------
os.makedirs(BAKE_DIR, exist_ok=True)
os.makedirs(CHUNK_DIR, exist_ok=True)

if DO_BAKE:
    for (cx, cy) in TARGET:
        out_path = os.path.join(BAKE_DIR, f'level0_c{cx}_{cy}.npy')
        if arg('--skip-existing', False) and os.path.exists(out_path):
            continue
        ob = objs[(cx, cy)]
        temps, tlights = setup_neighbourhood(cx, cy)
        img = bpy.data.images.new(f'bake_{cx}_{cy}', ATLAS, ATLAS, float_buffer=True, alpha=False)
        for m in MATS:
            m.node_tree.nodes['BAKE_TARGET'].image = img
            m.node_tree.nodes.active = m.node_tree.nodes['BAKE_TARGET']
        for o in bpy.context.view_layer.objects:
            o.select_set(False)
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        t = time.time()
        bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, uv_layer='lm',
                            margin=6, margin_type='EXTEND', use_clear=True)
        px = np.empty(ATLAS * ATLAS * 4, np.float32)
        img.pixels.foreach_get(px)
        px = px.reshape(ATLAS, ATLAS, 4)[:, :, :3]       # row 0 = bottom (blender convention)
        np.save(out_path, px.astype(np.float16))
        print(f'[bake] chunk {cx},{cy} lights={len(tlights)} {time.time() - t:.1f}s  '
              f'mean={px.mean():.3f} p99={np.percentile(px, 99):.2f}', flush=True)
        bpy.data.images.remove(img)
        teardown(temps, tlights)

# -----------------------------------------------------------------------------
# export
# -----------------------------------------------------------------------------
if DO_EXPORT:
    # strip the bake nodes so the exporter writes plain named materials
    for m in MATS:
        nt = m.node_tree
        for n in list(nt.nodes):
            if n.type in ('TEX_IMAGE', 'UVMAP'):
                nt.nodes.remove(n)
    for (cx, cy), ob in objs.items():
        if (cx, cy) not in TARGET:
            continue
        for o in bpy.context.view_layer.objects:
            o.select_set(False)
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        path = os.path.join(CHUNK_DIR, f'c{cx}_{cy}.glb')
        bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True,
                                  export_apply=True, export_texcoords=True, export_normals=True,
                                  export_materials='EXPORT', export_yup=True, export_extras=False,
                                  export_animations=False)
    print('[export] done', flush=True)

if SAVE_BLEND:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'tools', 'level', 'out', 'level0.blend'))
print(f'[done] total {time.time() - t0:.1f}s', flush=True)
