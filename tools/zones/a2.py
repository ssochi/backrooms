"""
Tape 1, A2 "the stairwell" (docs/DESIGN_V2.md §3 A2): under Level 0.

The fire stair from the lobby's exit pocket ends here: this zone carries an
exact copy of it (built by the lobby's own code, moved by STAIR_SHIFT), so the
game can swap zones while you are on the stair (connector 'lobby_a2'). The
shift is a multiple of 19.2 m and the floor stays at the same height, so every
texture and stain on the stair lands in the same place in both zones.

From the stair's bottom door: a vestibule, then the lower rooms (a dimmer,
older Level 0) with someone's scratched arrows, to the writing room: a dead
end whose floor has a hole in it.

    python3 tools/zones/a2.py
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zonekit import Zone, SOLID, NOENTITY, PIT, NOSPAWN  # noqa: E402
from rooms import Rooms  # noqa: E402
import lobby as L0  # noqa: E402

SEED = int(os.environ.get('SEED', 4471))
rng = random.Random(SEED)

W, D = 76.8, 76.8
BASE = -3.0                       # the main floor (the bottom of the lobby's stair)
CEIL = 2.75
STAIR_SHIFT = (57.6, -57.6)       # lobby stair -> here (multiples of 19.2 m)


class Shift:
    """the zone, seen through a horizontal translation: lets another zone's
    builder put a copy of its space here"""

    def __init__(self, z, dx, dz):
        self.z, self.dx, self.dz = z, dx, dz

    def __getattr__(self, name):
        return getattr(self.z, name)

    def _x(self, x):
        return x + self.dx

    def _z(self, z):
        return z + self.dz

    def vquad(self, ax, az, bx, bz, *a, **k):
        return self.z.vquad(self._x(ax), self._z(az), self._x(bx), self._z(bz), *a, **k)

    def hquad(self, x0, z0, x1, z1, *a, **k):
        return self.z.hquad(self._x(x0), self._z(z0), self._x(x1), self._z(z1), *a, **k)

    def slope(self, x0, z0, x1, z1, *a, **k):
        return self.z.slope(self._x(x0), self._z(z0), self._x(x1), self._z(z1), *a, **k)

    def floor(self, x0, z0, x1, z1, *a, **k):
        return self.z.floor(self._x(x0), self._z(z0), self._x(x1), self._z(z1), *a, **k)

    def stairs(self, x0, z0, x1, z1, *a, **k):
        return self.z.stairs(self._x(x0), self._z(z0), self._x(x1), self._z(z1), *a, **k)

    def wall(self, ax, az, bx, bz, *a, **k):
        return self.z.wall(self._x(ax), self._z(az), self._x(bx), self._z(bz), *a, **k)

    def wall_with_openings(self, ax, az, bx, bz, *a, **k):
        return self.z.wall_with_openings(self._x(ax), self._z(az), self._x(bx), self._z(bz), *a, **k)

    def box(self, x0, y0, z0, x1, y1, z1, *a, **k):
        return self.z.box(self._x(x0), y0, self._z(z0), self._x(x1), y1, self._z(z1), *a, **k)

    def occluder(self, x0, y0, z0, x1, y1, z1, *a, **k):
        return self.z.occluder(self._x(x0), y0, self._z(z0), self._x(x1), y1, self._z(z1), *a, **k)

    def block(self, x0, z0, x1, z1, *a, **k):
        return self.z.block(self._x(x0), self._z(z0), self._x(x1), self._z(z1), *a, **k)

    def light(self, kind, pos, *a, mount=None, **k):
        p = (self._x(pos[0]), pos[1], self._z(pos[2]))
        if mount is not None:
            k['mount'] = [self._x(mount[0]), mount[1], self._z(mount[2])]
        return self.z.light(kind, p, *a, **k)

    def _add_quad(self, mat, pts, n, tier, uv):
        return self.z._add_quad(mat, [(p[0] + self.dx, p[1], p[2] + self.dz) for p in pts], n, tier, uv)

    def shift_feature(self, t, kw):
        kw = dict(kw)
        for key in ('pos', 'top', 'bottom'):
            if key in kw:
                kw[key] = [kw[key][0] + self.dx, kw[key][1] + self.dz] + list(kw[key][2:])
        if 'rect' in kw:
            r = kw['rect']
            kw['rect'] = [r[0] + self.dx, r[1] + self.dz, r[2] + self.dx, r[3] + self.dz]
        return t, kw


def surfaces(z):
    # the lobby's (the stair copy needs the same names and kits)
    z.surface('carpet', bake=(150, 136, 84), tier='floor', kit='carpet_l0')
    z.surface('carpet_wet', bake=(112, 100, 66), tier='floor', kit='carpet_wet')
    z.surface('wall_y', bake=(206, 192, 118), tier='wall', kit='wall_l0')
    z.surface('wall_wet', bake=(190, 176, 110), tier='wall', kit='wall_wet')
    z.surface('wall_white', bake=(220, 218, 208), tier='wall', kit='wall_white')
    z.surface('ceil_t', bake=(196, 190, 160), tier='ceiling', kit='ceiling_l0')
    z.surface('cmu', bake=(196, 194, 184), tier='wall', kit='cmu')
    z.surface('stair_concrete', bake=(122, 120, 112), tier='floor', kit='stair_concrete')
    z.surface('concrete_soffit', bake=(150, 150, 146), tier='ceiling', kit='concrete_soffit')
    z.surface('rail', bake=(92, 46, 34), tier='detail', kit='paint')
    z.surface('plenum', bake=(46, 44, 40), tier='ceiling', kit='paint')


def stair_copy(z, feats):
    """the lobby's fire stair, moved; then what this side needs: its walls
    from the outside, the open bottom door, the top door locked for good"""
    s = Shift(z, *STAIR_SHIFT)
    local = []
    L0.build_stair(s, local)
    L0.stair_lights(s)
    dx, dz = STAIR_SHIFT
    pz0, pz1 = L0.POCKET[1] * L0.HC + dz, (L0.POCKET[1] + L0.POCKET[3]) * L0.HC + dz
    x0, x1 = 0.0 + dx, L0.STAIR_X + 0.075 + dx
    # the side walls exist in the lobby's lattice: here they are just walls
    for zl in (pz0, pz1):
        z.block(x0 - 0.1, zl - L0.T / 2, x1, zl + L0.T / 2, SOLID, sight=True)
    z.block(x1 - 0.15, pz0, x1, pz1, SOLID, sight=True)          # the cross wall (its door is locked)
    for t, kw in local:
        t, kw = s.shift_feature(t, kw)
        if t == 'fire_door' and kw['id'] == 'pocket':
            kw['locked'] = True
            kw['void'] = True
        if t == 'fire_door' and kw['id'] == 'stair_bottom':
            kw['locked'] = False
            kw.pop('void', None)
        feats.append((t, kw))
    feats.append(('connector', dict(id='lobby_a2', to='lobby', frame=[5.8 + dx, -1.5, 75.6 + dz, 0.0],
                                    rect=[x0, pz0, x1, pz1])))
    return (x0, pz0, x1, pz1)


def floor_hole(z, rect, y, mat, depth=1.4):
    """a hole broken through a floor: torn edges, a short dark shaft (you fall
    through it; the game takes over there)"""
    x0, z0, x1, z1 = rect
    z.vquad(x0, z0, x1, z0, y - depth, y, 'plenum', (0, 1))
    z.vquad(x1, z1, x0, z1, y - depth, y, 'plenum', (0, -1))
    z.vquad(x1, z0, x1, z1, y - depth, y, 'plenum', (-1, 0))
    z.vquad(x0, z1, x0, z0, y - depth, y, 'plenum', (1, 0))
    # a lip of torn carpet and underlay hanging into the hole
    z.vquad(x0 + 0.02, z0 + 0.02, x1 - 0.02, z0 + 0.02, y - 0.06, y, mat, (0, 1), tier='detail')
    z.vquad(x1 - 0.02, z1 - 0.02, x0 + 0.02, z1 - 0.02, y - 0.06, y, mat, (0, -1), tier='detail')
    z.block(x0, z0, x1, z1, PIT, sight=False)


def lower_rooms(z, feats):
    """the dimmer rooms under Level 0: a vestibule at the stair door, rooms,
    and the writing room at the far end"""
    R = Rooms(z, x0=19.2, z0=4.8, w=32, h=24, base=BASE)
    old = dict(wall='wall_wet', floor='carpet_wet', ceiling='ceil_t')
    plain = dict(wall='wall_y', floor='carpet', ceiling='ceil_t')
    vest = R.room(27, 8, 5, 7, tag='vestibule', **plain)            # x 51.6-57.6, z 14.4-22.8
    wr = R.room(0, 4, 9, 10, tag='writing', **plain)                # x 19.2-30.0, z 9.6-21.6
    holes = [(27, 8, 5, 7), (0, 4, 9, 10)]
    rest = R.bsp_around(rng, 0, 0, 32, 24, holes, mn=3, mx=7, pstop=0.3, **old)
    R.build()
    # the stair door (the lobby stair's bottom door, moved)
    R.opening('v', 57.6, 18.0 - 0.458, 18.0 + 0.458, head=2.143)
    # every room but the writing room joins up; the writing room has one way in
    R.connect(rng, ids=[vest] + rest, extra=0.35)
    # its entrance: from whichever neighbour lies east
    east = [r for r in rest if R.shared(wr, r) and any(a == 'v' for a, *_ in R.shared(wr, r))]
    first = max(east, key=lambda r: max(c1 - c0 for a, l, c0, c1 in R.shared(wr, r))) if east else rest[0]
    R.door(wr, first, 1.8)
    # the hole in the writing room's floor, off the line from the door to the
    # far wall: you pass it on the way in
    wx0, wz0, wx1, wz1 = R.rect(wr)
    hx, hz = wx0 + 4.2, (wz0 + wz1) / 2 + 1.2
    hole = (hx - 0.6, hz - 0.8, hx + 0.6, hz + 0.8)
    R.rooms[wr]['holes'] = [hole]
    R.emit()
    floor_hole(z, hole, BASE, 'carpet')
    R.troffers(rng, on=0.45, flick=0.08, off=0.32, power=50.0, skip=('writing',))
    R.troffers(rng, on=0.75, flick=0.0, off=0.25, power=55.0, rooms=[wr])
    feats.append(('floor_hole', dict(id='writing', rect=list(hole), pos=[hx, hz], y=BASE)))
    feats.append(('writing_room', dict(rect=[wx0, wz0, wx1, wz1], entrance=list(R.centre(first)))))
    feats.append(('checkpoint', dict(id='vestibule', pos=[55.6, 18.0], yaw=math.pi / 2)))
    return R, vest, wr, hole


def main():
    z = Zone('a2', kind='rooms', size=(W, D), wrap=False, ceil=CEIL, seed=SEED,
             samples=int(os.environ.get('SAMPLES', 64)))
    surfaces(z)
    feats = []
    stair = stair_copy(z, feats)
    R, vest, wr, hole = lower_rooms(z, feats)
    # the hole: no floor there (re-emit the writing room floor around it)
    for t, kw in feats:
        z.feature(t, **kw)
    z.meta.update({'base': BASE})
    z.export(extra={'fixtureGrid': True, 'stepSurface': 'carpet',
                    'atmos': {'fog': [0.16, 0.15, 0.09], 'density': 0.011}})
    print('[a2] rooms', len(R.rooms), 'stair', stair, 'hole', hole)


if __name__ == '__main__':
    main()
