"""paste_heads.py <final dir> <heads dir> scene ... : sets the finely sampled heads (heads.py) into the evening scenes. Originals stay in <final dir>/_before_heads."""
import sys, os, json, shutil, hashlib, numpy as np
from scipy.ndimage import gaussian_filter
F, H = sys.argv[1:3]; keep = F + '/_before_heads'; os.makedirs(keep, exist_ok=True); FE = 14; sha = lambda p: hashlib.sha1(open(p, 'rb').read()).hexdigest()
def orig(p):
    k = keep + '/' + os.path.relpath(p, F).replace('/', '__')
    if not (os.path.exists(k) and os.path.exists(k + '.sha') and open(k + '.sha').read() == sha(p)): shutil.copy(p, k)
    return np.load(k)
def put(p, a): np.save(p, a); open(keep + '/' + os.path.relpath(p, F).replace('/', '__') + '.sha', 'w').write(sha(p))
bl = lambda a: np.stack([gaussian_filter(a[..., c], 9, mode='nearest') for c in range(3)], -1)
for n in sys.argv[3:]:
    c = json.load(open(f'{F}/{n}/meta.json')); hd = json.load(open(f'{H}/{n}/head.json')); assert os.path.exists(f'{H}/{n}/ok'), n + ' not finished'; X0, Y0, X1, Y1 = c['crop']; lo = {}
    for g in [q for q in c['groups'] if q != 'flame']:
        off, sc, P = [], [], []
        for i in range(c['n']):
            q = np.load(f'{H}/{n}/{i:02d}_{g}.npy').astype(np.float32)[..., :3]; bx, by = hd['box'][:2]; h, w = q.shape[:2]; x0, y0, x1, y1 = max(bx, X0), max(by, Y0), min(bx + w, X1), min(by + h, Y1); q = q[y0 - by:y1 - by, x0 - bx:x1 - bx]; h, w = q.shape[:2]
            f = f'{F}/{n}/{i:02d}_{g}.npy'; a = orig(f); z = a[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0, :3].astype(np.float32); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
            m = np.clip(np.minimum.reduce([xx if x0 > X0 else xx * 0 + FE, w - 1 - xx if x1 < X1 else xx * 0 + FE, yy if y0 > Y0 else yy * 0 + FE, h - 1 - yy if y1 < Y1 else yy * 0 + FE]) / FE, 0, 1); m = (m * m * (3 - 2 * m))[..., None]
            u, v = bl(z), bl(q); best = min((float(np.abs(np.roll(v, (j, k), (0, 1)) - u)[6:-6, 6:-6].mean()), j, k) for j in range(-3, 4) for k in range(-3, 4)); off.append(best[1:]); sc.append(round(float(np.abs(u - v).mean() / u.mean()), 3)); r = np.clip((gaussian_filter(z.mean(-1), 40) + 1e-5) / (gaussian_filter(q.mean(-1), 40) + 1e-5), .8, 1.25)[..., None]; e = z * (1 - m) + q * r * m
            b = a.copy(); b[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0, :3] = e; put(f, b.astype(a.dtype)); P.append((z.mean(-1), e.mean(-1)))
            if i == 0: f = f'{F}/{n}/full_{g}.npy'; a = orig(f); z = a[y0:y1, x0:x1, :3].astype(np.float32); b = a.copy(); b[y0:y1, x0:x1, :3] = z * (1 - m) + q * r * m; put(f, b.astype(a.dtype))
        hf = lambda s: float(np.mean([np.abs(p - gaussian_filter(p, 1.5)).mean() / p.mean() for p in s])); jump = lambda s: float(np.mean([np.abs(p - q).mean() / p.mean() for p, q in zip(s, s[1:])])); print(n, g, 'shift', max(set(off), key=off.count), 'differs', min(sc), max(sc), '| detail', round(hf([p[0] for p in P]), 4), '->', round(hf([p[1] for p in P]), 4), '| frame to frame', round(jump([p[0] for p in P]), 4), '->', round(jump([p[1] for p in P]), 4))
