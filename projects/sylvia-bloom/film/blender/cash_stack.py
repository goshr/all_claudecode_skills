"""Blender 5.3 headless: cash bundles drop and stack (toon look, ink outlines) for the "$6 million" beat.
blender -b -P cash_stack.py -- <out_dir>   -> 0001.png ... (1080x1920, 30 fps, 49 frames)"""
import bpy, sys, math, random
out = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 16; sc.cycles.use_denoising = False
sc.render.resolution_x, sc.render.resolution_y, sc.render.fps = 1080, 1920, 30
sc.frame_start, sc.frame_end = 1, 49
sc.render.use_freestyle = True
sc.view_settings.view_transform = 'Standard'
ls = sc.view_layers[0].freestyle_settings.linesets.new('ink')
ls.linestyle.color = (0.09, 0.07, 0.1); ls.linestyle.thickness = 4.0
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
sc.render.filepath = out.rstrip('/') + '/'

w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.96, 0.9, 0.78, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.8


def mat(name, col):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = col + (1,); b.inputs['Roughness'].default_value = 0.8
    return m


bill, band, floor = mat('bill', (0.25, 0.55, 0.3)), mat('band', (0.95, 0.88, 0.6)), mat('floor', (0.62, 0.42, 0.28))
bpy.ops.mesh.primitive_plane_add(size=400); pl = bpy.context.object; pl.is_shadow_catcher = True
nofs = bpy.data.collections.new('nofs'); sc.collection.children.link(nofs); sc.collection.objects.unlink(pl); nofs.objects.link(pl)
ls.select_by_collection = True; ls.collection = nofs; ls.collection_negation = 'EXCLUSIVE'  # no ink line on the shadow floor
sc.render.film_transparent = True

r = random.Random(3)
slots = [(x, y, z) for z in range(8) for x in (-0.52, 0, 0.52) for y in (-0.13, 0.13) if not (z >= 5 and x != 0) and not (z >= 7 and y > 0)]
for i, (x, y, z) in enumerate(slots):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object; o.scale = (0.5, 0.25, 0.12); o.data.materials.append(bill)
    bpy.ops.object.modifier_add(type='BEVEL'); o.modifiers[0].width = 0.02
    bpy.ops.mesh.primitive_cube_add(size=1)
    bd = bpy.context.object; bd.data.materials.append(band); bd.parent = o
    bd.location = (0, 0, 0); bd.scale = (0.24, 1.04, 1.04)
    zf = 0.06 + z * 0.122
    f0 = 1 + int(i * 1.2)
    o.location = (x, y, zf + 4); o.rotation_euler = (0, 0, r.uniform(-0.6, 0.6)); o.keyframe_insert('location', frame=f0); o.keyframe_insert('rotation_euler', frame=f0)
    o.location = (x, y, zf); o.rotation_euler = (0, 0, r.uniform(-0.06, 0.06)); o.keyframe_insert('location', frame=f0 + 8); o.keyframe_insert('rotation_euler', frame=f0 + 8)

bpy.ops.object.light_add(type='SUN', location=(3, -4, 8)); L = bpy.context.object; L.data.energy = 3.5; L.rotation_euler = (math.radians(40), 0, math.radians(30))
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam; cam.data.lens = 50
for f, d in ((1, 5.2), (49, 4.3)):
    cam.location = (0.3, -d, d * 0.35); cam.keyframe_insert('location', frame=f)
c = cam.constraints.new('TRACK_TO'); c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
bpy.ops.object.empty_add(location=(0, 0, 0.45)); c.target = bpy.context.object
import os
if os.environ.get('ONE'):
    sc.frame_set(int(os.environ['ONE'])); sc.render.filepath = out.rstrip('/') + '/test.png'; bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
