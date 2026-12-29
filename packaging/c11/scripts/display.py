"""The three-up display shot, built with the real packs.

Copied from the generated version: lilac wall, butter-tan table with the horizon low in the
frame, the three standing in a row with the middle one set back, strong key from the front
left throwing long soft shadows to the right.

Two things in the generated image are not here, and are not things I can fake honestly: the
hands holding the outer packs, and the nuts in mid-air. Loose nuts have been tried in this
scene before and read as coffee beans at every size and colour, so the table is left clean
rather than filled with something wrong.
"""
import os, sys, math

HERE = os.path.dirname(os.path.abspath(__file__))
_a6 = open(os.path.join(HERE, 'art6.py')).read()
_a6 = _a6[:_a6.index('# ------------------------------------------------------------------ the shots')]
exec(compile(_a6, os.path.join(HERE, 'art6.py'), 'exec'), globals())

PREVIEW = not globals().get('FINAL', False)
RES = (2200, 2200)

LILAC = '#E4B9EC'        # wall, sampled off the generated image
BUTTER = '#FCCD84'       # table


def shot():
    wipe()
    WALL_Y = 1.15
    plane('floor', [(-9, -9, 0), (9, -9, 0), (9, WALL_Y, 0), (-9, WALL_Y, 0)],
          mat('fl', BUTTER, rough=0.95, spec=0.05))
    plane('wall', [(-9, WALL_Y, 0), (9, WALL_Y, 0), (9, WALL_Y, 7), (-9, WALL_Y, 7)],
          mat('wl', LILAC, rough=0.96, spec=0.04))

    # three in a row, the middle one set back, the outer two leaning out a touch
    P('almond', loc=(-0.58, -0.02, 0.0), rot=(0, -3, 6))
    P('pecan', loc=(0.0, 0.26, 0.0), rot=(0, 0, 0))
    P('pistachio', loc=(0.58, -0.02, 0.0), rot=(0, 3, -6))

    # key high on the front left: that is where the generated image's shadows come from,
    # running back and to the right across the table
    key = area_light('key', (-3.2, -3.0, 3.9), (0, 0, 0), (3.6, 3.6), 350,
                     colour=(1.0, 0.98, 0.95))
    _aim(key, (0.0, 0.05, 0.55))
    fill = area_light('fill', (3.4, -2.8, 1.9), (0, 0, 0), (6.0, 6.0), 92,
                      colour=(1.0, 0.97, 0.96))
    _aim(fill, (0.1, 0.05, 0.50))
    _world((0.92, 0.84, 0.92), 0.055)

    _cam((0.0, -4.60, 0.60), (0.0, 0.05, 0.56), 85)
    return _shot_render('C11-display', RES, 160, EXPO)


if __name__ == '__main__':
    shot()
    print('ALL DONE', flush=True)
