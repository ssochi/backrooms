"""
paint_can - a 1-gallon steel paint can (0.168 dia x 0.19 m), lid on: rolled top and
bottom chimes, the lid's groove and plug ring (crusted with dried paint), a wire bail
with a black plastic grip lying against the side, steel ears. A paper wrap label (drawn
by cellar_art.py: LATEX / FLAT WALL PAINT / AVOCADO, 70s stripes, directions on the
back), dried avocado-green runs down one side over the label, rust on the bottom chime
and in the groove, dust on the lid, floor grime.

Origin: floor, centre. Front (label front) faces -Y (glTF +Z); the paint runs are on the
front-right, the handle lies against the front.
"""
import math

import props_lib as L
import props_lib_cellar as LC

R = 0.083                 # body radius
H = 0.190
LZ0, LZ1 = 0.030, 0.160   # label band
PAINT = '#62703a'


def build():
    tin = L.material('can_tin', '#b9b7ae', rough=0.38, metal=0.75)
    paper = L.material('can_label', '#ece7d8', rough=0.6)
    wire = L.material('can_wire', '#9a9a94', rough=0.35, metal=0.9)
    grip = L.material('can_grip', '#1b1b1b', rough=0.5)
    img = LC.art('paint', 'paint_can_label.jpg')

    # label: cylindrical projection, u = 0.5 at the front (-Y), v over the band
    nb = L.NB(paper)
    pos = nb.geom('Position')
    x, y, z = nb.xyz(pos)
    ang = nb.math('ARCTAN2', x, nb.mul(y, -1.0))
    u = nb.add(0.5, nb.mul(ang, 1.0 / (2 * math.pi)))
    v = nb.mul(nb.sub(z, LZ0), 1.0 / (LZ1 - LZ0))
    lab = LC.sample(nb, img, u, v, extension='EXTEND')
    # decades in a damp cellar: the paper has gone cream / tan, more so toward the bottom
    age = nb.remap(nb.noise(pos, scale=9.0, detail=3.0), 0.3, 0.7, 0.55, 0.85)
    age = nb.mx(age, nb.remap(z, LZ0 + 0.04, LZ0, 0.55, 1.0))
    lab = nb.mix(age, lab, nb.mix(1.0, lab, '#d9c79d', blend='MULTIPLY'))

    a_run = math.radians(38.0)                      # runs at 38 deg from the front toward +X
    x0, y0 = R * math.sin(a_run), -R * math.cos(a_run)
    runs = LC.drip_mask(x0, y0, H - 0.002, [(0.0, 0.085, 0.0042), (0.011, 0.052, 0.0032), (-0.012, 0.115, 0.0036),
                                             (0.024, 0.030, 0.0028), (-0.026, 0.020, 0.0030)])

    def rim_paint(nb, pos):
        x, y, z = nb.xyz(pos)
        top = nb.remap(z, H - 0.008, H - 0.002)
        return nb.mul(top, nb.remap(nb.noise(pos, scale=45.0, detail=3.0), 0.40, 0.55))

    def lid_paint(nb, pos):
        # dried paint in the lid groove and smeared on the lid where it was hammered down
        x, y, z = nb.xyz(pos)
        r = nb.math('SQRT', nb.add(nb.mul(x, x), nb.mul(y, y)))
        groove = nb.mul(nb.remap(nb.math('ABSOLUTE', nb.sub(r, 0.0765)), 0.006, 0.002), nb.math('GREATER_THAN', z, H - 0.01))
        smear = nb.mul(nb.remap(nb.noise(pos, scale=30.0, detail=3.0), 0.55, 0.62), nb.math('GREATER_THAN', z, H - 0.006))
        return nb.mx(groove, smear)

    def rust_chime(nb, pos):
        z = nb.xyz(pos)[2]
        low = nb.mx(nb.remap(z, 0.016, 0.004), nb.mul(nb.remap(z, H - 0.012, H - 0.003), 0.6))
        return nb.mul(low, nb.remap(nb.noise(pos, scale=60.0, detail=4.0, rough=0.7), 0.45, 0.62))

    L.wear(paper, base=lab, mottle=0.18, mottle_scale=20.0, grime='#5e5240', cav_dist=0.01, cav_amt=0.4,
           floor_h=0.05, floor_amt=0.5, speckle=0.35, streak=0.15,
           extra=[(LC.stain_mask((-0.07, 0.04, 0.06), 0.035, amount=0.7), '#8a6a3a'), (runs, PAINT)])
    L.wear(tin, mottle=0.25, mottle_scale=40.0, grime='#4c463c', cav_dist=0.008, cav_amt=0.6, floor_h=0.03,
           floor_amt=0.5, speckle=0.45,
           extra=[(rust_chime, '#6d3f1f'), (runs, PAINT), (rim_paint, PAINT), (lid_paint, PAINT),
                  (LC.dust_mask(0.45, scale=60.0), '#a39d91')])
    L.wear(wire, mottle=0.3, mottle_scale=80.0, grime='#4a3a28', cav_amt=0.5, speckle=0.5)

    p = []
    # ------------------------------------------------------------- can: bottom, chimes, body, lid (one lathe)
    prof = [(0.0, 0.0035), (0.078, 0.0035), (0.0805, 0.0008), (0.0838, 0.0), (0.0852, 0.0035), (0.0852, 0.0095),
            (0.0832, 0.0125), (R, 0.020), (R, 0.172), (0.0836, 0.178), (0.0852, 0.1815), (0.0852, 0.1880),
            (0.0834, H), (0.0800, 0.1895), (0.0780, 0.1845), (0.0752, 0.1885), (0.0712, 0.1890), (0.0700, 0.1872),
            (0.0520, 0.1876), (0.0500, 0.1866), (0.0, 0.1870)]
    p.append(L.lathe(prof, segs=28, mat=tin, sharp=40, name='can'))
    p.append(L.lathe([(R + 0.0006, LZ0), (R + 0.0006, (LZ0 + LZ1) / 2), (R + 0.0006, LZ1)], segs=28, mat=paper,
                     sharp=80, name='label'))
    # ------------------------------------------------------------- ears + wire bail with grip, lying against the front
    ez = 0.168
    for s in (-1, 1):
        ear = L.box((0.004, 0.016, 0.024), (s * (R + 0.0025), 0.0, ez), tin, bev=0.0015, seg=1)
        p.append(ear)
    tilt = math.radians(100)              # bail fallen forward, resting against the can (-Y)
    pts = []
    n = 14
    for i in range(n + 1):
        t = math.pi * i / n
        bx = -(R + 0.006) * math.cos(t)
        bh = (R + 0.018) * math.sin(t) * 0.92
        pts.append((bx, -bh * math.sin(tilt), ez + bh * math.cos(tilt)))
    pts[0] = (-(R + 0.006), 0.0, ez)
    pts[-1] = (R + 0.006, 0.0, ez)
    p.append(L.sweep(pts, 0.0019, sides=6, mat=wire, name='bail'))
    gh = (R + 0.018) * 0.92
    gc = (0.0, -gh * math.sin(tilt), ez + gh * math.cos(tilt))
    p.append(L.rod((gc[0] - 0.028, gc[1], gc[2]), (gc[0] + 0.028, gc[1], gc[2]), 0.0085, grip, segs=10, bev=0.003))
    ob = L.join(p, 'paint_can')
    return {
        'objects': [ob],
        'env': 'floor',
        'ao_dist': 0.05,
        'ao_size': 512,
        'albedo_size': 1024,
        'albedo_samples': 16,
        'preview': {'views': [{'az': -20, 'el': 22},
                              {'az': 35, 'el': 12, 'zoom': 1.6},
                              {'az': 160, 'el': 45}]},
    }
