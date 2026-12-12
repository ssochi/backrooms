"""Procedural, seamless surface textures for the v2 zones (numpy + PIL).
Each image covers one texture repeat (`tile` metres in the surface kit).

    python3 tools/textures/gen_textures.py            # all
    python3 tools/textures/gen_textures.py lino vct   # some

Writes public/textures/<name>_albedo.jpg (+ _normal.jpg where useful)."""
import os, sys
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'public', 'textures')
N = 1024
rng = np.random.default_rng(1996)


def pnoise(scale_px, seed=None, n=N, aniso=(1.0, 1.0)):
    """periodic smooth noise (FFT-filtered white noise), unit variance"""
    r = np.random.default_rng(seed) if seed is not None else rng
    w = r.standard_normal((n, n))
    fy = np.fft.fftfreq(n)[:, None] * aniso[1]
    fx = np.fft.fftfreq(n)[None, :] * aniso[0]
    f = np.sqrt(fx * fx + fy * fy)
    filt = np.exp(-(f * scale_px) ** 2 * 2.0)
    out = np.real(np.fft.ifft2(np.fft.fft2(w) * filt))
    out -= out.mean()
    return out / (out.std() + 1e-9)


def fbm(scales, weights, seed=0, aniso=(1.0, 1.0)):
    acc = np.zeros((N, N))
    for i, (s, w) in enumerate(zip(scales, weights)):
        acc += pnoise(s, seed + i * 17, aniso=aniso) * w
    return acc / (sum(abs(w) for w in weights) + 1e-9)


def srgb(rgb):
    return np.clip(rgb, 0, 1)


def save(name, img, q=90):
    img = np.clip(img * 255 + 0.5, 0, 255).astype(np.uint8)
    Image.fromarray(img).save(os.path.join(OUT, name + '.jpg'), quality=q)
    print('wrote', name)


def normal_from_height(h, strength):
    gy, gx = np.gradient(h)
    # periodic edges
    gx[:, 0] = (h[:, 1] - h[:, -1]) / 2
    gx[:, -1] = (h[:, 0] - h[:, -2]) / 2
    gy[0, :] = (h[1, :] - h[-1, :]) / 2
    gy[-1, :] = (h[0, :] - h[-2, :]) / 2
    nx, ny = -gx * strength, gy * strength
    nz = np.ones_like(h)
    l = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.stack([nx / l * 0.5 + 0.5, ny / l * 0.5 + 0.5, nz / l * 0.5 + 0.5], -1)


def colour(c):
    return np.array(c, dtype=np.float64)[None, None, :] / 255.0


def tex_wall_stripe():
    """a second Level 0 paper: two-tone vertical stripes with a pinstripe,
    printed slightly unevenly (1.2 m repeat = 12 stripes of 10 cm)"""
    x = np.arange(N)[None, :] / N * 12.0
    ph = x % 1.0
    wobble = pnoise(220, 3, aniso=(1.0, 0.15)) * 0.004
    ph = (ph + wobble) % 1.0
    band = (ph > 0.5).astype(np.float64)
    pin = np.exp(-((ph - 0.5) / 0.012) ** 2) + np.exp(-((ph - 0.0) / 0.012) ** 2) + np.exp(-((ph - 1.0) / 0.012) ** 2)
    base_a, base_b = colour((207, 190, 112)), colour((196, 178, 100))
    img = base_a * (1 - band[..., None]) + base_b * band[..., None]
    img = img * (1 - 0.18 * np.clip(pin, 0, 1)[..., None])
    fib = fbm([1.2, 3, 9], [0.5, 0.3, 0.2], 11)
    blot = fbm([60, 160], [0.6, 0.4], 21)
    img *= (1 + 0.035 * fib[..., None] + 0.03 * blot[..., None])
    save('l0_wall_stripe_albedo', srgb(img))


def tex_white_wall():
    """painted drywall, roller stipple; a taped joint every 1.2 m (at u=0)"""
    stip = fbm([0.8, 2.0, 5.0], [0.45, 0.35, 0.2], 31)
    big = fbm([90, 250], [0.6, 0.4], 41)
    img = colour((226, 224, 214)) * (1 + 0.025 * stip[..., None] + 0.02 * big[..., None])
    u = np.arange(N)[None, :] / N
    joint = np.exp(-(np.minimum(u, 1 - u) / 0.035) ** 2)
    img *= (1 - 0.018 * joint[..., None] * (0.7 + 0.3 * pnoise(40, 5)[..., None]))
    save('white_wall_albedo', srgb(img))


def tiles(n_tiles, grout_px, seed):
    """per-tile ids and a grout mask for an n x n tile grid"""
    y, x = np.mgrid[0:N, 0:N]
    s = N / n_tiles
    tx, ty = (x // s).astype(int), (y // s).astype(int)
    lx, ly = x - tx * s, y - ty * s
    d = np.minimum(np.minimum(lx, s - 1 - lx), np.minimum(ly, s - 1 - ly))
    grout = np.clip(1 - (d - grout_px * 0.5) / 1.5, 0, 1)
    r = np.random.default_rng(seed)
    tone = r.normal(0, 1, (n_tiles, n_tiles))[ty, tx]
    return tx, ty, grout, tone, d


def tex_lino():
    """kitchen linoleum: 30 cm checker of cream and sage, speckled, worn,
    with a little dirt in the joints (1.2 m repeat = 4 x 4 tiles)"""
    tx, ty, grout, tone, d = tiles(4, 3, 7)
    chk = ((tx + ty) % 2).astype(np.float64)[..., None]
    a, b = colour((214, 206, 178)), colour((150, 160, 128))
    img = a * (1 - chk) + b * chk
    img *= (1 + 0.025 * tone[..., None])
    speck = (pnoise(0.7, 51) > 2.1).astype(np.float64) * 0.10 - (pnoise(0.7, 52) > 2.3) * 0.08
    img *= (1 + speck[..., None])
    wear = fbm([40, 120], [0.5, 0.5], 61)
    img *= (1 - 0.035 * np.clip(wear, 0, None)[..., None])
    dirt = np.exp(-d / 6.0) * 0.25
    img = img * (1 - dirt[..., None]) + colour((70, 62, 45)) * dirt[..., None] * 0.6
    img = img * (1 - grout[..., None]) + colour((60, 56, 44)) * grout[..., None]
    save('lino_albedo', srgb(img))
    h = -grout * 1.0 + 0.04 * wear
    save('lino_normal', normal_from_height(h, 2.0))


def tex_vct():
    """commercial vinyl composition tile: 30 cm grey tiles with flecks,
    tone varying tile to tile, waxed and scuffed"""
    tx, ty, grout, tone, d = tiles(4, 2, 9)
    img = colour((150, 150, 146)) * (1 + 0.05 * tone[..., None])
    fl1 = (pnoise(1.0, 71) > 1.6).astype(np.float64)
    fl2 = (pnoise(1.0, 72) > 1.8).astype(np.float64)
    img = img * (1 - 0.18 * fl1[..., None]) + colour((205, 203, 196)) * 0.15 * fl2[..., None]
    scuff = np.clip(fbm([3, 30], [0.4, 0.6], 81, aniso=(1.0, 0.25)), 0, None)
    img *= (1 - 0.05 * scuff[..., None])
    img = img * (1 - grout[..., None] * 0.6) + colour((80, 80, 78)) * grout[..., None] * 0.6
    save('vct_albedo', srgb(img))
    save('vct_normal', normal_from_height(-grout * 0.7, 2.0))


def tex_wood():
    """painted-over oak trim / table: long grain along u"""
    g = fbm([4, 14, 50], [0.2, 0.4, 0.4], 91, aniso=(0.03, 1.0))
    fine = pnoise(1.2, 92, aniso=(0.02, 1.0))
    rings = np.sin(np.arange(N)[:, None] / N * 2 * np.pi * 7 + g * 2.5)
    img = colour((132, 92, 56)) * (1 + 0.08 * rings[..., None] + 0.05 * g[..., None] + 0.03 * fine[..., None])
    save('wood_albedo', srgb(img))


def tex_laminate():
    """cream cabinet laminate with a faint printed grain"""
    g = fbm([2, 10, 60], [0.3, 0.4, 0.3], 101, aniso=(1.0, 0.05))
    img = colour((222, 212, 186)) * (1 + 0.025 * g[..., None])
    save('laminate_albedo', srgb(img))


def tex_counter():
    """beige speckled countertop laminate"""
    s1 = (pnoise(0.8, 111) > 1.7).astype(np.float64)
    s2 = (pnoise(0.8, 112) > 1.9).astype(np.float64)
    base = fbm([20, 80], [0.5, 0.5], 113)
    img = colour((200, 186, 160)) * (1 + 0.03 * base[..., None])
    img = img * (1 - 0.25 * s1[..., None]) + colour((120, 98, 74)) * 0.2 * s2[..., None]
    save('counter_albedo', srgb(img))


def tex_cmu():
    """painted concrete block (fire stairs, service corridors): 3 blocks x 6
    courses per 1.2 m repeat, running bond, 1 cm mortar joints tooled concave
    and painted over, pitted block faces, roller texture, scuffs low down"""
    px = N / 1.2                               # pixels per metre
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float64)
    course = np.floor(yy / (0.2 * px))
    off = (course % 2) * 0.2 * px              # running bond: half a block
    bx = (xx + off) % (0.4 * px)
    by = yy % (0.2 * px)
    jw = 0.0095 * px / 2                        # half joint width
    dx = np.minimum(bx, 0.4 * px - bx)
    dy = np.minimum(by, 0.2 * px - by)
    d = np.minimum(dx, dy)                      # distance to the nearest joint centre line
    joint = np.clip(1 - (d - jw) / (0.004 * px), 0, 1)
    # concave tooled joint: a smooth groove
    groove = np.exp(-(d / (jw * 1.15)) ** 2)
    # per-block id for small tone differences
    bid = (np.floor((xx + off) / (0.4 * px)) % 3) * 7 + course
    tone = np.zeros_like(yy)
    r = np.random.default_rng(77)
    vals = r.normal(0, 1, 64)
    tone = vals[(bid.astype(int)) % 64]
    # block face: pits (filled partly by paint) and aggregate bumps
    pits = (pnoise(1.1, 201) > 1.55).astype(np.float64) * (1 - joint)
    bumps = fbm([1.5, 4, 12], [0.5, 0.3, 0.2], 203)
    roller = fbm([40, 120], [0.6, 0.4], 205, aniso=(0.25, 1.0))   # vertical roller marks
    paint = colour((198, 196, 186))
    img = paint * (1 + 0.011 * tone[..., None] + 0.03 * bumps[..., None] + 0.025 * roller[..., None])
    img = img * (1 - 0.22 * pits[..., None]) * (1 - 0.10 * groove[..., None])
    # scuffs and grime low on the wall are left to the shader (world space)
    save('cmu_albedo', srgb(img))
    h = -groove * 1.0 - pits * 0.35 + bumps * 0.05
    save('cmu_normal', normal_from_height(h, 5.0))


def tex_carpet_store():
    """commercial loop-pile carpet, grey-blue heather (the store prologue);
    rows of loops along u, flecks of darker and paler yarn, soft traffic wear"""
    y, x = np.mgrid[0:N, 0:N]
    rows = 0.5 + 0.5 * np.cos(2 * np.pi * y / N * 160 + 0.6 * pnoise(3, 11))
    loops = 0.5 + 0.5 * np.cos(2 * np.pi * x / N * 160 + 2.2 * pnoise(2, 12))
    pile = rows * loops
    fibre = pnoise(0.7, 13) * 0.6 + pnoise(1.6, 14) * 0.4
    r = np.random.default_rng(15)
    fleck = (r.random((N, N)) < 0.012).astype(float)
    fleck = np.real(np.fft.ifft2(np.fft.fft2(fleck) * np.exp(-(np.fft.fftfreq(N)[:, None] ** 2 + np.fft.fftfreq(N)[None, :] ** 2) * 1.5e4)))
    fleck = fleck / (fleck.max() + 1e-9)
    tone = r.choice([-1.0, 1.0], (N, N)) * 0
    wear = fbm([60, 180], [0.6, 0.4], 16)
    base = colour((86, 98, 112))
    img = base * (1 + 0.16 * (pile[..., None] - 0.25) + 0.06 * fibre[..., None] + 0.04 * wear[..., None])
    img = img * (1 - 0.35 * fleck[..., None]) + colour((150, 156, 160)) * 0.25 * np.clip(pnoise(1.0, 17) - 2.2, 0, 1)[..., None]
    save('carpet_store_albedo', srgb(img + tone[..., None]))
    h = pile * 1.0 + fibre * 0.35
    save('carpet_store_normal', normal_from_height(h, 2.2))


def tex_oak_floor():
    """oak strip flooring, boards along u: 8 boards of 15 cm per 1.2 m repeat,
    random lengths with staggered butt joints, each board its own cut of the
    grain and its own tone, hairline gaps, soft wear and finish sheen"""
    px = N / 1.2
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float64)
    bw = N // 8                                    # board width in pixels
    row = (yy // bw).astype(int)
    vin = (yy % bw) / bw                           # 0..1 across the board
    r = np.random.default_rng(311)
    # three grain fields (flat-sawn cathedrals and rift-sawn straight grain)
    grains = []
    for k in range(3):
        g = fbm([3, 10, 40], [0.25, 0.45, 0.3], 320 + k * 7, aniso=(0.025, 1.0))
        fine = pnoise(0.9, 330 + k, aniso=(0.015, 1.0))
        lines = np.sin((yy / px) * 2 * np.pi * (34 + 9 * k) + g * (3.2 + k))
        grains.append(0.55 * lines + 0.35 * g + 0.25 * fine)
    img = np.zeros((N, N, 3))
    h = np.zeros((N, N))
    board_id = np.zeros((N, N), int)
    for j in range(8):
        sel = row == j
        # butt joints: 1-2 per row in the repeat, staggered from the row above
        n_j = 1 + (r.random() < 0.6)
        joints = np.sort(r.uniform(0, N, n_j))
        # which board along the row is each pixel in (cyclic)
        xr = xx[sel]
        seg = np.searchsorted(joints, xr) % n_j
        ids = j * 4 + seg
        board_id[sel] = ids
        # joint lines
        for jx in joints:
            d = np.abs(((xx - jx + N / 2) % N) - N / 2)
            m = sel & (d < 1.2)
            h[m] -= 0.8
        # per board: grain field, grain shift, tone
        for s in range(n_j):
            m = sel & (board_id == j * 4 + s)
            gi = r.integers(0, 3)
            shift = r.integers(0, N)
            G = np.roll(grains[gi], shift, axis=1)[m]
            tone = r.normal(0, 1)
            warm = r.normal(0, 1)
            base = np.array([168.0, 124.0, 82.0]) / 255.0
            base = base * (1 + 0.07 * tone) * np.array([1 + 0.03 * warm, 1.0, 1 - 0.04 * warm])
            img[m] = base[None, :] * (1 + 0.10 * G[:, None])
    # gaps between rows (a hairline, darker where dirt collects)
    edge = np.minimum(vin, 1 - vin) * bw
    gap = np.clip(1 - (edge - 0.6) / 1.0, 0, 1)
    img *= (1 - 0.55 * gap)[..., None]
    h -= gap * 1.0
    # boards cup a little: higher in the middle
    h += 0.25 * np.sin(np.pi * vin)
    # finish wear: duller, paler paths; a few dark knots
    wear = fbm([40, 140], [0.6, 0.4], 341)
    img *= (1 + 0.04 * wear)[..., None]
    knots = np.clip(pnoise(2.2, 343, aniso=(0.25, 1.0)) - 2.6, 0, 1)
    img = img * (1 - 0.45 * knots[..., None])
    save('oak_floor_albedo', srgb(img))
    save('oak_floor_normal', normal_from_height(h + 0.04 * grains[0], 3.0))


def tex_panel():
    """1970s pre-finished wood panelling: vertical V-grooves at random
    spacing (one every 40 cm guaranteed), dark walnut print with straight
    vertical grain, a slight sheen difference between strips"""
    px = N / 1.2
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float64)
    cuts_m = [0.0, 0.11, 0.40, 0.52, 0.80, 0.97]
    cuts = np.array(cuts_m) * px
    strip = np.searchsorted(cuts, xx, side='right') - 1
    r = np.random.default_rng(411)
    grain = fbm([2, 8, 30], [0.3, 0.4, 0.3], 412, aniso=(1.0, 0.02))
    streak = pnoise(0.8, 413, aniso=(1.0, 0.012))
    flame = fbm([20, 60], [0.5, 0.5], 414, aniso=(1.0, 0.1))
    tones = r.normal(0, 1, 16)
    base = colour((104, 72, 46))
    t = tones[strip % 16]
    img = base * (1 + 0.06 * t[..., None] + 0.10 * grain[..., None] + 0.06 * streak[..., None] + 0.05 * flame[..., None])
    # darker, wider "cathedral" figure on some strips
    cath = np.sin(xx / px * 2 * np.pi * 9 + 3 * flame + 0.5 * yy / px) * (strip % 3 == 1)
    img *= (1 + 0.05 * cath)[..., None]
    # the grooves: 4 mm V, dark stained inside
    d = np.min(np.abs(((xx[..., None] - cuts[None, None, :] + N / 2) % N) - N / 2), axis=-1)
    hw = 0.002 * px
    groove = np.clip(1 - d / (hw * 1.6), 0, 1)
    img = img * (1 - 0.62 * groove[..., None])
    save('panel_albedo', srgb(img))
    h = -groove * 1.0 + 0.03 * grain
    save('panel_normal', normal_from_height(h, 4.0))


def tex_paver():
    """courtyard paving: 60 cm concrete slabs (2 x 2 per repeat), 8 mm sand
    joints with a little dark growth, exposed aggregate, weather stains"""
    px = N / 1.2
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float64)
    sx = xx % (0.6 * px)
    sy = yy % (0.6 * px)
    d = np.minimum(np.minimum(sx, 0.6 * px - sx), np.minimum(sy, 0.6 * px - sy))
    jw = 0.004 * px
    joint = np.clip(1 - (d - jw) / (0.003 * px), 0, 1)
    sid = (xx // (0.6 * px)).astype(int) + 2 * (yy // (0.6 * px)).astype(int)
    r = np.random.default_rng(511)
    tones = r.normal(0, 1, 4)
    agg = (pnoise(0.7, 512) > 1.1).astype(np.float64) * 0.6 + (pnoise(0.5, 513) > 1.6).astype(np.float64) * 0.4
    mott = fbm([6, 30, 120], [0.3, 0.4, 0.3], 514)
    stain = fbm([90, 240], [0.6, 0.4], 515)
    img = colour((158, 154, 144)) * (1 + 0.035 * tones[sid % 4][..., None] + 0.03 * mott[..., None])
    img = img * (1 - 0.12 * agg[..., None]) + colour((190, 184, 172)) * 0.06 * agg[..., None]
    img = img * (1 - 0.05 * stain[..., None])
    # joints: sand, with dark moss here and there
    moss = np.clip(pnoise(6, 516) * 0.5 + 0.3, 0, 1)
    jc = colour((110, 100, 84)) * (1 - 0.4 * moss[..., None]) + colour((52, 58, 40)) * 0.4 * moss[..., None]
    img = img * (1 - joint[..., None]) + jc * joint[..., None]
    save('paver_albedo', srgb(img))
    h = -joint * 1.0 + 0.08 * agg + 0.04 * mott
    save('paver_normal', normal_from_height(h, 3.0))


def tex_pool_tile():
    """an indoor pool: 15 cm white glazed tiles (8 x 8 per 1.2 m repeat), 3 mm
    grey grout gone darker low down, tile-to-tile tone and glaze waviness, a
    few chipped corners and hairline crazing"""
    px = N / 1.2
    t = 0.15 * px
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float64)
    sx, sy = xx % t, yy % t
    d = np.minimum(np.minimum(sx, t - sx), np.minimum(sy, t - sy))
    gw = 0.0015 * px
    grout = np.clip(1 - (d - gw) / (0.0012 * px), 0, 1)
    # the glaze rounds over at the tile edge
    edge = np.clip(1 - (d - gw) / (0.006 * px), 0, 1) * (1 - grout)
    tid = (xx // t).astype(int) + 8 * (yy // t).astype(int)
    r = np.random.default_rng(733)
    tones = r.normal(0, 1, 64)
    tint = r.normal(0, 1, (64, 3))
    wav = fbm([20, 60], [0.6, 0.4], 734)
    craze = (np.abs(pnoise(1.2, 735)) < 0.03).astype(np.float64) * (pnoise(80, 736) > 0.8)
    img = colour((226, 230, 226)) * (1 + 0.018 * tones[tid][..., None] + 0.006 * tint[tid])
    img = img * (1 + 0.012 * wav[..., None]) * (1 - 0.06 * craze[..., None])
    img = img * (1 - 0.08 * edge[..., None])
    # chipped corners: a few tiles lose a corner (the grey body shows)
    chips = np.zeros((N, N))
    for k in range(9):
        c = r.integers(0, 64)
        cx, cy = (c % 8) * t, (c // 8) * t
        ox, oy = cx + r.choice([0, t]), cy + r.choice([0, t])
        rr = (0.008 + r.random() * 0.012) * px
        dd = np.sqrt((xx - ox) ** 2 + (yy - oy) ** 2) + pnoise(2, 737 + k) * 0.002 * px
        chips = np.maximum(chips, (dd < rr).astype(np.float64))
    chips *= (1 - grout)
    img = img * (1 - chips[..., None]) + colour((150, 148, 140)) * chips[..., None]
    # grout: grey, mottled
    gm = fbm([4, 16], [0.5, 0.5], 738)
    gc = colour((128, 130, 126)) * (1 + 0.12 * gm[..., None])
    img = img * (1 - grout[..., None]) + gc * grout[..., None]
    save('pool_tile_albedo', srgb(img))
    h = -grout * 1.0 - 0.35 * edge - 0.4 * chips + 0.03 * wav
    save('pool_tile_normal', normal_from_height(h, 4.0))


def tex_carpet_tile():
    """office carpet tiles: 50 cm squares (2.4 m repeat = 4.8 x 4.8 tiles is
    not whole, so 1.5 m = 3 x 3), grey-blue loop pile laid in quarter turns
    (each tile's rows run the other way, so the floor reads as a faint
    checker), darker seams, flecks, a traffic-worn path and an old stain"""
    px = N / 1.5
    t = 0.5 * px
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float64)
    ix, iy = (xx // t).astype(int), (yy // t).astype(int)
    turn = (ix + iy) % 2
    a = np.where(turn == 0, yy, xx)
    b = np.where(turn == 0, xx, yy)
    rows = 0.5 + 0.5 * np.cos(2 * np.pi * a / N * 300 + 0.5 * pnoise(3, 901))
    loops = 0.5 + 0.5 * np.cos(2 * np.pi * b / N * 300 + 1.8 * pnoise(2, 902))
    pile = rows * loops
    fibre = pnoise(0.7, 903) * 0.6 + pnoise(1.6, 904) * 0.4
    r = np.random.default_rng(905)
    fleck = (r.random((N, N)) < 0.01).astype(float)
    fleck = np.real(np.fft.ifft2(np.fft.fft2(fleck) * np.exp(-(np.fft.fftfreq(N)[:, None] ** 2 + np.fft.fftfreq(N)[None, :] ** 2) * 1.5e4)))
    fleck = fleck / (fleck.max() + 1e-9)
    tile_tone = r.normal(0, 1, 9)[(ix % 3) + 3 * (iy % 3)]
    sx, sy = xx % t, yy % t
    d = np.minimum(np.minimum(sx, t - sx), np.minimum(sy, t - sy))
    seam = np.clip(1 - d / (0.004 * px), 0, 1)
    wear = np.clip(fbm([90, 260], [0.6, 0.4], 906) * 0.8 + 0.1, 0, 1)
    stain = np.clip(pnoise(90, 907) - 2.1, 0, 1) * 1.2
    base = colour((84, 94, 108))
    img = base * (1 + 0.14 * (pile[..., None] - 0.25) + 0.05 * fibre[..., None] + 0.035 * tile_tone[..., None]
                  + 0.05 * (turn[..., None] - 0.5))
    img = img * (1 - 0.3 * fleck[..., None])
    img = img * (1 - 0.16 * seam[..., None])
    # traffic: the pile flattens and goes a little paler and greyer
    img = img * (1 - 0.08 * wear[..., None]) + colour((120, 122, 124)) * 0.08 * wear[..., None]
    img = img * (1 - stain[..., None] * 0.35) + colour((70, 58, 44)) * 0.35 * stain[..., None]
    save('carpet_tile_albedo', srgb(img))
    h = pile * 1.0 + fibre * 0.3 - seam * 1.2
    save('carpet_tile_normal', normal_from_height(h, 2.0))


def tex_asphalt():
    """old street asphalt (4.8 m repeat): dark grey binder worn back to fine
    pale aggregate, a few long sealed cracks, a rectangular patch, a couple
    of soft oil stains"""
    px = N / 4.8
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float64)
    r = np.random.default_rng(1201)
    fine = r.random((N, N))
    grit = (fine > 0.86).astype(np.float64) * (0.5 + 0.5 * r.random((N, N)))
    stones = np.clip(pnoise(0.6, 1202) - 1.2, 0, 1) * 1.5
    mott = fbm([10, 50, 200], [0.3, 0.4, 0.3], 1204)
    img = colour((70, 70, 68)) * (1 + 0.09 * mott[..., None])
    img = img * (1 - 0.1 * grit[..., None]) + colour((150, 146, 138)) * 0.16 * grit[..., None]
    img = img * (1 - 0.2 * stones[..., None]) + colour((160, 156, 148)) * 0.2 * stones[..., None]
    # a few long cracks: one isoline of a large-scale noise, only where a
    # second noise allows it, filled with black sealer a little wider
    c = np.abs(pnoise(150, 1205) + 0.25 * pnoise(20, 1206))
    allow = np.clip(pnoise(180, 1207) * 0.8 + 0.2, 0, 1)
    crack = np.clip(1 - c / 0.012, 0, 1) * allow
    seal = np.clip(1 - c / 0.04, 0, 1) * allow
    img = img * (1 - 0.6 * seal[..., None]) + colour((22, 22, 22)) * 0.6 * seal[..., None]
    img = img * (1 - 0.35 * crack[..., None])
    # a patch: a darker, smoother rectangle with a hard edge
    x0, y0, x1, y1 = 1.3 * px, 2.6 * px, 2.5 * px, 3.5 * px
    inside = ((xx > x0) & (xx < x1) & (yy > y0) & (yy < y1)).astype(np.float64)
    img = img * (1 - 0.22 * inside[..., None]) + colour((46, 46, 46)) * 0.22 * inside[..., None]
    # oil: soft and rare
    oil = np.clip(pnoise(110, 1209) - 2.0, 0, 1) * 1.4
    img = img * (1 - 0.4 * oil[..., None])
    save('asphalt_albedo', srgb(img))
    h = 0.35 * grit + 0.5 * stones + 0.1 * mott - 1.0 * crack - 0.2 * seal + 0.15 * inside
    save('asphalt_normal', normal_from_height(h, 2.5))


def tex_wall_stretch():
    """the Level 0 paper pulled sideways (the warped room, A4): one 1.2 m
    repeat of l0_wall stretched over 2.4 m, dragged left and right by
    different amounts at different heights, smeared where it pulled hardest,
    with a few horizontal creases (kit tile 2.4 m)"""
    src = np.asarray(Image.open(os.path.join(OUT, 'l0_wall_albedo.jpg')).convert('RGB'), dtype=np.float64) / 255.0
    n = src.shape[0]
    y = np.arange(N)[:, None].astype(np.float64)
    x = np.arange(N)[None, :].astype(np.float64)
    # sideways drag by height (periodic over the repeat), and an uneven stretch along x
    yy = y / N * 2 * np.pi
    drag = 150 * np.sin(yy + 0.6) + 60 * np.sin(2 * yy + 1.9) + 22 * np.sin(5 * yy + 0.3)
    xx = x / N * 2 * np.pi
    uneven = 70 * np.sin(xx + 0.4) + 18 * np.sin(3 * xx + 2.2)
    xs = (x + drag + uneven) * (n / N)
    ys = (2 * y) % N * (n / N)
    xi = np.floor(xs).astype(int)
    fx = (xs - xi)[..., None]
    xi0, xi1 = xi % n, (xi + 1) % n
    yi = np.broadcast_to(ys.astype(int) % n, xs.shape)
    img = src[yi, xi0] * (1 - fx) + src[yi, xi1] * fx
    # where it pulled hardest the print smears: a horizontal blur weighted by the drag's slope
    pull = np.abs(np.gradient(drag[:, 0]))
    pull = (pull / pull.max())[:, None]
    blur = img.copy()
    for k in (3, 7, 13, 21):
        blur = (blur + np.roll(blur, k, 1) + np.roll(blur, -k, 1)) / 3.0
    wsm = np.clip(pull * 1.3 - 0.25, 0, 1)[..., None]
    img = img * (1 - wsm) + blur * wsm
    # creases: thin horizontal folds where the paper bunched (dark line, light lip)
    h = np.zeros((N, N))
    for (cy, w, depth, seed) in ((0.18, 2.2, 1.0, 3), (0.47, 1.6, 0.7, 5), (0.71, 2.8, 0.9, 7), (0.9, 1.4, 0.5, 9)):
        wob = pnoise(260, seed, aniso=(1.0, 0.05))[0:1, :] * 9
        d = (y - cy * N - wob)
        d = (d + N / 2) % N - N / 2
        line = np.exp(-(d / w) ** 2) * depth
        # fades out along its length
        fade = np.clip(0.55 + 0.6 * pnoise(180, seed + 1, aniso=(1.0, 0.05))[0:1, :], 0, 1)
        h -= line * fade
        img = img * (1 - 0.22 * (line * fade)[..., None]) + 0.05 * (np.exp(-((d + w * 1.6) / w) ** 2) * fade * depth)[..., None]
    # damp and age the stretched paper a little more than the rest
    blot = fbm([80, 220], [0.6, 0.4], 61)
    img *= (1 - 0.035 * np.clip(blot, 0, None)[..., None])
    save('l0_wall_stretch_albedo', srgb(img))
    lum = img.mean(-1)
    save('l0_wall_stretch_normal', normal_from_height(lum * 4.0 + h * 2.0, 1.6))


def tex_duct():
    """the inside of a galvanised rectangular duct (A5): light zinc with a
    fine spangle (crystals about 1.5 cm, each with its own sheen), the
    mill's rolling streaks along the sheet, a transverse joint every 1.2 m
    (one per repeat: a dark gap, a raised flange with sealant either side,
    bolts), lengthwise lock-seam lines, dust in the low band and a few rust
    tears from the joint (kit tile 1.2 m; u along the duct)"""
    px = N / 1.2
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float64)
    r = np.random.default_rng(601)
    # spangle: a jittered-grid Voronoi, 9 neighbour cells per pixel
    cell = 0.015 * px
    G = int(round(N / cell))
    cell = N / G
    jx, jy = r.uniform(0.1, 0.9, (G, G)), r.uniform(0.1, 0.9, (G, G))
    tone = r.normal(0, 1, (G, G))
    ang = r.uniform(0, 2 * np.pi, (G, G))
    gi, gj = (xx // cell).astype(int), (yy // cell).astype(int)
    best = np.full((N, N), 1e9)
    lab_i, lab_j = np.zeros((N, N), int), np.zeros((N, N), int)
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            ci, cj = (gi + di) % G, (gj + dj) % G
            sx_ = (gi + di + jx[cj, ci]) * cell
            sy_ = (gj + dj + jy[cj, ci]) * cell
            d = (xx - sx_) ** 2 + (yy - sy_) ** 2
            m = d < best
            best[m] = d[m]
            lab_i[m], lab_j[m] = ci[m], cj[m]
    cx_ = (lab_i + jx[lab_j, lab_i]) * cell
    cy_ = (lab_j + jy[lab_j, lab_i]) * cell
    a_ = ang[lab_j, lab_i]
    sheen = ((xx - cx_) * np.cos(a_) + (yy - cy_) * np.sin(a_)) / cell
    sheen = np.clip(sheen, -1, 1)
    spang = 0.6 * tone[lab_j, lab_i] + 0.4 * sheen
    streak = pnoise(6, 602, aniso=(14.0, 1.0))
    mott = fbm([40, 120], [0.6, 0.4], 604)
    base = colour((164, 168, 168))
    img = base * (1 + 0.028 * spang[..., None] + 0.035 * streak[..., None] + 0.03 * mott[..., None])
    # the transverse joint at u = 0
    sx = np.minimum(xx, N - xx)
    gap = np.exp(-((sx - 0.002 * px) / (0.0022 * px)) ** 2)
    flange = np.exp(-((sx - 0.011 * px) / (0.006 * px)) ** 4)
    sealant = np.exp(-((sx - 0.024 * px) / (0.007 * px)) ** 2)
    img = img * (1 - 0.55 * gap[..., None])
    img = img * (1 - 0.08 * flange[..., None]) + colour((190, 192, 190)) * 0.1 * flange[..., None]
    img = img * (1 - 0.22 * sealant[..., None]) + colour((120, 116, 104)) * 0.12 * sealant[..., None]
    # bolts through the flange, 4 per repeat across
    bolt = np.zeros((N, N))
    for v in (0.12, 0.37, 0.62, 0.87):
        d = np.hypot(sx - 0.011 * px, np.abs(((yy / N - v + 0.5) % 1.0) - 0.5) * N)
        bolt = np.maximum(bolt, np.clip(1 - d / (0.0045 * px), 0, 1))
    img = img * (1 - 0.35 * bolt[..., None]) + colour((96, 96, 92)) * 0.3 * bolt[..., None]
    # lengthwise lock seams at v = 0.3 and 0.9 of the repeat
    ls_all = np.zeros((N, N))
    for v in (0.3, 0.9):
        d = np.abs(((yy / N - v + 0.5) % 1.0) - 0.5) * N
        ls = np.exp(-(d / (0.0022 * px)) ** 2)
        ls_all += ls
        img = img * (1 - 0.32 * ls[..., None])
    # dust and grime
    dust = np.clip(fbm([20, 70, 200], [0.3, 0.4, 0.3], 603) * 0.6 + 0.3, 0, 1)
    img = img * (1 - 0.22 * dust[..., None]) + colour((118, 108, 90)) * 0.14 * dust[..., None]
    # rust tears running from the joint
    rust = np.zeros((N, N))
    for k in range(5):
        y0 = r.uniform(0, N)
        w = r.uniform(0.004, 0.01) * px
        L = r.uniform(0.05, 0.18) * px
        dy = np.abs(((yy - y0 + N / 2) % N) - N / 2)
        rust += np.exp(-(dy / w) ** 2) * np.clip(1 - (sx - 0.02 * px) / L, 0, 1) * (sx > 0.016 * px)
    rust = np.clip(rust, 0, 1)
    img = img * (1 - 0.5 * rust[..., None]) + colour((120, 62, 30)) * 0.5 * rust[..., None]
    save('duct_albedo', srgb(img))
    h = -gap * 1.4 + flange * 0.9 + bolt * 0.6 - ls_all * 0.5 + 0.03 * spang + 0.04 * streak
    save('duct_normal', normal_from_height(h, 2.0))


def tex_brick():
    """common red-brown brick in stretcher bond with grey mortar, laid
    rough and never cleaned: smears of mortar, some chipped arrises
    (kit tile 0.9 m = 4 bricks x 12 courses)"""
    px = N / 0.9
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float64)
    ch = 0.075 * px                 # course height (65 mm brick + 10 mm joint)
    bl = 0.225 * px                 # brick + joint length
    row = (yy // ch).astype(int)
    off = (row % 2) * bl / 2
    bx = ((xx + off) // bl).astype(int)
    lx = (xx + off) % bl
    ly = yy % ch
    jw = 0.01 * px
    jx = np.minimum(lx, bl - lx)
    jy = np.minimum(ly, ch - ly)
    wob = pnoise(3, 701) * 0.0015 * px
    joint = np.clip(1 - (np.minimum(jx, jy) + wob - jw / 2) / (0.002 * px), 0, 1)
    r = np.random.default_rng(702)
    ids = (row * 53 + bx * 17) % 997
    tone = r.normal(0, 1, 997)[ids]
    hue = r.normal(0, 1, 997)[(ids * 7) % 997]
    base = colour((122, 66, 50)) * (1 + 0.12 * tone[..., None])
    base = base + colour((30, 10, -4)) * 0.25 * hue[..., None]
    pit = (pnoise(0.8, 703) > 1.5).astype(np.float64)
    sand = fbm([1.2, 4, 14], [0.4, 0.35, 0.25], 704)
    img = base * (1 + 0.06 * sand[..., None]) * (1 - 0.25 * pit[..., None])
    # mortar, smeared onto the bricks in places
    smear = np.clip(fbm([12, 40], [0.6, 0.4], 705) * 0.7 - 0.25, 0, 1) * np.clip(1 - np.minimum(jx, jy) / (0.03 * px), 0, 1)
    mortar = colour((150, 146, 136)) * (1 + 0.05 * sand[..., None])
    m = np.clip(joint + smear * 0.7, 0, 1)
    img = img * (1 - m[..., None]) + mortar * m[..., None]
    grime = np.clip(fbm([60, 200], [0.5, 0.5], 706) * 0.5 + 0.3, 0, 1)
    img = img * (1 - 0.15 * grime[..., None])
    save('brick_albedo', srgb(img))
    h = -joint * 1.0 + 0.1 * sand - 0.4 * pit
    save('brick_normal', normal_from_height(h, 3.0))


ALL = {
    'carpet_tile': tex_carpet_tile, 'asphalt': tex_asphalt,
    'wall_stripe': tex_wall_stripe, 'white_wall': tex_white_wall, 'lino': tex_lino, 'vct': tex_vct,
    'wood': tex_wood, 'laminate': tex_laminate, 'counter': tex_counter, 'cmu': tex_cmu,
    'carpet_store': tex_carpet_store, 'oak_floor': tex_oak_floor, 'panel': tex_panel, 'paver': tex_paver,
    'pool_tile': tex_pool_tile, 'wall_stretch': tex_wall_stretch, 'duct': tex_duct, 'brick': tex_brick,
}

if __name__ == '__main__':
    names = sys.argv[1:] or list(ALL)
    for n in names:
        ALL[n]()
