import bpy, bmesh, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from mathutils import Vector


def field_material(kind):
    M = METALS[kind]
    m = bpy.data.materials.new('field_' + kind); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*M['color'], 1)
    b.inputs['Metallic'].default_value = 1
    b.inputs['Roughness'].default_value = M['field']
    # engine-turned (guilloche) radial sunburst on the field
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sep.inputs[0])
    at = nt.nodes.new('ShaderNodeMath'); at.operation = 'ARCTAN2'
    nt.links.new(sep.outputs['Y'], at.inputs[0]); nt.links.new(sep.outputs['X'], at.inputs[1])
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 90
    nt.links.new(at.outputs[0], mul.inputs[0])
    sn = nt.nodes.new('ShaderNodeMath'); sn.operation = 'SINE'; nt.links.new(mul.outputs[0], sn.inputs[0])
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.12; bump.inputs['Distance'].default_value = 0.002
    nt.links.new(sn.outputs[0], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m


def build_medal(kind, num, name='medal'):
    polish = mat_metal(name + '_polish', kind)
    field = field_material(kind)
    relief = mat_metal(name + '_relief', kind, rough=METALS[kind]['rough'] * 0.9)
    prof = [(0, 0.04), (0.45, 0.038), (0.72, 0.033), (0.745, 0.028), (0.765, 0.03), (0.79, 0.085), (0.88, 0.105),
            (0.95, 0.098), (0.99, 0.07), (1.0, 0.035), (1.0, -0.04), (0.98, -0.07), (0.9, -0.08), (0, -0.08)]
    disc = lathe(name + '_disc', prof, segs=220)
    disc.data.materials.append(polish); disc.data.materials.append(field)
    for p in disc.data.polygons:
        c = p.center
        if math.hypot(c.x, c.y) < 0.74 and c.z > 0: p.material_index = 1
    shade_auto(disc, 40)
    parts = [disc]
    # number
    t = text_obj(name + '_num', num, FONT_SANS, 0.78, 0.03, 0.009)
    t.location = (0, -0.04, 0.04 + 0.03)
    t.data.materials.append(relief); parts.append(t)
    # star
    bm = bmesh.new(); pts = []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5; r = 0.075 if i % 2 == 0 else 0.032
        pts.append(bm.verts.new((r * math.cos(a), r * math.sin(a), 0)))
    f = bm.faces.new(pts)
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in ext['geom']:
        if isinstance(v, bmesh.types.BMVert): v.co.z += 0.03
    me = bpy.data.meshes.new(name + '_star'); bm.to_mesh(me); bm.free()
    st = bpy.data.objects.new(name + '_star', me); link(st); st.location = (0, 0.5, 0.04)
    st.data.materials.append(relief); parts.append(st)
    # laurel branches
    R = 0.58
    for sd in (-1, 1):
        pts3 = []
        for q in range(9):
            dg = -90 + sd * (14 + q * 14)  # from bottom going up each side
            a = math.radians(dg)
            pts3.append((R * math.cos(a), R * math.sin(a), 0.05))
        stem = tube(name + '_stem%d' % sd, pts3, 0.012)
        stem.data.materials.append(relief); parts.append(stem)
        for i in range(8):
            dg = -90 + sd * (22 + i * 14.5); a = math.radians(dg)
            x, y = R * math.cos(a), R * math.sin(a)
            tang = a + sd * math.pi / 2          # direction of growth
            for k in (-1, 1):
                bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=1, location=(0, 0, 0))
                lf = bpy.context.active_object; lf.name = name + '_leaf'
                lf.scale = (0.034, 0.088, 0.018)
                ang = tang + k * math.radians(38) - math.pi / 2
                off = 0.07
                lf.location = (x + math.cos(ang + math.pi / 2) * off, y + math.sin(ang + math.pi / 2) * off, 0.05)
                lf.rotation_euler = (0, 0, ang)
                for p in lf.data.polygons: p.use_smooth = True
                lf.data.materials.append(relief); parts.append(lf)
    # bail (loop)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.1, minor_radius=0.03, major_segments=48, minor_segments=16,
                                     location=(0, 1.08, 0), rotation=(0, math.radians(90), 0))
    bail = bpy.context.active_object; bail.name = name + '_bail'
    for p in bail.data.polygons: p.use_smooth = True
    bail.data.materials.append(polish); parts.append(bail)
    root = bpy.data.objects.new(name, None); link(root)
    for p in parts: p.parent = root
    root.rotation_euler = (math.radians(90), 0, 0)
    return root


def ribbon_material(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.42
    b.inputs['Specular IOR Level'].default_value = 0.35
    b.inputs['Sheen Weight'].default_value = 0.15
    b.inputs['Sheen Tint'].default_value = (0.3, 0.8, 0.9, 1)
    uv = nt.nodes.new('ShaderNodeUVMap')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(uv.outputs['UV'], sep.inputs[0])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); cr = ramp.color_ramp; cr.interpolation = 'CONSTANT'
    teal = (0.0, 0.16, 0.26, 1); gold = (1.0, 0.66, 0.22, 1)
    cr.elements[0].color = teal; cr.elements[0].position = 0
    cr.elements[1].color = teal; cr.elements[1].position = 1.0
    for pos, col in [(0.15, gold), (0.22, teal), (0.78, gold), (0.85, teal)]:
        e = cr.elements.new(pos); e.color = col
    nt.links.new(sep.outputs['X'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    # gold stripes are metallic
    r2 = nt.nodes.new('ShaderNodeValToRGB'); c2 = r2.color_ramp; c2.interpolation = 'CONSTANT'
    c2.elements[0].color = (0, 0, 0, 1); c2.elements[1].position = 1.0; c2.elements[1].color = (0, 0, 0, 1)
    for pos, col in [(0.15, (1, 1, 1, 1)), (0.22, (0, 0, 0, 1)), (0.78, (1, 1, 1, 1)), (0.85, (0, 0, 0, 1))]:
        e = c2.elements.new(pos); e.color = col
    nt.links.new(sep.outputs['X'], r2.inputs['Fac'])
    nt.links.new(r2.outputs['Color'], b.inputs['Metallic'])
    # fine weave
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 400; wv.bands_direction = 'Y'
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.05
    nt.links.new(wv.outputs['Fac'], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m


def strap(name, bottom, top, width, ybulge, mat, nl=60, nw=12):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
    B = Vector(bottom); T = Vector(top)
    d = (T - B); L = d.length; dn = d.normalized()
    side = Vector((dn.z, 0, -dn.x)).normalized()
    grid = []
    for i in range(nl + 1):
        t = i / nl; c = B + d * t
        w = width * (0.86 + 0.14 * t)
        row = []
        for j in range(nw + 1):
            u = j / nw
            p = c + side * (u - 0.5) * w
            p.y += ybulge * math.sin(math.pi * t) + 0.02 * math.sin(math.pi * u)
            row.append((bm.verts.new(p), (u, t)))
        grid.append(row)
    for i in range(nl):
        for j in range(nw):
            f = bm.faces.new((grid[i][j][0], grid[i][j + 1][0], grid[i + 1][j + 1][0], grid[i + 1][j][0]))
            for lp, (vv, uvv) in zip(f.loops, [grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]]):
                lp[uvl].uv = uvv
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); link(o)
    sol = o.modifiers.new('s', 'SOLIDIFY'); sol.thickness = 0.012
    o.data.materials.append(mat)
    return o


def build_ribbon(cx=0.0, cz=0.0, scale=1.0, height=2.6):
    m = ribbon_material('ribbon')
    z0 = cz + 1.08 * scale
    a = strap('strapL', (cx - 0.03 * scale, 0.05 * scale, z0 - 0.02 * scale), (cx - 0.78 * scale, 0.12 * scale, z0 + height * scale), 0.40 * scale, -0.05 * scale, m)
    b = strap('strapR', (cx + 0.03 * scale, -0.03 * scale, z0 - 0.02 * scale), (cx + 0.78 * scale, 0.04 * scale, z0 + height * scale), 0.40 * scale, -0.07 * scale, m)
    return a, b


def studio():
    world(0.9, rot=math.radians(30))
    area_light('key', (-3, -5, 4), (math.radians(55), 0, math.radians(-30)), 4, 900, (1, 0.97, 0.92))
    area_light('fill', (4, -4, 1), (math.radians(75), 0, math.radians(45)), 5, 300, (0.9, 0.95, 1))
    area_light('rim', (0, 3, 5), (math.radians(-35), 0, 0), 3, 500)


if __name__ == '__main__':
    kind = sys.argv[sys.argv.index('--') + 1]; num = sys.argv[sys.argv.index('--') + 2]; out = sys.argv[sys.argv.index('--') + 3]
    reset(); studio()
    build_medal(kind, num); build_ribbon()
    shadow_catcher(size=30, rot=(math.radians(90), 0, 0), loc=(0, 0.3, 0))
    camera((0, -14, 0.9), (0, 0, 0.9), lens=90)
    bpy.context.scene.cycles.samples = int(sys.argv[sys.argv.index('--') + 4]) if len(sys.argv) > sys.argv.index('--') + 4 else 96
    render(out, 900, 1200)
