"""Art-direction stills for the C11 packs.

Five background treatments, not one: the packs are dark brown, wine and navy, so what the
set does to them matters more than any single colour. Each direction is rendered on the
composition that shows it off, using the rig helpers already in scene.py. Sweep energies are
set per backdrop, because a near-white set wants several times the light a graphite one does
and a saturated one clips long before cream would.
"""
import os, sys, math

HERE = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(HERE, 'scene.py')).read()
_src = _src[:_src.rindex('SCENES[SCENE]()')]          # load the kit, run nothing
exec(compile(_src, os.path.join(HERE, 'scene.py'), 'exec'), globals())

PREVIEW = not globals().get('FINAL', False)
RES_BIG = (1500, 1875)
RES_WIDE = (2400, 1350)
RES_SQ = (1700, 1700)
RES_WIDE43 = (2000, 1500)


def hexlin(h):
    return srgb_lin(tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)))


# backdrop, sweep energies, world tint, world strength, exposure
DIRS = {
    'bone':     dict(bg='#EDE7DD', sweep=(62, 26), world=((0.88, 0.86, 0.82), 0.08), expo=-0.42),
    'graphite': dict(bg='#2B2B2E', sweep=(30, 12), world=((0.32, 0.32, 0.34), 0.06), expo=-0.26),
    'stone':    dict(bg='#B3AC9E', sweep=(50, 21), world=((0.72, 0.70, 0.66), 0.08), expo=-0.40),
    'ink':      dict(bg='#101012', sweep=(13, 5), world=((0.16, 0.16, 0.18), 0.04), expo=-0.18),
}
# tonal: a lighter shade of each pack's OWN ground, so the pack reads as one block of colour
# and only the typography and the window separate it from the set.
TONAL = {'almond': '#6E4228', 'pecan': '#7A2E3B', 'pistachio': '#2C4473'}


def cyc(colour):
    """scene.py's sweep starts its floor at y=-2.2; a camera pulled back further than that
    sees past the front edge into the void, which renders as a black band along the bottom.
    Same material, same plane, just carried forward to meet the lens."""
    ob = cyclorama(colour)
    me = bpy.data.meshes.new('cycfront')
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(v) for v in
                  [(-9, -16, 0), (9, -16, 0), (9, -2.2, 0), (-9, -2.2, 0)]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    fr = bpy.data.objects.new('cycfront', me)
    bpy.context.collection.objects.link(fr)
    me.materials.append(ob.data.materials[0])
    return ob


def _set(d, fill_loc=(3.4, -1.6, 1.6), fill_size=(1.8, 2.4), key=285, fill=60, top=55):
    cyc(hexlin(d['bg']))
    _keyrig(key, fill, top, fill_loc=fill_loc, fill_size=fill_size)
    _sweep_lights(*d['sweep'])
    _world(*d['world'])


# ------------------------------------------------------------------ the stills

def a1_trio_bone():
    """The line-up on bone. The reference frame: if a direction cannot carry this, it fails."""
    wipe(); d = DIRS['bone']; _set(d)
    for nut, x, ang in [('almond', -0.88, 20), ('pecan', 0.0, -8), ('pistachio', 0.88, -22)]:
        ob = make_pack(nut); ob.location = (x, 0.10 if nut != 'pecan' else -0.14, 0)
        ob.rotation_euler = (0, 0, math.radians(ang))
    # 72mm at 5.8m covers 2.90 wide against a 2.44 line-up, so there is a hand's width of air
    # each side; any longer and the outer packs touch the frame, any wider and the sweep's
    # bottom edge climbs into shot.
    _cam((0.0, -5.80, 0.88), (0.0, 0.0, 0.54), 72)
    return _shot_render('A1-trio-bone', RES_WIDE43, 120, d['expo'])


def a2_pecan_graphite():
    """Single pack, low three-quarter, graphite. Dark on dark: the tint type does the work."""
    wipe(); d = DIRS['graphite']
    _set(d, fill_loc=(4.6, -2.8, 1.3), fill_size=(4.2, 4.2), key=310, fill=34, top=62)
    ob = make_pack('pecan'); ob.rotation_euler = (0, 0, math.radians(30))
    _cam((1.30, -3.85, 0.33), (0.0, 0.0, 0.52), 100)
    return _shot_render('A2-pecan-graphite', RES_BIG, 130, d['expo'])


def a3_flatlay_stone():
    """Overhead, orthographic, warm stone. Flat lays sell the wall typography flat-on."""
    wipe()
    _flat_floor(hexlin('#B3AC9E'))
    area_light('key', (-1.9, -2.2, 4.6), (math.radians(26), 0, math.radians(-38)), (5.0, 5.0), 640)
    area_light('fill', (2.4, 1.8, 3.4), (math.radians(-30), 0, math.radians(46)), (4.0, 4.0), 215,
               (0.95, 0.97, 1.0))
    _world((0.70, 0.68, 0.64), 0.20)
    lie = PACK_W * PACK_D * 0.52
    for nut, x, ang in [('almond', -0.86, -6), ('pecan', 0.0, 3), ('pistachio', 0.86, -2)]:
        ob = make_pack(nut, center=True)
        ob.location = (x, 0.0, lie * 0.5)
        ob.rotation_euler = (math.radians(-90), 0, math.radians(ang))
        ob.scale = (1.0, 0.52, 1.0)
    cam = bpy.data.cameras.new('cam'); cam.type = 'ORTHO'; cam.ortho_scale = 3.25
    cob = bpy.data.objects.new('cam', cam); cob.location = (0.0, 0.0, 7.0)
    bpy.context.collection.objects.link(cob); bpy.context.scene.camera = cob
    return _shot_render('A3-flatlay-stone', RES_WIDE, 130, -0.86)


def a4_macro_tonal():
    """Window macro on the pack's own ground, a shade lighter. Nothing but the nut and the tint."""
    wipe()
    cyc(hexlin(TONAL['almond']))
    _keyrig(285, 66, 55)
    _sweep_lights(36, 15)
    _world((0.42, 0.33, 0.26), 0.07)
    ob = make_pack('almond'); ob.rotation_euler = (0, 0, math.radians(17))
    _cam((0.78, -2.55, 0.465), (0.0, -0.10, 0.275), 135, fstop=4.0)
    return _shot_render('A4-macro-tonal', RES_SQ, 150, -0.42)


def a5_pistachio_ink():
    """Near-black, rim-lit. The pack is a silhouette the typography cuts out of."""
    wipe(); d = DIRS['ink']
    _set(d, fill_loc=(4.4, -2.4, 1.5), fill_size=(3.6, 3.6), key=250, fill=22, top=40)
    area_light('rim', (1.9, 2.4, 2.0), (math.radians(-58), 0, math.radians(26)), (1.4, 2.6), 260)
    ob = make_pack('pistachio'); ob.rotation_euler = (0, 0, math.radians(-24))
    _cam((-0.95, -4.0, 0.74), (0.0, 0.0, 0.52), 110)
    return _shot_render('A5-pistachio-ink', RES_BIG, 140, d['expo'])


def a6_pair_bone():
    """Two packs overlapping, cropped tight. How it looks on a shelf edge, not on a plinth."""
    wipe(); d = DIRS['bone']; _set(d, key=295, fill=66)
    for nut, x, y, ang in [('pecan', -0.30, 0.22, 26), ('almond', 0.36, -0.14, -14)]:
        ob = make_pack(nut); ob.location = (x, y, 0)
        ob.rotation_euler = (0, 0, math.radians(ang))
    _cam((0.10, -3.55, 0.72), (0.02, 0.0, 0.56), 105)
    return _shot_render('A6-pair-bone', RES_BIG, 130, d['expo'])


def a7_row_stone():
    """Straight row, square on, warm stone. A banner crop for the site."""
    wipe(); d = DIRS['stone']; _set(d)
    for nut, x in [('almond', -0.95), ('pecan', 0.0), ('pistachio', 0.95)]:
        ob = make_pack(nut); ob.location = (x, 0.0, 0.0)
        ob.rotation_euler = (0, 0, math.radians(24))
    _cam((0.0, -6.20, 0.80), (0.0, 0.0, 0.52), 70)
    return _shot_render('A7-row-stone', RES_WIDE, 130, d['expo'])


def a8_almond_tonal():
    """Full pack on its own ground. The monochrome test: does the wall still read?"""
    wipe()
    cyc(hexlin(TONAL['pistachio']))
    _keyrig(295, 40, 58, fill_loc=(4.4, -2.6, 1.4), fill_size=(3.8, 3.8))
    _sweep_lights(38, 16)
    _world((0.22, 0.30, 0.44), 0.07)
    ob = make_pack('pistachio'); ob.rotation_euler = (0, 0, math.radians(18))
    _cam((0.72, -4.30, 0.78), (0.0, 0.0, 0.54), 95)
    return _shot_render('A8-pistachio-tonal', RES_BIG, 130, -0.34)


ART = {'a1': a1_trio_bone, 'a2': a2_pecan_graphite, 'a3': a3_flatlay_stone,
       'a4': a4_macro_tonal, 'a5': a5_pistachio_ink, 'a6': a6_pair_bone,
       'a7': a7_row_stone, 'a8': a8_almond_tonal}

want = sys.argv[1:] or list(ART)
for k in want:
    print('=== shot', k, flush=True)
    ART[k]()
print('ALL DONE', flush=True)
