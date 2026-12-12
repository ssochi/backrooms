"""
wall_clock - a 30 cm office wall clock: black plastic rim, white face with
hour bars and minute ticks, black hour/minute hands and a red second hand.
The hands are separate nodes pivoting at the centre (rotate about the
clock's forward axis to set the time).

Origin: wall surface, clock centre. The face looks -Y (away from the wall).
Nodes: wall_clock, hand_hour, hand_minute, hand_second (origins at the centre).
"""
import math

import props_lib as L

R = 0.155


def build():
    rim = L.material('clock_rim', '#181818', rough=0.35)
    face = L.material('clock_face', '#efede6', rough=0.5)
    ink = L.material('clock_ink', '#151515', rough=0.5)
    red = L.material('clock_red', '#a51b14', rough=0.4)
    L.wear(face, mottle=0.08, mottle_scale=4.0, grime='#8f8570', cav_dist=0.01, cav_amt=0.4, speckle=0.2, chip=None)
    p = []
    prof = [(0.0, 0.0), (R + 0.004, 0.0), (R + 0.006, 0.012), (R + 0.004, 0.044), (R - 0.006, 0.046),
            (R - 0.012, 0.036), (R - 0.012, 0.030), (0.0, 0.030)]
    body = L.lathe([(r, z) for r, z in prof], segs=48, mat=rim, sharp=40)
    L.place(body, (0, 0, 0), (90, 0, 0))   # lathe Z -> -Y (front)
    p.append(body)
    disc = L.cylinder(R - 0.012, 0.002, (0, -0.031, 0), rot=(90, 0, 0), mat=face, segs=48)
    p.append(disc)
    for i in range(60):
        a = 2 * math.pi * i / 60
        big = i % 5 == 0
        r0, r1 = (R - 0.032, R - 0.016) if big else (R - 0.022, R - 0.016)
        w = 0.0045 if big else 0.0014
        cx, cz = math.sin(a) * (r0 + r1) / 2, math.cos(a) * (r0 + r1) / 2
        tick = L.box((w, 0.0006, r1 - r0), (cx, -0.0325, cz), ink, bev=0.0, rot=(0, math.degrees(a), 0))
        p.append(tick)
    ob = L.join(p, 'wall_clock')
    hands = []
    for name, ln, w, mat, y in (('hand_hour', 0.075, 0.008, ink, -0.034), ('hand_minute', 0.115, 0.006, ink, -0.036),
                                ('hand_second', 0.125, 0.0018, red, -0.038)):
        hp = [L.box_mm(-w / 2, w / 2, y - 0.0008, y + 0.0008, -0.02, ln, mat, bev=0.0, seg=1),
              L.cylinder(0.006 if name != 'hand_second' else 0.004, 0.002, (0, y, 0), rot=(90, 0, 0), mat=mat, segs=12)]
        hands.append(L.join(hp, name, origin=(0, 0, 0)))
    return {
        'objects': [ob] + hands,
        'env': 'wall',
        'ao_dist': 0.04,
        'ao_size': 256,
        'albedo_size': 512,
        'preview': {'views': [{'az': -15, 'el': 5}]},
    }
