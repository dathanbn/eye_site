"""Renders a cutaway model of the eye in Blender, for the procedure pictures.
Run headless:  blender -b --factory-startup --python blender_eye.py -- <output folder> [samples] [width] [variant ...]

The model is built in millimetres from the same measurements as the drawn cross-section in
make_eye_art.py: outer scleral radius 11.5, corneal radius 7.8 (apex at x = -12.54), axial
length about 24, lens poles at -9.0 and -5.0 with its equator at radius 4.75, pupil 3.5 across,
optic nerve leaving 16 degrees to the nasal side of the fovea. The eye's axis is the X axis,
cornea toward -X; the half toward the camera (-Y) is cut away, except the lens or implant.
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.getcwd()
SAMPLES = int(argv[1]) if len(argv) > 1 else 96
WIDTH = int(argv[2]) if len(argv) > 2 else 1400
VARIANTS = argv[3:] or ['basic', 'premium', 'prk']

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
col = scene.collection

# ---------------------------------------------------------------- materials
def mat(name, color, rough=0.5, transmission=0.0, ior=1.45, emission=None, strength=0.0, alpha=1.0, sss=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    def put(names, value):
        for n in names:
            if n in b.inputs:
                b.inputs[n].default_value = value
                return
    put(['Base Color'], (*color, 1.0))
    put(['Roughness'], rough)
    put(['IOR'], ior)
    put(['Transmission Weight', 'Transmission'], transmission)
    put(['Alpha'], alpha)
    if sss:
        put(['Subsurface Weight', 'Subsurface'], sss)
        put(['Subsurface Radius'], (0.6, 0.4, 0.3))
    if emission:
        put(['Emission Color', 'Emission'], (*emission, 1.0))
        put(['Emission Strength'], strength)
    return m

M = {
    'sclera': mat('sclera', (0.90, 0.90, 0.87), 0.42, sss=0.15),
    'choroid': mat('choroid', (0.17, 0.035, 0.045), 0.6),
    'retina': mat('retina', (0.86, 0.36, 0.20), 0.45, sss=0.2),
    'ciliary': mat('ciliary', (0.50, 0.22, 0.20), 0.55),
    'iris': mat('iris', (0.03, 0.22, 0.52), 0.5),
    'cornea': mat('cornea', (0.72, 0.87, 1.0), 0.04, transmission=0.8, ior=1.376),
    'vessel': mat('vessel', (0.38, 0.02, 0.03), 0.45),
    'fovea': mat('fovea', (0.60, 0.20, 0.10), 0.5),
    'lens': mat('lens', (1.0, 0.985, 0.93), 0.03, transmission=1.0, ior=1.41),
    'iol': mat('iol', (0.93, 0.97, 1.0), 0.02, transmission=1.0, ior=1.5),
    'haptic': mat('haptic', (0.02, 0.24, 0.62), 0.25),
    'ring': mat('ring', (0.8, 0.9, 1.0), 0.2, emission=(0.47, 0.68, 0.87), strength=0.9),
    'nerve': mat('nerve', (0.93, 0.86, 0.66), 0.55, sss=0.1),
    'zonule': mat('zonule', (0.85, 0.9, 0.95), 0.4),
    'beam': mat('beam', (0.5, 0.75, 1.0), 0.3, emission=(0.35, 0.65, 1.0), strength=5.0, alpha=0.22),
    'zone': mat('zone', (0.7, 0.88, 1.0), 0.3, emission=(0.45, 0.72, 1.0), strength=9.0),
}
# the laser beam: mostly see-through, with a soft glow
def see_through_glow(m, color, strength, amount):
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*color, 1); em.inputs['Strength'].default_value = strength
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mix = nt.nodes.new('ShaderNodeMixShader'); mix.inputs[0].default_value = amount
    nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs['Surface'])
see_through_glow(M['beam'], (0.30, 0.58, 1.0), 2.0, 0.11)
M['zone'] = mat('zone', (0.25, 0.55, 1.0), 0.3, emission=(0.22, 0.52, 1.0), strength=0.75)

# iris: fine radial fibres as a bump
def iris_bump(m):
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    tex = nt.nodes.new('ShaderNodeTexNoise'); tex.inputs['Scale'].default_value = 2.2
    if 'Detail' in tex.inputs: tex.inputs['Detail'].default_value = 8
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.0, 0.04, 0.04)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.6
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (0.012, 0.10, 0.32, 1); ramp.color_ramp.elements[1].color = (0.16, 0.45, 0.78, 1)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], tex.inputs['Vector'])
    nt.links.new(tex.outputs[0], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    nt.links.new(tex.outputs[0], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
iris_bump(M['iris'])

# ---------------------------------------------------------------- geometry helpers
def arc(cx, r, a0, a1, n=48):
    """Points (x, radius) on a circle centred on the axis at cx, from angle a0 to a1 in degrees."""
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

def revolve(name, profile, material, closed=False, steps=128):
    """Spin a profile of (x, radius) points round the X axis into a closed surface."""
    bm = bmesh.new()
    vs = [bm.verts.new((x, 0.0, max(r, 0.0))) for x, r in profile]
    es = [bm.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]
    if closed: es.append(bm.edges.new((vs[-1], vs[0])))
    bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(1, 0, 0), angle=2 * math.pi, steps=steps, use_merge=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); col.objects.link(ob)
    ob.data.materials.append(material)
    return ob

def wire(name, points, radius, material):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = radius; cu.bevel_resolution = 4
    sp = cu.splines.new('POLY'); sp.points.add(len(points) - 1)
    for p, c in zip(sp.points, points): p.co = (*c, 1.0)
    cu.use_fill_caps = True
    ob = bpy.data.objects.new(name, cu); col.objects.link(ob); ob.data.materials.append(material)
    return ob

def around(x, r, phi):
    """A point at radius r round the axis; phi = 0 is up, phi = 90 is away from the camera."""
    return (x, r * math.sin(math.radians(phi)), r * math.cos(math.radians(phi)))

# ---------------------------------------------------------------- the eye
LIMBUS_OUT = math.degrees(math.atan2(5.85, -9.9))     # on the outer scleral sphere
LIMBUS_IN = math.degrees(math.atan2(5.5, -9.0))
sclera = revolve('sclera', arc(0, 10.6, 0, LIMBUS_IN) + arc(0, 11.5, LIMBUS_OUT, 0), M['sclera'])
# cornea: outer radius 7.8 centred at -4.74, inner radius 6.5 centred at -5.49
a_out = math.degrees(math.atan2(5.85, -9.9 + 4.74)); a_in = math.degrees(math.atan2(5.5, -9.0 + 5.49))
cornea = revolve('cornea', arc(-5.49, 6.5, 180, a_in) + arc(-4.74, 7.8, a_out, 180), M['cornea'])
choroid = revolve('choroid', arc(0, 10.38, 0, 110) + arc(0, 10.62, 110, 0), M['choroid'])
retina = revolve('retina', arc(0, 10.08, 0, 108) + arc(0, 10.40, 108, 0), M['retina'])
cil_in = [(-9.0, 5.5), (-8.15, 5.3), (-7.6, 5.5), (-7.0, 6.6)]
cil_arc = arc(0, 10.62, math.degrees(math.atan2(8.52, -6.3)), LIMBUS_IN, 12)
ciliary = revolve('ciliary', cil_in + cil_arc, M['ciliary'], closed=True)
iris = revolve('iris', [(-9.05, 5.45), (-9.30, 3.6), (-9.36, 1.92), (-9.2, 1.75), (-8.86, 1.76), (-8.6, 5.2)], M['iris'], closed=True)
# natural lens: front radius 7.85, back radius 5.9
fa = math.degrees(math.atan2(4.75, -7.4 + 1.15)); ba = math.degrees(math.atan2(4.75, -7.4 + 10.9))
lens = revolve('lens', arc(-1.15, 7.85, 180, fa, 40) + arc(-10.9, 5.9, ba, 0, 40), M['lens'])
# optic nerve, in the plane of the cut, 16 degrees to the nasal side (downward here)
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=1.65, depth=6.5, location=(0, 0, 0), rotation=(0, math.radians(90), 0))
nerve = bpy.context.active_object; nerve.name = 'nerve'
nerve.location = (13.4 * math.cos(math.radians(16)), 0, -13.4 * math.sin(math.radians(16)))
nerve.rotation_euler = (0, math.radians(90 + 16), 0)
nerve.data.materials.append(M['nerve'])
for p in nerve.data.polygons: p.use_smooth = True
# the pale optic disc where the nerve meets the retina
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.95, depth=0.5)
disc = bpy.context.active_object; disc.name = 'disc'
disc.location = (10.05 * math.cos(math.radians(16)), 0, -10.05 * math.sin(math.radians(16)))
disc.rotation_euler = (0, math.radians(90 + 16), 0); disc.data.materials.append(M['nerve'])

# retinal blood vessels: they enter at the optic disc and arch above and below the fovea
def on_retina(u):
    u = Vector(u).normalized() * 10.06
    return (u.x, u.y, u.z)
def vessel(a, b, c, radius, n=28):
    a, b, c = Vector(a).normalized(), Vector(b).normalized(), Vector(c).normalized()
    pts = [on_retina((1 - t) ** 2 * a + 2 * (1 - t) * t * b + t ** 2 * c) for t in (i / n for i in range(n + 1))]
    return wire('vessel', pts, radius, M['vessel'])
D = (math.cos(math.radians(16)), 0.02, -math.sin(math.radians(16)))       # the optic disc
for sgn in (1, -1):
    off = -0.28 if sgn < 0 else 0.0
    vessel(D, (0.90, 0.20, 0.34 * sgn + off * 0.4), (0.70, 0.52, 0.50 * sgn), 0.085)      # main arcade round the macula
    vessel(D, (0.93, 0.12, 0.42 * sgn + off * 0.3), (0.50, 0.30, 0.82 * sgn), 0.075)      # toward the top or bottom
    vessel((0.86, 0.30, 0.42 * sgn), (0.80, 0.48, 0.30 * sgn), (0.82, 0.55, 0.14 * sgn), 0.04, 14)
    vessel((0.78, 0.40, 0.48 * sgn), (0.55, 0.62, 0.55 * sgn), (0.30, 0.80, 0.52 * sgn), 0.05, 18)
    vessel((0.72, 0.22, 0.66 * sgn), (0.45, 0.50, 0.75 * sgn), (0.10, 0.62, 0.78 * sgn), 0.045, 18)
vessel(D, (0.80, 0.50, -0.30), (0.35, 0.90, -0.25), 0.06)
# the fovea: a small darker spot on the visual axis
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.55, segments=32, ring_count=16, location=(10.06, 0, 0))
fovea = bpy.context.active_object; fovea.name = 'fovea'; fovea.scale = (0.08, 1, 1); fovea.data.materials.append(M['fovea'])
for p in fovea.data.polygons: p.use_smooth = True

# zonules: fine fibres from the ciliary body to the lens equator, on the half that is kept
zon = []
for i in range(46):
    phi = 2 + i * 176 / 45
    for (x0, r0, x1, r1) in ((-8.0, 5.33, -7.75, 4.72), (-7.7, 5.47, -7.4, 4.78), (-7.5, 5.58, -7.05, 4.72)):
        zon.append(wire('zonule', [around(x0, r0, phi), around(x1, r1, phi)], 0.014, M['zonule']))

# the cutter: everything toward the camera
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -30, 0)); cutter = bpy.context.active_object
cutter.scale = (80, 60, 80); cutter.hide_render = True; cutter.display_type = 'WIRE'
for ob in (lens, cornea): ob.visible_shadow = False
for ob in (sclera, cornea, choroid, retina, ciliary, iris, nerve, disc, fovea):
    es = ob.modifiers.new('split', 'EDGE_SPLIT'); es.split_angle = math.radians(42)
    bo = ob.modifiers.new('cut', 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = cutter
    try: bo.solver = 'EXACT'
    except Exception: pass

# ---------------------------------------------------------------- lens implants
def make_iol(tag, rings):
    parts = []
    # a biconvex optic 6 mm across, 1.1 thick at the centre and 0.2 at its edge, sitting where the lens was
    front = arc(2.25, 10.2, 180, 180 - math.degrees(math.asin(3.0 / 10.2)), 24)
    back = arc(-17.05, 10.2, math.degrees(math.asin(3.0 / 10.2)), 0, 24)
    optic = revolve('optic-' + tag, front + back, M['iol'])
    optic.visible_shadow = False
    parts.append(optic)
    # two curved support arms that hold it in the lens capsule
    for turn in (0, 180):
        pts = []
        for k in range(41):
            t = k / 40
            phi = turn + 62 + 118 * t
            r = 2.98 + 2.0 * (1 - (1 - t) ** 2.4)
            pts.append(around(-7.4 + 0.12 * math.sin(math.pi * t), r, phi))
        parts.append(wire('haptic-' + tag, pts, 0.075, M['haptic']))
    if rings:
        # the fine rings of a multifocal optic, standing just proud of its front surface
        for j in range(1, 10):
            r = 2.75 * math.sqrt(j / 9)
            x = 2.25 - math.sqrt(10.2 ** 2 - r ** 2) - 0.012
            bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.010, major_segments=96, minor_segments=8, location=(x, 0, 0), rotation=(0, math.radians(90), 0))
            t = bpy.context.active_object; t.name = 'ring-' + tag; t.data.materials.append(M['ring']); parts.append(t)
    return parts
iol_basic = make_iol('basic', False)
iol_premium = make_iol('premium', True)

# ---------------------------------------------------------------- PRK: the laser on the surface of the cornea
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=3.1, depth=17, location=(-12.3 - 8.5, 0, 0), rotation=(0, math.radians(90), 0))
beam = bpy.context.active_object; beam.name = 'beam'; beam.data.materials.append(M['beam'])
# treatment zone: a thin glowing cap on the corneal surface, 6.5 mm across
za = math.degrees(math.asin(3.25 / 7.86))
zone = revolve('zone', arc(-4.74, 7.86, 180, 180 - za, 24) + arc(-4.74, 7.80, 180 - za, 180, 24)[1:], M['zone'])
prk_parts = [beam, zone]

# ---------------------------------------------------------------- light, camera, world
def area(name, loc, energy, size, color=(1, 1, 1)):
    li = bpy.data.lights.new(name, 'AREA'); li.energy = energy; li.size = size; li.color = color
    ob = bpy.data.objects.new(name, li); col.objects.link(ob); ob.location = loc
    d = Vector((0, 0, 0)) - Vector(loc); ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return ob
area('key', (-26, -34, 30), 20000, 26)
area('fill', (22, -40, -6), 5000, 34, (0.75, 0.86, 1.0))
area('rim', (10, 30, 26), 16000, 20, (0.55, 0.75, 1.0))
area('front', (-40, -6, 2), 4000, 18)

cam_data = bpy.data.cameras.new('cam'); cam_data.lens = 46; cam_data.sensor_width = 36
cam = bpy.data.objects.new('cam', cam_data); col.objects.link(cam); scene.camera = cam
def aim(loc, target):
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()

world = bpy.data.worlds.new('w'); world.use_nodes = True; scene.world = world
bg = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs['Color'].default_value = (0.0036, 0.011, 0.045, 1.0); bg.inputs['Strength'].default_value = 1.0

scene.render.engine = 'CYCLES'
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 10; scene.cycles.transmission_bounces = 10; scene.cycles.transparent_max_bounces = 10
scene.cycles.caustics_reflective = False; scene.cycles.caustics_refractive = False
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
        try:
            prefs.compute_device_type = kind; prefs.get_devices()
            devs = [d for d in prefs.devices if d.type == kind]
            if devs:
                for d in prefs.devices: d.use = d.type == kind
                scene.cycles.device = 'GPU'; print('GPU:', kind, [d.name for d in devs]); break
        except Exception: continue
except Exception as e: print('CPU render', e)
scene.render.resolution_x = WIDTH; scene.render.resolution_y = int(WIDTH * 5 / 7); scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'JPEG'; scene.render.image_settings.quality = 90
try: scene.view_settings.view_transform = 'Standard'
except Exception: pass

def show(objs, on):
    for o in objs: o.hide_render = not on

WHOLE = ((-17, -47, 15), (0.6, 0, -0.6), 46)
CLOSE = ((-25, -24, 9), (-7.6, 0, -0.2), 62)
VIEW = {'basic': WHOLE, 'premium': WHOLE, 'natural': WHOLE, 'prk': ((-27, -44, 13), (-3.5, 0, -0.4), 46),
        'basic-close': CLOSE, 'premium-close': CLOSE, 'prk-close': ((-30, -22, 9), (-9.5, 0, -0.2), 62)}
for v in VARIANTS:
    kind = v.split('-')[0]
    show([lens], kind in ('prk', 'natural'))
    show(iol_basic, kind == 'basic'); show(iol_premium, kind == 'premium'); show(prk_parts, kind == 'prk')
    loc, target, cam_data.lens = VIEW[v]
    aim(loc, target)
    scene.render.filepath = os.path.join(OUT, f'eye3d-{v}.jpg')
    bpy.ops.render.render(write_still=True)
    print('rendered', v)
