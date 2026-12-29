"""Turns rendered light layers into the files the page loads. python3 pack.py <renders> <web/layers> [quality] [states|clip names ...]
Lens effects that are linear (veiling glare around the window, lamp and fire) are added here, so the page only mixes and develops."""
import shutil, sys, os, json, glob, subprocess, tempfile, numpy as np
from scipy.ndimage import gaussian_filter, distance_transform_edt, maximum_filter
from PIL import Image
src, dst = sys.argv[1:3]; Q = int(sys.argv[3]) if len(sys.argv) > 3 else 84; ONLY = sys.argv[4:]; os.makedirs(dst, exist_ok=True); TOP = 8.0; K = 256.0; GAIN = dict(fire=6, gas=3, night=4)      # dim sources are stored brighter, so that firelight alone still has smooth shadows
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets', 'fire') + '/'
def load(p): return np.load(p).astype(np.float32)
VEIL = dict(day=((9, .075, (1, 1, 1)), (42, .055, (.97, 1, 1.05)), (170, .050, (.90, 1, 1.14))), bulb=((5, .0085, (1, .97, .88)), (20, .0060, (1, .92, .74)), (85, .0075, (1, .90, .70))), gas=((5, .085, (1, .97, .90)), (20, .060, (1, .93, .78)), (85, .075, (1, .92, .74))))
VEIL['screen'] = ((9, .05, (1, 1, 1)), (42, .035, (.97, 1, 1.05)), (170, .03, (.9, 1, 1.1)))                    # after 1958 the gas group holds screens and little lights, and the fire group a gas ring
KNEE = dict(gas=(.17, .23), bulb=(.50, .60), fire=(.15, .25), screen=(.60, .50))                     # above the first figure brightness is held back like the shoulder of a film, colour kept: red flannel beside the lamp stays red
def glare(a, g=''):
    """What a lens and an eye do with something too bright: a halo close in, and a veil over everything round it."""
    s = a.shape[1] / 1920; b = np.minimum(a, 12); out = a * .95; pk = a.max(-1, keepdims=True); hi = a * np.maximum(0, 1 - .75 / np.maximum(pk, 1e-6))
    for x, sig, w, tint in [(b, 3, .024, (1.05, 1., .95)), (b, 14, .016, (1.08, 1., .92)), (b, 60, .010, (1.08, 1., .92)), (b, 190, .006, (1.08, 1., .92))] + [(hi, *v) for v in VEIL.get(g, ())]:
        k = max(1, int(sig * s / 3)); q = x[: x.shape[0] // k * k, : x.shape[1] // k * k].reshape(x.shape[0] // k, k, x.shape[1] // k, k, 3).mean((1, 3)); q = np.stack([gaussian_filter(q[..., c], sig * s / k, mode='nearest') for c in range(3)], -1)
        im = [np.asarray(Image.fromarray(q[..., c]).resize((a.shape[1], a.shape[0]), Image.BICUBIC)) for c in range(3)]; out = out + w * np.stack(im, -1) * np.array(tint, np.float32)
    if g == 'gas': out = out * np.array((.855, 1.07, 1.66), np.float32)              # coal gas burns paler than coal: a shift of white, so that colours keep their strength
    out = np.maximum(out, 0)
    if g in KNEE: t, m = KNEE[g]; v = out.max(-1, keepdims=True); out = out * np.where(v > t, (t + m * np.log1p(np.maximum(v - t, 0) / m)) / np.maximum(v, 1e-6), 1)
    return out
def enc(a, gain=1): a = np.maximum(a, 0) * gain; a = a * np.minimum(1, TOP / np.maximum(a.max(-1, keepdims=True), 1e-9)); return (np.log2(1 + K * a) / np.log2(1 + K * TOP) * 255 + .5).astype(np.uint8)
def fit(q, a, x0, y0, x1, y1):
    """Paste a crop whose size may be a pixel off: a missing row is the top one, a missing column the right one."""
    h, w = min(a.shape[0], y1 - y0), min(a.shape[1], x1 - x0); assert abs(a.shape[0] - (y1 - y0)) < 2 and abs(a.shape[1] - (x1 - x0)) < 2, a.shape
    q[y1 - h:y1, x0:x0 + w] = a[:h, :w]
def mean(a): return round(float((np.minimum(a, .6) @ np.array((.2126, .7152, .0722), np.float32)).mean()), 5)       # what a light meter would read, blown highlights set aside
def save(a, name, g, q=Q):
    t = tempfile.mktemp('.png'); Image.fromarray(enc(a, GAIN.get(g, 1))).save(t, compress_level=1); subprocess.run(['cwebp', '-quiet', '-q', str(q), '-m', '6', '-sharp_yuv', t, '-o', f'{dst}/{name}.webp'], check=True); os.remove(t); return f'{name}.webp'
M = json.load(open(dst + '/manifest.json')) if os.path.exists(dst + '/manifest.json') else {}
Y = json.load(open(src + '/states/years.json')); OLD = M.get('states', []); M['states'] = []; M['gain'] = GAIN
if isinstance(Y, dict): M['flame'] = Y['flame']; M['clock'] = Y.get('clock'); Y = Y['years']
FIRST = len(Y); late = src + '/states/later.json'; Y = Y + (json.load(open(late)) if os.path.exists(late) else []); Y = Y[:next((i for i in range(len(Y)) if not glob.glob(f'{src}/states/s{i}_night.npy')), len(Y))]      # as far as there are rooms
kind = lambda g, i: g if i < FIRST + 2 else {'gas': 'screen', 'fire': 'screen'}.get(g, g)
DO = not ONLY or 'states' in ONLY
if not DO: M['states'] = OLD
for i, y in enumerate(Y if DO else []):
    im, lu = {}, {}
    for p in sorted(glob.glob(f'{src}/states/s{i}_*.npy')): g = p[:-4].split('_')[-1]; a = load(p); im[g] = save(a if g == 'flame' else glare(a, kind(g, i)), f's{i}_{g}', g); lu[g] = mean(a)
    M['states'].append(dict(year=y, img=im, lum=lu)); M['h'], M['w'] = a.shape[:2]
def spread(a, soft=False):
    """Pixels near a changing thing (its shadow, its glow) follow it, less sharply with distance; the rest just drift."""
    R, G, on = a[..., 0], a[..., 1], a[..., 2] > .5; R, G = R.copy(), G.copy()
    if on.any(): d, (jy, jx) = distance_transform_edt(~on, return_indices=True); k = np.clip((d - 2) / (46 * a.shape[1] / 1920), 0, 1); R, G = R[jy, jx], np.where(d <= 2, G[jy, jx], .06 + .94 * k); q = np.clip((d - 2) / 9, 0, 1); R = R * (1 - q) + gaussian_filter(R, 13 * a.shape[1] / 1920) * q if soft else R      # where two things meet on a plain wall, no line between their years
    else: G[:] = 1
    s = .02 + .98 * G; return np.stack([np.where(G < .9, np.clip(R, s / 2, 1 - s / 2), .5), G, np.zeros_like(R)], -1)
def paint(a):
    """1988: a wall is painted, not papered: no strips, the colour comes over it like a cloud over a field."""
    a = a.astype(np.float32); k = (a[..., 2] > .5).astype(np.float32); r = gaussian_filter(a[..., 0] * k, 34) / (gaussian_filter(k, 34) + 1e-4); a[..., 0] = np.where(k > 0, r, a[..., 0]); a[..., 1] = np.where(k > 0, np.maximum(a[..., 1], .10), a[..., 1]); return a
WH = M.get('when'); M['when'] = []
for i in range(len(Y) - 1 if DO else 0):
    f = f'{src}/states/w{i}.npy'
    if os.path.exists(f): t = tempfile.mktemp('.png'); Image.fromarray((np.clip(spread(paint(load(f)) if i == 10 else load(f), i == 13), 0, 1) * 255 + .5).astype(np.uint8)).save(t); subprocess.run(['cwebp', '-quiet', '-lossless', '-exact', t, '-o', f'{dst}/w{i}.webp'], check=True); os.remove(t); M['when'].append(f'w{i}.webp')
if not DO: M['when'] = WH
if DO and len(M["when"]) != len(Y) - 1: M.pop("when")
if DO and os.path.exists(f'{src}/states/s4r_day.npy') and 'when' in M:                    # 1935 twice: the hearth rug is up while the washing is done, and down again in the evening
    im, lu = {}, {}
    for p in sorted(glob.glob(f'{src}/states/s4r_*.npy')): g = p[:-4].split('_')[-1]; a = load(p); im[g] = save(a if g == 'flame' else glare(a, kind(g, 4)), f's4r_{g}', g); lu[g] = mean(a)
    t = tempfile.mktemp('.png'); Image.fromarray((np.clip(load(f'{src}/states/w4r.npy'), 0, 1) * np.array([255, 255, 0]) + .5).astype(np.uint8)).save(t); subprocess.run(['cwebp', '-quiet', '-lossless', '-exact', t, '-o', f'{dst}/w4r.webp'], check=True); os.remove(t); M['states'][4]['year'] = 1935.4; M['states'].insert(4, dict(year=1935, img=im, lum=lu)); M['when'].insert(4, 'w4r.webp')
def widen(a, r):
    """Let what is nearest to the camera within r cells win, so outlines carry a little of what is behind them along. a: move x, y, distance."""
    best = a[..., 2].copy(); out = a.copy(); h, w = best.shape
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy > r * r + 1 or not (dx or dy): continue
            y0, y1, x0, x1 = max(0, dy), min(h, h + dy), max(0, dx), min(w, w + dx); A = a[y0 - dy:y1 - dy, x0 - dx:x1 - dx]; k = A[..., 2] < best[y0:y1, x0:x1] - .006; out[y0:y1, x0:x1][k] = A[k]; best[y0:y1, x0:x1][k] = A[..., 2][k]
    return out                                                          # not blurred: a point goes with the figure or stays with the room, never half and half
def flowsheet(d, n, c, cols, rows):
    """Movement between phases: upper half towards the next one, lower half towards the one before. 128 is still. Third channel: distance from the camera."""
    F = [f'{d}/{i:02d}_flow.npy' for i in range(c['n'])]
    if not all(map(os.path.exists, F)): return None
    A = [load(f) for f in F]
    for z in A: z[(np.abs(z[..., :2] - z[..., 2:4]).max(-1) < 1e-4) & (z[..., :4].max(-1) < -.02), :4] = 0       # a chink in the room showing the empty world, not a movement
    h, w = A[0].shape[:2]; cw, ch = (c['crop'][2] - c['crop'][0]) / c['w'], (c['crop'][3] - c['crop'][1]) / c['h']; wh = np.array((c['w'], c['h'], 1), np.float32); A = [np.stack([widen(a[..., [0, 1, 4]] * wh, 1), widen(a[..., [2, 3, 4]] * wh, 1)]) for a in A]; top = max(1e-3, max(np.abs(a[..., :2]).max() for a in A)); S = np.full((rows * h * 2, cols * w, 3), 128, np.uint8)
    for i, a in enumerate(A):
        r, k = divmod(i, cols)
        for half in (0, 1): q = S[(rows * half + r) * h:(rows * half + r + 1) * h, k * w:(k + 1) * w]; q[..., :2] = np.clip(np.round(a[half][..., :2] / top * 127) + 128, 0, 255); q[..., 2] = np.clip(np.round(a[half][..., 2] * 255), 0, 255)
    t = tempfile.mktemp('.png'); Image.fromarray(S).save(t); subprocess.run(['cwebp', '-quiet', '-lossless', '-exact', t, '-o', f'{dst}/{n}_move.webp'], check=True); os.remove(t); return dict(img=f'{n}_move.webp', top=[float(top) / (c['crop'][2] - c['crop'][0]), float(top) / (c['crop'][3] - c['crop'][1])])
if os.path.exists(ASSETS + 'fire.json'):                                    # made by fire.py
    M['fire'] = json.load(open(ASSETS + 'fire.json')); [shutil.copy(ASSETS + M['fire'][k], dst) for k in ('flames', 'coal')]
M['clips'] = M.get('clips', {}) if ONLY else {}
for m in sorted(glob.glob(src + '/*/meta.json')):
    d = os.path.dirname(m); n = os.path.basename(d)
    if ONLY and n not in ONLY: continue
    c = json.load(open(m)); x0, y0, x1, y1 = c['crop']; G = c['groups']
    gone = [f for f in [f'full_{g}' for g in G] + [f'{i:02d}_{g}' for i in range(c['n']) for g in G + ['flow']] if not os.path.exists(f'{d}/{f}.npy')]
    if gone: sys.exit(f'{n} is not finished: {len(gone)} files missing, first {gone[0]}')
    cols = next(k for k in range(1, 99) if k * k * (x1 - x0) >= c['n'] * (y1 - y0) * .8 or k == c['n']); cols = max(1, min(c['n'], int(np.ceil(np.sqrt(c['n'] * (y1 - y0) / (x1 - x0)))))); rows = -(-c['n'] // cols); img = dict(full={}, atlas={}); lu = {}
    for g in G:
        f = load(f'{d}/full_{g}.npy'); lu[g] = mean(f); soft = (lambda x: x) if g == 'flame' else (lambda x, g=kind(g, c.get('state', 0)): glare(x, g)); img['full'][g] = save(soft(f), f'{n}_{g}', g); A = np.zeros((rows * (y1 - y0), cols * (x1 - x0), 3), np.float32)
        for i in range(c['n']): q = f.copy(); fit(q, load(f'{d}/{i:02d}_{g}.npy'), x0, y0, x1, y1); q = soft(q)[y0:y1, x0:x1]; r, k = divmod(i, cols); A[r * (y1 - y0):(r + 1) * (y1 - y0), k * (x1 - x0):(k + 1) * (x1 - x0)] = q
        img['atlas'][g] = save(A, f'{n}_{g}_a', g, Q - 4)
    M['clips'][n] = dict(crop=c['crop'], n=c['n'], fps=c['fps'], loop=c['loop'], cols=cols, rows=rows, year=c['year'], **({'state': c['state']} if 'state' in c else {}), lum=lu, img=img, move=flowsheet(d, n, c, cols, rows))
json.dump(M, open(dst + '/manifest.json', 'w'), indent=1); print('files', len(os.listdir(dst)), 'MB', round(sum(os.path.getsize(f'{dst}/{f}') for f in os.listdir(dst)) / 1e6, 1), 'clips', len(M['clips']))
