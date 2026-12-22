"""Reference 03 — the Goshen Coffee shot.

Copied: the three of them standing in a row with an even gap between each, square to the
camera at pack height, one flat pink from edge to edge, light almost frontal so the faces
are evenly lit and each pack lays a soft shadow back and to the left. Nothing else.

Same ground trick as REF01: the floor only catches the shadow and the flat colour is laid
in underneath, so the pink is one value everywhere instead of falling off toward the camera.
"""
import os, sys, math

HERE = os.path.dirname(os.path.abspath(__file__))
_a6 = open(os.path.join(HERE, 'art6.py')).read()
_a6 = _a6[:_a6.index('# ------------------------------------------------------------------ the shots')]
exec(compile(_a6, os.path.join(HERE, 'art6.py'), 'exec'), globals())

PREVIEW = not globals().get('FINAL', False)

GOSHEN_PINK = '#E9B3CC'       # sampled off the reference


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
    print('>>> rendering', path, res, samples, 'samples', flush=True)
    bpy.ops.render.render(write_still=True)
    fg = Image.open(path).convert('RGBA')
    bg = Image.new('RGBA', fg.size, tuple(int(ground[i:i + 2], 16) for i in (1, 3, 5)) + (255,))
    Image.alpha_composite(bg, fg).convert('RGB').save(path)
    print('>>> DONE', path, flush=True)
    return path


def shot():
    wipe()
    fl = plane('fl', [(-16, -20, 0), (16, -20, 0), (16, 5.0, 0), (-16, 5.0, 0)],
               mat('fl', GOSHEN_PINK))
    fl.is_shadow_catcher = True

    GAP = 0.778        # pack width plus the reference's gap between neighbours
    for nut, x in (('pistachio', -GAP), ('almond', 0.0), ('pecan', GAP)):
        P(nut, loc=(x, 0.0, 0.0), rot=(0, 0, 0))

    # nearly frontal, high and a touch to the right: even faces, and the shadow runs back
    # and to the left the way it does in the reference
    key = area_light('key', (-3.0, -5.6, 4.2), (0, 0, 0), (7.0, 7.0), 900)
    _aim(key, (0.0, 0.1, 0.55))
    fill = area_light('fill', (4.2, -5.0, 2.0), (0, 0, 0), (7.0, 7.0), 340)
    _aim(fill, (0.0, 0.1, 0.50))
    sun(0.5, (58, 0, -26), angle=1.0)
    _world((0.90, 0.74, 0.82), 0.13)

    _cam((0.0, -7.30, 0.60), (0.0, 0.0, 0.52), 100)
    return render_on_flat('REF03-goshen', PSQ, 160, EXPO, GOSHEN_PINK)


shot()
print('ALL DONE', flush=True)
