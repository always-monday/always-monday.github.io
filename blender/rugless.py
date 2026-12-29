"""rugless.py <final dir> <crop dir> : the room of 1935 as it is on a wash day morning, the hearth rug taken up (s4r), and the moment it is taken up (w3: when the new paper goes on)."""
import sys, os, shutil, numpy as np
from scipy.ndimage import gaussian_filter, binary_dilation, zoom
F, R = sys.argv[1:3]; X0, Y0 = round(.28 * 1920), round(.72 * 1080); keep = F + '/_before_rug'; os.makedirs(keep, exist_ok=True); mask = None
for g in ('day', 'fire', 'bulb', 'night'):
    a, b = (np.load(f'{R}/{k}_{g}.npy').astype(np.float32)[..., :3] for k in ('with', 'bare')); s = np.load(f'{F}/states/s4_{g}.npy').astype(np.float32); h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); e = np.clip(np.minimum(np.minimum(xx, w - 1 - xx) / 40, yy / 40), 0, 1); e = (e * e * (3 - 2 * e))[..., None]; z = s[Y0:Y0 + h, X0:X0 + w]
    if g == 'night': bl = lambda q: np.stack([gaussian_filter(q[..., c], 12) for c in range(3)], -1); n = z * np.clip((bl(b) + 1e-6) / (bl(a) + 1e-6), .3, 3)
    else: n = b
    if g == 'fire': mask = gaussian_filter((np.abs(a - b).mean(-1) / (b.mean(-1) + 1e-3) > .35).astype(np.float32), 2) > .5
    r = s.copy(); r[Y0:Y0 + h, X0:X0 + w] = z * (1 - e) + n * e; np.save(f'{F}/states/s4r_{g}.npy', r.astype(np.float16)); print(g, 'edge', round(float((np.abs(n - z).mean(-1) * (e[..., 0] < .5)).sum() / (e[..., 0] < .5).sum() / z.mean()), 3))
shutil.copy(f'{F}/states/s4_flame.npy', f'{F}/states/s4r_flame.npy'); p = f'{F}/states/w3.npy'; k = keep + '/w3.npy'
if not os.path.exists(k): shutil.copy(p, k)
W = np.load(k).astype(np.float32); H, V = W.shape[:2]; full = np.zeros((1080, 1920), np.float32); full[Y0:Y0 + h, X0:X0 + w] = binary_dilation(mask, iterations=3); m = zoom(full, (H / 1080, V / 1920), order=1) > .4; print('rug', m.mean(), 'already timed there', float((W[..., 2] * m).sum() / m.sum())); W[m] = (.36, .12, 1); np.save(p, W.astype(np.float16)); np.save(f'{F}/states/w4r.npy', np.broadcast_to(np.array([.5, .8, 1], np.float16), W.shape).copy())
