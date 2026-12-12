"""
sheet_armchair - an upholstered armchair (about 0.85 x 0.85 x 0.9 m: rolled arms, seat
and back cushion, slightly reclined back; walnut feet matching sheet_sofa) under an
unbleached cotton dust sheet thrown over it a little askew: the hem hangs a few cm
above the floor at the front and left, the spare cloth on the right-hand side runs
out onto the floor in folds.

Cloth simulation as in sheet_sofa (sheet_drape); the collision body is deleted,
only the tapered feet and the dark underside of the frame stay.

Origin: floor, centre of the chair. Front faces -Y.
"""
import bpy

import props_lib as L
import sheet_drape as SD

HW, HD = 0.415, 0.415         # half width / half depth (collision body)
SEAT, ARM, BACK = 0.47, 0.625, 0.885
FOOT = 0.115

SHEET = dict(w=2.08, d=2.10, center=(0.05, 0.17), rot=4.0)
CREASES = [('u', 0.5, 0.010), ('v', 0.33, -0.010), ('v', 0.66, 0.010)]


def chair_collider():
    c = []
    c.append(L.box_mm(-HW, HW, -HD, HD, FOOT, 0.40, bev=0.03, seg=2))                 # frame / deck
    c.append(L.box_mm(-0.27, 0.27, -HD - 0.01, 0.20, 0.38, SEAT, bev=0.045, seg=2))  # seat cushion
    back = L.box((2 * HW, 0.20, 0.55), (0, 0.32, 0.62), bev=0.07, seg=3, rot=(-8, 0, 0))
    c.append(back)
    c.append(L.box((0.53, 0.19, 0.36), (0, 0.15, 0.65), bev=0.07, seg=3, rot=(-12, 0, 0)))   # back cushion
    for s in (-1, 1):                                                                  # rolled arms
        x0, x1 = (0.27, HW) if s > 0 else (-HW, -0.27)
        c.append(L.box_mm(x0, x1, -HD, HD, FOOT, ARM - 0.05, bev=0.03, seg=2))
        c.append(L.cylinder(0.095, 2 * HD + 0.02, (s * 0.345, 0.0, ARM - 0.095), rot=(90, 0, 0), segs=16))
    return SD.collider(c, friction=15.0)


def build():
    cotton = SD.cotton('sheet_cotton', stains=[(0.12, -0.05, 0.50, 0.09)], seed=4.0)
    wood = L.material('chair_wood', '#4a2f1d', rough=0.45)
    under = L.material('chair_underside', '#24221f', rough=0.95)
    L.wear(wood, mottle=0.12, mottle_scale=20.0, grime='#22170f', cav_dist=0.02, cav_amt=0.4, floor_h=0.04,
           floor_amt=0.35, chip='#8a6a4c', chip_edge=0.003, chip_amt=0.8, chip_thresh=0.55)

    col = chair_collider()
    sh = SD.sheet_grid(SHEET['w'], SHEET['d'], 0.035, SHEET['center'], 1.0, SHEET['rot'], seed=5, mat=cotton,
                       conform=col, blur=0.08, clearance=0.03, creases=CREASES)
    cloth = SD.simulate(sh, frames=150, floor_rise=(-0.6, 70, 100), bend=0.05, mass=0.4)
    SD.hem_report(cloth, 'sheet_armchair')
    bpy.data.objects.remove(col, do_unlink=True)
    SD.finish(cloth, tris=3300)

    p = [cloth]
    p.append(L.lowres(L.box_mm(-HW + 0.04, HW - 0.04, -HD + 0.04, HD - 0.04, FOOT, FOOT + 0.06, under, bev=0.0), 0.1))
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (HW - 0.07), sy * (HD - 0.07)
            p.append(L.rod((x, y, FOOT + 0.005), (x + sx * 0.012, y + sy * 0.010, 0.0), 0.021, wood, segs=10,
                           r2=0.014))
            p.append(L.box_mm(x - 0.03, x + 0.03, y - 0.03, y + 0.03, FOOT, FOOT + 0.02, wood, bev=0.003, seg=1))
    ob = L.join(p, 'sheet_armchair')
    return {
        'objects': [ob],
        'uv_fixed': ('sheet_cotton',),
        'env': 'floor',
        'ao_dist': 0.25,
        'ao_size': 512,
        'albedo_size': 1024,
        'albedo_samples': 16,
        'preview': {'views': [{'az': -30, 'el': 22}, {'az': 145, 'el': 18}]},
    }
