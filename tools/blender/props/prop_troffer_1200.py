"""
troffer_1200 - 1.2 m x 1.2 m recessed lay-in fluorescent troffer (1970s drop ceiling).

Origin: ceiling plane, centred. The fixture hangs down from it (visible side -Z).
  * white-enamel steel door frame: 25 mm flange, bottom face 10 mm below the ceiling
  * prismatic acrylic lens recessed 15 mm inside the frame (material "lens",
    UV 0..1 across the lens; the game drives its emission)
  * shallow housing above the ceiling plane (only seen through broken ceilings)
"""
import props_lib as L


def build():
    frame = L.material('frame', '#e4e0d3', rough=0.42)
    lens = L.material('lens', '#e8e8e2', rough=0.28)
    housing = frame

    O = 0.600            # outer half size
    W = 0.025            # flange width
    I = O - W            # inner half size (lens edge)
    zb = -0.010          # flange bottom face (1 cm proud of the ceiling)
    zl = 0.005           # lens plane (recessed 1.5 cm above the flange bottom)
    parts = []
    # door frame: a solid ring, bottom edges rounded so they catch the light
    parts.append(L.ring_prism(L.rect(2 * O, 2 * O), L.rect(2 * I, 2 * I), zb, 0.012, frame, bev=0.0025, seg=2))
    # small inner lip that holds the lens (3 mm), sits just below the lens plane
    parts.append(L.ring_prism(L.rect(2 * I + 0.002, 2 * I + 0.002), L.rect(2 * I - 0.010, 2 * I - 0.010),
                              zl - 0.003, zl, frame, bev=0.0008, seg=1))
    # lens: single panel facing down, UV 0..1 (uv_panels)
    parts.append(L.grid_plane(2 * I - 0.004, 2 * I - 0.004, 1, 1, loc=(0, 0, zl + 0.0005), rot=(180, 0, 0), mat=lens))
    # housing above the ceiling: open-bottom sheet-metal box, slightly tapered look via a second step
    parts.append(L.open_box(-0.585, 0.585, -0.585, 0.585, 0.012, 0.085, housing))
    parts.append(L.open_box(-0.55, 0.55, -0.55, 0.55, 0.085, 0.125, housing))
    ob = L.join(parts, 'troffer_1200')
    return {
        'objects': [ob],
        'special': ('lens',),
        'env': 'ceiling',
        'hole': (-O, O, -O, O),
        'ao_dist': 0.08,
        'ao_size': 512,
        'preview': {'exposure': -0.7, 'key': 0.6,
                    'views': [{'az': -30, 'el': -28},
                              {'az': -20, 'el': -30, 'zoom': 4.0, 'target': (0.55, -0.55, 0.0)},
                              {'az': -30, 'el': -28, 'emit': {'lens': ('#fff6e0', 4.0)}}]},
    }
