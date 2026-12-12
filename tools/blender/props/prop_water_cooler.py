"""
water_cooler - a late-80s office bottled-water cooler: a beige enamelled steel cabinet
(0.31 x 0.31, 0.88 high, on four levelling feet) with a brown plastic top deck and bottle
seat, cold and hot push taps (blue and red paddles) on the front, a drip tray with a slotted
grille below them (mineral crust, a rust ring), and an inverted 5-gallon (19 l) blue-tinted
polycarbonate bottle about a third full (the water sits in the neck and the shoulder,
up to 1.07 m). On the right-hand side a pull-down paper cup dispenser tube on two straps:
the bottom cup hangs out of its lip, the top of the stack shows at the open top. A mains
cord runs out of the back to the floor. Yellowed, scuffed, finger grime round the taps,
dust on the deck.

Origin: floor centre of the cabinet; front (the taps) faces -Y (glTF +Z).
Nodes:
  water_cooler   all of it
Materials of note:
  bottle         the bottle shell: flat light blue, alpha 0.35 (own UV panel, no AO)
  cooler_water   the water inside it: flat blue, alpha 0.7 (own UV panel, no AO)
"""
import math

import props_lib as L
import props_lib_a4 as A
import props_lib_cellar as LC
import props_lib_house as LH

HB = 0.155                      # cabinet half width / depth
Z_FEET, Z_TOP = 0.02, 0.88      # cabinet bottom / top
DECK = 0.915                    # top of the brown deck
NECK_Z = 0.835                  # the bottle's mouth (down in the seat)
WATER_Z = 1.07                  # water line in the inverted bottle (about a third of its 19 l)
TAP_Z = 0.80
TRAY = (0.655, 0.685, -0.272)   # bottom, top, front of the drip tray
TUBE = (HB + 0.052, 0.0, 0.46, 0.82, 0.043)   # cup tube: x, y, bottom, top, outer radius


def bottle_profile(inset=0.0):
    """outer (r, z) of the inverted bottle, neck at the bottom; ribs round the body"""
    pts = [(0.0, NECK_Z), (0.028, NECK_Z), (0.028, 0.885), (0.034, 0.889), (0.034, 0.896), (0.031, 0.90),
           (0.048, 0.918), (0.080, 0.94), (0.108, 0.962), (0.126, 0.985), (0.134, 1.01), (0.135, 1.03),
           (0.131, 1.04), (0.135, 1.05), (0.135, 1.11), (0.131, 1.12), (0.135, 1.13), (0.135, 1.19),
           (0.131, 1.20), (0.135, 1.21), (0.135, 1.262), (0.131, 1.282), (0.118, 1.296), (0.085, 1.302),
           (0.0, 1.298)]
    return [(max(0.0, r - inset) if r > 0 else 0.0, z) for (r, z) in pts]


def water_profile():
    """the water in the inverted bottle: the bottle's inside up to the water line"""
    out = []
    prof = bottle_profile(0.003)
    for (r, z), (r2, z2) in zip(prof, prof[1:]):
        if z > WATER_Z:
            break
        out.append((r, z + 0.003 if r == 0.0 else z))
        if z2 > WATER_Z and z <= WATER_Z:
            t = (WATER_Z - z) / max(1e-6, z2 - z)
            out.append((r + (r2 - r) * t, WATER_Z))
    out.append((0.0, WATER_Z))
    return out


def tap(x, mat):
    """push tap: round body out of the panel, spout down, paddle in front"""
    p = [L.cylinder(0.018, 0.05, (x, -HB - 0.025, TAP_Z), rot=(90, 0, 0), mat=mat, segs=12, bev=0.003, bseg=1),
         L.cylinder(0.024, 0.008, (x, -HB - 0.004, TAP_Z), rot=(90, 0, 0), mat=mat, segs=14, bev=0.002, bseg=1),
         L.cylinder(0.0065, 0.03, (x, -HB - 0.038, TAP_Z - 0.026), mat=mat, segs=8, r2=0.0055),
         L.oriented_box((0.03, 0.008, 0.042), (x, -HB - 0.055, TAP_Z + 0.006), (0, -0.35, 1.0), mat, bev=0.003,
                        seg=1)]
    return p


def build():
    body = L.material('cooler_body', '#d6cdb7', rough=0.5, metal=0.1)

    def vents(nb, pos):
        x, y, z = nb.xyz(pos)
        nx = nb.xyz(nb.geom('Normal'))[0]
        side = nb.remap(nb.math('ABSOLUTE', nx), 0.8, 0.95)
        slots = nb.remap(nb.math('FRACT', nb.mul(z, 1 / 0.018)), 0.55, 0.6)
        band = nb.mul(nb.remap(z, 0.06, 0.07), nb.remap(z, 0.25, 0.24))
        along = nb.mul(nb.remap(y, -0.11, -0.10), nb.remap(y, 0.11, 0.10))
        return nb.mul(nb.mul(nb.mul(side, slots), band), along)
    L.wear(body, mottle=0.25, mottle_scale=5.0, grime='#6b604c', cav_dist=0.02, cav_amt=0.6, floor_h=0.25,
           floor_amt=0.55, chip='#6e665a', chip_edge=0.003, chip_amt=1.0, chip_scale=45.0, chip_thresh=0.57,
           speckle=0.35, streak=0.3,
           extra=[(vents, '#1d1b18'),
                  (LC.spot_mask((0.0, -HB, TAP_Z), 0.11, amount=0.45), '#7d6f58'),
                  (LC.streak_mask(0.0, -HB, TAP_Z - 0.03, 0.12, 0.08, amount=0.4), '#a39a86'),
                  (LC.rust_spots_mask(scale=16.0, thresh=0.7, amount=0.6, zmax=0.2), '#7a4e2e')])
    top = A.plastic('cooler_top', '#6b5b4b', rough=0.5, grime='#2d251d', mottle=0.15, dust_amt=0.6,
                    extra=[(LC.tide_mask((0.05, -0.05, DECK), 0.05, amount=0.5), '#9b8f7c')])
    dark = A.plastic('cooler_dark', '#2c2a27', rough=0.55, grime='#151412', mottle=0.15, dust_amt=0.35,
                     extra=[(LC.dust_mask(0.6, scale=30.0, nz0=0.7, nz1=0.95), '#cfc8b6'),
                            (LC.stain_mask((0.0, -0.21, TRAY[1]), 0.04, amount=0.7), '#6b4a2e')])
    taps = L.material('cooler_taps', '#d9d6cc', rough=0.35)
    nb = L.NB(taps)
    pos = nb.geom('Position')
    x = nb.xyz(pos)[0]
    y = nb.xyz(pos)[1]
    paddle = nb.remap(y, -HB - 0.045, -HB - 0.05)
    col = nb.mix(nb.math('GREATER_THAN', x, 0.0), '#2d5f9e', '#b0302a')
    c = nb.mix(paddle, '#d9d6cc', col)
    L.wear(taps, base=c, mottle=0.2, mottle_scale=40.0, grime='#5f5545', cav_dist=0.006, cav_amt=0.7, speckle=0.3,
           extra=[(LC.spot_mask((0.0, -HB - 0.04, TAP_Z - 0.04), 0.03, amount=0.6), '#efeee6')])
    cups = A.plastic('cooler_cups', '#efebe0', rough=0.8, grime='#a59c88', mottle=0.1, dust_amt=0.2)
    glass = LH.glass('bottle', '#a9cbe0', alpha=0.35, rough=0.12)
    water = LH.glass('cooler_water', '#4d86b3', alpha=0.7, rough=0.05)
    p = []
    # ------------------------------------------------------------------ cabinet, deck, bottle seat, feet
    p.append(L.prism(L.rounded_rect(2 * HB, 2 * HB, 0.022, segs=3), Z_TOP - Z_FEET, body, z0=Z_FEET, bev=0.004,
                     seg=1))
    p.append(L.prism(L.rounded_rect(2 * HB + 0.006, 2 * HB + 0.006, 0.025, segs=3), DECK - Z_TOP + 0.004, top,
                     z0=Z_TOP - 0.004, bev=0.006, seg=1))
    seat = [(0.030, DECK - 0.01), (0.112, DECK - 0.01), (0.116, DECK + 0.012), (0.113, DECK + 0.034),
            (0.104, DECK + 0.04), (0.090, DECK + 0.03), (0.050, DECK + 0.008), (0.030, DECK + 0.002),
            (0.030, DECK - 0.01)]
    p.append(L.lathe(seat, segs=24, mat=top, sharp=40))
    for sx in (-1, 1):
        for sy in (-1, 1):
            p.append(L.cylinder(0.016, Z_FEET + 0.004, (sx * 0.125, sy * 0.125, (Z_FEET + 0.004) / 2 - 0.002),
                                mat=dark, segs=10, bev=0.002, bseg=1))
    # ------------------------------------------------------------------ taps, drip tray
    for xt in (-0.05, 0.05):
        p += tap(xt, taps)
    z0, z1, yf = TRAY
    p.append(L.box_mm(-0.105, 0.105, yf, -HB + 0.01, z0, z1, dark, bev=0.004, seg=1))
    for k in range(9):
        xb = -0.085 + k * 0.02125
        p.append(L.box_mm(xb - 0.0035, xb + 0.0035, yf + 0.012, -HB - 0.002, z1 - 0.006, z1 + 0.002, dark, bev=0.001,
                          seg=1))
    p.append(L.box_mm(-0.07, 0.07, -HB - 0.04, -HB + 0.005, z0 - 0.03, z0, dark, bev=0.003, seg=1))
    # ------------------------------------------------------------------ bottle and the water in it
    # each as a front and a back half-shell: the pipeline's flat-colour UV panels are made per
    # connected group from its average normal, which a closed shell does not have
    for prof, mat in ((bottle_profile(), glass), (water_profile(), water)):
        for a0 in (math.pi, 0.0):
            p.append(L.lathe(prof, segs=14, mat=mat, sharp=60, arc=(a0, a0 + math.pi)))
    # ------------------------------------------------------------------ cup dispenser on the right side
    tx, ty, tz0, tz1, tr = TUBE
    ri = tr - 0.003
    tube = [(ri, tz1), (ri, tz0 + 0.008), (0.033, tz0 + 0.004), (0.033, tz0), (tr, tz0), (tr, tz1), (ri, tz1)]
    p.append(L.lathe(tube, segs=18, mat=top, loc=(tx, ty, 0.0), sharp=40))
    for zs in (0.54, 0.75):
        p.append(L.box_mm(HB - 0.002, tx - tr + 0.004, -0.018, 0.018, zs, zs + 0.03, top, bev=0.002, seg=1))
        p.append(L.torus(tr + 0.002, 0.003, segs=18, sides=5, mat=top, loc=(tx, ty, zs + 0.015)))
    cup = [(0.0, 0.0), (0.025, 0.0), (0.0255, 0.003), (0.0345, 0.066), (0.0372, 0.069), (0.0372, 0.071),
           (0.0345, 0.0705), (0.0335, 0.068), (0.0245, 0.006), (0.0, 0.006)]
    p.append(L.lathe(cup, segs=16, mat=cups, loc=(tx, ty, tz0 - 0.064), sharp=40))    # the bottom cup, hanging out
    p.append(L.lathe(cup, segs=16, mat=cups, loc=(tx, ty, tz1 - 0.06), sharp=40))     # the top of the stack
    # ------------------------------------------------------------------ mains cord out of the back
    cord = [(0.07, HB - 0.01, 0.16), (0.07, HB + 0.03, 0.15), (0.09, HB + 0.07, 0.08), (0.11, HB + 0.09, 0.006),
            (0.22, HB + 0.11, 0.004), (0.33, HB + 0.06, 0.004)]
    p.append(L.sweep(cord, 0.0035, sides=6, mat=dark, fillet=0.03, fillet_segs=3, sharp=70))
    p.append(L.cylinder(0.008, 0.02, (0.07, HB - 0.002, 0.16), rot=(90, 0, 0), mat=dark, segs=8))
    ob = L.join(p, 'water_cooler')
    return {
        'objects': [ob],
        'special': ('bottle', 'cooler_water'),
        'env': 'boxes',
        'env_boxes': [(-1.5, 1.5, -1.5, 1.5, -0.05, 0.0, 'floor'), (-1.5, 1.5, 0.30, 0.35, 0.0, 2.2, 'wall')],
        'ao_dist': 0.2,
        'ao_size': 1024,
        'albedo_size': 1024,
        'preview': {'views': [{'az': -30, 'el': 12},
                              {'az': -20, 'el': 10, 'zoom': 2.6, 'target': (0.0, -0.18, 0.74)},
                              {'az': 60, 'el': 15, 'zoom': 2.2, 'target': (0.18, 0.0, 0.62)},
                              {'az': -35, 'el': 35, 'zoom': 2.4, 'target': (0.0, 0.0, 1.06)}]},
    }
