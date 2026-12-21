"""Second art-direction pass: repetition.

A pack is a unit, and a unit is only really itself when there are twelve of it. These stills
use duplicates — walls, rows, stacks, shingles, drifts — because that is how the Textwall
typography actually behaves: at scale it stops being lettering and becomes a texture.

Every duplicate is a LINKED copy. One mesh, one set of materials, however many packs, so a
twelve-pack wall costs about what a single pack does to build.
"""
import os, sys, math, random

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'scene.py')).read()
_src = _src[:_src.rindex('SCENES[SCENE]()')]
exec(compile(_src, os.path.join(HERE, 'scene.py'), 'exec'), globals())
exec(compile(open(os.path.join(HERE, 'nuts.py')).read(),
             os.path.join(HERE, 'nuts.py'), 'exec'), globals())

PREVIEW = not globals().get('FINAL', False)
P43 = (2000, 1500)
P54 = (1500, 1875)
PSQ = (1700, 1700)
PWIDE = (2600, 1200)

GROUND = {'almond': '#4A2A14', 'pecan': '#5A1F2A', 'pistachio': '#1E2F55'}
TONAL = {'almond': '#6E4228', 'pecan': '#7A2E3B', 'pistachio': '#2C4473'}
BONE, GRAPHITE, STONE, INK = '#EDE7DD', '#2B2B2E', '#B3AC9E', '#101012'


def hexlin(h):
    return srgb_lin(tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)))


def cyc(colour):
    """scene.py's sweep floor starts at y=-2.2; carried forward so a pulled-back camera
    never sees past its front edge into the void."""
    ob = cyclorama(colour)
    me = bpy.data.meshes.new('cycfront')
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(v) for v in
                  [(-14, -20, 0), (14, -20, 0), (14, -2.2, 0), (-14, -2.2, 0)]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    fr = bpy.data.objects.new('cycfront', me)
    bpy.context.collection.objects.link(fr)
    me.materials.append(ob.data.materials[0])
    return ob


def clone(ob, loc, rot_z=0.0, rot=None, scale=None):
    """Linked copy: shares the mesh and the materials, carries its own transform."""
    n = ob.copy()
    bpy.context.collection.objects.link(n)
    n.location = loc
    n.rotation_euler = rot if rot is not None else (0, 0, math.radians(rot_z))
    if scale:
        n.scale = scale
    return n


def sun(energy, rot, angle=0.9):
    """Hard, parallel light — the only way to get a shadow with an edge on it."""
    li = bpy.data.lights.new('sun', 'SUN')
    li.energy = energy
    li.angle = math.radians(angle)
    ob = bpy.data.objects.new('sun', li)
    ob.rotation_euler = tuple(math.radians(a) for a in rot)
    bpy.context.collection.objects.link(ob)
    return ob


def loose_nuts(kind, n, spread, seed=3, z=0.0, exclude=None, drift=False):
    """A drift of real nut geometry on the floor. UNUSED: nuts.py's meshes are built to sit
    behind glossy film at pack scale, and strewn across a floor at any density or colour they
    read as coffee beans. Kept because the scatter is reusable if better geometry turns up."""
    rng = random.Random(seed)
    me = nut_mesh(kind, f'loose_{kind}')
    mats = nut_materials(kind)
    if drift:
        for m in mats:
            b = m.node_tree.nodes['Principled BSDF']
            c = b.inputs['Base Color'].default_value
            b.inputs['Base Color'].default_value = (c[0] * 0.56, c[1] * 0.46, c[2] * 0.44, 1)
            b.inputs['Roughness'].default_value = 0.74
            if 'Specular IOR Level' in b.inputs:
                b.inputs['Specular IOR Level'].default_value = 0.16
    me.materials.clear(); me.materials.append(mats[0])
    L = NUT_LEN[kind]
    made = 0
    while made < n:
        if drift:
            # piled against the pack rather than sprinkled evenly: density falls off with
            # distance, and a second layer rides on the first near the base
            x = rng.gauss(0, spread[0] * 0.46)
            y = rng.gauss(-0.06, spread[1] * 0.40)
            if abs(x) > spread[0] or abs(y) > spread[1]:
                continue
        else:
            x = rng.uniform(-spread[0], spread[0])
            y = rng.uniform(-spread[1], spread[1])
        if exclude and abs(x) < exclude[0] and abs(y) < exclude[1]:
            continue
        ob = bpy.data.objects.new(f'ln{made}', me)
        bpy.context.collection.objects.link(ob)
        lift = L * rng.uniform(0.12, 0.26)
        if drift and rng.random() < 0.34:
            lift += L * rng.uniform(0.30, 0.75)          # the layer riding on top
        ob.location = (x, y, z + lift)
        ob.rotation_euler = (rng.uniform(0, 6.28), rng.uniform(0, 6.28), rng.uniform(0, 6.28))
        s = rng.uniform(0.44, 0.70) if drift else rng.uniform(0.85, 1.15)
        ob.scale = (s, s, s)
        ob.material_slots[0].link = 'OBJECT'
        ob.material_slots[0].material = rng.choice(mats)
        made += 1


# ------------------------------------------------------------------- the stills

def b1_wall():
    """Twelve pecans, square on, four across. A shelf facing: the wall type tiles across the
    whole frame and the windows become a dot pattern laid over it."""
    wipe()
    cyc(hexlin(TONAL['pecan']))
    _keyrig(330, 70, 60, fill_loc=(5.0, -3.0, 1.8), fill_size=(5.0, 5.0))
    _sweep_lights(40, 16)
    _world((0.42, 0.26, 0.28), 0.08)
    base = make_pack('pecan')
    base.location = (-1.11, 0.74, 0)
    for r in range(3):
        for c in range(4):
            if r == 0 and c == 0:
                continue
            clone(base, (-1.11 + c * 0.74, 0.74 - r * 0.62, 0), rot_z=0)
    # Rows sit 0.62 apart in depth and the camera is high enough that each row clears the one
    # in front by about a third of a pack, so the grid reads as a grid and not a smear.
    _cam((0.0, -5.0, 2.45), (0.0, 0.05, 0.50), 80)
    return _shot_render('B1-pecan-wall', P43, 120, -0.36)


def b2_colonnade():
    """Seven almonds in a receding row under a hard sun. The shadows are the composition."""
    wipe()
    cyc(hexlin(BONE))
    sun(6.4, (58, 0, -40), angle=0.35)
    _keyrig(40, 22, 16, fill_loc=(4.2, -2.4, 1.6), fill_size=(4.0, 4.0))
    _sweep_lights(26, 11)
    _world((0.88, 0.86, 0.82), 0.10)
    base = make_pack('almond')
    base.location = (-1.95, 0.0, 0)
    base.rotation_euler = (0, 0, math.radians(18))
    for i in range(1, 7):
        clone(base, (-1.95 + i * 0.65, 0.0, 0), rot_z=18)
    _cam((-2.60, -4.35, 0.92), (0.30, 0.0, 0.46), 85)
    return _shot_render('B2-almond-colonnade', P43, 130, -0.40)


def b3_shingles():
    """Nine packs overlapping like roof tiles, straight down. The wall typography runs on
    across the joins, so the whole frame reads as one printed surface."""
    wipe()
    _flat_floor(hexlin(STONE))
    area_light('key', (-1.9, -2.2, 4.6), (math.radians(26), 0, math.radians(-38)), (5.0, 5.0), 640)
    area_light('fill', (2.4, 1.8, 3.4), (math.radians(-30), 0, math.radians(46)), (4.0, 4.0), 215,
               (0.95, 0.97, 1.0))
    _world((0.70, 0.68, 0.64), 0.20)
    lie = PACK_W * PACK_D * 0.52
    order = ['almond', 'pecan', 'pistachio']
    packs = {}
    for i in range(9):
        nut = order[i % 3]
        r, c = divmod(i, 3)
        if nut not in packs:
            ob = make_pack(nut, center=True)
            packs[nut] = ob
            target = ob
        else:
            target = clone(packs[nut], (0, 0, 0))
        target.location = (-0.82 + c * 0.82, 0.62 - r * 0.62, lie * 0.5 + r * 0.004)
        target.rotation_euler = (math.radians(-90), 0, math.radians(-4 + (i % 4) * 3))
        target.scale = (1.0, 0.52, 1.0)
    cam = bpy.data.cameras.new('cam'); cam.type = 'ORTHO'; cam.ortho_scale = 3.05
    cob = bpy.data.objects.new('cam', cam); cob.location = (0.0, 0.0, 7.0)
    bpy.context.collection.objects.link(cob); bpy.context.scene.camera = cob
    return _shot_render('B3-shingles-stone', PSQ, 130, -0.86)


def b4_stack():
    """Six packs stacked flat, shot from just above the table. Side on, the gussets make a
    striped column and the three colourways band like a Josef Albers."""
    wipe()
    cyc(hexlin(BONE))
    _keyrig(300, 72, 58, fill_loc=(3.8, -2.2, 1.6), fill_size=(3.4, 3.4))
    _sweep_lights(58, 24)
    _world((0.88, 0.86, 0.82), 0.09)
    lie = PACK_W * PACK_D * 0.52
    order = ['pistachio', 'pecan', 'almond', 'pistachio', 'pecan']
    made = {}
    top = None
    for i, nut in enumerate(order):
        if nut in made:
            ob = clone(made[nut], (0, 0, 0))
        else:
            ob = make_pack(nut, center=True); made[nut] = ob
        ob.location = (0.016 * (i % 2) - 0.008, 0.0, lie * 0.52 + i * lie * 0.58)
        ob.rotation_euler = (math.radians(-90), 0, math.radians(-3 + (i % 3) * 3))
        ob.scale = (1.0, 0.52, 1.0)
        top = ob
    # High three-quarter: 42 degrees above the top pack, so its face fills the upper half and
    # the five coloured edges band away below it.
    _cam((1.38, -2.30, 2.08), (0.0, 0.0, 0.46), 86)
    return _shot_render('B4-stack-bone', P54, 130, -0.46)


def b5_bank():
    """Fifteen packs, five across and three deep, colour-striped by column, shot low so they
    tower. The loose-nut version of this shot was cut: nuts.py's geometry is built to sit
    behind glossy film at pack scale and reads as coffee beans strewn across a floor."""
    wipe()
    cyc(hexlin(GRAPHITE))
    _keyrig(340, 60, 72, fill_loc=(5.2, -3.2, 1.6), fill_size=(5.2, 5.2))
    _sweep_lights(30, 12)
    _world((0.32, 0.32, 0.34), 0.06)
    order = ['almond', 'pecan', 'pistachio', 'pecan', 'almond']
    made = {}
    for c, nut in enumerate(order):
        for r in range(3):
            if nut in made:
                ob = clone(made[nut], (0, 0, 0))
            else:
                ob = make_pack(nut); made[nut] = ob
            ob.location = (-1.44 + c * 0.72, 0.84 - r * 0.70, 0)
            ob.rotation_euler = (0, 0, math.radians(0))
    # Low enough that the front rank towers and the two behind it show only their shoulders
    # and the top of the wall type, which is what makes the bank read as deep.
    _cam((0.0, -4.55, 0.74), (0.0, 0.10, 0.60), 76)
    return _shot_render('B5-bank-graphite', P43, 130, -0.30)


def b6_checker():
    """Nine packs, three of each, alternating across a three by three grid, straight down.
    The colourway does the rhythm; nothing else has to."""
    wipe()
    _flat_floor(hexlin(BONE))
    area_light('key', (-1.9, -2.2, 4.6), (math.radians(26), 0, math.radians(-38)), (5.0, 5.0), 620)
    area_light('fill', (2.4, 1.8, 3.4), (math.radians(-30), 0, math.radians(46)), (4.0, 4.0), 205,
               (0.95, 0.97, 1.0))
    _world((0.88, 0.86, 0.82), 0.20)
    lie = PACK_W * PACK_D * 0.52
    layout = ['almond', 'pecan', 'pistachio',
              'pistachio', 'almond', 'pecan',
              'pecan', 'pistachio', 'almond']
    made = {}
    for i, nut in enumerate(layout):
        r, c = divmod(i, 3)
        if nut in made:
            ob = clone(made[nut], (0, 0, 0))
        else:
            ob = make_pack(nut, center=True); made[nut] = ob
        ob.location = (-0.92 + c * 0.92, 0.92 - r * 0.92, lie * 0.5)
        ob.rotation_euler = (math.radians(-90), 0, math.radians(0))
        ob.scale = (1.0, 0.52, 1.0)
    cam = bpy.data.cameras.new('cam'); cam.type = 'ORTHO'; cam.ortho_scale = 3.15
    cob = bpy.data.objects.new('cam', cam); cob.location = (0.0, 0.0, 7.0)
    bpy.context.collection.objects.link(cob); bpy.context.scene.camera = cob
    return _shot_render('B6-checker-bone', PSQ, 130, -0.92)


def b7_cascade():
    """Five pistachios stepping across and back on near-black, rim lit. Each one catches the
    rim a little less, so the row falls away into the dark."""
    wipe()
    cyc(hexlin(INK))
    _keyrig(260, 24, 42, fill_loc=(4.4, -2.4, 1.5), fill_size=(3.6, 3.6))
    _sweep_lights(13, 5)
    area_light('rim', (2.2, 2.6, 2.1), (math.radians(-58), 0, math.radians(30)), (1.6, 3.0), 320)
    _world((0.16, 0.16, 0.18), 0.04)
    base = make_pack('pistachio')
    base.location = (-1.28, -0.52, 0)
    base.rotation_euler = (0, 0, math.radians(-22))
    for i in range(1, 5):
        clone(base, (-1.28 + i * 0.70, -0.52 + i * 0.34, 0), rot_z=-22)
    _cam((-0.85, -4.25, 1.05), (0.15, 0.10, 0.50), 88)
    return _shot_render('B7-pistachio-cascade', P43, 140, -0.20)


def b8_monolith():
    """One pack, very low, very close, cropped off the top. Architecture, not product."""
    wipe()
    cyc(hexlin(GRAPHITE))
    _keyrig(320, 36, 70, fill_loc=(4.6, -2.6, 1.2), fill_size=(4.4, 4.4))
    _sweep_lights(30, 12)
    _world((0.32, 0.32, 0.34), 0.06)
    ob = make_pack('almond')
    ob.rotation_euler = (0, 0, math.radians(26))
    _cam((0.86, -1.95, 0.16), (0.0, 0.0, 0.70), 95)
    return _shot_render('B8-almond-monolith', P54, 140, -0.30)


def b9_horizon():
    """Twelve packs in one long line across the bottom of a very large empty frame. A poster
    crop: the set is mostly nothing, and the row is a coloured rule along the base."""
    wipe()
    cyc(hexlin(BONE))
    _keyrig(285, 60, 55)
    _sweep_lights(62, 26)
    _world((0.88, 0.86, 0.82), 0.08)
    order = ['almond', 'pecan', 'pistachio']
    made = {}
    for i in range(12):
        nut = order[i % 3]
        if nut in made:
            ob = clone(made[nut], (0, 0, 0))
        else:
            ob = make_pack(nut); made[nut] = ob
        ob.location = (-3.03 + i * 0.55, 0.0, 0)
        ob.rotation_euler = (0, 0, math.radians(0))
    _cam((0.0, -8.6, 1.15), (0.0, 0.0, 0.78), 70)
    return _shot_render('B9-horizon-bone', PWIDE, 130, -0.42)


def b10_trio_tonal():
    """Three of each, in three tight tonal blocks, one frame. The backdrop is almond's own
    ground, so one third of the picture is pack-coloured and the other two push off it."""
    wipe()
    cyc(hexlin(TONAL['almond']))
    _keyrig(320, 50, 62, fill_loc=(4.8, -2.8, 1.6), fill_size=(4.6, 4.6))
    _sweep_lights(40, 17)
    _world((0.44, 0.30, 0.22), 0.08)
    made = {}
    plan = [('almond', -1.42, 0.30), ('almond', -1.06, -0.18),
            ('pecan', -0.16, 0.30), ('pecan', 0.20, -0.18),
            ('pistachio', 1.10, 0.30), ('pistachio', 1.46, -0.18)]
    for nut, x, y in plan:
        if nut in made:
            ob = clone(made[nut], (0, 0, 0))
        else:
            ob = make_pack(nut); made[nut] = ob
        ob.location = (x, y, 0)
        ob.rotation_euler = (0, 0, math.radians(14 if y < 0 else -10))
    _cam((0.0, -5.6, 1.05), (0.0, 0.0, 0.54), 74)
    return _shot_render('B10-pairs-tonal', P43, 130, -0.34)


ART = {'b1': b1_wall, 'b2': b2_colonnade, 'b3': b3_shingles, 'b4': b4_stack,
       'b5': b5_bank, 'b6': b6_checker, 'b7': b7_cascade, 'b8': b8_monolith,
       'b9': b9_horizon, 'b10': b10_trio_tonal}

for k in (sys.argv[1:] or list(ART)):
    print('=== shot', k, flush=True)
    ART[k]()
print('ALL DONE', flush=True)
