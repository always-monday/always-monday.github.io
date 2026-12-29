# cooker_patch.py out x0,y0,x1,y1 states clips... : the gas range again, everywhere it shows (states 2014 and 2021; the scenes of 2021: one full frame in the whole box, every frame in the part of the box the scene covers)
import sys, os, json, time; B=os.environ['CODE']; sys.path.insert(0,B); sys.dont_write_bytecode=True; os.environ.setdefault('CYCLES_CONCURRENT_STATES_FACTOR','.2')
import bpy, kit, room, monday, passes; a=sys.argv[sys.argv.index('--')+1:]; out=a[0]; R=tuple(map(int,a[1].split(','))); w,h=1920,1080; os.makedirs(out,exist_ok=True)
W=room.build(); import later; later.build(); import monday2; S=monday.Stage(W); monday2.bind(); box=lambda r:(r[0]/w,r[1]/h,r[2]/w,r[3]/h)
for g,fs in kit.GROUP.items():
    for f in fs: f(0.0 if g=='copper' else 1.0)
for n in a[2:]:
    t=time.time()
    if n=='states':
        passes.cycles(128,(w,h),.015)
        for i,y in ((13,2014),(14,2021)): kit.set_year(y); [f(0.0) for f in kit.GROUP['copper']]; passes.shoot(f'{out}/s{i}','day bulb gas night'.split(),box(R),quiet=True); print('PATCH s',i,round(time.time()-t),flush=True)
        continue
    n,c4=n.split(':'); c4=tuple(map(int,c4.split(','))); r=(max(R[0],c4[0]),max(R[1],c4[1]),min(R[2],c4[2]),min(R[3],c4[3])); c=monday.CLIPS[n]; g=[q for q in c['groups'] if q!='flame']; S.open(n); S.simulate(); passes.cycles(128,(w,h),.015); S.frame(0); passes.shoot(f'{out}/{n}-full',g,box(R),quiet=True); passes.cycles(80,(w,h),.02); json.dump(dict(box=r),open(f'{out}/{n}.json','w'))
    for i in range(c['n']): S.frame(i); passes.shoot(f'{out}/{n}-{i:02d}',g,box(r),quiet=True)
    S.close(); print('PATCH',n,round(time.time()-t),flush=True)
print('PATCH OK',flush=True)
