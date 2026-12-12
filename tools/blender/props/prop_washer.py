"""
washer - a late-1970s top-loading washing machine, 0.69 x 0.69 x 1.07 m: white enamel
cabinet with rounded vertical corners, porcelain top with a rolled front edge, a hinged
lid (closed) in a shallow recess with a finger lip at the front and chrome hinges at the
back, and a back control console (sloped dark-brown graphics panel: timer dial with a
chrome skirt, water-temperature and load-size knobs). Recessed toe kick on levelling feet.
Worn: chipped enamel at the edges and corners, rust along the bottom and from the chips,
a blue detergent run down the front, scuffs from shoes on the kick, dust on the top.
Matches dryer (same cabinet / console).

Origin: floor, centre of the footprint. Front faces -Y (glTF +Z).
"""
import props_lib as L
import props_lib_cellar as LC

TOP = LC.TOP_Z
FRONT = -LC.APP_D / 2 + 0.008          # cabinet front face (body)


def build():
    m = LC.laundry_materials('washer')
    dials = [(0.205, 0.034), (-0.075, 0.022), (-0.185, 0.022)]
    p = LC.laundry_cabinet(m)
    cp, info = LC.laundry_console(m, dials)
    p += cp
    LC.laundry_wear(m, extra=[(LC.streak_mask(0.16, FRONT, TOP - 0.01, 0.45, 0.018, amount=0.9), '#7790b5'),
                              (LC.streak_mask(-0.28, FRONT, 0.55, 0.24, 0.007, amount=0.85), '#6b3a1c'),
                              (LC.streak_mask(0.31, FRONT, 0.33, 0.20, 0.007, amount=0.8), '#6b3a1c'),
                              (LC.stain_mask((0.12, -0.08, TOP), 0.10, amount=0.7, squash=(1, 1, 0.3)),
                               '#9fb0c8')])
    nb = L.NB(m['panel'])
    pr = LC.console_print(info)(nb, nb.geom('Position'))
    L.set_base_color(m['panel'], nb.mix(pr, L.bsdf(m['panel']).inputs['Base Color'].links[0].from_socket,
                                        '#d6cdb6'))

    # ------------------------------------------------------------- lid in a shallow recess
    lx0, lx1, ly0, ly1 = -0.245, 0.245, -0.312, 0.140
    p.append(L.box_mm(lx0 - 0.006, lx1 + 0.006, ly0 - 0.006, ly1 + 0.004, TOP - 0.004, TOP + 0.0012, m['dark'],
                      bev=0.0))
    lid = L.box_sub((lx1 - lx0, ly1 - ly0, 0.016), (4, 4, 1), m['enamel'])
    L.bevel(lid, 0.008, 2, angle=40)
    L.place(lid, ((lx0 + lx1) / 2, (ly0 + ly1) / 2, TOP + 0.006))
    p.append(lid)
    p.append(L.box_mm(-0.07, 0.07, ly0 - 0.007, ly0 + 0.004, TOP + 0.0005, TOP + 0.009, m['dark'], bev=0.002, seg=1))
    for x in (-0.17, 0.17):
        p.append(L.cylinder(0.0075, 0.045, (x, ly1 + 0.008, TOP + 0.008), rot=(0, 90, 0), mat=m['chrome'], segs=8))
    # chrome name strip on the front (no lettering)
    p.append(L.box_mm(-0.065, 0.065, FRONT - 0.0012, FRONT + 0.001, 0.80, 0.822, m['chrome'], bev=0.001, seg=1))
    ob = L.join(p, 'washer')
    return {
        'objects': [ob],
        'env': 'floor',
        'ao_dist': 0.25,
        'ao_size': 512,
        'albedo_size': 1024,
        'albedo_samples': 12,
        'preview': {'views': [{'az': -30, 'el': 22},
                              {'az': -15, 'el': 28, 'zoom': 2.6, 'target': (0.0, 0.25, 1.0)},
                              {'az': 140, 'el': 25}]},
    }
