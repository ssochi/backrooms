"""
sheet_dresser - a tall teak chest of drawers (1.20 x 0.50 x 1.10 m: two small top
drawers over three long ones, brass bar pulls, a plinth rail on four short tapered
legs) under an unbleached cotton dust sheet that does not reach the floor: the
bottom 20-30 cm of the carcass (the lower long drawer with its pulls, the plinth
rail and the legs) shows below the hem.

Cloth simulation as in sheet_sofa (sheet_drape); the carcass itself is the
collision body (it is real modelled geometry, the parts under the sheet are kept
low).

Origin: floor, centre of the chest. Front (drawers) faces -Y.
"""
import bpy

import props_lib as L
import sheet_drape as SD

W, D, H = 1.20, 0.48, 1.10
LEG = 0.10                     # carcass underside above the floor
TOP_T = 0.022
FY = -D / 2                    # carcass front plane
# drawer rows (z0, z1) from the bottom; the top row is split in two
ROWS = [(0.128, 0.386), (0.400, 0.640), (0.654, 0.874), (0.888, 1.050)]

SHEET = dict(w=2.45, d=2.07, center=(0.02, 0.0), rot=1.0)
CREASES = [('u', 0.33, 0.010), ('u', 0.66, -0.010), ('v', 0.5, 0.010)]


def build():
    cotton = SD.cotton('sheet_cotton', stains=[(0.30, -0.10, H, 0.12)], seed=11.0, floor_h=0.0)
    wood = L.material('dresser_teak', '#553621', rough=0.4)
    dark = L.material('dresser_shadow', '#1b130d', rough=0.8)
    brass = L.material('dresser_brass', '#b08a4a', rough=0.35, metal=1.0)
    leg_wood = wood

    def grain(nb, pos):
        # teak grain: horizontal (along X) on the front / top, vertical on the side panels and legs
        x, y, z = nb.xyz(pos)
        nx = nb.math('ABSOLUTE', nb.xyz(nb.geom('Normal'))[0])
        vert = nb.mx(nb.math('GREATER_THAN', nx, 0.5), nb.math('LESS_THAN', z, LEG))
        across_h = nb.add(z, y)
        across = nb.add(across_h, nb.mul(vert, nb.sub(nb.add(y, x), across_h)))
        along = nb.add(x, nb.mul(vert, nb.sub(z, x)))
        v = nb.new('ShaderNodeCombineXYZ')
        nb._in(v.inputs[0], nb.mul(across, 10.0))
        nb._in(v.inputs[1], nb.mul(along, 0.4))
        nb._in(v.inputs[2], nb.mul(across, 0.5))
        g = nb.remap(nb.wave(v.outputs[0], scale=5.0, distort=9.0, detail=3.0, direction='X'), 0.35, 0.95)
        return nb.mul(g, 0.35)

    def scuff(nb, pos):
        # kicked / vacuum-cleaner scuffs along the plinth rail and the bottom drawer edge
        x, y, z = nb.xyz(pos)
        band = nb.mul(nb.remap(z, LEG + 0.06, LEG), nb.math('LESS_THAN', y, FY + 0.01))
        n = nb.remap(nb.noise(pos, scale=40.0, detail=4.0, rough=0.7), 0.62, 0.75)
        return nb.mul(nb.mul(band, n), 0.6)

    L.wear(wood, mottle=0.12, mottle_scale=6.0, grime='#2a1b10', cav_dist=0.03, cav_amt=0.5, floor_h=0.12,
           floor_amt=0.35, chip='#a07d5a', chip_edge=0.003, chip_amt=0.8, chip_thresh=0.56,
           extra=[(grain, '#432713'), (scuff, '#7f6449')])
    L.wear(brass, mottle=0.3, mottle_scale=40.0, grime='#3d3020', cav_dist=0.01, cav_amt=0.6, speckle=0.3)

    p = []
    # carcass: sides, back, bottom rail; drawer cavity faces are a dark recess panel
    p.append(L.box_mm(-W / 2, W / 2, FY + 0.004, D / 2, LEG, H - TOP_T, wood, bev=0.003, seg=1))
    p.append(L.lowres(L.box_mm(-W / 2 - 0.006, W / 2 + 0.006, FY - 0.008, D / 2 + 0.006, H - TOP_T, H, wood, bev=0.005,
                               seg=2), 0.2))                                          # top: under the sheet
    p.append(L.lowres(L.box_mm(-W / 2 + 0.018, W / 2 - 0.018, FY - 0.0005, FY + 0.006, ROWS[0][0] - 0.004,
                               ROWS[-1][1] + 0.004, dark, bev=0.0), 0.3))
    # plinth rail (slightly recessed) and the legs
    p.append(L.box_mm(-W / 2 + 0.01, W / 2 - 0.01, FY + 0.012, D / 2 - 0.01, LEG - 0.0, LEG + 0.028, wood, bev=0.003,
                      seg=1))
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (W / 2 - 0.055), sy * (D / 2 - 0.055)
            p.append(L.rod((x, y, LEG + 0.004), (x + sx * 0.012, y + sy * 0.008, 0.0), 0.022, leg_wood, segs=10,
                           r2=0.015))
            p.append(L.cylinder(0.0155, 0.012, (x + sx * 0.012, y + sy * 0.008, 0.006), mat=brass, segs=10))
    # drawer fronts with brass bar pulls
    for i, (z0, z1) in enumerate(ROWS):
        cols = [(-W / 2 + 0.02, -0.0025), (0.0025, W / 2 - 0.02)] if i == 3 else [(-W / 2 + 0.02, W / 2 - 0.02)]
        for (x0, x1) in cols:
            hid = 0.3 if i > 0 else 0.0                       # rows above the bottom one: under the sheet
            fr = L.box_mm(x0, x1, FY - 0.006, FY + 0.012, z0, z1, wood, bev=0.003, seg=1)
            p.append(L.lowres(fr, hid) if hid else fr)
            zc = (z0 + z1) / 2
            span = x1 - x0
            for xc in ((x0 + x1) / 2,) if span < 0.7 else (x0 + span * 0.22, x1 - span * 0.22):
                # bar pull: grip + two square posts, one piece
                p.append(L.box_mm(xc - 0.055, xc + 0.055, FY - 0.022, FY - 0.014, zc - 0.006, zc + 0.006, brass,
                                  bev=0.002, seg=1))
                for xp in (xc - 0.045, xc + 0.045):
                    p.append(L.box_mm(xp - 0.004, xp + 0.004, FY - 0.015, FY - 0.005, zc - 0.004, zc + 0.004, brass,
                                      bev=0.0))
    # collision body for the sheet: the carcass, a little oversize
    col = SD.collider([L.box_mm(-W / 2 - 0.008, W / 2 + 0.008, FY - 0.03, D / 2 + 0.008, LEG, H + 0.002, bev=0.012,
                                seg=2)], friction=10.0)
    sh = SD.sheet_grid(SHEET['w'], SHEET['d'], 0.033, SHEET['center'], H + 0.04, SHEET['rot'], seed=12,
                       mat=cotton, creases=CREASES)
    cloth = SD.simulate(sh, frames=140, bend=0.05, mass=0.35)
    SD.hem_report(cloth, 'sheet_dresser')
    bpy.data.objects.remove(col, do_unlink=True)
    SD.finish(cloth, tris=2700)
    ob = L.join([cloth] + p, 'sheet_dresser')
    return {
        'objects': [ob],
        'uv_fixed': ('sheet_cotton',),
        'env': 'floor',
        'ao_dist': 0.25,
        'ao_size': 512,
        'albedo_size': 1024,
        'albedo_samples': 16,
        'preview': {'views': [{'az': -30, 'el': 18}, {'az': 150, 'el': 20},
                              {'az': -15, 'el': 8, 'zoom': 2.4, 'target': (-0.25, -0.25, 0.2)}]},
    }
