"""Build the handwriting fonts for notes and wall writing.

    python3 tools/build/subset_fonts.py <downloaded-fonts-dir>

<downloaded-fonts-dir> holds the original OFL fonts from google/fonts
(caveat/Caveat[wght].ttf, reeniebeanie/ReenieBeanie.ttf, longcang/LongCang-Regular.ttf,
each folder with its OFL.txt). Writes WOFF2 files to public/fonts/hand/:
Latin fonts keep Basic Latin + Latin-1 punctuation; the Chinese font keeps only
the characters used anywhere in src/game/strings.js (plus ASCII and common
CJK punctuation), so rerun this whenever Chinese text changes.
"""
import os
import re
import shutil
import sys

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'public', 'fonts', 'hand')

LATIN = ''.join(chr(c) for c in range(0x20, 0x7F)) + '‘’“”–—…•·°×'
CJK_PUNCT = '，。、；：？！“”‘’（）《》〈〉【】—…·～「」『』　'

FONTS = [
    # (source path in the download dir, output name, keep)
    ('reeniebeanie/ReenieBeanie.ttf', 'ReenieBeanie.woff2', 'latin'),
    ('caveat/Caveat[wght].ttf', 'Caveat.woff2', 'latin'),
    ('longcang/LongCang-Regular.ttf', 'LongCang.woff2', 'cjk'),
]


def used_cjk():
    src = open(os.path.join(ROOT, 'src', 'game', 'strings.js'), encoding='utf-8').read()
    chars = set(ch for ch in src if ord(ch) > 0x2E7F)
    return ''.join(sorted(chars))


def build(src, dst, text):
    font = TTFont(src)
    opts = subset.Options()
    opts.flavor = 'woff2'
    opts.layout_features = ['*']
    opts.name_IDs = ['*']
    opts.name_languages = ['*']
    opts.notdef_outline = True
    opts.glyph_names = False
    opts.hinting = False
    sub = subset.Subsetter(options=opts)
    sub.populate(text=text)
    sub.subset(font)
    cmap = font.getBestCmap()
    missing = [ch for ch in text if ord(ch) > 0x20 and ord(ch) not in cmap]
    font.flavor = 'woff2'
    font.save(dst)
    return len(cmap), missing


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    dl = sys.argv[1]
    os.makedirs(OUT, exist_ok=True)
    cjk = used_cjk()
    for rel, name, keep in FONTS:
        text = LATIN + (cjk + CJK_PUNCT if keep == 'cjk' else '')
        n, missing = build(os.path.join(dl, rel), os.path.join(OUT, name), text)
        lic = os.path.join(dl, os.path.dirname(rel), 'OFL.txt')
        shutil.copyfile(lic, os.path.join(OUT, name.replace('.woff2', '-OFL.txt')))
        size = os.path.getsize(os.path.join(OUT, name))
        print(f'{name}: {n} glyphs, {size // 1024} KB' + (f', MISSING {"".join(missing)}' if missing else ''))


if __name__ == '__main__':
    main()
