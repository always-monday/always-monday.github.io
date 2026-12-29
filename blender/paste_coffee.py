"""paste_coffee.py <final dir> <patch dir> : sets the coffee machine into the rooms of 2021, 2026 and 2036 and into the full frame of the scenes that were rendered before it stood there.
Originals are kept in <final dir>/_before_coffee; running it again starts from them, unless a scene has been rendered anew since."""
import sys, os, glob, json, shutil, hashlib, numpy as np
from scipy.ndimage import gaussian_filter, binary_dilation
F, P = sys.argv[1:3]; OX, OY = 0, 270; X0, Y0, X1, Y1 = 0, 280, 263, 704; FE = 9; keep = F + '/_before_coffee'; os.makedirs(keep, exist_ok=True); DONE = ('f01', 'd06', 'e04', 'e03')
h, w = Y1 - Y0, X1 - X0; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); m = np.clip(np.minimum(np.minimum((w - 1 - xx) / FE, (h - 1 - yy) / FE), yy / 130), 0, 1); m = (m * m * (3 - 2 * m))[..., None]
sha = lambda p: hashlib.sha1(open(p, 'rb').read()).hexdigest()
def orig(p):
    k = keep + '/' + os.path.relpath(p, F).replace('/', '__')
    if not (os.path.exists(k) and os.path.exists(k + '.sha') and open(k + '.sha').read() == sha(p)): shutil.copy(p, k)
    return np.load(k)
def put(p, a): np.save(p, a); open(keep + '/' + os.path.relpath(p, F).replace('/', '__') + '.sha', 'w').write(sha(p))
bl = lambda a: np.stack([gaussian_filter(a[..., c].astype(np.float32), 24, mode='nearest') for c in range(3)], -1)
S = {}
for p in sorted(glob.glob(P + '/s*_*.npy')):
    n, g = os.path.basename(p)[:-4].split('_'); f = f'{F}/states/{n}_{g}.npy'
    if not os.path.exists(f): print('no room', n, g); continue
    new16 = n == 's16'; a = np.load(f'{P}/old16/{n}_{g}.npy') if new16 else orig(f); q = np.load(p).astype(np.float32); q = q[Y0 - OY:Y1 - OY, X0 - OX:X1 - OX]; q = q[..., None] if q.ndim == 2 else q; old = a[Y0:Y1, X0:X1].astype(np.float32); o3 = old[..., None] if old.ndim == 2 else old; q = q[..., :o3.shape[-1]]; assert q.shape == o3.shape, (q.shape, o3.shape)
    ring = m[..., 0] < .5; d = np.abs(q - o3).mean(-1); print(n, g, a.dtype, 'edge', round(float(d[ring].mean()), 5), 'inside', round(float(d.mean()), 5), 'level', round(float(o3.mean()), 5)); S[n, g] = (o3, q); b = a.copy(); r = o3 * (1 - m) + q * m; b[Y0:Y1, X0:X1] = r[..., 0] if old.ndim == 2 else r; new16 or put(f, b.astype(a.dtype))      # the room of 2036 has been rendered anew with the machine in it: the old one only serves to measure by
f = F + '/states/w13.npy'; orig(f); put(f, np.load(os.path.dirname(os.path.abspath(__file__)) + '/w13_new.npy').astype(np.float16))
for mj in sorted(glob.glob(F + '/[def]0*/meta.json')):
    c = json.load(open(mj)); n = os.path.basename(os.path.dirname(mj)); s = 's%d' % c['state']
    if n in DONE or s not in ('s14', 's15', 's16'): continue
    if c['crop'][0] < X1: print('!!', n, 'reaches the machine itself', c['crop']); continue
    for g in c['groups']:
        if (s, g) not in S: print('no patch', s, g); continue
        old, new = S[s, g]; f = f'{F}/{n}/full_{g}.npy'; a = orig(f); z = a[Y0:Y1, X0:X1].astype(np.float32); two = z.ndim == 2; z = z[..., None] if two else z
        if g == 'flame': continue
        if float(old.mean()) < 2e-3:                                                        # light that the empty room does not have (a robot's lamp, a telephone): what stands there takes it as it takes the ceiling lamp
            o_, n_ = S[s, 'bulb']; e = z * (1 - m) + z * np.clip((n_ + 2e-3) / (o_ + 2e-3), .03, 2.5) * m
        else: r = np.clip((bl(z) + 1e-4) / (bl(old) + 1e-4), .5, 2) if z.shape[-1] == 3 else 1; e = z * (1 - m) + new * r * m
        b = a.copy(); b[Y0:Y1, X0:X1] = e[..., 0] if two else e; put(f, b.astype(a.dtype))
    print('scene', n, s)
