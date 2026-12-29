"""Renders everything the page needs. Resumable: finished files are skipped.
blender -b --factory-startup -P render_all.py -- <outdir> <width> <spp full> <spp crop> [states|clip names ...]"""
import sys, os, json, time, traceback, hashlib, glob; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
os.environ.setdefault('CYCLES_CONCURRENT_STATES_FACTOR', '.2')                      # trace fewer rays at once: 2 GB less, no slower on an M2
import bpy, numpy as np, kit, room, passes, monday, flow
args = sys.argv[sys.argv.index('--') + 1:]; out, w, sf, sc = args[0], int(args[1]), int(args[2]), int(args[3]); what = args[4:]; h = w * 9 // 16
STATES = [(1900, 'day fire gas night flame'), (1916, 'day fire gas night flame'), (1932.9, 'day fire gas night flame'), (1933.6, 'day fire bulb night flame'), (1935, 'day fire bulb night flame')]
W = room.build(); stage = monday.Stage(W)
for g, fs in kit.GROUP.items():
    for f in fs: f(0.0 if g == 'copper' else 1.0)
if not what: what = ['states'] + list(monday.CLIPS)
CODE = hashlib.md5(b''.join(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f + '.py'), 'rb').read() for f in ('monday', 'pose', 'passes', 'kit', 'room', 'decor', 'surfaces', 'linen', 'flow')) + f'{w} {sf} {sc}'.encode()).hexdigest()      # a clip is rendered by one version of the scripts or not at all
def done(d, stem, groups): return all(os.path.exists(f'{d}/{stem}_{g}.npy') for g in groups)
if 'states' in what:
    d = out + '/states'; os.makedirs(d, exist_ok=True); what.remove('states')
    for i, (y, g) in enumerate(STATES):
        g = g.split()
        if not done(d, f's{i}', g): passes.cycles(sf, (w, h), .015); kit.set_year(y); passes.shoot_strips(f'{d}/s{i}', g)
    from bpy_extras.object_utils import world_to_camera_view as wc
    from mathutils import Vector
    passes.cycles(sf, (w, h), .015); bpy.context.view_layer.update()                       # also when every still was already there
    sc_ = bpy.context.scene; q = [wc(sc_, sc_.camera, Vector(v)) for v in ((1.852, 3.665, .50), (2.148, 3.665, .50), (2.0, 3.665, .86), (1.98, 3.4505, 1.5238), (2.036, 3.4505, 1.5238), (1.98, 3.4505, 1.5798))]; json.dump(dict(years=[y for y, g in STATES], flame=[(q[0].x + q[1].x) / 2, 1 - q[0].y, (q[1].x - q[0].x) / 2, q[2].y - q[0].y], clock=[q[3].x, 1 - q[3].y, q[4].x - q[3].x, q[3].y - q[4].y, q[5].x - q[3].x, q[3].y - q[5].y]), open(d + '/years.json', 'w'))
for n in what:
    c = monday.CLIPS[n]; d = f'{out}/{n}'; os.makedirs(d, exist_ok=True); g = c['groups'] + ['flame']
    if not os.path.exists(d + '/stamp') or open(d + '/stamp').read() != CODE: [os.remove(f) for f in glob.glob(d + '/*.npy')]; open(d + '/stamp', 'w').write(CODE)
    if done(d, 'full', g) and all(done(d, f'{i:02d}', g + ['flow']) for i in range(c['n'])): continue
    try:
        t = time.time(); stage.open(n); stage.simulate(); b = stage.bounds(); px = [int(b[0] * w) // 2 * 2, int(b[1] * h) // 2 * 2, min(w, -(-int(b[2] * w) // 2) * 2), min(h, -(-int(b[3] * h) // 2) * 2)]
        json.dump(dict(crop=px, n=c['n'], fps=c['fps'], loop=c['loop'], groups=g, w=w, h=h, year=c['year']), open(d + '/meta.json', 'w')); q = (px[0] / w, px[1] / h, px[2] / w, px[3] / h); print('CLIP', n, 'sim', round(time.time() - t), px, flush=True)
        if not done(d, 'full', g): passes.cycles(sf, (w, h), .015); stage.frame(0); passes.shoot_strips(d + '/full', g)
        passes.cycles(sc, (w, h), .02)
        for i in range(c['n']):
            if not done(d, f'{i:02d}', g): stage.frame(i); passes.shoot(f'{d}/{i:02d}', g, q, quiet=True)
        if not all(done(d, f'{i:02d}', ['flow']) for i in range(c['n'])): flow.shoot(stage, d, (w, h), q)
        print('DONE', n, round(time.time() - t), 's', flush=True)
    except Exception: traceback.print_exc()
    stage.close()
print('ALL DONE', flush=True)
