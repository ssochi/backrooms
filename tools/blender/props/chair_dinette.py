"""shared builder for the dinette chairs (kitchen_chair, stretched_chair)"""
import props_lib as L


def build_chair(name, leg=1.0, back=1.0):
    chrome = L.material(name + '_chrome', '#d6d6d2', rough=0.16, metal=1.0)
    vinyl = L.material(name + '_vinyl', '#6d6a35', rough=0.42)
    black = L.material(name + '_black', '#141413', rough=0.6)
    L.wear(chrome, mottle=0.12, mottle_scale=30.0, grime='#4d4337', cav_dist=0.02, cav_amt=0.5, floor_h=0.08,
           floor_amt=0.35, speckle=0.3)
    L.wear(vinyl, mottle=0.16, mottle_scale=6.0, grime='#2c2a14', cav_dist=0.03, cav_amt=0.5, chip='#a19a62',
           chip_edge=0.010, chip_amt=0.6, chip_scale=12.0, chip_thresh=0.45, speckle=0.25)
    seat = 0.44 * leg
    p = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 0.19, sy * 0.19
            p.append(L.sweep([(x * 1.06, y * 1.06, 0.01), (x, y, seat - 0.03)], 0.0105, sides=10, mat=chrome))
            p.append(L.cylinder(0.012, 0.01, (x * 1.06, y * 1.06, 0.005), mat=black, segs=10))
    # seat frame + cushion
    p.append(L.box_mm(-0.2, 0.2, -0.2, 0.2, seat - 0.03, seat - 0.015, black, bev=0.002, seg=1))
    cush = L.box_sub((0.43, 0.42, 0.05), (5, 5, 1), vinyl)
    L.bevel(cush, 0.018, 3, angle=40)
    L.place(cush, (0, 0, seat + 0.01))
    p.append(cush)
    # back: two chrome uprights and a vinyl pad
    top = seat + 0.42 * back
    for sx in (-1, 1):
        p.append(L.sweep([(sx * 0.17, 0.19, seat - 0.02), (sx * 0.17, 0.205, seat + 0.1),
                          (sx * 0.17, 0.235, top)], 0.009, sides=10, mat=chrome, fillet=0.05))
    pad = L.box_sub((0.4, 0.045, 0.17), (6, 1, 1), vinyl)
    L.bevel(pad, 0.015, 3, angle=40)
    L.place(pad, (0, 0.235, top - 0.1), (-6, 0, 0))
    p.append(pad)
    ob = L.join(p, name)
    return {
        'objects': [ob],
        'env': 'floor',
        'ao_dist': 0.15,
        'ao_size': 512,
        'albedo_size': 512,
        'preview': {'views': [{'az': -35, 'el': 15}]},
    }
