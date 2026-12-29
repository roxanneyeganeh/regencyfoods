"""The scattered-pile shot, built with the real packs.

The generated version had the right idea and invented the artwork: misspelt names, a
wordmark that is not ours, type that does not line up. This is the same composition made
from the actual packs - the real wall of type, the real window, the real badge - laid face
up in a loose pile that runs off every edge of the frame.

Overhead, long lens so the faces stay square, three shallow layers so the pack edges read
against each other, warm even light with enough direction to separate them.
"""
import os, sys, math, random

HERE = os.path.dirname(os.path.abspath(__file__))
_a7 = open(os.path.join(HERE, 'art7.py')).read()
_a7 = _a7[:_a7.index('S = {}')]
exec(compile(_a7, os.path.join(HERE, 'art7.py'), 'exec'), globals())

PREVIEW = not globals().get('FINAL', False)
RES = (2000, 2500)
NUTS = ['almond', 'pecan', 'pistachio']


def shot(seed=4):
    rnd = random.Random(seed)
    wipe()

    # a ground only so the pile has something to cast onto; it is never seen
    plane('fl', [(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], mat('fl', '#2A1C14'))

    made = {}
    lie = lie_h()
    # Jittered grid wider than the frame on every side, so the pile runs off the edges
    # rather than stopping inside them. Three layers, each lifted by a fraction of the
    # pack's own thickness so neighbours overlap instead of stacking into a tower.
    placed = []
    for row in range(-3, 4):
        for col in range(-3, 4):
            x = col * 0.60 + rnd.uniform(-0.17, 0.17)
            y = row * 0.62 + rnd.uniform(-0.17, 0.17)
            if abs(x) > 2.0 or abs(y) > 2.4:
                continue
            layer = rnd.choice((0, 0, 1, 1, 2))
            rz = rnd.uniform(-38, 38)
            nut = NUTS[(row + col) % 3] if rnd.random() < 0.7 else rnd.choice(NUTS)
            placed.append((nut, x, y, rz, layer))

    # draw the lower layers first so the ones on top really do sit on top
    for nut, x, y, rz, layer in sorted(placed, key=lambda p: p[4]):
        lay(nut, x, y, rz, made, lift=layer * 0.42)

    # one pack sitting proud in the middle, square to the camera, as the hero
    lay('almond', 0.02, -0.06, -4, made, lift=3 * 0.42)

    key = area_light('key', (-2.6, -2.2, 6.0), (0, 0, 0), (9.0, 9.0), 700,
                     colour=(1.0, 0.97, 0.93))
    _aim(key, (0.0, 0.0, lie))
    fill = area_light('fill', (3.0, 2.4, 5.0), (0, 0, 0), (9.0, 9.0), 295,
                      colour=(1.0, 0.96, 0.92))
    _aim(fill, (0.0, 0.0, lie))
    _world((0.86, 0.80, 0.74), 0.085)

    _cam((0.03, -0.04, 6.30), (0.0, 0.0, lie), 95)
    return _shot_render('C11-pile', RES, 150, EXPO)


if __name__ == '__main__':
    shot()
    print('ALL DONE', flush=True)
