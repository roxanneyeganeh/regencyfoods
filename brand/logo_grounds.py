"""Put the logo lockup on the brand's own grounds, at exactly the size it came in at.

Only the background changes. The artwork is not redrawn, moved or rescaled: the white
logo's coverage is recovered from the supplied file - every pixel there is the orange and
the white mixed in some proportion - and that same coverage is then laid over each ground.
Antialiased edges stay antialiased, and the lockup lands on the identical pixels.
"""
import os
import numpy as np
from PIL import Image

SRC = '/mnt/user-data/uploads/0e5a2b9c-image.png'
OUT = '/home/claude/out/logo'

# from brand/design-system/tokens.json: the grounds white reads on.
# `stock` is left out on purpose - there is no green anywhere in this brand.
SYSTEM = [
    ('ink', '#12212E'),          # Prussian ink
    ('ink-2', '#42525F'),
    ('red', '#A33421'),          # Regency red, the one action colour
    ('red-deep', '#812718'),
    ('gold', '#D8AB49'),
]
# the three pack colourways, which are brand colours too
PACKS = [
    ('almond', '#4A2A14'),
    ('pecan', '#5A1F2A'),
    ('pistachio', '#1E2F55'),
]


def coverage(path=SRC):
    """How much of each pixel is logo, 0 to 1, taken from the file itself."""
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float64)
    ground = np.median(a.reshape(-1, 3)[::97], axis=0)       # the flat orange
    # p = ground + c * (white - ground); solve per channel and take the channel with the
    # largest swing, which is the least noisy
    denom = 255.0 - ground
    c = (a - ground) / np.where(denom == 0, 1, denom)
    k = int(np.argmin(denom))                                 # biggest change -> most signal
    cov = c[:, :, k] if denom[k] > 40 else c.mean(2)
    return np.clip(cov, 0.0, 1.0), ground


def build(name, hex_, cov, out_dir=OUT):
    bg = np.array([int(hex_[i:i + 2], 16) for i in (1, 3, 5)], dtype=np.float64)
    out = bg + cov[:, :, None] * (255.0 - bg)
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, 'Regency-Foods-logo-%s.png' % name)
    Image.fromarray(np.rint(out).astype(np.uint8)).save(path)
    return path


if __name__ == '__main__':
    cov, ground = coverage()
    print('source ground #%02X%02X%02X' % tuple(int(v) for v in ground),
          ' size', cov.shape[1], 'x', cov.shape[0])
    for name, hex_ in SYSTEM + PACKS:
        print(build(name, hex_, cov))
