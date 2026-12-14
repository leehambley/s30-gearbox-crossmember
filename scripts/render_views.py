# Blender stills of STL files from given (azimuth, elevation) views: Blender -b -P scripts/render_views.py -- <outprefix> "[(az,el),...]" a.stl b.stl ...
# env: CEN="x,y,z" look-at point, ORTHO=<scale> orthographic (default 330), PERSP=1 for a perspective camera, FILL=1 for a darker background
# STL colours in order: light aluminium, orange (bush stand-ins / first fixture part), then blues.
import bpy, math, sys, mathutils, os
a = sys.argv[sys.argv.index('--') + 1:]; out = a[0]; views = eval(a[1]); stls = a[2:]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
cols = [(0.80, 0.82, 0.86, 1), (0.9, 0.35, 0.2, 1), (0.2, 0.55, 0.9, 1), (0.2, 0.55, 0.9, 1), (0.2, 0.55, 0.9, 1)]
if os.environ.get('HL'): cols = [(0.80, 0.82, 0.86, 1), (1.0, 0.55, 0.0, 1), (0.9, 0.0, 0.0, 1)]      # HL=1: highlight meshes orange (weak zone), red (acute tips)
for i, s in enumerate(stls):
    bpy.ops.wm.stl_import(filepath=s); ob = bpy.context.selected_objects[0]; bpy.ops.object.shade_flat()
    m = bpy.data.materials.new('m%d' % i); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = cols[min(i, len(cols) - 1)]
    ob.data.materials.append(m)
for rot, en in (((50, 10, 30), 3.5), ((60, 0, -120), 1.2)):
    l = bpy.data.lights.new('s', 'SUN'); l.energy = en; o = bpy.data.objects.new('s', l); sc.collection.objects.link(o); o.rotation_euler = [math.radians(r) for r in rot]
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.62, 0.63, 0.65, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.8
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.render.resolution_x = 1400; sc.render.resolution_y = 800
cam = bpy.data.cameras.new('c')
if os.environ.get('PERSP'): cam.lens = 50
else: cam.type = 'ORTHO'; cam.ortho_scale = float(os.environ.get('ORTHO', 330))
co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
C = mathutils.Vector([float(v) for v in os.environ.get('CEN', '0,0,0').split(',')])
for i, (az, el) in enumerate(views):
    A, E = math.radians(az), math.radians(el)
    d = mathutils.Vector((math.sin(A) * math.cos(E), -math.cos(A) * math.cos(E), math.sin(E)))
    co.location = C + d * (float(os.environ.get('DIST', 430)) if os.environ.get('PERSP') else 600); co.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f'{out}_{i}.png'; bpy.ops.render.render(write_still=True)
