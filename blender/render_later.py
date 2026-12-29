"""The house after 1935: the later rooms and the Mondays of 1970, 2026 and 2036. Resumable: finished files are skipped.
blender -b --factory-startup -P render_later.py -- <outdir> <width> <spp full> <spp crop> [states|clip names ...]"""
import sys, os, json, time, traceback, hashlib, glob, ast; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
os.environ.setdefault('CYCLES_CONCURRENT_STATES_FACTOR', '.2')                      # trace fewer rays at once: 2 GB less, no slower on an M2
import bpy, numpy as np, kit, room, passes, monday, flow, later
args = sys.argv[sys.argv.index('--') + 1:]; out, w, sf, sc = args[0], int(args[1]), int(args[2]), int(args[3]); what = args[4:]; h = w * 9 // 16
FIRST = 5                                                                            # the rooms up to 1935 are s0 to s4
STATES = [(1941, 'day fire bulb night flame'), (1954, 'day fire bulb night flame'), (1959, 'day bulb night flame'), (1964, 'day bulb night flame'), (1970, 'day bulb night flame'), (1979, 'day bulb gas night flame'), (1989, 'day bulb gas night flame'), (2002, 'day bulb gas night flame'), (2014, 'day bulb gas night flame'), (2021, 'day bulb gas night flame'), (2026, 'day bulb gas night flame'), (2036, 'day bulb gas night flame')]
W = room.build(); later.build(); import monday2; stage = monday.Stage(W); monday2.bind(); LATER = [n for n, c in monday.CLIPS.items() if c["year"] > 1940]
for g, fs in kit.GROUP.items():
    for f in fs: f(0.0 if g == 'copper' else 1.0)
if not what: what = ['states'] + LATER
CODE = hashlib.md5(b''.join(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f + '.py'), 'rb').read() for f in ('monday', 'pose', 'passes', 'kit', 'room', 'decor', 'surfaces', 'linen', 'flow', 'later')) + f'{w} {sf} {sc}'.encode()).hexdigest()      # a clip is rendered by one version of the scripts or not at all
def code(n):
    """A scene is rendered again when its own part of monday2, or anything shared, has changed."""
    src = open(monday2.__file__).read(); keep = []
    for q in ast.parse(src).body:
        s = ast.get_source_segment(src, q); clip = [x.args[0].value for x in getattr(q, 'decorator_list', ()) if isinstance(x, ast.Call) and getattr(x.func, 'id', '') == 'clip']
        if clip: s = s if clip[0] == n else ''
        elif s.startswith('ARMS.update'): s = repr(sorted(monday.ARMS.get(n, {}).items()))
        keep.append(s)
    return hashlib.md5((CODE + chr(10).join(keep)).encode()).hexdigest()
def done(d, stem, groups): return all(os.path.exists(f'{d}/{stem}_{g}.npy') for g in groups)
if 'states' in what: what = [f's{k + FIRST}' for k in range(len(STATES))] + [n for n in what if n != 'states']
for n in [n for n in what if n[0] == 's']:                                      # one empty room at a time, so that several machines can share them
    d = out + '/states'; os.makedirs(d, exist_ok=True); y, g = STATES[int(n[1:]) - FIRST]; g = g.split(); json.dump([y for y, g in STATES], open(d + '/later.json', 'w')); t = time.time()
    if not done(d, n, g): passes.cycles(sf, (w, h), .015); kit.set_year(y); [f(0.0) for f in kit.GROUP['copper']]; passes.shoot_strips(f'{d}/{n}', g); print('DONE', n, round(time.time() - t), 's', flush=True)
what = [n for n in what if n[0] != 's']
for n in what:
    c = monday.CLIPS[n]; d = f'{out}/{n}'; os.makedirs(d, exist_ok=True); g = c['groups'] + ['flame']
    if not os.path.exists(d + '/stamp') or open(d + '/stamp').read() != code(n): [os.remove(f) for f in glob.glob(d + '/*.npy')]; open(d + '/stamp', 'w').write(code(n))
    if done(d, 'full', g) and all(done(d, f'{i:02d}', g + ['flow']) for i in range(c['n'])): continue
    try:
        t = time.time(); stage.open(n); stage.simulate(); b = stage.bounds(); px = [int(b[0] * w) // 2 * 2, int(b[1] * h) // 2 * 2, min(w, -(-int(b[2] * w) // 2) * 2), min(h, -(-int(b[3] * h) // 2) * 2)]
        json.dump(dict(state=FIRST + [y for y, _ in STATES].index(c['year']), crop=px, n=c['n'], fps=c['fps'], loop=c['loop'], groups=g, w=w, h=h, year=c['year']), open(d + '/meta.json', 'w')); q = (px[0] / w, px[1] / h, px[2] / w, px[3] / h); print('CLIP', n, 'sim', round(time.time() - t), px, flush=True)
        if not done(d, 'full', g) and not os.environ.get('FR', '0').split(',')[0] != '0': passes.cycles(sf, (w, h), .015); stage.frame(0); passes.shoot_strips(d + '/full', g)
        passes.cycles(sc, (w, h), .02)
        for i in range(*(map(int, os.environ['FR'].split(',')) if os.environ.get('FR') else (c['n'],))):      # FR=0,7 : part of it, the rest on another machine
            if not done(d, f'{i:02d}', g): stage.frame(i); passes.shoot(f'{d}/{i:02d}', g, q, quiet=True)
        if not all(done(d, f'{i:02d}', ['flow']) for i in range(c['n'])): flow.shoot(stage, d, (w, h), q)
        print('DONE', n, round(time.time() - t), 's', flush=True)
    except Exception: traceback.print_exc()
    stage.close()
print('ALL DONE', flush=True)
