"""
sheet_sofa - a three-seat sofa (about 2.1 x 0.9 x 0.85 m: rolled arms, three seat
and three back cushions) completely covered by an unbleached cotton dust sheet.

The sheet is a cloth simulation (sheet_drape): a 3.70 x 2.25 m sheet dropped a
little off-centre onto a collision model of the sofa; it hangs to a few cm above
the floor at the front, back and left, and the spare length on the right piles up
in folds on the floor. The collision body is then deleted; only the tapered
walnut feet (which show under the hem) and the dark underside of the frame stay.

Origin: floor, centre of the sofa. Front faces -Y.
"""
import props_lib as L
import sheet_drape as SD

HW, HD = 1.04, 0.43           # sofa half width / half depth (collision body)
SEAT, ARM, BACK = 0.475, 0.625, 0.835
FOOT = 0.115                  # frame underside above the floor

SHEET = dict(w=3.84, d=2.04, center=(0.33, 0.14), z=0.89, rot=1.5)
CREASES = [('u', 0.25, 0.012), ('u', 0.5, -0.012), ('u', 0.75, 0.012), ('v', 0.5, 0.012)]


def sofa_collider():
    c = []
    c.append(L.box_mm(-HW, HW, -HD, HD, FOOT, 0.40, bev=0.03, seg=2))                 # frame / deck
    for i in range(3):                                                                 # seat cushions
        x0 = -0.855 + i * 0.57
        c.append(L.box_mm(x0 + 0.004, x0 + 0.566, -HD - 0.01, 0.20, 0.38, SEAT, bev=0.045, seg=2))
    c.append(L.box_mm(-HW, HW, 0.22, HD, 0.38, BACK, bev=0.07, seg=3))                 # back
    for i in range(3):                                                                 # back cushions
        x0 = -0.855 + i * 0.57
        cb = L.box((0.555, 0.20, 0.33), (x0 + 0.285, 0.15, 0.645), bev=0.07, seg=3, rot=(-12, 0, 0))
        c.append(cb)
    for s in (-1, 1):                                                                  # rolled arms
        x0, x1 = (0.855, HW) if s > 0 else (-HW, -0.855)
        c.append(L.box_mm(x0, x1, -HD, HD, FOOT, ARM - 0.05, bev=0.03, seg=2))
        c.append(L.cylinder(0.105, 2 * HD + 0.02, (s * 0.955, 0.0, ARM - 0.105), rot=(90, 0, 0), segs=16))
    return SD.collider(c, friction=15.0)


def build():
    cotton = SD.cotton('sheet_cotton', stains=[(-0.35, -0.15, 0.47, 0.13), (0.62, -0.50, 0.30, 0.07)], seed=1.0)
    wood = L.material('sofa_wood', '#4a2f1d', rough=0.45)
    under = L.material('sofa_underside', '#24221f', rough=0.95)
    L.wear(wood, mottle=0.12, mottle_scale=20.0, grime='#22170f', cav_dist=0.02, cav_amt=0.4, floor_h=0.04,
           floor_amt=0.35, chip='#8a6a4c', chip_edge=0.003, chip_amt=0.8, chip_thresh=0.55)

    col = sofa_collider()
    sh = SD.sheet_grid(SHEET['w'], SHEET['d'], 0.04, SHEET['center'], SHEET['z'], SHEET['rot'], seed=3, mat=cotton,
                       conform=col, blur=0.09, clearance=0.03, creases=CREASES)
    cloth = SD.simulate(sh, frames=150, floor_rise=(-0.6, 70, 100), bend=0.05, mass=0.4)
    SD.hem_report(cloth, 'sheet_sofa')
    bpy_remove(col)
    SD.finish(cloth, tris=3300)

    p = [cloth]
    # dark cambric underside of the frame (seen only from low down, between the feet)
    p.append(L.box_mm(-HW + 0.05, HW - 0.05, -HD + 0.05, HD - 0.05, FOOT, FOOT + 0.06, under, bev=0.0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (HW - 0.09), sy * (HD - 0.08)
            # tapered round foot, splayed a little outward, with a top block
            p.append(L.rod((x, y, FOOT + 0.005), (x + sx * 0.012, y + sy * 0.010, 0.0), 0.021, wood, segs=12,
                           r2=0.014, bev=0.002))
            p.append(L.box_mm(x - 0.03, x + 0.03, y - 0.03, y + 0.03, FOOT, FOOT + 0.02, wood, bev=0.003, seg=1))
    ob = L.join(p, 'sheet_sofa')
    return {
        'objects': [ob],
        'uv_fixed': ('sheet_cotton',),
        'env': 'floor',
        'ao_dist': 0.25,
        'ao_size': 512,
        'albedo_size': 1024,
        'albedo_samples': 16,
        'preview': {'views': [{'az': -30, 'el': 22}, {'az': 145, 'el': 18},
                              {'az': -10, 'el': 6, 'zoom': 3.0, 'target': (0.85, -0.45, 0.08)}]},
    }


def bpy_remove(ob):
    import bpy
    bpy.data.objects.remove(ob, do_unlink=True)
