"""The printed kraft plinth from the Retro Apartment reference.

The reference's box is corrugated kraft with a black hand-drawn pattern across it:
concentric arcs, loose rings and a few straight rules, the sort a screen-printer lays down
in one colour. This draws that at 2048 square, antialiased, so it can be mapped onto the
plinth in the scene. It is a surface the packs stand on, not decoration floating in the air.
"""
import math, random
import cairocffi as cairo

W = 2048
KRAFT = (217 / 255, 160 / 255, 105 / 255)     # sampled off the reference
INK = (0.09, 0.08, 0.07)


def draw(path='/home/claude/blend/tex/kraft-plinth.png', seed=5):
    rnd = random.Random(seed)
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, W)
    c = cairo.Context(s)
    c.set_source_rgb(*KRAFT)
    c.paint()

    # the faint corrugation of the board, running one way only
    c.set_line_width(2.0)
    c.set_source_rgba(0, 0, 0, 0.045)
    for x in range(0, W, 13):
        c.move_to(x, 0); c.line_to(x, W); c.stroke()

    c.set_source_rgb(*INK)
    c.set_line_cap(cairo.LINE_CAP_ROUND)

    # fans of concentric arcs, the dominant mark in the reference
    for _ in range(7):
        cx, cy = rnd.uniform(0, W), rnd.uniform(0, W)
        a0 = rnd.uniform(0, math.tau)
        span = rnd.uniform(0.8, 1.9)
        for i in range(rnd.randint(3, 6)):
            r = 90 + i * rnd.uniform(70, 105)
            c.set_line_width(rnd.uniform(13, 22))
            c.arc(cx, cy, r, a0, a0 + span)
            c.stroke()

    # whole rings
    for _ in range(5):
        cx, cy = rnd.uniform(0, W), rnd.uniform(0, W)
        c.set_line_width(rnd.uniform(14, 21))
        c.arc(cx, cy, rnd.uniform(70, 150), 0, math.tau)
        c.stroke()

    # a few long rules
    for _ in range(6):
        x0, y0 = rnd.uniform(0, W), rnd.uniform(0, W)
        a = rnd.choice([0, math.pi / 2]) + rnd.uniform(-0.12, 0.12)
        L = rnd.uniform(320, 820)
        c.set_line_width(rnd.uniform(12, 20))
        c.move_to(x0, y0)
        c.line_to(x0 + L * math.cos(a), y0 + L * math.sin(a))
        c.stroke()

    s.write_to_png(path)
    return path


if __name__ == '__main__':
    print(draw())
