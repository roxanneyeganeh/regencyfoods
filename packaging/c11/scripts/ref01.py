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


def render_on_flat(name, res, samples, exposure, ground):
    """Render with nothing behind the packs, then lay the flat ground colour in underneath."""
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


def world_verts(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    M = ev.matrix_world
    pts = [tuple(M @ v.co) for v in me.vertices]
    ev.to_mesh_clear()
    return pts


def butt_up(mover, fixed, bin_h=0.035):
    """Slide `mover` along +X until its surface just meets `fixed`, using the real meshes.

    Guessing an offset put the two either a hair apart or inside one another. This measures
    it: both packs are binned by height and depth, and the shift is whatever the tightest
    bin allows, so they touch at their closest point and nowhere overlap."""
    A, B = world_verts(mover), world_verts(fixed)
    def binned(pts, pick):
        d = {}
        for x, y, z in pts:
            k = (round(y / bin_h), round(z / bin_h))
            d[k] = pick(d[k], x) if k in d else x
        return d
    am, bm = binned(A, max), binned(B, min)
    shared = set(am) & set(bm)
    if not shared:
        return 0.0
    shift = min(bm[k] - am[k] for k in shared)
    mover.location.x += shift
    bpy.context.view_layer.update()
    return shift


def shot():
    wipe()
    # The reference ground is ONE flat pink from top to bottom. Lit geometry can never be
    # that, so the floor is a shadow catcher on a transparent film and the pink is laid in
    # underneath afterwards: the ground comes out exactly #EAB9E0 everywhere and the only
    # thing on it is the packs' real shadow.
    fl = plane('fl', [(-16, -20, 0), (16, -20, 0), (16, 4.0, 0), (-16, 4.0, 0)],
               mat('fl', OLURA_PINK))
    fl.is_shadow_catcher = True

    # one standing, one tipped onto its corner and leaning against it, the two almost on
    # the same line so the leaning pack reads as resting on the other, not sitting in front
    # Both on the SAME depth line. The tipped pack's top corner is placed so it lands on
    # the standing pack's left face: leaning on it, not standing in front of it.
    stand = P('pecan', loc=(0.44, 0.08, 0.0), rot=(0, 0, 0))
    lean = tip('pistachio', -1.30, 0.08, 45)
    print('>>> closed the gap by', round(butt_up(lean, stand), 4), flush=True)

    # The reference ground is one flat pink with no falloff, so the light has to be large,
    # far back and nearly frontal; a weak wide sun supplies the one soft contact shadow.
    area_light('key', (-1.6, -7.0, 3.6), (math.radians(-16), 0, math.radians(-12)),
               (11.0, 11.0), 1400)
    area_light('fill', (4.0, -6.0, 2.4), (math.radians(-6), 0, math.radians(26)),
               (9.0, 9.0), 700)
    sun(0.9, (66, 0, -24), angle=1.1)
    _world((0.92, 0.72, 0.88), 0.30)

    _cam((-0.14, -7.40, 1.48), (-0.14, 0.0, 0.72), 95)
    return render_on_flat('REF01-olura', P54, 150, EXPO, OLURA_PINK)


shot()
print('ALL DONE', flush=True)
