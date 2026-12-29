"""Real fire for the grate, from footage and a photograph: python3 blender/fire.py
assets/fire/firepit.webm  'Fire Pit in Denmark, Western Australia, 2026', Aliceinthealice, Wikimedia Commons, CC0
assets/fire/coals.jpg     'Hot black coals glowing orange in a barbecue 04', domdomegg, Wikimedia Commons, CC BY 4.0
Writes assets/fire/fire_flames.webp (a loop of tongues of flame, light only), fire_coal.webp (glow in RGB, square root) and fire.json (how bright each moment is)."""
import numpy as np, os, json, subprocess, tempfile, glob
from PIL import Image
from scipy.ndimage import gaussian_filter
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets', 'fire') + '/'
lin = lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
def save(a, name, q):
    t = tempfile.mktemp('.png'); Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(t); subprocess.run(['cwebp', '-quiet', '-q', str(q), '-m', '6', '-sharp_yuv', t, '-o', D + name], check=True); os.remove(t)

# flames: 24 a second, the last second melts into the first
N, X, COLS, START = 144, 24, 12, 48; W, H = 96, 152
with tempfile.TemporaryDirectory() as d:
    subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(START / 23.976), '-i', D + 'firepit.webm', '-frames:v', str(N + X), '-vf', 'crop=200:318:437:777', d + '/%04d.png'], check=True)
    A = np.stack([lin(np.asarray(Image.open(f).convert('RGB'), np.float32) / 255) for f in sorted(glob.glob(d + '/*.png'))])
key = np.clip((A[..., 0:1] - 1.35 * A[..., 2:3] - .030) / .09, 0, 1); A = A * key * key * (3 - 2 * key)                      # what is redder than the evening behind it
A[..., 2] *= .6; h = A.max(-1, keepdims=True); A = A * (1 + 2.2 * np.clip(h - .55, 0, 1) ** 1.5)                             # the camera clipped the bright foot of the flame; give some of it back
A = A[:, ::-1][:, 12:][:, ::-1]                                                                                                 # below this is the rim of the pan
x = np.linspace(0, 1, A.shape[2]); side = np.clip(x / .12, 0, 1) * np.clip((1 - x) / .10, 0, 1); y = np.linspace(1, 0, A.shape[1]); A *= side[None, None, :, None] * (np.clip((1 - y) / .12, 0, 1) * np.clip(y / .05, 0, 1))[None, :, None, None]
k = np.linspace(0, 1, X)[:, None, None, None]; A[:X] = A[:X] * k + A[N:N + X] * (1 - k); A = A[:N]; top = 2.6
out = np.zeros((-(-N // COLS) * H, COLS * W, 3), np.float32)
for i, a in enumerate(A):
    a = np.stack([np.asarray(Image.fromarray(a[..., c]).resize((W, H), Image.LANCZOS)) for c in range(3)], -1); r, c = divmod(i, COLS); out[r * H:(r + 1) * H, c * W:(c + 1) * W] = np.sqrt(np.clip(a / top, 0, 1))
save(out, 'fire_flames.webp', 82); e = A[..., :2].sum((1, 2, 3)); e = np.convolve(np.r_[e[-2:], e, e[:2]], np.ones(5) / 5, 'valid'); e = (e - np.percentile(e, 4)) / (np.percentile(e, 96) - np.percentile(e, 4))

# the bed: black lumps with ash on them, light only in the gaps
im = Image.open(D + 'coals.jpg').convert('RGB'); a = lin(np.asarray(im.resize((960, round(im.height * 960 / im.width)), Image.LANCZOS), np.float32) / 255); a = a[8:600]
R, G, B = a[..., 0], a[..., 1], a[..., 2]; g = np.clip(R - .55 * B, 0, 1); hot = np.clip(G / np.maximum(R, .02), 0, 1); hot = gaussian_filter(hot * (g > .05), 1.5)
glow = np.stack([g, g * (.055 + .62 * hot), g * (.004 + .16 * hot * hot)], -1) * (.6 + 5.5 * np.clip(g - .25, 0, 1) ** 1.2)[..., None]
ash = np.clip(gaussian_filter(B, .7) * .55 + .10 * R, 0, 1); body = ash[..., None] * np.array([.92, 1, 1.06]); np.save(tempfile.gettempdir() + '/_glow.npy', glow.astype(np.float32))
both = np.concatenate([np.sqrt(np.clip(glow / 4, 0, 1)), np.sqrt(np.clip(body / .25, 0, 1))], 0); both = np.stack([np.asarray(Image.fromarray(both[..., c].astype(np.float32)).resize((384, 474), Image.LANCZOS)) for c in range(3)], -1); save(both, 'fire_coal.webp', 88)
json.dump(dict(flames='fire_flames.webp', coal='fire_coal.webp', n=N, cols=COLS, rows=-(-N // COLS), fps=24, top=top, e=[round(float(np.clip(v, 0, 1)), 3) for v in e]), open(D + 'fire.json', 'w')); print('glow max', glow.max(), 'mean', glow.mean())
