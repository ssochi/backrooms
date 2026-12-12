"""
bucket - a scuffed blue-grey 12 l plastic bucket with a wire handle, a few
centimetres of murky water in it (it has been catching a ceiling leak).

Origin: floor, centre.
"""
import props_lib as L


def build():
    plast = L.material('bucket_plastic', '#5f7584', rough=0.45)
    wire = L.material('bucket_wire', '#9a9a95', rough=0.3, metal=1.0)
    water = L.material('bucket_water', '#2e2a1f', rough=0.04)
    L.wear(plast, mottle=0.14, mottle_scale=5.0, grime='#3c3a31', cav_dist=0.02, cav_amt=0.5, floor_h=0.1,
           floor_amt=0.5, speckle=0.3, chip=None)
    p = []
    # shell: outer wall, rim roll, inner wall (lathe profile, CCW in r-z)
    prof = [(0.0, 0.002), (0.118, 0.002), (0.122, 0.012), (0.148, 0.272), (0.156, 0.276), (0.158, 0.288),
            (0.150, 0.292), (0.143, 0.288), (0.141, 0.278), (0.114, 0.018), (0.0, 0.018)]
    p.append(L.lathe(prof, segs=36, mat=plast, sharp=35))
    p.append(L.cylinder(0.128, 0.002, (0, 0, 0.11), mat=water, segs=32))
    # handle lugs + wire bail
    for s in (-1, 1):
        p.append(L.box_mm(s * 0.153 - 0.01, s * 0.153 + 0.01, -0.012, 0.012, 0.245, 0.27, plast, bev=0.003, seg=1))
    import math
    pts = [(-0.16, 0.0, 0.258)]
    for i in range(1, 12):
        a = math.pi * i / 12
        pts.append((-0.16 * math.cos(a), 0.06 * math.sin(a), 0.258 + 0.02 * math.sin(a)))
    pts.append((0.16, 0.0, 0.258))
    p.append(L.sweep(pts, 0.0025, sides=6, mat=wire))
    ob = L.join(p, 'bucket')
    return {
        'objects': [ob],
        'env': 'floor',
        'ao_dist': 0.08,
        'ao_size': 256,
        'albedo_size': 512,
        'preview': {'views': [{'az': -30, 'el': 30}]},
    }
