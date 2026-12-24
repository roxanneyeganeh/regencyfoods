"""Lay a ground colour under the spin frames and encode the film.

The spin is rendered once with nothing behind the pack, so the backdrop is a decision made
here rather than in Blender. Each colourway is three colours, one per pack, cut on the same
frames as the rotation - the approved film's timing, untouched.

Usage:  spin_grade.py [--4k] <name> [<name> ...]      (no names = all of them)
"""
import os, subprocess, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
FOURK = '--4k' in sys.argv
FRAMES = os.path.join(HERE, 'renders', 'spin-c11-4k' if FOURK else 'spin-c11')
TAG = '4k' if FOURK else '1080'
OUT = '/home/claude/out/spin'

FPS = 30
CUTS = 6
ORDER = ['almond', 'pistachio', 'pecan']

# Every colour below is from the range: the three pack grounds and the three tints printed
# on them. No green appears in this brand, so none appears here.
BROWN, MAROON, NAVY = '#4A2A14', '#5A1F2A', '#1E2F55'
PEACH, BLUSH, PALE = '#F4C7A1', '#E9A8A0', '#BFD3E8'
BONE, SHELL, SLATE = '#F2E8DA', '#EADFD2', '#6E7F96'

SETS = {
    # what is on file today: each pack standing on its own printed tint
    'approved': {'almond': PEACH, 'pistachio': PALE, 'pecan': BLUSH},
    # each pack on another colourway's tint, so the ground never matches the print
    'crossed': {'almond': PALE, 'pistachio': BLUSH, 'pecan': PEACH},
    # the dark grounds: each pack on a different one of the three pack colours
    'deep': {'almond': NAVY, 'pistachio': MAROON, 'pecan': BROWN},
    # one ground the whole way through, so the three read as one range rather than three cuts
    'bone': {'almond': BONE, 'pistachio': BONE, 'pecan': BONE},
    # warm paper for the two warm packs, cool slate for the pistachio
    'paper': {'almond': SHELL, 'pistachio': SLATE, 'pecan': BONE},
}


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def build(name, scheme, keep_frames=False):
    files = sorted(f for f in os.listdir(FRAMES) if f.endswith('.png'))
    if not files:
        raise SystemExit('no frames in ' + FRAMES)
    per_cut = len(files) // CUTS
    work = os.path.join(FRAMES, '_graded_' + name)
    os.makedirs(work, exist_ok=True)
    grounds = {}
    for i, fn in enumerate(files):
        nut = ORDER[min(CUTS - 1, i // per_cut) % 3]
        fg = Image.open(os.path.join(FRAMES, fn)).convert('RGBA')
        bg = grounds.get(nut)
        if bg is None or bg.size != fg.size:
            bg = grounds[nut] = Image.new('RGBA', fg.size, rgb(scheme[nut]) + (255,))
        Image.alpha_composite(bg, fg).convert('RGB').save(
            os.path.join(work, 'f%04d.png' % i))
    os.makedirs(OUT, exist_ok=True)
    out = os.path.join(OUT, 'C11-spin-%s-%s.mp4' % (TAG, name))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS),
                    '-i', os.path.join(work, 'f%04d.png'),
                    '-c:v', 'libx264', '-crf', '17', '-preset', 'slow',
                    '-pix_fmt', 'yuv420p', out], check=True)
    if not keep_frames:
        for f in os.listdir(work):
            os.remove(os.path.join(work, f))
        os.rmdir(work)
    print('>>>', out, flush=True)
    return out


if __name__ == '__main__':
    names = [a for a in sys.argv[1:] if a in SETS] or list(SETS)
    for n in names:
        build(n, SETS[n])
