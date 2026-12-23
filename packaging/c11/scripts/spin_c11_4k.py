"""The 360 spin, rendered from the CURRENT approved C11 artwork.

The spin that was on file came from before the artwork was fixed: it had type running up the
side gussets, and an old back. The approved pack has clean gussets and the back that was
signed off, so the whole film had to be rendered again rather than patched.

Two changes to the old spin's rig:
  * the backdrops. The old set put the pecan pack on green, and there is no green anywhere in
    this brand. Each pack now sits on a ground taken from the range's own palette.
  * resolution: 1920x1080 rather than 1280x720.

Everything else - the timing, the one unbroken linear turn, the six cuts locked to the
rotation, the exposure - is the approved spin's, untouched.
"""
import os, sys, math

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'scene.py')).read()
_src = _src[:_src.index('SCENES = {')]
# Surgical hook inside spin(), right after it finishes setting up the render: this is the
# one point where the backdrop object and the scene settings both exist and nothing later
# overwrites them.
_anchor = '    sc.view_settings.exposure = expo\n'
assert _src.count(_anchor) == 1
_src = _src.replace(_anchor, _anchor + '    _spin_hook(sc, bd)\n')
exec(compile(_src, os.path.join(HERE, 'scene.py'), 'exec'), globals())


def _rgb(hex_):
    return tuple(int(hex_[i:i + 2], 16) / 255.0 for i in (1, 3, 5))


# brand grounds only, and no green: each pack on another colourway's tint
SPIN_BG = {'almond':    _rgb('#1E2F55'),     # pistachio navy
           'pistachio': _rgb('#F4C7A1'),     # almond's peach
           'pecan':     _rgb('#BFD3E8')}     # pistachio's pale blue

SPIN_RES_OVERRIDE = (3840, 2160)
SPIN_OUT_OVERRIDE = 'spin-c11-4k'

# The backdrop never lit anything - it was emission visible to camera rays only - so it can
# be left out of the render entirely and laid in afterwards. One pass of 102 frames then
# serves any number of colourways, instead of an hour and a half per colour.
TRANSPARENT = True


def _spin_hook(sc, bd):
    """Hide the backdrop and render RGBA, so the ground can be chosen after the fact."""
    if not TRANSPARENT:
        return
    bd.hide_render = True
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = 'RGBA'


if __name__ == '__main__':
    only = [int(a) for a in sys.argv[1:] if a.isdigit()]
    if only:
        SPIN_ONLY = only
    spin(samples=48)
    print('ALL DONE', flush=True)
