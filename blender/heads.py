"""heads.py -- <out dir> scene ... : the heads of the evening scenes once more, with six times the samples, so that hair stays hair. env CODE SPP. Resumable."""
import sys, os, json, time, traceback; a = sys.argv[sys.argv.index('--') + 1:]; B = os.environ['CODE']; sys.path.insert(0, B); sys.dont_write_bytecode = True; os.environ.setdefault('CYCLES_CONCURRENT_STATES_FACTOR', '.2')
import bpy, kit, room, passes, monday; from mathutils import Vector; from bpy_extras.object_utils import world_to_camera_view as wc
out = a[0]; w, h = 1920, 1080; W = room.build(); import later; later.build(); import monday2; S = monday.Stage(W); monday2.bind(); sc = bpy.context.scene
for g, fs in kit.GROUP.items():
    for f in fs: f(0.0 if g == 'copper' else 1.0)
for n in a[1:]:
    t = time.time(); d = f'{out}/{n}'; os.makedirs(d, exist_ok=True); c = monday.CLIPS[n]
    try:
        S.open(n); S.simulate(); P = []
        for i in range(c['n']):
            S.frame(i); o = S.fig.strands; bpy.context.view_layer.update(); P += [wc(sc, sc.camera, o.matrix_world @ Vector(q)) for q in o.bound_box]
        x0, x1 = min(p.x for p in P), max(p.x for p in P); y0, y1 = 1 - max(p.y for p in P), 1 - min(p.y for p in P); H = y1 - y0; L = x1 - x0; b = (max(0, x0 - .22 * L), max(0, y0 - .12 * H), min(1, x1 + .22 * L), min(1, y1 + .30 * H)); b = (int(b[0] * w) / w, int(b[1] * h) / h, int(b[2] * w) / w, int(b[3] * h) / h); print('HEAD', n, [round(q, 3) for q in b], round(time.time() - t), flush=True)
        json.dump(dict(box=[round(b[0] * w), round(b[1] * h), round(b[2] * w), round(b[3] * h)], n=c['n']), open(d + '/head.json', 'w')); passes.cycles(int(os.environ.get('SPP', '768')), (w, h), .004); g = [q for q in c['groups'] if q != 'flame']
        for i in range(c['n']):
            if all(os.path.exists(f'{d}/{i:02d}_{q}.npy') for q in g): continue
            S.frame(i); passes.shoot(f'{d}/{i:02d}', g, b, quiet=True)
        open(d + '/ok', 'w').write('ok'); print('HEADS DONE', n, round(time.time() - t), 's', flush=True)
    except Exception: traceback.print_exc()
    S.close()
