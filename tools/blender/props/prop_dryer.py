"""
dryer - the matching late-1970s electric clothes dryer, 0.69 x 0.69 x 1.07 m: same white
enamel cabinet and back console as washer (timer dial, temperature knob, push-to-start
button), a round front door 0.43 m across (chrome ring, white enamel dish, smoked
window, chrome pull bar on the right), lint-screen slot in the top at the front, exhaust
collar low on the back. Worn like the washer: chips, rust along the bottom, scuffed kick,
grey lint dust caught round the door and on the top.

Origin: floor, centre of the footprint. Front faces -Y (glTF +Z).
Door centre 0.50 m above the floor.
"""
import props_lib as L
import props_lib_cellar as LC

TOP = LC.TOP_Z
FRONT = -LC.APP_D / 2 + 0.008          # cabinet front face (body)
DZ = 0.50                              # door centre height
DR = 0.215                             # door ring radius


def build():
    m = LC.laundry_materials('dryer')
    smoke = L.material('dryer_window', '#15161a', rough=0.06)
    dials = [(0.205, 0.034), (-0.16, 0.022)]
    p = LC.laundry_cabinet(m)
    cp, info = LC.laundry_console(m, dials, buttons=(-0.045,))
    p += cp

    def lint(nb, pos):
        # grey lint fuzz caught round the door ring
        x, y, z = nb.xyz(pos)
        d = LC.dist2(nb, x, z, 0.0, DZ)
        ring = nb.remap(nb.math('ABSOLUTE', nb.sub(d, DR + 0.012)), 0.02, 0.004)
        ring = nb.mul(ring, nb.remap(y, FRONT + 0.03, FRONT + 0.01))       # front face only
        return nb.mul(ring, nb.remap(nb.noise(pos, scale=60.0, detail=3.0), 0.4, 0.7, 0.2, 0.8))

    LC.laundry_wear(m, extra=[(LC.streak_mask(-0.30, FRONT - 0.002, 0.42, 0.22, 0.007, amount=0.85), '#6b3a1c'),
                              (lint, '#8d8a84')], seed=3.0)
    nb = L.NB(m['panel'])
    pr = LC.console_print(info)(nb, nb.geom('Position'))
    L.set_base_color(m['panel'], nb.mix(pr, L.bsdf(m['panel']).inputs['Base Color'].links[0].from_socket,
                                        '#d6cdb6'))
    L.wear(smoke, mottle=0.2, mottle_scale=20.0, grime='#3a3a38', cav_amt=0.3,
           extra=[(LC.dust_mask(0.5, scale=30.0, nz0=-0.2, nz1=0.4), '#5d5c58')])

    # ------------------------------------------------------------- round door: chrome ring, enamel dish, smoked window
    yd = FRONT - 0.002
    ring = L.torus(DR, 0.0085, segs=36, sides=6, mat=m['chrome'])
    L.place(ring, (0.0, yd - 0.004, DZ), (90, 0, 0))
    p.append(ring)
    dish = [(DR - 0.004, 0.0), (DR - 0.012, 0.016), (0.165, 0.030), (0.135, 0.034)]
    d1 = L.lathe(dish, segs=36, mat=m['enamel'], sharp=60, name='door_dish')
    L.place(d1, (0.0, yd, DZ), (90, 0, 0))
    p.append(d1)
    win = [(0.135, 0.034), (0.10, 0.037), (0.05, 0.0395), (0.0, 0.040)]
    d2 = L.lathe(win, segs=36, mat=smoke, sharp=80, name='door_window')
    L.place(d2, (0.0, yd, DZ), (90, 0, 0))
    p.append(d2)
    # pull bar on the right edge of the door
    for z in (DZ - 0.05, DZ + 0.05):
        p.append(L.box_mm(0.188, 0.200, yd - 0.05, yd - 0.015, z - 0.008, z + 0.008, m['chrome'], bev=0.003, seg=1))
    p.append(L.box_mm(0.180, 0.198, yd - 0.062, yd - 0.046, DZ - 0.075, DZ + 0.075, m['chrome'], bev=0.005, seg=2))
    # ------------------------------------------------------------- lint screen slot in the top
    p.append(L.box_mm(-0.16, 0.16, -0.300, -0.262, TOP - 0.004, TOP + 0.0012, m['dark'], bev=0.0))
    p.append(L.box_mm(-0.035, 0.035, -0.292, -0.270, TOP, TOP + 0.010, m['knob'], bev=0.003, seg=1))
    # exhaust collar on the back
    yb = -LC.APP_D / 2 + LC.CAB_D
    p.append(L.cylinder(0.052, 0.03, (0.18, yb + 0.012, 0.16), rot=(90, 0, 0), mat=m['chrome'], segs=16, caps=False))
    p.append(L.cylinder(0.050, 0.004, (0.18, yb + 0.003, 0.16), rot=(90, 0, 0), mat=m['dark'], segs=16))
    p.append(L.box_mm(-0.065, 0.065, FRONT - 0.0032, FRONT - 0.001, 0.82, 0.842, m['chrome'], bev=0.001, seg=1))
    ob = L.join(p, 'dryer')
    return {
        'objects': [ob],
        'env': 'floor',
        'ao_dist': 0.25,
        'ao_size': 512,
        'albedo_size': 1024,
        'albedo_samples': 12,
        'preview': {'views': [{'az': -30, 'el': 18},
                              {'az': -15, 'el': 28, 'zoom': 2.6, 'target': (0.0, 0.25, 1.0)},
                              {'az': 140, 'el': 25}]},
    }
