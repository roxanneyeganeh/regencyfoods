"""Reference 01 — studiokrios / Olura.

Copied element for element: flat lilac-pink sweep with no visible horizon, one pack standing
at the right of frame and a second tipped onto its corner, leaning against it, camera straight on at eye level with a long lens so the faces stay square,
flat even light and one soft contact shadow. Nothing else in the frame.
"""
import os, sys, math

HERE = os.path.dirname(os.path.abspath(__file__))
_a6 = open(os.path.join(HERE, 'art6.py')).read()
_a6 = _a6[:_a6.index('# ------------------------------------------------------------------ the shots')]
exec(compile(_a6, os.path.join(HERE, 'art6.py'), 'exec'), globals())

PREVIEW = not globals().get('FINAL', False)

OLURA_PINK = '#EAB9E0'          # sampled off the reference


def tip(nut, x, y, deg=45):
    """Tip a pack onto its bottom corner, the way the blue box leans in the reference, and
    sit it back down so that corner touches the floor instead of sinking through it."""
    a = math.radians(deg)
    half = PACK_W / 2.0
    drop = min(-sx * half * math.sin(a) for sx in (-1.0, 1.0))   # lowest base corner
    ob = P(nut, loc=(x, y, -drop), rot=(0, deg, 0))
    return ob


def shot():
    wipe()
    seamless(OLURA_PINK, wall_y=3.0, high=11.0)

    # one standing, one tipped onto its corner and leaning against it, the two almost on
    # the same line so the leaning pack reads as resting on the other, not sitting in front
    P('pecan', loc=(0.44, 0.08, 0.0), rot=(0, 0, 0))
    tip('pistachio', -0.80, -0.20, 45)

    # The reference ground is one flat pink with no falloff, so the light has to be large,
    # far back and nearly frontal; a weak wide sun supplies the one soft contact shadow.
    area_light('key', (-1.6, -7.0, 3.6), (math.radians(-16), 0, math.radians(-12)),
               (11.0, 11.0), 1400)
    area_light('fill', (4.0, -6.0, 2.4), (math.radians(-6), 0, math.radians(26)),
               (9.0, 9.0), 700)
    area_light('wash', (0.0, -2.0, 6.0), (0, 0, 0), (14.0, 14.0), 500)
    sun(0.9, (66, 0, -24), angle=1.1)
    _world((0.92, 0.72, 0.88), 0.30)

    _cam((-0.08, -7.75, 1.45), (-0.13, 0.0, 0.75), 95)
    return _shot_render('REF01-olura', P54, 150, EXPO)


shot()
print('ALL DONE', flush=True)
