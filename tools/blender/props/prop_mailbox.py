"""
mailbox - a curbside rural mailbox on a timber post: a black enamelled steel tunnel box
(0.165 x 0.48, 0.22 high, rolled beads near both ends) on a 2x6 board carried by a 4x4 post
with two diagonal braces. The door is hinged at the bottom (sprung a little at the top, its
latch tab bent out); the red flag on the right-hand side is up. The box is dented on the
top front corner and creased along the right side; the paint is sun-chalked to grey on top,
rusting along the seams and the bottom edge. Stick-on gold digits on the left side read
14 6 - the 2 has peeled off, leaving its cleaner ghost.

Origin: ground at the post centre; front (the door) faces -Y (glTF +Z). The box overhangs
the post toward the front. Box bottom 1.04 m, top 1.26 m, the flag's top 1.31 m.
Nodes:
  mailbox   all of it
"""
import math

from mathutils import Vector

import props_lib as L
import props_lib_a4 as A
import props_lib_cellar as LC

HW, HS = 0.0825, 0.14           # box half width, height of the straight sides
ZB = 1.04                       # box bottom
YF, YB = -0.262, 0.212          # box body front (behind the door) / back
POST = 0.089
POST_H = 1.0
BOARD = (0.038, 0.184, -0.20, 0.20)   # a 2x8: thickness, width, y0, y1
FLAG_PIVOT = (0.135, ZB + 0.075)      # (y, z) on the right-hand (+X) side
DENT_TOP = Vector((-0.045, -0.165, ZB + HS + 0.072))
DIGITS = [('1', 0), ('4', 1), ('6', 3)]   # tile index in mailbox_number.jpg; tile 2 (the '2') is gone
DIG_W, DIG_H, DIG_Z, DIG_Y0 = 0.034, 0.051, ZB + 0.062, 0.075   # sticker size, centre height, first centre (y)


def profile(off=0.0, n_top=16, r=0.006):
    """tunnel section (x, z), CCW seen from the front: flat bottom, rounded bottom corners,
    straight sides, half-round top; `off` grows it all round"""
    w = HW + off
    pts = []
    for k in range(3):
        a = math.radians(-90 + 45 * k)
        pts.append(((w - r) + r * math.cos(a), ZB - off + r + r * math.sin(a)))
    for k in range(n_top + 1):
        a = math.pi * k / n_top
        pts.append((w * math.cos(a), ZB + HS + w * math.sin(a)))
    for k in range(3):
        a = math.radians(180 + 45 * k)
        pts.append((-(w - r) + r * math.cos(a), ZB - off + r + r * math.sin(a)))
    return pts


def dents(v):
    """push the shell in: a round dent on the top front left, a long crease on the right side"""
    axis = Vector((0.0, v.y, ZB + HS))
    d = (v - DENT_TOP).length
    if d < 0.11:
        k = math.exp(-(d / 0.045) ** 2 * 1.6) * 0.017
        v = v + (axis - v).normalized() * k
    if v.x > HW - 0.02 and v.z < ZB + HS:
        g = math.exp(-((v.y + 0.09) / 0.09) ** 2) * math.exp(-((v.z - (ZB + 0.09)) / 0.022) ** 2)
        v = v - Vector((0.006 * g, 0.0, 0.0))
    return v


def body(mat):
    mid = [-0.21, -0.19, -0.175, -0.16, -0.145, -0.13, -0.11, -0.08, -0.04, 0.0, 0.05, 0.10, 0.15]
    ys = [YF, YF + 0.016, YF + 0.019, YF + 0.026, YF + 0.029] + mid + [YB - 0.029, YB - 0.026, YB - 0.019,
                                                                      YB - 0.016, YB]
    nb = len(ys)
    bead = {2: 0.0035, 3: 0.0035, nb - 4: 0.0035, nb - 3: 0.0035}
    loops = [[(x, y, z) for (x, z) in profile(bead.get(i, 0.0))] for i, y in enumerate(ys)]
    ob = L.loft(loops, mat, name='box', sharp=50.0)
    L.deform(ob, dents)
    return ob


def door(mat, metal):
    """the front: a pressed cover a little bigger than the box, hinged at the bottom, sprung
    open ~2 deg at the top; latch tab on top, hinge knuckles at the bottom corners"""
    parts = []
    out = profile(0.005, n_top=16, r=0.004)
    face = profile(0.002, n_top=16, r=0.004)
    loops = [[(x, YF - 0.010, z) for (x, z) in face], [(x, YF - 0.007, z) for (x, z) in out],
             [(x, YF + 0.012, z) for (x, z) in out]]
    parts.append(L.loft(loops, mat, name='door', sharp=40.0))
    # latch tab (bent forward) at the top
    parts.append(L.oriented_box((0.026, 0.002, 0.03), (0.0, YF - 0.018, ZB + HS + HW + 0.004), (0, -0.6, 1.0), metal,
                                bev=0.0008, seg=1))
    hinge_z = ZB - 0.002
    sprung = math.radians(2.2)

    def spring(v):
        dz = v.z - hinge_z
        return Vector((v.x, v.y - dz * math.sin(sprung), hinge_z + dz * math.cos(sprung)))
    for o in parts:
        A.bake_world(o)
        L.deform(o, spring)
    for sx in (-1, 1):
        parts.append(L.cylinder(0.0045, 0.03, (sx * (HW - 0.012), YF - 0.006, hinge_z), rot=(0, 90, 0), mat=metal,
                                segs=8))
    return parts


def flag(paint, metal):
    """flag up: a flat arm standing on its pivot on the +X side, the flag plate at the top"""
    y, z = FLAG_PIVOT
    x = HW + 0.006
    parts = [L.box_mm(x - 0.0015, x + 0.0015, y - 0.009, y + 0.009, z - 0.03, z + 0.17, paint, bev=0.001, seg=1),
             L.box_mm(x - 0.0015, x + 0.0015, y - 0.004, y + 0.085, z + 0.105, z + 0.165, paint, bev=0.0015, seg=1)]
    parts.append(L.cylinder(0.0075, 0.008, (HW + 0.002, y, z), rot=(0, 90, 0), mat=metal, segs=10))
    parts.append(L.cylinder(0.004, 0.004, (x + 0.003, y, z), rot=(0, 90, 0), mat=metal, segs=8))
    # the stop bracket the arm rests against when up
    parts.append(L.box_mm(HW, HW + 0.004, y + 0.012, y + 0.024, z + 0.02, z + 0.05, metal, bev=0.001, seg=1))
    return parts


def build():
    paint = L.material('mailbox_paint', '#252524', rough=0.6, metal=0.2)
    L.wear(paint, mottle=0.3, mottle_scale=8.0, grime='#4a4741', cav_dist=0.01, cav_amt=0.5, chip='#6d5a48',
           chip_edge=0.003, chip_amt=1.0, chip_scale=60.0, chip_thresh=0.55, speckle=0.4, streak=0.3,
           extra=[(LC.dust_mask(0.75, scale=6.0, nz0=0.3, nz1=0.9), '#77736b'),
                  (LC.rust_spots_mask(scale=18.0, thresh=0.64, amount=0.85), '#6b3f22'),
                  (LC.box_mask((-0.2, -0.4, ZB - 0.02), (0.2, 0.4, ZB + 0.012), soft=0.006, amount=0.7,
                               noise_scale=40.0, noise_amt=0.8), '#5c3a22'),
                  (LC.box_mask((-HW - 0.02, DIG_Y0 - 2 * 0.038 - DIG_W / 2, DIG_Z - DIG_H / 2),
                               (-HW + 0.01, DIG_Y0 - 2 * 0.038 + DIG_W / 2, DIG_Z + DIG_H / 2), soft=0.002,
                               amount=0.6), '#141414')])
    flagm = A.painted_metal('mailbox_flag', '#a8261c', rough=0.5, chip='#7d6a5a', chip_thresh=0.56, rust=True,
                            streak=0.2, dust_amt=0.3)
    metal = A.galvanised('mailbox_metal', rough=0.45, streak=0.2, white_rust=0.3, dust_amt=0.2,
                         extra=[(LC.rust_spots_mask(scale=30.0, thresh=0.6, amount=0.8), '#6e4426')])
    wood = L.material('mailbox_post', '#7b7465', rough=0.9)
    nb = L.NB(wood)
    pos = nb.geom('Position')
    gv = nb.new('ShaderNodeVectorMath', operation='MULTIPLY')
    nb._in(gv.inputs[0], pos)
    nb._in(gv.inputs[1], (60.0, 60.0, 2.0))
    grain = nb.remap(nb.noise(gv.outputs[0], scale=3.0, detail=6.0, rough=0.6), 0.35, 0.7)
    c = nb.mix(nb.mul(grain, 0.6), '#857d6c', '#4f4a41')
    checks = nb.remap(nb.noise(gv.outputs[0], scale=9.0, detail=2.0), 0.7, 0.74)
    c = nb.mix(checks, c, '#2e2b26')
    L.wear(wood, base=c, mottle=0.3, mottle_scale=3.0, grime='#3b362e', cav_dist=0.02, cav_amt=0.5, floor_h=0.35,
           floor_amt=0.8, speckle=0.3, streak=0.4,
           extra=[(lambda nb_, p_: nb_.mul(nb_.remap(nb_.noise(p_, scale=5.0, detail=4.0), 0.55, 0.65), 0.5),
                   '#4c5a3c')])
    digits = LC.tex_material('mailbox_number', A.art('mailbox_number', 'mailbox_number.jpg'), rough=0.35)
    p = []
    # ------------------------------------------------------------------ post, board, braces, fasteners
    h = POST / 2
    p.append(L.box_mm(-h, h, -h, h, -0.05, POST_H, wood, bev=0.004, seg=1))
    t, w, y0, y1 = BOARD
    p.append(L.box_mm(-w / 2, w / 2, y0, y1, POST_H, POST_H + t, wood, bev=0.004, seg=1))
    for sy in (-1, 1):
        a = Vector((0.0, sy * h, POST_H - 0.26))
        b = Vector((0.0, sy * 0.17, POST_H - 0.004))
        dirv = (b - a)
        p.append(L.oriented_box((0.038, 0.038, dirv.length + 0.02), (a + b) / 2, dirv, wood, bev=0.003, seg=1))
    for sy in (-1, 1):
        for dz in (0.012, 0.026):
            p.append(L.cylinder(0.0045, 0.002, (0.0, sy * (h + 0.0008), POST_H - 0.26 + dz + 0.02), rot=(90, 0, 0),
                                mat=metal, segs=8))
    # ------------------------------------------------------------------ the box
    p.append(body(paint))
    # mounting flanges along the bottom, screwed to the board
    for sx in (-1, 1):
        x0, x1 = sorted((sx * (HW - 0.004), sx * (HW + 0.014)))
        p.append(L.box_mm(x0, x1, -0.21, 0.19, ZB - 0.0015, ZB + 0.0015, paint, bev=0.0008, seg=1))
        for y in (-0.15, 0.12):
            p.append(L.cylinder(0.0045, 0.003, (sx * (HW + 0.007), y, ZB + 0.0025), mat=metal, segs=8))
    p += door(paint, metal)
    p += flag(flagm, metal)
    # stick-on digits on the left side (read from the left: 1 4 _ 6, front to the right)
    for ch, tile in DIGITS:
        yc = DIG_Y0 - tile * 0.038
        q = L.grid_plane(DIG_W, DIG_H, 1, 1, loc=(-HW - 0.0006, yc, DIG_Z), rot=(90, 0, -90), mat=digits)
        p.append(q)
    ob = L.join(p, 'mailbox')

    def dig_uv(co):
        k = min(range(4), key=lambda i: abs(co.y - (DIG_Y0 - i * 0.038)))
        u = (k + ((DIG_Y0 - k * 0.038) - co.y) / DIG_W + 0.5) / 4.0
        return (u, (co.z - DIG_Z) / DIG_H + 0.5)
    A.uv_by_material(ob, 'mailbox_number', dig_uv)
    return {
        'objects': [ob],
        'keep_uv': ('mailbox_number',),
        'env': 'floor',
        'ao_dist': 0.15,
        'ao_size': 512,
        'albedo_size': 1024,
        'preview': {'views': [{'az': 35, 'el': 14},
                              {'az': -80, 'el': 10, 'zoom': 2.8, 'target': (0.0, -0.03, 1.14)},
                              {'az': -30, 'el': 35, 'zoom': 2.8, 'target': (0.0, -0.03, 1.14)}]},
    }
