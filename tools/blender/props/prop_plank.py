"""
plank - a scaffold board, 2.40 x 0.225 x 0.038 m: weathered pine gone silver-grey, the grain
and a few knots along it, dirty boot marks and mud on the top, plaster / paint flecks,
splits running into the end grain, a galvanised hoop-iron band nailed round each end.
A slight crown-up bow (4 mm) and cup.

Origin: centre of its underside: it rests on its end bands at y = 0 (the board's own
underside is 1-5 mm up). Long axis X; no particular front. plank_snap is the same board.
"""
import props_lib as L
import props_lib_a4 as A


def build():
    wood, band = A.board_materials()
    b, bands = A.board_parts(wood, band, seed=3)
    ob = L.join([b] + bands, 'plank')
    return {
        'objects': [ob],
        'env': 'boxes',
        'env_boxes': A.PIT_ENV,
        'ao_dist': 0.08,
        'ao_size': 512,
        'albedo_size': 1024,
        'albedo_samples': 8,
        'preview': {'views': [{'az': -25, 'el': 30}, {'az': -50, 'el': 30, 'zoom': 4.5, 'target': (1.08, 0.0, 0.02)},
                              {'az': 15, 'el': 55, 'zoom': 3.0, 'target': (0.0, 0.0, 0.03)}]},
    }
