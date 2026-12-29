# weather the painted street: ragged edges, brick and slate tone, soft air
import sys, os, numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter as gf, map_coordinates as mc
d = sys.argv[1]; r = np.random.default_rng(4)
for k in ('1900', '1935'):
    src = f'{d}/skyline_{k}_flat.jpg'; dst = f'{d}/skyline_{k}.jpg'
    if not os.path.exists(src): os.rename(dst, src)
    a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32); h, w = a.shape[:2]; n = lambda s, q=1.: (lambda x: x / x.std())(gf(r.normal(size=(h, w)), (s, s * q))); y, x = np.mgrid[0:h, 0:w].astype(np.float32); dx, dy = n(9) * .6 + n(2.5) * .4, n(9) * .6 + n(2.5) * .4; a = np.stack([mc(a[..., c], [y + dy, x + dx], order=1, mode='nearest') for c in range(3)], -1); L = a.mean(-1); solid = np.clip((168 - L) / 70, 0, 1)
    course = (np.sin(y * 2 * np.pi / 7 + n(30) * .8) * .5 + .5) ** 3; tone = 1 + solid * (.055 * n(14) + .06 * n(3, 2.5) + .05 * n(1.2) - .07 * course) + (1 - solid) * .035 * n(70, 2.2); a = a * tone[..., None]; depth = gf(solid, 18); a = a + (np.array((214, 206, 188)) - a) * (.10 * solid * (1 - depth) + .06)[..., None]; a = np.stack([gf(a[..., c], 1.7) for c in range(3)], -1); Image.fromarray(a.clip(0, 255).astype('uint8')).save(dst, quality=93)
