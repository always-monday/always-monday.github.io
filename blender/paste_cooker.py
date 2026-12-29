"""paste_cooker.py <final dir> <patch dir> x0,y0,x1,y1 : sets the gas range of 2013-2024 into the rooms of 2014 and 2021 and into the scenes of 2021.
Originals stay in <final dir>/_before_cooker and are what a second run starts from. paste_coffee.py's own originals get the same patch, so the two can be run in any order."""
import sys, os, glob, json, shutil, hashlib, numpy as np
F, P = sys.argv[1:3]; X0, Y0, X1, Y1 = map(int, sys.argv[3].split(',')); FE = 14; kc = F + '/_before_coffee'; keep = F + '/_before_cooker'; os.makedirs(keep, exist_ok=True)
sha = lambda p: hashlib.sha1(open(p, 'rb').read()).hexdigest(); key = lambda p: os.path.relpath(p, F).replace('/', '__')
def mask(h, w, l, t, r, b):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); m = np.ones((h, w), np.float32)
    for on, d in ((l, xx), (t, yy), (r, w - 1 - xx), (b, h - 1 - yy)):
        if on: m = np.minimum(m, np.clip(d / FE, 0, 1))
    return (m * m * (3 - 2 * m))[..., None]
def one(src, dst, q, x, y, m):
    a = np.load(src); h, w = q.shape[:2]; z = a[y:y + h, x:x + w].astype(np.float32); q = q[..., :z.shape[-1]].astype(np.float32); ring = (m[..., 0] < .6) & (m[..., 0] > .05); d = np.abs(q - z).mean(-1)
    a[y:y + h, x:x + w] = z * (1 - m) + q * m; np.save(dst, a); return round(float(d[ring].mean() / max(1e-5, z[ring].mean())), 3) if ring.any() else 0, round(float(d.mean() / max(1e-5, z.mean())), 3)
def patch(f, q, x, y, m):
    k = keep + '/' + key(f); c = kc + '/' + key(f); ck = keep + '/coffee__' + key(f)
    if not os.path.exists(k): shutil.copy(f, k)
    r = one(k, f, q, x, y, m)
    if os.path.exists(c) and os.path.exists(c + '.sha'):
        if not os.path.exists(ck): shutil.copy(c, ck)
        one(ck, c, q, x, y, m); open(c + '.sha', 'w').write(sha(f))
    return r
M = mask(Y1 - Y0, X1 - X0, 1, 1, 1, 1)
for p in sorted(glob.glob(P + '/s1*_*.npy')): n = os.path.basename(p); print(n, 'edge, inside', patch(f'{F}/states/{n}', np.load(p), X0, Y0, M))
for j in sorted(glob.glob(P + '/*.json')):
    n = os.path.basename(j)[:-5]; r = json.load(open(j))['box']; c = json.load(open(f'{F}/{n}/meta.json')); cr = c['crop']
    for p in sorted(glob.glob(f'{P}/{n}-full_*.npy')): g = p[:-4].rsplit('_', 1)[1]; print(n, 'full', g, patch(f'{F}/{n}/full_{g}.npy', np.load(p), X0, Y0, M))
    m = mask(r[3] - r[1], r[2] - r[0], r[0] > cr[0], r[1] > cr[1], r[2] < cr[2], r[3] < cr[3]); o = []
    for p in sorted(glob.glob(f'{P}/{n}-[0-9]*_*.npy')): i, g = os.path.basename(p)[len(n) + 1:-4].split('_'); o.append(patch(f'{F}/{n}/{i}_{g}.npy', np.load(p), r[0] - cr[0], r[1] - cr[1], m))
    print(n, len(o), 'frames, edge worst', max(q[0] for q in o), 'inside', max(q[1] for q in o))
