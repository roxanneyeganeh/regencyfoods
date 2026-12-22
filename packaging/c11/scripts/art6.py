"""Fifth pass, built from the reference: loud colour, packs at angles, props everywhere.

What the reference shots all share, and what none of my previous forty had:

- Saturated colour, two or three of them in one frame, meeting at hard corners. Not one
  tasteful ground.
- Packs tilted, leaning, stacked off-axis, tumbling. Almost never standing straight.
- Props: the product itself, paper cut-outs, discs and shapes in accent colours, scattered.
- Hard shadow with a defined edge.
- Repetition to the edge of frame, so the pack becomes a pattern.

The pack's own colourway stays as approved - dark brown, wine, navy - which is what makes
the loud grounds work: the packs read as dark blocks against them. No green anywhere.
"""
import os, sys, math, random

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'scene.py')).read()
_src = _src[:_src.rindex('SCENES[SCENE]()')]
exec(compile(_src, os.path.join(HERE, 'scene.py'), 'exec'), globals())

PREVIEW = not globals().get('FINAL', False)
P43, P54, PSQ = (2000, 1500), (1500, 1875), (1700, 1700)
EXPO = -0.36

# Accent grounds. Deliberately nothing like the pack colours, and no green.
PINK, CORAL, TANG = '#FF4D8D', '#FF7A66', '#FF6B2C'
LILAC, BLUE, BUTTER = '#B79BE8', '#2B4DE8', '#FFD24A'
CREAM, SKY, PLUM = '#F6EFE2', '#9FC6F0', '#6B2B5A'
TINT = {'almond': '#F4C7A1', 'pecan': '#E9A8A0', 'pistachio': '#BFD3E8'}
GROUND = {'almond': '#4A2A14', 'pecan': '#5A1F2A', 'pistachio': '#1E2F55'}


def hx(h):
    return srgb_lin(tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)))


def mat(name, colour, rough=0.92, spec=0.14):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*hx(colour), 1)
    b.inputs['Roughness'].default_value = rough
    if 'Specular IOR Level' in b.inputs:
        b.inputs['Specular IOR Level'].default_value = spec
    return m


def matte(ob, rough=0.66):
    for sl in ob.material_slots:
        b = next((n for n in sl.material.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if not b:
            continue
        for k in ('Coat Weight', 'Clearcoat'):
            if k in b.inputs:
                b.inputs[k].default_value = 0.0
        if 'Specular IOR Level' in b.inputs and not b.inputs['Specular IOR Level'].is_linked:
            b.inputs['Specular IOR Level'].default_value = 0.12
        r = b.inputs['Roughness']
        if r.is_linked and r.links[0].from_node.type == 'MAP_RANGE':
            r.links[0].from_node.inputs['To Min'].default_value = rough
            r.links[0].from_node.inputs['To Max'].default_value = 0.09
        elif not r.is_linked:
            r.default_value = rough
    return ob


def P(nut, loc=(0, 0, 0), rot=(0, 0, 0), center=False, scale=None):
    ob = matte(make_pack(nut, center=center))
    ob.location = loc
    ob.rotation_euler = tuple(math.radians(a) for a in rot)
    if scale:
        ob.scale = scale
    return ob


def clone(ob, loc, rot=(0, 0, 0), scale=None):
    n = ob.copy(); bpy.context.collection.objects.link(n)
    n.location = loc
    n.rotation_euler = tuple(math.radians(a) for a in rot)
    if scale:
        n.scale = scale
    return n


def _obj(name, bm, material):
    me = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(material)
    return ob


def plane(name, verts, material):
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(v) for v in verts])
    return _obj(name, bm, material)


def disc(name, r, loc, material, thick=0.012, seg=64, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg,
                          radius1=r, radius2=r, depth=thick)
    ob = _obj(name, bm, material)
    ob.location = loc
    ob.rotation_euler = tuple(math.radians(a) for a in rot)
    return ob


def pill(name, rx, ry, loc, material, thick=0.012, rot=(0, 0, 0), seg=72):
    """A flat oval - the shape of the logo's O, used as a paper prop."""
    bm = bmesh.new()
    top, bot = [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        top.append(bm.verts.new((rx * math.cos(a), ry * math.sin(a), thick / 2)))
        bot.append(bm.verts.new((rx * math.cos(a), ry * math.sin(a), -thick / 2)))
    bm.faces.new(top); bm.faces.new(list(reversed(bot)))
    for i in range(seg):
        j = (i + 1) % seg
        bm.faces.new([top[i], top[j], bot[j], bot[i]])
    ob = _obj(name, bm, material)
    ob.location = loc
    ob.rotation_euler = tuple(math.radians(a) for a in rot)
    return ob


def scallop(name, r, lobes, loc, material, thick=0.05, depth=0.16, seg=320, rot=(0, 0, 0)):
    """A die-cut scalloped disc, as on the reference tea boxes."""
    bm = bmesh.new()
    top, bot = [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        rr = r * (1.0 + depth * math.cos(lobes * a))
        top.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), thick / 2)))
        bot.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), -thick / 2)))
    bm.faces.new(top); bm.faces.new(list(reversed(bot)))
    for i in range(seg):
        j = (i + 1) % seg
        bm.faces.new([top[i], top[j], bot[j], bot[i]])
    ob = _obj(name, bm, material)
    ob.location = loc
    ob.rotation_euler = tuple(math.radians(a) for a in rot)
    return ob


def paper_sheets(colours, seed=3, n=6, span=1.5):
    """Sheets of coloured paper laid over each other at angles, as the ground. The reference
    shots almost never use a seamless: they use three or four overlapping sheets, and the
    edges between them are a large part of the composition."""
    rnd = random.Random(seed)
    for i in range(n):
        c = colours[i % len(colours)]
        w, h = rnd.uniform(1.5, 2.6), rnd.uniform(1.2, 2.2)
        x, y = rnd.uniform(-span, span), rnd.uniform(-span, span)
        a = math.radians(rnd.uniform(0, 90))
        z = 0.002 + i * 0.0016
        ca, sa = math.cos(a), math.sin(a)
        pts = [(-w, -h), (w, -h), (w, h), (-w, h)]
        plane(f'sheet{i}', [(x + px * ca - py * sa, y + px * sa + py * ca, z) for px, py in pts],
              mat(f'sheetm{i}', c))


def blob(name, r, loc, material, lobes=3, depth=0.22, seg=180, h=0.10):
    """A wavy ceramic dish form - a prop with a bit of character, as in the reference."""
    bm = bmesh.new()
    top, bot = [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        rr = r * (1.0 + depth * math.sin(lobes * a))
        top.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), h / 2)))
        bot.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), -h / 2)))
    bm.faces.new(top); bm.faces.new(list(reversed(bot)))
    for i in range(seg):
        j = (i + 1) % seg
        bm.faces.new([top[i], top[j], bot[j], bot[i]])
    ob = _obj(name, bm, material)
    ob.location = loc
    for pl in ob.data.polygons:
        pl.use_smooth = True
    return ob


def corner(left, right, floor, wall_y=2.4, split_x=0.0, high=9.0, span=14.0):
    """Two walls in different colours meeting at a vertical seam, over a third on the floor.
    This is the thing the reference does that none of my sets did."""
    plane('wL', [(-span, wall_y, 0), (split_x, wall_y, 0),
                 (split_x, wall_y, high), (-span, wall_y, high)], mat('wL', left))
    plane('wR', [(split_x, wall_y, 0), (span, wall_y, 0),
                 (span, wall_y, high), (split_x, wall_y, high)], mat('wR', right))
    plane('fl', [(-span, -18, 0), (span, -18, 0), (span, wall_y, 0), (-span, wall_y, 0)],
          mat('fl', floor))


def seamless(colour, wall_y=2.4, high=9.0, span=14.0):
    plane('w', [(-span, wall_y, 0), (span, wall_y, 0),
                (span, wall_y, high), (-span, wall_y, high)], mat('w', colour))
    plane('fl', [(-span, -18, 0), (span, -18, 0), (span, wall_y, 0), (-span, wall_y, 0)],
          mat('fl', colour))


def flatfloor(colour, span=12.0):
    plane('fl', [(-span, -span, 0), (span, -span, 0), (span, span, 0), (-span, span, 0)],
          mat('fl', colour))


def sun(energy, rot, angle=0.35):
    li = bpy.data.lights.new('sun', 'SUN'); li.energy = energy
    li.angle = math.radians(angle)
    ob = bpy.data.objects.new('sun', li)
    ob.rotation_euler = tuple(math.radians(a) for a in rot)
    bpy.context.collection.objects.link(ob)
    return ob


def soft(key=180, fill=70, top=60):
    _keyrig(key, fill, top, fill_loc=(4.0, -2.6, 1.7), fill_size=(4.0, 4.0))


LIE = None


def lie_h():
    global LIE
    if LIE is None:
        LIE = PACK_W * PACK_D * 0.52
    return LIE


# ------------------------------------------------------------------ the shots

def g1_corner_tumble():
    """Three colours meeting at a corner, three packs leaning on each other off-axis."""
    wipe(); corner(PLUM, LILAC, TANG, wall_y=2.0, split_x=-0.25)
    sun(5.6, (58, 0, -40), angle=0.3); soft(60, 26, 24)
    _world((0.6, 0.55, 0.6), 0.05)
    P('pecan', loc=(-0.52, 0.30, 0.0), rot=(0, 0, 10))
    P('almond', loc=(0.34, -0.10, 0.50), rot=(0, 22, -16))
    P('pistachio', loc=(0.92, 0.42, 0.0), rot=(0, -11, 24))
    _cam((0.0, -4.70, 1.12), (0.05, 0.0, 0.50), 66)
    return _shot_render('G1-corner-tumble', P43, 150, EXPO)


def g2_stack_tower():
    """A leaning tower of packs on hot pink, with cut-out ovals fallen round the base."""
    wipe(); seamless(PINK, wall_y=2.2)
    sun(5.0, (60, 0, -34), angle=0.4); soft(70, 30, 26)
    _world((0.8, 0.5, 0.6), 0.06)
    lie = lie_h()
    made = {}
    for i, nut in enumerate(['almond', 'pecan', 'pistachio', 'pecan', 'almond']):
        ob = clone(made[nut], (0, 0, 0)) if nut in made else None
        if ob is None:
            ob = P(nut, center=True); made[nut] = ob
        ob.location = (0.055 * (1 if i % 2 else -1), 0.0, lie * 0.52 + i * lie * 0.60)
        ob.rotation_euler = (math.radians(-90), 0, math.radians(-14 + i * 9))
        ob.scale = (1.0, 0.52, 1.0)
    om = mat('om', TINT['pecan'])
    for n, (x, y, rz) in enumerate([(-0.95, -0.55, 18), (0.88, -0.70, -34),
                                    (-0.62, -1.05, 62), (1.05, -0.22, 8)]):
        pill(f'p{n}', 0.26, 0.16, (x, y, 0.006), om, rot=(0, 0, rz))
    _cam((1.20, -3.10, 2.30), (0.0, 0.0, 0.74), 72)
    return _shot_render('G2-stack-tower', P54, 150, EXPO)


def g3_flatlay_props():
    """Top down on butter yellow: packs at angles among paper ovals and discs."""
    wipe(); flatfloor(CREAM)
    paper_sheets([BUTTER, PINK, SKY, TANG], seed=9, n=5, span=1.1)
    sun(5.2, (44, 0, -52), angle=0.6)
    area_light('fill', (2.4, 2.0, 4.4), (math.radians(-26), 0, math.radians(42)),
               (5.0, 5.0), 260)
    _world((0.9, 0.8, 0.5), 0.14)
    lie = lie_h()
    rnd = random.Random(5)
    made = {}
    for i, (x, y, rz) in enumerate([(-0.72, 0.52, 14), (0.26, 0.74, -28),
                                    (0.86, -0.12, 52), (-0.46, -0.62, -8)]):
        nut = ['almond', 'pecan', 'pistachio', 'pecan'][i]
        ob = clone(made[nut], (0, 0, 0)) if nut in made else P(nut, center=True)
        made.setdefault(nut, ob)
        ob.location = (x, y, lie * 0.5)
        ob.rotation_euler = (math.radians(-90), 0, math.radians(rz))
        ob.scale = (1.0, 0.52, 1.0)
    cols = [PINK, TANG, LILAC, CORAL, TINT['almond']]
    for n in range(14):
        c = cols[n % len(cols)]
        x, y = rnd.uniform(-1.5, 1.5), rnd.uniform(-1.2, 1.2)
        if n % 3 == 0:
            scallop(f's{n}', rnd.uniform(0.10, 0.19), 8, (x, y, 0.025), mat(f'sm{n}', c),
                    rot=(0, 0, rnd.uniform(0, 360)))
        else:
            pill(f'q{n}', rnd.uniform(0.11, 0.22), rnd.uniform(0.07, 0.13), (x, y, 0.007),
                 mat(f'qm{n}', c), rot=(0, 0, rnd.uniform(0, 360)))
    cam = bpy.data.cameras.new('cam'); cam.type = 'ORTHO'; cam.ortho_scale = 3.5
    cob = bpy.data.objects.new('cam', cam); cob.location = (0.0, 0.0, 7.0)
    bpy.context.collection.objects.link(cob); bpy.context.scene.camera = cob
    return _shot_render('G3-flatlay-props', PSQ, 160, -0.80)


def g4_wall_of_packs():
    """Packs standing in ranks to every edge on electric blue. Stacked flat they read as a
    dark mass of edges; standing, the wall type tiles across the frame and becomes a pattern."""
    wipe(); seamless(BLUE, wall_y=2.6)
    soft(360, 150, 130)
    _world((0.34, 0.44, 0.9), 0.10)
    made = {}
    order = ['pecan', 'almond', 'pistachio']
    for row in range(3):
        for col in range(5):
            nut = order[(col + row) % 3]
            ob = clone(made[nut], (0, 0, 0)) if nut in made else P(nut)
            made.setdefault(nut, ob)
            ob.location = (-1.52 + col * 0.76, 0.72 - row * 0.62, 0)
            ob.rotation_euler = (0, 0, math.radians(-3 + (col % 3) * 3))
    _cam((0.0, -4.40, 2.25), (0.0, 0.06, 0.48), 74)
    return _shot_render('G4-wall-of-packs', P43, 150, EXPO)


def g5_scallop_plinth():
    """A fat scalloped disc as the plinth, lilac on coral, one pack square on."""
    wipe(); seamless(CORAL, wall_y=2.0)
    scallop('plinth', 0.72, 10, (0, 0.1, 0.13), mat('pl', LILAC), thick=0.26, depth=0.13)
    P('pistachio', loc=(0, 0.1, 0.26), rot=(0, 0, 6))
    sun(4.6, (62, 0, -36), angle=0.4); soft(80, 34, 30)
    _world((0.9, 0.6, 0.5), 0.07)
    pill('o1', 0.30, 0.19, (-1.15, -0.5, 0.007), mat('o1m', BUTTER), rot=(0, 0, 22))
    pill('o2', 0.24, 0.15, (1.18, -0.75, 0.007), mat('o2m', PINK), rot=(0, 0, -40))
    _cam((0.26, -3.55, 0.86), (0.0, 0.05, 0.60), 80)
    return _shot_render('G5-scallop-plinth', P54, 150, EXPO)


def g6_falling():
    """Five packs caught mid-air at every angle over a cream floor, hard shadows below."""
    wipe(); seamless(CREAM, wall_y=3.2, high=11.0)
    sun(6.4, (52, 0, -44), angle=0.25); soft(60, 26, 30)
    _world((0.86, 0.84, 0.78), 0.06)
    made = {}
    drops = [(-1.02, 0.30, 1.72, (34, 18, 20)), (-0.18, -0.20, 2.42, (-22, 40, -30)),
             (0.86, 0.42, 1.28, (54, -26, 64)), (1.32, -0.42, 2.10, (12, 62, -12)),
             (-0.72, -0.56, 0.86, (-44, -14, 40))]
    for i, (x, y, z, r) in enumerate(drops):
        nut = ['almond', 'pecan', 'pistachio'][i % 3]
        ob = clone(made[nut], (0, 0, 0)) if nut in made else P(nut, center=True)
        made.setdefault(nut, ob)
        ob.location = (x, y, z)
        ob.rotation_euler = tuple(math.radians(a) for a in r)
    P('pecan', loc=(0.12, 0.0, 0.0), rot=(0, 0, 14))
    _cam((0.0, -4.60, 1.40), (0.0, 0.0, 1.32), 60)
    return _shot_render('G6-falling', P54, 150, EXPO)


def g7_pile_crop():
    """Packs overlapping to every edge, no ground visible at all. Shot from just above."""
    wipe(); flatfloor(PINK)
    sun(4.6, (48, 0, -50), angle=0.7)
    area_light('fill', (2.0, 1.8, 3.8), (math.radians(-28), 0, math.radians(44)),
               (4.4, 4.4), 240)
    _world((0.8, 0.5, 0.6), 0.14)
    lie = lie_h()
    rnd = random.Random(21)
    made = {}
    spots = [(-0.78, 0.60, 0), (0.08, 0.72, 1), (0.84, 0.46, 0), (-0.92, -0.06, 1),
             (0.00, 0.02, 2), (0.90, -0.12, 1), (-0.70, -0.70, 0), (0.18, -0.74, 1),
             (0.92, -0.80, 0), (-0.26, 0.34, 2)]
    for i, (x, y, lift) in enumerate(spots):
        nut = ['almond', 'pecan', 'pistachio'][i % 3]
        ob = clone(made[nut], (0, 0, 0)) if nut in made else P(nut, center=True)
        made.setdefault(nut, ob)
        ob.location = (x, y, lie * 0.5 + lift * lie * 1.04)
        ob.rotation_euler = (math.radians(-90 + rnd.uniform(-9, 9)), rnd.uniform(-0.06, 0.06),
                             math.radians(rnd.uniform(0, 360)))
        ob.scale = (1.0, 0.52, 1.0)
    _cam((0.0, -0.40, 3.30), (0.0, -0.08, 0.14), 58)
    return _shot_render('G7-pile-crop', PSQ, 160, -0.72)


def g8_pill_forest():
    """Oversized versions of the pack's own window oval, standing as boards around it."""
    wipe(); corner(BUTTER, PINK, LILAC, wall_y=2.3, split_x=0.6)
    soft(150, 60, 56)
    sun(3.4, (64, 0, -34), angle=0.5)
    _world((0.8, 0.7, 0.6), 0.07)
    pill('bigA', 0.62, 0.95, (-0.96, 0.9, 0.95), mat('bA', TANG), thick=0.05, rot=(90, 0, 8))
    pill('bigB', 0.48, 0.74, (1.08, 0.7, 0.74), mat('bB', CREAM), thick=0.05, rot=(90, 0, -12))
    P('pecan', loc=(0.06, 0.0, 0.0), rot=(0, 0, 12))
    pill('lay', 0.34, 0.21, (-0.72, -0.82, 0.007), mat('lm', BLUE), rot=(0, 0, 28))
    _cam((0.18, -3.90, 0.92), (0.0, 0.1, 0.66), 74)
    return _shot_render('G8-pill-forest', P43, 150, EXPO)


def g9_diagonal_grid():
    """The whole range repeated on a diagonal grid over layered paper, straight down. Product
    as wallpaper, which is what the reference does with its boxes."""
    wipe(); flatfloor(CREAM)
    paper_sheets([CORAL, BUTTER, SKY], seed=4, n=4, span=0.9)
    area_light('a', (-2.4, -2.4, 5.0), (math.radians(24), 0, math.radians(-40)), (6, 6), 520)
    area_light('b', (2.4, 2.4, 5.0), (math.radians(-24), 0, math.radians(40)), (6, 6), 300)
    _world((0.86, 0.82, 0.76), 0.16)
    lie = lie_h()
    made = {}
    order = ['almond', 'pecan', 'pistachio']
    k = 0
    for row in range(4):
        for col in range(4):
            nut = order[(row + col) % 3]
            ob = clone(made[nut], (0, 0, 0)) if nut in made else P(nut, center=True)
            made.setdefault(nut, ob)
            ob.location = (-1.32 + col * 0.88 + (0.44 if row % 2 else 0),
                           1.32 - row * 0.88, lie * 0.5)
            ob.rotation_euler = (math.radians(-90), 0, math.radians(32))
            ob.scale = (1.0, 0.52, 1.0)
            k += 1
    cam = bpy.data.cameras.new('cam'); cam.type = 'ORTHO'; cam.ortho_scale = 3.5
    cob = bpy.data.objects.new('cam', cam); cob.location = (0.0, 0.0, 7.0)
    bpy.context.collection.objects.link(cob); bpy.context.scene.camera = cob
    return _shot_render('G9-diagonal-grid', PSQ, 160, -0.80)


def g10_lean_pair():
    """Two packs propped against each other on a plum floor, sky wall, hard shadow."""
    wipe(); seamless(SKY, wall_y=1.7)
    paper_sheets([PLUM, CORAL, BLUE, BUTTER], seed=7, n=5, span=1.2)
    sun(6.2, (64, 0, -46), angle=0.22); soft(50, 22, 22)
    _world((0.6, 0.66, 0.78), 0.05)
    P('almond', loc=(-0.30, 0.0, 0.0), rot=(0, 15, 8))
    P('pistachio', loc=(0.40, -0.16, 0.0), rot=(0, -13, -10))
    blob('dish', 0.30, (1.16, -0.68, 0.05), mat('dm', CREAM, 0.5), lobes=4, depth=0.18)
    disc('d2', 0.14, (-1.22, -0.46, 0.012), mat('d2m', BUTTER))
    _cam((0.06, -3.70, 0.70), (0.0, 0.0, 0.50), 80)
    return _shot_render('G10-lean-pair', P43, 150, EXPO)


ART = {'g1': g1_corner_tumble, 'g2': g2_stack_tower, 'g3': g3_flatlay_props,
       'g4': g4_wall_of_packs, 'g5': g5_scallop_plinth, 'g6': g6_falling,
       'g7': g7_pile_crop, 'g8': g8_pill_forest, 'g9': g9_diagonal_grid,
       'g10': g10_lean_pair}

for k in (sys.argv[1:] or list(ART)):
    print('=== shot', k, flush=True)
    ART[k]()
print('ALL DONE', flush=True)
