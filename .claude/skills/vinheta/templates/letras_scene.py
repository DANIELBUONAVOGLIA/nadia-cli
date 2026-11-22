import bpy, json, math, sys, os
import numpy as np
from mathutils import Vector
import bmesh

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 2201, 1238
S = 0.01
CX, CY = 1047, 575
FPS = 24
FEND = 324

def px(x, y):
    return ((x - CX) * S, -(y - CY) * S)

data = json.load(open(os.path.join(BASE, 'work/shapes.json')))
LOGO = os.path.join(BASE, 'dnai-global-logo-OFICIAL.png')

# ---------------- reset
bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
scn.frame_start, scn.frame_end = 1, FEND
scn.render.fps = FPS

# ---------------- helpers
def curve_obj(name, contour_sets, depth, bevel=0.0, front_z=0.25):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '2D'
    cu.fill_mode = 'BOTH'
    cu.extrude = depth / 2
    cu.bevel_depth = bevel
    cu.bevel_resolution = 3
    cu.resolution_u = 1
    for contours in contour_sets:
        for c in contours:
            pts = c['pts']
            sp = cu.splines.new('POLY')
            sp.points.add(len(pts) - 1)
            for i, (x, y) in enumerate(pts):
                X, Y = px(x, y)
                sp.points[i].co = (X, Y, 0, 1)
            sp.use_cyclic_u = True
    ob = bpy.data.objects.new(name, cu)
    scn.collection.objects.link(ob)
    ob.location.z = front_z - depth / 2 - bevel
    # convert to mesh
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.convert(target='MESH')
    ob = bpy.context.view_layer.objects.active
    ob.select_set(False)
    for p in ob.data.polygons:
        p.use_smooth = False
    ob.data.shade_smooth_by_angle(angle=math.radians(35)) if hasattr(ob.data, 'shade_smooth_by_angle') else None
    return ob

def logo_uv_mapping(nt, out_socket_target):
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1 / (W * S), 1 / (H * S), 1)
    mp.inputs['Location'].default_value = (CX / W, 1 - CY / H, 0)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    return mp

# ---------------- materials
def mat_gold(name, rough=0.2, bump_strength=0.35, bump_anim=None, emission=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = (1.0, 0.62, 0.22, 1)
    bsdf.inputs['Metallic'].default_value = 1.0
    bsdf.inputs['Roughness'].default_value = rough
    try:
        bsdf.inputs['Specular Tint'].default_value = (1.0, 0.8, 0.5, 1)
    except Exception:
        pass
    # filigree pattern from logo image -> bump + roughness variation
    mp = logo_uv_mapping(nt, None)
    img = nt.nodes.new('ShaderNodeTexImage')
    img.image = bpy.data.images.load(LOGO, check_existing=True)
    img.interpolation = 'Cubic'
    img.extension = 'CLIP'
    nt.links.new(mp.outputs['Vector'], img.inputs['Vector'])
    bw = nt.nodes.new('ShaderNodeRGBToBW')
    nt.links.new(img.outputs['Color'], bw.inputs['Color'])
    # high-pass-ish: use contrast
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[1].position = 0.85
    nt.links.new(bw.outputs['Val'], ramp.inputs['Fac'])
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = bump_strength
    bump.inputs['Distance'].default_value = 0.02
    nt.links.new(ramp.outputs['Color'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    # tint color by pattern a bit (darker grooves)
    mix = nt.nodes.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.inputs['A'].default_value = (0.80, 0.48, 0.12, 1)
    mix.inputs['B'].default_value = (1.0, 0.76, 0.32, 1)
    nt.links.new(ramp.outputs['Color'], mix.inputs['Factor'])
    nt.links.new(mix.outputs['Result'], bsdf.inputs['Base Color'])
    if emission:
        bsdf.inputs['Emission Color'].default_value = (1.0, 0.55, 0.15, 1)
        bsdf.inputs['Emission Strength'].default_value = emission
    if bump_anim:
        for f, v in bump_anim:
            bump.inputs['Strength'].default_value = v
            bump.inputs['Strength'].keyframe_insert('default_value', frame=f)
        for f, v in bump_anim:
            pass
    m['bump_node'] = bump.name
    return m

def mat_black():
    m = bpy.data.materials.new('BlackGloss')
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.006, 0.006, 0.007, 1)
    b.inputs['Metallic'].default_value = 0.0
    b.inputs['Roughness'].default_value = 0.38
    b.inputs['Specular IOR Level'].default_value = 0.22
    b.inputs['Coat Weight'].default_value = 0.35
    b.inputs['Coat Roughness'].default_value = 0.08
    return m

GOLD_RIM = mat_gold('GoldRim', rough=0.14, bump_strength=0.0)
GOLD_SIDE = mat_gold('GoldSide', rough=0.25, bump_strength=0.0)
GOLD_LIQ = mat_gold('GoldLiquid', rough=0.06, bump_anim=[(1, 0.0), (236, 0.0), (276, 1.0)], emission=0.0)
BLACK = mat_black()

# ---------------- AI letters
for i, e in enumerate(data['gold']):
    nm = 'AI_%d' % i
    rim = curve_obj(nm + '_rim', [e['outer'], e['inner']], depth=0.18, bevel=0.012, front_z=0.25)
    rim.data.materials.append(GOLD_RIM)
    base = curve_obj(nm + '_base', [e['outer']], depth=0.7, bevel=0.012, front_z=-0.04)
    base.data.materials.append(GOLD_SIDE)

    # liquid grid

    img = bpy.data.images.load(os.path.join(BASE, e['liqmask']), check_existing=True)
    w, h = img.size
    arr = np.array(img.pixels[:]).reshape(h, w, img.channels)[::-1, :, 0] > 0.5  # row 0 = top
    x0, y0, bw, bh = e['bbox'][:4]
    step = 2
    xs = np.arange(x0 - 4, x0 + bw + 4, step)
    ys = np.arange(y0 - 4, y0 + bh + 4, step)
    inside = arr[np.clip(ys, 0, h - 1)][:, np.clip(xs, 0, w - 1)]
    bm = bmesh.new()
    vid = {}
    def V(ix, iy):
        k = (ix, iy)
        if k not in vid:
            X, Y = px(xs[ix], ys[iy])
            vid[k] = bm.verts.new((X, Y, 0))
        return vid[k]
    for iy in range(len(ys) - 1):
        for ix in range(len(xs) - 1):
            if inside[iy, ix] or inside[iy + 1, ix] or inside[iy, ix + 1] or inside[iy + 1, ix + 1]:
                bm.faces.new((V(ix, iy), V(ix, iy + 1), V(ix + 1, iy + 1), V(ix + 1, iy)))
    me = bpy.data.meshes.new(nm + '_liq')
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    liq = bpy.data.objects.new(nm + '_liquid', me)
    scn.collection.objects.link(liq)
    liq.location.z = 0.13
    liq.data.materials.append(GOLD_LIQ)

# wave drivers
def wave_empty(name, start, end):
    em = bpy.data.objects.new(name, None)
    scn.collection.objects.link(em)
    em.location = start
    em.keyframe_insert('location', frame=1)
    em.location = end
    em.keyframe_insert('location', frame=FEND)
    for fc in em.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            k.interpolation = 'LINEAR'
    return em

E1 = wave_empty('wave1', (0, 0, 0), (-1.6, -5.0, 0.8))
E2 = wave_empty('wave2', (0, 0, 0), (2.5, -1.0, -0.6))
T1 = bpy.data.textures.new('w1', 'CLOUDS'); T1.noise_scale = 0.55; T1.noise_depth = 1; T1.noise_basis = 'ORIGINAL_PERLIN'
T2 = bpy.data.textures.new('w2', 'CLOUDS'); T2.noise_scale = 0.18; T2.noise_depth = 1; T2.noise_basis = 'ORIGINAL_PERLIN'
for ob in [o for o in scn.objects if o.name.endswith('_liquid')]:
    for T, E, st in [(T1, E1, 0.05), (T2, E2, 0.01)]:
        md = ob.modifiers.new('disp', 'DISPLACE')
        md.texture = T
        md.texture_coords = 'OBJECT'
        md.texture_coords_object = E
        md.direction = 'Z'
        md.mid_level = 0.5
        for f, v in [(1, st), (150, st), (200, st * 0.5), (262, st * 0.12)]:
            md.strength = v
            md.keyframe_insert('strength', frame=f)
    sd = ob.modifiers.new('sub', 'SUBSURF')
    sd.levels = 0
    sd.render_levels = 1

# ---------------- Dn
dn_objs = []
for i, e in enumerate(data['black']):
    ob = curve_obj('Dn_%d' % i, [e['outer']], depth=0.6, bevel=0.015, front_z=0.25)
    ob.data.materials.append(BLACK)
    dn_objs.append(ob)

# ---------------- small text
txt_objs = []
for i, e in enumerate(data['text']):
    ob = curve_obj('Txt_%d' % i, [e['outer']], depth=0.08, bevel=0.006, front_z=0.25)
    ob.data.materials.append(GOLD_RIM if e['gold'] else BLACK)
    txt_objs.append(ob)

# thin gold line under the A (from logo) + sparkle position
ln = bpy.data.curves.new('line', 'CURVE'); ln.dimensions = '3D'; ln.bevel_depth = 0.012
sp = ln.splines.new('POLY'); sp.points.add(1)
a = px(905, 805); b = px(1500, 805)
sp.points[0].co = (a[0], a[1], 0.23, 1); sp.points[1].co = (b[0], b[1], 0.23, 1)
lob = bpy.data.objects.new('GoldLine', ln); scn.collection.objects.link(lob)
lob.data.materials.append(GOLD_RIM)
lob.data.bevel_factor_mapping_end = 'SPLINE'

# ---------------- parent intro animations
def fly_in(objs, name, offset, rot, f0, f1):
    em = bpy.data.objects.new(name, None)
    scn.collection.objects.link(em)
    for o in objs:
        o.parent = em
    em.location = offset
    em.rotation_euler = rot
    em.keyframe_insert('location', frame=f0)
    em.keyframe_insert('rotation_euler', frame=f0)
    em.location = (0, 0, 0)
    em.rotation_euler = (0, 0, 0)
    em.keyframe_insert('location', frame=f1)
    em.keyframe_insert('rotation_euler', frame=f1)
    for fc in em.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            k.interpolation = 'BEZIER'
            k.easing = 'AUTO'
    # strong ease-out
    for fc in em.animation_data.action.fcurves:
        k0, k1 = fc.keyframe_points[0], fc.keyframe_points[1]
        k0.handle_right_type = 'FREE'; k1.handle_left_type = 'FREE'
        k0.handle_right = (k0.co.x + (f1 - f0) * 0.15, k0.co.y + (k1.co.y - k0.co.y) * 0.45)
        k1.handle_left = (k1.co.x - (f1 - f0) * 0.55, k1.co.y)
    return em

fly_in(dn_objs, 'DnRig', (-3.0, 7.0, 6.0), (math.radians(-35), 0, math.radians(8)), 186, 236)
fly_in(txt_objs, 'TxtRig', (0.0, -6.0, 5.0), (math.radians(40), 0, 0), 190, 240)

# ---------------- backdrop
bd = bpy.data.meshes.new('bd')
bpy.ops.mesh.primitive_plane_add(size=1)
bdo = bpy.context.active_object
bdo.name = 'Backdrop'
bdo.scale = (90, 55, 1)
bdo.location = (0, 0, -6)
m = bpy.data.materials.new('BackdropMat'); m.use_nodes = True
nt = m.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
out = nt.nodes.new('ShaderNodeOutputMaterial')
em_ = nt.nodes.new('ShaderNodeEmission')
tc = nt.nodes.new('ShaderNodeTexCoord')
grad = nt.nodes.new('ShaderNodeTexGradient'); grad.gradient_type = 'SPHERICAL'
mapn = nt.nodes.new('ShaderNodeMapping')
mapn.inputs['Scale'].default_value = (1 / 22.0, 1 / 13.0, 1)
nt.links.new(tc.outputs['Object'], mapn.inputs['Vector'])
mapn.inputs['Scale'].default_value = (90 / 26.0, 55 / 16.0, 1)
nt.links.new(mapn.outputs['Vector'], grad.inputs['Vector'])
ramp = nt.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1)
ramp.color_ramp.elements[1].color = (0.36, 0.215, 0.09, 1)
ramp.color_ramp.elements[1].position = 1.0
ramp.color_ramp.interpolation = 'EASE'
nt.links.new(grad.outputs['Fac'], ramp.inputs['Fac'])
noise = nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 0.08; noise.inputs['Detail'].default_value = 4
mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
mul.inputs['Factor'].default_value = 0.35
nt.links.new(ramp.outputs['Color'], mul.inputs['A'])
nt.links.new(noise.outputs['Fac'], mul.inputs['B'])
nt.links.new(mul.outputs['Result'], em_.inputs['Color'])
nt.links.new(em_.outputs['Emission'], out.inputs['Surface'])
for f, v in [(1, 0.0), (175, 0.0), (240, 1.0)]:
    em_.inputs['Strength'].default_value = v
    em_.inputs['Strength'].keyframe_insert('default_value', frame=f)
bdo.data.materials.append(m)
bdo.visible_shadow = False

# ---------------- world
world = bpy.data.worlds.new('W'); scn.world = world; world.use_nodes = True
wn = world.node_tree
for n in list(wn.nodes): wn.nodes.remove(n)
wout = wn.nodes.new('ShaderNodeOutputWorld')
wbg = wn.nodes.new('ShaderNodeBackground')
wn.links.new(wbg.outputs['Background'], wout.inputs['Surface'])
wtc = wn.nodes.new('ShaderNodeTexCoord')
def M(op, a, b=None, v=None):
    n = wn.nodes.new('ShaderNodeMath'); n.operation = op
    if isinstance(a, float): n.inputs[0].default_value = a
    else: wn.links.new(a, n.inputs[0])
    if b is not None:
        if isinstance(b, float): n.inputs[1].default_value = b
        else: wn.links.new(b, n.inputs[1])
    return n.outputs[0]
nrm = wn.nodes.new('ShaderNodeVectorMath'); nrm.operation = 'NORMALIZE'
wn.links.new(wtc.outputs['Generated'], nrm.inputs[0])
sepw = wn.nodes.new('ShaderNodeSeparateXYZ'); wn.links.new(nrm.outputs['Vector'], sepw.inputs[0])
SUNDIR = (0.288, 0.958, 0.03)
dotn = wn.nodes.new('ShaderNodeVectorMath'); dotn.operation = 'DOT_PRODUCT'
wn.links.new(nrm.outputs['Vector'], dotn.inputs[0]); dotn.inputs[1].default_value = SUNDIR
dp = M('MAXIMUM', dotn.outputs['Value'], 0.0)
glow = M('ADD', M('MULTIPLY', M('POWER', dp, 900.0), 40.0), M('ADD', M('MULTIPLY', M('POWER', dp, 120.0), 0.5), M('MULTIPLY', M('POWER', dp, 12.0), 0.05)))
az = M('ABSOLUTE', sepw.outputs['Z'])
band = M('MULTIPLY', M('POWER', M('SUBTRACT', 1.0, az), 14.0), 0.22)
sunk = wn.nodes.new('ShaderNodeValue'); sunk.name='SunK'
for f, v in [(1, 0.0), (30, 0.0), (62, 1.0), (118, 1.0), (145, 0.05), (160, 0.0)]:
    sunk.outputs[0].default_value = v; sunk.outputs[0].keyframe_insert('default_value', frame=f)
open_v = M('ADD', M('MULTIPLY', glow, sunk.outputs[0]), band)
# studio: bright upper hemisphere with soft "softbox" bands
zup = M('MAXIMUM', sepw.outputs['Z'], 0.0)
soft1 = M('MULTIPLY', M('POWER', M('MAXIMUM', M('ADD', M('MULTIPLY', sepw.outputs['X'], -0.55), M('MULTIPLY', sepw.outputs['Z'], 0.83)), 0.0), 18.0), 3.0)
soft2 = M('MULTIPLY', M('POWER', M('MAXIMUM', M('ADD', M('MULTIPLY', sepw.outputs['X'], 0.7), M('MULTIPLY', sepw.outputs['Y'], 0.5)), 0.0), 10.0), 2.0)
studio_v = M('ADD', M('ADD', M('MULTIPLY', zup, 0.55), soft1), M('ADD', soft2, 0.01))
fac = wn.nodes.new('ShaderNodeValue'); fac.name = 'StudioFac'
mixv = M('ADD', M('MULTIPLY', open_v, M('SUBTRACT', 1.0, fac.outputs[0])), M('MULTIPLY', studio_v, fac.outputs[0]))
wbg.inputs['Color'].default_value = (1.0, 0.88, 0.70, 1)
wn.links.new(mixv, wbg.inputs['Strength'])
for f, v in [(1, 0.0), (140, 0.0), (175, 0.45), (210, 1.0)]:
    fac.outputs[0].default_value = v
    fac.outputs[0].keyframe_insert('default_value', frame=f)
for fc in world.node_tree.animation_data.action.fcurves:
    for k in fc.keyframe_points: k.interpolation = 'BEZIER'
world.cycles_visibility.camera = True

# ---------------- lights
def add_light(name, kind, loc, energy, color=(1, 0.8, 0.55), size=0.5, keys=None):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    ld.color = color
    if kind in ('AREA',):
        ld.size = size
    if kind in ('POINT', 'SPOT'):
        ld.shadow_soft_size = size
    ob = bpy.data.objects.new(name, ld)
    scn.collection.objects.link(ob)
    ob.location = loc
    if keys:
        for f, v in keys:
            ld.energy = v
            ld.keyframe_insert('energy', frame=f)
    return ob

# "sun" on the horizon beyond the A apex, along the left leg direction
apex = Vector((*px(1430, 250), 0))
d = Vector((0.288, 0.958, 0)).normalized()
sun_pos = apex + d * 18 + Vector((0, 0, 0.55))
sunl = add_light('SunPoint', 'POINT', sun_pos, 0, color=(1.0, 0.78, 0.45), size=0.25,
                 keys=[(1, 0), (30, 0), (62, 60000), (80, 90000), (118, 70000), (150, 6000), (165, 0)])
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.22, location=sun_pos)
sunb = bpy.context.active_object; sunb.name = 'SunBall'
sm = bpy.data.materials.new('SunMat'); sm.use_nodes = True
snt = sm.node_tree
for n in list(snt.nodes): snt.nodes.remove(n)
so = snt.nodes.new('ShaderNodeOutputMaterial'); se = snt.nodes.new('ShaderNodeEmission')
se.inputs['Color'].default_value = (1.0, 0.85, 0.6, 1)
for f, v in [(1, 0), (30, 0), (62, 500), (80, 800), (118, 650), (145, 30), (160, 0)]:
    se.inputs['Strength'].default_value = v
    se.inputs['Strength'].keyframe_insert('default_value', frame=f)
snt.links.new(se.outputs['Emission'], so.inputs['Surface'])
sunb.data.materials.append(sm)
sunb.visible_shadow = False
for f, h in [(1, False), (157, False), (158, True)]:
    sunb.hide_render = h; sunb.keyframe_insert('hide_render', frame=f)

# key lights for the reveal / logo
add_light('Key', 'AREA', (-6, -8, 12), 0, size=8, color=(1.0, 0.86, 0.66),
          keys=[(1, 0), (140, 0), (205, 3200)]).rotation_euler = (math.radians(40), 0, math.radians(-35))
k2 = add_light('Rim', 'AREA', (9, 10, 6), 0, size=5, color=(1.0, 0.7, 0.4),
               keys=[(1, 120), (150, 600), (230, 2200)])
k2.rotation_euler = (math.radians(-55), 0, math.radians(140))
# sweeping glint light at the end
sw = add_light('Sweep', 'AREA', (-14, -2, 6), 0, size=1.5, color=(1, 0.85, 0.6),
               keys=[(1, 0), (238, 0), (246, 2500), (290, 2500), (298, 0)])
sw.rotation_euler = (0, math.radians(-60), 0)
sw.location = (-14, -2, 6); sw.keyframe_insert('location', frame=238)
sw.location = (14, -2, 6); sw.keyframe_insert('location', frame=298)
# low fill that lights the channel walls from the sun side during the opening
add_light('ChanFill', 'AREA', tuple(apex + d * 4 + Vector((0, 0, 1.5))), 0, size=3, color=(1, 0.75, 0.45),
          keys=[(1, 40), (60, 350), (120, 600), (180, 700), (215, 0)]).rotation_euler = (math.radians(-70), 0, math.radians(-163))

# sparkle points (logo flares)
def sparkle(name, p, frames):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.035, location=p)
    o = bpy.context.active_object; o.name = name
    mm = bpy.data.materials.new(name + 'M'); mm.use_nodes = True
    t = mm.node_tree
    for n in list(t.nodes): t.nodes.remove(n)
    oo = t.nodes.new('ShaderNodeOutputMaterial'); ee = t.nodes.new('ShaderNodeEmission')
    ee.inputs['Color'].default_value = (1, 0.9, 0.7, 1)
    for f, v in frames:
        ee.inputs['Strength'].default_value = v
        ee.inputs['Strength'].keyframe_insert('default_value', frame=f)
    t.links.new(ee.outputs['Emission'], oo.inputs['Surface'])
    o.data.materials.append(mm)
    o.visible_shadow = False
    return o
sp1 = px(1105, 805)
sparkle('Spark1', (sp1[0], sp1[1], 0.27), [(1, 0), (244, 0), (256, 4000), (272, 600), (300, 300)])
sp2 = px(1757, 228)
sparkle('Spark2', (sp2[0], sp2[1], 0.27), [(1, 0), (262, 0), (272, 2500), (290, 200)])

# ---------------- camera
camd = bpy.data.cameras.new('Cam')
cam = bpy.data.objects.new('Cam', camd)
scn.collection.objects.link(cam)
scn.camera = cam
camd.sensor_width = 36
tgt = bpy.data.objects.new('CamTarget', None)
scn.collection.objects.link(tgt)
c = cam.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'

legb = Vector((*px(1245, 795), 0))
def P(v, z):
    return Vector((v.x, v.y, z))
cam_keys = [
    (1,   P(legb + d * 0.5, 0.165),               P(legb + d * 6, 0.12)),
    (60,  P(legb + d * 1.6, 0.16),               P(legb + d * 8, 0.16)),
    (115, P(legb + d * 3.6, 0.20),               P(apex + d * 4, 0.25)),
    (140, P(legb + d * 4.2, 0.5),                P(apex + d * 3, 0.2)),
    (175, Vector((3.2, -0.4, 3.0)),              Vector((3.9, 3.2, 0.1))),
    (205, Vector((3.6, -4.2, 9.0)),              Vector((1.8, 0.3, 0))),
    (240, Vector((0.0, -2.8, 21.4)),             Vector((0.0, 0.1, 0))),
    (300, Vector((0.0, -3.1, 23.2)),             Vector((0.0, 0.1, 0))),
    (324, Vector((0.05, -3.2, 23.6)),            Vector((0.0, 0.1, 0))),
]
for f, cl, tl in cam_keys:
    cam.location = cl; cam.keyframe_insert('location', frame=f)
    tgt.location = tl; tgt.keyframe_insert('location', frame=f)
for ob in (cam, tgt):
    for fc in ob.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            k.interpolation = 'BEZIER'
            k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
for f, v in [(1, 22), (115, 22), (165, 24), (205, 28), (240, 33), (324, 33)]:
    camd.lens = v; camd.keyframe_insert('lens', frame=f)
camd.dof.use_dof = True
camd.dof.focus_object = tgt
for f, v in [(1, 5.6), (130, 5.6), (165, 9), (205, 9), (240, 16), (324, 16)]:
    camd.dof.aperture_fstop = v; camd.dof.keyframe_insert('aperture_fstop', frame=f)

# ---------------- render settings
r = scn.render
r.engine = 'CYCLES'
scn.cycles.device = 'CPU'
scn.cycles.samples = int(os.environ.get('SAMPLES', 48))
scn.cycles.use_adaptive_sampling = True
scn.cycles.adaptive_threshold = 0.02
scn.cycles.use_denoising = True
scn.cycles.denoiser = 'OPENIMAGEDENOISE'
scn.cycles.max_bounces = 6
scn.cycles.glossy_bounces = 3
scn.cycles.diffuse_bounces = 2
scn.cycles.transmission_bounces = 0
scn.cycles.caustics_reflective = False
scn.cycles.caustics_refractive = False
scn.cycles.blur_glossy = 1.0
scn.cycles.sample_clamp_indirect = 8
r.resolution_x = int(os.environ.get('RX', 1920))
r.resolution_y = int(os.environ.get('RY', 1080))
r.resolution_percentage = 100
r.use_motion_blur = True
r.motion_blur_shutter = 0.5
r.film_transparent = False
r.use_persistent_data = True
scn.view_settings.view_transform = 'AgX'
try:
    scn.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    pass
scn.view_settings.exposure = 0.0
r.image_settings.file_format = 'PNG'
r.image_settings.color_depth = '8'

# master fade in/out via exposure
for f, v in [(1, -6), (14, 0), (300, 0), (324, -8)]:
    scn.view_settings.exposure = v
    scn.view_settings.keyframe_insert('exposure', frame=f)

# ---------------- compositor
scn.use_nodes = True
ct = scn.node_tree
for n in list(ct.nodes): ct.nodes.remove(n)
rl = ct.nodes.new('CompositorNodeRLayers')
g1 = ct.nodes.new('CompositorNodeGlare'); g1.glare_type = 'FOG_GLOW'; g1.quality = 'HIGH'; g1.threshold = 1.0; g1.size = 9; g1.mix = -0.35
g2 = ct.nodes.new('CompositorNodeGlare'); g2.glare_type = 'STREAKS'; g2.quality = 'HIGH'; g2.threshold = 8.0; g2.streaks = 6; g2.angle_offset = math.radians(15); g2.fade = 0.88; g2.mix = -0.85
ld = ct.nodes.new('CompositorNodeLensdist'); ld.inputs['Dispersion'].default_value = 0.012; ld.use_fit = True
comp = ct.nodes.new('CompositorNodeComposite')
ct.links.new(rl.outputs['Image'], g1.inputs['Image'])
ct.links.new(g1.outputs['Image'], g2.inputs['Image'])
ct.links.new(g2.outputs['Image'], ld.inputs['Image'])
ct.links.new(ld.outputs['Image'], comp.inputs['Image'])

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE, 'work/vinheta.blend'))
print('SCENE OK', len(scn.objects))
