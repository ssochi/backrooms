"""
sheet_table - a teak dining table (1.60 x 0.90 x 0.75 m, tapered square legs, apron)
with two matching dining chairs pushed in facing each other at its right-hand end
(one on each long side), all under one unbleached cotton dust sheet. The sheet lies
flat on the table top, hangs over the edges to about 0.3-0.4 m above the floor and
tents up over the two chair backs. Table legs, chair legs and the chair seat edges
show below the hem.

Cloth simulation as in sheet_sofa (sheet_drape). Unlike the upholstered pieces the
furniture under this sheet is real modelled geometry (it shows), simple and low.

Origin: floor, centre of the table. Front (long side) faces -Y; the chairs are at the +X end.
"""
import math

import bpy
from mathutils import Matrix

import props_lib as L
import sheet_drape as SD

TW, TD, TH = 1.60, 0.90, 0.75          # table
TOP_T = 0.028                          # top thickness
APRON = 0.080
CHAIR_X = 0.40                         # both chairs' centre x (right-hand end)
CHAIR_IN = 0.255                       # |y| of the chair seat centres (pushed in under the top)
SEAT_H, CH_TOP = 0.462, 0.915          # chair seat top, chair back top
SEAT_W, SEAT_D = 0.40, 0.42
BACK_W = 0.36                          # back (top rail) width

SHEET = dict(w=2.55, d=1.95, center=(0.05, 0.0), rot=2.0)
CREASES = [('u', 0.25, 0.008), ('u', 0.5, -0.010), ('u', 0.75, 0.008), ('v', 0.5, 0.010)]


def sq_leg(x, y, z0, z1, s0, s1, mat, name='leg'):
    """square tapered leg, half-side s0 at the bottom, s1 at the top"""
    ob = L.cylinder(s0 * math.sqrt(2), z1 - z0, (x, y, (z0 + z1) / 2), rot=(0, 0, 45), mat=mat, segs=4,
                    r2=s1 * math.sqrt(2), bev=0.002, bseg=1, name=name)
    return ob


def chair(cx, cy, rot, wood, parts, coll):
    """dining chair built facing -Y around its seat centre, then turned by rot (deg about Z)
    and moved to (cx, cy). Visible parts -> parts, collision shapes -> coll"""
    q, k = [], []
    y0, y1 = -SEAT_D / 2, SEAT_D / 2           # seat front / back edge
    hw = SEAT_W / 2
    # legs: front legs straight, rear legs continue up as the back posts, raked back
    for sx in (-1, 1):
        xx = sx * (hw - 0.025)
        q.append(L.rod((xx, y0 + 0.03, SEAT_H - 0.03), (xx, y0 + 0.03, 0.0), 0.017, wood, segs=7, r2=0.013))
        q.append(L.rod((xx, y1 - 0.03, 0.0), (xx, y1 - 0.02, SEAT_H - 0.03), 0.013, wood, segs=7, r2=0.017))
        bx = sx * (BACK_W / 2 - 0.012)
        q.append(L.rod((xx, y1 - 0.02, SEAT_H - 0.03), (bx, y1 + 0.03, CH_TOP - 0.03), 0.017, wood, segs=6,
                       r2=0.015))
        q.append(L.rod((xx, y0 + 0.03, 0.16), (xx, y1 - 0.028, 0.16), 0.008, wood, segs=5, caps=False))
    # seat: rails + board
    q.append(L.box_mm(-hw + 0.01, hw - 0.01, y0 + 0.01, y1 - 0.01, SEAT_H - 0.075, SEAT_H - 0.025, wood, bev=0.003,
                      seg=1))
    q.append(L.box_mm(-hw, hw, y0, y1, SEAT_H - 0.025, SEAT_H, wood, bev=0.006, seg=1))
    # back: top rail + mid rail between the posts (hidden under the sheet, cheap)
    q.append(L.lowres(L.box((BACK_W, 0.03, 0.07), (0, y1 + 0.028, CH_TOP - 0.045), wood, bev=0.006, seg=1,
                            rot=(-6, 0, 0)), 0.3))
    q.append(L.lowres(L.box((BACK_W - 0.03, 0.022, 0.05), (0, y1 + 0.012, SEAT_H + 0.20), wood, bev=0.004, seg=1,
                            rot=(-6, 0, 0)), 0.3))
    # collision: seat block + rounded back plate
    k.append(L.box_mm(-hw, hw, y0, y1, SEAT_H - 0.08, SEAT_H, bev=0.01, seg=1))
    k.append(L.box((BACK_W + 0.03, 0.09, CH_TOP + 0.012 - SEAT_H), (0, y1 + 0.02, (SEAT_H + CH_TOP + 0.012) / 2),
                   bev=0.06, seg=4, rot=(-6, 0, 0)))
    M = Matrix.Translation((cx, cy, 0.0)) @ Matrix.Rotation(math.radians(rot), 4, 'Z')
    for o in q + k:
        o.matrix_world = M @ o.matrix_world
    parts += q
    coll += k


def build():
    cotton = SD.cotton('sheet_cotton', stains=[(-0.35, 0.12, 0.75, 0.10)], seed=7.0, floor_h=0.0)
    wood = L.material('table_teak', '#5a3820', rough=0.42)

    def grain(nb, pos):
        # teak grain: along Z on the legs / posts (vertical faces below the apron), along X elsewhere
        x, y, z = nb.xyz(pos)
        nz = nb.math('ABSOLUTE', nb.xyz(nb.geom('Normal'))[2])
        vert = nb.mul(nb.math('LESS_THAN', nz, 0.5), nb.math('LESS_THAN', z, TH - TOP_T - APRON - 0.005))
        across_h = nb.add(y, z)
        across = nb.add(across_h, nb.mul(vert, nb.sub(nb.add(x, y), across_h)))
        along = nb.add(x, nb.mul(vert, nb.sub(z, x)))
        v = nb.new('ShaderNodeCombineXYZ')
        nb._in(v.inputs[0], nb.mul(across, 10.0))
        nb._in(v.inputs[1], nb.mul(along, 0.4))
        nb._in(v.inputs[2], nb.mul(across, 0.5))
        g = nb.remap(nb.wave(v.outputs[0], scale=5.0, distort=9.0, detail=3.0, direction='X'), 0.35, 0.95)
        return nb.mul(g, 0.35)

    L.wear(wood, mottle=0.12, mottle_scale=8.0, grime='#2c1d12', cav_dist=0.03, cav_amt=0.45, floor_h=0.08,
           floor_amt=0.35, chip='#9b7a58', chip_edge=0.003, chip_amt=0.7, chip_thresh=0.57,
           extra=[(grain, '#4a2c17')])

    p, coll = [], []
    # ---------------------------------------------------------------- table
    zt = TH - TOP_T
    p.append(L.lowres(L.box_mm(-TW / 2, TW / 2, -TD / 2, TD / 2, zt, TH, wood, bev=0.006, seg=2), 0.2))   # hidden
    ai = 0.045                                                     # apron inset from the top edge
    for (x0, x1, y0, y1) in ((-TW / 2 + ai, TW / 2 - ai, -TD / 2 + ai, -TD / 2 + ai + 0.02),
                             (-TW / 2 + ai, TW / 2 - ai, TD / 2 - ai - 0.02, TD / 2 - ai),
                             (-TW / 2 + ai, -TW / 2 + ai + 0.02, -TD / 2 + ai, TD / 2 - ai),
                             (TW / 2 - ai - 0.02, TW / 2 - ai, -TD / 2 + ai, TD / 2 - ai)):
        p.append(L.lowres(L.box_mm(x0, x1, y0, y1, zt - APRON, zt, wood, bev=0.002, seg=1), 0.3))
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (TW / 2 - ai - 0.028), sy * (TD / 2 - ai - 0.028)
            p.append(sq_leg(x, y, 0.0, zt, 0.019, 0.028, wood))
            p.append(L.box_mm(x - 0.021, x + 0.021, y - 0.021, y + 0.021, 0.0, 0.006, wood, bev=0.0))
    coll.append(L.box_mm(-TW / 2, TW / 2, -TD / 2, TD / 2, zt - 0.01, TH, bev=0.006, seg=2))
    # ---------------------------------------------------------------- chairs
    for (cy, rot) in ((-CHAIR_IN, 180.0), (CHAIR_IN, 0.0)):
        chair(CHAIR_X, cy, rot, wood, p, coll)

    col = SD.collider(coll, friction=12.0)
    sh = SD.sheet_grid(SHEET['w'], SHEET['d'], 0.033, SHEET['center'], CH_TOP + 0.06, SHEET['rot'], seed=8,
                       mat=cotton, creases=CREASES)
    cloth = SD.simulate(sh, frames=140, bend=0.05, mass=0.35)
    SD.hem_report(cloth, 'sheet_table')
    bpy.data.objects.remove(col, do_unlink=True)
    SD.finish(cloth, tris=2750)
    ob = L.join([cloth] + p, 'sheet_table')
    return {
        'objects': [ob],
        'uv_fixed': ('sheet_cotton',),
        'env': 'floor',
        'ao_dist': 0.25,
        'ao_size': 512,
        'albedo_size': 1024,
        'albedo_samples': 16,
        'preview': {'views': [{'az': -30, 'el': 22}, {'az': 60, 'el': 15},
                              {'az': -20, 'el': 5, 'zoom': 2.2, 'target': (0.3, -0.3, 0.3)}]},
    }
