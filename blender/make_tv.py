# make_tv.py -- out : the newsreader on the 1970 set, the piece's own figure behind a studio desk
import sys, os, math; B=os.environ['CODE']; sys.path.insert(0,B); sys.dont_write_bytecode=True; os.environ.setdefault('CYCLES_CONCURRENT_STATES_FACTOR','.2'); os.environ.setdefault('TEXLIMIT','1024')
import bpy, kit, passes, pose, monday; from kit import *; from mathutils import Vector as V
[bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; out=sys.argv[sys.argv.index('--')+1]; os.makedirs(out,exist_ok=True)
pose.Figure.STEP,pose.Figure.LEAD,pose.Figure.SETTLE=1,10,3; St=monday.Stage.__new__(monday.Stage); St.name='x'; monday.ARMS['x']={'L':{'elbow':(.8,-.3,.4),'limit':60},'R':{'elbow':(-.8,-.3,.4),'limit':60}}
f=pose.Figure('2026m','2026m'); fwd,left=monday.face_vec(180); q=V((0,0,0)); a=dict(at=(0,0),face=180,L=(q+left*.13+fwd*.33+V((0,0,1.045)),-left+fwd*.4),R=(q-left*.13+fwd*.33+V((0,0,1.045)),left+fwd*.4),palmL=(0,0,-1),palmR=(0,0,-1),tilt=0,bend=5,head=(5,2),footL=(.10,.02),footR=(-.10,0),gripL=20,gripR=20); g=f.pose(**St._goal(a)).goal; f.run([g,g],loop=False); f.show(0)
top=max((o.matrix_world@V(c)).z for o in f.baked if o.type=='MESH' for c in o.bound_box); print('TOP',top)
box('desk',(0,-.42,.98),(1.7,.50,.10),mat('dk',(.10,.09,.08),.4),.01); [box('sheet',(x,-.40,1.034+.002*i),(.21,.297,.002),mat('pp',(.8,.8,.78),.9),0,(0,0,r)) for i,(x,r) in enumerate(((.0,.05),(.015,-.03)))]
box('back',(0,1.9,1.5),(6,.05,4),mat('bk',(.30,.31,.33),.95),0); box('inset',(.62,1.80,1.86),(.62,.02,.44),mat('ins',(.62,.62,.62),.9),.01); box('insd',(.62,1.785,1.80),(.40,.01,.10),mat('insd',(.18,.18,.18),.9),0)
s=bpy.context.scene; s.world=bpy.data.worlds.new('w'); s.world.use_nodes=True; s.world.node_tree.nodes['Background'].inputs[1].default_value=.12
for p,e,z in (((-1.6,-2.4,3.0),120,.7),((1.9,-2.2,2.3),45,1.0),((.4,1.5,3.2),60,.5)):
    l=bpy.data.lights.new('a','AREA'); l.energy=e; l.size=z; o=bpy.data.objects.new('a',l); s.collection.objects.link(o); o.location=p; o.rotation_euler=(V((0,0,1.45))-V(p)).to_track_quat('-Z','Y').to_euler()
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); s.collection.objects.link(co); co.location=(0,-3.3,top-.16); co.rotation_euler=(V((0.06,0,top-.27))-V(co.location)).to_track_quat('-Z','Y').to_euler(); c.lens=95; s.camera=co
passes.cycles(48,(720,540),.05); s.cycles.use_denoising=True; s.view_settings.view_transform='AgX'; s.render.image_settings.file_format='PNG'; s.render.filepath=f'{out}/news.png'; s.render.use_compositing=False; bpy.ops.render.render(write_still=True); print('PHOTO news',flush=True)
