#!/usr/bin/env python3
"""
Shared helpers for the A4 props (the pits, the offices, the red street, the warped room):
cubicle_panel, cubicle_post, desk_phone, whiteboard, plank, plank_snap, suitcase,
plastic_chair, house_facade, street_lamp, mailbox, water_cooler, office_plant, copier,
wastebin, vent_grille, carpet_hill. Built on props_lib (L), props_lib_cellar (LC) and
props_lib_house (LH); nothing here changes them.

The file has two halves:

* artwork, drawn with Pillow + numpy by the system python3 (Blender's Python has no PIL);
  the builders run this file as a subprocess (art()):

    python3 tools/blender/props/props_lib_a4.py keypad OUT.jpg        # desk phone key legends
    python3 tools/blender/props/props_lib_a4.py house_number OUT.jpg  # facade number plate
    python3 tools/blender/props/props_lib_a4.py board_ghost OUT.jpg   # whiteboard ghosting
    python3 tools/blender/props/props_lib_a4.py mailbox_number OUT.jpg  # stick-on digits

  keypad (960 x 448): 6 x 4 cells of 160 x 112 px (cell k: column k % 6, row k // 6 from
    the top), one per key top: 1-9 * 0 # with the old letter groups, HOLD XFER CONF RDL,
    four line keys, a typed extension card, a made-up maker's mark ("BRENHOLD"); v up.
  house_number (320 x 128): black enamel plate, cream border and the number 1418.
  board_ghost (1024 x 675 = the 1.76 x 1.16 m writing area): off-white melamine with the
    ghosts of old wiped writing (faint words, boxes, arrows, eraser swirls, residue in the
    corners). Stored upside down (row 0 = the board's top), because the board's UVs are
    flipped so that three.js sees v going up (see whiteboard).
  mailbox_number (512 x 192): four stick-on gold digit tiles 1 4 2 6, 128 px each.

* Blender helpers (imported by the builders): materials (plastics, galvanised steel,
  weathered pine, twisted rope), the scaffold board shared by plank and plank_snap, rope
  sweeps with a lay attribute, booleans, per-material planar UVs.
Deterministic (fixed seeds). No real makers, logos or products.
"""
import math
import os
import subprocess
import sys

FONT_B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FONT_R = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONT_T = '/usr/share/fonts/truetype/freefont/FreeMono.ttf'

# keypad sheet layout (shared with prop_desk_phone)
KEY_COLS, KEY_ROWS, KEY_CW, KEY_CH = 6, 4, 160, 112
KEYS = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '*', '0', '#', 'HOLD', 'XFER', 'CONF', 'RDL',
        'L1', 'L2', 'L3', 'L4', 'CARD', 'MARK']
LETTERS = {'2': 'ABC', '3': 'DEF', '4': 'GHI', '5': 'JKL', '6': 'MNO', '7': 'PRS', '8': 'TUV', '9': 'WXY',
           '0': 'OPER'}


def key_cell(name):
    """(u0, v0, u1, v1) of a key's cell in the keypad sheet (Blender v up)"""
    k = KEYS.index(name)
    c, r = k % KEY_COLS, k // KEY_COLS
    return (c / KEY_COLS, 1.0 - (r + 1) / KEY_ROWS, (c + 1) / KEY_COLS, 1.0 - r / KEY_ROWS)


# =============================================================================
# artwork (system python3 + Pillow)
# =============================================================================
def _font(path, size):
    from PIL import ImageFont
    return ImageFont.truetype(path, size)


def keypad(path):
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    S = 2
    W, H = KEY_COLS * KEY_CW * S, KEY_ROWS * KEY_CH * S
    im = Image.new('RGB', (W, H), (0, 0, 0))
    dr = ImageDraw.Draw(im)
    ink = (38, 37, 36)
    rng = np.random.default_rng(4)
    for k, name in enumerate(KEYS):
        c, r = k % KEY_COLS, k // KEY_COLS
        x0, y0 = c * KEY_CW * S, r * KEY_CH * S
        w, h = KEY_CW * S, KEY_CH * S
        cx = x0 + w // 2
        if name in ('CARD', 'MARK'):
            bg = (224, 218, 200) if name == 'CARD' else (196, 185, 160)
        elif name in ('HOLD', 'XFER', 'CONF', 'RDL'):
            bg = (150, 146, 138)
        elif name.startswith('L'):
            bg = (120, 118, 114)
        else:
            bg = (221, 215, 200)
        dr.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], fill=bg)
        if name in LETTERS or (len(name) == 1):
            f = _font(FONT_B, int(h * 0.50))
            dy = -int(h * 0.10) if name in LETTERS else 0
            dr.text((cx, y0 + h // 2 + dy), name, font=f, fill=ink, anchor='mm')
            if name in LETTERS:
                f2 = _font(FONT_R, int(h * 0.19))
                dr.text((cx, y0 + int(h * 0.80)), LETTERS[name], font=f2, fill=ink, anchor='mm')
        elif name in ('HOLD', 'XFER', 'CONF', 'RDL'):
            f = _font(FONT_B, int(h * 0.30))
            dr.text((cx, y0 + h // 2), name, font=f, fill=(238, 234, 224), anchor='mm')
        elif name.startswith('L'):
            f = _font(FONT_B, int(h * 0.34))
            dr.text((cx - int(w * 0.12), y0 + h // 2), name[1], font=f, fill=(230, 228, 222), anchor='mm')
            # the line key's little lamp window
            dr.rectangle([cx + int(w * 0.12), y0 + int(h * 0.32), cx + int(w * 0.32), y0 + int(h * 0.68)],
                         fill=(40, 40, 38))
        elif name == 'CARD':
            # typed extension card under the clear window, ruled line, a pencilled correction
            dr.line([x0 + int(w * 0.08), y0 + int(h * 0.70), x0 + int(w * 0.92), y0 + int(h * 0.70)],
                    fill=(170, 150, 150), width=S * 2)
            f = _font(FONT_T, int(h * 0.24))
            dr.text((cx, y0 + int(h * 0.48)), 'EXT 2417', font=f, fill=(52, 50, 70), anchor='mm')
            dr.line([x0 + int(w * 0.70), y0 + int(h * 0.30), x0 + int(w * 0.84), y0 + int(h * 0.50)],
                    fill=(120, 120, 124), width=S * 2)
        elif name == 'MARK':
            f = _font(FONT_B, int(h * 0.19))
            dr.text((cx, y0 + int(h * 0.42)), 'BRENHOLD', font=f, fill=(92, 84, 70), anchor='mm')
            f2 = _font(FONT_R, int(h * 0.16))
            dr.text((cx, y0 + int(h * 0.70)), 'S 412', font=f2, fill=(92, 84, 70), anchor='mm')
    im = im.filter(ImageFilter.GaussianBlur(0.6 * S))
    im = im.resize((W // S, H // S), Image.LANCZOS)
    # print wear: the legends of the most used keys rubbed thin in the middle
    a = np.asarray(im, np.float32)
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32)
    for name in ('1', '2', '5', '0', '9', 'HOLD'):
        k = KEYS.index(name)
        cx = (k % KEY_COLS + 0.5) * KEY_CW + rng.uniform(-12, 12)
        cy = (k // KEY_COLS + 0.45) * KEY_CH + rng.uniform(-8, 8)
        bg = a[int((k // KEY_COLS) * KEY_CH + 4), int((k % KEY_COLS) * KEY_CW + 4)]
        f = np.exp(-(((xx - cx) / 26.0) ** 2 + ((yy - cy) / 20.0) ** 2)) * rng.uniform(0.35, 0.6)
        a = a * (1 - f[..., None]) + bg[None, None, :] * f[..., None]
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(path, quality=93)


def house_number(path):
    from PIL import Image, ImageDraw, ImageFilter
    S = 2
    W, H = 320 * S, 128 * S
    im = Image.new('RGB', (W, H), (24, 24, 22))
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle([5 * S, 5 * S, W - 6 * S, H - 6 * S], radius=10 * S, outline=(214, 204, 170), width=4 * S)
    f = _font(FONT_B, int(H * 0.62))
    dr.text((W // 2, H // 2 + 2 * S), '1418', font=f, fill=(222, 212, 178), anchor='mm')
    im = im.filter(ImageFilter.GaussianBlur(0.5 * S)).resize((W // S, H // S), Image.LANCZOS)
    im.save(path, quality=93)


def board_ghost(path, W=1024, H=675, seed=31):
    """off-white melamine with the ghosts of old wiped writing"""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    rng = np.random.default_rng(seed)
    S = 2
    w, h = W * S, H * S
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    base = np.array([234, 234, 228], np.float32)
    # slight blotchiness and a greyer bottom (eraser dust settles toward the tray)
    blot = np.zeros((H, W), np.float32)
    for k in range(5):
        f = 2 ** k
        g = rng.normal(size=(H // (64 // f) + 2, W // (64 // f) + 2)).astype(np.float32)
        gi = np.array(Image.fromarray(g).resize((W, H), Image.BICUBIC))
        blot += gi / (1.6 ** k)
    img = base[None, None, :] - blot[..., None] * 0.9
    img -= ((yy / H) ** 3)[..., None] * np.array([10, 9, 7], np.float32)
    # ghost layer (drawn dark on white, later multiplied in at a few percent)
    gl = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(gl)
    # words in lines (old meeting notes), several blocks
    letters = 'abcdefghiklmnoprstuvwy'
    for blk in range(6):
        bx, by = rng.uniform(0.04, 0.65) * w, rng.uniform(0.06, 0.78) * h
        size = int(rng.uniform(26, 44) * S)
        f = _font(FONT_R if rng.random() < 0.6 else FONT_B, size)
        for ln in range(int(rng.integers(2, 6))):
            x = bx + rng.uniform(-10, 10) * S
            y = by + ln * size * 1.35
            for wd in range(int(rng.integers(2, 6))):
                word = ''.join(rng.choice(list(letters)) for _ in range(int(rng.integers(2, 8))))
                if rng.random() < 0.15:
                    word = word.upper()
                val = int(rng.uniform(70, 255))
                d.text((x, y), word, font=f, fill=val)
                x += (len(word) * 0.55 + 0.8) * size
                if x > w * 0.97:
                    break
    # boxes, arrows, an underline, a circled number
    for k in range(5):
        x0, y0 = rng.uniform(0.05, 0.7) * w, rng.uniform(0.05, 0.7) * h
        x1, y1 = x0 + rng.uniform(0.1, 0.3) * w, y0 + rng.uniform(0.1, 0.25) * h
        d.line([(x0, y0), (x1 + rng.normal() * 8, y0 + rng.normal() * 6), (x1, y1), (x0 + rng.normal() * 8, y1),
                (x0, y0)], fill=int(rng.uniform(90, 200)), width=int(5 * S))
    for k in range(4):
        x0, y0 = rng.uniform(0.1, 0.8) * w, rng.uniform(0.1, 0.85) * h
        a = rng.uniform(0, 2 * math.pi)
        L_ = rng.uniform(0.08, 0.2) * w
        x1, y1 = x0 + math.cos(a) * L_, y0 + math.sin(a) * L_ * 0.6
        d.line([(x0, y0), (x1, y1)], fill=int(rng.uniform(90, 200)), width=int(5 * S))
        for s_ in (-1, 1):
            b = a + math.pi + s_ * 0.45
            d.line([(x1, y1), (x1 + math.cos(b) * 30 * S, y1 + math.sin(b) * 30 * S)], fill=160, width=int(5 * S))
    for k in range(3):
        cx, cy, r = rng.uniform(0.1, 0.9) * w, rng.uniform(0.1, 0.9) * h, rng.uniform(25, 50) * S
        d.ellipse([cx - r, cy - r * 0.8, cx + r, cy + r * 0.8], outline=150, width=int(4 * S))
    gl = gl.filter(ImageFilter.GaussianBlur(2.2 * S)).resize((W, H), Image.LANCZOS)
    g = np.asarray(gl, np.float32) / 255.0
    # wiped: broken up by the eraser's swirls (only fragments survive)
    sw = np.zeros((H, W), np.float32)
    for k in range(90):
        cx, cy = rng.uniform(0, W), rng.uniform(0, H)
        r = rng.uniform(40, 160)
        ang = np.arctan2((yy - cy) * 1.3, xx - cx)
        a0, span = rng.uniform(-math.pi, math.pi), rng.uniform(0.8, 2.6)
        arc = np.clip(1.0 - np.abs(((ang - a0 + math.pi) % (2 * math.pi)) - math.pi) / (span / 2), 0, 1)
        ring = np.abs(np.hypot(xx - cx, (yy - cy) * 1.3) - r)
        sw = np.maximum(sw, np.clip(1.0 - ring / rng.uniform(10, 30), 0, 1) * arc * rng.uniform(0.3, 1.0))
    keep = np.clip(0.35 + 0.65 * (blot * 0.5 + 0.5) - sw * 0.5, 0, 1)
    ghost = g * keep
    tint = np.array([60, 62, 52], np.float32)          # dark blue-grey-green residue
    img = img * (1 - ghost[..., None] * 0.13) + tint[None, None, :] * (ghost[..., None] * 0.13)
    # eraser swirl marks themselves (a faint grey sheen), heavier residue in the corners
    img -= sw[..., None] * np.array([4.0, 4.0, 3.5], np.float32)
    corner = np.exp(-((np.minimum(xx, W - xx) / 30.0) ** 2)) * np.exp(-((np.minimum(yy, H - yy) / 30.0) ** 2))
    img -= corner[..., None] * 16.0
    edge = np.exp(-np.minimum(np.minimum(xx, W - xx), np.minimum(yy, H - yy)) / 6.0)
    img -= edge[..., None] * 10.0
    img = np.clip(img, 0, 255).astype(np.uint8)
    # row 0 of the file = the board's top in Blender's (flipped) UVs: store it upside down
    Image.fromarray(img[::-1]).save(path, quality=92)


def mailbox_number(path):
    """four stick-on reflective digit tiles, 128 x 192 px each, left to right 1 4 2 6
    (gold foil, black digit and border; sun-faded, scratched, a corner lifting on each)"""
    from PIL import Image, ImageDraw, ImageFilter
    import numpy as np
    S = 2
    TW, TH = 128 * S, 192 * S
    im = Image.new('RGB', (TW * 4, TH), (38, 36, 33))
    dr = ImageDraw.Draw(im)
    f = _font(FONT_B, int(TH * 0.70))
    for k, d in enumerate('1426'):
        x0 = k * TW
        dr.rectangle([x0 + 2 * S, 2 * S, x0 + TW - 3 * S, TH - 3 * S], fill=(198, 162, 66))
        dr.rectangle([x0 + 9 * S, 9 * S, x0 + TW - 10 * S, TH - 10 * S], outline=(28, 26, 22), width=4 * S)
        dr.text((x0 + TW // 2, TH // 2 + 6 * S), d, font=f, fill=(26, 24, 21), anchor='mm')
    im = im.filter(ImageFilter.GaussianBlur(0.6 * S)).resize((TW * 4 // S, TH // S), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    H, W = a.shape[:2]
    rng = np.random.default_rng(11)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    gold = (a[..., 0] - a[..., 2]) > 60
    # sun fade (stronger at the top), grime from below, fine noise
    fade = 0.25 + 0.2 * (1.0 - yy / H)
    a = np.where(gold[..., None], a * (1 - fade[..., None]) + np.array([182, 166, 128]) * fade[..., None], a)
    a *= (1.0 - 0.18 * (yy / H) ** 3)[..., None]
    a += rng.normal(0, 5, (H, W))[..., None]
    # scratches
    for _ in range(26):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        ang, ln = rng.uniform(-0.6, 0.6), rng.uniform(6, 30)
        for t in np.linspace(0, ln, int(ln * 2)):
            px, py = int(x + t * math.cos(ang)), int(y + t * math.sin(ang))
            if 0 <= px < W and 0 <= py < H:
                a[py, px] = a[py, px] * 0.6 + 0.4 * np.array([210, 200, 170])
    # a lifted corner per tile: the box's dark paint shows, with a pale curled edge
    for k in range(4):
        cx = k * 128 + (1 if k % 2 else 126)
        cy = 190 if k != 2 else 1
        r = rng.uniform(12, 18)
        d = np.abs(xx - cx) + np.abs(yy - cy)
        inside = (xx >= k * 128) & (xx < k * 128 + 128)
        a[(d < r) & inside] = np.array([38, 36, 33])
        a[(d >= r) & (d < r + 2.5) & inside] = np.array([215, 205, 170])
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(path, quality=93)


ART = {'keypad': keypad, 'house_number': house_number, 'board_ghost': board_ghost, 'mailbox_number': mailbox_number}

if __name__ == '__main__':
    ART[sys.argv[1]](sys.argv[2])
    sys.exit(0)

# =============================================================================
# Blender helpers
# =============================================================================
import bmesh  # noqa: E402
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import props_lib as L  # noqa: E402
import props_lib_cellar as LC  # noqa: E402
import props_lib_house as LH  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROPE_RED = '#a3171b'          # rope_spool's red polypropylene


def art(kind, fname):
    """draw a texture with this file (system python3 + Pillow) into the prop's scratch dir"""
    path = os.path.join(L.WORK, fname)
    subprocess.run(['python3', '-I', os.path.join(HERE, 'props_lib_a4.py'), kind, path], check=True)
    img = bpy.data.images.load(path, check_existing=False)
    img.name = os.path.splitext(fname)[0]
    return img


# =============================================================================
# materials
# =============================================================================
def lerp(nb, f, a, b):
    """scalar a + (b - a) * f with math nodes (NB.mix is an RGBA mix that clamps to 0..1)"""
    return nb.add(a, nb.mul(nb.sub(b, a), f))


def dust(amount=0.45, scale=9.0, col='#a29c90', nz0=0.6, nz1=0.95):
    return (LC.dust_mask(amount, scale=scale, nz0=nz0, nz1=nz1), col)


def plastic(name, color, rough=0.45, *, grime='#5f5648', mottle=0.12, mottle_scale=6.0, cav_dist=0.02,
            cav_amt=0.55, floor_h=0.0, floor_amt=0.4, chip=None, chip_thresh=0.6, speckle=0.25, streak=0.0,
            dust_amt=0.4, extra=(), seed=0.0, metal=0.0):
    """moulded / painted plastic with yellowing mottle, grime in cavities, dust on top"""
    m = L.material(name, color, rough=rough, metal=metal)
    ex = list(extra)
    if dust_amt:
        ex.append(dust(dust_amt))
    L.wear(m, mottle=mottle, mottle_scale=mottle_scale, grime=grime, cav_dist=cav_dist, cav_amt=cav_amt,
           floor_h=floor_h, floor_amt=floor_amt, chip=chip, chip_edge=0.003, chip_amt=1.0, chip_thresh=chip_thresh,
           speckle=speckle, streak=streak, seed=seed, extra=ex)
    return m


def galvanised(name, rough=0.5, *, rust_h=0.0, streak=0.3, white_rust=0.5, seed=0.0, extra=(), dust_amt=0.3,
               spangle=45.0, base='#a4a7a4'):
    """hot-dip galvanised steel: zinc spangle (crystals of slightly different sheen),
    dark weathering streaks, white-rust speckle, optional rust near the ground"""
    m = L.material(name, base, rough=rough, metal=0.85)
    nb = L.NB(m)
    pos = nb.geom('Position')
    vor = nb.new('ShaderNodeTexVoronoi', feature='F1')
    nb._in(vor.inputs['Vector'], pos)
    vor.inputs['Scale'].default_value = spangle
    cell = LC.lum(nb, vor.outputs['Color'])
    c = nb.mix(nb.mul(nb.remap(cell, 0.15, 0.85), 0.45), base, '#7d817f')
    ex = [(lambda nb_, p_: nb_.mul(nb_.remap(nb_.noise(p_, scale=70.0, detail=2.0), 0.68, 0.74), white_rust),
           '#d4d6cf')]
    if rust_h > 0:
        ex.append((LC.floor_rust_mask(h=rust_h, amount=0.9, scale=22.0, thresh=0.5), '#6e4426'))
    if dust_amt:
        ex.append(dust(dust_amt, col='#9b958a'))
    L.wear(m, base=c, mottle=0.18, mottle_scale=3.0, grime='#4b4a44', cav_dist=0.03, cav_amt=0.5,
           floor_h=0.0, speckle=0.3, streak=streak, seed=seed, extra=ex + list(extra))
    return m


def painted_metal(name, color, rough=0.5, *, chip='#5d5a52', chip_thresh=0.58, rust=True, grime='#4a463e',
                  floor_h=0.0, streak=0.15, extra=(), seed=0.0, dust_amt=0.4, metal=0.1):
    m = L.material(name, color, rough=rough, metal=metal)
    ex = list(extra)
    if rust:
        ex.append((LC.rust_spots_mask(scale=14.0, thresh=0.7, amount=0.8), '#7a4826'))
    if dust_amt:
        ex.append(dust(dust_amt))
    L.wear(m, mottle=0.14, mottle_scale=4.0, grime=grime, cav_dist=0.02, cav_amt=0.55, floor_h=floor_h,
           floor_amt=0.45, chip=chip, chip_edge=0.003, chip_amt=1.0, chip_scale=40.0, chip_thresh=chip_thresh,
           speckle=0.3, streak=streak, seed=seed, extra=ex)
    return m


def brass(name, rough=0.32, seed=0.0):
    m = L.material(name, '#b08a46', rough=rough, metal=1.0)
    L.wear(m, mottle=0.4, mottle_scale=40.0, grime='#3a2c18', cav_dist=0.006, cav_amt=0.8, speckle=0.45,
           streak=0.1, seed=seed)
    return m


def chrome(name, rough=0.2, seed=0.0):
    m = L.material(name, '#c6c6c1', rough=rough, metal=1.0)
    L.wear(m, mottle=0.3, mottle_scale=60.0, grime='#4b463d', cav_dist=0.006, cav_amt=0.6, speckle=0.4, seed=seed)
    return m


def rubber(name, color='#1b1b1a', rough=0.85):
    m = L.material(name, color, rough=rough)
    L.wear(m, mottle=0.2, mottle_scale=30.0, grime='#4a453c', cav_dist=0.01, cav_amt=0.3, speckle=0.2,
           extra=[dust(0.35, col='#77736a')])
    return m


# =============================================================================
# rope (sweep + lay attribute) and its material
# =============================================================================
def rope(pts, r, mat, sides=6, fillet=0.0, fillet_segs=3, name='rope', caps=True, radius_fn=None):
    """swept rope with a corner attribute 'rope_tc' = (metres along it, turns around it, 0) used
    by rope_material() for the three-strand lay. Returns the object."""
    ob = L.sweep(pts, r, sides=sides, mat=mat, caps=caps, fillet=fillet, fillet_segs=fillet_segs, name=name,
                 sharp=80, radius_fn=radius_fn)
    me = ob.data
    nring = len(me.vertices) // sides
    cen = [sum((me.vertices[i * sides + k].co for k in range(sides)), Vector()) / sides for i in range(nring)]
    s = [0.0]
    for i in range(1, nring):
        s.append(s[-1] + (cen[i] - cen[i - 1]).length)
    a = me.attributes.new('rope_tc', 'FLOAT_VECTOR', 'CORNER')
    vals = [0.0] * (len(me.loops) * 3)
    for p in me.polygons:
        ks = [me.loops[li].vertex_index % sides for li in p.loop_indices]
        wrap = len(p.loop_indices) == 4 and (sides - 1) in ks and 0 in ks
        for li in p.loop_indices:
            vi = me.loops[li].vertex_index
            i, k = vi // sides, vi % sides
            if len(p.loop_indices) != 4:             # end caps
                vals[li * 3:li * 3 + 3] = (s[min(i, nring - 1)], 0.25, 0.0)
                continue
            t = k / sides
            if wrap and k == 0:
                t = 1.0
            vals[li * 3:li * 3 + 3] = (s[i], t, 0.0)
    a.data.foreach_set('vector', vals)
    return ob


def rope_material(name, color=ROPE_RED, rough=0.75, lay=0.026, dark='#4a0709', dirt=0.3, dust_amt=0.3,
                  extra=()):
    """three-strand twisted rope from the 'rope_tc' attribute: helical strand grooves,
    fibre streaks along each strand, dirt"""
    m = L.material(name, color, rough=rough)
    nb = L.NB(m)
    tc = nb.xyz(LH.attr(nb, 'rope_tc'))
    s, t = tc[0], tc[1]
    ph = nb.add(nb.mul(s, 3.0 / lay), nb.mul(t, 3.0))           # 3 strands
    f = nb.math('FRACT', ph)
    groove = nb.remap(nb.math('ABSOLUTE', nb.sub(f, 0.5)), 0.34, 0.5)
    fib = nb.math('FRACT', nb.add(nb.mul(s, 9.0 / lay), nb.mul(t, -14.0)))
    fibm = nb.mul(nb.remap(nb.math('ABSOLUTE', nb.sub(fib, 0.5)), 0.3, 0.5), 0.35)
    c = nb.mix(fibm, color, '#c33a33')
    c = nb.mix(nb.mul(groove, 0.8), c, dark)
    ex = list(extra)
    if dust_amt:
        ex.append(dust(dust_amt, col='#8d7a6c'))
    L.wear(m, base=c, mottle=0.2, mottle_scale=20.0, grime='#3a1a12', cav_dist=0.012, cav_amt=0.6, speckle=dirt,
           extra=ex)
    return m


# =============================================================================
# geometry helpers
# =============================================================================
def boolean(ob, cutter, op='DIFFERENCE', transfer=True, sharp=35.0, clear=True):
    """apply ob's modifiers, then an exact boolean with `cutter` (kept); TRANSFER puts the
    cutter's material on the new faces. Clears custom normals (long triangles shade flat)."""
    L.apply_mods(ob)
    m = ob.modifiers.new('bool', 'BOOLEAN')
    m.operation = op
    m.solver = 'EXACT'
    m.object = cutter
    if transfer:
        m.material_mode = 'TRANSFER'
    L.apply_mods(ob)
    if clear:
        with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob],
                                       selected_editable_objects=[ob]):
            bpy.ops.mesh.customdata_custom_splitnormals_clear()
        L.smooth(ob, sharp)
    return ob


def uv_by_material(ob, mat_name, fn):
    """UVMap of the loops of faces using material `mat_name` = fn(world co) -> (u, v)
    (call on a joined object; keep_uv materials keep them through the atlas)"""
    me = ob.data
    if not me.uv_layers:
        me.uv_layers.new(name='UVMap')
    me.uv_layers[0].name = 'UVMap'
    uvl = me.uv_layers['UVMap']
    names = [s.material.name if s.material else '' for s in ob.material_slots]
    mw = ob.matrix_world
    for p in me.polygons:
        if names[p.material_index] != mat_name:
            continue
        for li in p.loop_indices:
            co = mw @ me.vertices[me.loops[li].vertex_index].co
            uvl.data[li].uv = fn(co)


def corner_attr(ob, name, fn):
    """FLOAT_VECTOR corner attribute = fn(polygon, local co) -> 3-tuple (bake-time lookups)"""
    return LH.set_corner_vec(ob, name, fn)


def bake_world(ob):
    """apply modifiers and transform (ob's mesh in world space, identity matrix)"""
    L.apply_mods(ob)
    L.bake_xform(ob)
    return ob


def tube_path(p0, p1, n):
    p0, p1 = Vector(p0), Vector(p1)
    return [p0.lerp(p1, i / n) for i in range(n + 1)]


def merge_close(ob, dist=1e-5):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=dist)
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
    return ob


def solidify(ob, thick, offset=-1.0, even=True, rim=True):
    m = ob.modifiers.new('solid', 'SOLIDIFY')
    m.thickness = thick
    m.offset = offset
    m.use_even_offset = even
    m.use_rim = rim
    m.use_quality_normals = True
    L.apply_mods(ob)
    return ob


def subdivide(ob, levels=1, simple=False):
    m = ob.modifiers.new('sub', 'SUBSURF')
    m.levels = levels
    m.render_levels = levels
    if simple:
        m.subdivision_type = 'SIMPLE'
    L.apply_mods(ob)
    return ob


# =============================================================================
# scaffold board (plank, plank_snap)
# =============================================================================
BOARD_L, BOARD_W, BOARD_T = 2.40, 0.225, 0.038


def board_materials():
    """weathered pine scaffold board (grain along X, silvered, dirty boot prints, mud,
    paint and plaster flecks) + galvanised end bands + nail heads"""
    wood = L.material('plank_wood', '#7d6a52', rough=0.84)
    nb = L.NB(wood)
    pos = nb.geom('Position')
    x, y, z = nb.xyz(pos)
    # grain: wavy growth rings along X (flat-sawn: wide cathedral figure on the faces)
    wn = nb.noise(pos, scale=3.0, detail=2.0)
    v = nb.new('ShaderNodeCombineXYZ')
    nb._in(v.inputs[0], nb.mul(x, 0.9))
    nb._in(v.inputs[1], nb.add(nb.mul(y, 26.0), nb.mul(wn, 1.5)))
    nb._in(v.inputs[2], nb.mul(z, 26.0))
    rings = nb.wave(v.outputs[0], scale=2.2, distort=9.0, detail=4.0, direction='Y')
    late = nb.remap(rings, 0.5, 0.95)
    c = nb.mix(nb.mul(late, 0.6), '#8a765b', '#4f4134')
    # silvered weathering, blotchy
    sil = nb.remap(nb.noise(pos, scale=4.0, detail=4.0, rough=0.6), 0.35, 0.7)
    c = nb.mix(nb.mul(sil, 0.5), c, '#77736a')
    # knots: a few dark ovals stretched along the grain
    kv = nb.new('ShaderNodeVectorMath', operation='MULTIPLY')
    nb._in(kv.inputs[0], pos)
    nb._in(kv.inputs[1], (2.5, 22.0, 22.0))
    kn = nb.voronoi(kv.outputs[0], scale=1.0, feature='F1')
    knot = nb.remap(kn, 0.16, 0.05)
    knot = nb.mul(knot, nb.math('GREATER_THAN', nb.noise(pos, scale=1.3, detail=1.0), 0.55))
    c = nb.mix(nb.mul(knot, 0.85), c, '#33271c')
    # fine fibre streaks
    fv = nb.new('ShaderNodeVectorMath', operation='MULTIPLY')
    nb._in(fv.inputs[0], pos)
    nb._in(fv.inputs[1], (8.0, 400.0, 400.0))
    fib = nb.remap(nb.noise(fv.outputs[0], scale=1.0, detail=2.0), 0.45, 0.75)
    c = nb.mix(nb.mul(fib, 0.3), c, '#4a3e31')

    def top(nb_, pos_):
        return nb_.remap(nb_.xyz(nb_.geom('Normal'))[2], 0.5, 0.9)

    def boots(nb_, pos_):
        # muddy boot prints along the top: sole-sized blobs (some cells only), gritty inside
        bv = nb_.new('ShaderNodeVectorMath', operation='MULTIPLY')
        nb_._in(bv.inputs[0], pos_)
        nb_._in(bv.inputs[1], (3.4, 8.5, 8.5))
        vor = nb_.new('ShaderNodeTexVoronoi', feature='F1')
        nb_._in(vor.inputs['Vector'], bv.outputs[0])
        vor.inputs['Scale'].default_value = 1.0
        sole = nb_.remap(vor.outputs['Distance'], 0.40, 0.26)
        some = nb_.math('GREATER_THAN', LC.lum(nb_, vor.outputs['Color']), 0.2)
        grit = nb_.remap(nb_.noise(pos_, scale=60.0, detail=4.0, rough=0.7), 0.3, 0.7, 0.35, 1.0)
        return nb_.mul(nb_.mul(nb_.mul(sole, some), grit), nb_.mul(top(nb_, pos_), 0.8))

    def mud(nb_, pos_):
        n = nb_.remap(nb_.noise(pos_, scale=6.0, detail=5.0, rough=0.7), 0.5, 0.72)
        return nb_.mul(n, nb_.add(nb_.mul(top(nb_, pos_), 0.5), 0.2))

    def flecks(nb_, pos_):
        n = nb_.remap(nb_.noise(pos_, scale=90.0, detail=2.0), 0.75, 0.79)
        return nb_.mul(n, nb_.remap(nb_.noise(pos_, scale=2.0, detail=1.0), 0.45, 0.6))
    L.wear(wood, base=c, mottle=0.18, mottle_scale=2.0, grime='#2f281f', cav_dist=0.02, cav_amt=0.65,
           chip='#a48c68', chip_edge=0.003, chip_amt=0.6, chip_scale=30.0, chip_thresh=0.6, speckle=0.4,
           extra=[(mud, '#3f3528'), (boots, '#2d261e'), (flecks, '#cfcabc'),
                  dust(0.25, scale=6.0, col='#8f877a')])
    band = galvanised('plank_band', rough=0.55, streak=0.2, white_rust=0.6, spangle=60.0)
    return wood, band


PIT_ENV = [(-6.0, -0.9, -6.0, 6.0, -0.05, 0.0, 'floor'), (0.9, 6.0, -6.0, 6.0, -0.05, 0.0, 'floor'),
           (-0.9, 0.9, -6.0, -0.925, -0.05, 0.0, 'floor'), (-0.9, 0.9, 0.925, 6.0, -0.05, 0.0, 'floor'),
           (-0.9, 0.9, -0.925, 0.925, -3.45, -3.4, 'wall'),
           (-0.95, -0.9, -0.925, 0.925, -3.4, 0.0, 'wall'), (0.9, 0.95, -0.925, 0.925, -3.4, 0.0, 'wall'),
           (-0.9, 0.9, -0.975, -0.925, -3.4, 0.0, 'wall'), (-0.9, 0.9, 0.925, 0.975, -3.4, 0.0, 'wall')]
"""staging for the scaffold boards: a 1.8 x 1.85 m pit, 3.4 m deep (the pit room's), under
the middle of the board, the floor either side (AO + previews)"""


def rect_band(x0, x1, y0, y1, z0, z1, t, mat, name='band'):
    """closed rectangular hoop of thickness t round the box y0..y1 x z0..z1, from x0 to x1"""
    bm = bmesh.new()

    def loop(x, d):
        return [bm.verts.new((x, yy, zz)) for (yy, zz) in ((y0 - d, z0 - d), (y1 + d, z0 - d), (y1 + d, z1 + d),
                                                           (y0 - d, z1 + d))]
    o0, o1, i0, i1 = loop(x0, t), loop(x1, t), loop(x0, 0.0), loop(x1, 0.0)
    for k in range(4):
        j = (k + 1) % 4
        bm.faces.new((o0[k], o0[j], o1[j], o1[k]))
        bm.faces.new((i0[j], i0[k], i1[k], i1[j]))
        bm.faces.new((o0[j], o0[k], i0[k], i0[j]))
        bm.faces.new((o1[k], o1[j], i1[j], i1[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    ob = L.obj_from_bm(name, bm, mat)
    L.smooth(ob, 30)
    return ob


def board_warp(v):
    """the board's shape: built centred (z -T/2..T/2), bowed (crown up), cupped, sprung;
    then board_parts() drops it so the lowest point is on the floor"""
    hl, hw = BOARD_L / 2, BOARD_W / 2
    t = v.x / hl
    v.z += BOARD_T / 2 + 0.004 * (1 - t * t)
    v.z += 0.0018 * (v.y / hw) ** 2
    v.y += 0.0015 * math.sin(t * 2.1 + 0.4)
    return v


def board_parts(wood, band, seed=3, splits=True):
    """the 2.40 m board along X, underside at z = 0, centred on x = y = 0, plus its
    galvanised end bands with nails. A slight bow and cup, eased edges, splits in the end
    grain at both ends. Returns (board, [band parts])."""
    import random
    rng = random.Random(seed)
    hl, hw, ht = BOARD_L / 2, BOARD_W / 2, BOARD_T / 2
    b = L.box_sub((BOARD_L, BOARD_W, BOARD_T), (48, 4, 1), wood)
    L.bevel(b, 0.0025, 1, angle=40)
    L.apply_mods(b)
    bands = []
    for sx in (-1, 1):
        xc = sx * (hl - 0.055)
        bands.append(rect_band(xc - 0.015, xc + 0.015, -hw, hw, -ht, ht, 0.0012, band))
        for (yy, zz) in ((-0.06, ht + 0.0012 + 0.0007), (0.06, ht + 0.0012 + 0.0007), (0.0, -ht - 0.0012 - 0.0007)):
            bands.append(L.cylinder(0.0042, 0.0014, (xc + rng.uniform(-0.006, 0.006), yy, zz), mat=band, segs=8))
    for o in [b] + bands:
        bake_world(o)
        L.deform(o, board_warp)
    zmin = min(vv.co.z for o in [b] + bands for vv in o.data.vertices)     # it rests on its end bands
    for o in [b] + bands:
        L.deform(o, lambda v: Vector((v.x, v.y, v.z - zmin)))
    if splits:
        # end splits: thin wedge cuts into the end grain (a few mm open at the end)
        for sx in (-1, 1):
            for k in range(2):
                yy = rng.uniform(-0.07, 0.07)
                ln = rng.uniform(0.10, 0.22)
                gap = rng.uniform(0.0025, 0.004)
                x_end, x_in = sx * (hl + 0.01), sx * (hl - ln)
                pts = [(x_end, yy - gap / 2), (x_end, yy + gap / 2), (x_in, yy + 0.0002), (x_in, yy - 0.0002)]
                if sx < 0:
                    pts = list(reversed(pts))
                z0 = BOARD_T * 0.45 if k == 1 else -0.02          # the second one only through the top half
                cut = L.prism(pts, BOARD_T + 0.04, None, bev=0.0, name='split_cut', z0=z0)
                bake_world(cut)
                boolean(b, cut, 'DIFFERENCE', transfer=False, sharp=40.0)
                bpy.data.objects.remove(cut, do_unlink=True)
    return b, bands


def resample(pts, step):
    """polyline -> points every `step` metres (keeps the ends)"""
    P = [Vector(p) for p in pts]
    out = [P[0].copy()]
    acc = 0.0
    for i in range(1, len(P)):
        a, b = P[i - 1], P[i]
        seg = (b - a).length
        while acc + seg >= step and seg > 1e-9:
            t = (step - acc) / seg
            a = a.lerp(b, t)
            out.append(a.copy())
            seg = (b - a).length
            acc = 0.0
        acc += seg
    if (out[-1] - P[-1]).length > step * 0.3:
        out.append(P[-1].copy())
    else:
        out[-1] = P[-1].copy()
    return out


def coil_path(ctrl, coil_r, pitch, per_turn=6, fillet=0.03, ends=0.0):
    """points of a coiled (telephone) cord wound round the smoothed polyline `ctrl`:
    helix radius coil_r, `pitch` metres per turn; `ends` metres of straight cord at each end"""
    c = L.fillet_polyline(ctrl, fillet, 5) if fillet > 0 else [Vector(p) for p in ctrl]
    c = resample(c, pitch / per_turn)
    n = len(c)
    tans = [(c[min(i + 1, n - 1)] - c[max(i - 1, 0)]).normalized() for i in range(n)]
    up = Vector((0, 0, 1)) if abs(tans[0].z) < 0.9 else Vector((1, 0, 0))
    nrm = tans[0].cross(up).normalized()
    out = []
    total = (n - 1) * pitch / per_turn
    for i in range(n):
        if i > 0:
            q = tans[i - 1].rotation_difference(tans[i])
            nrm = q @ nrm
            nrm = (nrm - tans[i] * nrm.dot(tans[i])).normalized()
        b = tans[i].cross(nrm)
        s = i * pitch / per_turn
        k = 1.0
        if ends > 0:
            k = min(1.0, s / ends, (total - s) / ends)
        phi = 2 * math.pi * i / per_turn
        out.append(c[i] + (nrm * math.cos(phi) + b * math.sin(phi)) * coil_r * max(0.0, k))
    return out


def frame_from(xa, ya, za, origin):
    """4x4 matrix with columns xa, ya, za (unit vectors) at origin"""
    M = Matrix((Vector(xa), Vector(ya), Vector(za))).transposed().to_4x4()
    M.translation = Vector(origin)
    return M


def put_frame(ob, M):
    """apply ob's modifiers, then move it by the frame matrix M (bake it)"""
    L.apply_mods(ob)
    bpy.context.view_layer.update()          # matrix_world after any .location / .scale edits
    L.bake_xform(ob)
    ob.matrix_world = M
    L.bake_xform(ob)
    return ob


def scale_verts(ob, sx, sy, sz):
    """scale a part's mesh about its own origin (instead of ob.scale + a stale matrix_world)"""
    L.deform(ob, lambda v: Vector((v.x * sx, v.y * sy, v.z * sz)))
    return ob


def lowres_where(ob, pred, factor=0.2):
    """tag the faces for which pred(polygon) is true (local normal / centre) as low texel
    density in the atlas (L.lowres does a whole part)"""
    me = ob.data
    a = me.attributes.get('uv_lowres') or me.attributes.new('uv_lowres', 'FLOAT', 'FACE')
    vals = [0.0] * len(me.polygons)
    a.data.foreach_get('value', vals)
    for p in me.polygons:
        if pred(p):
            vals[p.index] = factor
    a.data.foreach_set('value', vals)
    return ob


def attr_to_uv(ob, attr, mats):
    """copy a FLOAT_VECTOR corner attribute (x, y) into the UVMap of the faces using `mats`
    (keep_uv materials: their own texture, e.g. the keypad sheet)"""
    me = ob.data
    if not me.uv_layers:
        me.uv_layers.new(name='UVMap')
    me.uv_layers[0].name = 'UVMap'
    uvl = me.uv_layers['UVMap']
    a = me.attributes[attr]
    names = [s_.material.name if s_.material else '' for s_ in ob.material_slots]
    for p in me.polygons:
        if names[p.material_index] in mats:
            for li in p.loop_indices:
                v = a.data[li].vector
                uvl.data[li].uv = (v[0], v[1])


def fibre_texture(name, path, size=256, seed=5, base='#cdb08a', dark='#9c7c55', light='#e2cfae'):
    """fresh broken wood: pale, torn fibre streaks along u (numpy only, Blender side)"""
    rng = np.random.default_rng(seed)
    b, d, l_ = (np.array(L.hexlin(c)) for c in (base, dark, light))
    v = np.arange(size)
    rows = np.zeros(size)
    for k in range(6):
        f = 2 ** k
        rows += np.interp(v, np.linspace(0, size, f * 4 + 1), rng.normal(size=f * 4 + 1)) / (1.5 ** k)
    rows = (rows - rows.min()) / (np.ptp(rows) + 1e-6)
    a = np.repeat(rows[:, None], size, axis=1)
    a += rng.normal(scale=0.08, size=(size, size)).cumsum(axis=1) * 0.02
    a = np.clip(a, 0, 1)
    img = b[None, None, :] * (1 - a[..., None] * 0.6) + d[None, None, :] * (a[..., None] * 0.6)
    hi = np.clip((rows - 0.75) * 4, 0, 1)
    img = img * (1 - hi[:, None, None] * 0.5) + l_[None, None, :] * hi[:, None, None] * 0.5
    srgb = np.where(img <= 0.0031308, img * 12.92, 1.055 * np.power(img, 1 / 2.4) - 0.055)
    return L.image_from_array(name, srgb, path)


def bvh_of(objs):
    """BVH tree of the evaluated (modifiers applied, world space) meshes"""
    from mathutils.bvhtree import BVHTree
    bm = bmesh.new()
    for o in objs:
        L.apply_mods(o)
        me = o.data.copy()
        me.transform(o.matrix_world)
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    bm.normal_update()
    tree = BVHTree.FromBMesh(bm)
    bm.free()
    return tree


def drape(tree, pts, offset, step=0.02, relax=3, keep_ends=True, tol=0.0008):
    """a path laid onto a surface: resample `pts` every `step`, snap every point to the
    nearest surface point + `offset` along its normal, relax (smooth + re-snap) a few times
    so the path runs taut over edges instead of kinking. keep_ends: the first and last
    points stay where they were given."""
    P = resample(pts, step)
    a, b = P[0].copy(), P[-1].copy()

    def snap(p):
        loc, nrm, _, _ = tree.find_nearest(p)
        if loc is None:
            return p
        return loc + nrm * offset
    P = [snap(p) for p in P]
    for _ in range(relax):
        Q = [p.copy() for p in P]
        for i in range(1, len(P) - 1):
            P[i] = snap(Q[i] * 0.5 + (Q[i - 1] + Q[i + 1]) * 0.25)
    if keep_ends:
        P[0], P[-1] = a, b
    # refine: where a straight segment cuts a corner (its snapped midpoint is off the
    # segment), insert the snapped midpoint
    for _ in range(4):
        Q = [P[0]]
        for i in range(1, len(P)):
            m = (P[i - 1] + P[i]) / 2
            ms = snap(m)
            if (ms - m).length > tol and (P[i] - P[i - 1]).length > 0.004:
                Q.append(ms)
            Q.append(P[i])
        if len(Q) == len(P):
            break
        P = Q
    return P


def quad(bm, pts, want=None):
    """bmesh face through pts; flipped if its normal does not point along `want`"""
    f = bm.faces.new([bm.verts.new(Vector(p)) for p in pts])
    if want is not None:
        f.normal_update()
        if f.normal.dot(Vector(want)) < 0:
            f.normal_flip()
    return f


def mats_by_normal(ob, rule):
    """set each face's material slot by rule(normal, centre) -> slot index (world space:
    the part's modifiers and transform are applied first)"""
    bake_world(ob)
    ob.data.update()
    for p in ob.data.polygons:
        p.material_index = rule(p.normal, p.center)
    return ob
