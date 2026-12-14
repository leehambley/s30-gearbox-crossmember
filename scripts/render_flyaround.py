# Blender flyaround frames: Blender -b -P scripts/render_flyaround.py -- <outdir> <nframes> <repo path>   (uses box_bracket.stl and bush_standins.stl)
import bpy, math, sys, mathutils, os
a=sys.argv[sys.argv.index('--')+1:]; out=a[0]; N=int(a[1]); G=a[2]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def load(p,col,metal=0.0,rough=0.45,emit=None):
    bpy.ops.wm.stl_import(filepath=p); ob=bpy.context.selected_objects[0]; bpy.ops.object.shade_flat()
    try: ob.data.auto_smooth_angle=0.5
    except: pass
    m=bpy.data.materials.new('m'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=col; b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough
    ob.data.materials.append(m); return b
body=load(G+'/box_bracket.stl',(0.74,0.76,0.80,1),0.9,0.30)
bush=load(G+'/bush_standins.stl',(1.0,0.35,0.08,1),0.0,0.5)
# soft floor
bpy.ops.mesh.primitive_plane_add(size=8000,location=(0,0,-60)); fl=bpy.context.object
fm=bpy.data.materials.new('f'); fm.use_nodes=True; fm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0.16,0.17,0.2,1); fm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=0.6; fl.data.materials.append(fm)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(0.10,0.12,0.16,1); bg.inputs[1].default_value=1.0
for rot,en,col in (((50,10,30),4.0,(1,0.95,0.9)),((60,0,-120),2.0,(0.6,0.75,1.0)),((-40,0,200),2.5,(1,0.6,0.4))):
    l=bpy.data.lights.new('l','SUN'); l.energy=en; l.color=col; o=bpy.data.objects.new('l',l); o.rotation_euler=[math.radians(r) for r in rot]; sc.collection.objects.link(o)
sc.render.engine='CYCLES'; sc.cycles.samples=10; sc.cycles.use_denoising=True
sc.render.resolution_x=960; sc.render.resolution_y=540
cam=bpy.data.cameras.new('c'); cam.lens=50; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
tgt=mathutils.Vector((0,-10,5))
for i in range(N):
    t=i/N; A=2*math.pi*t; E=math.radians(24+14*math.sin(2*A)); R=430+45*math.sin(4*A)
    d=mathutils.Vector((math.sin(A)*math.cos(E),-math.cos(A)*math.cos(E),math.sin(E)))
    co.location=tgt+d*R; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    pulse=0.5+0.5*math.sin(2*A*2)          # two pulses per orbit
    bush.inputs['Emission Color'].default_value=(1.0,0.4,0.1,1); bush.inputs['Emission Strength'].default_value=0.2+6.0*pulse**2
    body.inputs['Base Color'].default_value=(0.74+0.05*pulse,0.76,0.80,1)
    sc.render.filepath=f'{out}/f_{i:03d}.png'; bpy.ops.render.render(write_still=True)
