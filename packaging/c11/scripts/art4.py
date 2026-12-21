"""Third pass, narrowed to what worked: flat colour fields, hard blocking, matte film.

Two things changed from the last set.

The film was glossy — roughness 0.30 with a coat — which under any light turns the face into
a soft mirror, flattens the typography and washes the ground colour. Real premium pouch film
is matte. Everything here runs at 0.66 with the coat off; the window pane stays glossy,
because that is the one part that really is a plastic sheet.

The backgrounds were lit planes, so they carried a gradient and a vignette. These are
emissive at a level solved against the exposure, so a field renders as exactly its own hex
value, edge to edge. That is what makes the pictures read as designed blocks of colour
rather than as a photograph of a wall.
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
BONE, INK, STONE, CLAY = '#EDE7DD', '#101012', '#B3AC9E', '#C9A58A'
EXPO = -0.36


def hexlin(h):
    return srgb_lin(tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)))


def matte(ob, rough=0.66):
    """Kill the coat and the sheen. The window pane keeps its gloss."""
    for sl in ob.material_slots:
        nt = sl.material.node_tree
        b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if not b:
            continue
        for k in ('Coat Weight', 'Clearcoat'):
            if k in b.inputs:
                b.inputs[k].default_value = 0.0
        if 'Specular IOR Level' in b.inputs:
            s = b.inputs['Specular IOR Level']
            if not s.is_linked:
                s.default_value = 0.12
        r = b.inputs['Roughness']
        if r.is_linked:
            mr = r.links[0].from_node
            if mr.type == 'MAP_RANGE':
                mr.inputs['To Min'].default_value = rough     # printed film
                mr.inputs['To Max'].default_value = 0.09      # the pane
        else:
            r.default_value = rough
    return ob


def pack(nut, loc=(0, 0, 0), rot_z=0.0, center=False, rot=None, scale=None):
    ob = make_pack(nut, center=center)
    ob.location = loc
    ob.rotation_euler = rot if rot is not None else (0, 0, math.radians(rot_z))
    if scale:
        ob.scale = scale
    return matte(ob)


def clone(ob, loc, rot_z=0.0, rot=None, scale=None):
    n = ob.copy()
    bpy.context.collection.objects.link(n)
    n.location = loc
    n.rotation_euler = rot if rot is not None else (0, 0, math.radians(rot_z))
    if scale:
        n.scale = scale
    return n


def flat_mat(name, colour):
    """Emission only, at a level that cancels the exposure, so the plane renders as exactly
    this colour wherever it is and whatever else is lit."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = (*hexlin(colour), 1)
    e.inputs['Strength'].default_value = 2.0 ** (-EXPO)
    nt.links.new(e.outputs['Emission'], out.inputs['Surface'])
    return m


def lit_mat(name, colour, rough=0.92, spec=0.16):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*hexlin(colour), 1)
    b.inputs['Roughness'].default_value = rough
    if 'Specular IOR Level' in b.inputs:
        b.inputs['Specular IOR Level'].default_value = spec
    return m


def _plane(name, verts, mat):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(v) for v in verts])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    return ob


def field(wall, floor=None, wall_y=1.6, high=8.0, span=14.0, flat_floor=True):
    """A flat field above, a floor below, meeting on a hard horizon. The wall is emissive so
    it is a true block of colour; the floor is lit, so the pack still casts onto something."""
    _plane('wall', [(-span, wall_y, 0), (span, wall_y, 0),
                    (span, wall_y, high), (-span, wall_y, high)], flat_mat('wall', wall))
    fc = floor or wall
    fm = flat_mat('floor', fc) if flat_floor else lit_mat('floor', fc)
    _plane('floor', [(-span, -18, 0), (span, -18, 0), (span, wall_y, 0), (-span, wall_y, 0)], fm)


def shadowfloor(colour, wall, wall_y=1.6, high=8.0, span=14.0):
    """Floor lit rather than emissive, so there is a real contact shadow under the pack."""
    field(wall, colour, wall_y, high, span, flat_floor=False)


def rig(key=300, fill=52, top=56, fill_loc=(4.0, -2.4, 1.6), fill_size=(3.6, 3.6)):
    _keyrig(key, fill, top, fill_loc=fill_loc, fill_size=fill_size)
    _world((0.5, 0.5, 0.5), 0.03)


def sun(energy, rot, angle=0.4):
    li = bpy.data.lights.new('sun', 'SUN')
    li.energy = energy
    li.angle = math.radians(angle)
    ob = bpy.data.objects.new('sun', li)
    ob.rotation_euler = tuple(math.radians(a) for a in rot)
    bpy.context.collection.objects.link(ob)
    return ob


# ---------------------------------------------------------------- the pictures

def d1_horizon():
    """Pale field over dark floor, the horizon cutting the pack at the window."""
    wipe(); shadowfloor(GROUND['almond'], TINT['almond'], wall_y=1.05)
    rig(260, 54, 46)
    pack('almond', rot_z=8)
    _cam((0.20, -3.50, 0.54), (0.0, 0.0, 0.50), 94)
    return _shot_render('D1-horizon', P54, 150, EXPO)


def d2_split():
    """One wall, two colours, two packs, each lit from its own side."""
    wipe()
    _plane('wL', [(-12, 1.9, 0), (0, 1.9, 0), (0, 1.9, 8), (-12, 1.9, 8)], flat_mat('L', TINT['pecan']))
    _plane('wR', [(0, 1.9, 0), (12, 1.9, 0), (12, 1.9, 8), (0, 1.9, 8)], flat_mat('R', TONAL['pistachio']))
    _plane('fl', [(-12, -16, 0), (12, -16, 0), (12, 1.9, 0), (-12, 1.9, 0)], lit_mat('fl', '#26262A', 0.84))
    area_light('warm', (-3.2, -2.6, 2.6), (math.radians(64), 0, math.radians(-46)),
               (3.0, 3.6), 330, (1.0, 0.86, 0.68))
    area_light('cool', (3.2, -2.6, 2.6), (math.radians(64), 0, math.radians(46)),
               (3.0, 3.6), 330, (0.70, 0.84, 1.0))
    _world((0.3, 0.3, 0.34), 0.04)
    matte(make_pack('pecan')).location = (-0.46, 0, 0)
    bpy.data.objects['pack_pecan'].rotation_euler = (0, 0, math.radians(17))
    p2 = matte(make_pack('pistachio')); p2.location = (0.46, 0, 0)
    p2.rotation_euler = (0, 0, math.radians(-17))
    _cam((0.0, -4.05, 0.72), (0.0, 0.0, 0.52), 84)
    return _shot_render('D2-split', P43, 150, EXPO)


def d3_triptych():
    """Three vertical bands, one pack standing on each. The range as a colour sequence."""
    wipe()
    cols = [TINT['almond'], TINT['pecan'], TINT['pistachio']]
    for i, c in enumerate(cols):
        x0, x1 = -4.5 + i * 3.0, -4.5 + (i + 1) * 3.0
        _plane(f'w{i}', [(x0, 2.0, 0), (x1, 2.0, 0), (x1, 2.0, 8), (x0, 2.0, 8)],
               flat_mat(f'w{i}', c))
    _plane('fl', [(-12, -16, 0), (12, -16, 0), (12, 2.0, 0), (-12, 2.0, 0)],
           lit_mat('fl', '#1C1C1F', 0.88))
    rig(290, 60, 58)
    for nut, x in (('almond', -1.02), ('pecan', 0.0), ('pistachio', 1.02)):
        pack(nut, loc=(x, 0, 0), rot_z=0)
    _cam((0.0, -5.60, 0.74), (0.0, 0.0, 0.52), 72)
    return _shot_render('D3-triptych', P43, 150, EXPO)


def d4_tone_on_tone():
    """Pack and field the same family. Only the window and the type separate them."""
    wipe(); shadowfloor(TONAL['pecan'], TONAL['pecan'], wall_y=2.6, high=10.0)
    rig(320, 44, 68)
    pack('pecan', rot_z=16)
    _cam((0.26, -5.10, 1.72), (0.0, 0.0, 0.44), 72)
    return _shot_render('D4-tone-on-tone', P54, 150, EXPO)


def d5_offcentre():
    """Pack hard left, the rest of the frame empty colour. Asymmetry as the whole idea."""
    wipe(); shadowfloor(GROUND['pistachio'], TINT['pistachio'], wall_y=1.3)
    rig(280, 50, 52)
    pack('pistachio', loc=(-0.74, 0, 0), rot_z=13)
    _cam((0.0, -4.30, 0.66), (0.34, 0.0, 0.48), 58)
    return _shot_render('D5-offcentre', P43, 150, EXPO)


def d6_low_horizon():
    """Horizon down at a fifth, so the pack stands against a wall of flat colour."""
    wipe(); shadowfloor(GROUND['pecan'], TINT['pecan'], wall_y=0.55, high=9.0)
    rig(265, 56, 50)
    pack('pecan', rot_z=-11)
    _cam((-0.24, -3.80, 0.46), (0.0, 0.0, 0.56), 88)
    return _shot_render('D6-low-horizon', P54, 150, EXPO)


def d7_stand_and_lie():
    """One up, one down. The standing pack gives the face, the lying one gives the gusset."""
    wipe(); shadowfloor(GROUND['almond'], CLAY, wall_y=1.5)
    rig(290, 58, 56)
    lie = PACK_W * PACK_D * 0.52
    pack('almond', loc=(-0.34, 0.10, 0), rot_z=14)
    pack('pecan', loc=(0.66, -0.26, lie * 0.5), center=True,
         rot=(math.radians(-90), 0, math.radians(-24)), scale=(1.0, 0.52, 1.0))
    _cam((0.10, -3.55, 0.90), (0.04, -0.10, 0.40), 66)
    return _shot_render('D7-stand-and-lie', P43, 150, EXPO)


def d8_heap():
    """Eight dropped in a heap, from above, on flat bone. The type at eight angles at once."""
    wipe()
    _plane('fl', [(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], lit_mat('fl', BONE, 0.9))
    sun(4.0, (46, 0, -54), angle=0.9)
    area_light('fill', (2.2, 2.0, 4.2), (math.radians(-26), 0, math.radians(42)),
               (5.0, 5.0), 300, (0.96, 0.97, 1.0))
    _world((0.86, 0.84, 0.80), 0.16)
    rnd = random.Random(12)
    lie = PACK_W * PACK_D * 0.52
    spots = [(-0.74, 0.52, 0), (0.10, 0.66, 0), (0.82, 0.38, 0),
             (-0.86, -0.22, 1), (-0.04, -0.06, 1), (0.74, -0.30, 0),
             (-0.46, -0.84, 0), (0.40, -0.88, 1)]
    made = {}
    for i, (x, y, lift) in enumerate(spots):
        nut = ['almond', 'pecan', 'pistachio'][i % 3]
        if nut in made:
            ob = clone(made[nut], (0, 0, 0))
        else:
            ob = matte(make_pack(nut, center=True)); made[nut] = ob
        ob.location = (x, y, lie * 0.5 + lift * lie * 1.02)
        ob.rotation_euler = (math.radians(-90 + rnd.uniform(-7, 7)), rnd.uniform(-0.05, 0.05),
                             math.radians(rnd.uniform(0, 360)))
        ob.scale = (1.0, 0.52, 1.0)
    _cam((0.0, -0.30, 4.25), (0.0, -0.06, 0.12), 62)
    return _shot_render('D8-heap', PSQ, 160, -0.74)


def d9_row_shadow():
    """Five on a flat clay field under a low sun. The shadows do the drawing."""
    wipe(); shadowfloor(CLAY, CLAY, wall_y=4.6, high=9.0)
    sun(9.0, (75, 0, -34), angle=0.2)
    _keyrig(10, 6, 5, fill_loc=(4.6, -3.0, 2.0), fill_size=(5.0, 5.0))
    _world((0.8, 0.74, 0.68), 0.03)
    base = pack('almond', loc=(-2.01, 0, 0), rot_z=12)
    for i, nut in enumerate(['pecan', 'pistachio', 'pecan']):
        pack(nut, loc=(-2.01 + (i + 1) * 1.34, 0, 0), rot_z=12)
    _cam((0.0, -5.60, 2.45), (0.0, 1.15, 0.06), 46)
    return _shot_render('D9-row-shadow', P43, 150, EXPO)


def d10_diagonal():
    """The field split on a diagonal, the pack standing on the seam."""
    wipe()
    span = 12.0
    # The seam has to cross the part of the wall the lens actually sees - roughly x -1.5 to
    # 1.5 and z 0 to 1.7. A corner-to-corner diagonal on a 24 by 8 wall passes well above it.
    lo, hi = -1.6, 3.2                      # the line's height at x = -span and x = +span
    _plane('wA', [(-span, 2.0, lo), (span, 2.0, hi), (span, 2.0, 9.0), (-span, 2.0, 9.0)],
           flat_mat('A', TINT['almond']))
    _plane('wB', [(-span, 2.0, lo), (span, 2.0, hi), (span, 2.0, -3.0), (-span, 2.0, -3.0)],
           flat_mat('B', GROUND['almond']))
    _plane('fl', [(-span, -16, 0), (span, -16, 0), (span, 2.0, 0), (-span, 2.0, 0)],
           lit_mat('fl', GROUND['almond'], 0.88))
    rig(300, 56, 58)
    pack('almond', rot_z=10)
    _cam((0.12, -3.95, 0.80), (0.0, 0.0, 0.52), 84)
    return _shot_render('D10-diagonal', P43, 150, EXPO)


ART = {'d1': d1_horizon, 'd2': d2_split, 'd3': d3_triptych, 'd4': d4_tone_on_tone,
       'd5': d5_offcentre, 'd6': d6_low_horizon, 'd7': d7_stand_and_lie,
       'd8': d8_heap, 'd9': d9_row_shadow, 'd10': d10_diagonal}

for k in (sys.argv[1:] or list(ART)):
    print('=== shot', k, flush=True)
    ART[k]()
print('ALL DONE', flush=True)
