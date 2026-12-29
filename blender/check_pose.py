"""Measures every pose before anything is rendered: wrists, elbows, jumps between phases, soles, and skin inside things.
blender -b --factory-startup -P check_pose.py -- out.json [clip names]
A wrist gives about 20 degrees towards the thumb and 35-40 towards the little finger; the palm should not turn more than 40 degrees or the elbow move more than 12 cm from one phase to the next."""
import sys, os, json, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
os.environ['GRIP'] = '1'
import bpy, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
t0 = time.time()
import room, pose, monday
W = room.build()
print('BUILT', round(time.time() - t0, 1), flush=True)
S = monday.Stage(W)
args = sys.argv[sys.argv.index('--') + 1:]
outp = args[0]; names = args[1:] or list(monday.CLIPS)
OUT = {'clips': {}, 'rest': {}}
def L(v): return [round(float(x), 5) for x in v]
def M4(m): return [round(float(x), 6) for r in m for x in r]
PARTS = ('skin', 'legs', 'shoes', 'collider', 'torso', 'cuff_l', 'cuff_r')
for name in names:
    try:
        S.open(name); c = S.clip; n = c['n']; f = pose.Figure(S.era, 'her'); rig = f.rig; P = rig.pose.bones
        if S.era not in OUT['rest']:
            OUT['rest'][S.era] = {b.name: dict(m=M4(b.matrix_local), tail=L(b.tail_local), parent=b.parent.name if b.parent else None) for b in rig.data.bones}
            OUT['rest'][S.era]['_props'] = {k: (float(v) if isinstance(v, (int, float)) else str(v)) for k, v in rig.items()}
        rec = dict(n=n, loop=c['loop'], era=S.era, fps=c['fps'], phases=[]); OUT['clips'][name] = rec
        for i in range(n):
            p = i / n if c['loop'] else i / (n - 1)
            a = S.act(p); g = S._goal(a)
            print('PHASE', name, i, flush=True)
            f.pose(**g); MW = rig.matrix_world.copy()
            ph = dict(p=p, at=L(a['at']), face=a['face'], MW=M4(MW), bones={b.name: dict(m=M4(MW @ b.matrix), head=L(MW @ b.head), tail=L(MW @ b.tail)) for b in P})
            for s in 'LR':
                v = a.get(s)
                if v: ph['goal' + s] = [L(x) if hasattr(x, '__len__') else x for x in v]
            for s in 'lr':
                mid, hh, lat, N = f.palm(s); R3 = MW.to_3x3(); ph['palm_' + s] = dict(mid=L(MW @ mid), hh=L(R3 @ hh), lat=L(R3 @ lat), N=L(R3 @ N))
            ph['ways'] = dict(getattr(f, 'ways', {})); ph['pinch'] = getattr(f, 'pinch', None)
            dg = bpy.context.evaluated_depsgraph_get()
            def world(k):
                e = f.o[k].evaluated_get(dg); me = e.data; arr = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', arr); arr = arr.reshape(-1, 3); Mw = np.array(e.matrix_world); return arr @ Mw[:3, :3].T + Mw[:3, 3]
            sh = world('shoes'); h = len(sh) // 2; ph['shoe_minz'] = [float(sh[:h, 2].min()), float(sh[h:, 2].min())]; ph['shoe_box'] = [L(sh[:h].min(0)) + L(sh[:h].max(0)), L(sh[h:].min(0)) + L(sh[h:].max(0))]
            sk = world('skin'); ph['skin_minz'] = float(sk[:, 2].min())
            if i % 3 == 0 or i == n - 1:
                S.frame(i); dg = bpy.context.evaluated_depsgraph_get(); pts = {k: world(k) for k in PARTS}; pts['skirt'] = world(f.E['skirt']); allp = np.concatenate(list(pts.values())); lo, hi = allp.min(0) - .02, allp.max(0) + .02; hits = []
                bh = {b.name: np.array(MW @ b.head) for b in P}
                for o in list(S.before) + list(S.moving):
                    if o.type != 'MESH' or o.hide_render or len(o.data.polygons) == 0: continue
                    bb = np.array([o.matrix_world @ Vector(q) for q in o.bound_box]); blo, bhi = bb.min(0), bb.max(0)
                    if (blo > hi).any() or (bhi < lo).any(): continue
                    try: tree = BVHTree.FromObject(o, dg)
                    except Exception as e: continue
                    inv = np.array(o.matrix_world.inverted()); sc = o.matrix_world.to_scale(); scl = (abs(sc.x) + abs(sc.y) + abs(sc.z)) / 3
                    for k, q in pts.items():
                        m = ((q > blo - .0).all(1) & (q < bhi + .0).all(1)); idx = np.nonzero(m)[0]
                        if not len(idx): continue
                        ql = q[idx] @ inv[:3, :3].T + inv[:3, 3]; deep = [];
                        for j, v in zip(idx, ql):
                            r = tree.find_nearest(Vector(v), .3)
                            if r[0] is None: continue
                            d = (Vector(v) - r[0]).dot(r[1]) * scl
                            if d < -.005: deep.append((j, -d))
                        if deep:
                            js = [j for j, _ in deep]; cen = q[js].mean(0); nb = min(bh, key=lambda b: np.linalg.norm(bh[b] - cen)); hits.append(dict(obj=o.name, part=k, count=len(deep), of=int(len(q)), max=round(max(d for _, d in deep), 4), cen=L(cen), near=nb, prop=o not in S.before))
                ph['hits'] = hits
            rec['phases'].append(ph)
        for o in list(f.o.values()):
            try: bpy.data.objects.remove(o)
            except Exception: pass
        S.close(); print('DONE', name, round(time.time() - t0, 1), flush=True)
    except Exception as e:
        import traceback; traceback.print_exc(); print('FAIL', name, e, flush=True)
        try: S.close()
        except Exception: pass
    json.dump(OUT, open(outp, 'w'))
print('ALLDONE', round(time.time() - t0, 1), flush=True)

D = json.load(open(outp)); v=lambda x:np.array(x,float); un=lambda a:a/max(np.linalg.norm(a),1e-9); A=lambda a,b:math.degrees(math.acos(max(-1,min(1,float(np.dot(un(a),un(b)))))))
for n,c in D['clips'].items():
    R={s:dict(flex=[],dev=[],el=[],step=[],roll=[],turn=[]) for s in 'lr'}; feet=[]; last={}
    for ph in c['phases']:
        B=ph['bones']
        for s in 'lr':
            S_,E,W=v(B['upperarm_'+s]['head']),v(B['lowerarm_'+s]['head']),v(B['hand_'+s]['head']); pm=ph['palm_'+s]; N,hh,lat=v(pm['N']),v(pm['hh']),v(pm['lat']); f=un(W-E)
            R[s]['dev'].append(90-A(f,lat)); R[s]['flex'].append(math.degrees(math.atan2(np.dot(hh,N)*1.,np.dot(hh,f)*1.)) if abs(np.dot(f,N))<.99 else 0); R[s]['flex'][-1]=90-A(f,N); R[s]['el'].append(180-A(S_-E,W-E))
            if s in last: R[s]['step'].append(max(np.linalg.norm(E-last[s][0]),np.linalg.norm(W-last[s][1]))*100)
            if s in last: R[s]['turn'].append(A(last[s][2],N))
            last[s]=(E,W,N)
        feet.append([round(1000*x) for x in ph['shoe_minz']])
    print('==',n); 
    for s in 'lr': r=R[s]; print('  ',s,'side bend %d..%d'%(min(r['dev']),max(r['dev'])),'fwd/back %d..%d'%(min(r['flex']),max(r['flex'])),'elbow %d..%d'%(min(r['el']),max(r['el'])),'biggest step cm %.0f'%max(r['step']),'palm turn %.0f'%max(r['turn']),'lowest finger z',round(min(min(ph['bones'][f'{f}_03_{s}']['tail'][2] for f in ('index','middle','ring','pinky')) for ph in c['phases'])-.0075,3))
    print('   shoes lowest mm',feet[0],feet[-1]); H={}
    for ph in c['phases']:
        for h in ph.get('hits',[]):
            if h['part'] in ('collider','torso','skirt','legs') : continue
            k=(h['part'],h['obj'].split('.')[0],h['near']); q=H.get(k,(0,0)); H[k]=(max(q[0],h['max']),max(q[1],h['count']))
    for k,q in sorted(H.items(),key=lambda x:-x[1][0])[:7]: print('   inside',*k,'%.0f mm'%(q[0]*1000),'verts',q[1])
