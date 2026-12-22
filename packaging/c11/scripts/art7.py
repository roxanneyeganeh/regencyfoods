"""Thirty, each mapped to one of the supplied references.

The helper kit comes from art6.py (corner sets, paper sheets, pills, scallops, blobs) so
there is one definition of each. What is new here is quantity and fidelity: every shot below
names the reference it is copying and takes its ground colours, its camera height, its angle
of pack and its props from that picture rather than from taste.
"""
import os, sys, math, random

HERE = os.path.dirname(os.path.abspath(__file__))
_a6 = open(os.path.join(HERE, 'art6.py')).read()
_a6 = _a6[:_a6.index('# ------------------------------------------------------------------ the shots')]
exec(compile(_a6, os.path.join(HERE, 'art6.py'), 'exec'), globals())

PREVIEW = not globals().get('FINAL', False)

# Extra accents the references use that art6 did not carry
RED, BRICK, DUSK = '#D8322C', '#C0452F', '#3E4E8C'
MINT, PEACH, BONE2 = '#BFE3DC', '#F6C4A8', '#EDE6D8'


def glass_or(m):
    """Placeholder so the tumbler reads as a solid prop; real glass is slow to converge
    at preview sample counts and muddies the shot."""
    return m


def slab(name, size, loc, material, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    ob = _obj(name, bm, material)
    ob.location = loc
    ob.rotation_euler = tuple(math.radians(a) for a in rot)
    return ob


def tumbler(name, r, h, loc, material, seg=48):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg,
                          radius1=r * 0.88, radius2=r, depth=h)
    ob = _obj(name, bm, material)
    ob.location = loc
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def candle(name, loc, material, stickmat):
    disc(f'{name}_base', 0.17, (loc[0], loc[1], 0.045), material, thick=0.09, seg=48)
    tumbler(f'{name}_stick', 0.022, 0.62, (loc[0], loc[1], 0.40), stickmat)


def confetti(n, colours, span, seed=1, z=0.006):
    rnd = random.Random(seed)
    for i in range(n):
        c = colours[i % len(colours)]
        x, y = rnd.uniform(-span[0], span[0]), rnd.uniform(-span[1], span[1])
        if rnd.random() < 0.5:
            pill(f'cf{i}', rnd.uniform(0.05, 0.11), rnd.uniform(0.03, 0.07), (x, y, z),
                 mat(f'cfm{i}', c), rot=(0, 0, rnd.uniform(0, 360)))
        else:
            scallop(f'cs{i}', rnd.uniform(0.05, 0.10), 7, (x, y, z + 0.01),
                    mat(f'csm{i}', c), thick=0.02, rot=(0, 0, rnd.uniform(0, 360)))


def ortho(scale, z=7.0):
    cam = bpy.data.cameras.new('cam'); cam.type = 'ORTHO'; cam.ortho_scale = scale
    cob = bpy.data.objects.new('cam', cam); cob.location = (0.0, 0.0, z)
    bpy.context.collection.objects.link(cob); bpy.context.scene.camera = cob


def lay(nut, x, y, rz, made, lift=0):
    lie = lie_h()
    ob = clone(made[nut], (0, 0, 0)) if nut in made else P(nut, center=True)
    made.setdefault(nut, ob)
    ob.location = (x, y, lie * 0.5 + lift * lie * 1.04)
    ob.rotation_euler = (math.radians(-90), 0, math.radians(rz))
    ob.scale = (1.0, SQUASH, 1.0)
    return ob


S = {}


def shot(fn):
    S[fn.__name__.split('_')[0]] = fn
    return fn


# ============================================================ pastel / tolp (1-4)

@shot
def h1_pastel_pair():
    """tolp: two packs side by side, pastel two-tone ground, soft light, die-cut shape."""
    wipe(); corner(MINT, PEACH, BONE2, wall_y=2.0, split_x=0.1)
    soft(150, 70, 56); _world((0.8, 0.8, 0.78), 0.08)
    P('almond', loc=(-0.42, 0.0, 0.0), rot=(0, 0, 7))
    P('pistachio', loc=(0.44, 0.0, 0.0), rot=(0, 0, -6))
    scallop('s', 0.20, 8, (0.0, -0.80, 0.02), mat('sm', LILAC), thick=0.035)
    _cam((0.0, -4.20, 0.72), (0.0, 0.0, 0.50), 74)
    return _shot_render('H01-pastel-pair', P43, 140, EXPO)


@shot
def h2_pastel_stack():
    """tolp: one box resting on another at an angle, pastel, soft shadow."""
    wipe(); seamless(PEACH, wall_y=2.0)
    soft(160, 70, 60); sun(2.6, (62, 0, -38), angle=0.6)
    _world((0.85, 0.78, 0.74), 0.08)
    made = {}
    lay('pecan', 0.0, 0.0, -8, made)
    ob = P('almond', center=True)
    lie = lie_h()
    ob.location = (0.06, 0.04, lie * 1.55)
    ob.rotation_euler = (math.radians(-90), 0, math.radians(16))
    ob.scale = (1.0, SQUASH, 1.0)
    _cam((0.9, -2.9, 1.55), (0.0, 0.0, 0.34), 80)
    return _shot_render('H02-pastel-stack', P54, 140, EXPO)


@shot
def h3_pastel_row():
    """Aura: three in a row on a pastel ground, flat even light, ovals at the base."""
    wipe(); seamless(SKY, wall_y=2.2)
    soft(190, 90, 70); _world((0.7, 0.8, 0.9), 0.1)
    for n, x in (('almond', -0.80), ('pecan', 0.0), ('pistachio', 0.80)):
        P(n, loc=(x, 0, 0), rot=(0, 0, 0))
    pill('p1', 0.26, 0.16, (-1.25, -0.62, 0.007), mat('p1m', LILAC), rot=(0, 0, 14))
    pill('p2', 0.20, 0.13, (1.28, -0.70, 0.007), mat('p2m', PEACH), rot=(0, 0, -26))
    _cam((0.0, -5.00, 0.78), (0.0, 0.0, 0.50), 70)
    return _shot_render('H03-pastel-row', P43, 140, EXPO)


@shot
def h4_giant_scallop():
    """tolp die-cut: an oversized scalloped disc standing behind a single pack."""
    wipe(); seamless(BONE2, wall_y=2.4)
    scallop('big', 1.05, 9, (0.0, 1.5, 1.05), mat('bm', PINK), thick=0.06, depth=0.15,
            rot=(90, 0, 0))
    P('pecan', loc=(0.0, 0.0, 0.0), rot=(0, 0, 8))
    soft(170, 76, 62); _world((0.84, 0.8, 0.76), 0.08)
    _cam((0.16, -3.80, 0.86), (0.0, 0.1, 0.62), 78)
    return _shot_render('H04-giant-scallop', P54, 140, EXPO)


# ============================================================ bold corner / GUT (5-8)

@shot
def h5_corner_three():
    """GUT: three saturated planes, packs at three different angles, hard shadow."""
    wipe(); corner(PLUM, LILAC, TANG, wall_y=2.0, split_x=-0.25)
    sun(5.6, (58, 0, -40), angle=0.3); soft(60, 26, 24)
    _world((0.6, 0.55, 0.6), 0.05)
    P('pecan', loc=(-0.52, 0.30, 0.0), rot=(0, 0, 10))
    P('almond', loc=(0.34, -0.10, 0.50), rot=(0, 22, -16))
    P('pistachio', loc=(0.92, 0.42, 0.0), rot=(0, -11, 24))
    _cam((0.0, -4.70, 1.12), (0.05, 0.0, 0.50), 66)
    return _shot_render('H05-corner-three', P43, 140, EXPO)


@shot
def h6_corner_lean():
    """GUT: one pack tipped hard against the seam, neon ground."""
    wipe(); corner(BUTTER, BLUE, CORAL, wall_y=1.9, split_x=0.35)
    sun(6.0, (60, 0, -44), angle=0.25); soft(50, 22, 20)
    _world((0.6, 0.6, 0.7), 0.05)
    P('pistachio', loc=(0.10, 0.10, 0.44), rot=(0, 26, -12))
    _cam((0.0, -3.80, 0.92), (0.05, 0.0, 0.46), 72)
    return _shot_render('H06-corner-lean', P54, 140, EXPO)


@shot
def h7_corner_stack():
    """GUT: one upright, one balanced across it, two-colour wall."""
    wipe(); corner(RED, PINK, BUTTER, wall_y=2.0, split_x=0.0)
    sun(5.4, (58, 0, -36), angle=0.3); soft(60, 26, 26)
    _world((0.7, 0.5, 0.5), 0.05)
    P('almond', loc=(-0.36, 0.20, 0.0), rot=(0, 0, 6))
    ob = P('pecan', center=True)
    lie = lie_h()
    ob.location = (0.22, -0.10, 1.0 + lie * 0.5)
    ob.rotation_euler = (math.radians(-90), 0, math.radians(-22))
    ob.scale = (1.0, SQUASH, 1.0)
    _cam((0.2, -4.00, 1.18), (0.0, 0.0, 0.62), 72)
    return _shot_render('H07-corner-stack', P43, 140, EXPO)


@shot
def h8_corner_crop():
    """GUT, cropped: the seam running behind a single pack, tight."""
    wipe(); corner(DUSK, TANG, PLUM, wall_y=1.5, split_x=-0.1)
    sun(5.0, (62, 0, -40), angle=0.3); soft(70, 30, 26)
    _world((0.5, 0.5, 0.6), 0.05)
    P('pecan', loc=(0.0, 0.0, 0.0), rot=(0, 0, 13))
    _cam((0.22, -2.95, 0.66), (0.0, 0.0, 0.52), 92)
    return _shot_render('H08-corner-crop', P54, 140, EXPO)


# ============================================================ seamless stack (9-12)

@shot
def h9_stack_pink():
    """BANANA: a stack on a saturated seamless, shot high enough to read the top face."""
    wipe(); seamless(PINK, wall_y=2.2)
    sun(5.0, (60, 0, -34), angle=0.4); soft(70, 30, 26)
    _world((0.8, 0.5, 0.6), 0.06)
    made = {}
    lie = lie_h()
    for i, nut in enumerate(['almond', 'pecan', 'pistachio', 'pecan', 'almond']):
        ob = clone(made[nut], (0, 0, 0)) if nut in made else P(nut, center=True)
        made.setdefault(nut, ob)
        ob.location = (0.055 * (1 if i % 2 else -1), 0.0, lie * 0.5 + i * lie * 1.04)
        ob.rotation_euler = (math.radians(-90), 0, math.radians(-14 + i * 9))
        ob.scale = (1.0, SQUASH, 1.0)
    _cam((1.20, -3.30, 2.40), (0.0, 0.0, 0.80), 70)
    return _shot_render('H09-stack-pink', P54, 140, EXPO)


@shot
def h10_stack_butter():
    """BANANA: stack on butter with the product's own shapes fallen round the base."""
    wipe(); seamless(BUTTER, wall_y=2.2)
    sun(5.2, (58, 0, -36), angle=0.4); soft(70, 30, 26)
    _world((0.9, 0.8, 0.5), 0.07)
    made = {}
    lie = lie_h()
    for i, nut in enumerate(['pecan', 'almond', 'pecan', 'pistachio']):
        ob = clone(made[nut], (0, 0, 0)) if nut in made else P(nut, center=True)
        made.setdefault(nut, ob)
        ob.location = (0.04 * (1 if i % 2 else -1), 0.0, lie * 0.5 + i * lie * 1.04)
        ob.rotation_euler = (math.radians(-90), 0, math.radians(-10 + i * 7))
        ob.scale = (1.0, SQUASH, 1.0)
    confetti(9, [TINT['pecan'], TANG, CORAL], (1.3, 0.6), seed=4)
    _cam((1.05, -3.20, 1.95), (0.0, 0.0, 0.66), 72)
    return _shot_render('H10-stack-butter', P54, 140, EXPO)


@shot
def h11_two_stacks():
    """SNUG: two stacks side by side on one saturated colour."""
    wipe(); seamless(TANG, wall_y=2.6)
    soft(220, 90, 80); _world((0.9, 0.6, 0.4), 0.08)
    made = {}
    lie = lie_h()
    for col, x in ((0, -0.46), (1, 0.46)):
        for i in range(4):
            nut = ['almond', 'pecan', 'pistachio'][(i + col) % 3]
            ob = clone(made[nut], (0, 0, 0)) if nut in made else P(nut, center=True)
            made.setdefault(nut, ob)
            ob.location = (x + 0.03 * (1 if i % 2 else -1), 0.0, lie * 0.5 + i * lie * 1.04)
            ob.rotation_euler = (math.radians(-90), 0, math.radians(-6 + i * 5 + col * 8))
            ob.scale = (1.0, SQUASH, 1.0)
    _cam((0.9, -3.40, 2.00), (0.0, 0.0, 0.70), 70)
    return _shot_render('H11-two-stacks', P43, 140, EXPO)


@shot
def h12_mass_stack():
    """SNUG: stacks filling the frame, repeated until it is a pattern."""
    wipe(); seamless(PINK, wall_y=3.2)
    soft(300, 130, 110); _world((0.9, 0.5, 0.6), 0.09)
    made = {}
    lie = lie_h()
    for col in range(4):
        for i in range(5):
            nut = ['pecan', 'almond', 'pistachio'][(i + col) % 3]
            ob = clone(made[nut], (0, 0, 0)) if nut in made else P(nut, center=True)
            made.setdefault(nut, ob)
            ob.location = (-1.10 + col * 0.74, -0.2 + (col % 2) * 0.05,
                           lie * 0.5 + i * lie * 1.04)
            ob.rotation_euler = (math.radians(-90), 0, math.radians(-8 + i * 4 + col * 6))
            ob.scale = (1.0, SQUASH, 1.0)
    _cam((0.0, -3.40, 1.60), (0.0, 0.0, 1.10), 62)
    return _shot_render('H12-mass-stack', P43, 140, EXPO)


# ============================================================ flat lay + props (13-17)

@shot
def h13_flatlay_pink():
    """SNACK box: top down on pink, packs among paper shapes."""
    wipe(); flatfloor(PINK)
    sun(5.0, (44, 0, -52), angle=0.6)
    area_light('fill', (2.4, 2.0, 4.4), (math.radians(-26), 0, math.radians(42)), (5, 5), 280)
    _world((0.9, 0.6, 0.7), 0.14)
    made = {}
    for nut, x, y, rz in (('almond', -0.70, 0.50, 16), ('pecan', 0.34, 0.66, -30),
                          ('pistachio', 0.76, -0.30, 48), ('pecan', -0.52, -0.66, -6)):
        lay(nut, x, y, rz, made)
    confetti(16, [BUTTER, TANG, CREAM, LILAC], (1.6, 1.3), seed=6)
    ortho(3.6)
    return _shot_render('H13-flatlay-pink', PSQ, 150, -0.80)


@shot
def h14_flatlay_butter():
    """COOL HAUS: top down, scalloped discs scattered among the packs."""
    wipe(); flatfloor(BUTTER)
    sun(5.0, (46, 0, -50), angle=0.6)
    area_light('fill', (2.2, 1.8, 4.2), (math.radians(-28), 0, math.radians(44)), (5, 5), 260)
    _world((0.9, 0.8, 0.5), 0.14)
    made = {}
    for nut, x, y, rz in (('pecan', -0.56, 0.42, 22), ('pistachio', 0.52, 0.40, -18),
                          ('almond', 0.0, -0.56, 6)):
        lay(nut, x, y, rz, made)
    rnd = random.Random(8)
    for i in range(10):
        scallop(f'd{i}', rnd.uniform(0.11, 0.21), 8,
                (rnd.uniform(-1.5, 1.5), rnd.uniform(-1.3, 1.3), 0.03),
                mat(f'dm{i}', [PINK, CORAL, LILAC, BLUE][i % 4]), thick=0.03,
                rot=(0, 0, rnd.uniform(0, 360)))
    ortho(3.6)
    return _shot_render('H14-flatlay-butter', PSQ, 150, -0.80)


@shot
def h15_flatlay_paper():
    """HVERDAG from above: overlapping sheets of coloured paper as the ground."""
    wipe(); flatfloor(CREAM)
    paper_sheets([RED, BLUE, TANG, BUTTER], seed=11, n=5, span=1.0)
    sun(5.2, (44, 0, -48), angle=0.5)
    area_light('fill', (2.2, 2.0, 4.2), (math.radians(-26), 0, math.radians(44)), (5, 5), 240)
    _world((0.8, 0.76, 0.7), 0.13)
    made = {}
    for nut, x, y, rz in (('almond', -0.50, 0.34, 28), ('pecan', 0.46, 0.10, -14),
                          ('pistachio', -0.14, -0.64, 52)):
        lay(nut, x, y, rz, made)
    ortho(3.3)
    return _shot_render('H15-flatlay-paper', PSQ, 150, -0.80)


@shot
def h16_cluster():
    """Dr.Jart: a tight cluster of the range on a pale ground with confetti."""
    wipe(); flatfloor(CREAM)
    sun(4.4, (50, 0, -46), angle=0.7)
    area_light('fill', (2.0, 1.8, 4.0), (math.radians(-30), 0, math.radians(46)), (5, 5), 300)
    _world((0.88, 0.86, 0.82), 0.16)
    made = {}
    for nut, x, y, rz in (('almond', -0.34, 0.22, 10), ('pecan', 0.30, 0.30, -16),
                          ('pistachio', 0.06, -0.38, 34)):
        lay(nut, x, y, rz, made)
    confetti(20, [PINK, BLUE, BUTTER, CORAL], (1.2, 1.0), seed=13)
    ortho(2.9)
    return _shot_render('H16-cluster', PSQ, 150, -0.80)


@shot
def h17_discs_pair():
    """COOL HAUS: two packs and a field of flat discs, straight down, coral."""
    wipe(); flatfloor(CORAL)
    sun(4.8, (48, 0, -50), angle=0.6)
    area_light('fill', (2.2, 1.8, 4.0), (math.radians(-28), 0, math.radians(44)), (5, 5), 250)
    _world((0.9, 0.6, 0.55), 0.14)
    made = {}
    lay('pecan', -0.42, 0.10, 14, made)
    lay('pistachio', 0.46, -0.16, -22, made)
    rnd = random.Random(17)
    for i in range(12):
        disc(f'c{i}', rnd.uniform(0.09, 0.17),
             (rnd.uniform(-1.5, 1.5), rnd.uniform(-1.3, 1.3), 0.008),
             mat(f'cm{i}', [CREAM, BUTTER, PLUM, BLUE][i % 4]))
    ortho(3.5)
    return _shot_render('H17-discs-pair', PSQ, 150, -0.80)


# ============================================================ paper layers (18-21)

@shot
def h18_hverdag():
    """HVERDAG: layered red/blue/orange paper, ceramic dish, candle, warm raking light."""
    wipe(); seamless(BONE2, wall_y=1.5)
    paper_sheets([RED, BLUE, TANG, BUTTER], seed=3, n=5, span=1.1)
    sun(5.4, (60, 0, -48), angle=0.35); soft(50, 24, 22)
    _world((0.8, 0.74, 0.68), 0.05)
    made = {}
    lay('pecan', -0.26, 0.10, 24, made)
    lay('almond', 0.40, -0.28, -16, made, lift=1)
    blob('dish', 0.30, (1.12, 0.52, 0.05), mat('dm', CREAM, 0.5), lobes=4, depth=0.18)
    candle('cand', (-1.16, 0.60, 0), mat('cb', BONE2, 0.5), mat('cs', RED, 0.6))
    _cam((0.55, -3.30, 1.70), (0.0, -0.05, 0.10), 58)
    return _shot_render('H18-hverdag', P54, 150, EXPO)


@shot
def h19_paper_pair():
    """HVERDAG: two packs overlapping on layered paper, warm side light."""
    wipe(); seamless(BONE2, wall_y=1.5)
    paper_sheets([BLUE, RED, BUTTER], seed=15, n=4, span=0.9)
    sun(5.2, (62, 0, -44), angle=0.35); soft(55, 25, 24)
    _world((0.8, 0.74, 0.68), 0.05)
    made = {}
    lay('pistachio', -0.22, 0.12, 18, made)
    lay('pecan', 0.34, -0.16, -24, made, lift=1)
    _cam((0.45, -3.05, 1.40), (0.0, -0.05, 0.12), 62)
    return _shot_render('H19-paper-pair', P43, 150, EXPO)


@shot
def h20_props_table():
    """HVERDAG: pack with a glass, a book slab and a dish, diagonal composition."""
    wipe(); seamless(BONE2, wall_y=1.6)
    paper_sheets([TANG, BLUE, RED], seed=23, n=4, span=1.0)
    sun(5.0, (60, 0, -42), angle=0.4); soft(60, 28, 24)
    _world((0.8, 0.76, 0.7), 0.05)
    P('almond', loc=(-0.10, 0.10, 0.0), rot=(0, 0, 16))
    slab('book', (0.62, 0.44, 0.07), (0.92, 0.34, 0.035), mat('bm2', PLUM), rot=(0, 0, 22))
    tumbler('glass', 0.11, 0.26, (-0.92, -0.10, 0.13), glass_or(mat('gm', CREAM, 0.25)))
    blob('dish2', 0.24, (0.62, -0.60, 0.04), mat('dm2', BUTTER, 0.6), lobes=5, depth=0.2)
    _cam((0.52, -3.70, 1.20), (0.0, -0.05, 0.22), 64)
    return _shot_render('H20-props-table', P43, 150, EXPO)


@shot
def h21_paper_crop():
    """HVERDAG cropped: paper edges running across frame behind one pack."""
    wipe(); seamless(BONE2, wall_y=1.4)
    paper_sheets([RED, BUTTER, BLUE], seed=31, n=4, span=0.8)
    sun(5.6, (64, 0, -50), angle=0.3); soft(45, 20, 20)
    _world((0.8, 0.74, 0.68), 0.05)
    P('pecan', loc=(0.0, 0.0, 0.0), rot=(0, 0, 11))
    _cam((0.30, -3.10, 0.62), (0.0, 0.0, 0.44), 80)
    return _shot_render('H21-paper-crop', P54, 150, EXPO)


# ============================================================ repeat pattern (22-25)

@shot
def h22_diagonal_grid():
    """residue: the range on a diagonal grid, straight down, over paper."""
    wipe(); flatfloor(CREAM)
    paper_sheets([CORAL, BUTTER, SKY], seed=4, n=4, span=0.9)
    area_light('a', (-2.4, -2.4, 5.0), (math.radians(24), 0, math.radians(-40)), (6, 6), 520)
    area_light('b', (2.4, 2.4, 5.0), (math.radians(-24), 0, math.radians(40)), (6, 6), 300)
    _world((0.86, 0.82, 0.76), 0.16)
    made = {}
    for row in range(4):
        for col in range(4):
            lay(['almond', 'pecan', 'pistachio'][(row + col) % 3],
                -1.32 + col * 0.88 + (0.44 if row % 2 else 0), 1.32 - row * 0.88, 32, made)
    ortho(3.5)
    return _shot_render('H22-diagonal-grid', PSQ, 150, -0.80)


@shot
def h23_chaos_fill():
    """dirtbag: packs overlapping to every edge, no ground visible."""
    wipe(); flatfloor(PINK)
    sun(4.6, (48, 0, -50), angle=0.7)
    area_light('fill', (2.0, 1.8, 3.8), (math.radians(-28), 0, math.radians(44)), (4.4, 4.4), 240)
    _world((0.8, 0.5, 0.6), 0.14)
    rnd = random.Random(21)
    made = {}
    spots = [(-0.78, 0.60, 0), (0.08, 0.72, 1), (0.84, 0.46, 0), (-0.92, -0.06, 1),
             (0.00, 0.02, 2), (0.90, -0.12, 1), (-0.70, -0.70, 0), (0.18, -0.74, 1),
             (0.92, -0.80, 0), (-0.26, 0.34, 2)]
    for i, (x, y, lift) in enumerate(spots):
        ob = lay(['almond', 'pecan', 'pistachio'][i % 3], x, y, rnd.uniform(0, 360), made, lift)
        ob.rotation_euler = (math.radians(-90 + rnd.uniform(-9, 9)), rnd.uniform(-0.06, 0.06),
                             ob.rotation_euler[2])
    _cam((0.0, -0.40, 3.30), (0.0, -0.08, 0.14), 58)
    return _shot_render('H23-chaos-fill', PSQ, 150, -0.72)


@shot
def h24_ranks_blue():
    """SNUG: ranks of standing packs to every edge, electric blue."""
    wipe(); seamless(BLUE, wall_y=2.6)
    soft(360, 150, 130); _world((0.34, 0.44, 0.9), 0.10)
    made = {}
    for row in range(3):
        for col in range(5):
            nut = ['pecan', 'almond', 'pistachio'][(col + row) % 3]
            ob = clone(made[nut], (0, 0, 0)) if nut in made else P(nut)
            made.setdefault(nut, ob)
            ob.location = (-1.52 + col * 0.76, 0.72 - row * 0.62, 0)
            ob.rotation_euler = (0, 0, math.radians(-3 + (col % 3) * 3))
    _cam((0.0, -4.40, 2.25), (0.0, 0.06, 0.48), 74)
    return _shot_render('H24-ranks-blue', P43, 140, EXPO)


@shot
def h25_ranks_pink():
    """SNUG tight: the same ranks cropped hard on hot pink."""
    wipe(); seamless(PINK, wall_y=2.6)
    soft(320, 140, 120); _world((0.9, 0.5, 0.6), 0.10)
    made = {}
    for row in range(2):
        for col in range(4):
            nut = ['almond', 'pistachio', 'pecan'][(col + row) % 3]
            ob = clone(made[nut], (0, 0, 0)) if nut in made else P(nut)
            made.setdefault(nut, ob)
            ob.location = (-1.14 + col * 0.76, 0.40 - row * 0.60, 0)
            ob.rotation_euler = (0, 0, math.radians(-2 + (col % 2) * 4))
    _cam((0.0, -3.20, 1.30), (0.0, 0.0, 0.56), 82)
    return _shot_render('H25-ranks-pink', P43, 140, EXPO)


# ============================================================ moody (26-28)

@shot
def h26_voltt():
    """VOLTT: near-black ground, single pack, one hard shadow thrown long."""
    wipe(); seamless('#1A1A1C', wall_y=2.6)
    sun(7.0, (68, 0, -52), angle=0.18)
    _keyrig(40, 16, 24, fill_loc=(4.0, -2.4, 1.6), fill_size=(3.0, 3.0))
    _world((0.14, 0.14, 0.16), 0.02)
    P('pistachio', loc=(0.0, 0.0, 0.0), rot=(0, 0, 15))
    _cam((0.30, -3.50, 0.72), (0.0, 0.0, 0.52), 84)
    return _shot_render('H26-voltt', P54, 160, EXPO)


@shot
def h27_tresor():
    """Tresor: dark ground, two packs angled, warm light raking across."""
    wipe(); seamless('#241216', wall_y=2.4)
    sun(5.2, (64, 0, -44), angle=0.3)
    area_light('warm', (-2.4, -2.0, 1.8), (math.radians(68), 0, math.radians(-44)),
               (2.0, 2.6), 260, (1.0, 0.82, 0.62))
    _world((0.2, 0.12, 0.14), 0.02)
    P('pecan', loc=(-0.34, 0.14, 0.0), rot=(0, 0, 12))
    P('almond', loc=(0.42, -0.14, 0.40), rot=(0, 20, -14))
    _cam((0.12, -3.80, 0.92), (0.0, 0.0, 0.52), 78)
    return _shot_render('H27-tresor', P43, 160, EXPO)


@shot
def h28_spot():
    """VOLTT: a pool of light on a dark floor, the pack standing in it."""
    wipe(); seamless('#141416', wall_y=3.0)
    area_light('spot', (0.0, -0.4, 2.6), (0, 0, 0), (0.9, 0.9), 420)
    area_light('rim', (2.0, 2.0, 1.8), (math.radians(-58), 0, math.radians(40)), (1.2, 2.0), 160)
    _world((0.12, 0.12, 0.14), 0.015)
    P('almond', loc=(0.0, 0.0, 0.0), rot=(0, 0, -10))
    _cam((0.26, -3.40, 0.78), (0.0, 0.0, 0.54), 86)
    return _shot_render('H28-spot', P54, 160, EXPO)


# ============================================================ presented (29-30)

@shot
def h29_tilted():
    """M!YAKO: the pack tilted forward as if presented, flat bright ground."""
    wipe(); seamless(BUTTER, wall_y=2.0)
    soft(200, 90, 70); sun(3.0, (60, 0, -36), angle=0.5)
    _world((0.9, 0.82, 0.5), 0.08)
    P('pecan', loc=(0.0, 0.0, 0.16), rot=(-16, 0, 8))
    _cam((0.18, -3.30, 0.90), (0.0, 0.0, 0.52), 82)
    return _shot_render('H29-tilted', P54, 140, EXPO)


@shot
def h30_midplace():
    """CURAME: caught mid-placement, hanging just above the surface with its shadow below."""
    wipe(); seamless(CORAL, wall_y=2.2)
    sun(5.8, (58, 0, -42), angle=0.3); soft(60, 26, 24)
    _world((0.9, 0.6, 0.55), 0.06)
    made = {}
    lay('almond', 0.0, 0.1, 6, made)
    ob = P('pistachio', center=True)
    ob.location = (0.14, -0.12, 0.72)
    ob.rotation_euler = (math.radians(-74), math.radians(10), math.radians(-18))
    ob.scale = (1.0, SQUASH, 1.0)
    _cam((0.60, -3.10, 1.42), (0.0, 0.0, 0.34), 78)
    return _shot_render('H30-midplace', P43, 140, EXPO)


for k in (sys.argv[1:] or [f'h{i}' for i in range(1, 31)]):
    print('=== shot', k, flush=True)
    S[k]()
print('ALL DONE', flush=True)
