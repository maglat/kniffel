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

# ---------- Leather dice cup (reference: brown leather cup with suede lining, whip stitching) ----------
from mathutils import Vector, Quaternion
import random
random.seed(7)

cup_body_mat     = make_material('CupLeather', '#6f4527', metallic=0.0, roughness=0.62)
cup_dark_mat     = make_material('CupLeatherDark', '#4a2c18', metallic=0.0, roughness=0.48)
cup_suede_mat    = make_material('CupSuede', '#a67c52', metallic=0.0, roughness=0.95)
cup_stitch_mat   = make_material('CupStitch', '#eadfc6', metallic=0.0, roughness=0.82)
cup_hole_mat     = make_material('CupHole', '#241209', metallic=0.0, roughness=0.9)
cup_accent_mat   = make_material('CupRim', '#fbbf24', metallic=0.1, roughness=0.35)
for m in (cup_body_mat, cup_dark_mat, cup_suede_mat, cup_stitch_mat, cup_hole_mat, cup_accent_mat):
    m.use_backface_culling = False

cup_parts = []

def add_part(obj, mat, smooth=True):
    obj.data.materials.append(mat)
    if smooth:
        bpy.context.view_layer.objects.active = obj
        obj.select_set(True)
        bpy.ops.object.shade_smooth()
        obj.select_set(False)
    cup_parts.append(obj)
    return obj

def add_cyl_between(p0, p1, radius, mat, verts=10):
    p0 = Vector(p0); p1 = Vector(p1)
    vec = p1 - p0
    length = vec.length
    mid = (p0 + p1) * 0.5
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=length, location=mid)
    ob = bpy.context.active_object
    ob.rotation_mode = 'QUATERNION'
    ob.rotation_quaternion = vec.to_track_quat('Z', 'Y')
    return add_part(ob, mat, smooth=False)

def add_sphere(pos, radius, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=radius, location=pos)
    return add_part(bpy.context.active_object, mat, smooth=True)

# Outer leather body (open cone, wider at top)
bpy.ops.mesh.primitive_cone_add(
    vertices=64, radius1=0.92, radius2=1.22, depth=2.25,
    end_fill_type='NOTHING', location=(0, 0, 1.125)
)
cup_body = bpy.context.active_object
cup_body.name = 'CupBody'
add_part(cup_body, cup_body_mat)

# Inner suede lining (open cone) + suede bottom disk
bpy.ops.mesh.primitive_cone_add(
    vertices=64, radius1=0.84, radius2=1.17, depth=2.12,
    end_fill_type='NOTHING', location=(0, 0, 1.16)
)
cup_inner = bpy.context.active_object
cup_inner.name = 'CupInner'
add_part(cup_inner, cup_suede_mat)

bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.84, depth=0.03, location=(0, 0, 0.115))
add_part(bpy.context.active_object, cup_suede_mat)

# Bottom band + closed base
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.95, depth=0.16, location=(0, 0, 0.08))
add_part(bpy.context.active_object, cup_dark_mat)

# Smooth leather rim band at top opening
bpy.ops.mesh.primitive_torus_add(
    major_radius=1.19, minor_radius=0.085,
    major_segments=64, minor_segments=16, location=(0, 0, 2.31)
)
add_part(bpy.context.active_object, cup_dark_mat)

# Dark groove between rim band and body
bpy.ops.mesh.primitive_torus_add(
    major_radius=1.215, minor_radius=0.018,
    major_segments=64, minor_segments=8, location=(0, 0, 2.235)
)
add_part(bpy.context.active_object, cup_dark_mat)

# Thin player-colour accent piping on rim outer edge
bpy.ops.mesh.primitive_torus_add(
    major_radius=1.25, minor_radius=0.022,
    major_segments=64, minor_segments=8, location=(0, 0, 2.33)
)
add_part(bpy.context.active_object, cup_accent_mat)

# Vertical seam strip on left-front side (-X/-Y in Blender = visible left-front in game)
seam_dir = Vector((-0.70710678, -0.70710678, 0.0))
z_bot, z_top = 0.18, 2.20
r_bot = 0.92 + (1.22 - 0.92) * (z_bot / 2.25)
r_top = 0.92 + (1.22 - 0.92) * (z_top / 2.25)
p_bot = seam_dir * r_bot + Vector((0, 0, z_bot))
p_top = seam_dir * r_top + Vector((0, 0, z_top))
add_cyl_between(p_bot, p_top, 0.032, cup_dark_mat, verts=12)

# Whip stitches crossing vertical seam with punched dark holes at both ends
for i in range(11):
    z = 0.34 + i * 0.178
    r = 0.92 + (1.22 - 0.92) * (z / 2.25)
    radial = seam_dir.copy()
    tangent = Vector((-radial.y, radial.x, 0.0))
    ang = random.uniform(-0.32, 0.32)
    stitch_dir = Quaternion(radial, ang) @ tangent
    stitch_dir.normalize()
    length = random.uniform(0.15, 0.19)
    center = radial * (r + 0.052) + Vector((0, 0, z))
    p0 = center - stitch_dir * (length * 0.5)
    p1 = center + stitch_dir * (length * 0.5)
    add_cyl_between(p0, p1, random.uniform(0.016, 0.020), cup_stitch_mat, verts=8)
    add_sphere(p0 - stitch_dir * 0.012, 0.021, cup_hole_mat)
    add_sphere(p1 + stitch_dir * 0.012, 0.021, cup_hole_mat)

# Horizontal stitching around bottom band with punched holes
for i in range(26):
    a = (i / 26.0) * math.pi * 2.0
    radial = Vector((math.cos(a), math.sin(a), 0.0))
    tangent = Vector((-math.sin(a), math.cos(a), 0.0))
    ang = random.uniform(-0.14, 0.14)
    stitch_dir = Quaternion(radial, ang) @ tangent
    stitch_dir.normalize()
    length = random.uniform(0.12, 0.15)
    center = radial * 0.955 + Vector((0, 0, 0.10))
    p0 = center - stitch_dir * (length * 0.5)
    p1 = center + stitch_dir * (length * 0.5)
    add_cyl_between(p0, p1, random.uniform(0.014, 0.017), cup_stitch_mat, verts=8)
    add_sphere(p0 - stitch_dir * 0.010, 0.018, cup_hole_mat)
    add_sphere(p1 + stitch_dir * 0.010, 0.018, cup_hole_mat)

bpy.ops.object.select_all(action='DESELECT')
for ob in cup_parts:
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
