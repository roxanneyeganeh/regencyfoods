"""Art direction, second pass: ideas rather than camera angles.

The first set was ten lighting setups on a seamless sweep, which is what a product
photographer does when nobody has decided anything. These start from a thought about what
the pack IS — a printed surface, a block of colour, a unit that repeats — and build the
picture around that. Several use no sweep at all: hard horizons, flat colour fields, a
mirror, a backdrop carrying the pack's own typography.
"""
import os, sys, math, random

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'scene.py')).read()
_src = _src[:_src.rindex('SCENES[SCENE]()')]
exec(compile(_src, os.path.join(HERE, 'scene.py'), 'exec'), globals())

PREVIEW = not globals().get('FINAL', False)
P43, P54, PSQ, PWIDE = (2000, 1500), (1500, 1875), (1700, 1700), (2600, 1200)

GROUND = {'almond': '#4A2A14', 'pecan': '#5A1F2A', 'pistachio': '#1E2F55'}
TINT = {'almond': '#F4C7A1', 'pecan': '#E9A8A0', 'pistachio': '#BFD3E8'}
TONAL = {'almond': '#6E4228', 'pecan': '#7A2E3B', 'pistachio': '#2C4473'}
BONE, INK, STONE = '#EDE7DD', '#101012', '#B3AC9E'


def hexlin(h):
    return srgb_lin(tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)))


def clone(ob, loc, rot_z=0.0, rot=None, scale=None):
    n = ob.copy()
    bpy.context.collection.objects.link(n)
    n.location = loc
    n.rotation_euler = rot if rot is not None else (0, 0, math.radians(rot_z))
    if scale:
        n.scale = scale
    return n


def sun(energy, rot, angle=0.6):
    li = bpy.data.lights.new('sun', 'SUN')
    li.energy = energy
    li.angle = math.radians(angle)
    ob = bpy.data.objects.new('sun', li)
    ob.rotation_euler = tuple(math.radians(a) for a in rot)
    bpy.context.collection.objects.link(ob)
    return ob


def _plane(name, verts, mat):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new(v) for v in verts])
    uv = bm.loops.layers.uv.new()
    for i, l in enumerate(f.loops):
        l[uv].uv = [(0, 0), (1, 0), (1, 1), (0, 1)][i]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    return ob


def _mat(name, colour=None, image=None, rough=0.92, spec=0.2):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = rough
    if 'Specular IOR Level' in b.inputs:
        b.inputs['Specular IOR Level'].default_value = spec
    if image:
        t = m.node_tree.nodes.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(os.path.join(TEX, image), check_existing=True)
        m.node_tree.links.new(t.outputs['Color'], b.inputs['Base Color'])
    else:
        b.inputs['Base Color'].default_value = (*colour, 1)
    return m


def hard_set(wall_colour=None, wall_image=None, floor_colour=None, floor_rough=0.92,
             floor_spec=0.2, wall_y=2.6, span=11.0, high=7.0):
    """A flat back wall meeting a flat floor: a hard horizon, not a seamless sweep. The
    horizon is the whole point - it gives the picture a graphic edge a cyclorama cannot."""
    w = _mat('wall', hexlin(wall_colour) if wall_colour else None, wall_image)
    f = _mat('floor', hexlin(floor_colour or wall_colour or BONE),
             rough=floor_rough, spec=floor_spec)
    _plane('backwall', [(-span, wall_y, 0), (span, wall_y, 0),
                        (span, wall_y, high), (-span, wall_y, high)], w)
    _plane('floor', [(-span, -14, 0), (span, -14, 0), (span, wall_y, 0), (-span, wall_y, 0)], f)


# ------------------------------------------------------------------ the pictures

def c1_overspill():
    """The wall behind the pack is printed with the pack's own typography, at four times the
    size. Pack and set become one continuous printed surface, and the pack reads as a crop
    out of it rather than an object standing in front of it."""
    wipe()
    hard_set(wall_image='bg-wall-pecan.png', floor_colour=GROUND['pecan'], wall_y=2.2)
    _keyrig(300, 56, 64, fill_loc=(4.6, -2.8, 1.6), fill_size=(4.4, 4.4))
    _sweep_lights(44, 0)
    _world((0.36, 0.24, 0.26), 0.07)
    ob = make_pack('pecan')
    ob.location = (-0.42, -0.30, 0)
    ob.rotation_euler = (0, 0, math.radians(21))
    _cam((0.58, -4.35, 0.82), (-0.28, -0.10, 0.48), 78)
    return _shot_render('C1-type-overspill', P43, 140, -0.34)


def c2_colour_field():
    """No sweep and no gradient: a flat pale field above a flat dark floor, meeting on a hard
    line, with the pack standing exactly on it. The horizon cuts the pack at the window."""
    wipe()
    hard_set(wall_colour=TINT['almond'], floor_colour=GROUND['almond'],
             wall_y=1.15, high=6.0)
    _keyrig(250, 58, 48, fill_loc=(4.2, -2.6, 1.5), fill_size=(4.0, 4.0))
    _sweep_lights(0, 0)
    _world((0.80, 0.70, 0.60), 0.16)
    ob = make_pack('almond')
    ob.rotation_euler = (0, 0, math.radians(8))
    _cam((0.22, -3.55, 0.56), (0.0, 0.0, 0.50), 92)
    return _shot_render('C2-colour-field', P54, 140, -0.40)


def c3_shadow_pattern():
    """Shot from high, five packs spaced wide on an empty bone floor under a low hard sun.
    The packs sit in the bottom third; the picture is the five parallel shadows."""
    wipe()
    hard_set(wall_colour=BONE, floor_colour=BONE, wall_y=5.5, high=8.0)
    sun(7.6, (62, 0, -64), angle=0.25)
    _keyrig(26, 14, 10, fill_loc=(4.6, -3.0, 2.0), fill_size=(5.0, 5.0))
    _world((0.86, 0.84, 0.80), 0.09)
    base = make_pack('almond')
    base.location = (-1.86, 0.0, 0)
    base.rotation_euler = (0, 0, math.radians(12))
    for i, nut in enumerate(['pecan', 'pistachio', 'pecan', 'almond']):
        ob = make_pack(nut) if nut != 'almond' else clone(base, (0, 0, 0))
        ob.location = (-1.86 + (i + 1) * 0.93, 0.0, 0)
        ob.rotation_euler = (0, 0, math.radians(12))
    _cam((0.0, -3.30, 3.45), (0.0, 0.62, 0.0), 58)
    return _shot_render('C3-shadow-pattern', P43, 150, -0.44)


def c4_skyline():
    """Five stacks of different heights in a row, shot from floor level on ink. Lying flat,
    the packs band by colourway, and the row reads as a skyline rather than a shelf."""
    wipe()
    hard_set(wall_colour=INK, floor_colour=INK, floor_rough=0.55, floor_spec=0.4,
             wall_y=3.4, high=8.0)
    _keyrig(300, 26, 54, fill_loc=(4.8, -2.8, 1.4), fill_size=(4.4, 4.4))
    area_light('rim', (1.6, 2.6, 2.2), (math.radians(-54), 0, math.radians(26)), (2.0, 3.0), 300)
    _world((0.16, 0.16, 0.18), 0.04)
    lie = PACK_W * PACK_D * 0.52
    order = ['almond', 'pecan', 'pistachio']
    made = {}
    for col, n in enumerate([3, 6, 2, 5, 4]):
        for i in range(n):
            nut = order[(col + i) % 3]
            if nut in made:
                ob = clone(made[nut], (0, 0, 0))
            else:
                ob = make_pack(nut, center=True); made[nut] = ob
            ob.location = (-1.46 + col * 0.73, 0.0, lie * 0.52 + i * lie * 0.58)
            ob.rotation_euler = (math.radians(-90), 0, math.radians(-2 + (i % 3) * 2))
            ob.scale = (1.0, 0.52, 1.0)
    _cam((0.0, -4.30, 0.28), (0.0, 0.0, 0.46), 76)
    return _shot_render('C4-skyline-ink', PWIDE, 140, -0.24)


def c5_mirror():
    """A polished floor and nothing else. The pack and its own reflection make a symmetrical
    object; the rim light draws the only hard edge in the frame."""
    wipe()
    hard_set(wall_colour=INK, floor_colour='#141417', floor_rough=0.045, floor_spec=0.92,
             wall_y=3.0, high=8.0)
    _keyrig(270, 20, 44, fill_loc=(4.4, -2.4, 1.5), fill_size=(3.6, 3.6))
    area_light('rim', (2.0, 2.4, 2.0), (math.radians(-56), 0, math.radians(28)), (1.4, 2.6), 300)
    _world((0.14, 0.14, 0.16), 0.03)
    ob = make_pack('pistachio')
    ob.rotation_euler = (0, 0, math.radians(-19))
    _cam((-0.72, -3.95, 0.52), (0.0, 0.0, 0.42), 96)
    return _shot_render('C5-mirror-ink', P54, 150, -0.20)


def c6_colour_chart():
    """Nine packs on a precise grid, straight down, orthographic, lit dead flat. No
    perspective, no shadow worth the name, no hero: a swatch page, not a photograph."""
    wipe()
    _flat_floor(hexlin(BONE))
    area_light('a', (-2.6, -2.6, 5.2), (math.radians(22), 0, math.radians(-40)), (6.0, 6.0), 560)
    area_light('b', (2.6, 2.6, 5.2), (math.radians(-22), 0, math.radians(40)), (6.0, 6.0), 560)
    _world((0.88, 0.86, 0.82), 0.34)
    lie = PACK_W * PACK_D * 0.52
    layout = ['almond', 'pecan', 'pistachio'] * 3
    made = {}
    for i, nut in enumerate(layout):
        r, c = divmod(i, 3)
        if nut in made:
            ob = clone(made[nut], (0, 0, 0))
        else:
            ob = make_pack(nut, center=True); made[nut] = ob
        ob.location = (-0.90 + c * 0.90, 0.90 - r * 0.90, lie * 0.5)
        ob.rotation_euler = (math.radians(-90), 0, 0)
        ob.scale = (1.0, 0.52, 1.0)
    cam = bpy.data.cameras.new('cam'); cam.type = 'ORTHO'; cam.ortho_scale = 3.08
    cob = bpy.data.objects.new('cam', cam); cob.location = (0.0, 0.0, 7.0)
    bpy.context.collection.objects.link(cob); bpy.context.scene.camera = cob
    return _shot_render('C6-colour-chart', PSQ, 140, -1.02)


def c7_macro_seal():
    """In close on the top seal and the shoulder. The wordmark is small in frame and the wall
    type runs off three edges, so what you are looking at is film, crimp and ink."""
    wipe()
    hard_set(wall_colour=TONAL['almond'], floor_colour=TONAL['almond'], wall_y=2.0, high=6.0)
    _keyrig(300, 72, 62, fill_loc=(3.6, -2.0, 1.5), fill_size=(3.0, 3.0))
    _world((0.42, 0.33, 0.26), 0.07)
    ob = make_pack('almond')
    ob.rotation_euler = (0, 0, math.radians(24))
    _cam((0.52, -1.42, 1.12), (-0.02, 0.0, 0.88), 135, fstop=3.2, focus=ob)
    return _shot_render('C7-macro-seal', PSQ, 170, -0.38)


def c8_scale():
    """One pack, small, low in the frame, with a very large amount of its own colour above
    it. The emptiness is the subject; the pack is the full stop."""
    wipe()
    hard_set(wall_colour=TONAL['pecan'], floor_colour=TONAL['pecan'], wall_y=3.2, high=10.0)
    _keyrig(320, 44, 70, fill_loc=(4.6, -3.0, 1.6), fill_size=(4.6, 4.6))
    _world((0.42, 0.26, 0.28), 0.07)
    ob = make_pack('pecan')
    ob.rotation_euler = (0, 0, math.radians(16))
    _cam((0.30, -5.40, 1.86), (0.0, 0.0, 0.42), 70)
    return _shot_render('C8-scale-tonal', P54, 140, -0.32)


def c9_tumble():
    """Eight packs dropped in a heap and shot from above. Every other picture in the set is
    ordered; this one is not, and the wall type reading at eight different angles at once is
    the strongest argument for the design there is."""
    wipe()
    _flat_floor(hexlin(BONE))
    sun(4.2, (48, 0, -52), angle=0.8)
    area_light('fill', (2.2, 2.0, 4.2), (math.radians(-26), 0, math.radians(42)), (5.0, 5.0), 260,
               (0.96, 0.97, 1.0))
    _world((0.88, 0.86, 0.82), 0.20)
    rnd = random.Random(12)
    lie = PACK_W * PACK_D * 0.52
    made = {}
    spots = [(-0.74, 0.52, 0), (0.10, 0.66, 0), (0.82, 0.38, 0),
             (-0.86, -0.22, 1), (-0.04, -0.06, 1), (0.74, -0.30, 0),
             (-0.46, -0.84, 0), (0.40, -0.88, 1)]
    for i, (x, y, lift) in enumerate(spots):
        nut = ['almond', 'pecan', 'pistachio'][i % 3]
        if nut in made:
            ob = clone(made[nut], (0, 0, 0))
        else:
            ob = make_pack(nut, center=True); made[nut] = ob
        ob.location = (x, y, lie * 0.5 + lift * lie * 1.02)
        ob.rotation_euler = (math.radians(-90 + rnd.uniform(-7, 7)), rnd.uniform(-0.05, 0.05),
                             math.radians(rnd.uniform(0, 360)))
        ob.scale = (1.0, 0.52, 1.0)
    _cam((0.0, -0.30, 4.25), (0.0, -0.06, 0.12), 62)
    return _shot_render('C9-tumble-bone', PSQ, 150, -0.76)


def c10_split():
    """Two packs on a wall split down the middle, each lit from its own side - one warm, one
    cool. The seam runs between them, so the picture is two halves that refuse to agree."""
    wipe()
    w1 = _mat('wL', hexlin(TINT['pecan'])); w2 = _mat('wR', hexlin(TONAL['pistachio']))
    f = _mat('fl', hexlin('#2A2A2E'), rough=0.86)
    _plane('wallL', [(-9, 2.3, 0), (0, 2.3, 0), (0, 2.3, 7), (-9, 2.3, 7)], w1)
    _plane('wallR', [(0, 2.3, 0), (9, 2.3, 0), (9, 2.3, 7), (0, 2.3, 7)], w2)
    _plane('floor', [(-9, -12, 0), (9, -12, 0), (9, 2.3, 0), (-9, 2.3, 0)], f)
    area_light('warm', (-3.2, -2.6, 2.6), (math.radians(64), 0, math.radians(-46)),
               (3.0, 3.6), 320, (1.0, 0.86, 0.68))
    area_light('cool', (3.2, -2.6, 2.6), (math.radians(64), 0, math.radians(46)),
               (3.0, 3.6), 320, (0.70, 0.84, 1.0))
    _world((0.30, 0.30, 0.34), 0.06)
    a = make_pack('pecan'); a.location = (-0.46, 0.0, 0); a.rotation_euler = (0, 0, math.radians(17))
    b = make_pack('pistachio'); b.location = (0.46, 0.0, 0); b.rotation_euler = (0, 0, math.radians(-17))
    _cam((0.0, -4.10, 0.72), (0.0, 0.0, 0.52), 84)
    return _shot_render('C10-split-light', P43, 150, -0.34)


ART = {'c1': c1_overspill, 'c2': c2_colour_field, 'c3': c3_shadow_pattern,
       'c4': c4_skyline, 'c5': c5_mirror, 'c6': c6_colour_chart,
       'c7': c7_macro_seal, 'c8': c8_scale, 'c9': c9_tumble, 'c10': c10_split}

for k in (sys.argv[1:] or list(ART)):
    print('=== shot', k, flush=True)
    ART[k]()
print('ALL DONE', flush=True)
