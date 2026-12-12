"""
office_chair - cheap 1980s-90s stacking waiting-room chair: chrome 22 mm tube
frame (two inverted-U side frames + back uprights + cross bars), burnt-orange /
brown vinyl seat cushion and backrest pad, black plastic glides.
Seat height 0.47 m, overall 0.46 W x 0.52 D x 0.83 H m.

Origin: floor, centred. Front (seat front) faces -Y.
"""
import props_lib as L

TR = 0.011          # tube radius
XS = 0.205          # side frame x


def build():
    chrome = L.material('chair_chrome', '#dcdcda', rough=0.14, metal=1.0)
    vinyl = L.material('chair_vinyl', '#8e4a25', rough=0.44)
    black = L.material('chair_black', '#151514', rough=0.6)
    L.wear(chrome, mottle=0.12, mottle_scale=30.0, grime='#4d4337', cav_dist=0.02, cav_amt=0.5, floor_h=0.08,
           floor_amt=0.35, speckle=0.25)
    L.wear(vinyl, mottle=0.14, mottle_scale=6.0, grime='#3a1d0f', cav_dist=0.03, cav_amt=0.5, chip='#b0703f',
           chip_edge=0.010, chip_amt=0.6, chip_scale=12.0, chip_thresh=0.45, speckle=0.2)

    p = []
    for s in (-1, 1):
        x = s * XS
        # inverted U: front leg -> seat rail -> rear leg
        pts = [(s * 0.214, -0.236, 0.012), (x, -0.205, 0.405), (x, 0.165, 0.405), (s * 0.218, 0.262, 0.012)]
        p.append(L.sweep(pts, TR, sides=10, mat=chrome, fillet=0.045, fillet_segs=5, caps=True))
        # back upright welded to the rail, raked back ~8 degrees
        # (ends 1.7 cm below the top of the backrest pad, hidden behind it)
        pts = [(x, 0.120, 0.405), (x, 0.172, 0.420), (x, 0.205, 0.600), (x, 0.232, 0.805)]
        p.append(L.sweep(pts, TR, sides=10, mat=chrome, fillet=0.05, fillet_segs=4, caps=True))
        # glides
        p.append(L.cylinder(0.0125, 0.012, (s * 0.214, -0.236, 0.006), mat=black, segs=12, bev=0.002))
        p.append(L.cylinder(0.0125, 0.012, (s * 0.218, 0.262, 0.006), mat=black, segs=12, bev=0.002))
        # upright end caps
        p.append(L.cylinder(TR + 0.0005, 0.008, (x, 0.232, 0.805), rot=(-7.5, 0, 0), mat=black, segs=10, bev=0.002))
    # cross bars under the seat (front, rear) and behind the backrest
    for y, z in ((-0.188, 0.385), (0.150, 0.385)):
        p.append(L.sweep([(-XS, y, z), (XS, y, z)], 0.009, sides=8, mat=chrome, caps=True))
    p.append(L.sweep([(-XS, 0.199, 0.555), (XS, 0.199, 0.555)], 0.008, sides=8, mat=chrome, caps=True))
    # seat pan + cushion
    p.append(L.box_mm(-0.215, 0.215, -0.205, 0.195, 0.416, 0.426, black, bev=0.003, seg=1))
    # seat cushion with a slight crown
    cushion = L.box_sub((0.452, 0.428, 0.054), (6, 6, 1), vinyl)

    def crown(v):
        if v.z > 0:
            v.z += 0.008 * (1 - (v.x / 0.226) ** 2) * (1 - (v.y / 0.214) ** 2)
        return v
    L.deform(cushion, crown)
    L.bevel(cushion, 0.020, 4, angle=40)
    L.place(cushion, (0, -0.006, 0.451))
    p.append(cushion)
    # backrest pad: curved around a vertical axis (concave toward the sitter), raked like the uprights
    back = L.box_sub((0.440, 0.046, 0.235), (8, 1, 1), vinyl)

    def bend(v):
        v.y += 0.028 * (v.x / 0.22) ** 2
        return v
    L.deform(back, bend)
    # rear of the pad: black hardboard / plastic back cover
    back.data.materials.append(black)
    for poly in back.data.polygons:
        if poly.normal.y > 0.5:
            poly.material_index = 1
    L.bevel(back, 0.017, 4, angle=40)
    L.place(back, (0, 0.168, 0.705), (-7.5, 0, 0))
    p.append(back)
    ob = L.join(p, 'office_chair')
    return {
        'objects': [ob],
        'env': 'floor',
        'ao_dist': 0.15,
        'ao_size': 512,
        'albedo_size': 1024,
        'preview': {'views': [{'az': -35, 'el': 18}, {'az': 130, 'el': 22}]},
    }
