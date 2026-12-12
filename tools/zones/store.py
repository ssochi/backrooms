"""
Tape 1, P "the store" (docs/DESIGN_V2.md §3 P): the real world, before.

Halvorsen Home Furnishings after closing, in its last week: a dim showroom
of furniture under dust sheets, our own CLOSING DOWN signs, the windows
papered over. A radio plays in the office behind STAFF ONLY. Stairs go down
to the stockroom: block walls, steel shelving, one tube that buzzes and
dies. In the far wall a seam glows faintly yellow, and the hum comes
through it. Backing away from it for a wider shot, you fall through.

    python3 tools/zones/store.py
    blender -b -P tools/blender/build_zone.py -- store
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zonekit import Zone, SOLID, NOENTITY, NOSPAWN  # noqa: E402

SEED = int(os.environ.get('SEED', 1987))
rng = random.Random(SEED)

W, D = 38.4, 38.4
CEIL = 3.0            # showroom
BACK_CEIL = 2.7       # staff corridor, office, stair head
BASE = -3.0           # stockroom floor
B_CEIL = BASE + 2.7   # stockroom ceiling
T = 0.15

# showroom
SX0, SZ0, SX1, SZ1 = 1.2, 1.2, 25.2, 16.8
# entrance (glass doors) in the storefront wall
EX0, EX1 = 11.4, 14.4
# staff door in the back wall
DX0, DX1 = 20.4, 21.3
# back corridor, office, stair
CX0, CZ0, CX1, CZ1 = 13.2, 16.8, 25.2, 19.2
OX0, OZ0, OX1, OZ1 = 19.2, 19.2, 25.2, 25.2
STX0, STX1, STZ0, STZ1 = 13.2, 15.6, 19.2, 25.2
# stockroom
BX0, BZ0, BX1, BZ1 = 6.0, 25.2, 25.2, 36.0
SEAM = (19.2, BZ1)     # the seam in the far wall (x, wall line)


def surfaces(z):
    z.surface('carpet', bake=(86, 98, 112), tier='floor', kit='carpet_store')
    z.surface('wall', bake=(222, 220, 210), tier='wall', kit='wall_white')
    z.surface('ceil', bake=(214, 212, 204), tier='ceiling', kit='ceiling_store')
    z.surface('kraft', bake=(150, 118, 80), tier='detail', kit='paint')
    z.surface('glass', bake=(22, 26, 34), tier='detail', kit='paint')
    z.surface('alu', bake=(158, 160, 162), tier='detail', kit='paint')
    z.surface('rug_a', bake=(112, 86, 64), tier='detail', kit='paint')
    z.surface('rug_b', bake=(84, 92, 80), tier='detail', kit='paint')
    z.surface('vct', bake=(176, 172, 160), tier='floor', kit='vct')
    z.surface('cmu', bake=(196, 194, 184), tier='wall', kit='cmu')
    z.surface('stair_concrete', bake=(122, 120, 112), tier='floor', kit='stair_concrete')
    z.surface('concrete_soffit', bake=(150, 150, 146), tier='ceiling', kit='concrete_soffit')
    z.surface('rail', bake=(92, 46, 34), tier='detail', kit='paint')
    z.surface('pipe', bake=(120, 118, 112), tier='detail', kit='paint')


def showroom(z, feats):
    # floor, ceiling
    z.floor(SX0, SZ0, SX1, SZ1, mat='carpet')
    z.ceiling(SX0, SZ0, SX1, SZ1, y=CEIL, mat='ceil')
    # storefront (north): wall with the entrance; the windows are papered over
    z.wall_with_openings(SX0, SZ0, SX1, SZ0, [(EX0 - SX0, EX1 - EX0, 2.4)], mat='wall', thick=0.3, y1=CEIL, mat_b='wall')
    for (a, b) in ((2.4, 10.6), (15.2, 24.0)):
        # kraft paper taped inside the glass, a little proud of the wall
        z.vquad(a, SZ0 + 0.16, b, SZ0 + 0.16, 0.55, 2.65, 'kraft', (0, 1))
    # the entrance: two glass doors in aluminium frames, the street dark beyond
    z.vquad(EX0, SZ0 + 0.05, EX1, SZ0 + 0.05, 0.0, 2.4, 'glass', (0, 1))
    for x in (EX0, (EX0 + EX1) / 2, EX1):
        z.box(x - 0.04, 0.0, SZ0 + 0.02, x + 0.04, 2.4, SZ0 + 0.1, 'alu', faces='nsewt', raster=False, tier='detail')
    z.box(EX0, 2.34, SZ0 + 0.02, EX1, 2.4, SZ0 + 0.1, 'alu', faces='sb', raster=False, tier='detail')
    z.block(EX0, SZ0 - 0.2, EX1, SZ0 + 0.1, SOLID, sight=True)
    # other walls
    z.wall(SX1, SZ0, SX1, SZ1, mat='wall', thick=0.3, y1=CEIL)
    z.wall(SX0, SZ1, SX0, SZ0, mat='wall', thick=0.3, y1=CEIL)
    # back wall with the staff door
    z.wall_with_openings(SX1, SZ1, SX0, SZ1, [(SX1 - DX1, DX1 - DX0, 2.13)], mat='wall', thick=T, y1=CEIL)
    feats.append(('fire_door', dict(id='staff', pos=[(DX0 + DX1) / 2, SZ1 - T / 2], y=0.0, normal=[0, -1],
                                    width=DX1 - DX0, rect=[DX0, SZ1 - T / 2, DX1, SZ1 + T / 2], sign='staff')))
    # rugs under the furniture sets
    for (x0, z0, x1, z1, m) in ((3.6, 6.6, 10.8, 11.4, 'rug_a'), (17.4, 10.8, 24.0, 15.6, 'rug_b')):
        z.box(x0, 0.0, z0, x1, 0.012, z1, m, faces='nsewt', raster=False, tier='detail')

    # the floor: furniture under dust sheets, a few things not yet covered
    def put(model, x, zz, yaw, fp):
        z.prop(model, (x, 0.0, zz), yaw=yaw, footprint=fp, flags=SOLID, sight=False)
    put('checkout_counter', 5.2, 3.9, math.pi, (1.7, 0.8))
    put('sheet_sofa', 7.0, 10.4, math.pi, (2.2, 1.0))
    put('sheet_armchair', 4.5, 8.2, math.pi / 2 + 0.3, (0.95, 0.95))
    put('floor_lamp', 10.0, 10.6, 0.0, (0.4, 0.4))
    put('sheet_table', 15.4, 8.0, 0.08, (1.7, 1.0))
    put('sheet_sofa', 17.9, 15.0, math.pi + 0.05, (2.2, 1.0))     # clear of the way to the staff door
    put('sheet_armchair', 23.2, 12.4, -math.pi / 2 - 0.2, (0.95, 0.95))
    put('sheet_dresser', SX1 - 0.45, 6.2, -math.pi / 2, (1.25, 0.55))
    put('sheet_dresser', 2.0, 14.0, math.pi / 2, (1.25, 0.55))
    put('sign_closing', 12.0, 4.6, math.pi - 0.15, (0.7, 0.6))
    put('sign_closing', 19.6, 5.0, math.pi + 0.2, (0.7, 0.6))
    put('sign_closing', 8.8, 14.6, 0.3, (0.7, 0.6))
    for (x, zz, yaw) in ((22.4, 16.2, 0.1), (23.0, 16.2, -0.08), (22.7, 15.7, 0.3), (2.0, 4.4, 1.2)):
        put('cardboard_box', x, zz, yaw, (0.55, 0.45))
    # posters on the paper and on the east wall
    for x in (4.6, 8.2, 17.4, 21.6):
        feats.append(('poster', dict(pos=[x, SZ0 + 0.17], normal=[0, 1], y=1.55 + rng.uniform(-0.1, 0.1),
                                     tilt=rng.uniform(-0.05, 0.05))))
    feats.append(('poster', dict(pos=[SX1 - 0.15, 10.4], normal=[-1, 0], y=1.6, tilt=0.03)))

    # night lighting: a few fittings on, the rest off (2.4 m grid, like any
    # suspended ceiling); exit signs
    for ci in range(1, 10):
        for cj in range(1, 7):
            x, zz = (ci + 0.5) * 2.4, (cj + 0.5) * 2.4
            on = (cj in (2, 5) and ci % 2 == 1) or (ci, cj) == (5, 1)
            z.light('troffer', (x, CEIL - 0.012, zz), size=(1.2, 1.2), state='on' if on else 'off',
                    circuit='night' if on else 'main', power=46.0, cell=[ci, cj])
    z.light('exit_sign', ((EX0 + EX1) / 2, 2.62 - 0.1, SZ0 + 0.3), size=(0.30, 0.16), dir=(0, 0, 1), circuit='emergency',
            fixture='exit_sign_pendant')
    z.light('exit_sign', ((DX0 + DX1) / 2, 2.5, SZ1 - 0.3), size=(0.30, 0.16), dir=(0, 0, -1), circuit='emergency',
            fixture='exit_sign_pendant')
    # the street, through the doors: a cold, dim spill
    z.light('street', ((EX0 + EX1) / 2, 1.4, SZ0 + 0.12), size=(EX1 - EX0 - 0.2, 2.2), dir=(0, 0, 1), circuit='street')
    feats.append(('spawn', dict(pos=[12.9, 3.2], yaw=math.pi)))
    feats.append(('district', dict(name='showroom', rect=[SX0, SZ0, SX1, SZ1])))


def back(z, feats):
    """the staff corridor, the office, the stair head"""
    z.vbase = 0.0
    z.floor(CX0, CZ0 + T / 2, CX1, CZ1, mat='vct')
    z.ceiling(CX0, CZ0 + T / 2, CX1, CZ1, y=BACK_CEIL, mat='ceil')
    z.floor(OX0, OZ0, OX1, OZ1, mat='vct')
    z.ceiling(OX0, OZ0, OX1, OZ1, y=BACK_CEIL, mat='ceil')
    # corridor ends
    z.wall(CX0, CZ1, CX0, CZ0, mat='wall', y1=BACK_CEIL)
    z.wall(CX1, CZ0, CX1, OZ1, mat='wall', y1=BACK_CEIL)
    # south side of the corridor: the stair opening (full width), a block, the office door
    z.wall_with_openings(CX1, CZ1, CX0, CZ1, [(CX1 - 22.5, 0.9, 2.13), (CX1 - STX1, STX1 - STX0, 2.3)],
                         mat='wall', y1=BACK_CEIL)
    z.wall(OX0, OZ0, OX0, OZ1, mat='wall', y1=BACK_CEIL)
    z.wall(OX1, OZ1, OX0, OZ1, mat='wall', y1=BACK_CEIL)
    # between the stair and the office: solid (a closet nobody opens)
    z.block(STX1 + T / 2, OZ0, OX0 - T / 2, OZ1, SOLID, sight=True)
    # office things
    z.prop('desk_crt', (22.3, 0.0, 24.2), yaw=math.pi, footprint=(1.45, 0.8))
    z.prop('filing_cabinet', (OX1 - 0.4, 0.0, 20.6), yaw=-math.pi / 2, footprint=(0.65, 0.5))
    z.prop('office_chair', (22.0, 0.0, 23.1), yaw=0.4, footprint=(0.5, 0.5))
    z.prop('cardboard_box', (19.9, 0.0, 24.6), yaw=0.2, footprint=(0.55, 0.45))
    feats.append(('radio', dict(pos=[21.95, 24.25], y=0.745, yaw=math.pi + 0.25)))   # on the desk, not over its edge
    feats.append(('store_note', dict(pos=[22.9, 23.95], y=0.748, yaw=0.15)))
    # the flyer from 1994 nobody took down
    feats.append(('missing', dict(pos=[OX0 + T / 2, 21.3], normal=[1, 0], y=1.58)))
    z.light('troffer', (22.8, BACK_CEIL - 0.012, 22.8), size=(1.2, 1.2), circuit='office', power=40.0, cell=[9, 9])
    z.light('troffer', (20.4, BACK_CEIL - 0.012, 20.4), size=(1.2, 1.2), circuit='office', power=40.0, state='off', cell=[8, 8])
    z.light('troffer', (18.0, BACK_CEIL - 0.012, 18.0), size=(1.2, 1.2), circuit='back', power=34.0, state='flicker',
            cell=[7, 7])
    z.sound('radio', (21.95, 0.85, 24.25), kind='beacon', clip='camp_radio', gain=0.9)
    feats.append(('surface', dict(rect=[CX0, CZ0, CX1, CZ1], surface='concrete')))
    feats.append(('surface', dict(rect=[OX0, OZ0, OX1, OZ1], surface='concrete')))
    feats.append(('district', dict(name='back', rect=[CX0, CZ0, CX1, CZ1])))
    feats.append(('district', dict(name='office', rect=[OX0, OZ0, OX1, OZ1])))


def stockroom(z, feats):
    """the stair down and the basement stockroom"""
    # stair shaft: block walls both sides from the basement floor to the back ceiling
    z.vbase = BASE
    z.wall(STX0, STZ0, STX0, STZ1, mat='cmu', mat_b='cmu', y0=BASE, y1=BACK_CEIL)
    z.wall(STX1, STZ1, STX1, STZ0, mat='cmu', mat_b='cmu', y0=BASE, y1=BACK_CEIL)
    z.stairs(STX0 + T / 2, STZ0 + 0.6, STX1 - T / 2, STZ1, BASE, 0.0, 'n', 'stair_concrete', steps=18)
    z.floor(STX0 + T / 2, STZ0, STX1 - T / 2, STZ0 + 0.6, y=0.0, mat='stair_concrete')
    z.ceiling(STX0 + T / 2, STZ0, STX1 - T / 2, STZ0 + 0.6, y=BACK_CEIL, mat='concrete_soffit')
    z.slope(STX0 + T / 2, STZ0 + 0.6, STX1 - T / 2, STZ1, BACK_CEIL, BASE + 2.7, 'z', 'concrete_soffit', up=False)
    # stockroom box
    z.floor(BX0, BZ0, BX1, BZ1, y=BASE, mat='stair_concrete')
    z.ceiling(BX0, BZ0, BX1, BZ1, y=B_CEIL, mat='concrete_soffit')
    z.wall_with_openings(BX0, BZ0, BX1, BZ0, [(STX0 + T / 2 - BX0, STX1 - STX0 - T, B_CEIL)], mat='cmu', thick=0.2,
                         y0=BASE, y1=B_CEIL, mat_b='cmu')
    z.wall(BX1, BZ0, BX1, BZ1, mat='cmu', thick=0.2, y0=BASE, y1=B_CEIL)
    z.wall(BX1, BZ1, BX0, BZ1, mat='cmu', thick=0.2, y0=BASE, y1=B_CEIL)
    z.wall(BX0, BZ1, BX0, BZ0, mat='cmu', thick=0.2, y0=BASE, y1=B_CEIL)
    # pipes along the ceiling
    for (zz, r) in ((26.2, 0.06), (26.5, 0.04)):
        z.box(BX0 + 0.1, B_CEIL - 0.25 - r, zz - r, BX1 - 0.1, B_CEIL - 0.25 + r, zz + r, 'pipe', faces='nsewtb',
              raster=False, tier='detail')
    # shelving in rows, boxes on and around them
    for row, zz in enumerate((28.2, 31.0, 33.8)):
        x = BX0 + 1.0
        while x < BX1 - 1.4:
            if row == 1 and 14.0 < x < 17.4:
                x += 1.3            # a gap in the middle row (the aisle you walk)
                continue
            z.prop('shelf_rack', (x + 0.6, BASE, zz), yaw=0.0 if row % 2 else math.pi, footprint=(1.25, 0.5))
            x += 1.3
        for k in range(3):
            bx = BX0 + 1.5 + rng.random() * (BX1 - BX0 - 3)
            if abs(bx - SEAM[0]) < 2.2 and row == 2:
                continue
            z.prop('cardboard_box', (bx, BASE, zz + (0.62 if row % 2 else -0.62)), yaw=rng.uniform(-0.4, 0.4),
                   footprint=(0.55, 0.45))
    z.prop('breaker_panel', (BX0 + 0.11, BASE + 1.2, 26.4), yaw=math.pi / 2, static=True)
    z.prop('bucket', (BX1 - 0.7, BASE, BZ0 + 0.7), yaw=0.6, footprint=(0.35, 0.35))
    # light: one tube in the middle (it buzzes, then goes), a bare bulb at the stair foot
    z.light('linear', (15.6, B_CEIL - 0.03, 30.2), size=(1.5, 0.18), circuit='tube', power=30.0, state='flicker',
            ceil=B_CEIL)
    z.light('bulkhead', (STX0 - 0.8, BASE + 2.2, BZ0 + 0.1 + 0.09), size=(0.28, 0.14), dir=(0, 0, 1), circuit='bulb',
            power=12.0, mount=[STX0 - 0.8, BASE + 2.2, BZ0 + 0.1])
    # the seam: faint yellow light from inside the wall
    z.light('seam', (SEAM[0], BASE + 1.1, SEAM[1] - 0.11), size=(0.08, 2.0), dir=(0, 0, -1), circuit='seam')
    feats.append(('seam', dict(pos=[SEAM[0], SEAM[1] - 0.1], normal=[0, -1], y=BASE, h=2.3)))
    z.sound('seam', (SEAM[0], BASE + 1.3, SEAM[1] - 0.3), kind='loop', clip='hum_loop_a', gain=0.35)
    z.block(STX0, STZ0, STX1, STZ1, NOENTITY | NOSPAWN, sight=False)
    feats.append(('stair', dict(rect=[STX0, STZ0, STX1, STZ1], top=[(STX0 + STX1) / 2, STZ0 + 0.3],
                                bottom=[(STX0 + STX1) / 2, STZ1 + 0.4], y0=BASE, y1=0.0)))
    feats.append(('surface', dict(rect=[BX0, BZ0, BX1, BZ1], surface='concrete')))
    feats.append(('district', dict(name='stockroom', rect=[BX0, BZ0, BX1, BZ1])))
    feats.append(('checkpoint', dict(id='stockroom', pos=[(STX0 + STX1) / 2, STZ1 + 0.8], yaw=0.0)))


def main():
    z = Zone('store', kind='store', size=(W, D), wrap=False, ceil=CEIL, seed=SEED,
             samples=int(os.environ.get('SAMPLES', 64)))
    surfaces(z)
    feats = []
    showroom(z, feats)
    back(z, feats)
    stockroom(z, feats)
    for t, kw in feats:
        z.feature(t, **kw)
    z.meta.update({'base': BASE})
    z.sound('street', ((EX0 + EX1) / 2, 1.2, SZ0 + 0.3), kind='loop', clip='outdoor_night_loop', gain=0.35)
    z.export(extra={'fixtureGrid': True, 'stepSurface': 'carpet', 'humScale': 0.18,
                    'atmos': {'fog': [0.10, 0.11, 0.12], 'density': 0.006}})
    print('[store] props', len(z.props), 'lights', len(z.lights))


if __name__ == '__main__':
    main()
