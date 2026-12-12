"""
flight_case - scuffed aluminium-laminate equipment flight case, 0.60 x 0.40 x 0.25 m,
lid closed: black edge extrusions and corner caps, aluminium lid valance,
two butterfly latches on the front, recessed handles on the short ends,
hinges at the back.

Origin: floor, centred. Front (latches) faces -Y.
"""
import props_lib as L

W, D, H = 0.60, 0.40, 0.25
ZS = 0.168          # lid seam height
PX, PY = 0.297, 0.197   # panel half extents (edges protrude 3 mm beyond)


def build():
    alu = L.material('case_alu', '#b9bbb8', rough=0.42, metal=1.0)
    edge = L.material('case_edge', '#1e1e1d', rough=0.55)
    hw = L.material('case_hardware', '#cfd0cb', rough=0.25, metal=1.0)

    def scratches(nb, pos):
        v = nb.new('ShaderNodeVectorMath', operation='MULTIPLY')
        nb._in(v.inputs[0], pos)
        nb._in(v.inputs[1], (2.0, 110.0, 110.0))
        a = nb.remap(nb.noise(v.outputs[0], scale=3.0, detail=2.0), 0.64, 0.70)
        v2 = nb.new('ShaderNodeVectorMath', operation='MULTIPLY')
        nb._in(v2.inputs[0], pos)
        nb._in(v2.inputs[1], (110.0, 110.0, 2.5))
        b = nb.remap(nb.noise(v2.outputs[0], scale=3.0, detail=2.0), 0.65, 0.71)
        return nb.mul(nb.mx(a, b), 0.30)

    def scuffs(nb, pos):
        n = nb.noise(pos, scale=7.0, detail=6.0, rough=0.7)
        return nb.mul(nb.remap(n, 0.60, 0.72), 0.45)

    L.wear(alu, mottle=0.10, mottle_scale=5.0, grime='#46443f', cav_dist=0.03, cav_amt=0.6, floor_h=0.06,
           floor_amt=0.35, speckle=0.18, extra=[(scratches, '#e8e8e4'), (scuffs, '#56544e')])
    L.wear(edge, mottle=0.0, grime='#4a4741', cav_amt=0.0, chip='#5c5a55', chip_edge=0.003, chip_amt=0.8,
           chip_scale=60.0, chip_thresh=0.55)
    L.wear(hw, mottle=0.15, mottle_scale=20.0, grime='#4b4842', cav_dist=0.01, cav_amt=0.5)

    p = []
    p.append(L.box_mm(-PX, PX, -PY, PY, 0.006, H - 0.006, alu, bev=0.002, seg=1))
    e = 0.020                     # extrusion leg
    for z0, z1 in ((0.0, e), (H - e, H)):
        for s in (-1, 1):
            y0, y1 = sorted((s * (D / 2 - e), s * D / 2))
            p.append(L.box_mm(-W / 2 + 0.035, W / 2 - 0.035, y0, y1, z0, z1, edge, bev=0.003, seg=1))
            xa, xb = sorted((s * (W / 2 - e), s * W / 2))
            p.append(L.box_mm(xa, xb, -D / 2 + 0.035, D / 2 - 0.035, z0, z1, edge, bev=0.003, seg=1))
    for sx in (-1, 1):
        for sy in (-1, 1):
            xa, xb = sorted((sx * (W / 2 - e), sx * W / 2))
            ya, yb = sorted((sy * (D / 2 - e), sy * D / 2))
            p.append(L.box_mm(xa, xb, ya, yb, 0.035, H - 0.035, edge, bev=0.003, seg=1))
            for zc in (0.0225, H - 0.0225):
                c = L.box((0.047, 0.047, 0.047), (sx * (W / 2 - 0.0225), sy * (D / 2 - 0.0225), zc), edge,
                          bev=0.013, seg=2)
                p.append(c)
    # lid valance: two aluminium extrusion rings with a seam gap between them
    for z0, z1 in ((ZS - 0.013, ZS - 0.0013), (ZS + 0.0013, ZS + 0.013)):
        p.append(L.ring_prism(L.rect(W + 0.004, D + 0.004), L.rect(W - 0.01, D - 0.01), z0, z1, hw, bev=0.0012, seg=1))
    # butterfly latches (front)
    for x in (-0.175, 0.175):
        p.append(L.box_mm(x - 0.036, x + 0.036, -D / 2 - 0.009, -D / 2 + 0.001, ZS - 0.050, ZS - 0.003, hw,
                          bev=0.004, seg=2))
        p.append(L.cylinder(0.021, 0.004, (x, -D / 2 - 0.0105, ZS - 0.027), rot=(90, 0, 0), mat=hw, segs=20,
                            bev=0.0012))
        p.append(L.box((0.034, 0.006, 0.011), (x, -D / 2 - 0.0145, ZS - 0.027), hw, bev=0.0025, seg=2))
        p.append(L.box_mm(x - 0.026, x + 0.026, -D / 2 - 0.008, -D / 2 + 0.001, ZS + 0.004, ZS + 0.026, hw,
                          bev=0.003, seg=2))
        p.append(L.box_mm(x - 0.009, x + 0.009, -D / 2 - 0.0135, -D / 2 - 0.007, ZS - 0.006, ZS + 0.016, hw,
                          bev=0.002, seg=2))
    # recessed spring handles on both short ends
    for s in (-1, 1):
        xa, xb = sorted((s * PX, s * (PX + 0.005)))
        p.append(L.box_mm(xa, xb, -0.072, 0.072, 0.085, 0.150, edge, bev=0.003, seg=2))
        xa, xb = sorted((s * (PX + 0.005), s * (PX + 0.014)))
        p.append(L.box_mm(xa, xb, -0.055, 0.055, 0.106, 0.122, edge, bev=0.004, seg=2))
        for y in (-0.06, 0.06):
            xa, xb = sorted((s * (PX + 0.004), s * (PX + 0.012)))
            p.append(L.box_mm(xa, xb, y - 0.008, y + 0.008, 0.100, 0.130, hw, bev=0.002, seg=1))
    # back hinges
    for x in (-0.16, 0.16):
        p.append(L.box_mm(x - 0.045, x + 0.045, D / 2 - 0.001, D / 2 + 0.006, ZS - 0.025, ZS + 0.025, hw, bev=0.002,
                          seg=1))
        p.append(L.cylinder(0.0055, 0.09, (x, D / 2 + 0.007, ZS), rot=(0, 90, 0), mat=hw, segs=10))
    ob = L.join(p, 'flight_case')
    return {
        'objects': [ob],
        'env': 'floor',
        'ao_dist': 0.12,
        'ao_size': 512,
        'albedo_size': 1024,
        'preview': {'views': [{'az': -32, 'el': 24}, {'az': 40, 'el': 12, 'zoom': 2.2, 'target': (0.17, -0.2, 0.16)}]},
    }
