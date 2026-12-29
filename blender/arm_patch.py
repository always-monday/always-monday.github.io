"""arm_patch.py <final dir> <dir with s16_*.npy and w15.npy> <dir with the bands> : hangs the kitchen arm, folded under its rail, in the room of 2030 and behind its scenes.
All of it lies above the moving parts (they begin at row 336), so only the still pictures change. Originals: <final dir>/_before_arm, and a second run starts from them."""
import sys, os, json, glob, shutil, numpy as np
F, N, B = sys.argv[1:4]; K = F + '/_before_arm'; os.makedirs(K, exist_ok=True); H = 1080; yy = np.arange(H, dtype=np.float32); m = np.clip((yy - 60) / 12, 0, 1) * (1 - np.clip((yy - 318) / 18, 0, 1)); m = (m * m * (3 - 2 * m))[:, None, None]
def orig(p):
    k = K + '/' + os.path.relpath(p, F).replace('/', '__')
    if not os.path.exists(k): shutil.copy2(p, k)
    return np.load(k)
O = {}; 
for p in sorted(glob.glob(N + '/s16_*.npy')): g = p[:-4].split('_')[-1]; q = F + f'/states/s16_{g}.npy'; O[g] = (orig(q).astype(np.float32), np.load(p).astype(np.float32)); a, b = O[g]; d = np.abs(a - b); d = d.mean(-1) if d.ndim == 3 else d; print(g, a.shape, 'change above 336: %.5f  below: %.5f  row 336: %.5f' % (d[:336].mean(), d[336:].mean(), d[330:342].mean())); shutil.copy2(p, q)
orig(F + '/states/w15.npy'); shutil.copy2(N + '/w15.npy', F + '/states/w15.npy')
for n in ('e01', 'e02', 'e04', 'e05', 'e06'):                                    # their top band (rows 60 to 346) was rendered anew by arm_region.py, in the light of that very scene
    c = json.load(open(f'{F}/{n}/meta.json')); assert c['crop'][1] >= 336, (n, c['crop'])
    for g in c['groups']:
        if g == 'flame': continue
        f = f'{F}/{n}/full_{g}.npy'; z = orig(f); b = np.load(f'{B}/{n}_{g}.npy').astype(np.float32); assert abs(b.shape[0] - 286) < 2 and b.shape[1] == z.shape[1], b.shape; e = z.astype(np.float32).copy(); q = e[346 - b.shape[0]:346]; k = m[346 - b.shape[0]:346]; print(n, g, 'join: %.4f of %.4f' % (np.abs(b - q)[-26:-10].mean(), q[-26:-10].mean()), 'above beam: %.4f' % np.abs(b - q)[2:14].mean()); e[346 - b.shape[0]:346] = q * (1 - k) + b * k; np.save(f, e.astype(z.dtype))
