"""
recorder - a mid-1980s portable cassette tape recorder (0.24 x 0.14 x 0.06 m) lying flat:
black plastic case in two halves (parting line round the sides), five piano keys on the
front-top edge (REC red; PLAY, REW, FF, STOP/EJ silver) with their legends printed behind
them, a top-loading cassette door with a silver frame, a round silver speaker grille on
the right, tape counter, red record LED and microphone hole at the front right, a fold-down
carrying handle lying on the top along the back, volume thumbwheel on the right side, jacks
on the left side, rubber feet. Dusty on top, scuffed edges, grubby round the keys.

The cassette under the door window is a C60 whose label is handwritten in blue ballpoint
"M. — 3" (drawn by cellar_art.py with Pillow).

Origin: bottom centre (on the shelf / floor it lies on). Front (keys) faces -Y (glTF +Z).
Materials of note:
  recorder_print  cassette face + key legend strip: own texture (1024 x 768) on builder-set
                  UVs (cassette: V 0.154..1, legends: V 0..0.150), no AO. The game can swap
                  the texture to change the cassette label.
"""
import props_lib as L
import props_lib_cellar as LC

W, D = 0.240, 0.140
ZS = 0.050                  # parting line (lower / upper case)
ZT = 0.058                  # top surface
DCX, DCY = -0.060, 0.006    # cassette door centre
WIN = (0.092, 0.046)        # door window
WCY = DCY + 0.004
CASS = (0.1004, 0.0638)
CASS_Y = WCY + WIN[1] / 2 + 0.005 - CASS[1] / 2      # the window shows the cassette from 5 mm below its top edge
KX0, KW, KG = -0.112, 0.0175, 0.0025                 # key row start, key width, gap
GRILLE = (0.062, 0.004, 0.046)
V_SPLIT = 651.0 / 768.0     # cassette rows / image height


def grille_holes(nb, pos):
    """hex grid of 1.6 mm holes, 2.8 mm pitch (perforated speaker grille)"""
    x, y, z = nb.xyz(pos)
    pch = 0.0028
    ph = pch * 0.866
    row = nb.math('FLOOR', nb.math('DIVIDE', y, ph))
    off = nb.mul(nb.math('FLOORED_MODULO', row, 2.0), 0.5 * pch)
    fx = nb.sub(nb.math('FRACT', nb.math('DIVIDE', nb.add(x, off), pch)), 0.5)
    fy = nb.sub(nb.math('FRACT', nb.math('DIVIDE', y, ph)), 0.5)
    d = nb.math('SQRT', nb.add(nb.mul(nb.mul(fx, pch), nb.mul(fx, pch)), nb.mul(nb.mul(fy, ph), nb.mul(fy, ph))))
    return nb.remap(d, 0.00085, 0.00065)


def build():
    body = L.material('recorder_body', '#1e1e1d', rough=0.42)
    trim = L.material('recorder_trim', '#8e8e8a', rough=0.32, metal=0.6)
    grille = L.material('recorder_grille', '#9c9c97', rough=0.4, metal=0.5)
    key = L.material('recorder_key', '#7e7e79', rough=0.33, metal=0.5)
    rec = L.material('recorder_rec', '#a8241c', rough=0.35)
    dark = L.material('recorder_dark', '#0f0f0f', rough=0.7)
    img = LC.art('cassette', 'recorder_print.jpg')
    prt = LC.tex_material('recorder_print', img, rough=0.45)

    L.wear(body, mottle=0.10, mottle_scale=30.0, grime='#3a3833', cav_dist=0.008, cav_amt=0.5, chip='#4a4945',
           chip_edge=0.002, chip_amt=0.6, chip_scale=90.0, chip_thresh=0.6, speckle=0.12,
           extra=[(LC.spot_mask((-0.06, -0.062, 0.06), 0.05, amount=0.35, scale=200.0), '#34322d'),
                  (LC.dust_mask(0.32, scale=35.0, nz0=0.6, nz1=0.95), '#6a675f')])
    L.wear(trim, mottle=0.25, mottle_scale=90.0, grime='#3f3c35', cav_dist=0.004, cav_amt=0.6, speckle=0.3,
           extra=[(LC.dust_mask(0.4, scale=60.0), '#8a877d')])
    L.wear(grille, mottle=0.2, mottle_scale=60.0, grime='#3c3a34', cav_dist=0.004, cav_amt=0.4, speckle=0.3,
           extra=[(grille_holes, '#121212'), (LC.dust_mask(0.35, scale=50.0), '#8a877d')])
    L.wear(key, mottle=0.2, mottle_scale=90.0, grime='#3a3832', cav_dist=0.004, cav_amt=0.6, chip='#c9c8c2',
           chip_edge=0.0015, chip_amt=0.5, chip_thresh=0.55, speckle=0.2)
    L.wear(rec, mottle=0.15, mottle_scale=90.0, grime='#3a1a14', cav_dist=0.004, cav_amt=0.5, speckle=0.2)

    p = []
    outline = L.rounded_rect(W, D, 0.010, 3)
    # ------------------------------------------------------------- case: lower half + upper half (window hole)
    p.append(L.prism(outline, ZS - 0.003, body, bev=0.004, seg=2, z0=0.003, name='lower'))
    win = L.rounded_rect(WIN[0], WIN[1], 0.004, 3, DCX, WCY)
    p.append(L.ring_prism(outline, win, ZS, ZT, body, bev=0.003, seg=2, name='upper'))
    # cassette lying in the well under the window (label up, tape edge toward the keys)
    cs = L.grid_plane(CASS[0], CASS[1], 1, 1, mat=prt)
    LC.set_uv_rect(cs, 0.0, 1.0 - V_SPLIT + 0.002, 1.0, 1.0)
    L.place(cs, (DCX, CASS_Y, ZS + 0.0006))
    p.append(cs)
    # door (body colour, 1 mm proud) with a thin silver bezel round the window
    door = L.rounded_rect(0.112, 0.074, 0.004, 3, DCX, DCY)
    p.append(L.ring_prism(door, L.rounded_rect(WIN[0], WIN[1], 0.004, 3, DCX, WCY), ZT - 0.0002, ZT + 0.0010, body,
                          bev=0.0006, seg=1, name='door'))
    p.append(L.ring_prism(L.rounded_rect(WIN[0] + 0.005, WIN[1] + 0.005, 0.005, 3, DCX, WCY),
                          L.rounded_rect(WIN[0], WIN[1], 0.004, 3, DCX, WCY), ZT + 0.0008, ZT + 0.0016, trim,
                          bev=0.0, name='bezel'))
    # ------------------------------------------------------------- piano keys over the front-top edge
    kx1 = KX0 + 5 * KW + 4 * KG
    p.append(L.box_mm(KX0 - 0.0015, kx1 + 0.0015, -0.0706, -0.0488, 0.0445, ZT + 0.0005, dark, bev=0.0))
    for i in range(5):
        x0 = KX0 + i * (KW + KG)
        k = L.box_mm(x0, x0 + KW, -0.0713, -0.0500, 0.0460, ZT + 0.0025, rec if i == 0 else key, bev=0.0013, seg=1)
        p.append(k)
    # legends printed behind the keys
    lg = L.grid_plane(kx1 - KX0, (kx1 - KX0) / 8.75, 1, 1, mat=prt)
    LC.set_uv_rect(lg, 0.0, 0.0, 1.0, 1.0 - V_SPLIT - 0.002)
    L.place(lg, ((KX0 + kx1) / 2, -0.0496 + (kx1 - KX0) / 17.5, ZT + 0.0002))
    p.append(lg)
    # ------------------------------------------------------------- speaker grille + trim ring
    gx, gy, gr = GRILLE
    p.append(L.cylinder(gr, 0.0012, (gx, gy, ZT + 0.0004), mat=grille, segs=36))
    p.append(L.torus(gr + 0.0012, 0.0015, segs=28, sides=4, mat=trim, loc=(gx, gy, ZT + 0.0006)))
    # ------------------------------------------------------------- tape counter, reset button, LED, mic
    p.append(L.box_mm(0.006, 0.034, -0.0655, -0.0535, ZT - 0.0004, ZT + 0.0008, dark, bev=0.0006, seg=1))
    for j in range(3):
        x = 0.0105 + j * 0.0065
        p.append(L.box_mm(x - 0.0024, x + 0.0024, -0.0628, -0.0562, ZT + 0.0004, ZT + 0.0010, key, bev=0.0))
    p.append(L.box_mm(0.038, 0.045, -0.0630, -0.0560, ZT - 0.0004, ZT + 0.0028, key, bev=0.0012, seg=1))
    p.append(L.cylinder(0.0019, 0.0024, (0.060, -0.0595, ZT + 0.0004), mat=rec, segs=8, bev=0.0006))
    p.append(L.cylinder(0.0055, 0.0008, (0.096, -0.0590, ZT + 0.0002), mat=dark, segs=12))
    # ------------------------------------------------------------- fold-down carrying handle on the top, at the back
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.1045, s * 0.1165))
        p.append(L.box_mm(x0, x1, 0.050, 0.066, ZT - 0.002, ZT + 0.0065, body, bev=0.0025, seg=2))
    hp = [(-0.106, 0.057, ZT + 0.0040), (-0.100, 0.0615, ZT + 0.0040), (0.100, 0.0615, ZT + 0.0040),
          (0.106, 0.057, ZT + 0.0040)]
    p.append(L.sweep(hp, 0.0052, sides=8, mat=body, fillet=0.006, fillet_segs=3, scale_xy=(1.0, 0.62),
                     up=(0, 0, 1), name='handle'))
    # ------------------------------------------------------------- volume thumbwheel (right side), jacks (left side)
    p.append(L.cylinder(0.0115, 0.0055, (W / 2 - 0.0085, -0.030, 0.030), mat=dark, segs=16))
    for (y, r) in ((-0.035, 0.0024), (-0.018, 0.0024), (0.010, 0.0030)):
        p.append(L.cylinder(r, 0.0012, (-W / 2 - 0.0002, y, 0.027), rot=(0, 90, 0), mat=dark, segs=10))
    # rubber feet
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.append(L.cylinder(0.0062, 0.0032, (sx * 0.098, sy * 0.052, 0.0016), mat=dark, segs=10))
    ob = L.join(p, 'recorder')
    return {
        'objects': [ob],
        'keep_uv': ('recorder_print',),
        'env': 'floor',
        'ao_dist': 0.03,
        'ao_size': 512,
        'albedo_size': 1024,
        'albedo_samples': 16,
        'preview': {'views': [{'az': -25, 'el': 32},
                              {'az': -8, 'el': 58, 'zoom': 2.4, 'target': (-0.06, 0.0, 0.055)},
                              {'az': 150, 'el': 22}]},
    }
