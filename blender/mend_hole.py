"""mend_hole.py <final dir> : a pin-hole between collar and apron at the back of her neck in c09 (1970): the dark pixels take the colour of the cloth around them."""
import sys, glob, os, shutil, numpy as np
from scipy.ndimage import gaussian_filter, binary_dilation, label, median_filter
from PIL import Image
F = sys.argv[1]; K = F + '/_before_hole'; os.makedirs(K, exist_ok=True); X, Y, R = 1130, 614, 22; T = []
def mend(p, ox, oy):
    k = K + '/' + os.path.basename(p); os.path.exists(k) or shutil.copy(p, k); a = np.load(k); x, y = X - ox, Y - oy; z = a[y - R:y + R, x - R:x + R].astype(np.float32); l = z.mean(-1); m = median_filter(l, 21); d = l < .62 * m; lb, n = label(d); yy, xx = np.mgrid[0:2 * R, 0:2 * R]
    if not n: return z, z, 0
    best = min(range(1, n + 1), key=lambda i: np.hypot(yy[lb == i].mean() - R, xx[lb == i].mean() - R) - .02 * (lb == i).sum()); h = binary_dilation(lb == best, iterations=2); w = gaussian_filter((~h).astype(np.float32), 2.2); f = np.stack([gaussian_filter(z[..., c] * ~h, 2.2) for c in range(z.shape[-1])], -1) / np.maximum(w, 1e-3)[..., None]; s = gaussian_filter(h.astype(np.float32), .8)[..., None]; s = np.maximum(s, h[..., None]); o = z * (1 - s) + f * s
    a[y - R:y + R, x - R:x + R] = o; np.save(p, a); return z, o, int(h.sum())
import json; c = json.load(open(F + '/c09/meta.json'))['crop']
for g in ('bulb', 'gas'):
    r = [mend(f'{F}/c09/full_{g}.npy', 0, 0)] + [mend(f'{F}/c09/{i:02d}_{g}.npy', c[0], c[1]) for i in range(14)]; print(g, [q[2] for q in r])
    if g == 'bulb':
        e = .4 / r[0][0].mean(); f = lambda z: Image.fromarray((np.clip(z[..., :3] * e, 0, 1) ** .5 * 255).astype('u1')).resize((240, 240))
        W = Image.new('RGB', (1920, 480)); [(W.paste(f(q[0]), (240 * i, 0)), W.paste(f(q[1]), (240 * i, 240))) for i, q in enumerate(r[:16:2])]; W.save('./hole.png')
