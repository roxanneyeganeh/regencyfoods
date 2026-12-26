"""One pack per file, square on, on white. Nothing else in the frame.

These are reference packshots, not art direction: each pack centred and straight to camera,
lit evenly enough to read every line of type, on a ground that is pure white in every pixel.
The floor only catches the shadow and the white goes in underneath afterwards, so the
background is exactly #FFFFFF and the only mark on it is the pack's own contact shadow.
"""
import os, sys, math

HERE = os.path.dirname(os.path.abspath(__file__))
_a6 = open(os.path.join(HERE, 'art6.py')).read()
_a6 = _a6[:_a6.index('# ------------------------------------------------------------------ the shots')]
exec(compile(_a6, os.path.join(HERE, 'art6.py'), 'exec'), globals())

PREVIEW = not globals().get('FINAL', False)
WHITE = '#FFFFFF'
RES = (2000, 2500)

TITLE = {'almond': 'Almond', 'pecan': 'Pecan', 'pistachio': 'Pistachio'}


def render_on_flat(name, res, samples, exposure, ground):
    from PIL import Image
    configure()
    sc = bpy.context.scene
    if PREVIEW:
        res = (res[0] // 2, res[1] // 2)
        samples = max(40, samples // 3)
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.cycles.samples = samples
    sc.view_settings.exposure = exposure
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = 'RGBA'
    path = os.path.join(OUT, name + ('_preview.png' if PREVIEW else '.png'))
    sc.render.filepath = path
    print('>>> rendering', path, res, samples, flush=True)
    bpy.ops.render.render(write_still=True)
    fg = Image.open(path).convert('RGBA')
    bg = Image.new('RGBA', fg.size, tuple(int(ground[i:i + 2], 16) for i in (1, 3, 5)) + (255,))
    Image.alpha_composite(bg, fg).convert('RGB').save(path)
    print('>>> DONE', path, flush=True)
    return path


def shot(nut):
    wipe()
    fl = plane('fl', [(-14, -18, 0), (14, -18, 0), (14, 5.0, 0), (-14, 5.0, 0)],
               mat('fl', WHITE))
    fl.is_shadow_catcher = True

    P(nut, loc=(0.0, 0.0, 0.0), rot=(0, 0, 0))

    # Broad and nearly frontal, but held out to the sides of the window's reflection angle so
    # the pane does not come back down the lens; ambient carries the front.
    key = area_light('key', (-3.4, -2.6, 4.6), (0, 0, 0), (8.0, 8.0), 330)
    _aim(key, (-0.1, 0.0, 0.55))
    fill = area_light('fill', (3.8, -2.4, 3.2), (0, 0, 0), (7.0, 7.0), 150)
    _aim(fill, (0.1, 0.0, 0.50))
    _world((1.0, 1.0, 1.0), 0.05)

    _cam((0.0, -5.60, 0.62), (0.0, 0.0, 0.52), 110)
    return render_on_flat('PACK-%s-white' % TITLE[nut].lower(), RES, 170, EXPO, WHITE)


if __name__ == '__main__':
    want = [a for a in sys.argv[1:] if a in TITLE] or ['almond', 'pecan', 'pistachio']
    for n in want:
        shot(n)
    print('ALL DONE', flush=True)
