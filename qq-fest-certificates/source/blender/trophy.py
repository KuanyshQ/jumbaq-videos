import bpy, bmesh, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from medal import build_medal, ribbon_material, strap, studio
from mathutils import Vector

ORN = ROOT + '/r/orn.png'


def cup_material():
    m = mat_metal('cupgold', 'gold', rough=0.13)
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    # project the ornament along -Y onto the bowl front: (x,z) -> (u,v)
    mp.inputs['Location'].default_value = (0.5, 0.5, 0)
    mp.inputs['Rotation'].default_value = (math.radians(-90), 0, 0)
    mp.inputs['Scale'].default_value = (1 / 1.05, 1 / 1.05, 1)
    sub = nt.nodes.new('ShaderNodeVectorMath'); sub.operation = 'SUBTRACT'; sub.inputs[1].default_value = (0, 0, 2.25)
    nt.links.new(tc.outputs['Object'], sub.inputs[0])
    nt.links.new(sub.outputs[0], mp.inputs['Vector'])
    img = nt.nodes.new('ShaderNodeTexImage'); img.image = bpy.data.images.load(ORN); img.extension = 'CLIP'
    img.image.colorspace_settings.name = 'Non-Color'
    nt.links.new(mp.outputs['Vector'], img.inputs['Vector'])
    # only on the front half (y<0)
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sep.inputs[0])
    lt = nt.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0
    nt.links.new(sep.outputs['Y'], lt.inputs[0])
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    nt.links.new(img.outputs['Color'], mul.inputs[0]); nt.links.new(lt.outputs[0], mul.inputs[1])
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.9; bump.inputs['Distance'].default_value = 0.03
    nt.links.new(mul.outputs[0], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    # slightly satin finish inside the ornament for contrast
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.12; mr.inputs['To Max'].default_value = 0.30
    nt.links.new(mul.outputs[0], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], b.inputs['Roughness'])
    return m


def build_cup():
    gold = cup_material(); gold2 = mat_metal('gold2', 'gold', rough=0.14)
    prof = [(0, 0), (0.86, 0), (0.9, 0.03), (0.9, 0.1), (0.84, 0.14), (0.66, 0.2), (0.46, 0.3), (0.31, 0.45), (0.22, 0.6),
            (0.17, 0.76), (0.16, 0.9), (0.22, 0.95), (0.29, 1.02), (0.3, 1.06), (0.26, 1.12), (0.17, 1.18), (0.15, 1.3),
            (0.19, 1.38), (0.36, 1.46), (0.6, 1.6), (0.8, 1.84), (0.92, 2.2), (0.975, 2.5), (1.0, 2.53), (1.0, 2.57),
            (0.985, 2.6), (1.0, 2.95), (1.075, 3.0), (1.085, 3.04), (1.06, 3.07), (1.02, 3.06), (0.975, 3.0),
            (0.94, 2.6), (0.87, 2.2), (0.73, 1.86), (0.52, 1.63), (0.27, 1.54), (0, 1.51)]
    c = lathe('cup', prof, segs=240); c.data.materials.append(gold); shade_auto(c, 50)
    for sd in (-1, 1):
        h = tube('handle%d' % sd, [(sd * 0.95, 0, 2.78), (sd * 1.5, 0, 2.8), (sd * 1.62, 0, 2.3), (sd * 1.3, 0, 1.86), (sd * 0.8, 0, 1.82)], 0.07)
        h.data.materials.append(gold2)
    # plinth: teal lacquer with gold trims
    lac = mat_principled('lacquer', (0.0, 0.16, 0.22), rough=0.25, coat=1.0)
    lac.node_tree.nodes['Principled BSDF'].inputs['Coat Roughness'].default_value = 0.05
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -0.36)); p = bpy.context.active_object
    p.scale = (2.0, 1.5, 0.62); bv = p.modifiers.new('b', 'BEVEL'); bv.width = 0.03; bv.segments = 4
    p.data.materials.append(lac); [setattr(f, 'use_smooth', True) for f in p.data.polygons]
    for z, sx, sy, sz in [(-0.03, 2.06, 1.56, 0.06), (-0.69, 2.12, 1.62, 0.07)]:
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, z)); t = bpy.context.active_object
        t.scale = (sx, sy, sz); bv = t.modifiers.new('b', 'BEVEL'); bv.width = 0.015; bv.segments = 3
        t.data.materials.append(gold2)
    # front plate with roman numeral
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -0.76, -0.36)); pl = bpy.context.active_object
    pl.scale = (0.9, 0.03, 0.34); bv = pl.modifiers.new('b', 'BEVEL'); bv.width = 0.012; bv.segments = 3
    pl.data.materials.append(mat_metal('plate', 'gold', rough=0.22))
    t = text_obj('plateI', 'I', FONT_SERIF, 0.3, 0.012, 0.003)
    t.rotation_euler = (math.radians(90), 0, 0); t.location = (0, -0.785, -0.37)
    t.data.materials.append(mat_metal('plateTxt', 'gold', rough=0.12))
    tdark = mat_principled('engr', (0.12, 0.07, 0.01), rough=0.5)
    t.data.materials.clear(); t.data.materials.append(tdark)


if __name__ == '__main__':
    out = sys.argv[sys.argv.index('--') + 1]; spp = int(sys.argv[sys.argv.index('--') + 2])
    reset(); studio()
    build_cup()
    # gold medal hanging from the right handle
    md = build_medal('gold', '1', 'gm'); md.scale = (0.42, 0.42, 0.42)
    md.location = (1.42, -0.32, 1.02)
    md.rotation_euler = (math.radians(90), 0, math.radians(-12))
    rm = ribbon_material('rib')
    bz = 1.02 + 1.08 * 0.42
    strap('sA', (1.40, -0.30, bz), (1.50, -0.12, 2.86), 0.17, -0.03, rm)
    strap('sB', (1.44, -0.34, bz), (1.70, -0.02, 2.74), 0.17, -0.05, rm)
    shadow_catcher(size=40, loc=(0, 0, -0.725))
    camera((1.0, -15.5, 3.2), (0.18, 0, 1.15), lens=85)
    bpy.context.scene.cycles.samples = spp
    render(out, 1100, 1200)
