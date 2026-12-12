"""
wall_outlet - US duplex receptacle with an ivory thermoplastic cover plate
(standard plate 70 x 115 mm, 6 mm deep).

Origin: wall surface (y = 0), plate centre. Front faces -Y.
"""
import props_lib as L


def build():
    plate = L.material('outlet_plate', '#e6dfcb', rough=0.32)
    face = L.material('outlet_face', '#e1d9c4', rough=0.38)
    slot = L.material('outlet_slot', '#0d0c0b', rough=0.8)
    screw = L.material('outlet_screw', '#c9c6be', rough=0.35, metal=1.0)
    L.wear(plate, mottle=0.08, mottle_scale=60.0, grime='#8e8470', cav_dist=0.006, cav_amt=0.5, speckle=0.2)
    L.wear(face, mottle=0.06, mottle_scale=80.0, grime='#8a806c', cav_dist=0.004, cav_amt=0.4)

    parts = []
    # plate: rounded outline, sloped edge via two stacked rings + flat top
    W, H = 0.070, 0.115
    parts.append(L.prism(L.rounded_rect(W, H, 0.004, 3), 0.0045, plate, loc=(0, 0, 0), rot=(90, 0, 0), bev=0.0022,
                         seg=3, z0=0.0))
    for zc in (0.0195, -0.0195):
        # receptacle face ("D" shape approximated by a rounded rectangle with flattened top/bottom)
        parts.append(L.prism(L.rounded_rect(0.0345, 0.0285, 0.009, 4), 0.0035, face, loc=(0, 0, zc), rot=(90, 0, 0),
                             bev=0.0008, seg=2, z0=0.0035))
        yf = -0.0071
        # slots: neutral (left, taller) and hot (right); ground hole below
        parts.append(L.box((0.0022, 0.0006, 0.0090), (-0.0064, yf, zc + 0.0035), slot, bev=0))
        parts.append(L.box((0.0022, 0.0006, 0.0072), (0.0064, yf, zc + 0.0035), slot, bev=0))
        g = L.cylinder(0.0027, 0.0006, (0, yf, zc - 0.0072), rot=(90, 0, 0), mat=slot, segs=12)
        parts.append(g)
    parts.append(L.cylinder(0.0034, 0.0016, (0, -0.0049, 0), rot=(90, 0, 0), mat=screw, segs=14, bev=0.0006))
    parts.append(L.box((0.0045, 0.0004, 0.0007), (0, -0.0058, 0), slot, bev=0))
    ob = L.join(parts, 'wall_outlet')
    return {
        'objects': [ob],
        'env': 'wall',
        'ao_dist': 0.01,
        'ao_size': 256,
        'albedo_size': 256,
        'albedo_samples': 32,
        'preview': {'floor_z': -0.30, 'views': [{'az': -25, 'el': 15}, {'az': 35, 'el': 5, 'zoom': 1.0}]},
    }
