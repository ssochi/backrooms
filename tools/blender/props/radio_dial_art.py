#!/usr/bin/env python3
"""
Tuning-dial scale of the portable radio (prop_radio_portable.py), drawn with Pillow
(system python3, run by the builder as a subprocess):

  python3 tools/blender/props/radio_dial_art.py OUT.jpg

Generic AM/FM scale, no brand: FM 88-108 MHz on the upper row, AM 530-1600 kHz on the
lower row (printed as 53 ... 160 x10), tick marks, band labels, an orange pointer
left at about 97 MHz. Light print on a dark brown-black backing, a little yellowed.
Aspect 0.112 x 0.040 m.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 672, 240
BG = (26, 22, 19)
PRINT = (214, 208, 190)
ACCENT = (196, 120, 48)
POINTER = (226, 92, 30)


def font(px, bold=False):
    for p in ('/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf' % ('Bold' if bold else 'Regular'),
              '/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if bold else '')):
        if os.path.exists(p):
            return ImageFont.truetype(p, px)
    return ImageFont.load_default()


def main():
    out = sys.argv[1]
    im = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(im)
    x0, x1 = 92, W - 40
    # FM row
    yf = 92
    d.line([(x0, yf), (x1, yf)], fill=PRINT, width=2)
    for k in range(88, 109):
        x = x0 + (k - 88) / 20.0 * (x1 - x0)
        big = k % 4 == 0
        d.line([(x, yf), (x, yf - (16 if big else 8))], fill=PRINT, width=2)
        if k in (88, 92, 96, 100, 104, 108):
            t = str(k)
            w = d.textlength(t, font=font(26))
            d.text((x - w / 2, yf - 50), t, fill=PRINT, font=font(26))
    d.text((12, yf - 40), 'FM', fill=ACCENT, font=font(30, True))
    d.text((x1 - 6, yf + 6), 'MHz', fill=PRINT, font=font(16))
    # AM row (logarithmic-ish spacing as on real dials)
    ya = 168
    d.line([(x0, ya), (x1, ya)], fill=PRINT, width=2)

    def amx(f):
        return x0 + (np.log(f) - np.log(530)) / (np.log(1600) - np.log(530)) * (x1 - x0)
    for f in (530, 560, 600, 650, 700, 750, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600):
        x = amx(f)
        d.line([(x, ya), (x, ya + (14 if f in (530, 600, 700, 800, 1000, 1200, 1400, 1600) else 7))], fill=PRINT,
               width=2)
    for f in (530, 600, 700, 800, 1000, 1200, 1400, 1600):
        t = str(f // 10)
        w = d.textlength(t, font=font(24))
        d.text((amx(f) - w / 2, ya + 20), t, fill=PRINT, font=font(24))
    d.text((12, ya + 4), 'AM', fill=ACCENT, font=font(30, True))
    d.text((x1 - 22, ya - 26), 'x10kHz', fill=PRINT, font=font(15))
    # pointer at ~97 MHz
    xp = x0 + (97.2 - 88) / 20.0 * (x1 - x0)
    d.rectangle([xp - 3, 18, xp + 3, H - 12], fill=POINTER)
    # age: slight yellowing + dust specks + soft focus (seen through scratched plastic)
    a = np.asarray(im, np.float32) / 255.0
    rng = np.random.default_rng(3)
    a = a * np.array([1.0, 0.97, 0.88]) + 0.015
    specks = rng.random(a.shape[:2]) < 0.002
    a[specks] = a[specks] * 0.5 + 0.35
    out_im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    out_im.save(out, quality=92)
    print('wrote', out, out_im.size)


if __name__ == '__main__':
    main()
