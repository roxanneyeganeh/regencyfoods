"""The three-up display shot, built with the real packs.

Copied from the generated version: lilac wall, butter-tan table with the horizon low in the
frame, the three standing in a row with the middle one set back, strong key from the front
left throwing long soft shadows to the right.

The loose nuts are real geometry at real scale, surfaced with the same photographs that are
printed in the pack windows - see nutprops.py. The hands are composited afterwards by
hands.py, because a modelled hand would look worse than no hand at all.
"""
import os, sys, math, random

HERE = os.path.dirname(os.path.abspath(__file__))
_a6 = open(os.path.join(HERE, 'art6.py')).read()
_a6 = _a6[:_a6.index('# ------------------------------------------------------------------ the shots')]
exec(compile(_a6, os.path.join(HERE, 'art6.py'), 'exec'), globals())

sys.path.insert(0, HERE)
import nutprops

PREVIEW = not globals().get('FINAL', False)
RES = (2200, 2200)

LILAC = '#E4B9EC'        # wall, sampled off the generated image
BUTTER = '#FCCD84'       # table


BIG = 1.30          # a touch over life size, as the reference has them


def scatter(seed=12):
    """Nuts on the table in front, and a few caught in the air above the packs."""
    rnd = random.Random(seed)
    protos = {}
    n = 0

    # on the table: grouped the way the reference groups them, almonds left, pecans in the
    # middle, pistachios right, each group loose rather than in a tidy heap
    groups = (('almond', -0.70, 17), ('pecan', 0.02, 15), ('pistachio', 0.74, 17))
    for kind, cx, count in groups:
        for _ in range(count):
            x = cx + rnd.gauss(0, 0.30)
            y = rnd.uniform(-1.42, -0.42)        # well forward of the packs: closer to the
            z = nutprops.rest_height(kind) * BIG  # lens, so they read at the size the
                                                  # reference gives them
            tilt = rnd.uniform(-14, 14)
            n += 1
            ob = nutprops.place(kind, (x, y, z),
                                (math.radians(tilt), math.radians(rnd.uniform(-10, 10)),
                                 math.radians(rnd.uniform(0, 360))), n, protos)
            ob.scale = (BIG, BIG, BIG)

    # a scatter of smaller pieces, as in the reference
    for _ in range(16):
        kind = rnd.choice(('almond', 'pecan', 'pistachio'))
        n += 1
        ob = nutprops.place(kind,
                            (rnd.uniform(-1.15, 1.15), rnd.uniform(-1.40, -0.35),
                             nutprops.rest_height(kind) * 0.40),
                            (0, 0, math.radians(rnd.uniform(0, 360))), n, protos)
        ob.scale = (0.34 * BIG,) * 3

    # in the air, above and between the packs
    air = [(-0.90, -0.75, 1.46), (-0.50, -0.55, 1.24), (-0.08, -0.80, 1.52),
           (0.24, -0.50, 1.14), (0.60, -0.70, 1.40), (0.97, -0.58, 1.22),
           (-0.28, -0.95, 1.06), (0.46, -0.92, 1.04)]
    for i, (x, y, z) in enumerate(air):
        kind = ('almond', 'pecan', 'pistachio')[i % 3]
        n += 1
        ob = nutprops.place(kind, (x, y, z),
                            tuple(math.radians(rnd.uniform(0, 360)) for _ in range(3)),
                            n, protos)
        ob.scale = (BIG, BIG, BIG)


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

    scatter()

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
