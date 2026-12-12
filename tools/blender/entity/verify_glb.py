#!/usr/bin/env python3
"""
Inspect a skinned/animated GLB without any third-party packages.

    python3 tools/blender/entity/verify_glb.py public/models/entity/tall_one.glb

Prints: animation names + durations (and whether loops close), skin joint count,
triangle / vertex counts, vertex attributes, materials, and checks that no
animation translates the root joint (in-place animations).
"""
import json
import math
import struct
import sys

COMP = {5120: ('b', 1), 5121: ('B', 1), 5122: ('h', 2), 5123: ('H', 2), 5125: ('I', 4), 5126: ('f', 4)}
NCOMP = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


def load(path):
    data = open(path, 'rb').read()
    magic, version, length = struct.unpack_from('<4sII', data, 0)
    assert magic == b'glTF' and version == 2, 'not a glTF 2 binary'
    off = 12
    gltf, binchunk = None, b''
    while off < length:
        clen, ctype = struct.unpack_from('<I4s', data, off)
        chunk = data[off + 8: off + 8 + clen]
        if ctype == b'JSON':
            gltf = json.loads(chunk.decode('utf8'))
        elif ctype == b'BIN\x00':
            binchunk = chunk
        off += 8 + clen
    return gltf, binchunk, len(data)


def read_accessor(gltf, binchunk, idx):
    acc = gltf['accessors'][idx]
    bv = gltf['bufferViews'][acc['bufferView']]
    fmt, size = COMP[acc['componentType']]
    n = NCOMP[acc['type']]
    stride = bv.get('byteStride', size * n)
    base = bv.get('byteOffset', 0) + acc.get('byteOffset', 0)
    out = []
    for i in range(acc['count']):
        out.append(struct.unpack_from('<' + fmt * n, binchunk, base + i * stride))
    return out


def main(path):
    gltf, binchunk, nbytes = load(path)
    print(f'file: {path}  ({nbytes / 1024:.0f} KiB)')
    nodes = gltf['nodes']

    # ---- meshes
    tris = verts = 0
    for m in gltf.get('meshes', []):
        for p in m['primitives']:
            mode = p.get('mode', 4)
            nidx = gltf['accessors'][p['indices']]['count'] if 'indices' in p else \
                gltf['accessors'][p['attributes']['POSITION']]['count']
            if mode == 4:
                tris += nidx // 3
            verts += gltf['accessors'][p['attributes']['POSITION']]['count']
            print(f'mesh "{m.get("name")}": attributes {sorted(p["attributes"].keys())}, material {p.get("material")}')
            pos = gltf['accessors'][p['attributes']['POSITION']]
            print(f'  bounds min {[round(v, 3) for v in pos["min"]]}  max {[round(v, 3) for v in pos["max"]]}  (glTF Y-up)')
    print(f'triangles: {tris}   vertices: {verts}')
    for mat in gltf.get('materials', []):
        pbr = mat.get('pbrMetallicRoughness', {})
        print(f'material "{mat.get("name")}": baseColorFactor {pbr.get("baseColorFactor", [1, 1, 1, 1])}, '
              f'metallic {pbr.get("metallicFactor", 1)}, roughness {pbr.get("roughnessFactor", 1)}')

    # ---- skins
    for s in gltf.get('skins', []):
        joints = s['joints']
        print(f'skin "{s.get("name")}": {len(joints)} joints')
        print('  ' + ', '.join(nodes[j].get('name', str(j)) for j in joints))
    root_joint = None
    if gltf.get('skins'):
        joints = set(gltf['skins'][0]['joints'])
        children = {c for j in joints for c in nodes[j].get('children', [])}
        roots = [j for j in joints if j not in children]
        root_joint = roots[0] if roots else None
        print(f'  root joint: {nodes[root_joint].get("name")}' if root_joint is not None else '')

    # ---- animations
    anims = gltf.get('animations', [])
    print(f'animations: {len(anims)}')
    for a in anims:
        tmax = 0.0
        nframes = 0
        root_moves = 0.0
        loop_err = 0.0
        for ch in a['channels']:
            smp = a['samplers'][ch['sampler']]
            inp = gltf['accessors'][smp['input']]
            tmax = max(tmax, inp['max'][0])
            nframes = max(nframes, inp['count'])
            tgt = ch['target']
            if tgt.get('node') == root_joint and tgt['path'] == 'translation':
                vals = read_accessor(gltf, binchunk, smp['output'])
                root_moves = max(root_moves, max(math.dist(v, vals[0]) for v in vals))
            if tgt['path'] in ('rotation', 'translation', 'scale'):
                vals = read_accessor(gltf, binchunk, smp['output'])
                if len(vals) > 1:
                    if tgt['path'] == 'rotation':
                        d = abs(sum(x * y for x, y in zip(vals[0], vals[-1])))
                        loop_err = max(loop_err, math.degrees(2 * math.acos(min(1.0, d))))
                    else:
                        loop_err = max(loop_err, math.dist(vals[0], vals[-1]) * 100)
        print(f'  "{a.get("name")}": {tmax:.3f} s ({round(tmax * 24)} frames @24fps), {len(a["channels"])} channels, '
              f'max keys {nframes}, root translation drift {root_moves:.4f} m, first/last frame diff {loop_err:.2f} (deg | cm)')
    return gltf


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'public/models/entity/tall_one.glb')
