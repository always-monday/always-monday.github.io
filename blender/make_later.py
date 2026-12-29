"""Patterns for the years after 1940: papers, vinyl, curtains, the view as the chimneys go cold.   python3 make_later.py <patterns dir>"""
import sys, math, random, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import gaussian_filter as gf, map_coordinates as mc
OUT = sys.argv[1]
def fbm(h, w, p, seed):
    r = np.random.default_rng(seed); f = np.fft.fftfreq(h)[:, None] ** 2 + np.fft.fftfreq(w)[None] ** 2; f[0, 0] = 1; a = np.fft.ifft2(np.fft.fft2(r.normal(size=(h, w))) / f ** p).real; lo, hi = np.percentile(a, (1, 99)); return ((a - lo) / (hi - lo)).clip(0, 1)
def ink(im, seed, k=.05, g=.02):
    a = np.asarray(im.convert('RGB')).astype(np.float32); h, w = a.shape[:2]; a *= (1 - k + 2 * k * fbm(h, w, .9, seed))[..., None] * (1 + g * np.random.default_rng(seed).normal(size=(h, w)))[..., None]; return Image.fromarray(a.clip(0, 255).astype('uint8'))
def save(im, n): im.save(f'{OUT}/{n}', quality=93); print(n, im.size)

def paper70():
    """Machine-printed vinyl paper, 53 cm drop: big flat flower heads in orange, brown and mustard."""
    N = 1060; S = 2; im = Image.new('RGB', (N * S, N * S), (226, 208, 166)); d = ImageDraw.Draw(im); O, B, M, C = (206, 98, 32), (104, 58, 30), (214, 156, 48), (238, 222, 184)
    def disc(x, y, r, c, sx=1, a=0, n=48):
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                p = [(x + ox + (r * sx * math.cos(t) * math.cos(a) - r * math.sin(t) * math.sin(a)), y + oy + (r * sx * math.cos(t) * math.sin(a) + r * math.sin(t) * math.cos(a))) for t in [2 * math.pi * k / n for k in range(n)]]; d.polygon([(u * S, v * S) for u, v in p], fill=c)
    for x, y, r, pal in ((265, 265, 215, (O, C, B, M)), (795, 795, 215, (O, C, B, M)), (795, 265, 150, (M, B, C, O)), (265, 795, 150, (M, B, C, O))):
        for k in range(8): a = k * math.pi / 4 + .2; disc(x + math.cos(a) * r * .60, y + math.sin(a) * r * .60, r * .42, pal[0], .60, a + math.pi / 2)
        for k in range(8): a = k * math.pi / 4 + .2; disc(x + math.cos(a) * r * .60, y + math.sin(a) * r * .60, r * .27, pal[1], .55, a + math.pi / 2)
        disc(x, y, r * .36, pal[2]); disc(x, y, r * .25, pal[3]); disc(x, y, r * .11, pal[2])
    for x, y in ((530, 265), (530, 795), (0, 265), (0, 795), (265, 530), (795, 530), (265, 0), (795, 0)): disc(x, y, 26, B); disc(x, y, 15, M)
    save(ink(im.resize((N, N), Image.LANCZOS).filter(ImageFilter.GaussianBlur(.7)), 3), 'wall_1970.jpg')
def vinyl63():
    """Sheet vinyl printed as tiles, 60 cm repeat: two tones with a small star where four meet."""
    N = 960; S = 2; im = Image.new('RGB', (N * S, N * S), (196, 180, 146)); d = ImageDraw.Draw(im); T = N * S // 2
    for i in range(2):
        for j in range(2):
            if (i + j) % 2: d.rectangle((i * T, j * T, (i + 1) * T, (j + 1) * T), fill=(140, 82, 48))
    r = random.Random(4)
    for _ in range(5200): x, y = r.random() * N * S, r.random() * N * S; a = r.random() * 6.3; L = r.uniform(4, 22); q = im.getpixel((int(x) % (N * S), int(y) % (N * S))); k = r.choice((.80, .88, 1.14)); d.line((x, y, x + math.cos(a) * L, y + math.sin(a) * L), fill=tuple(int(min(255, c * k)) for c in q), width=r.choice((2, 3, 5)))
    for i in range(3):
        for j in range(3):
            x, y = i * T, j * T; d.polygon([(x + math.cos(k * math.pi / 8) * (88 if k % 4 == 0 else 26 if k % 2 else 44), y + math.sin(k * math.pi / 8) * (88 if k % 4 == 0 else 26 if k % 2 else 44)) for k in range(16)], fill=(52, 38, 28))
    for i in range(3): d.line((i * T, 0, i * T, N * S), fill=(96, 74, 52), width=4); d.line((0, i * T, N * S, i * T), fill=(96, 74, 52), width=4)
    save(ink(im.resize((N, N), Image.LANCZOS), 5, .07), 'vinyl_1963.jpg')
def vinyl88():
    """Cushioned vinyl got up as quarry tiles, 60 cm repeat."""
    N = 960; S = 2; im = Image.new('RGB', (N * S, N * S), (118, 100, 84)); d = ImageDraw.Draw(im); r = random.Random(8); n = 4; T = N * S / n
    for i in range(n):
        for j in range(n): k = r.uniform(.86, 1.10); c = tuple(int(v * k) for v in (166, 104, 76)); d.rounded_rectangle((i * T + 7, j * T + 7, (i + 1) * T - 7, (j + 1) * T - 7), 14, fill=c)
    a = np.asarray(im.resize((N, N), Image.LANCZOS)).astype(np.float32) * (.86 + .28 * fbm(N, N, 1.0, 11))[..., None]; save(ink(Image.fromarray(a.clip(0, 255).astype('uint8')), 6, .05), 'vinyl_1988.jpg')
def drape70():
    """Curtain cotton, 40 cm repeat: stacked arches."""
    N = 800; S = 2; im = Image.new('RGB', (N * S, N * S), (232, 214, 172)); d = ImageDraw.Draw(im); pal = ((198, 88, 28), (232, 214, 172), (222, 158, 52), (112, 60, 30))
    for row in range(-1, 5):
        for col in range(-1, 5):
            cx = (col * 400 + (row % 2) * 200) * S / 2 + 200 * S / 2; cy = (row * 200 + 200) * S
            for k, R in enumerate((196, 150, 104, 58)): r_ = R * S / 2 * 1.0; d.pieslice((cx - r_, cy - r_, cx + r_, cy + r_), 180, 360, fill=pal[k])
    save(ink(im.resize((N, N), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1)), 7), 'drape_1970.jpg')
def border88():
    """A paper border of the late 1980s: peach ribbon, dusty flowers, sage leaves. 53 x 13 cm."""
    W, H = 1060, 264; im = Image.new('RGB', (W, H), (232, 218, 192)); d = ImageDraw.Draw(im); r = random.Random(2)
    for y in (0, 14, H - 28, H - 14): d.rectangle((0, y, W, y + 8), fill=(196, 128, 104) if y in (0, H - 14) else (150, 164, 130))
    def leaf(x, y, a, L, c):
        for o in (-W, 0, W): p = [(x + o + math.cos(a) * L * t - math.sin(a) * L * .20 * math.sin(math.pi * t) * s, y + math.sin(a) * L * t + math.cos(a) * L * .20 * math.sin(math.pi * t) * s) for s, ts in ((1, range(0, 11)), (-1, range(10, -1, -1))) for t in [q / 10 for q in ts]]; d.polygon(p, fill=c)
    for k in range(8):
        x = 66 + k * 132.5; y = H / 2 + 22 * math.sin(k * math.pi)
        for q in range(6): leaf(x, y, r.uniform(0, 6.3), r.uniform(44, 70), r.choice(((140, 156, 118), (118, 138, 104), (164, 174, 136))))
        for R, c in ((30, (206, 138, 116)), (22, (222, 166, 142)), (13, (198, 118, 98)), (6, (168, 84, 70))):
            for a in range(5): t = a * 2 * math.pi / 5 + k; d.ellipse((x + math.cos(t) * R * .5 - R * .62, y + math.sin(t) * R * .5 - R * .62, x + math.cos(t) * R * .5 + R * .62, y + math.sin(t) * R * .5 + R * .62), fill=c)
    save(ink(im.filter(ImageFilter.GaussianBlur(1.1)), 9), 'border_1988.jpg')

W, H = 1500, 1300; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def lay(b, m, col, soft=.8, tex=None):
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(soft))).astype(np.float32)[..., None] / 255; c = np.array(col, np.float32); c = c if tex is None else c * tex[..., None]; return b * (1 - m) + c * m
def view(year, sky0, sky1, stacks, mills, tones, solar=False, trees=False, tower=False, turbines=False, aerials=False):
    """The street from the same window, year by year: the light is cleaner, the stacks fewer."""
    g = (yy / H)[..., None]; a = np.array(sky0) * (1 - g) + np.array(sky1) * g; a = a * (.93 + .12 * fbm(H, W, 1.3, 21 + year % 7)[..., None]); tx = .88 + .24 * fbm(H, W, .75, year); r = random.Random(year); nd = Image.new('L', (W, H), 0); n_ = ImageDraw.Draw(nd)
    def layer(fn, col, soft=.9): nonlocal a; m = Image.new('L', (W, H), 0); fn(ImageDraw.Draw(m)); a = lay(a, m, col, soft, tx)
    layer(lambda d: d.polygon([(0, 700)] + [(x, 610 + 60 * math.sin(x / 330 + 1) + 26 * math.sin(x / 140)) for x in range(0, W + 1, 20)] + [(W, 700), (W, H), (0, H)], fill=255), tones[0], 2.4)                  # the moor behind the town
    if turbines:
        for x, y, s in ((330, 470, 1.), (470, 500, .8), (1180, 480, .95), (1310, 505, .75)): layer(lambda d: ([d.line((x, y, x, y + 150 * s), fill=255, width=5)] + [d.line((x, y, x + math.cos(t) * 74 * s, y + math.sin(t) * 74 * s), fill=255, width=4) for t in (x * .1, x * .1 + 2.094, x * .1 + 4.189)]), (236, 238, 240), 1.0)
    for x, top, w in stacks: layer(lambda d: (d.polygon([(x - w * .62, top), (x + w * .62, top), (x + w, 900), (x - w, 900)], fill=255), d.rectangle((x - w * .82, top, x + w * .82, top + 16), fill=255)), tones[1])
    if tower:
        for x, top in ((1080, 360), (1240, 410)):
            layer(lambda d: d.rectangle((x, top, x + 110, 900), fill=255), tones[4])
            def win(d):
                for f in range(16):
                    for b in range(5):
                        q = (x + 8 + b * 20, top + 14 + f * 27, x + 22 + b * 20, top + 27 + f * 27); d.rectangle(q, fill=255)
                        if r.random() < .5: n_.rectangle(q, fill=r.randint(120, 255))
            layer(win, tuple(c * .66 for c in tones[4]), .7)
    for x0, x1, top, fl, bays in mills:
        layer(lambda d: d.rectangle((x0, top, x1, 960), fill=255), tones[2])
        def win(d):
            for f in range(fl):
                for b in range(bays):
                    X = x0 + 16 + b * (x1 - x0 - 26) / bays; Y = top + 22 + f * 56; q = (X, Y, X + (x1 - x0) / bays * .56, Y + 34); d.rectangle(q, fill=255)
                    if r.random() < (.75 if year > 2000 else .22): n_.rectangle(q, fill=r.randint(110, 255))
        layer(win, tuple(c * .60 for c in tones[2]) if year < 2000 else (150, 170, 186), .7)
    hz = np.exp(-((yy - 770) / 200.) ** 2)[..., None] * (.30 if year < 2000 else .14); a = a * (1 - hz) + np.array(sky1) * hz
    def roofs(y, h, tone, n, seed):
        q = random.Random(seed); step = W / n; P = []
        def body(d):
            d.rectangle((0, y + h, W, H), fill=255)
            for i in range(-1, n + 1):
                X = i * step + q.uniform(-8, 8); P.append(X); d.polygon([(X, y + h), (X + step * .12, y), (X + step * .92, y), (X + step * 1.04, y + h)], fill=255); cx = X + step * .5; d.rectangle((cx - 22, y - 56, cx + 22, y + 4), fill=255); [d.rectangle((cx + p - 3, y - 74, cx + p + 3, y - 54), fill=255) for p in (-15, -5, 5, 15)]
        layer(body, tone)
        if aerials: layer(lambda d: [(d.line((X + step * .5 + 12, y - 150, X + step * .5 + 12, y - 50), fill=255, width=3), [d.line((X + step * .5 - 18 + 0, y - 146 + k * 10, X + step * .5 + 42, y - 146 + k * 10), fill=255, width=2) for k in range(4)]) for X in P], (58, 56, 56), .6)
        if solar: layer(lambda d: [d.polygon([(X + step * .30, y + h * .80), (X + step * .36, y + h * .22), (X + step * .80, y + h * .22), (X + step * .84, y + h * .80)], fill=255) for X in P[::2]], (32, 42, 66), .7)
    if trees:
        for k in range(9): x = 60 + k * 175 + r.uniform(-40, 40); y = 850 + r.uniform(-20, 20); layer(lambda d: [d.line((x, y + 90, x + math.cos(t) * L, y + 90 - abs(math.sin(t)) * L * 1.5), fill=190, width=2) for t, L in [(r.uniform(.5, 2.6), r.uniform(50, 100)) for _ in range(46)]], (96, 88, 80), 1.6)
    roofs(800, 70, tones[3], 7, 2); roofs(945, 110, tones[5], 4, 9); q = np.random.default_rng(4); n = lambda s: (lambda x: x / x.std())(gf(q.normal(size=(H, W)), s)); dx, dy = n(9) * .6 + n(2.5) * .4, n(9) * .6 + n(2.5) * .4
    a = np.stack([gf(mc(a[..., c], [yy + dy, xx + dx], order=1, mode='nearest'), 1.6) for c in range(3)], -1); save(Image.fromarray(a.clip(0, 255).astype('uint8')), f'skyline_{year}.jpg')
    lin = (a / 255).clip(0, 1) ** 2.2; L = lin.mean(-1); glow = np.exp(-((yy - 640) / 330.) ** 2); warm = (1.0, .62, .26) if year < 2000 else (.95, .82, .68); s = (.004 + (.022 if year < 2000 else .013) * glow)[..., None] * np.array(warm); out = s * (np.clip(L / .5, 0, 1.1) ** 1.3)[..., None]
    w = np.asarray(nd.filter(ImageFilter.GaussianBlur(1.4))).astype(np.float32) / 255; ht = np.random.default_rng(year); hs = Image.new('L', (W, H), 0); hd = ImageDraw.Draw(hs)
    for _ in range(9 if year < 2000 else 13): x, y = ht.integers(40, W - 60), int(ht.choice((890, 900, 1090, 1110))); hd.rectangle((x, y, x + 26, y + 36), fill=int(ht.integers(140, 255)))
    w = np.maximum(w, np.asarray(hs.filter(ImageFilter.GaussianBlur(1.4))).astype(np.float32) / 255); out = out + (w * .34 + gf(w, 14) * .18)[..., None] * np.array((1.0, .72, .40) if year < 2000 else (1.0, .84, .62))
    if year < 2000:
        for x in (180, 620, 1100, 1430): b = np.exp(-(((xx - x) / 9) ** 2 + ((yy - 860) / 9) ** 2)) * 1.4 + np.exp(-(((xx - x) / 70) ** 2 + ((yy - 860) / 70) ** 2)) * .10; out = out + b[..., None] * np.array((1.0, .50, .10))        # sodium street lamps
    save(Image.fromarray(((out.clip(0, 1) ** (1 / 2.2)) * 255).astype('uint8')), f'skyline_night_{year}.jpg')
def screens():
    """What is on: a grey face reading the news, out of focus. And the colours children bring home."""
    # the figure from make_tv.py, put in a dark suit and combed, then sent through a small cathode ray tube
    q = np.asarray(Image.open(os.path.join(OUT, 'news_src.png')).convert('RGB')).astype(np.float32); K = 2; g = q @ np.array((.30, .55, .15), np.float32); H, W = g.shape; yy, xx = np.mgrid[0:H, 0:W]
    shirt = gf(((q[..., 2] - q[..., 0] > 18) & (yy > 236)).astype(np.float32), 1.2); g = g * (1 - shirt) + shirt * (g * .34 + 4)
    def paint(pts, v, soft=1.0): m = Image.new('L', (W * K, H * K), 0); ImageDraw.Draw(m).polygon([(x * K, y * K) for x, y in pts], fill=255); k = gf(np.asarray(m.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255, soft); return g * (1 - k) + k * v
    L_, R_ = gf(g, 5)[:, 250:251], gf(g, 5)[:, 402:403]; wall = L_ + (R_ - L_) * np.clip((xx - 250) / 152, 0, 1); e = ((xx - 325) / 49) ** 2 + ((yy - 146) / 41) ** 2; hair = (yy < 172) & (q[..., 0] < 210) & (np.abs(q[..., 0] - q[..., 2]) > 14) & (e > 1); k = gf(((yy < 178) & (xx > 258) & (xx < 396) & (e > 1)).astype(np.float32), .8); g = g * (1 - k) + k * wall
    cap = (e <= 1) & (yy < 150 - 10 * np.cos((xx - 318) / 22)); k = gf(cap.astype(np.float32), 1.4); g = g * (1 - k) + k * (44 + 26 * np.exp(-(((xx - 306) / 16) ** 2 + ((yy - 118) / 9) ** 2)) + 7 * np.sin(xx * .5 + yy * .2))
    for x0, w0 in ((283, 4), (367, 4)): k = gf(((np.abs(xx - x0 - (150 - yy) * .05 * (1 if x0 < 300 else -1)) < w0) & (yy > 132) & (yy < 180)).astype(np.float32), 1.5); g = g * (1 - k) + k * 48
    g = paint([(289, 246), (361, 246), (329, 352), (321, 352)], 205); g = paint([(316, 262), (334, 262), (341, 335), (325, 356), (311, 335)], 62); g = paint([(314, 256), (336, 256), (331, 271), (319, 271)], 50, .6); g = paint([(287, 242), (322, 262), (304, 280), (284, 256)], 222, .7); g = paint([(363, 242), (328, 262), (346, 280), (366, 256)], 214, .7)
    g = paint([(280, 246), (290, 250), (323, 358), (296, 322), (300, 306), (270, 290)], 30, .7); g = paint([(370, 246), (360, 250), (327, 358), (354, 322), (350, 306), (380, 290)], 26, .7)
    im = Image.fromarray(g.clip(0, 255).astype('uint8')).crop((115, 62, 535, 377)).resize((480, 360), Image.LANCZOS); y, x = np.mgrid[0:360, 0:480]; d = np.asarray(im).astype(np.float32); d = gf(d, 1.5); d = d + .35 * np.clip(np.roll(d, 3, 1) - gf(d, 6), 0, 60); d = 128 + (d - 118) * 1.16
    d = d * (1 + .07 * np.sin(y * math.pi / 1.5)) * (1.10 - .42 * (((x - 240) / 300) ** 2 + ((y - 180) / 230) ** 2)) + np.random.default_rng(1).normal(size=d.shape) * 6; save(Image.fromarray(d.clip(0, 255).astype('uint8')).convert('RGB'), 'tv_1970.jpg')
    im = Image.new('RGB', (420, 594), (246, 243, 236)); d = ImageDraw.Draw(im); r = random.Random(3)
    def crayon(p, c, w=7):
        for _ in range(3): d.line([(u + r.uniform(-2, 2), v + r.uniform(-2, 2)) for u, v in p], fill=c, width=w - 2)
    crayon([(110, 330), (110, 520), (310, 520), (310, 330), (110, 330)], (196, 60, 48)); crayon([(95, 335), (210, 220), (325, 335)], (60, 80, 160)); crayon([(185, 520), (185, 430), (235, 430), (235, 520)], (120, 72, 40)); crayon([(20, 540), (400, 540)], (70, 150, 70), 14)
    for k in range(9): t = k * .7; crayon([(340 + 34 * math.cos(t), 90 + 34 * math.sin(t)), (340 + 66 * math.cos(t), 90 + 66 * math.sin(t))], (240, 180, 40))
    d.ellipse((308, 58, 372, 122), fill=(246, 196, 60)); save(im, 'kid_2026.jpg')
def calendars():
    """December three times, and one invitation."""
    F_ = lambda s, b=False: ImageFont.truetype('/System/Library/Fonts/Supplemental/' + ('Georgia Bold.ttf' if b else 'Georgia.ttf'), s); H_ = lambda s: ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', s)
    def month(d, x, y, w, h, first, col, red, marks=(), f=30, font=H_):
        for k, n in enumerate('MTWTFSS'): d.text((x + w * (k + .5) / 7, y), n, font=font(f - 4), fill=red if k == 6 else col, anchor='mm')
        for n in range(1, 32):
            q = first + n - 1; cx, cy = x + w * (q % 7 + .5) / 7, y + h * (q // 7 + 1) / 6; d.text((cx, cy), str(n), font=font(f), fill=red if q % 7 == 6 else col, anchor='mm')
            if n in marks: d.ellipse((cx - f * .9, cy - f * .8, cx + f * .9, cy + f * .8), outline=(40, 60, 150), width=4)
    def scene(W, H, src, warm, k=1.0):                                                   # a printed landscape: the hills above the town
        im = Image.open(f'{OUT}/{src}').convert('RGB'); w, h = im.size; im = im.crop((int(w * .97 - h * .62 * W / H), int(h * .10), int(w * .97), int(h * .72))).resize((W, H), Image.LANCZOS); a = np.asarray(im).astype(np.float32) / 255; g = a.mean(2, keepdims=True); a = (g + (a - g) * 1.7 * k) * np.array(warm); return Image.fromarray((np.clip(a * 1.05, 0, 1) * 255).astype('uint8'))
    im = Image.new('RGB', (560, 840), (236, 226, 200)); im.paste(scene(520, 400, 'skyline_1970.jpg', (1.12, 1.0, .74)), (20, 20)); d = ImageDraw.Draw(im); d.text((280, 462), 'DECEMBER', font=F_(52, True), fill=(120, 40, 20), anchor='mm'); month(d, 30, 520, 500, 280, 1, (40, 34, 28), (190, 50, 30), (7, 19)); save(im, 'cal_1970.jpg')
    im = Image.new('RGB', (600, 846), (246, 244, 236)); im.paste(scene(600, 440, 'skyline_1970.jpg', (.92, 1.0, 1.10), 1.3), (0, 0)); d = ImageDraw.Draw(im); d.text((40, 488), 'December', font=F_(48), fill=(30, 60, 80), anchor='lm'); month(d, 30, 550, 540, 260, 4, (40, 44, 50), (180, 40, 40), (8, 15, 21)); r = random.Random(5)
    for _ in range(7): x, y = r.uniform(60, 500), r.uniform(590, 800); d.line([(x + 9 * k, y + r.uniform(-5, 5)) for k in range(6)], fill=(30, 50, 140), width=2)
    save(im, 'cal_1989.jpg')
    im = Image.new('RGB', (720, 1014), (248, 247, 243)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 720, 118), fill=(34, 70, 72)); d.text((36, 60), 'December', font=F_(58), fill=(245, 242, 232), anchor='lm'); cols = ((196, 84, 48), (52, 104, 130), (196, 150, 40), (88, 130, 84))
    for k, c in enumerate(cols): x = 86 + k * 158; d.rectangle((x + 4, 130, x + 152, 162), fill=c)
    for n in range(31):
        y = 170 + n * 27; d.line((0, y, 720, y), fill=(200, 200, 194), width=1); d.text((44, y + 14), f'{"TWTFSSM"[n % 7]} {n + 1}', font=H_(17), fill=(190, 60, 50) if n % 7 in (4, 5) else (70, 70, 70), anchor='mm')
        for k, c in enumerate(cols):
            if r.random() < .30: x = 96 + k * 158 + r.uniform(0, 20); L = r.randint(5, 14); d.line([(x + 8 * j, y + 14 + r.uniform(-6, 6)) for j in range(L)], fill=tuple(int(q * .7) for q in c), width=3)
    [d.line((86 + k * 158, 118, 86 + k * 158, 1014), fill=(200, 200, 194), width=2) for k in range(5)]; save(im, 'cal_2026.jpg')
    im = Image.new('RGB', (432, 600), (240, 232, 214)); d = ImageDraw.Draw(im); d.rectangle((18, 18, 414, 582), outline=(150, 110, 50), width=5); [d.ellipse((216 + 120 * math.cos(q * .7) - 26, 210 + 120 * math.sin(q * .7) - 26, 216 + 120 * math.cos(q * .7) + 26, 210 + 120 * math.sin(q * .7) + 26), fill=((64, 104, 74), (180, 80, 60), (200, 150, 60))[q % 3]) for q in range(9)]; [d.line((90 + 20 * (q % 2), 400 + 40 * q, 342 - 20 * (q % 2), 400 + 40 * q), fill=(90, 80, 66), width=6) for q in range(4)]; save(im, 'card_2026.jpg')
if __name__ == '__main__':
    if 'calendars' in sys.argv: calendars(); sys.exit()
    paper70(); vinyl63(); vinyl88(); drape70(); border88(); screens()
    view(1970, (186, 192, 196), (222, 216, 200), [(610, 180, 34), (1390, 330, 26)], [(300, 880, 560, 6, 17)], ((168, 168, 158), (150, 132, 114), (150, 124, 100), (120, 104, 94), (178, 174, 166), (78, 70, 66)), tower=True, aerials=True)
    view(2026, (150, 182, 214), (226, 228, 224), [(610, 180, 34)], [(300, 880, 560, 6, 17)], ((146, 156, 140), (164, 112, 84), (172, 116, 86), (118, 108, 104), (190, 190, 188), (80, 78, 82)), solar=True, trees=True, turbines=True)
