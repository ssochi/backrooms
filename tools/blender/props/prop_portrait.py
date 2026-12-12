"""
portrait - an oil portrait in a heavy gilt frame, wall-mounted (0.62 x 0.06 x 0.80 m):
moulded frame 8 cm wide (sight edge, bead, cove, a rising ogee to the crest, rounded outer
fall) with cast shell ornaments at the corners and the middle of the top and bottom rails;
old water gilding, dulled and darkened, grime in the hollows, rubbed through to the red
bole on the high points and chipped to the white gesso at the corners. The canvas
(0.46 x 0.64) is an original painting drawn by house_art.py portrait: a head-and-shoulders
figure in a dark coat against a brown-olive ground, the pale face dragged and smeared,
under darkened varnish with fine craquelure.

Origin: wall surface, bottom centre of the frame (y = 0 in Blender = the wall, the frame
stands out toward -Y). Hang the bottom edge about 1.25 m above the floor (canvas centre
~1.65 m).
Materials of note:
  portrait  the canvas, UV 0..1 across it (upright), own baseColor texture (the
            painting, 736 x 1024), no AO; the game may swap the texture
"""
import math

import bmesh
from mathutils import Vector

import props_lib as L
import props_lib_cellar as LC
import props_lib_house as LH

SW, SH = 0.46, 0.64                 # sight (visible canvas)
FW = 0.08                           # moulding width
CZ = FW + SH / 2                    # canvas centre height
CANVAS_T = 0.022                    # canvas plane (out from the wall)
SLIP = 0.018                        # linen slip between the canvas and the gilt moulding
# gilt moulding profile (s outward from the sight edge, t out from the wall), outer edge first
PROFILE = [(0.080, 0.0), (0.080, 0.028), (0.079, 0.037), (0.076, 0.046), (0.071, 0.054), (0.066, 0.059),
           (0.060, 0.0605), (0.054, 0.059), (0.049, 0.054), (0.044, 0.047), (0.038, 0.041), (0.032, 0.037),
           (0.028, 0.0375), (0.025, 0.040), (0.022, 0.0405), (0.0195, 0.038), (SLIP, 0.034), (SLIP, 0.030)]
SLIP_PROFILE = [(SLIP + 0.0005, 0.030), (SLIP, 0.0305), (0.004, 0.0262), (0.0, 0.0245), (0.0, CANVAS_T)]


def profile_t(s):
    """frame surface height (out from the wall) at distance s outward from the sight edge"""
    pts = sorted(PROFILE[:-2] + SLIP_PROFILE[2:-1])
    s = min(max(s, pts[0][0]), pts[-1][0])
    for (s0, t0), (s1, t1) in zip(pts, pts[1:]):
        if s0 <= s <= s1:
            return t0 + (t1 - t0) * (s - s0) / max(1e-9, s1 - s0)
    return pts[-1][1]


def shell(cx, cz, ang, w, h, depth, mat, n_ribs=7):
    """cast shell / fan ornament lying on the frame: centred at (cx, cz) in the frame
    plane, opening toward angle `ang` (degrees, 0 = +X, 90 = up), conforming to the
    moulding (relief `depth` above its surface)"""
    bm = bmesh.new()
    nr, na = 4, 10
    a0 = math.radians(ang)
    ux, uz = math.cos(a0), math.sin(a0)            # opening direction
    vx, vz = -uz, ux                               # across
    rows = []
    for i in range(nr + 1):
        rr = 0.15 + 0.85 * i / nr
        row = []
        for j in range(na + 1):
            a = math.pi * (0.06 + 0.88 * j / na)
            rib = 0.35 + 0.65 * abs(math.cos(n_ribs * a)) ** 0.6
            lx = -math.cos(a) * w / 2 * rr
            ly = math.sin(a) * h * rr - h * 0.2
            relief = depth * math.sqrt(max(0.0, 1 - rr * rr * 0.9)) * rib + 0.0008
            x = cx + vx * lx + ux * ly
            z = cz + vz * lx + uz * ly
            sx_ = abs(x) - SW / 2
            sz_ = abs(z - CZ) - SH / 2
            s_ = max(sx_, sz_)
            row.append(bm.verts.new((x, -(profile_t(s_) + relief - 0.0015), z)))
        rows.append(row)
    for i in range(nr):
        for j in range(na):
            bm.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]))
    bm.normal_update()
    for f in bm.faces:
        if f.normal.y > 0:
            f.normal_flip()
    ob = L.obj_from_bm('shell', bm, mat)
    L.smooth(ob, 70)
    return ob


def build():
    gilt = L.material('frame_gilt', '#9c7838', rough=0.38, metal=1.0)

    def rubbed(nb, pos):
        """gold worn off the high points: red bole showing"""
        hi = nb.remap(nb.edge(0.003), 0.03, 0.2)
        n = nb.remap(nb.noise(pos, scale=55.0, detail=5.0, rough=0.7), 0.5, 0.62)
        return nb.mul(nb.mul(hi, n), 0.9)

    def gesso(nb, pos):
        """chips at the corners down to the white gesso"""
        x, y, z = nb.xyz(pos)
        cx = nb.remap(nb.math('ABSOLUTE', x), SW / 2 + 0.04, SW / 2 + 0.08)
        cz = nb.mx(nb.remap(z, FW - 0.04, 0.0), nb.remap(z, SH + FW + 0.04, SH + 2 * FW))
        n = nb.remap(nb.noise(pos, scale=90.0, detail=4.0, rough=0.7), 0.6, 0.66)
        return nb.mul(nb.mul(cx, cz), n)
    L.wear(gilt, mottle=0.55, mottle_scale=9.0, grime='#1e150a', cav_dist=0.015, cav_amt=1.0, speckle=0.5,
           streak=0.2, seed=2.0,
           extra=[(rubbed, '#6e3520'), (gesso, '#cfc6ae'),
                  (LC.dust_mask(0.5, scale=25.0, nz0=0.5, nz1=0.9), '#6f6556')])
    canvas_img = LH.art('portrait', 'portrait.jpg')
    canvas = LC.tex_material('portrait', canvas_img, rough=0.38)
    back = L.material('frame_back', '#2a2018', rough=0.9)
    linen = L.material('frame_slip', '#b7a98a', rough=0.9)
    L.wear(linen, mottle=0.25, mottle_scale=30.0, grime='#5a4c36', cav_dist=0.01, cav_amt=0.6, speckle=0.3,
           extra=[(LC.dust_mask(0.5, scale=25.0, nz0=0.4, nz1=0.8), '#6f6556')])

    p = []
    p.append(LH.frame_mould(SW, SH, PROFILE, cz=CZ, y0=0.0, mat=gilt, name='frame'))
    p.append(LH.frame_mould(SW, SH, SLIP_PROFILE, cz=CZ, y0=0.0, mat=linen, name='slip'))
    # dark slip / backing visible behind the sight edge shadow: the canvas plane
    cv = L.grid_plane(SW + 0.004, SH + 0.004, 1, 1, mat=canvas, name='canvas')
    L.set_uv_planar(cv)
    L.place(cv, (0.0, -CANVAS_T, CZ), (90, 0, 0))
    p.append(cv)
    # stretcher / backing board behind the canvas (closes the rebate if seen at an angle)
    p.append(L.lowres(L.box_mm(-SW / 2 - 0.006, SW / 2 + 0.006, -CANVAS_T + 0.0005, -0.002, FW - 0.006,
                               FW + SH + 0.006, back, bev=0.0), 0.2))
    # shell ornaments: four corners (opening outward along the diagonal) + top and bottom rails
    for (sx, sz) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        ang = math.degrees(math.atan2(sz, sx))
        p.append(shell(sx * (SW / 2 + 0.044), CZ + sz * (SH / 2 + 0.044), ang, 0.08, 0.034, 0.013, gilt, n_ribs=5))
    for sz in (-1, 1):
        p.append(shell(0.0, CZ + sz * (SH / 2 + 0.040), 90 * sz, 0.11, 0.034, 0.012, gilt, n_ribs=7))
    ob = L.join(p, 'portrait')
    return {
        'objects': [ob],
        'keep_uv': ('portrait',),
        'env': 'wall',
        'ao_dist': 0.12,
        'ao_size': 512,
        'albedo_size': 512,
        'albedo_samples': 12,
        'preview': {'views': [{'az': 0, 'el': 3}, {'az': -38, 'el': 12}, {'az': -20, 'el': 25, 'zoom': 3.0,
                                                                         'target': (0.27, -0.04, 0.75)}]},
    }
