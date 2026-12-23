"""The approval flat: front and back of all three packs, laid out on white.

This sheet is what every render gets checked against, so it has to be rebuildable rather
than something assembled by hand once. It reads the textures c11.py writes.
"""
import os
from PIL import Image, ImageDraw, ImageFont

TEX = '/home/claude/blend/tex'
FONT = '/home/claude/fonts/LibreFranklin.ttf'
OUT = '/home/claude/out/C11-APPROVAL-flat.png'

NUTS = [('almond', 'Almond'), ('pecan', 'Pecan'), ('pistachio', 'Pistachio')]
PANEL_W = 760                 # each pack panel
GAP = 30                      # between the two panels, and the margin
LABEL_H = 46
WHITE = (255, 255, 255)
GREY = (90, 90, 92)


def label_font(size=25):
    f = ImageFont.truetype(FONT, size)
    f.set_variation_by_axes([450])
    return f


def build(path=OUT):
    f = label_font()
    panels = []
    for key, name in NUTS:
        row = []
        for face in ('front', 'back'):
            im = Image.open(os.path.join(TEX, f'pouch-{key}-{face}.png')).convert('RGB')
            h = round(im.height * PANEL_W / im.width)
            row.append((f'{name} — {face}', im.resize((PANEL_W, h), Image.LANCZOS)))
        panels.append(row)

    row_h = max(im.height for row in panels for _, im in row) + LABEL_H + GAP
    W = GAP + PANEL_W * 2 + GAP + GAP
    H = GAP + row_h * len(panels)
    sheet = Image.new('RGB', (W, H), WHITE)
    d = ImageDraw.Draw(sheet)
    for r, row in enumerate(panels):
        y = GAP + r * row_h
        for c, (text, im) in enumerate(row):
            x = GAP + c * (PANEL_W + GAP)
            d.text((x, y), text, font=f, fill=GREY)
            sheet.paste(im, (x, y + LABEL_H))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    sheet.save(path)
    print(path, sheet.size)
    return path


if __name__ == '__main__':
    build()
