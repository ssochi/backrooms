"""A small test zone for the v2 pipeline: one chunk with a half wall, stairs
to a platform, a pit, a pillar and mixed lights."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zonekit import Zone, SOLID, PIT

z = Zone('z_test', kind='test', size=(19.2, 19.2), ceil=2.75, samples=int(os.environ.get('SAMPLES', 64)))
z.surface('carpet', bake=(150, 136, 84), tier='floor', kit='carpet_l0')
z.surface('wall_y', bake=(206, 192, 118), tier='wall', kit='wall_l0')
z.surface('ceil_t', bake=(196, 190, 160), tier='ceiling', kit='ceiling_l0')
z.surface('wood', bake=(120, 84, 52), tier='module', kit='wood_trim')
z.surface('concrete', bake=(128, 126, 120), tier='floor', kit='concrete')
S = 19.2
# floor with a pit
z.floor(0, 0, S, S, mat='carpet', holes=[(13.2, 13.2, 15.6, 15.6)])
# pit: walls down 1.5 m, concrete bottom
z.floor(13.2, 13.2, 15.6, 15.6, y=-1.5, mat='concrete')
for (ax, az, bx, bz, n) in [(13.2, 13.2, 15.6, 13.2, (0, 1)), (15.6, 15.6, 13.2, 15.6, (0, -1)),
                            (13.2, 15.6, 13.2, 13.2, (1, 0)), (15.6, 13.2, 15.6, 15.6, (-1, 0))]:
    z.vquad(ax, az, bx, bz, -1.5, 0.0, 'concrete', n)
z.block(13.2, 13.2, 15.6, 15.6, flags=PIT, sight=False)
z.ceiling(0, 0, S, S, mat='ceil_t')
# outer walls
for (ax, az, bx, bz) in [(0, 0, S, 0), (S, 0, S, S), (S, S, 0, S), (0, S, 0, 0)]:
    z.wall(ax, az, bx, bz, mat='wall_y', thick=0.3)
# a partition with a wide opening and a door
z.wall_with_openings(7.2, 0, 7.2, 12.0, [(2.4, 2.4), (8.4, 0.9, 2.1)], mat='wall_y')
# a half wall with a wood cap
z.wall(9.6, 6.0, 16.8, 6.0, mat='wall_y', y1=1.15, cap='wood')
# a pillar
z.box(3.0, 0, 15.0, 3.6, 2.75, 15.6, 'wall_y', faces='nsew')
# stairs up to a platform along the east wall
z.stairs(16.2, 8.0, 18.6, 11.0, 0.0, 0.9, 's', 'wood')
z.floor(16.2, 11.0, 18.6, 13.0, y=0.9, mat='wood')
z.box(16.2, 0, 11.0, 18.6, 0.9, 13.0, 'wood', faces='nsw', raster=False)
# lights: a grid of troffers, one off, one flickering; a round light; a red exit sign
for i, x in enumerate((2.4, 4.8, 9.6, 12.0, 14.4)):
    for j, zz in enumerate((2.4, 7.2, 12.0, 16.8)):
        st = 'off' if (i, j) == (3, 1) else 'flicker' if (i, j) == (1, 2) else 'on'
        z.light('troffer', (x, 2.738, zz), size=(1.2, 0.6), state=st)
z.light('round', (17.4, 2.7, 12.0), size=0.35)
z.light('exit_sign', (7.05, 2.25, 9.6), size=(0.3, 0.12), dir=(-1, 0, 0))
z.feature('spawn', pos=[4.0, 4.0], yaw=2.4)
z.export()
