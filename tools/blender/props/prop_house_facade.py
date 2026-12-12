"""
house_facade - the front of a small 1960s one-and-a-half-storey suburban house as a stage
set: a 9.0 m front-gable wall (eaves 3.1 m, gable to 6.25 m, roof ridge ~6.5 m) with 1.2 m
side returns, horizontal lap siding (real 10 cm clapboard steps; faded sage paint, peeling
low down, mildew run under the sills, splash dirt at the foot), a parged block foundation,
corner boards, a belly band at the gable base, frieze and rake boards, the asphalt-shingle
roof overhanging 0.34 m at the front with gutters along both eaves and a downpipe at the
front left corner. A small concrete stoop (two risers of 0.18 m up to 0.36 m) with two
white posts and a shallow shed roof shelters the front door; a house number plate (1418)
beside it. Four windows - a picture window with two narrow double-hung side lights, a
mulled pair of double-hungs, two double-hungs in the gable - with casings, sills and
aprons, and closed curtains just behind the glass; a louvred vent near the peak. Nothing
behind the wall: the doorway opens onto nothing (the game builds the room behind it).

Origin: ground level, centre of the front wall line (the clapboards' outer face); front
faces -Y (glTF +Z); the returns run back to Blender y = +1.2 (glTF z = -1.2). The doorway
is centred on x = 0: clear opening 0.926 m between the jambs, head 2.41 m, threshold 0.36 m
(the stoop's top). Parts more than 0.3 m behind the front (the returns' and the roof's
back, which the game's backdrop hides) get less of the texture atlas.
Nodes:
  house_facade   everything but the door leaf
  front_door     the door leaf (0.914 x 2.032 x 0.045, three stair-step amber lights, mail
                 slot, brass knob and deadbolt, kick plate); origin = the hinge line at the
                 bottom of the leaf, glTF translation (0.459, 0.370, -0.140): hinges on the
                 right seen from the street, rotation.y < 0 swings it inward (-1.35 = open)
Materials of note:
  window         the panes: UV 0..1 per pane, no AO (thin dark glass, alpha 0.5)
"""
import math

import bmesh
import bpy

import props_lib as L
import props_lib_a4 as A
import props_lib_cellar as LC
import props_lib_house as LH

W2 = 4.5                       # half width of the front wall
EAVE = 3.10                    # top of the side walls
PEAK = 6.25                    # gable apex (siding); the ridge is ~6.5
SLOPE = (PEAK - EAVE) / W2
RET = 1.2                      # side returns
HID = 0.30                     # behind this (y) the game's backdrop hides everything
FOUND = 0.42                   # foundation top
EXP, BT = 0.10, 0.012          # clapboard exposure / butt
PORCH_Z = 0.36
WALL_T = 0.16
CAS = 0.09                     # casing width
BAND = (2.98, 3.10)            # belly band
OVER = 0.34                    # rake overhang in front
EAVE_OUT = 0.40                # eave overhang at the sides
DOOR_W, DOOR_H, DOOR_T = 0.914, 2.032, 0.045
DOOR_Z0 = PORCH_Z + 0.010
DOOR_Y0 = 0.095                # leaf outer face
OPEN_X = DOOR_W / 2 + 0.006    # jamb inner faces
HEAD_Z = DOOR_Z0 + DOOR_H + 0.006
HINGE = (DOOR_W / 2 + 0.002, DOOR_Y0 + DOOR_T, DOOR_Z0)
# windows: (x0, x1, z0, z1, [(u0, u1, 'dh' | 'fixed'), ...])
WINDOWS = [
    (-3.75, -1.65, 1.15, 2.45, [(-3.75, -3.32, 'dh'), (-3.27, -2.13, 'fixed'), (-2.08, -1.65, 'dh')]),
    (1.70, 3.70, 1.15, 2.45, [(1.70, 2.675, 'dh'), (2.725, 3.70, 'dh')]),
    (-1.22, -0.46, 3.58, 4.62, [(-1.22, -0.46, 'dh')]),
    (0.46, 1.22, 3.58, 4.62, [(0.46, 1.22, 'dh')]),
]
VENT = (-0.30, 0.30, 5.10, 5.55)
NUM = (-0.86, 1.70)            # house number plate centre (x, z)
NUM_W, NUM_H = 0.28, 0.112
PIPE_Y = 0.15                  # downpipe (left side wall)
LAP = 0.02                     # the siding runs this far on behind the trim round the openings
BACK_Y = (0.045, 0.065)        # dark backing behind the siding (safety net for any slit)
WELL_Y = 0.19                  # back of the dark wells behind the windows (curtains at ~0.14)


def zu(x):
    """underside of the roof deck at |x| (the soffit line)"""
    return PEAK + 0.02 - SLOPE * abs(x)


def openings(lap=LAP):
    """rectangles (x0, x1, z0, z1) the siding stops at: the outline of each opening's trim
    (casings, apron, drip cap) shrunk by `lap`, so the boards run on behind the trim"""
    out = [(-OPEN_X - 0.02 - CAS + lap, OPEN_X + 0.02 + CAS - lap, -1.0, HEAD_Z + 0.02 + CAS + 0.02 - lap)]
    for (x0, x1, z0, z1, _) in WINDOWS:
        out.append((x0 - CAS + lap, x1 + CAS - lap, z0 - 0.15 + lap, z1 + CAS + 0.02 - lap))
    out.append((VENT[0] - 0.07 + lap, VENT[1] + 0.07 - lap, VENT[2] - 0.07 + lap, VENT[3] + 0.07 - lap))
    return out


def cut(intervals, a, b):
    out = []
    for (x0, x1) in intervals:
        if b <= x0 or a >= x1:
            out.append((x0, x1))
            continue
        if a > x0:
            out.append((x0, a))
        if b < x1:
            out.append((b, x1))
    return out


def rows(z0, z1):
    """clapboard rows (bottom, top) from z0 up to z1 (the last one may be shorter)"""
    out = []
    z = z0
    while z < z1 - 0.02:
        out.append((z, min(z + EXP, z1)))
        z += EXP
    return out


def siding(mat):
    """lap siding: each row a face leaning back by the butt thickness + the butt's underside,
    cut round the openings; the gable rows end under the frieze"""
    bm = bmesh.new()
    ops = openings()
    # the wall rows run on up behind the band, the gable rows out under the frieze to the
    # soffit and both behind the corner boards: no line of sight past a trim edge finds a gap
    for gable, (zb, zt) in [(False, r) for r in rows(FOUND, BAND[1])] + [(True, r) for r in rows(BAND[1] - 0.01,
                                                                                                   PEAK + 0.02)]:
        if not gable:
            xa0, xb0 = -W2 + 0.005, W2 - 0.005
        else:
            xm = (PEAK + 0.02 - zt) / SLOPE - 0.002
            if xm < 0.03:
                continue
            xa0, xb0 = -xm, xm
        # split the row at the openings' sides; over each piece keep what is outside them
        # (a row that only reaches into an opening keeps its part below / above it)
        xs = sorted({xa0, xb0} | {c for o in ops if o[3] > zb and o[2] < zt for c in o[:2] if xa0 < c < xb0})
        for xa, xb in zip(xs[:-1], xs[1:]):
            xc = (xa + xb) / 2
            keep = [(zb, zt)]
            for (x0, x1, o0, o1) in ops:
                if x0 < xc < x1:
                    keep = cut(keep, o0, o1)
            for (za, zc) in keep:
                if zc - za < 0.003:
                    continue
                ya, yc = BT * (za - zb) / (zt - zb), BT * (zc - zb) / (zt - zb)
                A.quad(bm, [(xa, ya, za), (xb, ya, za), (xb, yc, zc), (xa, yc, zc)], (0, -1, 0.1))
                if za == zb:
                    A.quad(bm, [(xa, 0.0, zb), (xa, BT, zb), (xb, BT, zb), (xb, 0.0, zb)], (0, 0, -1))
    # side returns (split at HID so the hidden part can be given fewer texels)
    for sx in (-1, 1):
        xo, xi = sx * W2, sx * (W2 - BT)
        for (zb, zt) in rows(FOUND, BAND[0] + 0.005):
            for (ya, yb) in ((0.01, HID), (HID, RET)):
                A.quad(bm, [(xo, ya, zb), (xo, yb, zb), (xi, yb, zt), (xi, ya, zt)], (sx, 0, 0.1))
                A.quad(bm, [(xo, ya, zb), (xi, ya, zb), (xi, yb, zb), (xo, yb, zb)], (0, 0, -1))
        for (ya, yb) in ((0.01, HID), (HID, RET)):
            A.quad(bm, [(xi, ya, BAND[0]), (xi, yb, BAND[0]), (xi, yb, EAVE + 0.04), (xi, ya, EAVE + 0.04)],
                   (sx, 0, 0))
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    ob = L.obj_from_bm('siding', bm, mat)
    L.smooth(ob, 20)
    A.lowres_where(ob, lambda p: p.center.y > HID, 0.3)
    return ob


def slope_prism(sx, ztop, zbot, x1, y0, y1, mat, x0=0.0):
    """a board / slab following the gable slope on one side (sx = +-1), between the lines
    z = zu(x) + zbot and zu(x) + ztop, from |x| = x0 to x1, y0..y1"""
    pts = [(x0, zu(x0) + zbot), (x1, zu(x1) + zbot), (x1, zu(x1) + ztop), (x0, zu(x0) + ztop)]
    pts = [(sx * x, z) for (x, z) in pts]
    if sx < 0:
        pts = list(reversed(pts))
    return L.prism_y(pts, y0, y1, mat, bev=0.0)


def split_y(make, y0, y1, factor=0.3):
    """make(ya, yb) for the visible part (y < HID) and the hidden part behind (lowres)"""
    if y1 <= HID:
        return [make(y0, y1)]
    return [make(y0, HID), L.lowres(make(HID, y1), factor)]


def backing(mat):
    """one dark matte slab BACK_Y behind the siding over the whole front wall up to the
    roof deck; holes at the doorway and the windows, their edges buried in the jambs (so
    no coplanar faces) - anything that is not wall shows black, never the world behind"""
    xw = W2 - 0.04
    top = [(xw, zu(xw) - 0.005), (0.0, zu(0.0) - 0.005), (-xw, zu(xw) - 0.005)]
    ob = L.prism_y([(-xw, 0.0), (xw, 0.0)] + top, BACK_Y[0], BACK_Y[1], mat, bev=0.0)
    holes = [L.box_mm(-OPEN_X - 0.005, OPEN_X + 0.005, BACK_Y[0] - 0.02, BACK_Y[1] + 0.02, PORCH_Z, HEAD_Z + 0.005,
                      mat, bev=0.0)]
    for (x0, x1, z0, z1, _) in WINDOWS:
        holes.append(L.box_mm(x0 + 0.005, x1 - 0.005, BACK_Y[0] - 0.02, BACK_Y[1] + 0.02, z0 - 0.03, z1 - 0.005,
                              mat, bev=0.0))
    A.bake_world(ob)
    for h in holes:
        A.bake_world(h)
    cutter = L.join(holes, 'back_holes')
    A.boolean(ob, cutter, 'DIFFERENCE', transfer=True, sharp=30.0)
    bpy.data.objects.remove(cutter, do_unlink=True)
    # behind each window a dark well (open to the front) round the curtains, so no line of
    # sight through the glass gets past them
    parts = [ob]
    for (x0, x1, z0, z1, _) in WINDOWS:
        parts.append(L.open_box(x0 + 0.005, x1 - 0.005, BACK_Y[1] - 0.005, WELL_Y, z0 - 0.03, z1 - 0.005, mat,
                                open_face='FRONT'))
    return L.join(parts, 'backing')


def rect_frame(x0, x1, z0, z1, ya, yb, wt, mat, wb=None):
    """a sash / frame: ring of width wt (bottom rail wb) in the XZ plane, from y = ya to yb"""
    wb = wt if wb is None else wb
    cx, w, h = (x0 + x1) / 2, x1 - x0, z1 - z0
    outer = L.rect(w, h, cx, (z0 + z1) / 2)
    inner = L.rect(w - 2 * wt, h - wt - wb, cx, (z0 + wb + z1 - wt) / 2)
    return L.ring_prism(outer, inner, -yb, -ya, mat, rot=(90, 0, 0), bev=0.0)


def pane(x0, x1, z0, z1, y, mat, back=False):
    """a quad in the XZ plane facing -Y (+Y with back)"""
    return L.grid_plane(x1 - x0, z1 - z0, 1, 1, loc=((x0 + x1) / 2, y, (z0 + z1) / 2),
                        rot=(-90, 0, 0) if back else (90, 0, 0), mat=mat)


def curtain(x0, x1, z0, z1, y, mat, seed=0.0):
    """two closed curtain panels: soft pleats, a little fuller at the meeting edges"""
    bm = bmesh.new()
    xm = (x0 + x1) / 2
    for (a, b, s) in ((x0, xm + 0.01, 1), (xm - 0.01, x1, -1)):
        n = max(6, int((b - a) / 0.045))
        grid = []
        for j in range(3):
            zz = z0 + (z1 - z0) * j / 2
            row = []
            for i in range(n + 1):
                t = i / n
                x = a + (b - a) * t
                ph = 2 * math.pi * (x - a) / 0.09 + seed
                dep = 0.018 * math.sin(ph) * (0.75 + 0.25 * math.sin(zz * 3.0 + seed)) + 0.006 * (1 - t if s > 0 else t)
                row.append(bm.verts.new((x, y + dep + (0.004 if s < 0 else 0.0), zz)))
            grid.append(row)
        for j in range(2):
            for i in range(n):
                bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
    bm.normal_update()
    for f in bm.faces:
        if f.normal.y > 0:
            f.normal_flip()
    ob = L.obj_from_bm('curtain', bm, mat)
    L.smooth(ob, 80)
    return ob


def window(x0, x1, z0, z1, units, m):
    p = []
    trim, glass, cur = m['trim'], m['glass'], m['curtain']
    # casing, head with drip cap, sloped sill with horns, apron
    for (a, b) in ((x0 - CAS, x0), (x1, x1 + CAS)):
        p.append(L.box_mm(a, b, -0.024, 0.0, z0 - 0.03, z1 + CAS, trim, bev=0.003, seg=1))
    p.append(L.box_mm(x0 - CAS - 0.01, x1 + CAS + 0.01, -0.028, 0.0, z1, z1 + CAS, trim, bev=0.003, seg=1))
    p.append(L.box_mm(x0 - CAS - 0.02, x1 + CAS + 0.02, -0.045, 0.0, z1 + CAS, z1 + CAS + 0.02, trim, bev=0.003,
                      seg=1))
    sill = [(-0.075, z0 - 0.065), (0.10, z0 - 0.065), (0.10, z0 + 0.004), (-0.075, z0 - 0.035)]
    p.append(L.prism_x(sill, x0 - CAS - 0.035, x1 + CAS + 0.035, trim, bev=0.003, seg=1))
    p.append(L.box_mm(x0 - CAS, x1 + CAS, -0.02, 0.0, z0 - 0.15, z0 - 0.064, trim, bev=0.003, seg=1))
    # jambs and head jamb (the reveal)
    p.append(L.lowres(L.box_mm(x0 - 0.002, x0 + 0.018, -0.002, 0.11, z0 - 0.01, z1, trim, bev=0.0), 0.5))
    p.append(L.lowres(L.box_mm(x1 - 0.018, x1 + 0.002, -0.002, 0.11, z0 - 0.01, z1, trim, bev=0.0), 0.5))
    p.append(L.lowres(L.box_mm(x0, x1, -0.002, 0.11, z1 - 0.018, z1 + 0.002, trim, bev=0.0), 0.5))
    # sashes and panes; mullions between mulled units
    for k, (u0, u1, kind) in enumerate(units):
        if k > 0:
            pu1 = units[k - 1][1]
            p.append(L.box_mm(pu1 - 0.018, u0 + 0.018, -0.008, 0.11, z0 - 0.01, z1, trim, bev=0.002, seg=1))
        a, b = u0 + 0.018, u1 - 0.018
        if kind == 'dh':
            zm = (z0 + z1) / 2
            p.append(rect_frame(a, b, zm - 0.02, z1 - 0.018, 0.030, 0.062, 0.045, trim))
            p.append(pane(a + 0.045, b - 0.045, zm + 0.025, z1 - 0.063, 0.046, glass))
            p.append(rect_frame(a, b, z0 - 0.002, zm + 0.02, 0.064, 0.096, 0.045, trim, wb=0.06))
            p.append(pane(a + 0.045, b - 0.045, z0 + 0.058, zm - 0.025, 0.080, glass))
        else:
            p.append(rect_frame(a, b, z0 - 0.004, z1 - 0.018, 0.045, 0.085, 0.05, trim))
            p.append(pane(a + 0.05, b - 0.05, z0 + 0.046, z1 - 0.068, 0.065, glass))
    p.append(curtain(x0 + 0.01, x1 - 0.01, z0 + 0.01, z1 - 0.01, 0.135, cur, seed=x0 * 3.1))
    return p


def door_leaf(m):
    paint, brass, dglass = m['door'], m['brass'], m['door_glass']
    q = []
    y0, y1 = DOOR_Y0, DOOR_Y0 + DOOR_T
    q.append(L.box_mm(-DOOR_W / 2, DOOR_W / 2, y0, y1, DOOR_Z0, DOOR_Z0 + DOOR_H, paint, bev=0.003, seg=1))
    # stair-step lights: amber glass in a small square moulding, both faces
    for (cx, dz) in ((-0.21, 1.46), (0.0, 1.58), (0.21, 1.70)):
        cz = DOOR_Z0 + dz
        q.append(pane(cx - 0.075, cx + 0.075, cz - 0.075, cz + 0.075, y0 - 0.0012, dglass))
        q.append(pane(cx - 0.075, cx + 0.075, cz - 0.075, cz + 0.075, y1 + 0.0012, dglass, back=True))
        for yy in (y0, y1 + 0.007):
            fr = L.ring_prism(L.rect(0.19, 0.19, cx, cz), L.rect(0.15, 0.15, cx, cz), 0.0, 0.007, paint, bev=0.0)
            q.append(L.place(fr, (0, yy, 0), (90, 0, 0)))
    # knob + rose and deadbolt on both faces, mail slot, kick plate
    knob = [(0.0, 0.0), (0.007, 0.0), (0.007, 0.014), (0.012, 0.022), (0.024, 0.036), (0.028, 0.048), (0.026, 0.056),
            (0.016, 0.062), (0.0, 0.063)]
    rose = [(0.0, 0.0), (0.028, 0.0), (0.028, 0.004), (0.020, 0.008), (0.0, 0.009)]
    bolt = [(0.0, 0.0), (0.022, 0.0), (0.022, 0.006), (0.016, 0.012), (0.0, 0.013)]
    kz = DOOR_Z0 + 0.92
    for (yy, rot) in ((y0, (90, 0, 0)), (y1, (-90, 0, 0))):
        q.append(L.lathe(knob, segs=10, mat=brass, loc=(-0.38, yy, kz), rot=rot, sharp=50))
        q.append(L.lathe(rose, segs=10, mat=brass, loc=(-0.38, yy, kz), rot=rot, sharp=50))
        q.append(L.lathe(bolt, segs=10, mat=brass, loc=(-0.38, yy, kz + 0.16), rot=rot, sharp=50))
    q.append(L.box_mm(-0.15, 0.15, y0 - 0.004, y0, DOOR_Z0 + 0.79, DOOR_Z0 + 0.865, brass, bev=0.0015, seg=1))
    q.append(L.box_mm(-0.13, 0.13, y0 - 0.009, y0 - 0.004, DOOR_Z0 + 0.805, DOOR_Z0 + 0.85, brass, bev=0.002, seg=1))
    q.append(L.box_mm(-0.14, 0.14, y1, y1 + 0.004, DOOR_Z0 + 0.79, DOOR_Z0 + 0.865, brass, bev=0.0015, seg=1))
    q.append(L.box_mm(-0.41, 0.41, y0 - 0.002, y0, DOOR_Z0 + 0.02, DOOR_Z0 + 0.22, brass, bev=0.0008, seg=1))
    # the leaf's knuckles of the three butt hinges (on the hinge line)
    for zc in (0.25, 1.0, 1.78):
        q.append(L.cylinder(0.007, 0.06, (HINGE[0], HINGE[1], DOOR_Z0 + zc), mat=brass, segs=8))
    return q


def materials():
    siding = L.material('siding', '#9fa891', rough=0.72)
    ex = []
    for (x0, x1, z0, z1, _) in WINDOWS:
        ex.append((LC.streak_mask((x0 + x1) / 2, 0.0, z0 - 0.15, 0.9, (x1 - x0) * 0.4, amount=0.55, fade_pow=1.4),
                   '#5a5e4f'))
    ex.append((LC.streak_mask(-W2 - 0.03, PIPE_Y, EAVE, 2.4, 0.35, amount=0.5), '#5d5a4c'))

    def peel(nb, pos):
        n = nb.remap(nb.noise(pos, scale=2.5, detail=5.0, rough=0.7), 0.6, 0.66)
        low = nb.remap(nb.xyz(pos)[2], 2.5, 0.5, 0.5, 1.0)
        return nb.mul(n, low)
    ex.append((peel, '#7f7a6d'))
    L.wear(siding, mottle=0.2, mottle_scale=0.8, grime='#45473c', cav_dist=0.1, cav_amt=0.45, floor_h=1.0,
           floor_amt=0.55, chip='#7c786b', chip_edge=0.004, chip_amt=0.9, chip_scale=14.0, chip_thresh=0.55,
           speckle=0.35, streak=0.4, seed=4.0, extra=ex)
    trim = L.material('facade_trim', '#e0dbcc', rough=0.6)
    L.wear(trim, mottle=0.18, mottle_scale=1.5, grime='#5c584b', cav_dist=0.05, cav_amt=0.55, floor_h=0.6,
           floor_amt=0.5, chip='#8a8576', chip_edge=0.004, chip_amt=1.0, chip_scale=20.0, chip_thresh=0.55,
           speckle=0.35, streak=0.35, seed=1.0, extra=[A.dust(0.3, scale=3.0, col='#a29c8c')])
    # asphalt shingles: courses up the slope, tabs along the eave, each tab its own shade
    roof = L.material('roof_shingle', '#4a4743', rough=0.88)
    nb = L.NB(roof)
    pos = nb.geom('Position')
    x, y, z = nb.xyz(pos)
    nx, ny, nz = nb.xyz(nb.geom('Normal'))
    sina = nb.math('SQRT', nb.math('MAXIMUM', nb.sub(1.0, nb.mul(nz, nz)), 0.01))
    course = nb.math('DIVIDE', z, nb.mul(sina, 0.14))
    row_i = nb.math('FLOOR', course)
    row_f = nb.math('FRACT', course)
    side = nb.math('GREATER_THAN', nb.math('ABSOLUTE', nx), nb.math('ABSOLUTE', ny))
    along = A.lerp(nb, side, x, y)
    tabs = nb.add(nb.mul(along, 1 / 0.33), nb.mul(row_i, 0.5))
    tab_i = nb.math('FLOOR', tabs)
    slot = nb.remap(nb.math('FRACT', tabs), 0.025, 0.012)
    edge = nb.remap(row_f, 0.08, 0.02)
    cv = nb.new('ShaderNodeCombineXYZ')
    nb._in(cv.inputs[0], tab_i)
    nb._in(cv.inputs[1], row_i)
    tabn = nb.noise(cv.outputs[0], scale=0.71, detail=1.0)
    c = nb.mix(nb.remap(tabn, 0.3, 0.7), '#3e3c39', '#4a4743')
    c = nb.mix(nb.mx(slot, edge), c, '#1a1918')
    gran = nb.remap(nb.noise(pos, scale=200.0, detail=1.0), 0.4, 0.75)
    c = nb.mix(nb.mul(gran, 0.3), c, '#6e6a62')

    def moss(nb_, p_):
        return nb_.mul(nb_.remap(nb_.noise(p_, scale=1.5, detail=4.0), 0.55, 0.7), 0.5)
    L.wear(roof, base=c, mottle=0.2, mottle_scale=1.0, grime='#262522', cav_dist=0.05, cav_amt=0.4, speckle=0.3,
           streak=0.5, seed=7.0, extra=[(moss, '#3f4a36')])
    found = L.material('foundation', '#8d8a83', rough=0.9)

    def crazing(nb_, p_):
        crack = nb_.remap(nb_.voronoi(p_, scale=2.2, feature='DISTANCE_TO_EDGE'), 0.005, 0.0015)
        return nb_.mul(nb_.mul(crack, nb_.remap(nb_.noise(p_, scale=4.0, detail=2.0), 0.5, 0.62)), 0.45)
    L.wear(found, mottle=0.25, mottle_scale=2.0, grime='#4a453c', cav_dist=0.05, cav_amt=0.5, floor_h=0.3,
           floor_amt=0.6, speckle=0.5, streak=0.3, extra=[(crazing, '#4f4b44')])
    concrete = L.material('porch_concrete', '#99958c', rough=0.85)
    L.wear(concrete, mottle=0.25, mottle_scale=2.5, grime='#4c473e', cav_dist=0.05, cav_amt=0.55, floor_h=0.15,
           floor_amt=0.5, chip='#b4b0a6', chip_edge=0.008, chip_amt=0.8, chip_thresh=0.55, speckle=0.5,
           extra=[(LC.stain_mask((0.4, -0.5, 0.36), 0.3, amount=0.5), '#6c665a'), A.dust(0.4, scale=4.0)])
    door = L.material('door_paint', '#2c5753', rough=0.45)
    L.wear(door, mottle=0.2, mottle_scale=3.0, grime='#16221f', cav_dist=0.02, cav_amt=0.6, floor_h=0.6,
           floor_amt=0.4, chip='#7a7465', chip_edge=0.003, chip_amt=1.0, chip_thresh=0.55, speckle=0.3, streak=0.2,
           extra=[(LC.spot_mask((-0.38, DOOR_Y0, DOOR_Z0 + 0.95), 0.18, amount=0.6), '#1b2523')])
    brass = A.brass('facade_brass', rough=0.5)
    dglass = L.material('door_glass', '#7a5420', rough=0.15)
    L.wear(dglass, mottle=0.45, mottle_scale=25.0, grime='#3a240c', cav_dist=0.01, cav_amt=0.7, speckle=0.2)
    gut = A.plastic('gutter', '#d9d5c8', rough=0.45, grime='#5b564a', mottle=0.15, mottle_scale=2.0, cav_amt=0.6,
                    speckle=0.35, streak=0.6, dust_amt=0.3,
                    extra=[(LC.rust_spots_mask(scale=6.0, thresh=0.66, amount=0.7), '#7a5434')])
    glass = LH.glass('window', '#2b3333', alpha=0.5, rough=0.05)
    cur = L.material('curtain', '#c7ae80', rough=0.9)
    nb = L.NB(cur)
    weave = nb.remap(nb.math('SINE', nb.mul(nb.xyz(nb.geom('Position'))[2], 160.0)), 0.6, 1.0)
    L.wear(cur, base=nb.mix(nb.mul(weave, 0.2), '#c7ae80', '#9c7d4e'), mottle=0.2, mottle_scale=4.0,
           grime='#6b5838', cav_dist=0.03, cav_amt=0.5, speckle=0.2)
    num = LC.tex_material('house_number', A.art('house_number', 'house_number.jpg'), rough=0.4)
    back = L.material('facade_back', '#0e0d0c', rough=0.95)
    return {'back': back, 'siding': siding, 'trim': trim, 'roof': roof, 'found': found, 'concrete': concrete, 'door': door,
            'brass': brass, 'door_glass': dglass, 'gutter': gut, 'glass': glass, 'curtain': cur, 'num': num}


def build():
    m = materials()
    trim, roof, gut, concrete, found, brass = m['trim'], m['roof'], m['gutter'], m['concrete'], m['found'], m['brass']
    p = [siding(m['siding'])]
    # ------------------------------------------------------------- corner boards, band, frieze
    for sx in (-1, 1):
        x0, x1 = sorted((sx * (W2 - 0.11), sx * (W2 + 0.026)))
        p.append(L.box_mm(x0, x1, -0.026, 0.0, FOUND - 0.03, BAND[0] + 0.01, trim, bev=0.003, seg=1))
        x0, x1 = sorted((sx * W2, sx * (W2 + 0.026)))
        p.append(L.box_mm(x0, x1, -0.026, 0.11, FOUND - 0.03, BAND[0] + 0.01, trim, bev=0.003, seg=1))
        # the band round the corner along the returns
        bx0, bx1 = sorted((sx * W2, sx * (W2 + 0.03)))
        p += split_y(lambda ya, yb: L.box_mm(bx0, bx1, ya, yb, BAND[0], BAND[1], trim, bev=0.003, seg=1), 0.0, RET)
        # frieze under the rake soffit, from the apex down to the band
        xb = (PEAK - 0.17 - BAND[1]) / SLOPE
        xt = (PEAK + 0.02 - BAND[1]) / SLOPE
        pts = [(0.0, PEAK - 0.17), (xb, BAND[1]), (xt, BAND[1]), (0.0, PEAK + 0.02)]
        pts = [(sx * a, b) for (a, b) in pts]
        if sx < 0:
            pts = list(reversed(pts))
        p.append(L.prism_y(pts, -0.022, 0.0, trim, bev=0.0))
    p.append(L.box_mm(-W2 - 0.026, W2 + 0.026, -0.03, 0.0, BAND[0], BAND[1], trim, bev=0.003, seg=1))
    p.append(L.box_mm(-W2 - 0.036, W2 + 0.036, -0.045, 0.0, BAND[1], BAND[1] + 0.02, trim, bev=0.003, seg=1))
    # ------------------------------------------------------------- foundation (parged block), stops at the doorway
    fx = W2 - 0.010
    for (a, b) in ((-fx, -OPEN_X), (OPEN_X, fx)):
        p.append(L.box_mm(a, b, 0.010, 0.2, 0.0, FOUND, found, bev=0.006, seg=1))
    p.append(L.box_mm(-OPEN_X, OPEN_X, 0.010, 0.2, 0.0, PORCH_Z - 0.004, found, bev=0.0))
    for sx in (-1, 1):
        fx0, fx1 = sorted((sx * (W2 - 0.18), sx * fx))
        p += split_y(lambda ya, yb: L.box_mm(fx0, fx1, ya, yb, 0.0, FOUND, found, bev=0.006, seg=1), 0.010, RET)
    # the dark backing behind the whole wall (open at the door and the windows)
    p.append(backing(m['back']))
    # ------------------------------------------------------------- roof, rake boards, gutters
    xe = W2 + EAVE_OUT
    prof = [(0.0, 0.115), (0.0, 0.0), (0.085, 0.0), (0.105, 0.02), (0.105, 0.06), (0.12, 0.075), (0.12, 0.10),
            (0.128, 0.11), (0.128, 0.118), (0.122, 0.118), (0.122, 0.112), (0.114, 0.10), (0.114, 0.078),
            (0.099, 0.062), (0.099, 0.022), (0.082, 0.006), (0.006, 0.006), (0.006, 0.115)]
    gx0, gz0 = xe + 0.004, zu(xe) + 0.07
    for sx in (-1, 1):
        p += split_y(lambda ya, yb: slope_prism(sx, 0.20, 0.0, xe, ya, yb, trim), -OVER, RET)
        p += split_y(lambda ya, yb: slope_prism(sx, 0.23, 0.20, xe + 0.025, ya, yb, roof), -OVER - 0.05, RET)
        p.append(slope_prism(sx, 0.20, -0.04, xe + 0.03, -OVER - 0.03, -OVER, trim))

        def gutter_part(ya, yb, pr=prof):
            pts = [(sx * (gx0 + u), gz0 + v) for (u, v) in pr]
            return L.prism_y(pts if sx > 0 else list(reversed(pts)), ya, yb, gut, bev=0.0)
        p += split_y(gutter_part, -OVER + 0.01, RET)
        p.append(gutter_part(-OVER + 0.006, -OVER + 0.010, prof[:9]))
    # ridge cap: a shallow chevron over the two shingle courses
    rz, rx, rt = zu(0.0) + 0.225, 0.14, 0.022
    ridge = [(-rx, rz - SLOPE * rx), (0.0, rz), (rx, rz - SLOPE * rx), (rx, rz - SLOPE * rx + rt), (0.0, rz + rt),
             (-rx, rz - SLOPE * rx + rt)]
    p += split_y(lambda ya, yb: L.prism_y(ridge, ya, yb, roof, bev=0.0), -OVER - 0.05, RET)
    # downpipe: from the gutter outlet, an offset in to the side wall, down, kick-out onto a splash block
    dx = -(xe + 0.06)
    pipe = [(dx, PIPE_Y, gz0 + 0.004), (dx, PIPE_Y, 2.66), (-(W2 + 0.05), PIPE_Y, 2.48),
            (-(W2 + 0.05), PIPE_Y, 0.34), (-(W2 + 0.22), PIPE_Y, 0.10)]
    p.append(L.sweep(pipe, 0.034, sides=8, mat=gut, fillet=0.07, fillet_segs=3, scale_xy=(1.0, 0.7), sharp=50))
    for zz in (0.9, 1.9):
        p.append(L.box_mm(-(W2 + 0.09), -W2, PIPE_Y - 0.04, PIPE_Y + 0.04, zz, zz + 0.03, gut, bev=0.003, seg=1))
    p.append(L.box_mm(-(W2 + 0.48), -(W2 + 0.14), PIPE_Y - 0.12, PIPE_Y + 0.10, 0.0, 0.05, concrete, bev=0.01,
                      seg=1))
    # ------------------------------------------------------------- the stoop
    p.append(L.box_mm(-1.25, 1.25, -0.80, 0.03, 0.0, PORCH_Z, concrete, bev=0.012, seg=1))
    p.append(L.box_mm(-0.80, 0.80, -1.10, -0.78, 0.0, PORCH_Z / 2, concrete, bev=0.012, seg=1))
    for sx in (-1, 1):
        xc = sx * 1.12
        p.append(L.box_mm(xc - 0.06, xc + 0.06, -0.76, -0.64, PORCH_Z, PORCH_Z + 0.08, trim, bev=0.006, seg=1))
        p.append(L.box_mm(xc - 0.045, xc + 0.045, -0.745, -0.655, PORCH_Z + 0.08, 2.50, trim, bev=0.006, seg=1))
        p.append(L.box_mm(xc - 0.06, xc + 0.06, -0.76, -0.64, 2.50, 2.545, trim, bev=0.006, seg=1))
    p.append(L.box_mm(-1.32, 1.32, -0.76, -0.64, 2.545, 2.70, trim, bev=0.004, seg=1))
    proof = L.prism_x([(-0.99, 2.66), (0.02, 2.82), (0.02, 2.94), (-0.99, 2.78)], -1.40, 1.40, trim, bev=0.0)
    proof.data.materials.append(roof)
    p.append(A.mats_by_normal(proof, lambda n, c: 1 if n.z > 0.5 else 0))
    # ------------------------------------------------------------- door frame, stops, casing, threshold, number
    for sx in (-1, 1):
        x0, x1 = sorted((sx * OPEN_X, sx * (OPEN_X + 0.02)))
        p.append(L.box_mm(x0, x1, -0.004, WALL_T, PORCH_Z, HEAD_Z + 0.02, trim, bev=0.0))
        x0, x1 = sorted((sx * (OPEN_X - 0.012), sx * OPEN_X))
        p.append(L.box_mm(x0, x1, DOOR_Y0 - 0.012, DOOR_Y0, PORCH_Z, HEAD_Z, trim, bev=0.0))
        x0, x1 = sorted((sx * (OPEN_X + 0.02), sx * (OPEN_X + 0.02 + CAS)))
        p.append(L.box_mm(x0, x1, -0.028, 0.0, PORCH_Z, HEAD_Z + 0.02 + CAS, trim, bev=0.003, seg=1))
    p.append(L.box_mm(-OPEN_X - 0.02, OPEN_X + 0.02, -0.004, WALL_T, HEAD_Z, HEAD_Z + 0.02, trim, bev=0.0))
    p.append(L.box_mm(-OPEN_X, OPEN_X, DOOR_Y0 - 0.012, DOOR_Y0, HEAD_Z - 0.012, HEAD_Z, trim, bev=0.0))
    p.append(L.box_mm(-OPEN_X - 0.02 - CAS, OPEN_X + 0.02 + CAS, -0.032, 0.0, HEAD_Z + 0.02, HEAD_Z + 0.02 + CAS, trim,
                      bev=0.003, seg=1))
    p.append(L.box_mm(-OPEN_X - 0.03 - CAS, OPEN_X + 0.03 + CAS, -0.048, 0.0, HEAD_Z + 0.02 + CAS,
                      HEAD_Z + 0.04 + CAS, trim, bev=0.003, seg=1))
    p.append(L.box_mm(-OPEN_X, OPEN_X, -0.05, WALL_T, PORCH_Z - 0.004, PORCH_Z + 0.008, brass, bev=0.002, seg=1))
    p.append(L.box_mm(NUM[0] - NUM_W / 2, NUM[0] + NUM_W / 2, -0.014, 0.004, NUM[1] - NUM_H / 2, NUM[1] + NUM_H / 2,
                      m['num'], bev=0.0))
    # ------------------------------------------------------------- windows, vent
    for (x0, x1, z0, z1, units) in WINDOWS:
        p += window(x0, x1, z0, z1, units, m)
    vx0, vx1, vz0, vz1 = VENT
    for (a, b) in ((vx0 - 0.07, vx0), (vx1, vx1 + 0.07)):
        p.append(L.box_mm(a, b, -0.024, 0.0, vz0 - 0.07, vz1 + 0.07, trim, bev=0.003, seg=1))
    for (a, b) in ((vz0 - 0.07, vz0), (vz1, vz1 + 0.07)):
        p.append(L.box_mm(vx0, vx1, -0.024, 0.0, a, b, trim, bev=0.003, seg=1))
    zz = vz0 + 0.03
    while zz < vz1 - 0.02:
        p.append(L.box((vx1 - vx0, 0.05, 0.006), ((vx0 + vx1) / 2, 0.0, zz), trim, bev=0.0, rot=(-35, 0, 0)))
        zz += 0.05
    facade = L.join(p, 'house_facade')
    A.uv_by_material(facade, 'house_number', lambda co: ((co.x - NUM[0]) / NUM_W + 0.5, (co.z - NUM[1]) / NUM_H + 0.5))
    leaf = L.join(door_leaf(m), 'front_door', origin=HINGE)
    return {
        'objects': [facade, leaf],
        'special': ('window', 'facade_back'),
        'keep_uv': ('house_number',),
        'env': 'floor',
        'ao_dist': 0.5,
        'ao_size': 1024,
        'albedo_size': 2048,
        'albedo_samples': 8,
        'preview': {'views': [{'az': -28, 'el': 6},
                              {'az': -20, 'el': 8, 'zoom': 3.2, 'target': (0.0, -0.3, 1.5)},
                              {'az': -38, 'el': 10, 'zoom': 3.0, 'target': (0.0, 0.0, 1.4),
                               'pose': {'front_door': ('Z', -77)}},
                              {'az': -70, 'el': 15, 'zoom': 1.8, 'target': (-4.2, 0.3, 3.2)},
                              {'az': -45, 'el': 4, 'zoom': 4.0, 'target': (-4.6, -0.1, 2.7)}]},
    }
