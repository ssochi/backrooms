#!/usr/bin/env python3
"""
Wrap v1's Level 0 (public/levels/level0) as a zone (public/zones/l0_v1), so
the zone runtime can run the old content unchanged while the new lobby is
built. Files are referenced from their v1 place, not copied.

  python3 tools/zones/convert_v1.py
"""
import base64
import json
import os
import zlib

import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
V1 = os.path.join(ROOT, 'public', 'levels', 'level0')
OUT = os.path.join(ROOT, 'public', 'zones', 'l0_v1')


def b64(a):
    return base64.b64encode(zlib.compress(np.ascontiguousarray(a).tobytes(), 9)).decode('ascii')


def main():
    L = json.load(open(os.path.join(V1, 'layout.json')))
    M = json.load(open(os.path.join(V1, 'lightmaps.json')))
    col = np.array(Image.open(os.path.join(V1, 'collision.png')).convert('L'))
    move = (col > 127).astype(np.uint8)          # SOLID
    sight = move.copy()                          # v1 walls are all full height
    height = np.zeros(move.shape, '<i2')
    os.makedirs(OUT, exist_ok=True)
    n = L['nChunk']
    lights = []
    for i, l in enumerate(L['lights']):
        lights.append({'id': i, 'kind': 'troffer', 'pos': [l['x'], L['wallHeight'] - 0.012, l['z']],
                       'size': [l['w'], l['d']], 'state': l['state'], 'circuit': 'main', 'power': 55,
                       'cell': l['cell']})
    zone = {
        'zone': 'l0_v1', 'kind': 'lobby', 'wrap': True, 'seed': L['seed'],
        'size': [L['size'], L['size']], 'px': L['px'], 'chunk': L['chunkSize'], 'nChunk': [n, n],
        'ceil': L['wallHeight'],
        # v1 chunk materials -> kits
        'surfaces': {'L0_floor': {'kit': 'carpet_l0'}, 'L0_wall': {'kit': 'wall_l0'}, 'L0_ceiling': {'kit': 'ceiling_l0'}},
        'lights': lights,
        'features': L['features'],
        'gaps': L.get('gaps', []),
        'hc': L['hc'],
        'chunks': [{'cx': cx, 'cz': cz, 'model': f'/levels/level0/chunks/c{cx}_{cz}.glb'} for cz in range(n) for cx in range(n)],
        'lm': {
            'enc': 'sqrt', 'lmax': M['lmax'],
            'chunks': {f"{c['cx']}_{c['cy']}": {'file': '/levels/level0/' + c['file']} for c in M['chunks']},
            'probe': {'file': '/levels/level0/probe.webp', 'res': [M['probeRes'], M['probeRes']], 'cell': M['probeMeters']},
        },
    }
    json.dump(zone, open(os.path.join(OUT, 'zone.json'), 'w'), separators=(',', ':'))
    json.dump({'w': move.shape[1], 'h': move.shape[0], 'px': L['px'], 'enc': 'deflate-b64',
               'move': b64(move), 'sight': b64(sight), 'height': b64(height)},
              open(os.path.join(OUT, 'rasters.json'), 'w'), separators=(',', ':'))
    print('[convert_v1] ->', OUT)


if __name__ == '__main__':
    main()
