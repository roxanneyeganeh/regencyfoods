"""Put the hands back, by lifting them off the reference rather than modelling them.

A hand modelled in Blender by me would look worse than no hand. The reference already has
two, lit from the front against a flat lilac wall, which makes them straightforward to cut
out: everything that is not the wall, inside the corner each hand comes in from.

They are then scaled and placed so the pinch lands on the top corner of the outer packs in
the render, and the edge is feathered so it does not sit on the image like a sticker.
"""
import os
import numpy as np
from PIL import Image, ImageFilter

REF = '/mnt/user-data/uploads/b06aa12e-image.png'
WALL = (228, 185, 236)          # the reference's lilac, sampled


def _fill_small_holes(mask, max_frac):
    """Shadowed knuckles and nails fail a skin test and leave pinholes. Fill any gap that
    does not reach the edge of the crop and is small; the big gap inside the pinch is the
    pack showing through, and that one has to stay open."""
    from collections import deque
    h, w = mask.shape
    hole = ~mask
    outside = np.zeros_like(mask)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if hole[y, x] and not outside[y, x]:
                outside[y, x] = True
                q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if hole[y, x] and not outside[y, x]:
                outside[y, x] = True
                q.append((y, x))
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and hole[ny, nx] and not outside[ny, nx]:
                outside[ny, nx] = True
                q.append((ny, nx))
    enclosed = hole & ~outside
    limit = max_frac * mask.sum()
    out = mask.copy()
    visited = np.zeros_like(mask)
    for sy in range(h):
        for sx in range(w):
            if enclosed[sy, sx] and not visited[sy, sx]:
                comp, qq = [], deque([(sy, sx)])
                visited[sy, sx] = True
                while qq:
                    y, x = qq.popleft()
                    comp.append((y, x))
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        ny, nx = y + dy, x + dx
                        if 0 <= ny < h and 0 <= nx < w and enclosed[ny, nx] and not visited[ny, nx]:
                            visited[ny, nx] = True
                            qq.append((ny, nx))
                if len(comp) <= limit:
                    for y, x in comp:
                        out[y, x] = True
    return out


def cut(side, pad=6):
    """Everything that is not wall, in the top corner the hand enters from."""
    im = Image.open(REF).convert('RGB')
    W, H = im.size
    box = (0, 0, int(W * 0.30), int(H * 0.32)) if side == 'left' else \
          (int(W * 0.70), 0, W, int(H * 0.34))
    crop = im.crop(box)
    a = np.asarray(crop, int)
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    dist = np.sqrt(((a - np.array(WALL)) ** 2).sum(2))
    # Skin only. Taking everything that is not wall dragged the pack along with the hand,
    # because the hand is holding it; skin is bright, and reddest of the three channels.
    keep = (dist > 36) & (r > 88) & (r > g + 8) & (g > b + 2) & \
           ((r - b) > 18) & ((r - b) < 140)

    # keep only the blob that touches the outer edge: that is the arm, not a stray nut
    from collections import deque
    h, w = keep.shape
    seen = np.zeros_like(keep)
    q = deque()
    edge = range(h) if side == 'left' else range(h)
    for y in edge:
        x = 0 if side == 'left' else w - 1
        if keep[y, x] and not seen[y, x]:
            seen[y, x] = True
            q.append((y, x))
    for x in range(w):                      # the hand also meets the top edge
        if keep[0, x] and not seen[0, x]:
            seen[0, x] = True
            q.append((0, x))
    while q:
        y, x = q.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and keep[ny, nx] and not seen[ny, nx]:
                seen[ny, nx] = True
                q.append((ny, nx))

    seen = _fill_small_holes(seen, max_frac=0.035)
    alpha = Image.fromarray((seen * 255).astype(np.uint8))
    # close the pinholes the skin test leaves in nails and shadowed knuckles
    alpha = alpha.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(3))
    alpha = alpha.filter(ImageFilter.GaussianBlur(1.2))
    out = crop.convert('RGBA')
    out.putalpha(alpha)
    return out.crop(out.getbbox())


def _arm_reaches(hand, x, W, side):
    """True when the cut arm already runs off the side of the frame it came in from."""
    return (x <= 0) if side == 'left' else (x + hand.width >= W)


def _pinch(hand):
    """Where the fingers meet: the lowest opaque pixel, which is the thumb and fingertip."""
    a = np.asarray(hand)[:, :, 3]
    ys, xs = np.nonzero(a > 140)
    y = ys.max()
    band = xs[ys > y - max(3, hand.height // 40)]
    return int(band.mean()), int(y)


def place(render_path, out_path, pinch_left, pinch_right, hand_w=0.14):
    """pinch_* are where the fingers should land, as fractions of the render's width and
    height; hand_w is the hand's width as a fraction of the render width."""
    base = Image.open(render_path).convert('RGBA')
    W, H = base.size
    for side, pinch in (('left', pinch_left), ('right', pinch_right)):
        hand = cut(side)
        w = max(1, int(W * hand_w))
        hand = hand.resize((w, round(hand.height * w / hand.width)), Image.LANCZOS)
        hx, hy = _pinch(hand)
        x = int(W * pinch[0]) - hx
        y = int(H * pinch[1]) - hy
        # The arm has to leave the frame by the edge it came in from. Nothing is painted to
        # make that happen - the hand is simply scaled up until the real arm reaches, which
        # is what the reference does. Anything drawn in its place is invention and looks it.
        grow = 0
        while not _arm_reaches(hand, x, W, side) and grow < 40:
            grow += 1
            w2 = int(w * (1 + 0.025 * grow))
            hand = cut(side)
            hand = hand.resize((w2, round(hand.height * w2 / hand.width)), Image.LANCZOS)
            hx, hy = _pinch(hand)
            x = int(W * pinch[0]) - hx
            y = int(H * pinch[1]) - hy
        base.alpha_composite(hand, (x, y))
    base.convert('RGB').save(out_path)
    print(out_path, base.size)
    return out_path
