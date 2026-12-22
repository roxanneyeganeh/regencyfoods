"""The printed plinth the packs stand on, in our own language rather than a generic doodle.

The reference's box is kraft board with a one-colour print on it. What goes on ours is the
pack's own device: a wall of repeated type, the three nut names with their descriptors
woven through in a lighter tint, set in the pack's typeface at the pack's tight leading.
It reads as the same brand carried onto the shipper.

The wordmark is never typed, here or anywhere: the plinth carries product words only.
"""
import random
from PIL import Image, ImageDraw, ImageFont

W = 2048
FONT = '/home/claude/fonts/LibreFranklin.ttf'

KRAFT = (214, 163, 112)          # the board, sampled off the reference
INK = (58, 33, 18)               # almond brown, the darkest ground in the range
TINT = (150, 104, 66)            # the descriptors, the way they sit back on the pack

NAMES = ['ALMOND', 'PECAN', 'PISTACHIO']
DESCS = ['100% RAW ORGANIC', 'MILDLY ROASTED', 'ROASTED IN THE SHELL']

SIZE = 104
LEADING = 1.08
SPACE = 0.34                      # word spacing, as a fraction of the size


def _font(weight=800):
    f = ImageFont.truetype(FONT, SIZE)
    f.set_variation_by_axes([weight])
    return f


def draw(path='/home/claude/blend/tex/kraft-plinth.png', seed=11):
    rnd = random.Random(seed)
    im = Image.new('RGB', (W, W), KRAFT)
    d = ImageDraw.Draw(im)

    # the board's flutes, barely there
    for x in range(0, W, 14):
        d.line([(x, 0), (x, W)], fill=(205, 155, 106), width=2)

    f = _font()
    gap = int(SIZE * SPACE)
    step = int(SIZE * LEADING * 1.34)
    since = 9
    y = -int(step * 0.4)
    while y < W:
        x = -rnd.randint(0, int(SIZE * 5))
        while x < W:
            if since >= 4 and rnd.random() < 0.26:
                word, colour = DESCS[rnd.randrange(3)], TINT
                since = 0
            else:
                word, colour = NAMES[rnd.randrange(3)], INK
                since += 1
            d.text((x, y), word, font=f, fill=colour)
            x += int(d.textlength(word, font=f)) + gap
        y += step

    im.save(path)
    return path


if __name__ == '__main__':
    print(draw())
