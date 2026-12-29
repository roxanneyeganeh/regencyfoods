"""Loose nuts as real geometry, surfaced with the real nut photography.

The last attempt at spilled nuts was flat-coloured and read as coffee beans. These are
modelled to the right proportions at the right scale against a 300mm pouch - an almond is
24mm, so 0.08 of a pack height - and each one samples a small patch of the actual nut photo
that is printed in that pack's window, at a random offset, so no two are identical and the
surface is photographic rather than invented.
"""
import math, random
import bmesh
import bpy

# the same photographs that fill the windows on the packs
PHOTO = {
    'pecan': '/mnt/user-data/uploads/796467be-u5661419176_wide_overhead_view_of_a_continuous_field_of_pecan_11f62bc1-d280-4d9f-b2dc-3f260b57ced3_0.png',
    'almond': '/mnt/user-data/uploads/9dfcdc6e-u5661419176_wide_overhead_view_of_a_continuous_field_of_raw_w_fe2a97d8-87eb-40f3-bd39-c393d5476a8a_0.png',
    'pistachio': '/mnt/user-data/uploads/d67c2660-u5661419176_wide_overhead_view_of_a_continuous_field_of_roast_dcb9c76e-bb4c-449d-a924-3b7406d978f5_0.png',
}

# half-extents in pack heights: a pack is 1.0 and stands about 300mm
SIZE = {
    'almond':    (0.040, 0.0255, 0.0175),   # 24 x 15 x 10 mm
    'pecan':     (0.042, 0.0280, 0.0130),   # a half, flatter, with a groove
    'pistachio': (0.034, 0.0235, 0.0215),   # in the shell, fatter
}


def _taper(bm, ax, amount):
    """Pull one end in, so an almond ends in a point instead of a dome."""
    xs = [v.co.x for v in bm.verts]
    lo, hi = min(xs), max(xs)
    for v in bm.verts:
        t = (v.co.x - lo) / (hi - lo)
        k = 1.0 - amount * (t ** 2)
        v.co.y *= k
        v.co.z *= k


def _groove(bm, depth):
    """The seam down the back of a pecan half."""
    ys = [abs(v.co.y) for v in bm.verts]
    m = max(ys) or 1.0
    for v in bm.verts:
        if v.co.z > 0:
            v.co.z -= depth * math.exp(-((v.co.y / m) ** 2) * 9.0)


def nut_mesh(kind, name):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1.0)
    sx, sy, sz = SIZE[kind]
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    if kind == 'almond':
        _taper(bm, 'x', 0.72)
    elif kind == 'pecan':
        _taper(bm, 'x', 0.30)
        _groove(bm, sz * 0.55)
    else:
        _taper(bm, 'x', 0.22)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob


def nut_material(kind, seed):
    """A small patch of the real photo, at a random offset, wrapped on three axes."""
    rnd = random.Random(seed)
    m = bpy.data.materials.new('nutm-%s-%d' % (kind, seed))
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    co = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (0.030, 0.030, 0.030)
    mp.inputs['Location'].default_value = (rnd.uniform(0, 1), rnd.uniform(0, 1), 0.0)
    mp.inputs['Rotation'].default_value = (0, 0, rnd.uniform(0, math.tau))
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(PHOTO[kind], check_existing=True)
    tex.projection = 'BOX'
    tex.projection_blend = 0.35
    tex.extension = 'REPEAT'
    nt.links.new(co.outputs['Generated'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], tex.inputs['Vector'])
    nt.links.new(tex.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.46 if kind != 'pistachio' else 0.62
    if 'Specular IOR Level' in b.inputs:
        b.inputs['Specular IOR Level'].default_value = 0.35
    if 'Coat Weight' in b.inputs:
        b.inputs['Coat Weight'].default_value = 0.0
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.22
    nt.links.new(tex.outputs['Color'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m


def place(kind, loc, rot, seed, protos):
    """One nut, reusing the mesh but never the material, so each surface differs."""
    if kind not in protos:
        protos[kind] = nut_mesh(kind, 'nut-%s' % kind)
        protos[kind].hide_render = True
    src = protos[kind]
    ob = bpy.data.objects.new('n%s%d' % (kind[0], seed), src.data)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    ob.data = src.data.copy()
    ob.data.materials.clear()
    ob.data.materials.append(nut_material(kind, seed))
    return ob


def rest_height(kind):
    """How high the centre sits when the nut lies on its flattest face."""
    return SIZE[kind][2] * 0.92
