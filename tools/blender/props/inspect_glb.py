#!/usr/bin/env python3
"""
Inspect prop GLBs (pure Python, no dependencies; also importable from Blender).

  python3 tools/blender/props/inspect_glb.py public/models/props/*.glb

Prints per file: nodes (name, translation), triangle count, bounds in glTF
space (x = width, y = height, z = depth; +z is the prop's front), materials
(occlusion / base colour / emissive textures and their texCoord), images.
"""
import json
import struct
import sys


def read_glb(path):
    with open(path, 'rb') as f:
        data = f.read()
    magic, _ver, length = struct.unpack_from('<4sII', data, 0)
    assert magic == b'glTF', 'not a GLB'
    off = 12
    js, binc = None, b''
    while off < length:
        clen, ctype = struct.unpack_from('<I4s', data, off)
        off += 8
        chunk = data[off:off + clen]
        off += clen
        if ctype == b'JSON':
            js = json.loads(chunk)
        elif ctype == b'BIN\x00':
            binc = chunk
    return js, binc


def image_size(b):
    if b[:8] == b'\x89PNG\r\n\x1a\n':
        return struct.unpack('>II', b[16:24])
    if b[:2] == b'\xff\xd8':
        i = 2
        while i < len(b) - 9:
            if b[i] != 0xFF:
                i += 1
                continue
            marker = b[i + 1]
            if marker in (0xC0, 0xC1, 0xC2):
                h, w = struct.unpack('>HH', b[i + 5:i + 9])
                return (w, h)
            seg = struct.unpack('>H', b[i + 2:i + 4])[0]
            i += 2 + seg
    return (0, 0)


def qrot(q, v):
    x, y, z, w = q
    vx, vy, vz = v
    # t = 2 * cross(q.xyz, v)
    tx = 2 * (y * vz - z * vy)
    ty = 2 * (z * vx - x * vz)
    tz = 2 * (x * vy - y * vx)
    return (vx + w * tx + (y * tz - z * ty),
            vy + w * ty + (z * tx - x * tz),
            vz + w * tz + (x * ty - y * tx))


def summarize(path):
    js, binc = read_glb(path)
    acc = js.get('accessors', [])
    mats = js.get('materials', [])
    texs = js.get('textures', [])
    imgs = js.get('images', [])
    out = {'file': path, 'nodes': [], 'materials': [], 'images': [], 'tris': 0}
    lo = [1e9] * 3
    hi = [-1e9] * 3

    def walk(ni, parent_t=(0, 0, 0)):
        n = js['nodes'][ni]
        t = n.get('translation', [0, 0, 0])
        r = n.get('rotation', [0, 0, 0, 1])
        T = [parent_t[i] + t[i] for i in range(3)]
        entry = {'name': n.get('name'), 'translation': [round(v, 4) for v in t]}
        if 'rotation' in n or 'scale' in n:
            entry['rotation'] = r
            entry['scale'] = n.get('scale', [1, 1, 1])
        if 'mesh' in n:
            m = js['meshes'][n['mesh']]
            tris = 0
            prims = []
            for p in m['primitives']:
                pa = acc[p['attributes']['POSITION']]
                cnt = acc[p['indices']]['count'] if 'indices' in p else pa['count']
                tris += cnt // 3
                for c in range(8):
                    corner = [pa['min'][i] if (c >> i) & 1 == 0 else pa['max'][i] for i in range(3)]
                    w = qrot(r, corner)
                    for i in range(3):
                        lo[i] = min(lo[i], w[i] + T[i])
                        hi[i] = max(hi[i], w[i] + T[i])
                prims.append({'material': mats[p['material']].get('name') if 'material' in p else None,
                              'tris': cnt // 3,
                              'attributes': sorted(p['attributes'].keys())})
            entry['mesh'] = m.get('name')
            entry['tris'] = tris
            entry['primitives'] = prims
            out['tris'] += tris
        out['nodes'].append(entry)
        for c in n.get('children', []):
            walk(c, T)

    for ni in js['scenes'][js.get('scene', 0)]['nodes']:
        walk(ni)
    for m in mats:
        pbr = m.get('pbrMetallicRoughness', {})
        e = {'name': m.get('name'),
             'baseColorFactor': [round(v, 3) for v in pbr.get('baseColorFactor', [1, 1, 1, 1])],
             'metallic': pbr.get('metallicFactor', 1.0), 'roughness': pbr.get('roughnessFactor', 1.0)}
        for key, d in (('baseColorTexture', pbr.get('baseColorTexture')),
                       ('occlusionTexture', m.get('occlusionTexture')),
                       ('emissiveTexture', m.get('emissiveTexture')),
                       ('normalTexture', m.get('normalTexture')),
                       ('metallicRoughnessTexture', pbr.get('metallicRoughnessTexture'))):
            if d is not None:
                src = texs[d['index']].get('source')
                e[key] = {'image': imgs[src].get('name') if src is not None else None,
                          'texCoord': d.get('texCoord', 0)}
        if 'emissiveFactor' in m:
            e['emissiveFactor'] = [round(v, 3) for v in m['emissiveFactor']]
        if m.get('extensions'):
            e['extensions'] = sorted(m['extensions'].keys())
        out['materials'].append(e)
    for im in imgs:
        bv = js['bufferViews'][im['bufferView']]
        b = binc[bv.get('byteOffset', 0):bv.get('byteOffset', 0) + bv['byteLength']]
        out['images'].append({'name': im.get('name'), 'mime': im.get('mimeType'),
                              'size': image_size(b), 'bytes': bv['byteLength']})
    out['bounds_min'] = [round(v, 4) for v in lo]
    out['bounds_max'] = [round(v, 4) for v in hi]
    out['dims'] = [round(hi[i] - lo[i], 4) for i in range(3)]
    out['extensionsUsed'] = js.get('extensionsUsed', [])
    return out


def report(s):
    lines = [f"== {s['file']}",
             f"   tris {s['tris']}  dims W {s['dims'][0]:.3f} x H {s['dims'][1]:.3f} x D {s['dims'][2]:.3f} m"
             f"  min {s['bounds_min']} max {s['bounds_max']}"]
    for n in s['nodes']:
        lines.append(f"   node {n['name']!r} t={n['translation']} mesh={n.get('mesh')!r} tris={n.get('tris')}")
        for p in n.get('primitives', []):
            lines.append(f"      prim mat={p['material']!r} tris={p['tris']} attrs={p['attributes']}")
    for m in s['materials']:
        extra = {k: v for k, v in m.items() if k not in ('name',)}
        lines.append(f"   mat {m['name']!r} {extra}")
    for im in s['images']:
        lines.append(f"   img {im['name']!r} {im['mime']} {im['size'][0]}x{im['size'][1]} {im['bytes'] // 1024} KiB")
    if s['extensionsUsed']:
        lines.append(f"   extensionsUsed {s['extensionsUsed']}")
    return '\n'.join(lines)


if __name__ == '__main__':
    for p in sys.argv[1:]:
        print(report(summarize(p)))
