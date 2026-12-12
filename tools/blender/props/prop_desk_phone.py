"""
desk_phone - a beige late-1980s multi-line office desk phone (body 0.22 x 0.24 m, about
0.10 m high with the handset): a wedge body whose keypad face slopes toward the user, the
handset lying in a trough down the left side, a 3 x 4 keypad with printed legends (1-9 * 0 #
and the old letter groups), HOLD / XFER / CONF / RDL keys, four line keys with lamp windows,
a dark display window strip, a red message lamp, a speaker grille, a typed extension card
under a clear cover and a made-up maker's mark (keypad sheet from props_lib_a4.py). A coiled
cord loops from the handset's mouthpiece end onto the desk and back into the side of the
base. Yellowed, finger grime round the keys, dust in the corners.

Origin: desk surface, centre of the base. Front (user side) faces -Y (glTF +Z).
Nodes:
  desk_phone  base, keys, cord (the cord is part of the base)
  handset     the handset, origin = its centre (it rests on the base; lift it freely)
Materials of note:
  phone_led   the red message lamp, flat colour, UV 0..1, no AO (drive its emissive)
"""
import math

from mathutils import Vector

import props_lib as L
import props_lib_a4 as A
import props_lib_cellar as LC
import props_lib_house as LH

BW, BD = 0.22, 0.24
YF, ZF = -0.106, 0.030          # front edge of the sloping face
YB, ZB = 0.074, 0.064           # back edge of the sloping face
TH = math.atan2(ZB - ZF, YB - YF)
DIR = Vector((0.0, math.cos(TH), math.sin(TH)))       # up the slope
NRM = Vector((0.0, -math.sin(TH), math.cos(TH)))      # out of the slope
XL = -0.032                     # the handset trough is left of this
TROUGH = 0.007                  # trough depth
HS_X, HS_S, HS_H = -0.071, 0.088, 0.026      # handset frame: x, along the slope, above the slope face
HS_LEN = 0.205


def on_slope(x, s, h=0.0):
    return Vector((x, YF, ZF)) + DIR * s + NRM * h


def body_profile(dz=0.0):
    return [(-BD / 2, 0.0), (BD / 2, 0.0), (BD / 2, 0.056 + dz), (0.108, 0.071 + dz), (0.092, ZB + 0.004 + dz),
            (YB, ZB + dz), (YF, ZF + dz), (-0.117, 0.027 + dz * 0.5), (-BD / 2, 0.021)]


def key(cell, x, s, w, h, mat, height=0.0045):
    """key cap on the slope; corner attribute key_uv -> its cell of the keypad sheet"""
    kb = L.box((w, h, height), (0, 0, 0), mat, bev=0.0014, seg=1)
    L.apply_mods(kb)
    u0, v0, u1, v1 = A.key_cell(cell)

    def fn(poly, co):
        if poly.normal.z > 0.7:
            u = min(0.96, max(0.04, 0.5 + co.x / w))
            v = min(0.94, max(0.06, 0.5 + co.y / h))
        else:
            u, v = 0.03, 0.5
        return (u0 + (u1 - u0) * u, v0 + (v1 - v0) * v, 0.0)
    A.corner_attr(kb, 'key_uv', fn)
    M = A.frame_from((1, 0, 0), DIR, NRM, on_slope(x, s, height / 2 - 0.001))
    return A.put_frame(kb, M)


def build():
    sheet = A.art('keypad', 'keypad.jpg')
    body = L.material('phone_body', '#c9b994', rough=0.38)

    def mark(nb, pos):
        # maker's mark printed on the front lip, right of centre (sampled from the keypad sheet)
        x, y, z = nb.xyz(pos)
        u0, v0, u1, v1 = A.key_cell('MARK')
        xa, xb, za, zb = 0.046, 0.094, 0.006, 0.0225
        u = nb.add(u0, nb.mul(nb.remap(x, xa, xb), u1 - u0))
        v = nb.add(v0, nb.mul(nb.remap(z, za, zb), v1 - v0))
        c = LC.lum(nb, LC.sample(nb, sheet, u, v, extension='EXTEND'))
        ink = nb.remap(c, 0.45, 0.30)
        inside = nb.mul(nb.mn(nb.remap(x, xa, xa + 0.001), nb.remap(x, xb, xb - 0.001)),
                        nb.mn(nb.remap(z, za, za + 0.001), nb.remap(z, zb, zb - 0.001)))
        frontf = nb.remap(nb.xyz(nb.geom('Normal'))[1], -0.6, -0.9)
        return nb.mul(nb.mul(ink, inside), nb.mul(frontf, 0.85))

    def grille(nb, pos):
        # speaker slots, lower right of the keypad face
        x, y, z = nb.xyz(pos)
        s = nb.add(nb.mul(nb.sub(y, YF), DIR.y), nb.mul(nb.sub(z, ZF), DIR.z))
        slot = nb.remap(nb.math('ABSOLUTE', nb.sub(nb.math('FRACT', nb.mul(s, 1 / 0.004)), 0.5)), 0.22, 0.16)
        reg = nb.mul(nb.mn(nb.remap(x, 0.056, 0.058), nb.remap(x, 0.098, 0.096)),
                     nb.mn(nb.remap(s, 0.012, 0.013), nb.remap(s, 0.040, 0.039)))
        up = nb.remap(nb.xyz(nb.geom('Normal'))[2], 0.8, 0.9)
        return nb.mul(nb.mul(slot, reg), up)

    def seam(nb, pos):
        # the split line between the top and bottom mouldings, round the sides
        z = nb.xyz(pos)[2]
        side = nb.math('LESS_THAN', nb.math('ABSOLUTE', nb.xyz(nb.geom('Normal'))[2]), 0.5)
        return nb.mul(nb.remap(nb.math('ABSOLUTE', nb.sub(z, 0.0155)), 0.0007, 0.0003), side)

    def fingers(nb, pos):
        return nb.mul(LC.spot_mask(tuple(on_slope(0.03, 0.095)), 0.06, amount=0.55, scale=90.0)(nb, pos),
                      nb.remap(nb.xyz(nb.geom('Normal'))[2], 0.6, 0.9))
    A_ = [(mark, '#4a4336'), (grille, '#2a2620'), (seam, '#5c5444'), (fingers, '#8f8266'),
          A.dust(0.5, scale=40.0, col='#b3ab98')]
    L.wear(body, mottle=0.14, mottle_scale=9.0, grime='#6e6149', cav_dist=0.012, cav_amt=0.75, speckle=0.3,
           streak=0.0, extra=A_)
    # key caps and the extension card: UVs straight into the keypad sheet (crisp legends)
    keys = LC.tex_material('phone_keys', sheet, rough=0.45)
    hand = A.plastic('phone_handset', '#c9b994', rough=0.36, grime='#6a5c44', mottle=0.15, mottle_scale=10.0,
                     cav_dist=0.01, cav_amt=0.7, speckle=0.3, dust_amt=0.45,
                     extra=[(lambda nb_, p_: nb_.mul(nb_.remap(nb_.noise(p_, scale=35.0, detail=3.0), 0.45, 0.7),
                                                     0.45), '#8d7f62')])
    dark = L.material('phone_dark', '#262421', rough=0.45)
    lcd = L.material('phone_lcd', '#3a4038', rough=0.12)
    L.wear(lcd, mottle=0.2, mottle_scale=80.0, grime='#20231f', cav_dist=0.004, cav_amt=0.5,
           extra=[A.dust(0.4, scale=80.0, col='#8a8c84')])
    card = LC.tex_material('phone_card', sheet, rough=0.18)
    cover = L.material('phone_cover', '#b9b4a6', rough=0.2)
    L.wear(cover, mottle=0.3, mottle_scale=80.0, grime='#6d6a5c', cav_dist=0.004, cav_amt=0.5,
           extra=[A.dust(0.6, scale=80.0, col='#b5b0a2')])
    led = L.material('phone_led', '#5e0b09', rough=0.3)
    cordm = L.material('phone_cord', '#c4b594', rough=0.45)
    L.wear(cordm, mottle=0.25, mottle_scale=50.0, grime='#5a4e3a', cav_dist=0.004, cav_amt=0.6, speckle=0.3,
           extra=[A.dust(0.35, scale=60.0, col='#a49c88')])

    p = []
    # ------------------------------------------------------------- base: keypad wedge + handset trough
    right = L.prism_x(body_profile(), XL, BW / 2, body, bev=0.004, seg=2)
    left = L.prism_x(body_profile(-TROUGH), -BW / 2, XL + 0.002, body, bev=0.004, seg=2)
    p += [right, left]
    # cradle saddles in the trough under the handset's two ends (the hook switch at the back one)
    for s_ in (HS_S - 0.080, HS_S + 0.080):
        sd = L.box((0.040, 0.034, 0.010), (0, 0, 0), body, bev=0.003, seg=1)
        A.put_frame(sd, A.frame_from((1, 0, 0), DIR, NRM, on_slope(HS_X, s_, -0.005)))
        p.append(sd)
    # hook switch plunger, just behind the back saddle
    p.append(A.put_frame(L.box((0.012, 0.008, 0.012), (0, 0, 0), dark, bev=0.002, seg=1),
                         A.frame_from((1, 0, 0), DIR, NRM, on_slope(HS_X, HS_S + 0.080 + 0.022, -0.002))))
    # rubber feet
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.append(L.cylinder(0.008, 0.003, (sx * 0.085, sy * 0.095, 0.0015), mat=dark, segs=8))
    # keys: line keys, 3 x 4 digits, function column
    for i, x in enumerate((-0.016, 0.005, 0.026, 0.047)):
        p.append(key('L%d' % (i + 1), x, 0.150, 0.017, 0.0105, keys, 0.004))
    rows = (0.124, 0.105, 0.086, 0.067)
    digits = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '*', '0', '#']
    for r, s_ in enumerate(rows):
        for c, x in enumerate((-0.012, 0.010, 0.032)):
            p.append(key(digits[r * 3 + c], x, s_, 0.0175, 0.0125, keys))
        p.append(key(['HOLD', 'XFER', 'CONF', 'RDL'][r], 0.068, s_, 0.021, 0.0125, keys))
    # display window strip, red message lamp, card window
    win = L.box((0.086, 0.015, 0.002), (0, 0, 0), lcd, bev=0.0006, seg=1)
    p.append(A.put_frame(win, A.frame_from((1, 0, 0), DIR, NRM, on_slope(0.016, 0.171, -0.0004))))
    bez = L.ring_prism(L.rounded_rect(0.094, 0.021, 0.003, 1), L.rounded_rect(0.086, 0.015, 0.001, 1), 0.0, 0.0018,
                       dark, bev=0.0005, seg=1)
    p.append(A.put_frame(bez, A.frame_from((1, 0, 0), DIR, NRM, on_slope(0.016, 0.171, -0.0004))))
    lamp = L.lathe([(0.0, 0.0), (0.0048, 0.0), (0.0048, 0.0012), (0.0038, 0.0032), (0.0018, 0.0042), (0.0, 0.0045)],
                   segs=12, mat=led, sharp=60)
    A.scale_verts(lamp, 1.35, 1.0, 1.0)
    p.append(A.put_frame(lamp, A.frame_from((1, 0, 0), DIR, NRM, on_slope(0.092, 0.171, -0.0004))))
    p.append(A.put_frame(L.ring_prism(L.rounded_rect(0.0165, 0.0115, 0.003, 2), L.rounded_rect(0.013, 0.0098, 0.0025,
                                                                                                 2),
                                      0.0, 0.0015, dark, bev=0.0004, seg=1),
                         A.frame_from((1, 0, 0), DIR, NRM, on_slope(0.092, 0.171, -0.0003))))
    cd = L.box((0.054, 0.016, 0.0012), (0, 0, 0), card, bev=0.0)
    L.apply_mods(cd)
    cu0, cv0, cu1, cv1 = A.key_cell('CARD')
    A.corner_attr(cd, 'key_uv', lambda poly, co: (cu0 + (cu1 - cu0) * (0.5 + co.x / 0.054),
                                                  cv0 + (cv1 - cv0) * (0.5 + co.y / 0.016), 0.0))
    p.append(A.put_frame(cd, A.frame_from((1, 0, 0), DIR, NRM, on_slope(0.014, 0.030, -0.0003))))
    # the clear cover's rim (the card shows through the clear window, glossy)
    cv = L.ring_prism(L.rounded_rect(0.062, 0.023, 0.002, 1), L.rounded_rect(0.054, 0.016, 0.001, 1), 0.0, 0.0016,
                      cover, bev=0.0004, seg=1)
    p.append(A.put_frame(cv, A.frame_from((1, 0, 0), DIR, NRM, on_slope(0.014, 0.030, -0.0003))))
    # cord jack on the left side
    p.append(L.box_mm(-BW / 2 - 0.0015, -BW / 2 + 0.001, -0.052, -0.036, 0.008, 0.020, dark, bev=0.0008, seg=1))

    # ------------------------------------------------------------- handset (own node)
    secs = [(-0.1025, 0.046, 0.030, -0.004), (-0.097, 0.052, 0.036, -0.006), (-0.062, 0.052, 0.036, -0.006),
            (-0.046, 0.044, 0.024, 0.002), (0.046, 0.044, 0.024, 0.002), (0.062, 0.052, 0.036, -0.006),
            (0.097, 0.052, 0.036, -0.006), (0.1025, 0.046, 0.030, -0.004)]
    loops = []
    for (ly, w, h, zc) in secs:
        rr = L.rounded_rect(w, h, 0.0095, 2)
        loops.append([(x, ly, zc + z) for (x, z) in reversed(rr)])
    hs = L.loft(loops, hand, sharp=55)
    # ear / mouth caps underneath (dark rings), seen from the side
    caps = []
    for ly in (-0.080, 0.080):
        caps.append(L.cylinder(0.019, 0.003, (0, ly, -0.0245), mat=dark, segs=14))
    hp = [hs] + caps
    lo = Vector([min(v.co[i] for o in hp for v in o.data.vertices) for i in range(3)])
    hi = Vector([max(v.co[i] for o in hp for v in o.data.vertices) for i in range(3)])
    M = A.frame_from((1, 0, 0), DIR, NRM, on_slope(HS_X, HS_S, HS_H))
    hc = M @ ((lo + hi) / 2)                  # the handset's own bounding-box centre
    for o in hp:
        A.put_frame(o, M)
    handset = L.join(hp, 'handset', origin=tuple(hc))
    # the mouthpiece end of the handset (where the cord leaves it), front, underneath
    cord0 = M @ Vector((0.0, -0.100, -0.012))

    # ------------------------------------------------------------- coiled cord
    ctrl = [cord0, cord0 + Vector((-0.012, -0.012, -0.004)), Vector((-0.122, -0.128, 0.022)),
            Vector((-0.142, -0.130, 0.0055)), Vector((-0.170, -0.100, 0.0055)), Vector((-0.172, -0.055, 0.0055)),
            Vector((-0.150, -0.030, 0.0060)), Vector((-0.128, -0.040, 0.010)), Vector((-0.112, -0.044, 0.014))]
    pts = A.coil_path(ctrl, 0.0042, 0.0073, per_turn=5, fillet=0.02, ends=0.008)
    p.append(L.lowres(L.sweep(pts, 0.0015, sides=4, mat=cordm, sharp=80), 0.35))
    base = L.join(p, 'desk_phone')
    A.attr_to_uv(base, 'key_uv', ('phone_keys', 'phone_card'))
    # the underside never shows: give its texels to the top
    A.lowres_where(base, lambda poly: poly.normal.z < -0.9 and poly.center.z < 0.004, 0.1)
    return {
        'objects': [base, handset],
        'special': ('phone_led',),
        'keep_uv': ('phone_keys', 'phone_card'),
        'env': 'floor',
        'ao_dist': 0.06,
        'ao_size': 1024,
        'albedo_size': 1024,
        'albedo_samples': 8,
        'preview': {'views': [{'az': -28, 'el': 30}, {'az': -8, 'el': 50, 'zoom': 2.2, 'target': (0.03, -0.01, 0.06)},
                              {'az': -75, 'el': 18, 'emit': {'phone_led': ('#ff2010', 6.0)}}]},
    }
