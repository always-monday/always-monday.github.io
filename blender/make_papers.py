"""Wallpapers drawn the way they were made: one roller per ink, each slightly out of register, ink never quite even.
1900: rose sprays on a diaper ground, a cheap machine print. 1935: oatmeal paper with a cut-out autumn border."""
import sys, math, random, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter
OUT = sys.argv[1]; S = 2
def fbm(h, w, p, seed):
    r = np.random.default_rng(seed); f = np.fft.fftfreq(h)[:, None] ** 2 + np.fft.fftfreq(w)[None] ** 2; f[0, 0] = 1; a = np.fft.ifft2(np.fft.fft2(r.normal(size=(h, w))) / f ** p).real; lo, hi = np.percentile(a, (1, 99)); return ((a - lo) / (hi - lo)).clip(0, 1).astype(np.float32)
class Print:
    """A repeat that wraps in both directions, with a half drop."""
    def __init__(s, w, h, inks, ground, seed): s.w, s.h, s.inks, s.ground, s.r, s.seed = w, h, inks, ground, random.Random(seed), seed; s.m = {k: Image.new('L', (w * S, h * S), 0) for k in inks}; s.d = {k: ImageDraw.Draw(m) for k, m in s.m.items()}
    def poly(s, k, pts, v=255):
        for ox in (-s.w, 0, s.w):
            for oy in (-s.h, 0, s.h):
                q = [((x + ox) * S, (y + oy) * S) for x, y in pts]
                if max(p[0] for p in q) > 0 and min(p[0] for p in q) < s.w * S and max(p[1] for p in q) > 0 and min(p[1] for p in q) < s.h * S: s.d[k].polygon(q, fill=v)
    def line(s, k, pts, wd, v=255):
        for ox in (-s.w, 0, s.w):
            for oy in (-s.h, 0, s.h): s.d[k].line([((x + ox) * S, (y + oy) * S) for x, y in pts], fill=v, width=max(1, int(wd * S)), joint='curve')
    def blob(s, k, x, y, rx, ry, a=0, v=255, wob=.10, n=26):
        ph = s.r.random() * 9; s.poly(k, [(x + math.cos(a) * rx * q * math.cos(t) - math.sin(a) * ry * q * math.sin(t), y + math.sin(a) * rx * q * math.cos(t) + math.cos(a) * ry * q * math.sin(t)) for t, q in ((2 * math.pi * i / n, 1 + wob * math.sin(3 * 2 * math.pi * i / n + ph) + wob * .6 * math.sin(5 * 2 * math.pi * i / n + ph * 2)) for i in range(n))], v)
    def crescent(s, k, x, y, r, a, span, th, v=255):
        n = 16; o = [(x + math.cos(a + span * (i / n - .5)) * r, y + math.sin(a + span * (i / n - .5)) * r) for i in range(n + 1)]; i_ = [(x + math.cos(a + span * (i / n - .5)) * (r - th * math.sin(math.pi * i / n)), y + math.sin(a + span * (i / n - .5)) * (r - th * math.sin(math.pi * i / n))) for i in range(n, -1, -1)]; s.poly(k, o + i_, v)
    def rose(s, x, y, R, base, mid, dark, light):
        r = s.r
        for i in range(6): a = i * math.pi / 3 + r.uniform(-.25, .25); s.blob(base, x + math.cos(a) * R * .52, y + math.sin(a) * R * .52, R * .56, R * .47, a, wob=.07)
        for i in range(9): a = r.uniform(0, 6.28); q = R * r.uniform(.45, .95); s.crescent(mid, x, y, q, a, r.uniform(.7, 1.5), R * r.uniform(.10, .20))
        for i in range(7): a = r.uniform(0, 6.28); q = R * r.uniform(.16, .62); s.crescent(dark, x + R * .04, y + R * .05, q, a, r.uniform(.8, 1.9), R * r.uniform(.06, .13))
        s.blob(dark, x + R * .03, y + R * .04, R * .13, R * .10, r.random() * 3)
        for i in range(6): a = r.uniform(3.4, 5.6); q = R * r.uniform(.5, .98); s.crescent(light, x, y, q, a, r.uniform(.3, .8), R * r.uniform(.05, .10))
    def leaf(s, x, y, L, a, base, dark, light, fat=.36):
        n = 14; up, lo = [], []; bend = s.r.uniform(-.25, .25)
        for i in range(n + 1):
            t = i / n; w = L * fat * math.sin(math.pi * t ** .8) * (1 + .10 * math.sin(t * 34)); cx, cy = t * L, bend * L * math.sin(math.pi * t) * .4; f = lambda u, v: (x + math.cos(a) * u - math.sin(a) * v, y + math.sin(a) * u + math.cos(a) * v); up.append(f(cx, cy - w * .5)); lo.append(f(cx, cy + w * .5))
        mid = [((p[0] + q[0]) / 2, (p[1] + q[1]) / 2) for p, q in zip(up, lo)]; s.poly(base, up + lo[::-1]); s.poly(dark, mid + lo[::-1]); s.line(light, mid[1:-2], 1.3)
        for i in range(3, n - 2, 2): s.line(light, [mid[i], ((up[min(n, i + 2)][0] * .7 + mid[i][0] * .3), (up[min(n, i + 2)][1] * .7 + mid[i][1] * .3))], .8, 200)
    def pull(s, shift=1.6, uneven=.35, soft=.9):
        """Print the inks in order."""
        g = fbm(s.h, s.w, 1.0, s.seed); fine = np.random.default_rng(s.seed).normal(0, 1, (s.h, s.w)); im = np.ones((s.h, s.w, 3), np.float32) * np.array(s.ground, np.float32) * (.965 + .07 * g + .012 * fine)[..., None]
        for i, (k, col) in enumerate(s.inks.items()):
            m = np.asarray(s.m[k].resize((s.w, s.h), Image.LANCZOS)).astype(np.float32) / 255; m = np.roll(m, (round(s.r.uniform(-shift, shift)), round(s.r.uniform(-shift, shift))), (0, 1)); rough = gaussian_filter(np.random.default_rng(s.seed + i + 5).normal(0, 1, (s.h, s.w)), 1.1, mode='wrap') * 1.7; m = (gaussian_filter(m, soft, mode='wrap') + rough * .09 * (m > .02)).clip(0, 1); m = ((m - .30) / .42).clip(0, 1)
            starve = fbm(s.h, s.w, .75, s.seed + 31 * i + 2); a = m * (1 - uneven * (1 - starve) - .10 * np.abs(fine)).clip(.25, 1); im = im * (1 - a[..., None]) + np.array(col, np.float32) * (.96 + .08 * g)[..., None] * a[..., None]
        return im.clip(0, 255).astype(np.uint8)

def paper_1900():
    W, H = 2048, 2048      # 53 cm wide, 53 cm repeat
    P = Print(W, H, dict(diaper=(112, 97, 66), stem=(78, 76, 50), leafb=(98, 101, 68), leafd=(66, 71, 49), leafl=(136, 130, 92), roseb=(146, 100, 78), rosem=(122, 74, 60), rosed=(88, 50, 43), rosel=(172, 132, 104), small=(152, 126, 82)), (133, 116, 80), 4); r = P.r
    n = 32; q = W / n                                      # ground: a tiny lattice with a dot in every diamond
    for i in range(n):
        for j in range(n):
            x, y = (i + .5 * (j % 2)) * q, j * q; P.blob('diaper', x, y, 5.5, 5.5, wob=.05, n=10); [P.blob('diaper', x + dx, y + dy, 2.6, 2.6, n=8) for dx, dy in ((q * .25, q * .5), (-q * .25, q * .5), (q * .12, q * .25), (-q * .12, q * .25), (q * .38, q * .75), (-q * .38, q * .75))]
    def spray(cx, cy, fl, k=1.0):
        F = lambda x, y: (cx + fl * x * k, cy + y * k); path = [F(math.sin(t * 2.1) * 90 - 20, 330 - 660 * t) for t in [i / 24 for i in range(25)]]; P.line('stem', path, 6)
        for t, s, L, a in ((.05, 1, 130, .5), (.12, -1, 150, .4), (.28, 1, 150, .2), (.36, -1, 160, .15), (.62, 1, 150, -.4), (.70, -1, 140, -.5), (.86, 1, 110, -.8), (.92, -1, 100, -.9)):
            i = int(t * 24); p = path[i]; ang = (0 if s * fl > 0 else math.pi) + s * fl * a; e = (p[0] + math.cos(ang) * 44, p[1] + math.sin(ang) * 44); P.line('stem', [p, e], 4); P.leaf(*e, L * k * r.uniform(.9, 1.1), ang + r.uniform(-.2, .2), 'leafb', 'leafd', 'leafl'); P.leaf(*e, L * .7 * k, ang + .8 * s * fl * r.choice((-1, 1)), 'leafb', 'leafd', 'leafl')
        for x, y, R in ((-20, -60, 118), (118, 74, 88), (-118, 118, 76)): P.rose(*F(x, y), R * k, 'roseb', 'rosem', 'rosed', 'rosel')
        for x, y, a in ((60, -330, -1.4), (-70, -270, -1.9), (170, -110, -.7)): e = F(x, y); P.line('stem', [F(x * .3, y * .55), e], 4); P.blob('roseb', *e, 30 * k, 22 * k, a); P.crescent('rosed', *e, 24 * k, a + 1.2, 1.4, 9 * k); P.leaf(e[0], e[1], 46 * k, a + math.pi + .5, 'leafb', 'leafd', 'leafl')
        for i in range(12): a = r.uniform(0, 6.28); d = r.uniform(230, 330) * k; x, y = cx + math.cos(a) * d * .8, cy + math.sin(a) * d; [P.blob('small', x + math.cos(b) * 9, y + math.sin(b) * 9, 7, 6, b, n=9) for b in (0, 1.26, 2.5, 3.8, 5)]; P.blob('rosed', x, y, 4, 4, n=8)
    [spray((i + .5 + .5 * (j % 2)) * W / 3, (j + .5) * H / 4, (-1) ** (i + j), r.uniform(.66, .74)) for j in range(4) for i in range(3)]
    Image.fromarray(P.pull()).save(f'{OUT}/wall_1900.jpg', quality=93)

def paper_1935():
    W, H = 2048, 2048
    P = Print(W, H, dict(fl1=(203, 183, 142), fl2=(226, 212, 180), stem=(178, 164, 126), leafb=(176, 170, 128), leafd=(157, 152, 112), leafl=(210, 200, 164), pet=(198, 148, 108), petd=(170, 112, 78), eye=(186, 150, 84)), (216, 201, 168), 9); r = P.r
    for i in range(5200): x, y, a, L = r.uniform(0, W), r.uniform(0, H), r.uniform(-.5, .5) + r.choice((0, 1.57)), r.uniform(8, 30); P.line('fl1' if r.random() < .5 else 'fl2', [(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)], r.uniform(1.2, 2.6), r.randint(120, 255))
    def sprig(cx, cy, fl, k):
        F = lambda x, y: (cx + fl * x * k, cy + y * k); P.line('stem', [F(0, 95), F(10, 30), F(-4, -40)], 3.2); P.line('stem', [F(8, 40), F(48, -6)], 2.6)
        for x, y, a, L in ((6, 60, -.35, 56), (6, 62, 3.5, 52), (2, 10, -2.7, 46)): P.leaf(*F(x, y), L * k, a if fl > 0 else math.pi - a, 'leafb', 'leafd', 'leafl', .42)
        for x, y, R in ((-6, -58, 21), (56, -16, 16)):
            c = F(x, y); [P.blob('pet', c[0] + math.cos(b) * R * k, c[1] + math.sin(b) * R * k, R * .72 * k, R * .56 * k, b, n=12) for b in (0, 1.257, 2.51, 3.77, 5.03)]; [P.crescent('petd', *c, R * .9 * k, b, .5, 5 * k) for b in (.3, 1.6, 2.8, 4.1, 5.3)]; P.blob('eye', *c, 6 * k, 6 * k, n=9)
    for i in range(4):
        for j in range(4): sprig((i + .25 + .5 * (j % 2)) * 512 + r.uniform(-14, 14), (j + .5) * 512 + r.uniform(-14, 14), 1 if (i + j) % 2 else -1, 1.0)
    im = P.pull(uneven=.5); Image.fromarray(im).save(f'{OUT}/wall_1935.jpg', quality=93)
    B = Print(4096, 512, dict(stem=(112, 84, 52), a=(178, 98, 48), ad=(132, 62, 34), g=(122, 120, 66), gd=(86, 88, 50), y=(200, 150, 70), yl=(224, 190, 120), berry=(150, 44, 34), bd=(96, 26, 24), line=(140, 104, 62)), (221, 207, 174), 12); r = B.r
    path = [(x, 250 + 46 * math.sin(x / 4096 * 2 * math.pi * 5)) for x in range(-40, 4140, 40)]; B.line('stem', path, 7)
    for x in range(30, 4096, 74):
        y = 250 + 46 * math.sin(x / 4096 * 2 * math.pi * 5); up = r.choice((-1, 1)); a = up * r.uniform(.6, 1.5); b, d, l = r.choice((('a', 'ad', 'yl'), ('g', 'gd', 'yl'), ('y', 'a', 'yl'), ('a', 'ad', 'y'))); B.leaf(x, y, r.uniform(105, 160), a, b, d, l, .52)
        if r.random() < .6:
            for k in range(r.randint(2, 4)): c = (x + r.uniform(-34, 44), y - up * r.uniform(48, 108)); B.line('stem', [(x, y), c], 2.6); B.blob('berry', *c, 12, 12, n=12); B.crescent('bd', *c, 12, .8, 1.8, 6)
    B.line('line', [(-10, 470), (4110, 470)], 7); B.line('line', [(-10, 488), (4110, 488)], 3); B.line('line', [(-10, 22), (4110, 22)], 5); Image.fromarray(B.pull(uneven=.3)).save(f'{OUT}/wall_1935_border.jpg', quality=93)
for f in sys.argv[2:] or ('1900', '1935'): globals()['paper_' + f]()
