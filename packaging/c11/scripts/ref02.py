"""Reference 02 — the Retro Apartment coffee shot.

Copied: three packs standing shoulder to shoulder, slightly overlapping and each turned a
degree or two off square, raised on a printed kraft plinth that runs out of frame both
sides, against a warm plaster wall that falls off to the right because the light comes in
from the left. Short depth of field, focus on the middle pack. The plinth carries our own
textwall on kraft rather than the reference's doodle, drawn in pack/kraft.py.
"""
import os, sys, math

HERE = os.path.dirname(os.path.abspath(__file__))
_a6 = open(os.path.join(HERE, 'art6.py')).read()
_a6 = _a6[:_a6.index('# ------------------------------------------------------------------ the shots')]
exec(compile(_a6, os.path.join(HERE, 'art6.py'), 'exec'), globals())

PREVIEW = not globals().get('FINAL', False)

PLASTER = '#DCCDC3'       # the reference wall is warm off-white, not paper white;
                          # set below where it should read so the light can lift it
KRAFT_TEX = os.path.join(HERE, 'tex', 'kraft-plinth.png')


def printed_mat(name, img_path, scale=0.62, rough=0.86):
    """Matte printed board. Box projection so the one drawing wraps the plinth's top and
    front without stretching on either."""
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


def box(name, size, loc, material):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    ob = _obj(name, bm, material)
    ob.location = loc
    return ob


def aimed(name, loc, target, size, energy, colour=(1, 1, 1)):
    ob = area_light(name, loc, (0, 0, 0), size, energy, colour)
    _aim(ob, target)
    return ob


def shot():
    wipe()

    # plaster wall, and a floor only so the plinth has something to sit on
    plane('wall', [(-9, 1.75, -3), (9, 1.75, -3), (9, 1.75, 7), (-9, 1.75, 7)],
          mat('wall', PLASTER, rough=0.96, spec=0.06))

    TOP = 1.20
    box('plinth', (5.0, 1.45, TOP), (0.0, 0.52, TOP / 2.0),
        printed_mat('kraftm', KRAFT_TEX))

    # Three across with air between them. Flush together they read as one printed slab
    # rather than three packs, because these faces are square to the camera.
    for nut, x, rz in (('almond', -0.86, 4), ('pecan', 0.0, -2), ('pistachio', 0.86, -5)):
        P(nut, loc=(x, 0.22, TOP), rot=(0, 0, rz))

    # Window light from the left, aimed rather than steered by hand eulers: a light in
    # front of the subject needs to face back into the scene, and guessing the angles is
    # what left the last version in the dark.
    aimed('win', (-4.4, -3.2, 3.6), (-0.2, 0.3, 1.6), (4.2, 5.4), 620, (1.0, 0.95, 0.89))
    aimed('bounce', (3.8, -3.4, 1.5), (0.3, 0.3, 1.5), (3.6, 3.6), 120, (1.0, 0.93, 0.86))
    _world((0.82, 0.78, 0.75), 0.06)

    _cam((0.0, -6.90, 1.96), (0.0, 0.22, 1.88), 85, fstop=4.0)
    return _shot_render('REF02-retro-apartment', PSQ, 160, EXPO)


shot()
print('ALL DONE', flush=True)
