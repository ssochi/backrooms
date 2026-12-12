"""
light_switch - US single-pole toggle switch under an ivory thermoplastic cover plate
(standard plate 70 x 115 mm, face 6 mm proud of the wall, rolled edge), two slotted
ivory-painted screws, the switch face behind the 10 x 24 mm opening, and the bat
handle sticking out 14 mm.

Origin: wall surface (y = 0), plate centre. Front faces -Y (glTF +Z).
Nodes:
  light_switch   plate, screws, switch face
  switch_toggle  the bat handle; node origin = its pivot, 2.5 mm in front of the wall on
                 the plate's horizontal centre line (glTF (0, 0, 0.0025)). Modelled DOWN =
                 OFF (25 deg below the plate normal). Rotating it about its local X axis by
                 -50 deg (three.js: rotation.x = -0.873 rad) flips it UP = ON.
Typical centre height 1.2 m (US: 48 in) beside a door.
"""
import math

from mathutils import Vector

import props_lib as L
import props_lib_cellar as LC

W, H = 0.0700, 0.1145       # plate
T = 0.0060                  # plate face proud of the wall
OW, OH = 0.0098, 0.0240     # toggle opening
PIVOT = (0.0, -0.0025, 0.0)
ANG = 25.0                  # handle angle below the plate normal (OFF)
LEN = 0.0190                # pivot -> tip


def build():
    plate = L.material('switch_plate', '#e7dfca', rough=0.3)
    body = L.material('switch_body', '#c9bea2', rough=0.5)
    slot = L.material('switch_slot', '#2a2622', rough=0.7)
    L.wear(plate, mottle=0.10, mottle_scale=60.0, grime='#8b7f68', cav_dist=0.006, cav_amt=0.55, speckle=0.25,
           extra=[(LC.spot_mask((0.0, -0.012, -0.004), 0.022, amount=0.35, scale=300.0), '#7d7260'),
                  (LC.dust_mask(0.35, scale=200.0, nz0=0.4, nz1=0.9), '#a39b88')])
    L.wear(body, mottle=0.1, mottle_scale=80.0, grime='#6c624f', cav_dist=0.004, cav_amt=0.6)

    p = []
    # plate: rounded outline with the toggle opening, rolled outer edge
    pl = L.ring_prism(L.rounded_rect(W, H, 0.0045, 3), L.rounded_rect(OW, OH, 0.0013, 3), 0.0, T, plate,
                      bev=0.0026, seg=3)
    L.place(pl, (0, 0, 0), (90, 0, 0))
    p.append(pl)
    # switch face behind the opening (the strap and the body of the device)
    p.append(L.box_mm(-0.0085, 0.0085, -0.0044, -0.0004, -0.0175, 0.0175, body, bev=0.0006, seg=1))
    # slotted oval-head screws (painted to match), 60.3 mm apart
    for zc in (0.03015, -0.03015):
        prof = [(0.0, T), (0.0036, T), (0.0031, T + 0.0007), (0.0018, T + 0.0014), (0.0, T + 0.0016)]
        sc = L.lathe(prof, segs=12, mat=plate, sharp=60, name='screw')
        L.place(sc, (0, 0, zc), (90, 0, 0))
        p.append(sc)
        p.append(L.box((0.0060, 0.0007, 0.0007), (0.0, -(T + 0.0013), zc), slot, bev=0.0))
    sw = L.join(p, 'light_switch')

    # ------------------------------------------------------------- the bat handle (own node, OFF = down)
    loops = []
    for (t, w, th) in ((0.0, 0.0074, 0.0062), (0.55, 0.0068, 0.0054), (0.84, 0.0063, 0.0049),
                       (0.95, 0.0055, 0.0042), (1.0, 0.0038, 0.0029)):
        pts = L.rounded_rect(w, th, min(w, th) * 0.42, 2)
        loops.append([(x, y, t * LEN) for (x, y) in pts])
    lv = L.loft(loops, plate, name='toggle', sharp=50)
    d = Vector((0.0, -math.cos(math.radians(ANG)), -math.sin(math.radians(ANG))))
    L.orient(lv, PIVOT, d)
    tog = L.join([lv], 'switch_toggle', origin=PIVOT)
    return {
        'objects': [sw, tog],
        'env': 'wall',
        'ao_dist': 0.012,
        'ao_size': 256,
        'albedo_size': 256,
        'albedo_samples': 32,
        'preview': {'floor_z': -1.2,
                    'views': [{'az': -25, 'el': 12},
                              {'az': 70, 'el': 6},
                              {'az': 70, 'el': 6, 'pose': {'switch_toggle': ('X', -50)}}]},
    }
