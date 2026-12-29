"""A set of packaging mockups: the presentation shots the set did not already have.

The thirty art-direction stills cover mood. These cover the plainer jobs a pack shot has to
do - show the pack at an angle, show front and back together, show it on a shelf, show it
beside the case it ships in, and show the window close enough to read the film. Every ground
is a brand colour and every prop earns its place.
"""
import os, sys, math, random

HERE = os.path.dirname(os.path.abspath(__file__))
_a6 = open(os.path.join(HERE, 'art6.py')).read()
_a6 = _a6[:_a6.index('# ------------------------------------------------------------------ the shots')]
exec(compile(_a6, os.path.join(HERE, 'art6.py'), 'exec'), globals())

PREVIEW = not globals().get('FINAL', False)
KRAFT_TEX = os.path.join(HERE, 'tex', 'kraft-plinth.png')

BONE = '#F2E8DA'
INK = '#12212E'
TINT = {'almond': '#F4C7A1', 'pecan': '#E9A8A0', 'pistachio': '#BFD3E8'}
GROUND = {'almond': '#4A2A14', 'pecan': '#5A1F2A', 'pistachio': '#1E2F55'}

S = {}


def shot(fn):
    S[fn.__name__.split('_')[0]] = fn
    return fn


def printed_mat(name, img_path, scale=0.62, rough=0.86):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    co = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (scale, scale, scale)
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(img_path, check_existing=True)
    tex.projection = 'BOX'
    tex.projection_blend = 0.25
    nt.links.new(co.outputs['Object'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], tex.inputs['Vector'])
    nt.links.new(tex.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    if 'Specular IOR Level' in b.inputs:
        b.inputs['Specular IOR Level'].default_value = 0.10
    if 'Coat Weight' in b.inputs:
        b.inputs['Coat Weight'].default_value = 0.0
    return m


def box(name, size, loc, material, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    ob = _obj(name, bm, material)
    ob.location = loc
    ob.rotation_euler = tuple(math.radians(a) for a in rot)
    return ob


def studio(ground, key=330, fill=150, amb=0.05, high=False):
    """A plain sweep and a soft pair of sources, kept off the window's reflection angle."""
    plane('fl', [(-14, -16, 0), (14, -16, 0), (14, 4.2, 0), (-14, 4.2, 0)], mat('fl', ground))
    plane('wl', [(-14, 4.2, 0), (14, 4.2, 0), (14, 4.2, 9), (-14, 4.2, 9)], mat('wl', ground))
    k = area_light('key', (-3.6, -2.4, 4.8 if high else 3.9), (0, 0, 0), (7.0, 7.0), key)
    _aim(k, (-0.1, 0.0, 0.5))
    f = area_light('fill', (3.9, -2.0, 3.0), (0, 0, 0), (6.5, 6.5), fill)
    _aim(f, (0.1, 0.0, 0.48))
    _world((1.0, 0.98, 0.96), amb)


# ---------------------------------------------------------------- the shots

def _hero(nut):
    wipe()
    studio(BONE, key=380, fill=175, amb=0.075)
    P(nut, loc=(0.0, 0.0, 0.0), rot=(0, 0, 34))
    _cam((0.95, -3.55, 0.78), (0.0, 0.0, 0.50), 95, fstop=7.0)
    return _shot_render('M%s' % nut[:3].upper() + '-hero', P54, 160, EXPO)


@shot
def m1_almond_hero():
    """Three quarter view, the angle a pack is normally presented at."""
    return _hero('almond')


@shot
def m2_pecan_hero():
    return _hero('pecan')


@shot
def m3_pistachio_hero():
    return _hero('pistachio')


@shot
def m4_front_back():
    """Front and back of one pack together, which the set had nowhere."""
    wipe()
    studio(TINT['pistachio'], key=330, fill=160, amb=0.065)
    P('pistachio', loc=(-0.44, 0.0, 0.0), rot=(0, 0, 0))
    P('pistachio', loc=(0.44, 0.0, 0.0), rot=(0, 0, 180))
    _cam((0.0, -4.30, 0.62), (0.0, 0.0, 0.52), 95)
    return _shot_render('M04-front-back', PSQ, 160, EXPO)


@shot
def m5_shelf():
    """A shelf facing: the range repeated the way it stands in a store."""
    wipe()
    studio(INK, key=420, fill=190, amb=0.05, high=True)
    SH = 0.14
    box('shelf', (7.0, 1.5, SH), (0.0, 0.25, SH / 2), mat('shm', BONE, rough=0.85))
    for i, x in enumerate([-1.44, -0.72, 0.0, 0.72, 1.44]):
        nut = ('almond', 'pecan', 'pistachio', 'almond', 'pecan')[i]
        P(nut, loc=(x, 0.18, SH), rot=(0, 0, 0))
        P(nut, loc=(x, 0.62, SH), rot=(0, 0, 0))      # the row behind
    _cam((0.0, -7.20, 0.86), (0.0, 0.25, 0.62), 65)   # wide enough for the whole facing
    return _shot_render('M05-shelf', P43, 170, EXPO)


@shot
def m6_case():
    """The case it ships in, printed with the same wall of type, and two packs beside it."""
    wipe()
    studio(BONE, key=400, fill=185, amb=0.075)
    H = 0.78
    box('case', (1.5, 1.1, H), (0.62, 0.55, H / 2), printed_mat('km', KRAFT_TEX), rot=(0, 0, -14))
    P('almond', loc=(-0.62, -0.10, 0.0), rot=(0, 0, 16))
    P('pecan', loc=(0.08, -0.34, 0.0), rot=(0, 0, -6))
    _cam((0.0, -3.95, 0.92), (0.0, 0.10, 0.48), 80, fstop=6.0)
    return _shot_render('M06-case', P43, 170, EXPO)


@shot
def m7_window():
    """Close on the window and the badge, raking light, so the film and the print read."""
    wipe()
    studio(GROUND['pecan'], key=260, fill=90, amb=0.03)
    P('pecan', loc=(0.0, 0.0, 0.0), rot=(0, 0, 12))
    k = area_light('rake', (-2.2, -1.6, 1.3), (0, 0, 0), (2.4, 2.4), 150)
    _aim(k, (0.0, 0.0, 0.42))
    _cam((0.20, -2.15, 0.50), (0.0, 0.0, 0.42), 95, fstop=5.0)
    return _shot_render('M07-window', PSQ, 180, EXPO)


@shot
def m8_range_ink():
    """The three square on, on the brand's own ink."""
    wipe()
    studio(INK, key=390, fill=170, amb=0.05)
    for nut, x in (('almond', -0.78), ('pecan', 0.0), ('pistachio', 0.78)):
        P(nut, loc=(x, 0.0, 0.0), rot=(0, 0, 0))
    _cam((0.0, -7.15, 0.58), (0.0, 0.0, 0.52), 100)
    return _shot_render('M08-range-ink', P43, 170, EXPO)


if __name__ == '__main__':
    want = [a for a in sys.argv[1:] if a in S] or sorted(S)
    for k in want:
        S[k]()
    print('ALL DONE', flush=True)
