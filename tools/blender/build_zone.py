"""
Blender (4.5) build + bake for one zone written by tools/zones/zonekit.py.

  blender -b -P tools/blender/build_zone.py -- <zone> [--chunks all|cx,cz;cx,cz]
          [--samples N] [--force] [--no-bake] [--no-export] [--save-blend]

Reads   tools/zones/out/<zone>/src.json
Writes  tools/zones/out/<zone>/bake/c{cx}_{cz}.npy   float16 H x W x 3, row 0 = bottom (Blender)
        tools/zones/out/<zone>/atlas.json             per chunk: atlas size, density scale
        tools/zones/out/<zone>/manifest.json          per chunk: input hash, bake time
        public/zones/<zone>/chunks/c{cx}_{cz}.glb     TEXCOORD_0 = material uv (metres),
                                                      TEXCOORD_1 = lightmap; materials named
                                                      after the zone's surfaces

* Every face is its own rectangle island in its chunk's lightmap atlas, sized
  by its density tier (texels per metre), packed with a skyline packer into
  the smallest atlas that fits (256..1024).
* A chunk is baked with its neighbours visible (wrapped copies for wrapping
  zones) and the lights within reach; Cycles DIFFUSE direct + indirect, no
  albedo (the game multiplies its own textures in).
* A chunk whose inputs (its faces, its neighbours' faces, lights in reach,
  surface colours, settings) hash the same as last time is not baked again.
"""
import bpy
import bmesh
import hashlib
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
VERSION = 'bz2'

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ZONE = argv[0] if argv and not argv[0].startswith('--') else None
if not ZONE:
    raise SystemExit('usage: build_zone.py -- <zone> [options]')


def arg(name, default=None):
    if name in argv:
        i = argv.index(name)
        return argv[i + 1] if i + 1 < len(argv) and not argv[i + 1].startswith('--') else True
    return default


SRC_DIR = os.path.join(ROOT, 'tools', 'zones', 'out', ZONE)
BAKE_DIR = os.path.join(SRC_DIR, 'bake')
PUB_DIR = os.path.join(ROOT, 'public', 'zones', ZONE)
CHUNK_DIR = os.path.join(PUB_DIR, 'chunks')
src = json.load(open(os.path.join(SRC_DIR, 'src.json')))

SAMPLES = int(arg('--samples', src.get('samples', 64)))
DO_BAKE = not arg('--no-bake', False)
DO_EXPORT = not arg('--no-export', False)
FORCE = bool(arg('--force', False))
MARGIN = float(arg('--margin', 14.0))
PAD = 2                                   # texels of padding around each island
SIZES = [256, 384, 512, 640, 768, 896, 1024]
W, D = src['size']
CS = src['chunk']
NCX, NCZ = src['nChunk']
WRAP = src['wrap']
TIERS = src['tiers']


def bl(x, y, z):
    """three.js (x, y-up, z) -> blender (x, -z, y)"""
    return (x, -z, y)


# ----------------------------------------------------------------------------- scene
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


MATS = {}
for name, s in src['surfaces'].items():
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = (*srgb_to_lin(s['bake']), 1.0)
    bsdf.inputs['Roughness'].default_value = 0.92
    if 'Specular IOR Level' in bsdf.inputs:
        bsdf.inputs['Specular IOR Level'].default_value = 0.15
    if s.get('emit'):
        # a surface that glows in the bake (a TV screen, a lit sign panel)
        bsdf.inputs['Emission Color'].default_value = (*srgb_to_lin(s['emit'][:3]), 1.0)
        bsdf.inputs['Emission Strength'].default_value = float(s['emit'][3]) if len(s['emit']) > 3 else 1.0
    img_node = nt.nodes.new('ShaderNodeTexImage')
    img_node.name = 'BAKE_TARGET'
    uvn = nt.nodes.new('ShaderNodeUVMap')
    uvn.uv_map = 'lm'
    nt.links.new(uvn.outputs[0], img_node.inputs[0])
    nt.nodes.active = img_node
    MATS[name] = m
MAT_NAMES = list(MATS.keys())
MAT_INDEX = {n: i for i, n in enumerate(MAT_NAMES)}


# ----------------------------------------------------------------------------- packing
class Skyline:
    def __init__(self, size):
        self.size = size
        self.sky = [[0, 0, size]]   # x, y, width

    def _fit(self, i, w, h):
        x = self.sky[i][0]
        if x + w > self.size:
            return None
        y, wl, j = 0, w, i
        while wl > 0:
            if j >= len(self.sky):
                return None
            y = max(y, self.sky[j][1])
            if y + h > self.size:
                return None
            wl -= self.sky[j][2]
            j += 1
        return y

    def insert(self, w, h):
        best = None
        for i in range(len(self.sky)):
            for rot in (False, True):
                ww, hh = (h, w) if rot else (w, h)
                y = self._fit(i, ww, hh)
                if y is None:
                    continue
                key = (y + hh, self.sky[i][0])
                if best is None or key < best[0]:
                    best = (key, i, y, ww, hh, rot)
        if best is None:
            return None
        _, i, y, ww, hh, rot = best
        x = self.sky[i][0]
        self.sky.insert(i, [x, y + hh, ww])
        j = i + 1
        while j < len(self.sky):
            px, py, pw = self.sky[j]
            prev = self.sky[j - 1]
            if px < prev[0] + prev[2]:
                shrink = prev[0] + prev[2] - px
                self.sky[j][0] += shrink
                self.sky[j][2] -= shrink
                if self.sky[j][2] <= 0:
                    self.sky.pop(j)
                    continue
                break
            break
        # merge equal heights
        j = 0
        while j < len(self.sky) - 1:
            if self.sky[j][1] == self.sky[j + 1][1]:
                self.sky[j][2] += self.sky[j + 1][2]
                self.sky.pop(j + 1)
            else:
                j += 1
        return x, y, rot


def face_basis(n, pts):
    """orthonormal (u, v) in the face plane; v up for walls, v = north for floors"""
    nx, ny, nz = n
    if abs(ny) > 0.9:
        u = (1.0, 0.0, 0.0)
        v = (0.0, 0.0, -1.0)
    elif abs(ny) < 0.1:
        h = math.hypot(nx, nz)
        u = (nz / h, 0.0, -nx / h)
        v = (0.0, 1.0, 0.0)
    else:
        e = [pts[1][k] - pts[0][k] for k in range(3)]
        L = math.sqrt(sum(c * c for c in e)) or 1.0
        u = tuple(c / L for c in e)
        v = (ny * u[2] - nz * u[1], nz * u[0] - nx * u[2], nx * u[1] - ny * u[0])
    return u, v


def plan_chunk(faces, scale=1.0):
    """faces: list of dicts with p (points, three coords), n, tier.
    returns (atlas size, [uv lists]) or None"""
    rects = []
    for f in faces:
        u, v = face_basis(f['n'], f['p'])
        pu = [sum(p[k] * u[k] for k in range(3)) for p in f['p']]
        pv = [sum(p[k] * v[k] for k in range(3)) for p in f['p']]
        d = TIERS.get(f['tier'], 20.0) * scale
        eu, ev = max(pu) - min(pu), max(pv) - min(pv)
        tw = max(1, int(math.ceil(eu * d - 1e-6)))
        th = max(1, int(math.ceil(ev * d - 1e-6)))
        rects.append((tw + 2 * PAD, th + 2 * PAD, pu, pv, tw, th))
    area = sum(r[0] * r[1] for r in rects)
    for S in SIZES:
        if S * S < area * 1.08:
            continue
        sk = Skyline(S)
        order = sorted(range(len(rects)), key=lambda i: -max(rects[i][0], rects[i][1]))
        place = [None] * len(rects)
        ok = True
        for i in order:
            r = sk.insert(rects[i][0], rects[i][1])
            if r is None:
                ok = False
                break
            place[i] = r
        if not ok:
            continue
        uvs = []
        floors = []
        for i, (rw, rh, pu, pv, tw, th) in enumerate(rects):
            x, y, rot = place[i]
            u0, v0 = min(pu), min(pv)
            eu = (max(pu) - u0) or 1.0
            ev = (max(pv) - v0) or 1.0
            f = faces[i]
            if f['n'][1] > 0.9:
                # where an up-facing face lives in the atlas (for the probe map)
                xs = [p[0] for p in f['p']]
                zs = [p[2] for p in f['p']]
                floors.append([round(min(xs), 4), round(min(zs), 4), round(max(xs), 4), round(max(zs), 4),
                               round(f['p'][0][1], 4), x + PAD, y + PAD, tw, th, 1 if rot else 0])
            out = []
            for a, b in zip(pu, pv):
                fu = (a - u0) / eu      # 0..1 across the face
                fv = (b - v0) / ev
                if rot:
                    tx = x + PAD + fv * th
                    ty = y + PAD + fu * tw
                else:
                    tx = x + PAD + fu * tw
                    ty = y + PAD + fv * th
                out.append((tx / S, ty / S))
            uvs.append(out)
        return S, uvs, floors
    return None


# ----------------------------------------------------------------------------- chunks
by_chunk = {}
for q in src['quads']:
    by_chunk.setdefault(tuple(q['c']), []).append(q)

atlas_info = {}
objs = {}


def build_chunk(key):
    faces = by_chunk.get(key, [])
    if not faces:
        return None
    scale = 1.0
    plan = None
    while plan is None:
        plan = plan_chunk(faces, scale)
        if plan is None:
            scale *= 0.9
    S, lm_uvs, floors = plan
    atlas_info[f'{key[0]}_{key[1]}'] = {'size': S, 'scale': round(scale, 3), 'faces': len(faces), 'floors': floors}
    me = bpy.data.meshes.new(f'z_c{key[0]}_{key[1]}')
    bm = bmesh.new()
    uv0 = bm.loops.layers.uv.new('uv0')
    uvl = bm.loops.layers.uv.new('lm')
    for f, luv in zip(faces, lm_uvs):
        vs = [bm.verts.new(bl(*p)) for p in f['p']]
        try:
            face = bm.faces.new(vs)
        except ValueError:
            continue
        face.material_index = MAT_INDEX[f['m']]
        face.normal_update()
        wn = bl(*f['n'])
        vmap0 = {v: t for v, t in zip(vs, f['uv'])}
        vmapl = {v: t for v, t in zip(vs, luv)}
        if face.normal.dot(wn) < 0:
            face.normal_flip()
        for loop in face.loops:
            loop[uv0].uv = vmap0[loop.vert]
            loop[uvl].uv = vmapl[loop.vert]
    bm.to_mesh(me)
    bm.free()
    for n in MAT_NAMES:
        me.materials.append(MATS[n])
    ob = bpy.data.objects.new(f'z_c{key[0]}_{key[1]}', me)
    scene.collection.objects.link(ob)
    return ob


t0 = time.time()
for cz in range(NCZ):
    for cx in range(NCX):
        ob = build_chunk((cx, cz))
        if ob:
            objs[(cx, cz)] = ob
print(f'[build] {len(objs)} chunks in {time.time() - t0:.1f}s', flush=True)
os.makedirs(SRC_DIR, exist_ok=True)
json.dump(atlas_info, open(os.path.join(SRC_DIR, 'atlas.json'), 'w'), indent=1)

sel = arg('--chunks', 'all')
TARGET = list(objs.keys()) if sel in ('all', True) else [tuple(int(v) for v in p.split(',')) for p in sel.split(';')]


# ----------------------------------------------------------------------------- lights
def wrapd(d, size):
    return (d + size / 2) % size - size / 2 if WRAP else d


def lights_for(cx, cz):
    ccx, ccz = (cx + 0.5) * CS, (cz + 0.5) * CS
    lim = CS / 2 + MARGIN
    out = []
    for L in src['lights']:
        if L['state'] not in ('on', 'flicker'):
            continue
        dx, dz = wrapd(L['pos'][0] - ccx, W), wrapd(L['pos'][2] - ccz, D)
        if abs(dx) > lim or abs(dz) > lim:
            continue
        out.append((L, ccx + dx, ccz + dz))
    return out


def _pos_of(rec):
    if 'box' in rec:
        b = rec['box']
        return (b[0] + b[3]) / 2, (b[2] + b[5]) / 2
    return rec['pos'][0], rec['pos'][2]


def near_chunk(recs, cx, cz):
    """the records (props, occluders) within reach of chunk (cx, cz)"""
    ccx, ccz = (cx + 0.5) * CS, (cz + 0.5) * CS
    lim = CS / 2 + MARGIN
    out = []
    for r in recs:
        x, z = _pos_of(r)
        if abs(wrapd(x - ccx, W)) <= lim and abs(wrapd(z - ccz, D)) <= lim:
            out.append(r)
    return out


OCC_MATS = {}


PROP_TEMPLATES = {}


def prop_template(model):
    """a library model's meshes (imported once, kept out of the scene)"""
    if model in PROP_TEMPLATES:
        return PROP_TEMPLATES[model]
    path = os.path.join(ROOT, 'public', 'models', 'props', model + '.glb')
    if not os.path.exists(path):
        print(f'[bake] missing prop model {model}', flush=True)
        PROP_TEMPLATES[model] = []
        return []
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    out = [(o.data, o.matrix_world.copy()) for o in new if o.type == 'MESH']
    for o in new:
        for c in list(o.users_collection):
            c.objects.unlink(o)
    PROP_TEMPLATES[model] = out
    return out


def make_prop(rec, cx, cz):
    """a static library prop (furniture...) as a shadow caster in the bake, at the
    wrap copy nearest chunk (cx, cz)"""
    from mathutils import Matrix
    x, y, z = rec['pos']
    ccx, ccz = (cx + 0.5) * CS, (cz + 0.5) * CS
    x = wrapd(x - ccx, W) + ccx
    z = wrapd(z - ccz, D) + ccz
    s = rec.get('scale', 1.0)
    # yaw about the vertical, then an optional tilt about the model's own x
    # (three.js rotation order 'YXZ', as the game places it)
    M = (Matrix.Translation(bl(x, y, z)) @ Matrix.Rotation(rec.get('yaw', 0.0), 4, 'Z')
         @ Matrix.Rotation(rec.get('tilt', 0.0), 4, 'X') @ Matrix.Scale(s, 4))
    out = []
    for me, mw in prop_template(rec['model']):
        ob = bpy.data.objects.new('prop', me)
        ob.matrix_world = M @ mw
        scene.collection.objects.link(ob)
        out.append(ob)
    return out


def make_occluder(rec, cx, cz):
    """a bake-only box at the wrap copy nearest chunk (cx, cz)"""
    import bmesh as _bm
    x0, y0, z0, x1, y1, z1 = rec['box']
    ccx, ccz = (cx + 0.5) * CS, (cz + 0.5) * CS
    ox = wrapd((x0 + x1) / 2 - ccx, W) + ccx - (x0 + x1) / 2
    oz = wrapd((z0 + z1) / 2 - ccz, D) + ccz - (z0 + z1) / 2
    col = tuple(rec.get('color', (120, 120, 120)))
    if col not in OCC_MATS:
        m = bpy.data.materials.new('occ')
        m.use_nodes = True
        b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (*srgb_to_lin(col), 1.0)
        b.inputs['Roughness'].default_value = 0.9
        OCC_MATS[col] = m
    me = bpy.data.meshes.new('occ')
    bm = _bm.new()
    _bm.ops.create_cube(bm, size=1.0)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(OCC_MATS[col])
    ob = bpy.data.objects.new('occ', me)
    ob.location = bl((x0 + x1) / 2 + ox, (y0 + y1) / 2, (z0 + z1) / 2 + oz)
    ob.scale = (x1 - x0, z1 - z0, y1 - y0)   # blender axes: x, -z (depth), y (up)
    scene.collection.objects.link(ob)
    return ob


def aim(lo, d):
    """point a light's local -Z along three.js direction d"""
    import mathutils
    v = bl(*d)
    vec = mathutils.Vector(v).normalized()
    lo.rotation_euler = vec.to_track_quat('-Z', 'Y').to_euler()


def make_light(L, x, z):
    kind = L['kind']
    shape = {'troffer': 'rect', 'troffer_2x4': 'rect', 'linear': 'rect', 'bulkhead': 'rect', 'exit_sign': 'rect',
             'red_window': 'rect', 'green_crack': 'rect', 'tv': 'rect', 'round': 'disk', 'recessed': 'disk',
             'bulb': 'point', 'pilot': 'point', 'lamp': 'point', 'work_lamp': 'spot', 'glow': 'point'}.get(kind, 'rect')
    y = L['pos'][1]
    if shape == 'point':
        ld = bpy.data.lights.new('l', 'POINT')
        ld.shadow_soft_size = 0.04
    elif shape == 'spot':
        ld = bpy.data.lights.new('l', 'SPOT')
        ld.spot_size = L.get('angle', 1.2)
        ld.spot_blend = 0.35
        ld.shadow_soft_size = 0.06
    else:
        ld = bpy.data.lights.new('l', 'AREA')
        sz = L['size']
        if shape == 'disk':
            ld.shape = 'DISK'
            ld.size = sz if not isinstance(sz, list) else sz[0]
        else:
            ld.shape = 'RECTANGLE'
            ld.size = sz[0] if isinstance(sz, list) else sz
            ld.size_y = sz[1] if isinstance(sz, list) else sz
    ld.energy = L['power']
    ld.color = tuple(L['color'])
    lo = bpy.data.objects.new('l', ld)
    lo.location = bl(x, y, z)
    if 'dir' in L:
        aim(lo, L['dir'])
    elif L.get('yaw'):
        lo.rotation_euler = (0, 0, L['yaw'])
    scene.collection.objects.link(lo)
    return lo


# ----------------------------------------------------------------------------- hashing
def chunk_hash(cx, cz, v2=True):
    """what a chunk's bake depends on. v2 hashes only the surfaces its
    neighbourhood uses (adding a surface elsewhere does not rebake it); v1
    (all surfaces) is still accepted from older manifests."""
    h = hashlib.sha1()
    h.update(VERSION.encode())
    if v2:
        used = set()
        for dz in (-1, 0, 1):
            for dx in (-1, 0, 1):
                nx, nz = cx + dx, cz + dz
                if WRAP:
                    nx, nz = nx % NCX, nz % NCZ
                for q in by_chunk.get((nx, nz), []):
                    used.add(q['m'])
        surf = {k: v for k, v in src['surfaces'].items() if k in used}
        h.update(b'v2')
    else:
        surf = src['surfaces']
    h.update(json.dumps([SAMPLES, MARGIN, PAD, surf, TIERS], sort_keys=True).encode())
    for dz in (-1, 0, 1):
        for dx in (-1, 0, 1):
            nx, nz = cx + dx, cz + dz
            if WRAP:
                nx, nz = nx % NCX, nz % NCZ
            elif not (0 <= nx < NCX and 0 <= nz < NCZ):
                continue
            h.update(json.dumps(by_chunk.get((nx, nz), []), sort_keys=True).encode())
    for L, x, z in lights_for(cx, cz):
        h.update(json.dumps([L, round(x, 3), round(z, 3)], sort_keys=True).encode())
    # props and bake occluders near this chunk (none nearby hashes as before: '[]')
    near_props = near_chunk(src.get('props', []), cx, cz)
    h.update(json.dumps(near_props, sort_keys=True).encode())
    # a chunk baked while some of its prop models were still missing bakes
    # again once they exist (nothing is added when every model is there)
    missing = sorted({r['model'] for r in near_props
                      if not os.path.exists(os.path.join(ROOT, 'public', 'models', 'props', r['model'] + '.glb'))})
    if missing:
        h.update(json.dumps(['missing', missing]).encode())
    occ = near_chunk(src.get('occluders', []), cx, cz)
    if occ:
        h.update(json.dumps(occ, sort_keys=True).encode())
    if not WRAP:
        # everything is visible in a small zone
        h.update(json.dumps(sorted(by_chunk.keys())).encode())
    return h.hexdigest()[:16]


manifest_path = os.path.join(SRC_DIR, 'manifest.json')
manifest = json.load(open(manifest_path)) if os.path.exists(manifest_path) else {}


# ----------------------------------------------------------------------------- bake
def neighbourhood(cx, cz):
    temps = []
    for o in objs.values():
        o.hide_render = True
    if not WRAP:
        for o in objs.values():
            o.hide_render = False
        return temps
    objs[(cx, cz)].hide_render = False
    for dz in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx == 0 and dz == 0:
                continue
            nx, nz = (cx + dx) % NCX, (cz + dz) % NCZ
            if (nx, nz) not in objs:
                continue
            offx = ((cx + dx) - nx) * CS
            offz = ((cz + dz) - nz) * CS
            if offx == 0 and offz == 0:
                objs[(nx, nz)].hide_render = False
                continue
            g = bpy.data.objects.new(f'ghost_{nx}_{nz}', objs[(nx, nz)].data)
            g.location = bl(offx, 0, offz)
            scene.collection.objects.link(g)
            temps.append(g)
    return temps


os.makedirs(BAKE_DIR, exist_ok=True)
os.makedirs(CHUNK_DIR, exist_ok=True)
baked = 0
if DO_BAKE:
    for key in TARGET:
        if key not in objs:
            continue
        cx, cz = key
        name = f'c{cx}_{cz}'
        out_path = os.path.join(BAKE_DIR, name + '.npy')
        hsh = chunk_hash(cx, cz)
        rec = manifest.get(name, {})
        if not FORCE and os.path.exists(out_path):
            if rec.get('hash') == hsh:
                continue
            if rec.get('hash') == chunk_hash(cx, cz, v2=False):
                # baked under the v1 hash and nothing it depends on changed
                rec['hash'] = hsh
                json.dump(manifest, open(manifest_path, 'w'), indent=1)
                continue
        S = atlas_info[f'{cx}_{cz}']['size']
        temps = neighbourhood(cx, cz)
        tl = [make_light(L, x, z) for (L, x, z) in lights_for(cx, cz)]
        occs = [make_occluder(r, cx, cz) for r in near_chunk(src.get('occluders', []), cx, cz)]
        pobs = [o for r in near_chunk(src.get('props', []), cx, cz) if r.get('static', True) for o in make_prop(r, cx, cz)]
        img = bpy.data.images.new('bake_' + name, S, S, float_buffer=True, alpha=False)
        for m in MATS.values():
            m.node_tree.nodes['BAKE_TARGET'].image = img
            m.node_tree.nodes.active = m.node_tree.nodes['BAKE_TARGET']
        ob = objs[key]
        bpy.context.view_layer.update()
        for o in scene.objects:
            o.select_set(False)
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        ob.data.uv_layers.active = ob.data.uv_layers['lm']
        t = time.time()
        bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, uv_layer='lm',
                            margin=PAD + 2, margin_type='EXTEND', use_clear=True)
        px = np.empty(S * S * 4, np.float32)
        img.pixels.foreach_get(px)
        px = px.reshape(S, S, 4)[:, :, :3]
        np.save(out_path, px.astype(np.float16))
        dt = time.time() - t
        manifest[name] = {'hash': hsh, 'seconds': round(dt, 1), 'size': S, 'samples': SAMPLES}
        json.dump(manifest, open(manifest_path, 'w'), indent=1)
        print(f'[bake] {ZONE} {name} {S}px lights={len(tl)} {dt:.1f}s mean={px.mean():.3f} '
              f'p99={np.percentile(px, 99):.2f}', flush=True)
        baked += 1
        bpy.data.images.remove(img)
        for o in temps:
            bpy.data.objects.remove(o, do_unlink=True)
        for o in occs:
            me = o.data
            bpy.data.objects.remove(o, do_unlink=True)
            bpy.data.meshes.remove(me)
        for o in pobs:
            bpy.data.objects.remove(o, do_unlink=True)
        for o in tl:
            ld = o.data
            bpy.data.objects.remove(o, do_unlink=True)
            bpy.data.lights.remove(ld)
        for o in objs.values():
            o.hide_render = False

# ----------------------------------------------------------------------------- export
if DO_EXPORT:
    for m in MATS.values():
        nt = m.node_tree
        for n in list(nt.nodes):
            if n.type in ('TEX_IMAGE', 'UVMAP'):
                nt.nodes.remove(n)
    for key, ob in objs.items():
        bpy.context.view_layer.update()
        for o in scene.objects:
            o.select_set(False)
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        # drop unused material slots so the file lists only what it uses
        used = {p.material_index for p in ob.data.polygons}
        path = os.path.join(CHUNK_DIR, f'c{key[0]}_{key[1]}.glb')
        bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True,
                                  export_apply=True, export_texcoords=True, export_normals=True,
                                  export_materials='EXPORT', export_yup=True, export_extras=False,
                                  export_animations=False)
    print('[export] done', flush=True)

if arg('--save-blend', False):
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(SRC_DIR, ZONE + '.blend'))
print(f'[done] {ZONE}: baked {baked} chunks, total {time.time() - t0:.1f}s', flush=True)
