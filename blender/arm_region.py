# arm_region.py -- outdir scene... : the top band of a scene's still picture, rendered anew with the arm in it. env CODE
import sys, os, time, traceback; args=sys.argv[sys.argv.index('--')+1:]; B=os.environ['CODE']; sys.path.insert(0,B); sys.dont_write_bytecode=True; os.environ.setdefault('CYCLES_CONCURRENT_STATES_FACTOR','.2')
import bpy, kit, room, passes, pose, monday
out=args[0]; os.makedirs(out,exist_ok=True); W=room.build(); import later; later.build(); import monday2; w,h=1920,1080; S=monday.Stage(W); monday2.bind(); Y0,Y1=60,346
for g,fs in kit.GROUP.items():
    for f in fs: f(0.0 if g=='copper' else 1.0)
for n in args[1:]:
    t=time.time()
    try: S.open(n); S.simulate(); passes.cycles(128,(w,h),.015); S.frame(0); passes.shoot(f'{out}/{n}',monday.CLIPS[n]['groups'],(0,Y0/h,1,Y1/h),quiet=True); print('BAND',n,round(time.time()-t),'s',flush=True)
    except Exception: traceback.print_exc()
    S.close()
