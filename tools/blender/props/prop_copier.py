"""
copier - a mid-1990s floor-standing office photocopier, 1.15 x 0.70 m with its trays, 1.10 m
to the top of the document feeder. Warm grey / beige plastic gone yellow unevenly (each
moulding a slightly different shade), darker grey trim.

  * plinth on four casters; three paper cassettes across the front of the pedestal, each with
    a recessed finger pocket, a paper-level window and a size dial (in the albedo)
  * the main front door above them (finger pocket at its top), toner smudges round it
  * the control panel along the top front, sloping toward the user: a printed overlay
    (props_lib_a4b.copier_panel: LCD bezel, key outlines, LED dots, pictograms, START),
    a green-grey LCD window, a 3 x 4 keypad and four function keys with printed caps,
    the big green start button and an orange stop key
  * an automatic document feeder on top: feed head on the left, sloping document tray with
    two paper guides; a coffee ring and a hand-written note taped to its right-hand end
  * the copy tray sticking out of the left side (+ two copies in it), the folded bypass
    tray on the right side; vents on the sides and back (albedo)
  * shoe scuffs at kick height, finger grime round the pockets and the panel, dust on top

Origin: floor, centre of the footprint (with the trays). Front (panel, cassettes) faces -Y
(glTF +Z).
Materials: copier_panel / copier_keys (own texture, builder UVs, no AO) and copier_note
(own texture, UV 0..1, no AO); the rest share the baked atlas.
"""
import math

from mathutils import Vector

import props_lib as L
import props_lib_a4b as B
import props_lib_cellar as LC

X0, X1 = -0.265, 0.540          # body sides
Y0, Y1 = -0.305, 0.350          # body front face, back face
Z_BODY = 0.860                  # top of the lower shell (under the panel)
Z_TOP = 0.975                   # top of the upper shell (under the feeder)
CASS = [(0.090, 0.208), (0.215, 0.333), (0.340, 0.458)]       # cassette fronts (z ranges)
DOOR = (0.466, 0.852)
# control panel slope: front lip C, top back edge D (y, z)
PC = (Y0 - 0.045, 0.892)
PD = (Y0 + 0.072, 0.950)
TH = math.atan2(PD[1] - PC[1], PD[0] - PC[0])
DIR = Vector((0.0, math.cos(TH), math.sin(TH)))      # up the slope
NRM = Vector((0.0, -math.sin(TH), math.cos(TH)))     # out of the slope
SHEET_X0, SHEET_S0 = 0.022, 0.016                    # printed sheet's bottom-left on the slope
ADF_Z = 1.038                   # top of the feeder lid
NOTE_C = (X1 - 0.118, 0.115)    # the taped note on the lid (x, y)
RING_C = (X1 - 0.085, -0.030)   # coffee ring


def on_slope(x, s, h=0.0):
    return Vector((x, PC[0], PC[1])) + DIR * s + NRM * h


def sheet_frame(x, y, h):
    """frame on the control panel slope at sheet coords (x, y) metres, h above the slope"""
    return B.frame_from((1, 0, 0), DIR, NRM, on_slope(SHEET_X0 + x, SHEET_S0 + y, h))


def pocket(x0, x1, z0, z1, y_face, depth, body, dark, xr, zr):
    """a slab front (x0..x1, z0..z1, from y_face back `depth` to the shell face) with a
    rectangular finger pocket (hole xr x zr) and a dark plate at the bottom of the pocket,
    just in front of the shell face"""
    outer = [(x1, z0), (x1, z1), (x0, z1), (x0, z0)]
    hx0, hx1 = xr
    hz0, hz1 = zr
    inner = [(hx1, hz0), (hx1, hz1), (hx0, hz1), (hx0, hz0)]
    # ring_prism works in XY extruded along Z: build it in (x, z) and turn it to face -Y
    ob = L.ring_prism(outer, inner, 0.0, depth, body, bev=0.0015, seg=1)
    L.apply_mods(ob)
    B.put_frame(ob, B.frame_from((1, 0, 0), (0, 0, 1), (0, -1, 0), (0, y_face + depth, 0)))
    back = L.box_mm(hx0 - 0.003, hx1 + 0.003, y_face + depth - 0.0022, y_face + depth - 0.0004, hz0 - 0.003,
                    hz1 + 0.003, dark, bev=0.0)
    return [ob, back]


def build():
    panel_img = B.art('copier_panel', 'copier_panel.jpg')
    note_img = B.art('copier_note', 'copier_note.jpg')

    # ------------------------------------------------------------------ materials
    def kick(nb, pos):
        # black shoe scuffs low on the front (people kick the drawers shut)
        x, y, z = nb.xyz(pos)
        front = nb.remap(nb.xyz(nb.geom('Normal'))[1], -0.5, -0.85)
        sv = nb.new('ShaderNodeVectorMath', operation='MULTIPLY')
        nb._in(sv.inputs[0], pos)
        nb._in(sv.inputs[1], (9.0, 9.0, 55.0))
        st = nb.remap(nb.noise(sv.outputs[0], scale=2.0, detail=4.0, rough=0.6), 0.56, 0.68)
        blot = nb.remap(nb.noise(pos, scale=22.0, detail=4.0), 0.58, 0.68)
        h = nb.remap(z, 0.36, 0.08)
        return nb.mul(nb.mul(nb.mx(st, nb.mul(blot, 0.8)), h), front)

    def hands(nb, pos):
        # finger grime round the pockets, the door grip, the panel lip
        m = None
        for c, r, a in (((0.135, Y0 - 0.01, CASS[0][1] - 0.03), 0.10, 0.5), ((0.135, Y0 - 0.01, CASS[1][1] - 0.03), 0.10, 0.55),
                        ((0.135, Y0 - 0.01, CASS[2][1] - 0.03), 0.10, 0.6), ((0.37, Y0 - 0.01, DOOR[1] - 0.03), 0.09, 0.6),
                        ((0.30, PC[0] - 0.005, PC[1] - 0.008), 0.16, 0.45), ((X1 - 0.05, -0.02, ADF_Z), 0.12, 0.25)):
            k = LC.spot_mask(c, r, amount=a, scale=60.0)(nb, pos)
            m = k if m is None else nb.mx(m, k)
        return m

    def toner(nb, pos):
        # grey toner smears along the front door's edges and round its grip (clearing jams)
        x, y, z = nb.xyz(pos)
        front = nb.remap(nb.xyz(nb.geom('Normal'))[1], -0.5, -0.85)
        dz = nb.mn(nb.math('ABSOLUTE', nb.sub(z, DOOR[0])), nb.math('ABSOLUTE', nb.sub(z, DOOR[1])))
        dx = nb.mn(nb.math('ABSOLUTE', nb.sub(x, X0 + 0.010)), nb.math('ABSOLUTE', nb.sub(x, X1 - 0.010)))
        near = nb.remap(nb.mn(dz, dx), 0.035, 0.004)
        inside = nb.mul(nb.remap(z, DOOR[0] - 0.01, DOOR[0] + 0.005), nb.remap(z, DOOR[1] + 0.01, DOOR[1] - 0.005))
        sv = nb.new('ShaderNodeVectorMath', operation='MULTIPLY')
        nb._in(sv.inputs[0], pos)
        nb._in(sv.inputs[1], (4.0, 4.0, 14.0))
        n = nb.remap(nb.noise(sv.outputs[0], scale=6.0, detail=5.0, rough=0.7), 0.5, 0.68)
        return nb.mul(nb.mul(nb.mul(near, inside), n), nb.mul(front, 0.55))

    def vents(nb, pos):
        # louvred vents on the sides and the back (dark slots in the moulding)
        x, y, z = nb.xyz(pos)
        n = nb.xyz(nb.geom('Normal'))
        side = nb.math('GREATER_THAN', nb.math('ABSOLUTE', n[0]), 0.9)
        back = nb.math('GREATER_THAN', n[1], 0.9)
        slot = nb.remap(nb.math('ABSOLUTE', nb.sub(nb.math('FRACT', nb.mul(z, 1 / 0.011)), 0.5)), 0.22, 0.15)
        # right side: high up behind the bypass tray; left side: low; back: a big panel
        r = nb.mul(nb.mul(nb.math('GREATER_THAN', x, X1 - 0.01), side),
                   nb.mul(LC.box_mask((X1 - 0.02, 0.05, 0.78), (X1 + 0.02, 0.29, 0.85), 0.002)(nb, pos), 1.0))
        lft = nb.mul(nb.mul(nb.math('LESS_THAN', x, X0 + 0.01), side),
                     LC.box_mask((X0 - 0.02, -0.20, 0.10), (X0 + 0.02, 0.20, 0.30), 0.002)(nb, pos))
        bk = nb.mul(back, LC.box_mask((X0 + 0.08, Y1 - 0.02, 0.55), (X1 - 0.08, Y1 + 0.02, 0.80), 0.002)(nb, pos))
        return nb.mul(slot, nb.mx(nb.mx(r, lft), bk))

    def seams(nb, pos):
        # moulding split lines round the sides and back (pedestal / main unit / top cover)
        x, y, z = nb.xyz(pos)
        n = nb.xyz(nb.geom('Normal'))
        vert = nb.remap(nb.math('ABSOLUTE', n[2]), 0.3, 0.1)
        m = None
        for zz in (0.462, 0.856):
            k = nb.remap(nb.math('ABSOLUTE', nb.sub(z, zz)), 0.0016, 0.0006)
            m = k if m is None else nb.mx(m, k)
        return nb.mul(m, vert)

    def label(nb, pos):
        # blank rating plate on the back, a pale rectangle where a sticker was peeled off the side
        x, y, z = nb.xyz(pos)
        n = nb.xyz(nb.geom('Normal'))
        plate = nb.mul(nb.math('GREATER_THAN', n[1], 0.9),
                       LC.box_mask((0.30, Y1 - 0.01, 0.30), (0.42, Y1 + 0.01, 0.37), 0.001)(nb, pos))
        return plate

    def peeled(nb, pos):
        x, y, z = nb.xyz(pos)
        n = nb.xyz(nb.geom('Normal'))
        sk = nb.mul(nb.math('LESS_THAN', n[0], -0.9),
                    LC.box_mask((X0 - 0.01, 0.02, 0.62), (X0 + 0.01, 0.13, 0.70), 0.003, noise_scale=90.0,
                                noise_amt=0.5)(nb, pos))
        return nb.mul(sk, 0.6)

    def cassette_marks(nb, pos):
        # paper-level window (dark, an orange tab) and a size dial on each cassette front
        x, y, z = nb.xyz(pos)
        front = nb.remap(nb.xyz(nb.geom('Normal'))[1], -0.7, -0.9)
        m = None
        for (z0, z1) in CASS:
            zc = (z0 + z1) / 2 - 0.012
            win = LC.box_mask((X1 - 0.09, Y0 - 0.03, zc - 0.012), (X1 - 0.05, Y0 + 0.01, zc + 0.012), 0.0008)(nb, pos)
            dial = nb.remap(LC.dist2(nb, x, z, X0 + 0.06, zc), 0.016, 0.014)
            ring = nb.remap(nb.math('ABSOLUTE', nb.sub(LC.dist2(nb, x, z, X0 + 0.06, zc), 0.019)), 0.0012, 0.0005)
            k = nb.mx(nb.mx(win, nb.mul(dial, 0.6)), ring)
            m = k if m is None else nb.mx(m, k)
        return nb.mul(m, front)

    def level_tab(nb, pos):
        x, y, z = nb.xyz(pos)
        front = nb.remap(nb.xyz(nb.geom('Normal'))[1], -0.7, -0.9)
        m = None
        for i, (z0, z1) in enumerate(CASS):
            zc = (z0 + z1) / 2 - 0.012 - 0.006 + 0.004 * i
            k = LC.box_mask((X1 - 0.082, Y0 - 0.03, zc - 0.002), (X1 - 0.058, Y0 + 0.01, zc + 0.002), 0.0005)(nb, pos)
            m = k if m is None else nb.mx(m, k)
        return nb.mul(m, front)

    def tone(nb, pos):
        # each moulding yellowed differently (face attribute 'tone': -1 paler ... +1 yellower)
        t = B.attr_f(nb, 'tone')
        n = nb.remap(nb.noise(pos, scale=1.6, detail=2.0), 0.3, 0.7, 0.75, 1.15)
        return nb.mul(nb.remap(t, -1.0, 1.0, 0.0, 0.85), n)

    def pale(nb, pos):
        return nb.mul(nb.remap(B.attr_f(nb, 'tone'), 0.0, -1.0, 0.0, 0.7), 1.0)

    def top_yellow(nb, pos):
        # light-struck top faces yellowed most
        return nb.mul(nb.remap(nb.xyz(nb.geom('Normal'))[2], 0.5, 0.95), 0.35)

    coffee = LC.tide_mask((RING_C[0], RING_C[1], ADF_Z), 0.041, amount=1.0, fill=0.35,
                          rings=((1.0, 1.0), (0.93, 0.35)), squash=(1.0, 1.0, 6.0), seed=2.0)
    drip = LC.tide_mask((RING_C[0] - 0.055, RING_C[1] - 0.035, ADF_Z), 0.012, amount=0.7, fill=0.5,
                        rings=((1.0, 0.8),), squash=(1.0, 1.0, 6.0), seed=5.0)

    def coffee_top(nb, pos):
        up = nb.remap(nb.xyz(nb.geom('Normal'))[2], 0.8, 0.95)
        return nb.mul(nb.mx(coffee(nb, pos), drip(nb, pos)), up)

    body = L.material('copier_body', '#cdc5b1', rough=0.5)
    L.wear(body, mottle=0.10, mottle_scale=3.5, grime='#5b5446', cav_dist=0.025, cav_amt=0.55, floor_h=0.10,
           floor_amt=0.45, speckle=0.35, streak=0.0,
           extra=[(tone, '#c4b184'), (pale, '#d3d0c6'), (top_yellow, '#c9b88c'), (seams, '#4d483e'),
                  (vents, '#262421'), (label, '#b9b7b0'), (peeled, '#ddd8c8'), (cassette_marks, '#2b2a28'),
                  (level_tab, '#c4561e'), (toner, '#4a494b'), (hands, '#7f7564'), (kick, '#232220'),
                  (coffee_top, '#4d2f16'), B.dust(0.5, scale=10.0, col='#aaa392')])
    trim = B.plastic('copier_trim', '#5a5955', rough=0.5, grime='#2c2a27', mottle=0.10, mottle_scale=8.0,
                     cav_dist=0.02, cav_amt=0.55, floor_h=0.08, floor_amt=0.5, speckle=0.35, dust_amt=0.5)
    dark = L.material('copier_dark', '#171615', rough=0.8)
    lcd = L.material('copier_lcd', '#6f7a60', rough=0.18)
    L.wear(lcd, mottle=0.2, mottle_scale=90.0, grime='#3d4434', cav_dist=0.004, cav_amt=0.6,
           extra=[B.dust(0.3, scale=80.0, col='#8f9585')])
    start = B.plastic('copier_start', '#2e8a3d', rough=0.35, grime='#1d3a20', mottle=0.15, mottle_scale=60.0,
                      cav_dist=0.004, cav_amt=0.6, speckle=0.2, dust_amt=0.2,
                      extra=[(LC.spot_mask(tuple(sheet_frame(0.448, 0.047, 0.006).translation), 0.022,
                                           amount=0.35, scale=200.0), '#5f8a5c')])
    stop = B.plastic('copier_stop', '#cf6324', rough=0.38, grime='#5a2a10', mottle=0.15, mottle_scale=60.0,
                     cav_dist=0.004, cav_amt=0.5, speckle=0.2, dust_amt=0.2)
    paper = B.plastic('copier_paper', '#ebe9e2', rough=0.85, grime='#9b968a', mottle=0.06, mottle_scale=30.0,
                      cav_dist=0.01, cav_amt=0.4, speckle=0.15, dust_amt=0.35)
    tape = L.material('copier_tape', '#d6cb98', rough=0.3)
    L.wear(tape, mottle=0.25, mottle_scale=60.0, grime='#8c7d4c', cav_dist=0.004, cav_amt=0.3, speckle=0.4)
    rubber = L.material('copier_rubber', '#121212', rough=0.8)
    panel_m = LC.tex_material('copier_panel', panel_img, rough=0.42)
    keys_m = LC.tex_material('copier_keys', panel_img, rough=0.45)
    note_m = LC.tex_material('copier_note', note_img, rough=0.85)

    p = []

    def toned(ob, t):
        B.face_attr(ob, 'tone', t)
        return ob

    # ------------------------------------------------------------------ plinth, casters
    p.append(L.box_mm(X0 + 0.025, X1 - 0.025, Y0 + 0.025, Y1 - 0.02, 0.040, 0.080, trim, bev=0.003, seg=1))
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx = (X0 + 0.07) if sx < 0 else (X1 - 0.07)
            cy = (Y0 + 0.07) if sy < 0 else (Y1 - 0.07)
            p.append(L.cylinder(0.022, 0.018, (cx, cy, 0.022), rot=(0, 90, 0), mat=rubber, segs=10))
            p.append(L.box_mm(cx - 0.014, cx + 0.014, cy - 0.016, cy + 0.016, 0.030, 0.042, trim, bev=0.0))
    # ------------------------------------------------------------------ shells
    p.append(toned(L.box_mm(X0, X1, Y0, Y1, 0.078, Z_BODY, body, bev=0.006, seg=2), 0.0))
    p.append(toned(L.box_mm(X0, X1, Y0 + 0.070, Y1, Z_BODY - 0.01, Z_TOP, body, bev=0.006, seg=2), 0.4))
    # control panel block: sloped face toward the user, a rounded front lip
    prof = [(Y0 + 0.004, Z_BODY - 0.004), (Y0 + 0.082, Z_BODY - 0.004), (Y0 + 0.082, PD[1] + 0.014),
            (PD[0] + 0.004, PD[1] + 0.006), PD, PC, (PC[0] + 0.002, PC[1] - 0.018), (Y0 - 0.032, 0.868)]
    # prism_x wants (y, z) counter-clockwise seen from +x
    blk = L.prism_x(prof[::-1] if _area(prof) < 0 else prof, X0, X1, body, bev=0.003, seg=2)
    p.append(toned(blk, 0.8))
    # ------------------------------------------------------------------ cassettes, door
    for i, (z0, z1) in enumerate(CASS):
        xr = (0.055, 0.215)
        zr = (z1 - 0.042, z1 - 0.016)
        parts = pocket(X0 + 0.010, X1 - 0.010, z0, z1, Y0 - 0.012, 0.012, body, dark, xr=xr, zr=zr)
        toned(parts[0], (-0.6, -0.9, -0.3)[i])
        p += parts
    parts = pocket(X0 + 0.010, X1 - 0.010, DOOR[0], DOOR[1], Y0 - 0.008, 0.008, body, dark,
                   xr=(0.29, 0.45), zr=(DOOR[1] - 0.040, DOOR[1] - 0.016))
    toned(parts[0], 0.5)
    p += parts
    # ------------------------------------------------------------------ control panel parts
    sheet = L.box((0.50, 0.10, 0.0012), (0, 0, 0), panel_m, bev=0.0)
    B.corner_attr(sheet, 'pan_uv', lambda poly, co: (B.panel_uv(co.x + 0.25, co.y + 0.05) + (0.0,)
                                                     if poly.normal.z > 0.5 else (0.004, 0.30, 0.0)))
    p.append(B.put_frame(sheet, sheet_frame(0.25, 0.05, 0.0006)))
    for name, (kx, ky, kw, kh) in B.PANEL_KEYS.items():
        kb = L.box((kw, kh, 0.0045), (0, 0, 0), keys_m, bev=0.0012, seg=1)
        L.apply_mods(kb)
        u0, v0, u1, v1 = B.key_cell(name)

        def fn(poly, co, kw=kw, kh=kh, u0=u0, v0=v0, u1=u1, v1=v1):
            if poly.normal.z > 0.7:
                u = min(0.95, max(0.05, 0.5 + co.x / kw * 0.9))
                v = min(0.93, max(0.07, 0.5 + co.y / kh * 0.9))
            else:
                u, v = 0.03, 0.5
            return (u0 + (u1 - u0) * u, v0 + (v1 - v0) * v, 0.0)
        B.corner_attr(kb, 'pan_uv', fn)
        p.append(B.put_frame(kb, sheet_frame(kx + kw / 2, ky + kh / 2, 0.0012 + 0.00225)))
    x, y, w, h = B.LCD_RECT
    p.append(B.put_frame(L.box((w, h, 0.002), (0, 0, 0), lcd, bev=0.0005, seg=1), sheet_frame(x + w / 2, y + h / 2, 0.0012)))
    x, y, w, h = B.START_RECT
    sb = L.prism(L.rounded_rect(w, h, 0.008, 3), 0.007, start, z0=0.0, bev=0.0018, seg=1)
    p.append(B.put_frame(sb, sheet_frame(x + w / 2, y + h / 2, 0.0008)))
    x, y, w, h = B.STOP_RECT
    st = L.prism(L.rounded_rect(w, h, 0.004, 2), 0.0045, stop, z0=0.0, bev=0.0012, seg=1)
    p.append(B.put_frame(st, sheet_frame(x + w / 2, y + h / 2, 0.0008)))
    # ------------------------------------------------------------------ document feeder
    p.append(toned(L.box_mm(X0 + 0.003, X1 - 0.003, Y0 + 0.080, Y1 - 0.003, Z_TOP - 0.004, ADF_Z, body, bev=0.006,
                            seg=2), 0.7))
    # feed head on the left: rounded hood
    hx0, hx1 = X0 + 0.003, X0 + 0.185
    hood = [(hx1, ADF_Z - 0.004), (hx1, ADF_Z + 0.028), (hx1 - 0.012, ADF_Z + 0.050), (hx1 - 0.040, ADF_Z + 0.061),
            (hx0 + 0.030, ADF_Z + 0.062), (hx0 + 0.006, ADF_Z + 0.052), (hx0, ADF_Z + 0.036), (hx0, ADF_Z - 0.004)]
    p.append(L.prism_y(hood, Y0 + 0.088, Y1 - 0.010, trim, bev=0.003, seg=1))
    # release lever on the hood's front
    p.append(L.box_mm(hx0 + 0.05, hx0 + 0.11, Y0 + 0.078, Y0 + 0.090, ADF_Z + 0.022, ADF_Z + 0.036, trim, bev=0.002,
                      seg=1))
    # document tray: a plate sloping up to the right, two guides
    tx0, tx1 = hx1, X1 - 0.235
    tray = toned(L.box_mm(0.0, tx1 - tx0, Y0 + 0.125, Y1 - 0.045, -0.005, 0.0, body, bev=0.003, seg=1), -0.2)
    L.apply_mods(tray)
    ang = math.atan2(0.018, tx1 - tx0)
    B.put_frame(tray, B.frame_from((math.cos(ang), 0, math.sin(ang)), (0, 1, 0), (-math.sin(ang), 0, math.cos(ang)),
                                   (tx0, 0, ADF_Z + 0.004)))
    p.append(tray)
    for gy in (Y0 + 0.150, Y1 - 0.085):
        g = L.box_mm(0.02, 0.17, gy - 0.0022, gy + 0.0022, 0.0, 0.022, trim, bev=0.001, seg=1)
        L.apply_mods(g)
        B.put_frame(g, B.frame_from((math.cos(ang), 0, math.sin(ang)), (0, 1, 0), (-math.sin(ang), 0, math.cos(ang)),
                                    (tx0, 0, ADF_Z + 0.004)))
        p.append(g)
    # the note, taped down at its top corners
    nw, nh = 0.102, 0.076
    note = B.plate(nw, nh, note_m, name='note')
    B.corner_attr(note, 'pan_uv', lambda poly, co: (co.x / nw + 0.5, co.y / nh + 0.5, 0.0))
    L.place(note, (NOTE_C[0], NOTE_C[1], ADF_Z + 0.0006), (0, 0, 8))
    p.append(note)
    for sx in (-1, 1):
        tp = B.plate(0.040, 0.017, tape, name='tape')
        a = math.radians(8)
        cx = NOTE_C[0] + math.cos(a) * sx * nw * 0.45 - math.sin(a) * nh * 0.47
        cy = NOTE_C[1] + math.sin(a) * sx * nw * 0.45 + math.cos(a) * nh * 0.47
        L.place(tp, (cx, cy, ADF_Z + 0.0010), (0, 0, 8 - sx * 38))
        p.append(tp)
    # ------------------------------------------------------------------ copy tray (left side)
    ta = math.radians(11.0)
    M = B.frame_from((math.cos(ta), 0, -math.sin(ta)), (0, 1, 0), (math.sin(ta), 0, math.cos(ta)), (X0 + 0.004, 0, 0.598))
    tparts = [L.box_mm(-0.315, 0.0, -0.17, 0.17, -0.004, 0.0, trim, bev=0.002, seg=1),
              L.box_mm(-0.315, -0.303, -0.17, 0.17, -0.004, 0.042, trim, bev=0.002, seg=1)]
    for sy in (-1, 1):
        tparts.append(L.box_mm(-0.303, 0.0, sy * 0.17 - (0.006 if sy > 0 else 0.0), sy * 0.17 + (0.0 if sy > 0 else 0.006),
                               0.0, 0.010, trim, bev=0.0015, seg=1))
    for i, (dx, dy, rz) in enumerate(((-0.004, 0.006, 1.5), (-0.010, -0.012, -2.5))):
        sh = B.plate(0.297, 0.210, paper, name='copy')
        L.place(sh, (-0.154 + dx, dy, 0.0011 + i * 0.0013), (0, 0, rz))
        tparts.append(sh)
    for t_ in tparts:
        p.append(B.put_frame(t_, M))
    # exit slot above the tray, with a lip
    p.append(L.box_mm(X0 - 0.0015, X0 + 0.002, -0.160, 0.160, 0.616, 0.634, dark, bev=0.0))
    p.append(L.box_mm(X0 - 0.010, X0 + 0.002, -0.172, 0.172, 0.634, 0.642, trim, bev=0.002, seg=1))
    # ------------------------------------------------------------------ bypass tray (right side, folded)
    p.append(L.box_mm(X1 - 0.002, X1 + 0.024, -0.160, 0.180, 0.575, 0.752, trim, bev=0.005, seg=2))
    p.append(L.box_mm(X1 + 0.0225, X1 + 0.0255, -0.040, 0.060, 0.728, 0.742, dark, bev=0.0))
    p.append(L.box_mm(X1 - 0.002, X1 + 0.016, -0.150, 0.170, 0.562, 0.575, dark, bev=0.002, seg=1))
    # power switch on the right side, toward the front
    p.append(L.box_mm(X1 - 0.002, X1 + 0.010, Y0 + 0.045, Y0 + 0.075, 0.780, 0.812, dark, bev=0.002, seg=1))

    ob = L.join(p, 'copier')
    B.attr_to_uv(ob, 'pan_uv', ('copier_panel', 'copier_keys', 'copier_note'))
    # hidden faces: under the plinth and the shell bottom
    B.lowres_where(ob, lambda poly: poly.normal.z < -0.9 and poly.center.z < 0.09, 0.1)
    return {
        'objects': [ob],
        'keep_uv': ('copier_panel', 'copier_keys', 'copier_note'),
        'env': 'floor',
        'ao_dist': 0.12,
        'ao_size': 1024,
        'albedo_size': 1024,
        'albedo_samples': 12,
        'preview': {'views': [{'az': -32, 'el': 20},
                              {'az': -14, 'el': 38, 'zoom': 3.2, 'target': (0.28, -0.30, 0.93)},
                              {'az': 125, 'el': 24},
                              {'az': 20, 'el': 55, 'zoom': 2.6, 'target': (0.38, 0.05, 1.04)}]},
    }


def _area(poly):
    return 0.5 * sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
                     for i in range(len(poly)))
