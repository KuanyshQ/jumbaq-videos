"""Full certificate as a top-down (flat-lay) 3D scene. Units: centimetres, origin = page centre.
usage: python scene.py -- PLACE(1|2|3) OUT.png SPP SCALE_PERCENT"""
import bpy, bmesh, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from medal import build_medal, field_material
from trophy import build_cup
from mathutils import Vector, Matrix

PW, PH = 29.7, 21.0
FONT_CYR = ROOT + '/node_modules/@fontsource/cormorant-garamond/files/cormorant-garamond-cyrillic-700-normal.woff'
FLAG_PNG = ROOT + '/r/flag_tex.png'
ORN = ROOT + '/r/orn.png'


def gold_mat(name='gold', rough=0.17):
    return mat_metal(name, 'gold', rough=rough)


def paper():
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); p = bpy.context.active_object
    p.scale = (PW * 1.2, PH * 1.2, 1); p.name = 'paper'
    m = bpy.data.materials.new('paper'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.97, 0.90, 0.76, 1)
    b.inputs['Roughness'].default_value = 0.85
    # fibre texture + soft embossed rosette watermark in the centre
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 900; nz.inputs['Detail'].default_value = 4
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Location'].default_value = (0.5, 0.5 + 0.2 / 13, 0); mp.inputs['Scale'].default_value = (1 / 13, 1 / 13, 1)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    # Object coords on the scaled plane are in local units -> use Generated instead
    gen = nt.nodes.new('ShaderNodeVectorMath'); gen.operation = 'MULTIPLY'; gen.inputs[1].default_value = (PW * 1.2, PH * 1.2, 1)
    off = nt.nodes.new('ShaderNodeVectorMath'); off.operation = 'SUBTRACT'; off.inputs[1].default_value = (PW * 0.6, PH * 0.6, 0)
    nt.links.new(tc.outputs['Generated'], gen.inputs[0]); nt.links.new(gen.outputs[0], off.inputs[0])
    nt.links.new(off.outputs[0], mp.inputs['Vector'])
    img = nt.nodes.new('ShaderNodeTexImage'); img.image = bpy.data.images.load(ORN); img.extension = 'CLIP'
    img.image.colorspace_settings.name = 'Non-Color'
    nt.links.new(mp.outputs['Vector'], img.inputs['Vector'])
    mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MULTIPLY_ADD'; mx.inputs[1].default_value = 0.25
    nt.links.new(nz.outputs['Fac'], mx.inputs[0]); nt.links.new(img.outputs['Color'], mx.inputs[2])
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.22; bump.inputs['Distance'].default_value = 0.01
    nt.links.new(mx.outputs[0], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    # very light warm vignette
    p.data.materials.append(m)
    return p


def bar(x0, y0, x1, y1, h, mat, bevel=0.01):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, h / 2))
    o = bpy.context.active_object; o.scale = (abs(x1 - x0), abs(y1 - y0), h)
    bv = o.modifiers.new('b', 'BEVEL'); bv.width = bevel; bv.segments = 3
    o.data.materials.append(mat)
    for f in o.data.polygons: f.use_smooth = True
    return o


def rect_frame(inset, width, h, mat, bevel=0.01):
    x0, x1 = -PW / 2 + inset, PW / 2 - inset
    y0, y1 = -PH / 2 + inset, PH / 2 - inset
    bar(x0, y1 - width, x1, y1, h, mat, bevel); bar(x0, y0, x1, y0 + width, h, mat, bevel)
    bar(x0, y0 + width, x0 + width, y1 - width, h, mat, bevel); bar(x1 - width, y0 + width, x1, y1 - width, h, mat, bevel)


def import_svg(path, size, extrude, bevel, mat):
    before = set(bpy.data.objects)
    bpy.ops.import_curve.svg(filepath=path)
    new = [o for o in bpy.data.objects if o not in before and o.type == 'CURVE']
    for o in new:
        o.data.extrude = extrude; o.data.bevel_depth = bevel; o.data.bevel_resolution = 3
        o.data.materials.clear(); o.data.materials.append(mat)
    bpy.ops.object.select_all(action='DESELECT')
    for o in new: o.select_set(True)
    bpy.context.view_layer.objects.active = new[0]
    bpy.ops.object.convert(target='MESH')
    bpy.ops.object.join()
    o = bpy.context.active_object
    bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
    d = max(o.dimensions.x, o.dimensions.y); s = size / d
    o.scale = (s, s, s)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for f in o.data.polygons: f.use_smooth = True
    shade_auto(o, 40)
    return o


def corners(mat):
    src = import_svg(ROOT + '/r/corner.svg', 4.3, 0.0006, 0.0002, mat)
    # svg corner is at its top-left; after import Y is flipped (svg y down -> blender y up), so the corner sits at (-w/2, +h/2)
    w = src.dimensions.x; h = src.dimensions.y
    inset = 1.25
    out = []
    for sx, sy in [(1, 1), (-1, 1), (1, -1), (-1, -1)]:
        o = src.copy(); o.data = src.data.copy(); link(o)
        o.scale = (sx, sy, 1)
        o.location = (sx * (-PW / 2 + inset + w / 2), sy * (PH / 2 - inset - h / 2), 0.035)
        out.append(o)
    bpy.data.objects.remove(src)
    for o in out:
        if o.scale.x * o.scale.y < 0:   # mirrored once -> fix normals
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
            bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
            bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.reverse_faces(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    return out


def frame():
    g = gold_mat('frame_gold', 0.16)
    enamel = mat_principled('enamel', (0.0, 0.20, 0.27), rough=0.18, coat=1.0)
    enamel.node_tree.nodes['Principled BSDF'].inputs['Coat Roughness'].default_value = 0.04
    rect_frame(0.45, 0.07, 0.05, g)
    rect_frame(0.52, 0.42, 0.035, enamel, 0.004)
    rect_frame(0.94, 0.07, 0.05, g)
    rect_frame(1.12, 0.025, 0.03, g, 0.005)
    corners(g)
    mid = import_svg(ROOT + '/r/mid.svg', 4.6, 0.0006, 0.0002, g)
    mid.location = (0, -PH / 2 + 1.55, 0.03)


def satin(name, base, gold_edges=True, sheen=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.33; b.inputs['Sheen Weight'].default_value = sheen
    b.inputs['Sheen Tint'].default_value = (0.6, 0.9, 1.0, 1); b.inputs['Specular IOR Level'].default_value = 0.45
    b.inputs['Anisotropic'].default_value = 0.6
    uv = nt.nodes.new('ShaderNodeUVMap'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(uv.outputs['UV'], sep.inputs[0])
    tng = nt.nodes.new('ShaderNodeTangent'); tng.direction_type = 'UV_MAP'
    nt.links.new(tng.outputs['Tangent'], b.inputs['Tangent'])
    if gold_edges:
        r = nt.nodes.new('ShaderNodeValToRGB'); cr = r.color_ramp; cr.interpolation = 'CONSTANT'
        gold = (1.0, 0.64, 0.2, 1)
        cr.elements[0].color = gold; cr.elements[1].position = 1.0; cr.elements[1].color = gold
        for pos, col in [(0.06, (*base, 1)), (0.94, gold)]:
            e = cr.elements.new(pos); e.color = col
        nt.links.new(sep.outputs['X'], r.inputs['Fac']); nt.links.new(r.outputs['Color'], b.inputs['Base Color'])
        r2 = nt.nodes.new('ShaderNodeValToRGB'); c2 = r2.color_ramp; c2.interpolation = 'CONSTANT'
        c2.elements[0].color = (1, 1, 1, 1); c2.elements[1].position = 1.0; c2.elements[1].color = (1, 1, 1, 1)
        for pos, col in [(0.06, (0, 0, 0, 1)), (0.94, (1, 1, 1, 1))]:
            e = c2.elements.new(pos); e.color = col
        nt.links.new(sep.outputs['X'], r2.inputs['Fac']); nt.links.new(r2.outputs['Color'], b.inputs['Metallic'])
    else:
        b.inputs['Base Color'].default_value = (*base, 1)
    return m


def band(name, path_pts, width, mat, lift=0.25, folds=3.0, twist=0.0, n=220, nw=16, z0=0.06):
    """smooth fabric band following a Catmull-Rom path in XY, with folds (z waves) and optional twist"""
    P = [Vector(p) for p in path_pts]
    def cr(t):
        k = t * (len(P) - 1); i = min(int(k), len(P) - 2); u = k - i
        p0 = P[max(i - 1, 0)]; p1 = P[i]; p2 = P[i + 1]; p3 = P[min(i + 2, len(P) - 1)]
        return 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
    rows = []
    for i in range(n + 1):
        t = i / n; c = cr(t); d = (cr(min(t + 1e-3, 1)) - cr(max(t - 1e-3, 0))).normalized()
        nrm = Vector((-d.y, d.x, 0))
        ang = twist * math.sin(math.pi * t * folds)
        row = []
        for j in range(nw + 1):
            u = j / nw - 0.5
            off = nrm * (u * width * math.cos(ang))
            z = z0 + lift * (0.5 + 0.5 * math.sin(2 * math.pi * folds * t)) + u * width * math.sin(ang)
            z += 0.04 * math.sin(math.pi * (j / nw)) * 2
            row.append((bm.verts.new((c.x + off.x, c.y + off.y, z)), (j / nw, t * 10)))
        rows.append(row)
    for i in range(n):
        for j in range(nw):
            f = bm.faces.new((rows[i][j][0], rows[i][j + 1][0], rows[i + 1][j + 1][0], rows[i + 1][j][0]))
            for lp, (v, uv) in zip(f.loops, [rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]]):
                lp[uvl].uv = uv
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); link(o)
    s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = 0.015
    sub = o.modifiers.new('sub', 'SUBSURF'); sub.levels = 1; sub.render_levels = 1
    o.data.materials.append(mat)
    return o


def silks():
    teal = satin('silkTeal', (0.0, 0.30, 0.42))
    sky = satin('silkSky', (0.12, 0.55, 0.72), gold_edges=False, sheen=0.6)
    goldsat = mat_metal('goldsilk', 'gold', rough=0.28)
    L, B, R, T = -PW / 2, -PH / 2, PW / 2, PH / 2
    # bottom-left sweep
    band('bl1', [(L - 1.5, B + 5.4), (L + 2.5, B + 3.4), (L + 6.5, B + 1.6), (L + 11, B - 1.0)], 2.1, teal, lift=0.5, folds=1.7, twist=0.9, z0=0.1)
    band('bl2', [(L - 1.5, B + 3.6), (L + 3.0, B + 2.0), (L + 7.5, B - 0.4)], 1.3, sky, lift=0.35, folds=1.3, twist=1.0, z0=0.06)
    band('bl3', [(L - 1.5, B + 6.6), (L + 2.0, B + 4.6), (L + 5.5, B + 3.0), (L + 10, B + 0.6), (L + 13.5, B - 1.2)], 0.22, goldsat, lift=0.3, folds=1.4, twist=0.0, z0=0.14)
    # top-right sweep
    band('tr1', [(R + 1.5, T - 5.0), (R - 2.5, T - 3.2), (R - 6.5, T - 1.4), (R - 11, T + 1.0)], 2.1, teal, lift=0.5, folds=1.7, twist=0.9, z0=0.1)
    band('tr2', [(R + 1.5, T - 3.3), (R - 3.0, T - 1.8), (R - 7.5, T + 0.4)], 1.3, sky, lift=0.35, folds=1.3, twist=1.0, z0=0.06)
    band('tr3', [(R + 1.5, T - 6.3), (R - 2.0, T - 4.4), (R - 5.5, T - 2.8), (R - 10, T - 0.4), (R - 13.5, T + 1.2)], 0.22, goldsat, lift=0.3, folds=1.4, z0=0.14)


def flag():
    fw, fh = 6.2, 3.1
    x0, ytop = -PW / 2 + 2.05, PH / 2 - 1.75
    nx, ny = 160, 80
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new(); grid = []
    for i in range(nx + 1):
        u = i / nx; col = []
        for j in range(ny + 1):
            v = j / ny
            ph = 2 * math.pi * (u * 1.25) + 0.4
            z = 0.55 + 0.38 * math.sin(ph) * u ** 0.8 + 0.08 * math.sin(2.3 * ph + v * 2) * u
            x = x0 + u * fw - 0.06 * fw * (1 - math.cos(ph)) * u * 0.5
            y = ytop - v * fh * (1 - 0.03 * u) - 0.05 * u * fh * math.sin(ph * 0.5)
            col.append((bm.verts.new((x, y, z)), (u, 1 - v)))
        grid.append(col)
    for i in range(nx):
        for j in range(ny):
            f = bm.faces.new((grid[i][j][0], grid[i][j + 1][0], grid[i + 1][j + 1][0], grid[i + 1][j][0]))
            for lp, (v, uv) in zip(f.loops, [grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]]):
                lp[uvl].uv = uv
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('flag'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new('flag', me); link(o)
    m = bpy.data.materials.new('flagmat'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    img = nt.nodes.new('ShaderNodeTexImage'); img.image = bpy.data.images.load(FLAG_PNG)
    nt.links.new(img.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.45; b.inputs['Sheen Weight'].default_value = 0.4
    b.inputs['Sheen Tint'].default_value = (1, 1, 1, 1); b.inputs['Specular IOR Level'].default_value = 0.4
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 900
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.04
    nt.links.new(wv.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    o.data.materials.append(m)
    # pole (lying on the page, flag attached at its upper part) + finial
    pg = gold_mat('pole', 0.15)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.09, depth=7.3, location=(x0 - 0.06, ytop - 3.3, 0.58), vertices=48)
    pole = bpy.context.active_object; pole.rotation_euler = (math.radians(90), 0, 0)
    for f in pole.data.polygons: f.use_smooth = True
    pole.data.materials.append(pg)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.2, location=(x0 - 0.06, ytop + 0.55, 0.58), segments=48, ring_count=24)
    s = bpy.context.active_object; [setattr(f, 'use_smooth', True) for f in s.data.polygons]; s.data.materials.append(pg)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.14, depth=0.12, location=(x0 - 0.06, ytop + 0.3, 0.58), vertices=48)
    c = bpy.context.active_object; c.rotation_euler = (math.radians(90), 0, 0); c.data.materials.append(pg)


def gold_text(body, font, size, spacing, loc, extrude=0.05, bevel=0.012, mat=None, align='CENTER'):
    o = text_obj('t_' + body, body, font, size, extrude, bevel, align)
    o.data.space_character = spacing
    o.location = (loc[0], loc[1], extrude + bevel)
    o.data.materials.append(mat)
    return o


def title(g):
    gold_text('СЕРТИФИКАТ', FONT_CYR, 1.62, 1.32, (0, 5.15), 0.04, 0.012, g)


def rank_banner(place):
    teal = satin('banner', (0.0, 0.27, 0.38))
    dark = satin('bannerTail', (0.0, 0.17, 0.25))
    yc = 0.35; L = 7.6
    band('banner', [(-L, yc), (0, yc + 0.02), (L, yc)], 1.55, teal, lift=0.05, folds=1.0, twist=0.0, z0=0.18)
    for sd in (-1, 1):
        # tails tucked behind the banner ends with a V notch
        bm = bmesh.new()
        x1, x2, x3 = sd * (L - 0.9), sd * (L + 1.45), sd * (L + 0.85)
        pts = [(x1, yc + 0.55), (x2, yc + 0.55), (x3, yc - 0.05), (x2, yc - 0.65), (x1, yc - 0.65)]
        vs = [bm.verts.new((x, y - 0.18, 0.06)) for x, y in pts]
        f = bm.faces.new(vs if sd > 0 else vs[::-1])
        me = bpy.data.meshes.new('tail'); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new('tail', me); link(o)
        sol = o.modifiers.new('s', 'SOLIDIFY'); sol.thickness = 0.02
        uvo = o.data.uv_layers.new()
        o.data.materials.append(dark)
    g = gold_mat('rankgold', 0.15)
    numeral = ['I', 'II', 'III'][place - 1]
    a = gold_text(numeral + '-', FONT_SERIF, 1.05, 1.15, (0, yc - 0.0), 0.035, 0.01, g, align='LEFT')
    b = gold_text('ОРЫНМЕН', FONT_CYR, 1.05, 1.15, (0, yc), 0.035, 0.01, g, align='LEFT')
    bpy.context.view_layer.update()
    wa, wb = a.dimensions.x, b.dimensions.x
    tot = wa + 0.16 + wb
    a.location.x = -tot / 2; b.location.x = -tot / 2 + wa + 0.16
    for o in (a, b): o.location.y = yc + 0.02; o.location.z = 0.42
    # gold hairlines on the banner
    for dy in (0.58, -0.58):
        bar(-L + 0.4, yc + dy - 0.02, L - 0.4, yc + dy + 0.02, 0.012, g, 0.004).location.z = 0.33


def awards(place):
    AX, AY = 11.15, -1.15
    if place == 1:
        before = set(bpy.data.objects)
        build_cup()
        cup_objs = [o for o in bpy.data.objects if o not in before]
        root = bpy.data.objects.new('cupRoot', None); link(root)
        for o in cup_objs:
            if o.parent is None: o.parent = root
        root.rotation_euler = (math.radians(-90), 0, 0)
        root.scale = (1.55, 1.55, 1.55)
        root.location = (AX + 0.1, AY - 0.2, 1.1 * 1.55)
        md = build_medal('gold', '1', 'gm'); md.rotation_euler = (0, 0, math.radians(24))
        md.scale = (1.2, 1.2, 1.2); md.location = (AX - 1.0, AY - 4.35, 0.1)
        short_ribbon(md.location, 1.2, math.radians(24))
    else:
        kind = 'silver' if place == 2 else 'bronze'
        md = build_medal(kind, str(place), 'm'); md.rotation_euler = (0, 0, math.radians(-6))
        md.scale = (1.9, 1.9, 1.9); md.location = (AX, AY - 1.6, 0.17)
        short_ribbon(md.location, 1.9, math.radians(-6))


def short_ribbon(c, s, rot):
    from medal import ribbon_material
    m = ribbon_material('rib')
    bail = Vector((0, 1.08 * s, 0)); R = Matrix.Rotation(rot, 3, 'Z'); b = Vector(c) + R @ bail
    for sd, w in ((-1, 0.0), (1, 0.03)):
        top = Vector(c) + R @ Vector((sd * 1.0 * s, 2.5 * s, 0))
        P = [(b.x + sd * 0.04 * s, b.y), ((b.x + top.x) / 2 + sd * 0.1 * s, (b.y + top.y) / 2), (top.x, top.y)]
        o = band('rib%d' % sd, P, 0.42 * s, m, lift=0.03 * s, folds=0.5, z0=0.05 + w)
        # V-cut end: trim with a boolean wedge
        bpy.ops.mesh.primitive_cube_add(size=1, location=(top.x, top.y + 0.2 * s, 0.2))
        cut = bpy.context.active_object; cut.scale = (0.8 * s, 0.8 * s, 2); cut.rotation_euler = (0, 0, math.radians(45))
        bo = o.modifiers.new('cut', 'BOOLEAN'); bo.object = cut; bo.operation = 'DIFFERENCE'
        cut.hide_render = True; cut.hide_viewport = True


def lights():
    world(0.55, rot=math.radians(200))
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.2; sun.angle = math.radians(22); sun.color = (1.0, 0.97, 0.92)
    so = bpy.data.objects.new('sun', sun); link(so)
    so.rotation_euler = (math.radians(16), math.radians(-14), math.radians(0))
    area_light('soft', (-20, 18, 40), (math.radians(-25), math.radians(-25), 0), 30, 3500, (1, 0.98, 0.95))
    # overhead soft-box: what flat gold reflects towards the camera
    area_light('top', (-6, 6, 30), (0, 0, 0), 22, 1800, (1, 0.97, 0.9))


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    place = int(a[0]); out = a[1]; spp = int(a[2]); pct = int(a[3])
    sc = reset(); sc.render.film_transparent = False
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    sc.view_settings.exposure = -0.42
    lights(); paper(); frame()
    g = gold_mat('titlegold', 0.14)
    title(g); rank_banner(place); silks(); flag(); awards(place)
    cam = camera((0, 0, 60), (0, 0, 0), ortho=PW)
    cam.rotation_euler = (0, 0, 0)
    sc.cycles.samples = spp
    sc.render.resolution_percentage = pct
    sc.render.resolution_x = 3508; sc.render.resolution_y = 2480
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
