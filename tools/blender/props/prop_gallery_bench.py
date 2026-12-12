"""
gallery_bench - a museum gallery bench, 1.60 x 0.45 x 0.45 m: a 10 cm dark brown leather
upholstered top (tight, rounded edges, a welt along the top edge, black fabric-covered
base board underneath) on two brushed stainless steel sled legs (50 x 20 mm flat bar bent
into rounded rectangles), black glides. Clean: only faint seat creases, a little sheen
wear on the top and a few fingerprints on the steel.

Origin: floor, centre. Long axis X; either long side can be the front (-Y = glTF +Z).
"""
import math

import props_lib as L
import props_lib_cellar as LC

W, D = 1.60, 0.45
Z0, Z1 = 0.352, 0.450           # upholstered top
LEG_X = 0.60
BAR = 0.020                     # in-plane width of the flat bar
THK = 0.050                     # bar thickness along X


def build():
    leather = L.material('bench_leather', '#2e221c', rough=0.42)
    steel = L.material('bench_steel', '#bdbdb8', rough=0.3, metal=0.95)
    base = L.material('bench_base', '#141414', rough=0.85)
    glide = L.material('bench_glide', '#0c0c0c', rough=0.6)

    def creases(nb, pos):
        x, y, z = nb.xyz(pos)
        top = nb.math('GREATER_THAN', nb.xyz(nb.geom('Normal'))[2], 0.8)
        v = nb.new('ShaderNodeCombineXYZ')
        nb._in(v.inputs[0], nb.mul(x, 6.0))
        nb._in(v.inputs[1], nb.mul(y, 30.0))
        nb._in(v.inputs[2], z)
        w = nb.remap(nb.wave(v.outputs[0], scale=1.0, distort=4.0, detail=2.0, direction='Y'), 0.82, 0.95)
        seat = nb.mx(nb.remap(nb.math('ABSOLUTE', nb.sub(x, -0.38)), 0.30, 0.10),
                     nb.remap(nb.math('ABSOLUTE', nb.sub(x, 0.40)), 0.30, 0.10))
        return nb.mul(nb.mul(nb.mul(w, seat), top), 0.35)

    def sheen(nb, pos):
        x, y, z = nb.xyz(pos)
        top = nb.math('GREATER_THAN', nb.xyz(nb.geom('Normal'))[2], 0.8)
        return nb.mul(nb.mul(top, nb.remap(nb.math('ABSOLUTE', y), 0.20, 0.05)),
                      nb.remap(nb.noise(pos, scale=3.0, detail=2.0), 0.4, 0.7, 0.05, 0.25))

    L.wear(leather, mottle=0.12, mottle_scale=12.0, grime='#16100c', cav_dist=0.015, cav_amt=0.5, chip='#4d3a2e',
           chip_edge=0.004, chip_amt=0.25, chip_scale=60.0, chip_thresh=0.6, speckle=0.05,
           extra=[(creases, '#1c1511'), (sheen, '#4a3a30')])

    def brushed(nb, pos):
        x, y, z = nb.xyz(pos)
        v = nb.new('ShaderNodeCombineXYZ')
        nb._in(v.inputs[0], nb.mul(x, 900.0))
        nb._in(v.inputs[1], nb.mul(y, 900.0))
        nb._in(v.inputs[2], nb.mul(z, 8.0))
        return nb.mul(nb.remap(nb.noise(v.outputs[0], scale=1.0, detail=2.0), 0.3, 0.7), 0.25)

    L.wear(steel, mottle=0.06, mottle_scale=20.0, grime='#5e5d58', cav_dist=0.01, cav_amt=0.3, speckle=0.05,
           extra=[(brushed, '#8e8e8a'), (LC.spot_mask((LEG_X + 0.03, -0.17, 0.25), 0.04, amount=0.25), '#8a8a85')])

    p = []
    # ------------------------------------------------------------- upholstered top
    top = L.box_sub((W, D, Z1 - Z0), (10, 3, 1), leather)
    L.bevel(top, 0.024, 3, angle=40, harden=False)
    L.apply_mods(top)

    def crown(v):
        u, w = v.x / (W / 2), v.y / (D / 2)
        if v.z > 0.0:
            v.z += 0.004 * max(0.0, 1 - u ** 6) * max(0.0, 1 - w * w)
            # two faint seat hollows
            for cx in (-0.38, 0.40):
                v.z -= 0.004 * math.exp(-((v.x - cx) / 0.22) ** 2) * max(0.0, 1 - w * w)
        return v
    L.deform(top, crown)
    L.place(top, (0.0, 0.0, (Z0 + Z1) / 2))
    p.append(top)
    # welt along the top edge (at the 45 deg point of the rounded edge)
    e = 0.024 * (1 - math.cos(math.radians(45)))
    pts = [(x, y, Z1 - e) for (x, y) in L.rounded_rect(W - 2 * e, D - 2 * e, 0.02, 3)]
    p.append(L.sweep(pts, 0.0036, sides=5, mat=leather, closed=True, name='welt'))
    # base board under the cushion
    p.append(L.box_mm(-W / 2 + 0.015, W / 2 - 0.015, -D / 2 + 0.015, D / 2 - 0.015, Z0 - 0.018, Z0 + 0.004, base,
                      bev=0.003, seg=1))
    # ------------------------------------------------------------- sled legs (flat bar rectangles in the YZ plane)
    lh = Z0 - 0.018 - 0.004                  # leg frame height (on 4 mm glides)
    for s in (-1, 1):
        fr = L.ring_prism(L.rounded_rect(0.40, lh, 0.035, 4), L.rounded_rect(0.40 - 2 * BAR, lh - 2 * BAR, 0.016, 4),
                          -THK / 2, THK / 2, steel, bev=0.002, seg=2, name='leg')
        L.place(fr, (s * LEG_X, 0.0, 0.004 + lh / 2), (90, 0, 90))
        p.append(fr)
        for y in (-0.16, 0.16):
            p.append(L.box_mm(s * LEG_X - 0.022, s * LEG_X + 0.022, y - 0.02, y + 0.02, 0.0, 0.0045, glide, bev=0.0015,
                              seg=1))
    ob = L.join(p, 'gallery_bench')
    return {
        'objects': [ob],
        'env': 'floor',
        'ao_dist': 0.2,
        'ao_size': 512,
        'albedo_size': 1024,
        'albedo_samples': 12,
        'preview': {'views': [{'az': -30, 'el': 20}, {'az': -60, 'el': 8, 'zoom': 2.2, 'target': (0.6, 0.0, 0.25)}]},
    }
