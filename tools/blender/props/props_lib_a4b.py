#!/usr/bin/env python3
"""
Shared helpers for the second batch of A4 props: copier, office_plant, wastebin,
vent_grille, carpet_hill. Built on props_lib (L), props_lib_cellar (LC) and
props_lib_house (LH); nothing here changes them (nor props_lib_a4, which these
props do not use).

The file has two halves:

* artwork, drawn with Pillow + numpy by the system python3 (Blender's Python has no PIL);
  the builders run this file as a subprocess (art()):

    python3 tools/blender/props/props_lib_a4b.py copier_panel OUT.jpg   # copier control panel
    python3 tools/blender/props/props_lib_a4b.py copier_note OUT.jpg    # hand-written note

  copier_panel (1024 x 256): the printed overlay of the copier's control panel in the top
    three quarters (v 0.25..1 = the 0.50 x 0.10 m sheet: LCD bezel, key outlines, LED
    dots, pictograms, START under the green button, finger grime), and 16 key-cap cells
    of 64 x 48 px along the bottom (v 0..0.1875): 1-9, *, 0, C and four pictograms.
  copier_note (256 x 192): a yellowed sheet torn from a pad with a few lines of illegible
    blue ballpoint scrawl and an underline (no words).

* Blender helpers (imported by the builders): plastics, corner / face attributes, frames,
  per-face texel density, height fields, a crumpled-paper ball, UVs straight from an
  attribute (keep_uv panels).
Deterministic (fixed seeds). No real makers, logos or products.
"""
import math
import os
import subprocess
import sys

FONT_B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FONT_R = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'

# ---------------------------------------------------------------- copier panel layout
# the printed sheet is PANEL_W x PANEL_H metres; it fills v 0.25..1 of the image
PANEL_W, PANEL_H = 0.50, 0.10
PANEL_V0 = 0.25
KEY_CELLS = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '*', '0', 'C', 'TRAY', 'ZOOM', 'DARK', 'SORT']
# key positions on the sheet (metres from its bottom-left corner): name -> (x, y, w, h)
PANEL_KEYS = {}
for _r, _row in enumerate((('1', '2', '3'), ('4', '5', '6'), ('7', '8', '9'), ('*', '0', 'C'))):
    for _c, _k in enumerate(_row):
        PANEL_KEYS[_k] = (0.330 + _c * 0.019, 0.074 - _r * 0.0175, 0.0145, 0.0115)
for _i, _k in enumerate(('TRAY', 'ZOOM', 'DARK', 'SORT')):
    PANEL_KEYS[_k] = (0.170 + _i * 0.034, 0.020, 0.022, 0.011)
LCD_RECT = (0.030, 0.040, 0.125, 0.044)          # x, y, w, h of the LCD window on the sheet
START_RECT = (0.420, 0.030, 0.056, 0.034)        # the big green button
STOP_RECT = (0.428, 0.074, 0.040, 0.014)         # the orange stop / clear button


def key_cell(name):
    """(u0, v0, u1, v1) of a key cap's cell in the copier_panel image (Blender v up)"""
    k = KEY_CELLS.index(name)
    return (k / 16.0, 0.0, (k + 1) / 16.0, 48.0 / 256.0)


def panel_uv(x, y):
    """(u, v) in the copier_panel image of a point (x, y) metres on the printed sheet"""
    return (x / PANEL_W, PANEL_V0 + (1.0 - PANEL_V0) * y / PANEL_H)


# =============================================================================
# artwork (system python3 + Pillow)
# =============================================================================
def _font(path, size):
    from PIL import ImageFont
    return ImageFont.truetype(path, size)


def copier_panel(path):
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    S = 2
    W, H = 1024 * S, 256 * S
    ph = int(H * (1.0 - PANEL_V0))                 # rows of the printed sheet (top of the image)
    im = Image.new('RGB', (W, H), (60, 60, 58))
    dr = ImageDraw.Draw(im)
    sheet = (182, 178, 168)                        # warm mid grey overlay

    def px(x, y):
        """sheet metres -> image pixels (y up on the sheet, rows down in the image)"""
        return (x / PANEL_W * W, ph - y / PANEL_H * ph)

    def rect(x, y, w, h, **kw):
        a, b = px(x, y + h), px(x + w, y)
        dr.rounded_rectangle([a[0], a[1], b[0], b[1]], **kw)
    dr.rectangle([0, 0, W, ph], fill=sheet)
    # darker band behind the keypad / start area and a thin rule along the top
    rect(0.318, 0.004, 0.178, 0.092, radius=6 * S, fill=(160, 157, 148))
    dr.line([px(0.006, 0.094), px(0.494, 0.094)], fill=(120, 118, 112), width=2 * S)
    # LCD bezel (the window itself is geometry): dark frame round it
    x, y, w, h = LCD_RECT
    rect(x - 0.006, y - 0.006, w + 0.012, h + 0.012, radius=5 * S, fill=(52, 52, 50))
    # status lamps left of the LCD (small dark dots, one red)
    for k in range(3):
        cx, cy = px(0.012, 0.074 - k * 0.012)
        r = 3.2 * S
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(150, 40, 30) if k == 0 else (70, 70, 66))
    # function keys under the LCD: outline, an LED above each, a pictogram on the sheet
    for i, kname in enumerate(('TRAY', 'ZOOM', 'DARK', 'SORT')):
        kx, ky, kw, kh = PANEL_KEYS[kname]
        rect(kx - 0.002, ky - 0.002, kw + 0.004, kh + 0.004, radius=3 * S, outline=(96, 94, 88), width=S)
        cx, cy = px(kx + kw / 2, ky + kh + 0.006)
        r = 2.2 * S
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(84, 82, 78))
    # density scale above the function keys: a row of LED dots with a wedge
    for k in range(7):
        cx, cy = px(0.172 + k * 0.016, 0.076)
        r = 2.4 * S
        dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(84, 82, 78) if k != 3 else (40, 120, 50))
    a, b, c = px(0.170, 0.062), px(0.270, 0.062), px(0.270, 0.068)
    dr.polygon([a, b, c], fill=(110, 108, 102))
    # paper tray pictograms (stacked sheets) left of the density scale
    for k in range(3):
        bx, by = px(0.172 + k * 0.009, 0.048 - k * 0.002)
        dr.rectangle([bx, by - 9 * S, bx + 14 * S, by], outline=(100, 98, 92), width=S)
    # keypad outlines
    for kname in ('1', '2', '3', '4', '5', '6', '7', '8', '9', '*', '0', 'C'):
        kx, ky, kw, kh = PANEL_KEYS[kname]
        rect(kx - 0.0015, ky - 0.0015, kw + 0.003, kh + 0.003, radius=3 * S, outline=(104, 102, 96), width=S)
    # start button: recess outline + the only words on the copier
    x, y, w, h = START_RECT
    rect(x - 0.004, y - 0.004, w + 0.008, h + 0.008, radius=8 * S, fill=(70, 72, 68))
    f = _font(FONT_B, int(ph * 0.085))
    cx, cy = px(x + w / 2, y - 0.012)
    dr.text((cx, cy), 'START', font=f, fill=(58, 58, 54), anchor='mm')
    x, y, w, h = STOP_RECT
    rect(x - 0.003, y - 0.003, w + 0.006, h + 0.006, radius=5 * S, fill=(78, 78, 74))
    # key caps (bottom strip): pale grey caps with dark legends / pictograms
    cw, ch = W // 16, int(H * 48 / 256)
    for k, name in enumerate(KEY_CELLS):
        x0, y0 = k * cw, H - ch
        dr.rectangle([x0, y0, x0 + cw - 1, H - 1], fill=(206, 203, 194))
        cx, cy = x0 + cw // 2, y0 + ch // 2
        ink = (52, 51, 48)
        if len(name) == 1:
            dr.text((cx, cy), name, font=_font(FONT_B, int(ch * 0.62)), fill=ink, anchor='mm')
        elif name == 'TRAY':
            for j in range(3):
                dr.rectangle([cx - 14 * S + j * 4 * S, cy - 6 * S - j * 3 * S, cx + 6 * S + j * 4 * S,
                              cy + 8 * S - j * 3 * S], outline=ink, width=2 * S)
        elif name == 'ZOOM':
            dr.rectangle([cx - 16 * S, cy - 9 * S, cx + 2 * S, cy + 9 * S], outline=ink, width=2 * S)
            dr.rectangle([cx + 4 * S, cy - 4 * S, cx + 13 * S, cy + 5 * S], outline=ink, width=2 * S)
        elif name == 'DARK':
            dr.polygon([(cx - 16 * S, cy + 8 * S), (cx + 16 * S, cy + 8 * S), (cx + 16 * S, cy - 8 * S)], fill=ink)
        elif name == 'SORT':
            for j in range(3):
                dr.line([(cx - 14 * S, cy - 8 * S + j * 8 * S), (cx + 14 * S, cy - 8 * S + j * 8 * S)], fill=ink,
                        width=3 * S)
    im = im.filter(ImageFilter.GaussianBlur(0.7 * S)).resize((W // S, H // S), Image.LANCZOS)
    # finger grime: greyer, darker smudges round the most used keys and the start button
    a = np.asarray(im, np.float32)
    hh, ww = a.shape[:2]
    yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
    rng = np.random.default_rng(11)
    php = ph / S
    for (x, y, s) in ((0.448, 0.047, 28.0), (0.349, 0.056, 34.0), (0.36, 0.03, 24.0), (0.448, 0.081, 18.0),
                      (0.20, 0.026, 26.0)):
        cx, cy = x / PANEL_W * ww + rng.uniform(-6, 6), php - y / PANEL_H * php + rng.uniform(-4, 4)
        f = np.exp(-(((xx - cx) / s) ** 2 + ((yy - cy) / (s * 0.6)) ** 2)) * rng.uniform(0.25, 0.4)
        a = a * (1 - f[..., None]) + np.array([96, 92, 82], np.float32)[None, None, :] * f[..., None]
    # key caps: worn shine in the middle of the most used ones
    for name in ('1', '0', 'C', '5'):
        k = KEY_CELLS.index(name)
        cx, cy = (k + 0.5) * (ww / 16), hh - 24
        f = np.exp(-(((xx - cx) / 16.0) ** 2 + ((yy - cy) / 11.0) ** 2)) * 0.35
        a = a * (1 - f[..., None]) + np.array([150, 146, 136], np.float32)[None, None, :] * f[..., None]
    # fine speckle (dust in the sheet's texture)
    a += rng.normal(0, 2.0, a.shape[:2])[..., None]
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(path, quality=93)


def copier_note(path, seed=5):
    """yellowed notepad sheet with illegible blue ballpoint scrawl (no words)"""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    rng = np.random.default_rng(seed)
    S = 3
    W, H = 256 * S, 192 * S
    im = Image.new('RGB', (W, H), (228, 222, 196))
    dr = ImageDraw.Draw(im)
    ink = (38, 52, 120)
    # faint ruled lines
    for k in range(7):
        y = int((0.24 + k * 0.105) * H)
        dr.line([(0, y), (W, y)], fill=(196, 200, 205), width=S)
    # cursive scrawl: each word a smooth curve through up / down strokes of random height
    # (x-height humps, tall loops, descenders, the odd backward loop), slanted
    lines = [(0.08, 0.30, 0.86), (0.08, 0.41, 0.70), (0.12, 0.52, 0.80), (0.08, 0.63, 0.55)]

    def spline(P, n=8):
        out = []
        P = [P[0]] + P + [P[-1]]
        for i in range(1, len(P) - 2):
            p0, p1, p2, p3 = (np.array(P[j], float) for j in (i - 1, i, i + 1, i + 2))
            for t in np.linspace(0, 1, n, endpoint=False):
                out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                                  + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
        out.append(np.array(P[-2], float))
        return out
    for (x0, yb, x1) in lines:
        x = x0 * W
        xh = rng.uniform(0.030, 0.036) * H           # x-height of this line
        while x < x1 * W:
            n = int(rng.integers(2, 7))               # letters in the word
            adv = rng.uniform(0.020, 0.028) * W
            P = [(x, yb * H)]
            cx = x
            for k in range(n):
                kind = rng.choice(['n', 'n', 'o', 'l', 'g', 'i'])
                up = {'n': 1.0, 'o': 0.9, 'l': 2.3, 'g': 1.0, 'i': 0.8}[kind] * xh * rng.uniform(0.85, 1.15)
                if kind == 'o':                       # a closed bowl: back over the top
                    P += [(cx + adv * 0.7, yb * H - up), (cx + adv * 0.2, yb * H - up * 0.8),
                          (cx + adv * 0.3, yb * H), (cx + adv * 0.9, yb * H - up * 0.3)]
                elif kind == 'l':                     # tall loop
                    P += [(cx + adv * 0.6, yb * H - up), (cx + adv * 0.35, yb * H - up * 0.85),
                          (cx + adv * 0.45, yb * H), (cx + adv * 0.9, yb * H - xh * 0.3)]
                elif kind == 'g':                     # descender loop
                    P += [(cx + adv * 0.5, yb * H - up), (cx + adv * 0.55, yb * H + xh * 1.3),
                          (cx + adv * 0.25, yb * H + xh * 1.0), (cx + adv * 0.9, yb * H - xh * 0.2)]
                else:                                 # hump / stroke
                    P += [(cx + adv * 0.3, yb * H - up), (cx + adv * 0.65, yb * H - up * 0.7),
                          (cx + adv * 0.9, yb * H)]
                cx += adv * rng.uniform(0.9, 1.15)
            pts = spline(P)
            pts = [(px_ + (yb * H - py_) * 0.28 + rng.normal(0, 0.25 * S), py_ + rng.normal(0, 0.25 * S))
                   for (px_, py_) in pts]
            dr.line(pts, fill=ink, width=int(1.5 * S), joint='curve')
            x = cx + rng.uniform(0.03, 0.05) * W
    # an underline under the first line and a boxed number-ish squiggle at the end
    dr.line([(0.08 * W, 0.335 * H), (0.62 * W, 0.345 * H)], fill=ink, width=int(1.8 * S))
    dr.line([(0.07 * W, 0.80 * H), (0.30 * W, 0.80 * H), (0.30 * W, 0.90 * H), (0.07 * W, 0.90 * H),
             (0.07 * W, 0.80 * H)], fill=ink, width=int(1.6 * S))
    im = im.filter(ImageFilter.GaussianBlur(0.5 * S)).resize((W // S, H // S), Image.LANCZOS)
    a = np.asarray(im, np.float32)
    hh, ww = a.shape[:2]
    yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
    # torn perforated top edge (pad), a coffee splash in one corner, yellowing toward the edges
    edge = np.minimum(np.minimum(xx, ww - 1 - xx), np.minimum(yy, hh - 1 - yy))
    a -= (np.exp(-edge / 9.0) * 14.0)[..., None] * np.array([0.6, 0.8, 1.4])
    top = (yy < 5 + 2.5 * np.sin(xx * 0.9) * (rng.random(ww) > 0.3)[None, :])
    a[top] = a[top] * 0.92
    d = np.hypot(xx - ww * 0.86, yy - hh * 0.84)
    ring = np.exp(-((d - 26.0) / 2.2) ** 2) * 0.45 + (d < 26.0) * 0.12
    a = a * (1 - ring[..., None]) + np.array([150, 110, 70], np.float32)[None, None, :] * ring[..., None]
    a += rng.normal(0, 2.5, a.shape[:2])[..., None]
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(path, quality=93)


ART = {'copier_panel': copier_panel, 'copier_note': copier_note}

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
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))


def art(kind, fname):
    """draw a texture with this file (system python3 + Pillow) into the prop's scratch dir"""
    path = os.path.join(L.WORK, fname)
    subprocess.run(['python3', '-I', os.path.join(HERE, 'props_lib_a4b.py'), kind, path], check=True)
    img = bpy.data.images.load(path, check_existing=False)
    img.name = os.path.splitext(fname)[0]
    return img


# =============================================================================
# materials
# =============================================================================
def lerp(nb, f, a, b):
    """scalar a + (b - a) * f with math nodes"""
    return nb.add(a, nb.mul(nb.sub(b, a), f))


def dust(amount=0.45, scale=9.0, col='#a29c90', nz0=0.6, nz1=0.95):
    return (LC.dust_mask(amount, scale=scale, nz0=nz0, nz1=nz1), col)


def plastic(name, color, rough=0.45, *, grime='#5f5648', mottle=0.12, mottle_scale=6.0, cav_dist=0.02,
            cav_amt=0.55, floor_h=0.0, floor_amt=0.4, chip=None, chip_thresh=0.6, speckle=0.25, streak=0.0,
            dust_amt=0.4, extra=(), seed=0.0, metal=0.0, base=None):
    """moulded plastic: mottle, grime in cavities and near the floor, dust on top"""
    m = L.material(name, color, rough=rough, metal=metal)
    ex = list(extra)
    if dust_amt:
        ex.append(dust(dust_amt))
    L.wear(m, base=base, mottle=mottle, mottle_scale=mottle_scale, grime=grime, cav_dist=cav_dist,
           cav_amt=cav_amt, floor_h=floor_h, floor_amt=floor_amt, chip=chip, chip_edge=0.003, chip_amt=1.0,
           chip_thresh=chip_thresh, speckle=speckle, streak=streak, seed=seed, extra=ex)
    return m


def attr_f(nb, name):
    """float attribute (face / point / corner) as a scalar socket"""
    return LH.attr(nb, name, 'Fac')


# =============================================================================
# attributes, frames, UVs
# =============================================================================
def face_attr(ob, name, fn):
    """FLOAT face attribute = fn(polygon) (local co); a constant works too"""
    me = ob.data
    a = me.attributes.get(name) or me.attributes.new(name, 'FLOAT', 'FACE')
    if callable(fn):
        vals = [float(fn(p)) for p in me.polygons]
    else:
        vals = [float(fn)] * len(me.polygons)
    a.data.foreach_set('value', vals)
    return ob


def corner_attr(ob, name, fn):
    """FLOAT_VECTOR corner attribute = fn(polygon, local co) -> 3-tuple"""
    return LH.set_corner_vec(ob, name, fn)


def attr_to_uv(ob, attr, mats):
    """copy a FLOAT_VECTOR corner attribute (x, y) into the UVMap of the faces using `mats`
    (keep_uv materials: their own texture)"""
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


def frame_from(xa, ya, za, origin):
    """4x4 matrix with columns xa, ya, za (unit vectors) at origin"""
    M = Matrix((Vector(xa), Vector(ya), Vector(za))).transposed().to_4x4()
    M.translation = Vector(origin)
    return M


def put_frame(ob, M):
    """apply ob's modifiers, then move it by the frame matrix M (baked into the mesh)"""
    L.apply_mods(ob)
    bpy.context.view_layer.update()
    L.bake_xform(ob)
    ob.matrix_world = M
    L.bake_xform(ob)
    return ob


def scale_verts(ob, sx, sy, sz):
    L.deform(ob, lambda v: Vector((v.x * sx, v.y * sy, v.z * sz)))
    return ob


def lowres_where(ob, pred, factor=0.2):
    """tag faces for which pred(polygon) is true as low texel density in the atlas"""
    me = ob.data
    a = me.attributes.get('uv_lowres') or me.attributes.new('uv_lowres', 'FLOAT', 'FACE')
    vals = [0.0] * len(me.polygons)
    a.data.foreach_get('value', vals)
    for p in me.polygons:
        if pred(p):
            vals[p.index] = factor
    a.data.foreach_set('value', vals)
    return ob


def merge_close(ob, dist=1e-5):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=dist)
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
    return ob


def plate(w, h, mat, name='plate'):
    """single quad in the XY plane (normal +Z), centred, UV 0..1"""
    bm = bmesh.new()
    vs = [bm.verts.new(c) for c in ((-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0))]
    bm.faces.new(vs)
    ob = L.obj_from_bm(name, bm, mat)
    L.set_uv_planar(ob)
    return ob


def ribbon(rows, mat=None, name='ribbon', smooth=True):
    """quad strip / grid from rows of points (list of rows, equal lengths)"""
    bm = bmesh.new()
    vv = [[bm.verts.new(Vector(p)) for p in row] for row in rows]
    for j in range(len(vv) - 1):
        for i in range(len(vv[j]) - 1):
            bm.faces.new((vv[j][i], vv[j][i + 1], vv[j + 1][i + 1], vv[j + 1][i]))
    ob = L.obj_from_bm(name, bm, mat)
    if smooth:
        ob.data.shade_smooth()
    return ob


def crumple(r, mat, seed=0, sub=2, squash=(1.0, 1.0, 0.85), amt=0.28, folds=7, name='crumple'):
    """crumpled paper ball: icosphere pushed in by random fold planes (ridges and dents
    where a sheet was balled up), jittered, flat shaded"""
    rng = np.random.default_rng(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    for _ in range(folds):
        nrm = Vector(rng.normal(size=3)).normalized()
        off = r * rng.uniform(0.35, 0.75)
        push = rng.uniform(0.25, 0.6)
        for v in bm.verts:
            d = v.co.dot(nrm) - off
            if d > 0:
                v.co -= nrm * d * push
    for v in bm.verts:
        k = 1.0 + amt * (rng.random() - 0.5)
        v.co = Vector((v.co.x * k * squash[0], v.co.y * k * squash[1], v.co.z * k * squash[2]))
    ob = L.obj_from_bm(name, bm, mat)
    for p in ob.data.polygons:
        p.use_smooth = False
    return ob
