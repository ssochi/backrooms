#!/usr/bin/env python3
"""
Contact sheet of the prop preview renders (needs Pillow):

  python3 tools/blender/props/contact_sheet.py PREVIEW_DIR OUT.png [--all] [--cols 4] [--cell 480]

Labels each cell with the prop name, glTF dimensions (W x H x D) and triangle
count read from the GLBs in public/models/props. Without --all only the first
view of every prop is used.
"""
import glob
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True     # keep __pycache__ out of the repo
sys.path.insert(0, HERE)
import inspect_glb  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
ORDER = ['troffer_1200', 'exit_door', 'exit_sign', 'tripod_camcorder', 'flight_case', 'rope_spool',
         'office_chair', 'cardboard_box', 'air_vent', 'wall_outlet', 'breaker_panel', 'portal_frame', 'desk_crt',
         'sheet_sofa', 'sheet_armchair', 'sheet_table', 'sheet_dresser', 'floor_lamp', 'price_tag', 'sign_closing',
         'wall_poster_closing', 'shelf_rack', 'checkout_counter', 'radio_portable', 'filing_cabinet',
         'grandfather_clock', 'bookshelf', 'tv_stand', 'sideboard', 'armchair', 'rug', 'portrait', 'backpack',
         'pool_ladder', 'interior_door', 'growth_a', 'growth_b', 'growth_c']


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    prev, out = args[0], args[1]
    allv = '--all' in sys.argv
    cols = int(sys.argv[sys.argv.index('--cols') + 1]) if '--cols' in sys.argv else 4
    cw = int(sys.argv[sys.argv.index('--cell') + 1]) if '--cell' in sys.argv else 480
    ch = cw * 3 // 4
    lab = 26
    try:
        font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 15)
    except OSError:
        font = ImageFont.load_default()
    cells = []
    for name in ORDER:
        files = sorted(glob.glob(os.path.join(prev, f'{name}.png')) + glob.glob(os.path.join(prev, f'{name}_*.png')))
        if not files:
            continue
        glb = os.path.join(ROOT, 'public', 'models', 'props', f'{name}.glb')
        info = ''
        if os.path.exists(glb):
            s = inspect_glb.summarize(glb)
            d = s['dims']
            info = f"{d[0]:.2f} x {d[1]:.2f} x {d[2]:.2f} m  {s['tris']} tris"
        for i, f in enumerate(files if allv else files[:1]):
            cells.append((f'{name}' + (f' ({i + 1})' if allv else ''), info, f))
    rows = (len(cells) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * cw, rows * (ch + lab)), (24, 24, 24))
    dr = ImageDraw.Draw(sheet)
    for k, (title, info, f) in enumerate(cells):
        im = Image.open(f).convert('RGB').resize((cw, ch), Image.LANCZOS)
        x, y = (k % cols) * cw, (k // cols) * (ch + lab)
        sheet.paste(im, (x, y + lab))
        dr.text((x + 6, y + 5), title, fill=(235, 235, 235), font=font)
        dr.text((x + cw - 6, y + 5), info, fill=(170, 200, 170), font=font, anchor='ra')
    sheet.save(out)
    print('wrote', out, sheet.size)


if __name__ == '__main__':
    main()
