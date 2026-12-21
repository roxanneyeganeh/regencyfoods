"""Fourth pass: staged. Plinths, props, gels, gobos.

The last three sets put the pack on a floor and lit it well. This one builds a set around it:
stone and glass plinths, oversized sculptural props, coloured gels from two sides, light cut
into stripes by slats, an emissive halo behind. The film stays matte and the fields stay flat
- those two carry over - but everything else here is staging.
"""
import os, sys, math, random

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'scene.py')).read()
_src = _src[:_src.rindex('SCENES[SCENE]()')]
exec(compile(_src, os.path.join(HERE, 'scene.py'), 'exec'), globals())

PREVIEW = not globals().get('FINAL', False)
P43, P54, PSQ = (2000, 1500), (1500, 1875), (1700, 1700)

GROUND = {'almond': '#4A2A14', 'pecan': '#5A1F2A', 'pistachio': '#1E2F55'}
TINT = {'almond': '#F4C7A1', 'pecan': '#E9A8A0', 'pistachio': '#BFD3E8'}
TONAL = {'almond': '#6E4228', 'pecan': '#7A2E3B', 'pistachio': '#2C4473'}
BONE, INK, CLAY, STONE = '#EDE7DD', '#0C0C0E', '#C9A58A', '#B3AC9E'
EXPO = -0.36


def hx(h):
    return srgb_lin(tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)))


# ------------------------------------------------------------------ materials

def mat(name, colour, rough=0.9, spec=0.16, metallic=0.0, noise=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*hx(colour), 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metallic
    if 'Specular IOR Level' in b.inputs:
        b.inputs['Specular IOR Level'].default_value = spec
    if noise:
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 90.0
        n.inputs['Detail'].default_value = 8.0
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = noise
        nt.links.new(n.outputs['Fac'], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def emit(name, colour, strength=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = (*hx(colour), 1)
    e.inputs['Strength'].default_value = strength if strength is not None else 2.0 ** (-EXPO)
    nt.links.new(e.outputs['Emission'], o.inputs['Surface'])
    return m


def glassmat(name, colour='#DDE6EC', rough=0.04):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*hx(colour), 1)
    b.inputs['Roughness'].default_value = rough
    if 'Transmission Weight' in b.inputs:
        b.inputs['Transmission Weight'].default_value = 1.0
    elif 'Transmission' in b.inputs:
        b.inputs['Transmission'].default_value = 1.0
    b.inputs['IOR'].default_value = 1.46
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
        if r.is_linked:
            mr = r.links[0].from_node
            if mr.type == 'MAP_RANGE':
                mr.inputs['To Min'].default_value = rough
                mr.inputs['To Max'].default_value = 0.09
        else:
            r.default_value = rough
    return ob


def pack(nut, loc=(0, 0, 0), rot_z=0.0, rot=None, scale=None, center=False):
    ob = matte(make_pack(nut, center=center))
    ob.location = loc
    ob.rotation_euler = rot if rot is not None else (0, 0, math.radians(rot_z))
    if scale:
        ob.scale = scale
    return ob


# ------------------------------------------------------------------- geometry

def _obj(name, bm, material):
    me = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(material)
    return ob


def box(name, size, loc, material, rot_z=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    ob = _obj(name, bm, material)
    ob.location = loc
    ob.rotation_euler = (0, 0, math.radians(rot_z))
    return ob


def cylinder(name, r, h, loc, material, seg=64):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg,
                          radius1=r, radius2=r, depth=h)
    ob = _obj(name, bm, material)
    ob.location = loc
    return ob


def sphere(name, r, loc, material, seg=48):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    ob = _obj(name, bm, material)
    ob.location = loc
    bpy.context.view_layer.objects.active = ob
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def torus(name, R, r, loc, material, rot=(math.pi / 2, 0, 0), seg=96, ring=24):
    bm = bmesh.new()
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for j in range(ring):
            b = 2 * math.pi * j / ring
            bm.verts.new(((R + r * math.cos(b)) * math.cos(a),
                          (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
    bm.verts.ensure_lookup_table()
    for i in range(seg):
        for j in range(ring):
            v = [bm.verts[i * ring + j], bm.verts[i * ring + (j + 1) % ring],
                 bm.verts[((i + 1) % seg) * ring + (j + 1) % ring],
                 bm.verts[((i + 1) % seg) * ring + j]]
            bm.faces.new(v)
    ob = _obj(name, bm, material)
    ob.location = loc
    ob.rotation_euler = rot
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def plane(name, verts, material):
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(v) for v in verts])
    return _obj(name, bm, material)


def field(wall, floor=None, wall_y=2.0, high=9.0, span=16.0, floor_lit=True,
          floor_rough=0.9):
    plane('wall', [(-span, wall_y, 0), (span, wall_y, 0),
                   (span, wall_y, high), (-span, wall_y, high)], emit('wall', wall))
    fc = floor or wall
    fm = mat('floor', fc, floor_rough) if floor_lit else emit('floor', fc)
    plane('floor', [(-span, -20, 0), (span, -20, 0), (span, wall_y, 0), (-span, wall_y, 0)], fm)


def sun(energy, rot, angle=0.4):
    li = bpy.data.lights.new('sun', 'SUN'); li.energy = energy
    li.angle = math.radians(angle)
    ob = bpy.data.objects.new('sun', li)
    ob.rotation_euler = tuple(math.radians(a) for a in rot)
    bpy.context.collection.objects.link(ob)
    return ob


def slats(n=14, gap=0.34, width=0.19, y=-1.9, z0=-1.0, span=9.0):
    """A blind between the sun and the set: the light arrives as stripes."""
    m = mat('slat', '#0A0A0A', 0.9)
    for i in range(n):
        ob = box(f'slat{i}', (span, 0.04, width), (0, y, z0 + i * gap), m, rot_z=0)
        ob.visible_camera = False          # casts shadow, never appears in frame
        ob.visible_diffuse = False
        ob.visible_glossy = False


# ------------------------------------------------------------------ the shots

def f1_gels():
    """Stone drum plinth, magenta from the left, cyan from the right, nothing else lit."""
    wipe(); field(INK, '#141416', wall_y=3.0, floor_rough=0.55)
    cylinder('plinth', 0.62, 0.46, (0, 0, 0.23), mat('stone', '#8E8578', 0.86, noise=0.03))
    pack('pecan', loc=(0, 0, 0.46), rot_z=14)
    area_light('mag', (-2.3, -1.9, 1.5), (math.radians(74), 0, math.radians(-52)),
               (1.6, 2.4), 420, (1.0, 0.24, 0.52))
    area_light('cyan', (2.5, -1.2, 1.9), (math.radians(68), 0, math.radians(56)),
               (1.6, 2.4), 380, (0.20, 0.82, 1.0))
    area_light('top', (0, 0.6, 3.0), (0, 0, 0), (1.2, 1.2), 90, (1, 1, 1))
    _world((0.1, 0.1, 0.12), 0.02)
    _cam((0.40, -4.20, 1.05), (0.0, 0.0, 0.60), 80)
    return _shot_render('F1-gels-plinth', P54, 170, EXPO)


def f2_slats():
    """Hard sun through a blind. The stripes run across the pack, the plinth and the wall."""
    wipe(); field(CLAY, CLAY, wall_y=2.1, high=7.0)
    box('plinth', (1.5, 1.1, 0.34), (0, 0.2, 0.17), mat('plinth', '#A8785C', 0.88, noise=0.02))
    pack('almond', loc=(0, 0.1, 0.34), rot_z=11)
    sun(13.0, (66, 0, -30), angle=0.15)
    slats(n=22, gap=0.30, width=0.15, y=-1.45, z0=-0.55, span=9.0)
    _keyrig(8, 5, 4, fill_loc=(4.0, -2.4, 1.6), fill_size=(4.0, 4.0))
    _world((0.8, 0.74, 0.68), 0.03)
    _cam((0.34, -4.10, 1.00), (0.0, 0.05, 0.62), 70)
    return _shot_render('F2-slat-light', P43, 170, EXPO)


def f3_halo():
    """An emissive ring behind the pack, in a black room. The pack eclipses it."""
    wipe(); field(INK, '#0A0A0C', wall_y=4.0, floor_rough=0.4)
    torus('halo', 0.92, 0.055, (0, 1.5, 0.98), emit('halo', TINT['pistachio'], 26.0))
    cylinder('plinth', 0.5, 0.30, (0, 0, 0.15), mat('plinth', '#1A1A1E', 0.7))
    pack('pistachio', loc=(0, 0, 0.30), rot_z=-8)
    area_light('key', (-1.7, -2.1, 1.7), (math.radians(68), 0, math.radians(-40)),
               (1.4, 2.0), 150)
    _world((0.08, 0.08, 0.10), 0.015)
    _cam((0.0, -3.80, 1.00), (0.0, 0.0, 0.80), 84)
    return _shot_render('F3-halo', PSQ, 180, EXPO)


def f4_steps():
    """Three concrete blocks at three heights, three packs, one low raking light."""
    wipe(); field(TINT['almond'], STONE, wall_y=2.6, high=8.0)
    cm = mat('conc', '#9A9388', 0.9, noise=0.025)
    for i, (h, x) in enumerate([(0.26, -1.05), (0.60, 0.0), (0.42, 1.05)]):
        box(f'blk{i}', (0.86, 0.86, h), (x, 0.1, h / 2), cm)
    for nut, x, h in (('almond', -1.05, 0.26), ('pecan', 0.0, 0.60), ('pistachio', 1.05, 0.42)):
        pack(nut, loc=(x, 0.1, h), rot_z=0)
    sun(6.0, (70, 0, -42), angle=0.3)
    _keyrig(40, 22, 20, fill_loc=(4.2, -2.6, 1.8), fill_size=(4.2, 4.2))
    _world((0.8, 0.76, 0.72), 0.05)
    _cam((0.0, -4.60, 1.32), (0.0, 0.1, 0.86), 76)
    return _shot_render('F4-stepped-plinths', P43, 170, EXPO)


def f5_glass():
    """A thick glass slab, lit from under, with the pack standing on it."""
    wipe(); field(TONAL['pecan'], '#2A1820', wall_y=2.6, floor_rough=0.5)
    box('glass', (1.5, 1.1, 0.30), (0, 0.1, 0.15), glassmat('glass'))
    plane('under', [(-0.72, -0.44, 0.004), (0.72, -0.44, 0.004),
                    (0.72, 0.64, 0.004), (-0.72, 0.64, 0.004)],
          emit('under', TINT['pecan'], 11.0))
    pack('pecan', loc=(0, 0.1, 0.30), rot_z=13)
    area_light('key', (-2.0, -2.2, 2.0), (math.radians(66), 0, math.radians(-42)),
               (2.0, 2.6), 260)
    area_light('rim', (2.2, 1.6, 1.8), (math.radians(-60), 0, math.radians(40)), (1.2, 2.2), 200)
    _world((0.3, 0.2, 0.24), 0.03)
    _cam((0.34, -4.20, 0.96), (0.0, 0.05, 0.42), 66)
    return _shot_render('F5-glass-plinth', P54, 180, EXPO)


def f6_steel():
    """A polished steel disc on a dark field, lit cool from behind and warm from the front.
    The pack stands on its own reflection."""
    wipe(); field('#14161A', '#0E1013', wall_y=3.2, floor_rough=0.5)
    cylinder('disc', 0.78, 0.085, (0, 0.05, 0.042),
             mat('steel', '#C6CBD2', 0.11, spec=0.9, metallic=1.0))
    pack('pistachio', loc=(0, 0.05, 0.085), rot_z=-14)
    area_light('cool', (1.9, 2.2, 1.9), (math.radians(-58), 0, math.radians(38)),
               (1.6, 2.6), 420, (0.52, 0.76, 1.0))
    area_light('warm', (-2.3, -2.0, 1.6), (math.radians(70), 0, math.radians(-46)),
               (1.6, 2.2), 230, (1.0, 0.84, 0.66))
    _world((0.1, 0.11, 0.13), 0.02)
    _cam((0.30, -3.90, 0.64), (0.0, 0.0, 0.52), 76)
    return _shot_render('F6-steel-disc', P54, 180, EXPO)


def f7_spheres():
    """Oversized matte spheres as props, colour-matched. A still life, not a product shot."""
    wipe(); field(TINT['almond'], CLAY, wall_y=2.4, high=8.0)
    pack('almond', loc=(-0.12, 0.0, 0), rot_z=15)
    sphere('s1', 0.34, (0.78, -0.30, 0.34), mat('s1', GROUND['almond'], 0.85))
    sphere('s2', 0.19, (-0.88, -0.46, 0.19), mat('s2', TINT['pecan'], 0.85))
    sphere('s3', 0.52, (1.22, 0.70, 0.52), mat('s3', TONAL['almond'], 0.88))
    cylinder('rod', 0.045, 1.5, (-1.18, 0.55, 0.75), mat('rod', GROUND['pistachio'], 0.7))
    sun(4.2, (64, 0, -38), angle=0.5)
    _keyrig(55, 30, 28, fill_loc=(4.0, -2.6, 1.8), fill_size=(4.0, 4.0))
    _world((0.82, 0.76, 0.70), 0.06)
    _cam((0.20, -3.70, 0.88), (0.0, 0.0, 0.52), 80)
    return _shot_render('F7-sphere-still-life', P43, 170, EXPO)


def f8_drape():
    """A single curved sheet falling behind and under the pack, lit hard from the side."""
    wipe()
    bm = bmesh.new()
    nx, ny = 2, 60
    grid = []
    for j in range(ny + 1):
        t = j / ny
        y = -2.6 + t * 5.0
        z = 0.0 if y < 0.2 else (1.0 - math.cos(min((y - 0.2) / 2.2, 1.0) * math.pi / 2)) * 3.2
        row = [bm.verts.new((-7.0 + i * 7.0, y, z)) for i in range(nx + 1)]
        grid.append(row)
    for j in range(ny):
        for i in range(nx):
            bm.faces.new([grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]])
    sweep = _obj('drape', bm, mat('drape', BONE, 0.95))
    for p in sweep.data.polygons:
        p.use_smooth = True
    pack('pecan', loc=(0, -0.18, 0), rot_z=18)
    area_light('key', (-2.5, -2.2, 1.5), (math.radians(76), 0, math.radians(-48)),
               (1.0, 2.2), 330)
    area_light('fill', (3.0, -1.6, 1.4), (math.radians(72), 0, math.radians(50)),
               (2.4, 2.4), 70)
    _world((0.8, 0.78, 0.74), 0.04)
    _cam((0.34, -3.10, 0.60), (0.0, -0.10, 0.48), 94)
    return _shot_render('F8-drape', P54, 170, EXPO)


def f9_neon():
    """A vertical strip of colour behind the pack, bleeding onto its shoulder."""
    wipe(); field(INK, '#0B0B0D', wall_y=2.4, floor_rough=0.35)
    plane('strip', [(-0.075, 2.30, 0.0), (0.075, 2.30, 0.0), (0.075, 2.30, 3.0), (-0.075, 2.30, 3.0)],
          emit('strip', TINT['pecan'], 60.0))
    box('plinth', (1.3, 1.0, 0.22), (0, 0.1, 0.11), mat('plinth', '#141418', 0.6))
    pack('pecan', loc=(0.30, 0.1, 0.22), rot_z=22)
    area_light('key', (-2.1, -2.0, 1.5), (math.radians(70), 0, math.radians(-44)),
               (1.2, 2.0), 170)
    _world((0.08, 0.08, 0.1), 0.015)
    _cam((0.0, -3.95, 0.92), (0.10, 0.0, 0.58), 66)
    return _shot_render('F9-neon-strip', P54, 180, EXPO)


def f10_monolith():
    """The pack on a tall narrow column, shot from below, with the field behind it split."""
    wipe()
    span, wy = 16.0, 3.2
    plane('wA', [(-span, wy, 0), (span, wy, 0), (span, wy, 2.3), (-span, wy, 2.3)],
          emit('wA', TONAL['pistachio']))
    plane('wB', [(-span, wy, 2.3), (span, wy, 2.3), (span, wy, 10.0), (-span, wy, 10.0)],
          emit('wB', '#6E88AC'))
    plane('floor', [(-span, -20, 0), (span, -20, 0), (span, wy, 0), (-span, wy, 0)],
          mat('floor', TONAL['pistachio'], 0.9))
    box('col', (0.56, 0.56, 1.5), (0, 0.2, 0.75), mat('col', '#9A9388', 0.9, noise=0.025))
    pack('pistachio', loc=(0, 0.2, 1.5), rot_z=-12)
    area_light('key', (-2.6, -2.6, 3.2), (math.radians(60), 0, math.radians(-40)),
               (3.0, 3.4), 150)
    area_light('rim', (2.4, 1.8, 2.8), (math.radians(-58), 0, math.radians(42)), (1.4, 2.4), 80)
    _world((0.4, 0.46, 0.56), 0.04)
    _cam((0.46, -4.00, 1.12), (0.0, 0.1, 1.48), 68)
    return _shot_render('F10-column', P54, 170, EXPO)


ART = {'f1': f1_gels, 'f2': f2_slats, 'f3': f3_halo, 'f4': f4_steps, 'f5': f5_glass,
       'f6': f6_steel, 'f7': f7_spheres, 'f8': f8_drape, 'f9': f9_neon, 'f10': f10_monolith}

for k in (sys.argv[1:] or list(ART)):
    print('=== shot', k, flush=True)
    ART[k]()
print('ALL DONE', flush=True)
