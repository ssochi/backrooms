"""
cubicle_panel - an office partition panel (1.20 W x 0.06 D x 1.53 H m), the 1980s kind:
grey-blue woven fabric stretched over both faces (heathered weave, pilled), a darker rubbed
band at chair-back height on the front face, pin holes and darker rectangles where papers
were pinned up (the fabric round them has faded), greige painted-aluminium top cap with a
rounded top and end trims, a greige base cover, two levelling feet. Cheap: the game places
about a hundred (~0.5k tris).

Origin: floor, panel centre. Long axis X; the front (rubbed) face is -Y (glTF +Z).
The trims are 58 mm deep so a 60 mm cubicle_post at a panel end encloses them (no z-fight).
"""
from mathutils import Vector

import props_lib as L
import props_lib_a4 as A
import props_lib_cellar as LC

W, H = 1.20, 1.53
TD = 0.058                   # trim depth (top cap, end trims)
FD = 0.046                   # fabric face to face
TRIM = 0.014                 # end trim width
Z_BASE = 0.095               # top of the base cover
Z_CAP = 1.503                # underside of the top cap
# pinned-paper rectangles: (face -1 front / +1 back, x0, z0, x1, z1)
RECTS = [(-1, -0.46, 1.05, -0.25, 1.33), (-1, -0.20, 1.12, 0.08, 1.335), (-1, 0.16, 1.19, 0.37, 1.47),
         (-1, 0.27, 0.86, 0.48, 1.14), (-1, -0.52, 0.55, -0.31, 0.83), (1, -0.30, 1.0, -0.02, 1.21),
         (1, 0.12, 1.08, 0.33, 1.36)]


def fabric():
    m = L.material('panel_fabric', '#5b6879', rough=0.92)
    nb = L.NB(m)
    pos = nb.geom('Position')
    x, y, z = nb.xyz(pos)
    ny = nb.xyz(nb.geom('Normal'))[1]
    front = nb.remap(ny, -0.5, -0.8)            # 1 on the front face
    back = nb.remap(ny, 0.5, 0.8)

    def aniso(sx, sz, scale, detail=2.0):
        v = nb.new('ShaderNodeCombineXYZ')
        nb._in(v.inputs[0], nb.mul(x, sx))
        nb._in(v.inputs[1], nb.mul(z, sz))
        nb._in(v.inputs[2], nb.mul(y, 3.0))
        return nb.noise(v.outputs[0], scale=scale, detail=detail, rough=0.6)
    # heathered weave: slubby horizontal yarn streaks, finer vertical ones, light / dark flecks
    h1 = nb.remap(aniso(0.12, 1.0, 260.0, 3.0), 0.30, 0.70)
    h2 = nb.remap(aniso(1.0, 0.25, 220.0), 0.35, 0.65)
    c = nb.mix(nb.mul(h1, 0.75), '#52606f', '#76869a')
    c = nb.mix(nb.mul(h2, 0.35), c, '#4a5564')
    fl = nb.remap(nb.noise(pos, scale=420.0, detail=1.0), 0.64, 0.70)
    c = nb.mix(nb.mul(fl, 0.6), c, '#9aa6b6')
    fd = nb.remap(nb.noise(nb.vscale(pos, 1.3), scale=420.0, detail=1.0), 0.65, 0.71)
    c = nb.mix(nb.mul(fd, 0.6), c, '#3a4350')

    # papers that were pinned up: the fabric under them kept its colour, the rest faded
    def rect_mask(face, x0, z0, x1, z1):
        soft = 0.004
        k = nb.mn(nb.mn(nb.remap(x, x0 - soft, x0 + soft), nb.remap(x, x1 + soft, x1 - soft)),
                  nb.mn(nb.remap(z, z0 - soft, z0 + soft), nb.remap(z, z1 + soft, z1 - soft)))
        return nb.mul(k, front if face < 0 else back)
    rm = None
    for r in RECTS:
        k = rect_mask(*r)
        rm = k if rm is None else nb.mx(rm, k)
    fade = nb.remap(nb.noise(pos, scale=3.0, detail=3.0), 0.3, 0.7, 0.10, 0.17)
    c = nb.mix(nb.mul(nb.sub(1.0, rm), fade), c, '#8a9099')
    # pin holes: dark pricks round the corners of the old papers, a few strays
    holes = None
    for (face, x0, z0, x1, z1) in RECTS:
        for (px, pz) in ((x0 + 0.012, z1 - 0.012), (x1 - 0.012, z1 - 0.012), (x0 + 0.014, z0 + 0.014),
                         (x1 - 0.013, z0 + 0.013), ((x0 + x1) / 2, z1 - 0.01)):
            for (dx, dz) in ((0.0, 0.0), (0.007, -0.005)):
                d = LC.dist2(nb, x, z, px + dx, pz + dz)
                k = nb.mul(nb.remap(d, 0.0016, 0.0009), front if face < 0 else back)
                holes = k if holes is None else nb.mx(holes, k)
    stray = nb.remap(nb.voronoi(pos, scale=24.0, feature='F1'), 0.045, 0.03)
    stray = nb.mul(stray, nb.remap(nb.noise(pos, scale=3.0, detail=2.0), 0.55, 0.62))
    holes = nb.mx(holes, nb.mul(stray, nb.mx(front, back)))
    c = nb.mix(nb.mul(holes, 0.9), c, '#1c1f24')

    # rubbed band at chair-back height (front face): darker, greasy, flattened, more pilling
    band = nb.mul(nb.mn(nb.remap(z, 0.64, 0.78), nb.remap(z, 1.10, 0.96)), front)
    along = nb.remap(nb.noise(nb.vscale(pos, (1.0, 1.0, 0.2)), scale=2.2, detail=2.0), 0.3, 0.7, 0.6, 1.0)
    band = nb.mul(nb.mul(band, along), nb.remap(nb.noise(pos, scale=25.0, detail=3.0), 0.3, 0.7, 0.7, 1.0))
    c = nb.mix(nb.mul(band, 0.95), c, '#2e343d')
    pill = nb.remap(nb.noise(pos, scale=900.0, detail=1.0), 0.62, 0.68)
    c = nb.mix(nb.mul(pill, nb.add(nb.mul(band, 0.55), 0.10)), c, '#9aa3ae')
    # hand grime near the ends (people steady themselves on a panel end going round it)
    ends = nb.mul(nb.remap(nb.math('ABSOLUTE', x), 0.45, 0.59),
                  nb.mn(nb.remap(z, 0.75, 0.95), nb.remap(z, 1.45, 1.2)))
    c = nb.mix(nb.mul(ends, nb.remap(nb.noise(pos, scale=18.0, detail=3.0), 0.35, 0.7, 0.2, 0.6)), c, '#3a3d40')
    L.wear(m, base=c, mottle=0.12, mottle_scale=2.5, grime='#3a3e44', cav_dist=0.02, cav_amt=0.45, floor_h=0.3,
           floor_amt=0.4, speckle=0.2, streak=0.0,
           extra=[(lambda nb_, p_: nb_.mul(nb_.remap(nb_.xyz(p_)[2], 0.35, 0.10), 0.35), '#48453f')])
    return m


def build():
    fab = fabric()
    trim = A.plastic('panel_trim', '#b3ab9a', rough=0.42, grime='#625a4b', mottle=0.12, cav_amt=0.6,
                     floor_h=0.16, floor_amt=0.55, chip='#8b877d', chip_thresh=0.6, speckle=0.3, dust_amt=0.55,
                     extra=[(LC.box_mask((-0.62, -0.05, 0.8), (-0.57, 0.05, 1.35), soft=0.05, amount=0.5,
                                         noise_scale=20.0, noise_amt=0.8), '#6f675a'),
                            (LC.box_mask((0.57, -0.05, 0.8), (0.62, 0.05, 1.35), soft=0.05, amount=0.5,
                                         noise_scale=20.0, noise_amt=0.8), '#6f675a')])
    foot = A.rubber('panel_foot', '#2a2926', rough=0.6)

    p = []
    # fabric-covered core: faces pillow out a little between the trims
    core = L.box_sub((W - 2 * TRIM + 0.004, FD, Z_CAP - Z_BASE + 0.004), (6, 1, 8), fab)
    hx, hz = (W - 2 * TRIM) / 2, (Z_CAP - Z_BASE) / 2

    def pillow(v):
        u, w = v.x / hx, v.z / hz
        k = max(0.0, 1 - u * u) * max(0.0, 1 - w * w)
        v.y += (0.0014 * k) * (1 if v.y > 0 else -1)
        return v
    L.deform(core, pillow)
    L.smooth(core, 30)
    L.place(core, (0, 0, (Z_BASE + Z_CAP) / 2))
    p.append(core)
    # top cap: rounded top over the full length
    prof = [(-TD / 2, Z_CAP), (TD / 2, Z_CAP), (TD / 2, Z_CAP + 0.012), (TD / 2 - 0.006, H - 0.003),
            (TD / 2 - 0.016, H), (-TD / 2 + 0.016, H), (-TD / 2 + 0.006, H - 0.003), (-TD / 2, Z_CAP + 0.012)]
    p.append(L.prism_x(prof, -W / 2, W / 2, trim, bev=0.0012, seg=1))
    # end trims (vertical channels) and the base cover
    for sx in (-1, 1):
        x0, x1 = sorted((sx * (W / 2 - TRIM), sx * W / 2))
        p.append(L.box_mm(x0, x1, -TD / 2, TD / 2, 0.018, Z_CAP, trim, bev=0.0015, seg=1))
    p.append(L.box_mm(-W / 2 + TRIM, W / 2 - TRIM, -TD / 2 + 0.002, TD / 2 - 0.002, 0.018, Z_BASE, trim, bev=0.0015,
                      seg=1))
    # levelling feet: a glide on a threaded stem under each end
    for sx in (-1, 1):
        p.append(L.cylinder(0.016, 0.008, (sx * 0.53, 0, 0.004), mat=foot, segs=8, bev=0.002))
        p.append(L.cylinder(0.0055, 0.012, (sx * 0.53, 0, 0.014), mat=foot, segs=6))
    ob = L.join(p, 'cubicle_panel')
    return {
        'objects': [ob],
        'env': 'floor',
        'ao_dist': 0.25,
        'ao_size': 512,
        'albedo_size': 1024,
        'albedo_samples': 8,
        'preview': {'views': [{'az': -30, 'el': 12}, {'az': -12, 'el': 8, 'zoom': 2.6, 'target': (0.0, 0.0, 1.05)},
                              {'az': 160, 'el': 15}]},
    }
