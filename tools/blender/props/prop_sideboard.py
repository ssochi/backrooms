"""
sideboard - a low 1970s teak sideboard (1.60 x 0.45 x 0.78 m): carcass on a recessed leg
frame with four splayed, tapered round legs; two doors (left / right, small brass keyhole
escutcheons, vertical teak pulls) either side of three drawers (horizontal teak pulls),
3 mm shadow gaps round every front. On the top a crocheted lace runner (1.10 x 0.34 m,
scalloped edges, lying a little rucked; house_art.py lace baked into the atlas, the teak
shows through the holes) and a 1970s studio-pottery bowl (oatmeal speckled glaze with a
brown rim run).

Origin: floor, centre. Front faces -Y. Back flat at y = +0.225.
"""
import math

from mathutils import Vector

import props_lib as L
import props_lib_cellar as LC
import props_lib_house as LH

W, D, H = 1.60, 0.45, 0.78
CB = 0.17                       # carcass bottom
TOP = H                         # top surface
FY = -0.212                     # carcass front plane (fronts overlay it)
RUN_L, RUN_W = 1.10, 0.34
RUN_C = (-0.06, -0.015)         # runner centre
BOWL = (0.20, -0.02)            # bowl centre (on the runner)


def runner_mesh(mat):
    """lace runner: grid with scalloped borders, gentle rucks (never below the top)"""
    nx, ny = 60, 10
    ob = L.grid_plane(RUN_L, RUN_W, nx, ny, mat=mat, name='runner')
    me = ob.data
    # rest coordinates (0..1 along / across) for the border pattern in the bake
    LH.set_point_vec(ob, 'runner_uv', lambda co: ((co.x / RUN_L) + 0.5, (co.y / RUN_W) + 0.5, 0.0))
    sc = 0.0075                 # scallop depth
    for v in me.vertices:
        x, y = v.co.x, v.co.y
        ex = abs(abs(x) - RUN_L / 2) < 1e-6
        ey = abs(abs(y) - RUN_W / 2) < 1e-6
        if ey:
            ph = (x / RUN_L + 0.5) * nx / 3.0
            v.co.y -= math.copysign(sc * (1 - abs(math.sin(math.pi * ph))), y)
        if ex:
            ph = (y / RUN_W + 0.5) * ny / 2.0
            v.co.x -= math.copysign(sc * (1 - abs(math.sin(math.pi * ph))), x)
    bx, by = BOWL[0] - RUN_C[0], BOWL[1] - RUN_C[1]

    def ruck(v):
        x, y = v.x, v.y
        h = 0.0035 * max(0.0, LC.vnoise((x, y, 0.0), 6.0, 3.0)) + 0.0015 * (0.5 + 0.5 * LC.vnoise((x, y, 1.0), 18.0))
        h += 0.004 * math.exp(-((x + 0.38) / 0.05) ** 2) * (0.6 + 0.4 * math.cos(y * 9.0))   # a ruck across it
        # flat where the bowl stands, flat at the very edges (they lie on the wood)
        h *= LC.smoothstep(0.10, 0.16, math.hypot(x - bx, y - by))
        edge = min(RUN_L / 2 - abs(x), RUN_W / 2 - abs(y))
        h *= LC.smoothstep(0.0, 0.03, edge)
        return Vector((x, y, 0.0006 + h))
    L.deform(ob, ruck)
    L.place(ob, (RUN_C[0], RUN_C[1], TOP))
    L.bake_xform(ob)
    ob.data.shade_smooth()
    return ob


def build():
    teak = LH.wood('sideboard_teak', base='#5a3219', dark='#2c1506', light='#7a4a2a', rough=0.4, grain=0.7,
                   grime='#26150a', chip='#a5805a', chip_thresh=0.6, floor_h=0.12,
                   extra=[(LC.dust_mask(0.45, scale=7.0, nz0=0.6, nz1=0.95), '#8b8273'),
                          (LC.stain_mask((0.55, 0.05, TOP), 0.045, amount=0.7, squash=(1, 1, 0.3)), '#3a2111'),
                          (LC.stain_mask((-0.68, -0.10, TOP), 0.04, amount=0.5, squash=(1, 1, 0.3)), '#3a2111')])
    dark = L.material('sideboard_shadow', '#160d07', rough=0.85)
    brass = L.material('sideboard_brass', '#b08a4a', rough=0.35, metal=1.0)
    L.wear(brass, mottle=0.3, mottle_scale=40.0, grime='#3d3020', cav_dist=0.01, cav_amt=0.6, speckle=0.3)
    lace_img = LH.art('lace', 'lace.jpg')
    lace = L.material('lace_runner', '#e6decb', rough=0.85)
    nb = L.NB(lace)
    pos = nb.geom('Position')
    x, y, z = nb.xyz(pos)
    thread = LC.lum(nb, LC.sample(nb, lace_img, nb.mul(x, 14.0), nb.mul(y, 14.0)))
    ruv = nb.xyz(LH.attr(nb, 'runner_uv'))
    # dense border band (5 cm at the ends, 3 cm along the sides) with a row of holes
    du = nb.mn(ruv[0], nb.sub(1.0, ruv[0]))
    dv = nb.mn(ruv[1], nb.sub(1.0, ruv[1]))
    band = nb.mx(nb.math('LESS_THAN', du, 0.045), nb.math('LESS_THAN', dv, 0.09))
    # a row of round eyelets along the middle of the border band
    bu = nb.mn(nb.mul(du, RUN_L), nb.mul(dv, RUN_W))           # distance to the nearest edge (m)
    sel = nb.math('LESS_THAN', nb.mul(du, RUN_L), nb.mul(dv, RUN_W))      # nearer a short end
    along = nb.add(nb.mul(ruv[0], RUN_L), nb.mul(sel, nb.sub(nb.mul(ruv[1], RUN_W), nb.mul(ruv[0], RUN_L))))
    ex = nb.sub(nb.math('FRACT', nb.mul(along, 40.0)), 0.5)
    ey = nb.mul(nb.sub(bu, 0.014), 40.0)
    holes = nb.math('LESS_THAN', nb.add(nb.mul(ex, ex), nb.mul(ey, ey)), 0.09)
    thread = nb.mix(band, thread, nb.sub(1.0, nb.mul(holes, 0.8)))
    thread = nb.remap(thread, 0.35, 0.6)
    wood_under = nb.mix(nb.remap(nb.noise(pos, scale=40.0, detail=2.0), 0.3, 0.7), '#2c170a', '#3d2212')
    col = nb.mix(thread, wood_under, '#e2d9c3')
    L.wear(lace, base=col, mottle=0.18, mottle_scale=6.0, grime='#a69c84', cav_dist=0.01, cav_amt=0.3,
           extra=[(LC.stain_mask((-0.30, 0.02, TOP), 0.05, amount=0.5, squash=(1, 1, 0.3)), '#b39a6a')])
    glaze = L.material('bowl_glaze', '#c9b48e', rough=0.16)
    nb = L.NB(glaze)
    pos = nb.geom('Position')
    zz = nb.xyz(pos)[2]
    speck = nb.math('GREATER_THAN', nb.noise(pos, scale=420.0, detail=1.0), 0.66)
    c = nb.mix(nb.mul(speck, 0.8), '#cbb894', '#4a3320')
    # tenmoku-brown rim with runs down the outside, darker inside
    run = nb.remap(nb.noise(nb.vscale(pos, 1.0), scale=60.0, detail=2.0), 0.4, 0.7, 0.0, 0.018)
    rim = nb.remap(nb.add(zz, run), TOP + 0.077, TOP + 0.081)
    c = nb.mix(rim, c, '#4b2a14')
    r = LC.dist2(nb, nb.xyz(pos)[0], nb.xyz(pos)[1], BOWL[0], BOWL[1])
    inside = nb.mul(nb.math('LESS_THAN', r, 0.118), nb.math('GREATER_THAN', zz, TOP + 0.012))
    nrm_up = nb.xyz(nb.geom('Normal'))[2]
    c = nb.mix(nb.mul(inside, nb.remap(nrm_up, -0.2, 0.5)), c, '#5a3a20')
    L.wear(glaze, base=c, mottle=0.08, mottle_scale=20.0, grime='#3a2a1a', cav_dist=0.01, cav_amt=0.3)

    p = []

    def V(ob, axis='x'):
        LH.set_grain(ob, axis)
        p.append(ob)
        return ob

    hw = W / 2
    # ------------------------------------------------------------- carcass
    V(L.box_mm(-hw, hw, -D / 2, D / 2, TOP - 0.022, TOP, teak, bev=0.004, seg=2))
    for sx in (-1, 1):
        V(L.box_mm(sx * (hw - 0.03), sx * (hw - 0.012), FY, D / 2 - 0.004, CB, TOP - 0.022, teak, bev=0.002, seg=1),
          'z')
    V(L.box_mm(-hw + 0.012, hw - 0.012, FY, D / 2 - 0.004, CB, CB + 0.02, teak, bev=0.002, seg=1))
    p.append(L.lowres(L.box_mm(-hw + 0.03, hw - 0.03, D / 2 - 0.01, D / 2 - 0.004, CB + 0.02, TOP - 0.022, dark,
                               bev=0.0), 0.3))
    # shadow behind the front gaps
    p.append(L.lowres(L.box_mm(-hw + 0.03, hw - 0.03, FY, FY + 0.004, CB + 0.02, TOP - 0.022, dark, bev=0.0), 0.2))
    # leg frame (apron) under the carcass and four splayed, tapered legs
    V(L.box_mm(-hw + 0.06, hw - 0.06, -D / 2 + 0.05, D / 2 - 0.05, CB - 0.03, CB, teak, bev=0.003, seg=1))
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (hw - 0.11), sy * (D / 2 - 0.09)
            leg = L.rod((x, y, CB - 0.028), (x + sx * 0.035, y + sy * 0.022, -0.004), 0.021, teak, segs=10, r2=0.013)
            L.apply_mods(leg)
            L.bake_xform(leg)
            L.deform(leg, lambda v: Vector((v.x, v.y, max(v.z, 0.0))))
            V(leg, 'z')
    # ------------------------------------------------------------- fronts
    fy0, fy1 = FY - 0.018, FY
    zb, zt = CB + 0.004, TOP - 0.026
    dl = (-hw + 0.014, -0.272)
    dr = (0.272, hw - 0.014)
    for (x0, x1) in (dl, dr):
        V(L.box_mm(x0, x1, fy0, fy1, zb, zt, teak, bev=0.003, seg=2), 'z')
    rows = [(zb, zb + 0.188), (zb + 0.192, zb + 0.38), (zb + 0.384, zt)]
    for (z0, z1) in rows:
        V(L.box_mm(-0.268, 0.268, fy0, fy1, z0, z1, teak, bev=0.003, seg=2))
        zc = z1 - 0.045
        V(L.box_mm(-0.07, 0.07, fy0 - 0.02, fy0, zc - 0.011, zc + 0.011, teak, bev=0.008, seg=3))
    for sx, (x0, x1) in ((-1, dl), (1, dr)):
        xp = x1 - 0.045 if sx < 0 else x0 + 0.045
        V(L.box_mm(xp - 0.011, xp + 0.011, fy0 - 0.02, fy0, 0.40, 0.58, teak, bev=0.008, seg=3), 'z')
        # keyhole escutcheon under the pull
        esc = L.cylinder(0.008, 0.002, (xp, fy0 - 0.001, 0.36), rot=(90, 0, 0), mat=brass, segs=12)
        p.append(esc)
        p.append(L.box_mm(xp - 0.0012, xp + 0.0012, fy0 - 0.0022, fy0 - 0.0018, 0.354, 0.364, dark, bev=0.0))
    # ------------------------------------------------------------- lace runner + bowl
    p.append(runner_mesh(lace))
    prof = [(0.0, 0.0), (0.050, 0.0), (0.050, 0.008), (0.062, 0.012), (0.10, 0.04), (0.128, 0.078),
            (0.127, 0.085), (0.121, 0.08), (0.094, 0.042), (0.055, 0.018), (0.0, 0.014)]
    bowl = L.lathe(prof, segs=22, mat=glaze, sharp=60)
    LH.put(bowl, (BOWL[0], BOWL[1], TOP + 0.0006))
    p.append(bowl)
    ob = L.join(p, 'sideboard')
    return {
        'objects': [ob],
        'env': 'floor',
        'ao_dist': 0.25,
        'ao_size': 1024,
        'albedo_size': 1024,
        'preview': {'views': [{'az': -28, 'el': 18}, {'az': -10, 'el': 35, 'zoom': 2.2, 'target': (0.05, 0.0, 0.8)},
                              {'az': 150, 'el': 20}]},
    }
