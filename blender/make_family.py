# family.py -- out : the two photographs on the shelf, taken outdoors with the people of the piece
import sys, os, math, numpy as np; B=os.environ['CODE']; sys.path.insert(0,B); sys.dont_write_bytecode=True; os.environ.setdefault('CYCLES_CONCURRENT_STATES_FACTOR','.2'); os.environ.setdefault('TEXLIMIT','1024')
import bpy, kit, passes, pose, monday, surfaces as sf; from kit import *; from mathutils import Vector as V
[bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; out=sys.argv[sys.argv.index('--')+1]; os.makedirs(out,exist_ok=True); PAT=os.path.join(B,'assets','patterns')
pose.Figure.STEP,pose.Figure.LEAD,pose.Figure.SETTLE=1,10,3; St=monday.Stage.__new__(monday.Stage); St.name='x'
monday.ARMS['x']={'L':{'elbow':(.75,-.5,.2),'limit':60},'R':{'elbow':(-.75,-.5,.2),'limit':60}}
def stand(era,at,face,lean=0,side=0,turn=0):
    f=pose.Figure(era,era); fwd,left=monday.face_vec(face); q=V((*at,0)); w=.25 if era=='2026m' else .22
    a=dict(at=at,face=face,L=(q+left*w+fwd*.03+V((0,0,.80)),(0,0,-1)),R=(q-left*w+fwd*.03+V((0,0,.80)),(0,0,-1)),tilt=lean,bend=2,side=side,head=(-2,turn),footL=(.10,.02),footR=(-.10,0),gripL=30,gripR=30); g=f.pose(**St._goal(a)).goal; f.run([g,g],loop=False); f.show(0); return f
g=sf.G('grass'); P=g.geo(); gr=g.done(g.mix(g.noise(9,5,P),(.05,.11,.02),(.13,.20,.05)),.95,g.bump(g.noise(60,4,P),.8,.02))
def take(n,folk,sky,sunc,cam,look,bgz,wall=None):
    n0=set(bpy.data.objects); [stand(*f) for f in folk]
    box('gd',(0,0,-.05),(60,60,.1),gr,0); m=bpy.data.materials.new('bd'+n); m.use_nodes=True; nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{PAT}/{sky}'); e=nt.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value=1.1; nt.links.new(t.outputs[0],e.inputs[0]); nt.links.new(e.outputs[0],next(x for x in nt.nodes if x.type=='OUTPUT_MATERIAL').inputs[0])
    me=bpy.data.meshes.new('bk'); w,h=16,9; me.from_pydata([(-w/2,9,bgz),(w/2,9,bgz),(w/2,9,bgz+h),(-w/2,9,bgz+h)],[],[(0,1,2,3)]); u=me.uv_layers.new(); [setattr(u.data[i],'uv',q) for i,q in enumerate(((0,0),(1,0),(1,1),(0,1)))]; kit.obj('bk',me,m)
    if wall: wall()
    s=bpy.context.scene; s.world=bpy.data.worlds.new('w'+n); s.world.use_nodes=True; bg=s.world.node_tree.nodes['Background']; bg.inputs[0].default_value=(.62,.74,.92,1); bg.inputs[1].default_value=1.0; l=bpy.data.lights.new('sun','SUN'); l.energy=3.2; l.angle=.02; l.color=sunc; lo=bpy.data.objects.new('sun',l); s.collection.objects.link(lo); lo.rotation_euler=(math.radians(48),0,math.radians(-38))
    c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); s.collection.objects.link(co); co.location=cam; co.rotation_euler=(V(look)-V(cam)).to_track_quat('-Z','Y').to_euler(); c.lens=58; c.dof.use_dof=True; c.dof.focus_distance=(V(look)-V(cam)).length; c.dof.aperture_fstop=5.6; s.camera=co
    passes.cycles(48,(720,540),.05); s.cycles.use_denoising=True; s.cycles.film_exposure=.9; s.view_settings.view_transform='AgX'; s.render.image_settings.file_format='PNG'; s.render.filepath=f'{out}/{n}.png'; s.render.use_compositing=False; bpy.ops.render.render(write_still=True); print('PHOTO',n,flush=True)
    for o in set(bpy.data.objects)-n0: bpy.data.objects.remove(o)
def hedge():
    hm=sf.G('hedge'); q=hm.geo(); mm=hm.done(hm.mix(hm.noise(14,6,q),(.02,.05,.012),(.08,.15,.04)),.95,hm.bump(hm.noise(26,6,q),1.,.05)); box('hd',(0,2.6,.62),(9,.7,1.24),mm,.05)
take('photo_1975',[('1970',(0,0),176,0,2,6)],'skyline_1970.jpg',(1,.9,.7),(.10,-3.3,1.50),(.02,0,1.20),-1.2,hedge)
take('photo_2012',[('2026',(-.21,.05),168,0,-3,-6),('2026m',(.23,0),190,0,3,6)],'skyline_2026.jpg',(1,.95,.86),(0,-3.4,1.52),(0,0,1.28),-1.2)
