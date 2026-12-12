"""
wall_poster_closing - the "CLOSING DOWN" poster of sign_closing as a loose A2 paper
sheet (0.42 x 0.594 m) stuck to a wall with masking tape over the four corners. The
paper is not flat: it still has its quarter-fold creases (the vertical one stands
out a few mm), it pillows away from the wall between the tapes and the bottom edge
curls out.

Origin: wall surface (y = 0), poster centre. The poster faces -Y (away from the wall).
Materials of note:
  poster  the paper, UV 0..1 across the sheet, own baseColor texture, no AO
"""
import math

import props_lib as L
from prop_sign_closing import poster_material

PW, PH = 0.42, 0.594


def build():
    poster = poster_material('poster', rough=0.78)
    tape = L.material('poster_tape', '#d8cca4', rough=0.6)
    L.wear(tape, mottle=0.3, mottle_scale=60.0, grime='#8f7a4d', cav_dist=0.004, cav_amt=0.3, speckle=0.2)

    sh = L.grid_plane(PW, PH, 14, 20, mat=poster)
    L.set_uv_planar(sh)
    corners = [(sx * PW / 2, sy * PH / 2) for sx in (-1, 1) for sy in (-1, 1)]

    def lift(v):
        x, y = v.x, v.y
        u, w = (x + PW / 2) / PW, (y + PH / 2) / PH
        d = 0.0025 * math.exp(-(x / 0.018) ** 2)                      # vertical fold stands out
        d += 0.0012 * math.exp(-(y / 0.02) ** 2)                      # horizontal fold
        d += 0.0035 * math.sin(math.pi * u) * math.sin(math.pi * w)   # pillowing between the tapes
        if w < 0.1:                                                   # bottom edge curls out
            d += 0.007 * ((0.1 - w) / 0.1) ** 2 * math.sin(math.pi * u) ** 0.6
        if u > 0.92:                                                  # right edge waves
            d += 0.003 * ((u - 0.92) / 0.08) ** 2 * (0.5 + 0.5 * math.sin(w * 11.0))
        hold = min(math.hypot(x - cx, y - cy) for (cx, cy) in corners)
        d *= 1.0 - math.exp(-(hold / 0.05) ** 2)                      # taped corners stay flat
        v.z = d
        return v
    L.deform(sh, lift)
    L.smooth(sh, None)
    L.place(sh, (0.0, -0.0008, 0.0), (90, 0, 0))
    p = [sh]
    # masking tape over the corners (onto the wall), each a little different
    for (cx, cy), a, ln in zip(corners, (-42, 48, 40, -50), (0.062, 0.070, 0.058, 0.066)):
        t = L.box((ln, 0.019, 0.0005), (0, 0, 0), tape, bev=0.0)
        L.place(t, (cx * 0.97, -0.0014, cy * 0.975), (90, a, 0))
        p.append(t)
    ob = L.join(p, 'wall_poster_closing')
    return {
        'objects': [ob],
        'keep_uv': ('poster',),
        'env': 'wall',
        'ao_dist': 0.02,
        'ao_size': 256,
        'albedo_size': 256,
        'preview': {'floor_z': -1.45, 'views': [{'az': -20, 'el': 5}, {'az': 60, 'el': -10, 'zoom': 1.0}]},
    }
