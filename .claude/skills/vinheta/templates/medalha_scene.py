import bpy, json, math, os
import numpy as np
import bmesh, cv2
from mathutils import Vector

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 0.01
LCX, LCY = 796, 498          # logo centre (pixels) -> world origin
FEND = 324
CCX, CCY, CR = 425.5, 498.5, 260.0   # coin centre / radius in pixels


def px(x, y):
    return ((x - LCX) * S, -(y - LCY) * S)


LOGO = os.path.join(BASE, 'logo.jpg')
bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
scn.frame_start, scn.frame_end = 1, FEND
scn.render.fps = 24
COIN = Vector((*px(CCX, CCY), 0))
R = CR * S


def link(ob):
    scn.collection.objects.link(ob)
    return ob


# ---------------- materials
def principled(name, color, metal=1.0, rough=0.2):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rough
    return m, b


def mat_coin():
    m, b = principled('CoinFace', (0.6, 0.45, 0.25), 1.0, 0.3)
    nt = m.node_tree
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    # object coords (world == object, coin at origin offset) -> logo uv
    W, H = 1536, 1024
    mp.inputs['Scale'].default_value = (1 / (W * S), 1 / (H * S), 1)
    mp.inputs['Location'].default_value = (LCX / W, 1 - LCY / H, 0)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    img = nt.nodes.new('ShaderNodeTexImage')
    img.image = bpy.data.images.load(LOGO); img.interpolation = 'Cubic'; img.extension = 'EXTEND'
    nt.links.new(mp.outputs['Vector'], img.inputs['Vector'])
    # logo colour -> warmer, brighter metal base
    hsv = nt.nodes.new('ShaderNodeHueSaturation')
    hsv.inputs['Saturation'].default_value = 1.25
    hsv.inputs['Value'].default_value = 1.7
    nt.links.new(img.outputs['Color'], hsv.inputs['Color'])
    nt.links.new(hsv.outputs['Color'], b.inputs['Base Color'])
    bw = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(img.outputs['Color'], bw.inputs['Color'])
    rr = nt.nodes.new('ShaderNodeMapRange')
    rr.inputs['To Min'].default_value = 0.42; rr.inputs['To Max'].default_value = 0.2
    nt.links.new(bw.outputs['Val'], rr.inputs['Value'])
    nt.links.new(rr.outputs['Result'], b.inputs['Roughness'])
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.25; bump.inputs['Distance'].default_value = 0.01
    nt.links.new(bw.outputs['Val'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    # a little of the logo's own shading as emission keeps the relief readable
    em = nt.nodes.new('ShaderNodeMix'); em.data_type = 'RGBA'; em.blend_type = 'MULTIPLY'
    em.inputs['Factor'].default_value = 1.0
    nt.links.new(img.outputs['Color'], em.inputs['A'])
    em.inputs['B'].default_value = (1.0, 0.8, 0.55, 1)
    nt.links.new(em.outputs['Result'], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = 0.0
    for f, v in [(1, 0.0), (190, 0.0), (240, 0.12)]:
        b.inputs['Emission Strength'].default_value = v
        b.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
    return m


COINMAT = mat_coin()
BRONZE, _ = principled('Bronze', (0.72, 0.52, 0.28), 1.0, 0.28)
TEXTMAT, tb = principled('TextGold', (0.86, 0.66, 0.40), 1.0, 0.22)
LIQ, lb = principled('GoldLiquid', (1.0, 0.56, 0.16), 1.0, 0.09)

# ---------------- coin face: relief mesh from heightmap
hm = cv2.imread(os.path.join(BASE, 'work/height.png'), cv2.IMREAD_UNCHANGED).astype(np.float32) / 65535
hs = hm.shape[0]
step = 1.0                       # in logo pixels
n = int(2 * CR / step) + 1
xs = np.linspace(CCX - CR, CCX + CR, n)
ys = np.linspace(CCY - CR, CCY + CR, n)
GX, GY = np.meshgrid(xs, ys)
inside = (GX - CCX) ** 2 + (GY - CCY) ** 2 <= (CR * 0.995) ** 2
hx = np.clip(((GX - (CCX - CR)) / (2 * CR) * hs).astype(int), 0, hs - 1)
hy = np.clip(((GY - (CCY - CR)) / (2 * CR) * hs).astype(int), 0, hs - 1)
Z = 0.02 + hm[hy, hx] * 0.085
idx = -np.ones((n, n), dtype=np.int64)
keep = inside.copy()
# keep a vertex if any neighbouring cell touches the disc
cellin = inside[:-1, :-1] | inside[1:, :-1] | inside[:-1, 1:] | inside[1:, 1:]
use = np.zeros_like(inside)
use[:-1, :-1] |= cellin; use[1:, :-1] |= cellin; use[:-1, 1:] |= cellin; use[1:, 1:] |= cellin
vi = np.nonzero(use)
idx[vi] = np.arange(len(vi[0]))
verts = np.stack([(GX[vi] - LCX) * S, -(GY[vi] - LCY) * S, Z[vi]], 1)
ci = np.nonzero(cellin)
faces = np.stack([idx[ci[0], ci[1]], idx[ci[0] + 1, ci[1]], idx[ci[0] + 1, ci[1] + 1], idx[ci[0], ci[1] + 1]], 1)
me = bpy.data.meshes.new('CoinFace')
me.vertices.add(len(verts)); me.vertices.foreach_set('co', verts.ravel())
me.loops.add(faces.size); me.loops.foreach_set('vertex_index', faces.ravel())
me.polygons.add(len(faces)); me.polygons.foreach_set('loop_start', np.arange(0, faces.size, 4)); me.polygons.foreach_set('loop_total', np.full(len(faces), 4))
me.update(); me.validate()
me.polygons.foreach_set('use_smooth', np.ones(len(faces), dtype=bool))
face = link(bpy.data.objects.new('CoinFace', me))
face.data.materials.append(COINMAT)

# coin body + outer lip (also the wall that holds the molten gold)
def ring(name, r_in, r_out, z0, z1, mat, seg=256):
    bm = bmesh.new()
    if r_in <= 0:
        bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r_out, radius2=r_out, depth=z1 - z0)
    else:
        outer = bmesh.ops.create_circle(bm, cap_ends=False, segments=seg, radius=r_out)['verts']
        inner = bmesh.ops.create_circle(bm, cap_ends=False, segments=seg, radius=r_in)['verts']
        for i in range(seg):
            bm.faces.new((outer[i], outer[(i + 1) % seg], inner[(i + 1) % seg], inner[i]))
        ext = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
        for v in [e for e in ext['geom'] if isinstance(e, bmesh.types.BMVert)]:
            v.co.z += (z1 - z0)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = link(bpy.data.objects.new(name, me))
    ob.location = (COIN.x, COIN.y, z0 if r_in > 0 else (z0 + z1) / 2)
    ob.data.materials.append(mat)
    bv = ob.modifiers.new('bev', 'BEVEL'); bv.width = 0.012; bv.segments = 3
    for p in ob.data.polygons: p.use_smooth = True
    ob.data.shade_smooth_by_angle(angle=math.radians(40)) if hasattr(ob.data, 'shade_smooth_by_angle') else None
    return ob

ring('CoinBody', 0, R * 1.012, -0.45, 0.02, BRONZE)
ring('CoinLip', R * 0.990, R * 1.012, 0.0, 0.24, BRONZE)

# ---------------- molten gold inside the coin (drains to reveal the relief)
step = 3.0
n = int(2 * CR / step) + 1
lx = np.linspace(-CR, CR, n)
LX, LY = np.meshgrid(lx, lx)
lin = LX ** 2 + LY ** 2 <= (CR * 0.995) ** 2
lcell = lin[:-1, :-1] | lin[1:, :-1] | lin[:-1, 1:] | lin[1:, 1:]
use = np.zeros_like(lin)
use[:-1, :-1] |= lcell; use[1:, :-1] |= lcell; use[:-1, 1:] |= lcell; use[1:, 1:] |= lcell
vi = np.nonzero(use); idx = -np.ones(lin.shape, dtype=np.int64); idx[vi] = np.arange(len(vi[0]))
rr = np.sqrt(LX[vi] ** 2 + LY[vi] ** 2); sc = np.minimum(1.0, CR * 0.99 / np.maximum(rr, 1e-6))
verts = np.stack([LX[vi] * sc * S, -LY[vi] * sc * S, np.zeros(len(rr))], 1)
ci = np.nonzero(lcell)
faces = np.stack([idx[ci[0], ci[1]], idx[ci[0] + 1, ci[1]], idx[ci[0] + 1, ci[1] + 1], idx[ci[0], ci[1] + 1]], 1)
me = bpy.data.meshes.new('Liquid')
me.vertices.add(len(verts)); me.vertices.foreach_set('co', verts.ravel())
me.loops.add(faces.size); me.loops.foreach_set('vertex_index', faces.ravel())
me.polygons.add(len(faces)); me.polygons.foreach_set('loop_start', np.arange(0, faces.size, 4)); me.polygons.foreach_set('loop_total', np.full(len(faces), 4))
me.update(); me.validate()
me.polygons.foreach_set('use_smooth', np.ones(len(faces), dtype=bool))
liq = link(bpy.data.objects.new('Liquid', me))
liq.location = (COIN.x, COIN.y, 0.19)
liq.data.materials.append(LIQ)
for f, z in [(1, 0.19), (150, 0.19), (180, 0.15), (222, -0.06)]:
    liq.location.z = z; liq.keyframe_insert('location', index=2, frame=f)
for f, h in [(1, False), (223, False), (224, True)]:
    liq.hide_render = h; liq.keyframe_insert('hide_render', frame=f)


def wave_empty(name, start, end):
    em = link(bpy.data.objects.new(name, None))
    em.location = start; em.keyframe_insert('location', frame=1)
    em.location = end; em.keyframe_insert('location', frame=FEND)
    for fc in em.animation_data.action.fcurves:
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    return em


E1 = wave_empty('wave1', (0, 0, 0), (-1.0, -5.5, 0.8))
E2 = wave_empty('wave2', (0, 0, 0), (2.5, -1.0, -0.6))
T1 = bpy.data.textures.new('w1', 'CLOUDS'); T1.noise_scale = 0.55; T1.noise_depth = 1; T1.noise_basis = 'ORIGINAL_PERLIN'
T2 = bpy.data.textures.new('w2', 'CLOUDS'); T2.noise_scale = 0.18; T2.noise_depth = 1; T2.noise_basis = 'ORIGINAL_PERLIN'
for T, E, st in [(T1, E1, 0.06), (T2, E2, 0.02)]:
    md = liq.modifiers.new('disp', 'DISPLACE')
    md.texture = T; md.texture_coords = 'OBJECT'; md.texture_coords_object = E
    md.direction = 'Z'; md.mid_level = 0.5
    for f, v in [(1, st), (150, st), (210, st * 0.4)]:
        md.strength = v; md.keyframe_insert('strength', frame=f)
sd = liq.modifiers.new('sub', 'SUBSURF'); sd.levels = 0; sd.render_levels = 1

# ---------------- wordmark TRIBUNUS.IA
txt = json.load(open(os.path.join(BASE, 'work/text.json')))
cu = bpy.data.curves.new('Word', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'
cu.extrude = 0.05; cu.bevel_depth = 0.008; cu.bevel_resolution = 3
for c in txt:
    sp = cu.splines.new('POLY'); sp.points.add(len(c['pts']) - 1)
    for i, (x, y) in enumerate(c['pts']):
        X, Y = px(x, y); sp.points[i].co = (X, Y, 0, 1)
    sp.use_cyclic_u = True
word = link(bpy.data.objects.new('Word', cu))
word.location.z = 0.07
bpy.context.view_layer.objects.active = word; word.select_set(True)
bpy.ops.object.convert(target='MESH'); word = bpy.context.view_layer.objects.active; word.select_set(False)
word.data.materials.append(TEXTMAT)
if hasattr(word.data, 'shade_smooth_by_angle'):
    word.data.shade_smooth_by_angle(angle=math.radians(35))


def fly_in(objs, name, offset, rot, f0, f1):
    em = link(bpy.data.objects.new(name, None))
    for o in objs: o.parent = em
    em.location = offset; em.rotation_euler = rot
    em.keyframe_insert('location', frame=f0); em.keyframe_insert('rotation_euler', frame=f0)
    em.location = (0, 0, 0); em.rotation_euler = (0, 0, 0)
    em.keyframe_insert('location', frame=f1); em.keyframe_insert('rotation_euler', frame=f1)
    for fc in em.animation_data.action.fcurves:
        k0, k1 = fc.keyframe_points[0], fc.keyframe_points[1]
        k0.handle_right_type = 'FREE'; k1.handle_left_type = 'FREE'
        k0.handle_right = (k0.co.x + (f1 - f0) * 0.15, k0.co.y + (k1.co.y - k0.co.y) * 0.45)
        k1.handle_left = (k1.co.x - (f1 - f0) * 0.55, k1.co.y)
    return em


fly_in([word], 'WordRig', (7.0, -4.0, 6.0), (math.radians(30), math.radians(-20), math.radians(-6)), 188, 238)

# ---------------- backdrop (dark charcoal, like the logo card)
bpy.ops.mesh.primitive_plane_add(size=1)
bdo = bpy.context.active_object; bdo.name = 'Backdrop'
bdo.scale = (90, 55, 1); bdo.location = (0, 0, -6)
m = bpy.data.materials.new('BackdropMat'); m.use_nodes = True
nt = m.node_tree
for nn in list(nt.nodes): nt.nodes.remove(nn)
out = nt.nodes.new('ShaderNodeOutputMaterial'); em_ = nt.nodes.new('ShaderNodeEmission')
tc = nt.nodes.new('ShaderNodeTexCoord')
grad = nt.nodes.new('ShaderNodeTexGradient'); grad.gradient_type = 'SPHERICAL'
mapn = nt.nodes.new('ShaderNodeMapping'); mapn.inputs['Scale'].default_value = (90 / 26.0, 55 / 16.0, 1)
nt.links.new(tc.outputs['Object'], mapn.inputs['Vector']); nt.links.new(mapn.outputs['Vector'], grad.inputs['Vector'])
ramp = nt.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1)
ramp.color_ramp.elements[1].color = (0.055, 0.048, 0.04, 1)
ramp.color_ramp.interpolation = 'EASE'
nt.links.new(grad.outputs['Fac'], ramp.inputs['Fac'])
noise = nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 900.0; noise.inputs['Detail'].default_value = 3
mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 0.25
nt.links.new(ramp.outputs['Color'], mul.inputs['A']); nt.links.new(noise.outputs['Fac'], mul.inputs['B'])
nt.links.new(mul.outputs['Result'], em_.inputs['Color']); nt.links.new(em_.outputs['Emission'], out.inputs['Surface'])
for f, v in [(1, 0.0), (175, 0.0), (240, 1.0)]:
    em_.inputs['Strength'].default_value = v; em_.inputs['Strength'].keyframe_insert('default_value', frame=f)
bdo.data.materials.append(m); bdo.visible_shadow = False

# ---------------- world: sunrise on the horizon -> studio
world = bpy.data.worlds.new('W'); scn.world = world; world.use_nodes = True
wn = world.node_tree
for nn in list(wn.nodes): wn.nodes.remove(nn)
wout = wn.nodes.new('ShaderNodeOutputWorld'); wbg = wn.nodes.new('ShaderNodeBackground')
wn.links.new(wbg.outputs['Background'], wout.inputs['Surface'])
wtc = wn.nodes.new('ShaderNodeTexCoord')


def M(op, a, b=None):
    nn = wn.nodes.new('ShaderNodeMath'); nn.operation = op
    if isinstance(a, float): nn.inputs[0].default_value = a
    else: wn.links.new(a, nn.inputs[0])
    if b is not None:
        if isinstance(b, float): nn.inputs[1].default_value = b
        else: wn.links.new(b, nn.inputs[1])
    return nn.outputs[0]


nrm = wn.nodes.new('ShaderNodeVectorMath'); nrm.operation = 'NORMALIZE'
wn.links.new(wtc.outputs['Generated'], nrm.inputs[0])
sepw = wn.nodes.new('ShaderNodeSeparateXYZ'); wn.links.new(nrm.outputs['Vector'], sepw.inputs[0])
SUNDIR = (0.0, 0.9995, 0.03)
dotn = wn.nodes.new('ShaderNodeVectorMath'); dotn.operation = 'DOT_PRODUCT'
wn.links.new(nrm.outputs['Vector'], dotn.inputs[0]); dotn.inputs[1].default_value = SUNDIR
dp = M('MAXIMUM', dotn.outputs['Value'], 0.0)
glow = M('ADD', M('MULTIPLY', M('POWER', dp, 900.0), 12.0), M('ADD', M('MULTIPLY', M('POWER', dp, 120.0), 0.35), M('MULTIPLY', M('POWER', dp, 12.0), 0.05)))
band = M('MULTIPLY', M('POWER', M('SUBTRACT', 1.0, M('ABSOLUTE', sepw.outputs['Z'])), 14.0), 0.6)
sunk = wn.nodes.new('ShaderNodeValue'); sunk.name = 'SunK'
for f, v in [(1, 0.0), (30, 0.0), (62, 1.0), (118, 1.0), (145, 0.05), (160, 0.0)]:
    sunk.outputs[0].default_value = v; sunk.outputs[0].keyframe_insert('default_value', frame=f)
open_v = M('ADD', M('MULTIPLY', glow, sunk.outputs[0]), band)
zup = M('MAXIMUM', sepw.outputs['Z'], 0.0)
soft1 = M('MULTIPLY', M('POWER', M('MAXIMUM', M('ADD', M('MULTIPLY', sepw.outputs['X'], -0.55), M('MULTIPLY', sepw.outputs['Z'], 0.83)), 0.0), 18.0), 3.0)
soft2 = M('MULTIPLY', M('POWER', M('MAXIMUM', M('ADD', M('MULTIPLY', sepw.outputs['X'], 0.7), M('MULTIPLY', sepw.outputs['Y'], 0.5)), 0.0), 10.0), 2.0)
studio_v = M('ADD', M('ADD', M('MULTIPLY', zup, 0.55), soft1), M('ADD', soft2, 0.01))
fac = wn.nodes.new('ShaderNodeValue'); fac.name = 'StudioFac'
mixv = M('ADD', M('MULTIPLY', open_v, M('SUBTRACT', 1.0, fac.outputs[0])), M('MULTIPLY', studio_v, fac.outputs[0]))
wbg.inputs['Color'].default_value = (1.0, 0.74, 0.45, 1)
wn.links.new(mixv, wbg.inputs['Strength'])
for f, v in [(1, 0.0), (140, 0.0), (175, 0.45), (210, 1.0)]:
    fac.outputs[0].default_value = v; fac.outputs[0].keyframe_insert('default_value', frame=f)

# ---------------- lights
def add_light(name, kind, loc, color=(1, 0.8, 0.55), size=0.5, keys=()):
    ld = bpy.data.lights.new(name, kind); ld.color = color
    if kind == 'AREA': ld.size = size
    else: ld.shadow_soft_size = size
    ob = link(bpy.data.objects.new(name, ld)); ob.location = loc
    for f, v in keys:
        ld.energy = v; ld.keyframe_insert('energy', frame=f)
    return ob


sun_pos = COIN + Vector((0, 18, 0.55))
add_light('SunPoint', 'POINT', sun_pos, (1.0, 0.78, 0.45), 0.25,
          [(1, 0), (30, 0), (62, 12000), (80, 18000), (118, 14000), (150, 1500), (165, 0)])
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.22, location=sun_pos)
sunb = bpy.context.active_object; sunb.name = 'SunBall'
sm = bpy.data.materials.new('SunMat'); sm.use_nodes = True
snt = sm.node_tree
for nn in list(snt.nodes): snt.nodes.remove(nn)
so = snt.nodes.new('ShaderNodeOutputMaterial'); se = snt.nodes.new('ShaderNodeEmission')
se.inputs['Color'].default_value = (1.0, 0.85, 0.6, 1)
for f, v in [(1, 0), (30, 0), (62, 500), (80, 800), (118, 650), (145, 30), (160, 0)]:
    se.inputs['Strength'].default_value = v; se.inputs['Strength'].keyframe_insert('default_value', frame=f)
snt.links.new(se.outputs['Emission'], so.inputs['Surface'])
sunb.data.materials.append(sm); sunb.visible_shadow = False
for f, h in [(1, True), (30, True), (31, False), (157, False), (158, True)]:
    sunb.hide_render = h; sunb.keyframe_insert('hide_render', frame=f)

# ghost of the coin icon (Justice) inside the sun flare
ICON_S = float(os.environ.get('ICON_S', 5.0))
bpy.ops.mesh.primitive_plane_add(size=1)
ico = bpy.context.active_object; ico.name = 'FlareIcon'
IH = float(os.environ.get('ICON_H', 4.0))
ico.scale = (IH * 580 / 675, IH, 1)
ico.rotation_euler = (math.radians(90), 0, 0)
ico.location = sun_pos + Vector((0, -0.6, IH * 0.22))
im_ = bpy.data.materials.new('FlareIconMat'); im_.use_nodes = True
it = im_.node_tree
for nn in list(it.nodes): it.nodes.remove(nn)
io = it.nodes.new('ShaderNodeOutputMaterial')
itx = it.nodes.new('ShaderNodeTexImage'); itx.image = bpy.data.images.load(os.path.join(BASE, 'work/icon.png')); itx.extension = 'CLIP'
iem = it.nodes.new('ShaderNodeEmission'); iem.inputs['Color'].default_value = (1.0, 0.82, 0.55, 1)
imul = it.nodes.new('ShaderNodeMath'); imul.operation = 'MULTIPLY'
it.links.new(itx.outputs['Alpha'], imul.inputs[0])
for f, v in [(1, 0.0), (50, 0.0), (78, ICON_S), (118, ICON_S), (142, 0.0)]:
    imul.inputs[1].default_value = v; imul.inputs[1].keyframe_insert('default_value', frame=f)
it.links.new(imul.outputs[0], iem.inputs['Strength'])
itr = it.nodes.new('ShaderNodeBsdfTransparent')
iadd = it.nodes.new('ShaderNodeAddShader')
it.links.new(itr.outputs[0], iadd.inputs[0]); it.links.new(iem.outputs[0], iadd.inputs[1])
it.links.new(iadd.outputs[0], io.inputs['Surface'])
im_.blend_method = 'BLEND' if hasattr(im_, 'blend_method') else None
ico.data.materials.append(im_)
ico.visible_shadow = False
for f, h in [(1, True), (49, True), (50, False), (142, False), (143, True)]:
    ico.hide_render = h; ico.keyframe_insert('hide_render', frame=f)

key = add_light('Key', 'AREA', (-6, -8, 12), (1.0, 0.86, 0.66), 8, [(1, 0), (140, 0), (205, 3000)])
key.rotation_euler = (math.radians(40), 0, math.radians(-35))
rim = add_light('Rim', 'AREA', (9, 10, 6), (1.0, 0.7, 0.4), 5, [(1, 120), (150, 600), (230, 2000)])
rim.rotation_euler = (math.radians(-55), 0, math.radians(140))
# raking light to carve the relief of the coin
rk = add_light('Rake', 'AREA', (COIN.x - 9, COIN.y + 3, 3.0), (1.0, 0.82, 0.6), 3, [(1, 0), (170, 0), (230, 1500)])
rk.rotation_euler = (0, math.radians(-72), math.radians(-15))
sw = add_light('Sweep', 'AREA', (-14, -2, 6), (1, 0.85, 0.6), 1.5, [(1, 0), (238, 0), (246, 2200), (290, 2200), (298, 0)])
sw.rotation_euler = (0, math.radians(-60), 0)
sw.keyframe_insert('location', frame=238); sw.location = (14, -2, 6); sw.keyframe_insert('location', frame=298)
fill = add_light('LakeFill', 'AREA', tuple(COIN + Vector((0, 2.0, 1.4))), (1, 0.75, 0.45), 3, [(1, 0), (40, 0), (80, 200), (150, 200), (175, 0)])
fill.rotation_euler = (math.radians(-60), 0, 0)
fill.visible_glossy = False


# sparkles
def sparkle(name, p, frames):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.035, location=p)
    o = bpy.context.active_object; o.name = name
    mm = bpy.data.materials.new(name + 'M'); mm.use_nodes = True
    t = mm.node_tree
    for nn in list(t.nodes): t.nodes.remove(nn)
    oo = t.nodes.new('ShaderNodeOutputMaterial'); ee = t.nodes.new('ShaderNodeEmission')
    ee.inputs['Color'].default_value = (1, 0.9, 0.7, 1)
    for f, v in frames:
        ee.inputs['Strength'].default_value = v; ee.inputs['Strength'].keyframe_insert('default_value', frame=f)
    t.links.new(ee.outputs['Emission'], oo.inputs['Surface'])
    o.data.materials.append(mm); o.visible_shadow = False
    f0 = [f for f, v in frames if v > 0][0] - 12
    for f, h in [(1, True), (f0, True), (f0 + 1, False)]:
        o.hide_render = h; o.keyframe_insert('hide_render', frame=f)
    return o


a = math.radians(48)
sparkle('Spark1', (COIN.x + R * 1.0 * math.cos(a), COIN.y + R * 1.0 * math.sin(a), 0.25), [(1, 0), (244, 0), (256, 4000), (272, 600), (300, 300)])
s2 = px(1424, 470)
sparkle('Spark2', (s2[0], s2[1], 0.13), [(1, 0), (262, 0), (272, 2500), (290, 200)])

# ---------------- camera (glide over the molten gold, then crane up/back: no spin)
camd = bpy.data.cameras.new('Cam'); cam = link(bpy.data.objects.new('Cam', camd))
scn.camera = cam; camd.sensor_width = 36
tgt = link(bpy.data.objects.new('CamTarget', None))
c = cam.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
X0 = COIN.x
cam_keys = [
    (1,   Vector((X0 - 0.35, COIN.y - 2.05, 0.255)), Vector((X0 + 0.2, COIN.y + 8, 0.23))),
    (60,  Vector((X0 - 0.25, COIN.y - 1.2, 0.25)),  Vector((X0 + 0.1, COIN.y + 9, 0.27))),
    (115, Vector((X0 - 0.1, COIN.y + 0.2, 0.28)),   Vector((X0, COIN.y + 9, 0.32))),
    (140, Vector((X0, COIN.y + 0.55, 0.55)),        Vector((X0, COIN.y + 6, 0.25))),
    (175, Vector((X0 + 0.3, COIN.y - 1.6, 3.2)),    Vector((X0 + 0.3, COIN.y + 1.4, 0.05))),
    (205, Vector((X0 + 3.2, -5.0, 8.6)),            Vector((X0 + 2.6, 0.2, 0))),
    (240, Vector((0.0, -2.3, 15.6)),                Vector((0.0, 0.0, 0))),
    (300, Vector((0.0, -2.5, 16.9)),                Vector((0.0, 0.0, 0))),
    (324, Vector((0.04, -2.55, 17.2)),              Vector((0.0, 0.0, 0))),
]
for f, cl, tl in cam_keys:
    cam.location = cl; cam.keyframe_insert('location', frame=f)
    tgt.location = tl; tgt.keyframe_insert('location', frame=f)
for ob in (cam, tgt):
    for fc in ob.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
for f, v in [(1, 22), (115, 22), (165, 24), (205, 28), (240, 33), (324, 33)]:
    camd.lens = v; camd.keyframe_insert('lens', frame=f)
camd.dof.use_dof = True; camd.dof.focus_object = tgt
for f, v in [(1, 5.6), (130, 5.6), (165, 9), (205, 9), (240, 16), (324, 16)]:
    camd.dof.aperture_fstop = v; camd.dof.keyframe_insert('aperture_fstop', frame=f)

# ---------------- render settings
r = scn.render
r.engine = 'CYCLES'; scn.cycles.device = 'CPU'
scn.cycles.samples = int(os.environ.get('SAMPLES', 48))
scn.cycles.use_adaptive_sampling = True; scn.cycles.adaptive_threshold = 0.02
scn.cycles.use_denoising = True; scn.cycles.denoiser = 'OPENIMAGEDENOISE'
scn.cycles.max_bounces = 6; scn.cycles.glossy_bounces = 3; scn.cycles.diffuse_bounces = 2
scn.cycles.transmission_bounces = 0
scn.cycles.caustics_reflective = False; scn.cycles.caustics_refractive = False
scn.cycles.blur_glossy = 1.0; scn.cycles.sample_clamp_indirect = 8
r.resolution_x = int(os.environ.get('RX', 1920)); r.resolution_y = int(os.environ.get('RY', 1080))
r.use_motion_blur = True; r.motion_blur_shutter = 0.5
r.use_persistent_data = True
scn.view_settings.view_transform = 'AgX'
try:
    scn.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    pass
r.image_settings.file_format = 'PNG'; r.image_settings.color_depth = '8'
for f, v in [(1, -6), (14, 0), (300, 0), (324, -8)]:
    scn.view_settings.exposure = v; scn.view_settings.keyframe_insert('exposure', frame=f)

scn.use_nodes = True
ct = scn.node_tree
for nn in list(ct.nodes): ct.nodes.remove(nn)
rl = ct.nodes.new('CompositorNodeRLayers')
g1 = ct.nodes.new('CompositorNodeGlare'); g1.glare_type = 'FOG_GLOW'; g1.quality = 'HIGH'; g1.threshold = 1.0; g1.size = 9; g1.mix = -0.35
g2 = ct.nodes.new('CompositorNodeGlare'); g2.glare_type = 'STREAKS'; g2.quality = 'HIGH'; g2.threshold = 8.0; g2.streaks = 6; g2.angle_offset = math.radians(15); g2.fade = 0.88; g2.mix = -0.85
ld = ct.nodes.new('CompositorNodeLensdist'); ld.inputs['Dispersion'].default_value = 0.012; ld.use_fit = True
comp = ct.nodes.new('CompositorNodeComposite')
ct.links.new(rl.outputs['Image'], g1.inputs['Image']); ct.links.new(g1.outputs['Image'], g2.inputs['Image'])
ct.links.new(g2.outputs['Image'], ld.inputs['Image']); ct.links.new(ld.outputs['Image'], comp.inputs['Image'])

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE, 'work/vinheta.blend'))
print('SCENE OK', len(scn.objects))
