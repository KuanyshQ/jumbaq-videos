import bpy, bmesh, math, os
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONT_SERIF = ROOT + '/node_modules/@fontsource/cormorant-garamond/files/cormorant-garamond-latin-700-normal.woff'
FONT_SANS = ROOT + '/node_modules/@fontsource/montserrat/files/montserrat-latin-700-normal.woff'
HDRI = ROOT + '/hdri/studio.hdr'

METALS = {
    'gold':   dict(color=(1.0, 0.71, 0.29), rough=0.16, field=0.32),
    'silver': dict(color=(0.93, 0.93, 0.95), rough=0.13, field=0.30),
    'bronze': dict(color=(0.78, 0.43, 0.24), rough=0.20, field=0.36),
}


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 160
    sc.cycles.use_denoising = True
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    sc.render.image_settings.color_depth = '16'
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.cycles.max_bounces = 8
    sc.cycles.glossy_bounces = 6
    sc.cycles.transparent_max_bounces = 8
    return sc


def world(strength=1.0, rot=0.0):
    w = bpy.data.worlds.new('W'); bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (0, 0, rot)
    env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(HDRI)
    bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = strength
    out = nt.nodes.new('ShaderNodeOutputWorld')
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
    nt.links.new(env.outputs['Color'], bg.inputs['Color'])
    nt.links.new(bg.outputs['Background'], out.inputs['Surface'])


def area_light(name, loc, rot, size, energy, color=(1, 1, 1)):
    d = bpy.data.lights.new(name, 'AREA'); d.size = size; d.energy = energy; d.color = color
    o = bpy.data.objects.new(name, d); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot
    return o


def camera(loc, look_at, lens=100, ortho=None):
    c = bpy.data.cameras.new('Cam'); c.lens = lens
    if ortho: c.type = 'ORTHO'; c.ortho_scale = ortho
    o = bpy.data.objects.new('Cam', c); bpy.context.collection.objects.link(o)
    o.location = loc
    d = Vector(look_at) - Vector(loc)
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = o
    return o


def mat_metal(name, kind, rough=None, bump_img=None, bump_strength=0.0, aniso=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    M = METALS[kind]
    b.inputs['Base Color'].default_value = (*M['color'], 1)
    b.inputs['Metallic'].default_value = 1.0
    b.inputs['Roughness'].default_value = M['rough'] if rough is None else rough
    if aniso:
        b.inputs['Anisotropic'].default_value = aniso
    # subtle micro-variation in roughness
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 60
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['To Min'].default_value = (M['rough'] if rough is None else rough) * 0.8
    mr.inputs['To Max'].default_value = (M['rough'] if rough is None else rough) * 1.25
    nt.links.new(nz.outputs['Fac'], mr.inputs['Value'])
    nt.links.new(mr.outputs['Result'], b.inputs['Roughness'])
    return m


def mat_principled(name, color, rough=0.3, metallic=0.0, coat=0.0, sheen=0.0, spec=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metallic
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Sheen Weight'].default_value = sheen
    return m


def link(o):
    bpy.context.collection.objects.link(o); return o


def lathe(name, prof, segs=160, smooth=True):
    """prof: list of (r, z); revolve around Z"""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    rings = []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        ring = []
        for (r, z) in prof:
            ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
        rings.append(ring)
    n = len(prof)
    for i in range(segs):
        A = rings[i]; B = rings[(i + 1) % segs]
        for j in range(n - 1):
            if prof[j][0] < 1e-6 and prof[j + 1][0] < 1e-6: continue
            bm.faces.new((A[j], B[j], B[j + 1], A[j + 1]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); link(o)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return o


def shade_auto(o, angle=35):
    try:
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.object.shade_auto_smooth(angle=math.radians(angle))
        o.select_set(False)
    except Exception as e:
        print('autosmooth fail', e)


def text_obj(name, s, font, size, extrude, bevel, align='CENTER'):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = s
    cu.font = bpy.data.fonts.load(font)
    cu.size = size; cu.extrude = extrude; cu.bevel_depth = bevel; cu.bevel_resolution = 4
    cu.align_x = align; cu.align_y = 'CENTER'
    o = bpy.data.objects.new(name, cu); link(o)
    return o


def tube(name, pts, radius, res=24):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = radius; cu.bevel_resolution = 8; cu.resolution_u = res
    cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for p, c in zip(sp.bezier_points, pts):
        p.co = c; p.handle_left_type = p.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(name, cu); link(o)
    return o


def shadow_catcher(z=0.0, size=40, rot=(0, 0, 0), loc=None):
    bpy.ops.mesh.primitive_plane_add(size=size, location=loc or (0, 0, z), rotation=rot)
    p = bpy.context.active_object; p.is_shadow_catcher = True
    p.data.materials.append(mat_principled('catch', (1, 1, 1), 0.8))
    return p


def render(path, w, h):
    sc = bpy.context.scene
    sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
