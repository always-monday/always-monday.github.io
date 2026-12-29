"""slim.py <packed> <out> : what the page is served.
Pictures of a scene that never differ from its still are left out; s/ holds everything again at two thirds of the size, for phones, which should not have to unpack thirty million points to show half of them: one JSON file a scene, picture name -> base64."""
# the scenes with the robots were built as 2036 and are shown as 2030: nothing in the picture gives the year
import sys, os, json, glob, shutil, hashlib, base64, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
Image.MAX_IMAGE_PIXELS = None; SMALL = 2 / 3
src, out = sys.argv[1:3]; half = out + '/.half'; os.makedirs(out + '/s', exist_ok=True); os.makedirs(half, exist_ok=True); M = json.load(open(src + '/manifest.json')); YR = lambda y: 2030 if y == 2036 else y; [q.update(year=YR(q['year'])) for q in [*M['states'], *M['clips'].values()]]; drop = set(); memo = out + '/.slim.json'; old = json.load(open(memo)) if os.path.exists(memo) else {}; new = {}
def still(a):
    """Is every cell of the moving picture the same as the still?"""
    n, c, g = a; i = np.asarray(Image.open(f'{src}/{c["img"]["atlas"][g]}').convert('RGB')).astype(np.int16); f = np.asarray(Image.open(f'{src}/{c["img"]["full"][g]}').convert('RGB')).astype(np.int16); x0, y0, x1, y1 = c['crop']; f = f[y0:y1, x0:x1]; W, H = i.shape[1] // c['cols'], i.shape[0] // c['rows']; worst = 0
    if (H, W) != f.shape[:2]: return n, g, 99
    for k in range(c['n']): x, y = k % c['cols'] * W, k // c['cols'] * H; d = np.abs(i[y:y + H, x:x + W] - f).max(-1); worst = max(worst, float(np.percentile(d, 99.97)))
    return n, g, worst
def key(p): return f'{os.path.getsize(p)}:{hashlib.md5(open(p, "rb").read()).hexdigest()}'
with ThreadPoolExecutor(4) as ex:
    J = [(n, c, g) for n, c in M['clips'].items() for g in list(c['img']['atlas']) if g in ('flame', 'gas')]
    for n, g, w in ex.map(still, J):
        if w <= 9: f = M['clips'][n]['img']['atlas'].pop(g); drop.add(f)
    def small(f):
        p = f'{src}/{f}'; k = key(p); new[f] = k; shutil.copyfile(p, f'{out}/{f}')
        if old.get(f) == k and os.path.exists(f'{half}/{f}'): return
        i = Image.open(p).convert('RGB')
        if '_move' in f:                                                          # cell by cell: a movement belongs to one place in one picture
            c = M['clips'][f.split('_')[0]]; a = np.asarray(i); W, H = a.shape[1] // c['cols'], a.shape[0] // (c['rows'] * 2); a = a[:H * c['rows'] * 2, :W * c['cols']].reshape(c['rows'] * 2, H, c['cols'], W, 3)[:, ::2, :, ::2]; r, h, q, w, _ = a.shape; Image.fromarray(a.reshape(r * h, q * w, 3)).save(f'{half}/{f}', lossless=True, method=4)
        elif f.startswith('fire_') or (f[0] == 'w' and f[1].isdigit()): pass                    # the same for everybody
        else: i.resize((round(i.width * SMALL), round(i.height * SMALL)), Image.LANCZOS).save(f'{half}/{f}', quality=80, method=5)
    used = json.dumps(M); F = [f for f in map(os.path.basename, glob.glob(src + '/*.webp')) if f not in drop and f'"{f}"' in used]; list(ex.map(small, F))
for d in (out, half):
    for p in glob.glob(d + '/*.webp'):
        if os.path.basename(p) not in new: os.remove(p)
B = {}
for f in sorted(os.listdir(half)):
    if f.endswith('.webp'): B.setdefault(f.split('_')[0], {})[f] = base64.b64encode(open(f'{half}/{f}', 'rb').read()).decode()
for k, v in B.items():
    s = json.dumps(v, separators=(',', ':')); q = f'{out}/s/{k}.json'
    if not os.path.exists(q) or open(q).read() != s: open(q, 'w').write(s)
for q in glob.glob(out + '/s/*'):
    if os.path.basename(q)[:-5] not in B: os.remove(q)
json.dump(M, open(out + '/manifest.json', 'w'), separators=(',', ':')); json.dump(new, open(memo, 'w')); sz = lambda d: sum(os.path.getsize(p) for p in glob.glob(d + '/*.webp')) / 1e6
print('left out', len(drop), sorted(drop)[:60]); print('files', len(new), f'full {sz(out):.1f} MB, small {sz(half):.1f} MB in {len(B)}')
