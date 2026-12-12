"""Paper detail maps for handwritten notes, from ambientCG scans (CC0).

    python3 -I tools/textures/make_paper.py <dir-with-Paper001_2K-JPG_*> <dir-with-Paper003_2K-JPG_*>

Writes to public/textures/paper/:
  grain.jpg      512x512  fine paper fibre, luminance detail (128 = no change)
  grain_n.jpg    512x512  fibre normal map (OpenGL convention)
  crease_n.jpg   1024x1024 crumple/crease normal map (OpenGL convention)
  crease_ao.jpg  1024x1024 crease shading (255 = unshaded)
"""
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'public', 'textures', 'paper')


def load(d, name, mode='RGB'):
    for f in os.listdir(d):
        if f.endswith(f'_{name}.jpg'):
            return Image.open(os.path.join(d, f)).convert(mode)
    raise SystemExit(f'missing {name} in {d}')


def detail(img, size, sigma, gain):
    """luminance detail around 128: high-pass of the scan, scaled by gain"""
    g = np.asarray(img.convert('L').resize((size, size), Image.LANCZOS)).astype(np.float32)
    low = np.asarray(Image.fromarray(g.astype(np.uint8)).filter(ImageFilter.GaussianBlur(sigma))).astype(np.float32)
    d = (g - low) * gain + 128.0
    return Image.fromarray(np.clip(d, 0, 255).astype(np.uint8))


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    p1, p3 = sys.argv[1], sys.argv[2]
    os.makedirs(OUT, exist_ok=True)
    detail(load(p1, 'Color'), 512, 6, 2.2).save(os.path.join(OUT, 'grain.jpg'), quality=90)
    load(p1, 'NormalGL').resize((512, 512), Image.LANCZOS).save(os.path.join(OUT, 'grain_n.jpg'), quality=92)
    load(p3, 'NormalGL').resize((1024, 1024), Image.LANCZOS).save(os.path.join(OUT, 'crease_n.jpg'), quality=92)
    # crease shading: the scan's own darkening in the folds, normalised so the
    # brightest flat paper is 255
    c = np.asarray(load(p3, 'Color').convert('L').resize((1024, 1024), Image.LANCZOS)).astype(np.float32)
    flat = np.percentile(c, 97)
    ao = np.clip(c / flat, 0, 1) ** 1.4 * 255.0
    Image.fromarray(ao.astype(np.uint8)).save(os.path.join(OUT, 'crease_ao.jpg'), quality=90)
    for f in sorted(os.listdir(OUT)):
        print(f, os.path.getsize(os.path.join(OUT, f)) // 1024, 'KB')


if __name__ == '__main__':
    main()
