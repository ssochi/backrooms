"""
linear_strip - surface-mounted 1.5 m fluorescent wraparound fixture (2 x 58 W) for the
white corridors: white enamelled steel body against the ceiling, an opal acrylic wrap
diffuser along its length (material "lens": U 0..1 along the fixture, V 0..1 around
the wrap from one long side to the other; no AO; the game drives its emission) and
white end caps with a fixing screw.

Origin: ceiling plane, centre. The fixture hangs down from it (-Z, glTF -Y); long axis X.
Overall 1.50 x 0.18 x 0.08 m.
"""
import math

import bmesh

import props_lib as L

HL = 0.750           # half length incl. end caps
CT = 0.012           # end cap thickness
ZB = -0.025          # underside of the steel body
ZL = -0.078          # bottom of the diffuser
RC = 0.024           # diffuser corner radius
YS = 0.0855          # diffuser side, top (tucked under the body)
YC = 0.0835          # diffuser side, bottom


def wrap_profile(off=0.0, seg=6):
    """diffuser cross-section (y, z) from the -Y top edge round the bottom to the +Y top edge,
    offset outward by `off`"""
    zc = ZL + RC
    yc = YC - RC
    pts = [(-(YS + off), -0.021)]
    for i in range(seg + 1):
        a = math.radians(180 + 90 * i / seg)
        pts.append((-yc + (RC + off) * math.cos(a), zc + (RC + off) * math.sin(a)))
    for i in range(seg + 1):
        a = math.radians(270 + 90 * i / seg)
        pts.append((yc + (RC + off) * math.cos(a), zc + (RC + off) * math.sin(a)))
    pts.append((YS + off, -0.021))
    return pts


def wrap_lens(mat, x0, x1):
    """single-surface diffuser with its own UVs (U along X, V = arc length round the wrap)"""
    prof = wrap_profile()
    s = [0.0]
    for i in range(1, len(prof)):
        s.append(s[-1] + math.dist(prof[i - 1], prof[i]))
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new('UVMap')
    vs = [(bm.verts.new((x0, y, z)), bm.verts.new((x1, y, z))) for (y, z) in prof]
    for j in range(len(prof) - 1):
        f = bm.faces.new((vs[j][0], vs[j + 1][0], vs[j + 1][1], vs[j][1]))
        for lp, (u, v) in zip(f.loops, ((0.0, s[j]), (0.0, s[j + 1]), (1.0, s[j + 1]), (1.0, s[j]))):
            lp[uvl].uv = (u, v / s[-1])
    ob = L.obj_from_bm('lens', bm, mat)
    L.smooth(ob, 60)
    return ob


def build():
    white = L.material('strip_body', '#e4e1d7', rough=0.4)
    lens = L.material('lens', '#eff0ee', rough=0.22)
    L.wear(white, mottle=0.06, mottle_scale=5.0, grime='#8e8674', cav_dist=0.02, cav_amt=0.5, speckle=0.2)

    p = []
    xi = HL - CT
    # diffuser (first part: keeps its UV layer through the join)
    p.append(wrap_lens(lens, -xi - 0.002, xi + 0.002))
    # steel body against the ceiling, slight groove where the diffuser clips on
    p.append(L.box_mm(-xi, xi, -0.088, 0.088, ZB, 0.0, white, bev=0.003, seg=2))
    p.append(L.box_mm(-xi, xi, -0.0862, 0.0862, ZB - 0.003, ZB + 0.001, white, bev=0.0008, seg=1))
    # end caps follow the whole cross-section, 2 mm proud of the diffuser
    cap = [(-0.090, 0.0), (-0.090, -0.0225)] + wrap_profile(0.0022)[1:-1] + [(0.090, -0.0225), (0.090, 0.0)]
    for s in (-1, 1):
        x0, x1 = sorted((s * xi, s * HL))
        p.append(L.prism_x(cap, x0, x1, white, bev=0.0025, seg=2))
        p.append(L.cylinder(0.0042, 0.002, (s * (HL + 0.0008), 0.0, -0.046), rot=(0, 90, 0), mat=white, segs=10,
                            bev=0.0006))
    ob = L.join(p, 'linear_strip')
    return {
        'objects': [ob],
        'keep_uv': ('lens',),
        'env': 'ceiling',
        'ao_dist': 0.06,
        'ao_size': 512,
        'albedo_size': 512,
        'albedo_samples': 16,
        'preview': {'exposure': -0.6, 'key': 0.7,
                    'views': [{'az': -25, 'el': -20},
                              {'az': 55, 'el': -14, 'zoom': 3.2, 'target': (0.68, 0.0, -0.04)},
                              {'az': -25, 'el': -20, 'emit': {'lens': ('#f3f7ff', 4.0)}}]},
    }
