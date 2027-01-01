import bpy
import math
import os

ASSETS_DIR = '/Users/elonseibot/Projects/kniffel/assets'
os.makedirs(ASSETS_DIR, exist_ok=True)


def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_rgba(hexstr):
    h = hexstr.lstrip('#')
    r, g, b = (int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4))
    return (srgb_to_linear(r), srgb_to_linear(g), srgb_to_linear(b), 1.0)


def make_material(name, hexcolor, metallic=0.0, roughness=0.5):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = hex_rgba(hexcolor)
    bsdf.inputs['Metallic'].default_value = metallic
    bsdf.inputs['Roughness'].default_value = roughness
    mat.diffuse_color = hex_rgba(hexcolor)
    return mat


# ---------- Clean scene ----------
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# ---------- Rounded die with per-face atlas UVs ----------
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0))
die = bpy.context.active_object
die.name = 'Die'

bevel = die.modifiers.new(name='Bevel', type='BEVEL')
bevel.width = 0.085
bevel.segments = 4
bevel.limit_method = 'ANGLE'
bevel.angle_limit = math.radians(30)
bpy.context.view_layer.objects.active = die
bpy.ops.object.modifier_apply(modifier=bevel.name)

die_mat = make_material('DieFace', '#fffdf7', metallic=0.0, roughness=0.32)
die.data.materials.append(die_mat)

mesh = die.data
uv_layer = mesh.uv_layers.active.data if mesh.uv_layers.active else mesh.uv_layers.new(name='UVMap').data

# glTF conversion: Blender +X -> glTF +X, +Z -> glTF +Y, -Y -> glTF +Z
# Face values mapped to glTF axes: +X=1, -X=6, +Y=2, -Y=5, +Z=3, -Z=4
for poly in mesh.polygons:
    n = poly.normal
    ax = max(range(3), key=lambda i: abs(n[i]))
    if ax == 0:  # X faces
        value = 1 if n.x > 0 else 6
        a, b = 1, 2
        sign_u = 1 if n.x > 0 else -1
    elif ax == 1:  # Blender Y faces -> glTF Z faces
        value = 4 if n.y > 0 else 3
        a, b = 0, 2
        sign_u = -1 if n.y > 0 else 1
    else:  # Blender Z faces -> glTF Y faces
        value = 2 if n.z > 0 else 5
        a, b = 0, 1
        sign_u = 1 if n.z > 0 else -1

    col = (value - 1) % 3
    row = (value - 1) // 3  # 0 = top row values 1-3, 1 = bottom row values 4-6

    for li in poly.loop_indices:
        co = mesh.vertices[mesh.loops[li].vertex_index].co
        u_raw = max(0.0, min(1.0, co[a] * sign_u + 0.5))
        v_raw = max(0.0, min(1.0, co[b] + 0.5))
        u = (col + u_raw) / 3.0
        if row == 0:
            v = 0.5 + v_raw * 0.5
        else:
            v = v_raw * 0.5
        uv_layer[li].uv = (u, v)

# ---------- Dice cup ----------
cup_body_mat = make_material('CupBody', '#7f1d1d', metallic=0.18, roughness=0.42)
cup_gold_mat = make_material('CupRim', '#fbbf24', metallic=0.85, roughness=0.22)

bpy.ops.mesh.primitive_cone_add(
    vertices=64, radius1=1.35, radius2=1.05, depth=2.4,
    end_fill_type='NGON', location=(0, 0, 1.2)
)
cup_body = bpy.context.active_object
cup_body.name = 'CupBody'
cup_body.data.materials.append(cup_body_mat)
cb_bevel = cup_body.modifiers.new(name='Bevel', type='BEVEL')
cb_bevel.width = 0.035
cb_bevel.segments = 3
cb_bevel.limit_method = 'ANGLE'
cb_bevel.angle_limit = math.radians(30)
bpy.context.view_layer.objects.active = cup_body
bpy.ops.object.modifier_apply(modifier=cb_bevel.name)
bpy.ops.object.shade_smooth()

bpy.ops.mesh.primitive_torus_add(
    major_radius=1.35, minor_radius=0.09,
    major_segments=64, minor_segments=16,
    location=(0, 0, 0.05)
)
rim_bottom = bpy.context.active_object
rim_bottom.name = 'CupRimBottom'
rim_bottom.data.materials.append(cup_gold_mat)
bpy.ops.object.shade_smooth()

bpy.ops.mesh.primitive_torus_add(
    major_radius=1.05, minor_radius=0.055,
    major_segments=64, minor_segments=16,
    location=(0, 0, 2.38)
)
rim_top = bpy.context.active_object
rim_top.name = 'CupRimTop'
rim_top.data.materials.append(cup_gold_mat)
bpy.ops.object.shade_smooth()

bpy.ops.mesh.primitive_uv_sphere_add(
    segments=24, ring_count=16, radius=0.16,
    location=(0, 0, 2.52)
)
knob = bpy.context.active_object
knob.name = 'CupKnob'
knob.data.materials.append(cup_gold_mat)
bpy.ops.object.shade_smooth()

bpy.ops.object.select_all(action='DESELECT')
for ob in (cup_body, rim_bottom, rim_top, knob):
    ob.select_set(True)
bpy.context.view_layer.objects.active = cup_body
bpy.ops.object.join()
cup = bpy.context.active_object
cup.name = 'Cup'

# ---------- Export GLBs ----------
bpy.ops.object.select_all(action='DESELECT')
die.select_set(True)
bpy.context.view_layer.objects.active = die
bpy.ops.export_scene.gltf(
    filepath=os.path.join(ASSETS_DIR, 'die.glb'),
    export_format='GLB', use_selection=True, export_apply=True
)

bpy.ops.object.select_all(action='DESELECT')
cup.select_set(True)
bpy.context.view_layer.objects.active = cup
bpy.ops.export_scene.gltf(
    filepath=os.path.join(ASSETS_DIR, 'cup.glb'),
    export_format='GLB', use_selection=True, export_apply=True
)

# ---------- Report ----------
def bbox(ob):
    xs = [v.co.x for v in ob.data.vertices]
    ys = [v.co.y for v in ob.data.vertices]
    zs = [v.co.z for v in ob.data.vertices]
    return {
        'min': [round(min(xs), 3), round(min(ys), 3), round(min(zs), 3)],
        'max': [round(max(xs), 3), round(max(ys), 3), round(max(zs), 3)]
    }

result = {
    'die_vertices': len(die.data.vertices),
    'die_faces': len(die.data.polygons),
    'die_bbox': bbox(die),
    'die_materials': [m.name for m in die.data.materials],
    'cup_vertices': len(cup.data.vertices),
    'cup_faces': len(cup.data.polygons),
    'cup_bbox': bbox(cup),
    'cup_materials': [m.name for m in cup.data.materials],
    'files': {
        'die': os.path.getsize(os.path.join(ASSETS_DIR, 'die.glb')),
        'cup': os.path.getsize(os.path.join(ASSETS_DIR, 'cup.glb'))
    }
}
print(result)
