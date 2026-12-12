"""
exit_sign - 1990s illuminated EXIT sign, ceiling (pendant canopy) mount, double faced.

Origin: top-centre mounting point (ceiling plane); the sign hangs down from it.
Housing 0.30 x 0.19 x 0.06 m white thermoplastic, round canopy + short stem.
Both faces carry the letters panel, material "exit_letters" with UV 0..1 over each
panel (text reads correctly from either side):
  baseColorTexture  white face with pale stencil letters (unlit look)
  emissiveTexture   letter mask (white letters on black); emissiveFactor is a red
                    default - the game sets material.emissive to green or red.
"""
import os

import numpy as np

import props_lib as L

PW, PH = 0.270, 0.160       # letters panel (m)


def stencil(w=512, h=304, ss=3):
    """letter coverage (h x w, row 0 = top) for 'EXIT' on the panel"""
    W, H = w * ss, h * ss
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    x = (xx + 0.5) / W * PW - PW / 2
    y = PH / 2 - (yy + 0.5) / H * PH
    m = np.zeros((H, W), bool)
    lh, s = 0.112, 0.0165          # letter height, stroke
    bot, top = -lh / 2, lh / 2
    widths = {'E': 0.050, 'X': 0.058, 'I': s, 'T': 0.056}
    gap = 0.017
    total = sum(widths.values()) + 3 * gap
    x0 = -total / 2

    def rect(a, b, c, d):
        return (x >= a) & (x <= b) & (y >= c) & (y <= d)

    def seg(p, q, hw):
        px, py = q[0] - p[0], q[1] - p[1]
        t = np.clip(((x - p[0]) * px + (y - p[1]) * py) / (px * px + py * py), 0, 1)
        dx, dy = x - (p[0] + t * px), y - (p[1] + t * py)
        return (dx * dx + dy * dy <= hw * hw) & (y >= bot) & (y <= top)

    for ch in 'EXIT':
        wdt = widths[ch]
        if ch == 'E':
            m |= rect(x0, x0 + s, bot, top)
            m |= rect(x0, x0 + wdt, top - s, top)
            m |= rect(x0, x0 + wdt * 0.86, -s / 2, s / 2)
            m |= rect(x0, x0 + wdt, bot, bot + s)
        elif ch == 'X':
            hw = s * 0.62
            m |= seg((x0 + hw * 0.8, top + 0.01), (x0 + wdt - hw * 0.8, bot - 0.01), hw)
            m |= seg((x0 + wdt - hw * 0.8, top + 0.01), (x0 + hw * 0.8, bot - 0.01), hw)
        elif ch == 'I':
            m |= rect(x0, x0 + s, bot, top)
        elif ch == 'T':
            m |= rect(x0, x0 + wdt, top - s, top)
            m |= rect(x0 + wdt / 2 - s / 2, x0 + wdt / 2 + s / 2, bot, top)
        x0 += wdt + gap
    cov = m.reshape(h, ss, w, ss).mean(axis=(1, 3))
    return cov


def letter_images(wd):
    cov = stencil()
    # soft halo for the emissive mask (light bleeding through the diffuser)
    k = cov.copy()
    for _ in range(2):
        k = (k * 4 + np.roll(k, 1, 0) + np.roll(k, -1, 0) + np.roll(k, 1, 1) + np.roll(k, -1, 1)) / 8
    emis = np.clip(cov * 0.9 + k * 0.25, 0, 1)
    # base colour: white face, pale milky letters with a faint dark stencil edge
    edge = np.clip(k - cov, 0, 1) * 1.5
    face = np.array(L.hexlin('#e7e5de'))
    let = np.array(L.hexlin('#c4c0b8'))
    dark = np.array(L.hexlin('#77746e'))
    base = face[None, None] * (1 - cov[..., None]) + let[None, None] * cov[..., None]
    base = base * (1 - edge[..., None]) + dark[None, None] * edge[..., None]
    # slight dirt gradient toward the bottom of the panel
    hh = base.shape[0]
    g = np.linspace(0.0, 1.0, hh)[:, None, None]
    base = base * (1.0 - 0.06 * g)
    base_srgb = np.where(base <= 0.0031308, base * 12.92, 1.055 * np.power(base, 1 / 2.4) - 0.055)
    b_img = L.image_from_array('exit_letters_base', base_srgb[::-1], os.path.join(wd, 'exit_letters_base.jpg'))
    e_img = L.image_from_array('exit_letters_emit', np.repeat(emis[::-1, :, None], 3, 2),
                               os.path.join(wd, 'exit_letters_emit.jpg'))
    return b_img, e_img


def build():
    wd = L.WORK
    housing = L.material('exit_housing', '#e8e6df', rough=0.38)
    canopy = housing
    letters = L.material('exit_letters', '#e7e5de', rough=0.25)
    L.wear(housing, mottle=0.06, mottle_scale=10.0, grime='#8a8273', cav_dist=0.02, cav_amt=0.35, speckle=0.15)

    b_img, e_img = letter_images(wd)
    nt = letters.node_tree
    b = L.bsdf(letters)
    tb = nt.nodes.new('ShaderNodeTexImage')
    tb.image = b_img
    te = nt.nodes.new('ShaderNodeTexImage')
    te.image = e_img
    mul = nt.nodes.new('ShaderNodeMix')
    mul.data_type = 'RGBA'
    mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    nt.links.new(te.outputs['Color'], mul.inputs['A'])
    mul.inputs['B'].default_value = (1.0, 0.06, 0.04, 1.0)
    nt.links.new(tb.outputs['Color'], b.inputs['Base Color'])
    nt.links.new(mul.outputs['Result'], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = 1.0

    W, H, D = 0.300, 0.190, 0.060
    zt = -0.030                 # housing top (canopy 12 mm + stem 18 mm above it)
    zc = zt - H / 2
    parts = []
    parts.append(L.cylinder(0.065, 0.012, (0, 0, -0.006), mat=canopy, segs=32, bev=0.003, bseg=2))
    parts.append(L.cylinder(0.011, 0.020, (0, 0, -0.021), mat=canopy, segs=16))
    parts.append(L.box((W - 0.004, D - 0.008, H - 0.004), (0, 0, zc), housing, bev=0.010, seg=3))
    for side in (-1, 1):
        y = side * (D / 2 - 0.004)
        # 4 mm bezel ring around the panel on each face
        ring = L.ring_prism(L.rounded_rect(W, H, 0.012, 3), L.rounded_rect(PW, PH, 0.001, 3), 0.0, 0.004, housing,
                            bev=0.0015, seg=2)
        L.place(ring, (0, y, zc), (90 * -side, 0, 0))
        parts.append(ring)
        pan = L.grid_plane(PW, PH, 1, 1, mat=letters)
        L.place(pan, (0, y + side * 0.0025, zc), (90 * -side, 0, 0))
        parts.append(pan)
    ob = L.join(parts, 'exit_sign')
    return {
        'objects': [ob],
        'special': ('exit_letters',),
        'env': 'ceiling',
        'ao_dist': 0.05,
        'ao_size': 256,
        'albedo_size': 256,
        'preview': {'exposure': -0.3,
                    'views': [{'az': -25, 'el': -10},
                              {'az': 20, 'el': -8, 'emit': {}},
                              {'az': 160, 'el': -10}]},
    }
