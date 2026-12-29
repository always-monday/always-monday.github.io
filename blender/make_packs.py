"""Paper goods of an invented grocer, a page of work on a laptop, a newsreader who moves, and today's view from the window.
python3 make_packs.py <patterns dir>      Every brand here is made up."""
import sys, math, random, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
from scipy.ndimage import gaussian_filter as gf, map_coordinates as mc, zoom
OUT = sys.argv[1]; SUP = '/System/Library/Fonts/Supplemental/'
def F(name, s, i=0):
    try: return ImageFont.truetype(SUP + name, s, index=i)
    except OSError: return ImageFont.load_default(s)
def cloud(w, h, seed, p=1.2):
    r = np.random.default_rng(seed); f = np.fft.fftfreq(h)[:, None] ** 2 + np.fft.fftfreq(w)[None] ** 2; f[0, 0] = 1; s = np.fft.ifft2(np.fft.fft2(r.normal(size=(h, w))) / f ** p).real; a, b = np.percentile(s, (1, 99)); return ((s - a) / (b - a)).clip(0, 1)
def fit(d, xy, text, font, width, fill, anchor='mm', stroke=0, sf=None, size=200):
    while size > 8 and d.textlength(text, font=F(*font[:1], size, *font[1:])) > width: size -= 3
    d.text(xy, text, font=F(*font[:1], size, *font[1:]), fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sf); return size
def worn(im, seed, k=1.):
    """Handled card: rubbed edges, a crease, ink that is not quite flat."""
    a = np.asarray(im.convert('RGB')).astype(float); h, w = a.shape[:2]; n = cloud(w, h, seed)[..., None]; a *= .93 + .10 * n; y, x = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)) + 9 * (cloud(w, h, seed + 5, .7) - .5) * 2; m = np.clip(1 - e / (5 * k), 0, 1)[..., None] * .75; a = a * (1 - m) + np.array((214, 204, 184)) * m
    c = cloud(w, h, seed + 9, .9); s = (np.abs(c - .52) < .0035 * k)[..., None] * .22; a = a * (1 - s) + 225 * s; return Image.fromarray(a.clip(0, 255).astype('uint8'))
def save(im, f): im.convert('RGB').save(f'{OUT}/{f}', quality=92); print(f, im.size)
def lines(d, x, y, w, n, col, seed=0, h=4, gap=11):
    r = random.Random(seed)
    for k in range(n): d.rectangle((x, y + k * gap, x + w * (r.uniform(.75, 1) if k < n - 1 else r.uniform(.3, .6)), y + k * gap + h), fill=col)

def cereal():
    W, H = 760, 1120; im = Image.new('RGB', (W, H), (222, 160, 34)); d = ImageDraw.Draw(im); cx, cy = W / 2, 560
    for k in range(28): a, b = 2 * math.pi * k / 28, 2 * math.pi * (k + .5) / 28; d.polygon([(cx, cy), (cx + 1200 * math.cos(a), cy + 1200 * math.sin(a)), (cx + 1200 * math.cos(b), cy + 1200 * math.sin(b))], fill=(236, 184, 62))
    d.ellipse((90, 330, 670, 910), fill=(196, 54, 26)); d.ellipse((108, 348, 652, 892), fill=(240, 226, 188)); r = random.Random(4)
    d.pieslice((150, 480, 610, 900), 0, 180, fill=(44, 86, 120)); d.ellipse((150, 620, 610, 740), fill=(236, 232, 220)); d.ellipse((172, 632, 588, 726), fill=(248, 244, 232))
    for _ in range(230):
        a, q = r.uniform(0, 6.28), math.sqrt(r.random()); x, y = 380 + 190 * q * math.cos(a), 676 + 40 * q * math.sin(a) - 26 * (1 - q); s = r.uniform(12, 22); c = r.choice(((206, 128, 34), (224, 152, 52), (186, 106, 26), (234, 172, 74))); t = r.uniform(0, 3.1); d.polygon([(x + s * (.8 + .4 * r.random()) * math.cos(t + u), y + s * .62 * math.sin(t + u)) for u in (0, .9, 1.9, 2.8, 3.9, 5.1)], fill=c, outline=(150, 82, 18))
    d.line((560, 600, 690, 440), fill=(170, 170, 172), width=20); d.ellipse((662, 396, 728, 470), fill=(190, 190, 192))
    d.rectangle((0, 40, W, 280), fill=(24, 92, 58)); d.rectangle((0, 40, W, 52), fill=(240, 226, 188)); d.rectangle((0, 268, W, 280), fill=(240, 226, 188)); fit(d, (cx, 130), 'Meadow', ('SuperClarendon.ttc', 2), 560, (250, 238, 200)); fit(d, (cx, 226), 'CORN FLAKES', ('Futura.ttc', 4), 520, (244, 196, 60), size=70)
    d.text((cx + 76, 962), 'Ready in a moment', font=F('Brush Script.ttf', 66), fill=(140, 30, 16), anchor='mm'); d.ellipse((30, 860, 190, 1020), fill=(196, 54, 26)); d.text((110, 922), '3d', font=F('Futura.ttc', 62, 4), fill=(250, 240, 210), anchor='mm'); d.text((110, 972), 'OFF', font=F('Futura.ttc', 36, 4), fill=(250, 240, 210), anchor='mm'); d.text((cx, 1056), 'NET WEIGHT 12 oz', font=F('GillSans.ttc', 34, 1), fill=(70, 40, 14), anchor='mm'); save(worn(im, 1), 'pack_cereal.jpg')
    s = Image.new('RGB', (240, 1120), (222, 160, 34)); d = ImageDraw.Draw(s); d.rectangle((0, 40, 240, 280), fill=(24, 92, 58)); fit(d, (120, 150), 'Meadow', ('SuperClarendon.ttc', 2), 190, (250, 238, 200)); d.rectangle((24, 330, 216, 1060), fill=(240, 228, 196)); d.text((120, 366), 'EVERY MORNING', font=F('GillSans.ttc', 21, 1), fill=(120, 40, 20), anchor='mm'); [lines(d, 40, 400 + 210 * k, 160, 14, (112, 92, 66), k) for k in range(3)]; save(worn(s, 2), 'pack_cereal_side.jpg')

def powder(f, name, sub, c0, c1, c2, seed, W=600, H=880, font=('Futura.ttc', 4), star=True):
    im = Image.new('RGB', (W, H), c0); d = ImageDraw.Draw(im); cx, cy = W / 2, H * .40
    if star:
        for r_, c in ((W * .60, c1), (W * .44, c0), (W * .40, c1)): d.polygon([(cx + (r_ if k % 2 == 0 else r_ * .80) * math.cos(math.pi * k / 18), cy + (r_ if k % 2 == 0 else r_ * .80) * math.sin(math.pi * k / 18)) for k in range(36)], fill=c)
    else: d.rectangle((0, H * .22, W, H * .56), fill=c1)
    t = Image.new('L', (W * 2, 400), 0); td = ImageDraw.Draw(t); fit(td, (W, 200), name, font, W * (.80 if star else .86), 255, size=330); t = t.rotate(9 if star else 0, resample=Image.BICUBIC, center=(W, 200)).crop((W // 2, 0, W * 3 // 2, 400)); sh = ImageChops.offset(t, 7, 7); y0 = int(cy - 200); im.paste(tuple(int(q * .25) for q in c0), (0, y0), sh); im.paste(c2, (0, y0), t)
    d = ImageDraw.Draw(im); fit(d, (cx, H * .735), sub, ('GillSans.ttc', 1), W * .80, c1, size=44); lines(d, W * .18, H * .79, W * .64, 5, tuple(int(a * .5 + b * .5) for a, b in zip(c0, c1)), seed); d.text((cx, H * .93), 'NET 1 lb 4 oz' if star else 'NET 500 g', font=F('GillSans.ttc', 30, 1), fill=c1, anchor='mm'); save(worn(im, seed), f)
def tealabel():
    W, H = 760, 560; im = Image.new('RGB', (W, H), (22, 84, 48)); d = ImageDraw.Draw(im); d.rectangle((22, 22, W - 22, H - 22), outline=(206, 172, 84), width=7); d.rectangle((36, 36, W - 36, H - 36), outline=(206, 172, 84), width=2); d.text((W / 2, 130), 'TARN & SON', font=F('Copperplate.ttc', 62, 1), fill=(226, 200, 120), anchor='mm'); d.ellipse((W / 2 - 150, 180, W / 2 + 150, 400), fill=(214, 194, 146)); d.polygon([(W / 2 - 130, 360), (W / 2 - 40, 240), (W / 2 + 10, 310), (W / 2 + 60, 256), (W / 2 + 134, 350)], fill=(60, 104, 90)); d.rectangle((W / 2 - 146, 340, W / 2 + 146, 366), fill=(96, 140, 150)); d.text((W / 2, 460), 'BREAKFAST TEA', font=F('Baskerville.ttc', 56, 1), fill=(240, 226, 190), anchor='mm'); save(worn(im, 6), 'pack_tea.jpg')

def laptop():
    W, H = 1220, 784; im = Image.new('RGB', (W, H), (246, 247, 249)); d = ImageDraw.Draw(im); sm = lambda s, i=0: F('GillSans.ttc', s, i); d.rectangle((0, 0, W, 46), fill=(226, 229, 234)); [d.ellipse((18 + 26 * k, 15, 34 + 26 * k, 31), fill=c) for k, c in enumerate(((224, 96, 84), (228, 184, 70), (96, 184, 92)))]; d.rounded_rectangle((330, 9, 890, 37), 9, fill=(250, 250, 251)); d.text((610, 23), 'Quarterly report  –  shared', font=sm(18), fill=(90, 96, 104), anchor='mm')
    d.rectangle((0, 46, 210, H), fill=(34, 44, 58)); r = random.Random(3)
    for k, t in enumerate(('Inbox  12', 'Calendar', 'Documents', 'Team', 'Payroll', 'Orders', 'Archive')): d.rounded_rectangle((14, 74 + 48 * k, 196, 110 + 48 * k), 6, fill=(58, 84, 118) if k == 2 else (34, 44, 58)); d.text((36, 92 + 48 * k), t, font=sm(20), fill=(222, 228, 236), anchor='lm')
    d.text((250, 92), 'Orders and returns', font=sm(32, 1), fill=(30, 36, 44), anchor='lm'); lines(d, 250, 128, 560, 5, (150, 156, 164), 4, 7, 17); d.line((250, 470, 840, 470), fill=(170, 176, 184), width=2)
    for k in range(12): h = 60 + 150 * abs(math.sin(k * 1.3 + .5)); d.rectangle((262 + 48 * k, 470 - h, 292 + 48 * k, 470), fill=(74, 134, 176) if k % 4 else (214, 126, 60))
    for k in range(6):
        d.line((250, 510 + 38 * k, 840, 510 + 38 * k), fill=(214, 218, 224), width=2)
        for c in range(4): d.rectangle((262 + 150 * c, 522 + 38 * k, 262 + 150 * c + r.randint(40, 110), 531 + 38 * k), fill=(128, 134, 144))
    d.rectangle((880, 46, W, H), fill=(236, 240, 245)); 
    for k in range(4): y = 80 + 165 * k; c = ((198, 150, 120), (120, 88, 70), (214, 178, 150), (150, 112, 90))[k]; d.rounded_rectangle((900, y, 1200, y + 148), 10, fill=((92, 104, 118), (128, 116, 100), (84, 112, 108), (110, 100, 120))[k]); d.ellipse((1012, y + 28, 1088, y + 112), fill=c); d.pieslice((970, y + 96, 1130, y + 230), 180, 360, fill=((60, 70, 110), (140, 60, 50), (60, 110, 80), (50, 50, 56))[k]); d.pieslice((1006, y + 18, 1094, y + 96), 180, 360, fill=((50, 34, 24), (26, 20, 18), (150, 110, 60), (60, 40, 30))[k]); d.rectangle((900, y + 148, 1200, y + 165), fill=(236, 240, 245))
    save(im, 'laptop.jpg')

def news(n=14):
    """The studio picture again, now speaking: the jaw drops, the head shifts, the picture hums."""
    src = np.asarray(Image.open(f'{OUT}/tv_1970.jpg').convert('L')).astype(np.float32); src = gf(src, (1.1, .6)); H, W = src.shape; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); rng = np.random.default_rng(5); talk = (.0, .7, 1., .3, .8, .1, .0, .9, .5, 1., .2, .6, .0, .3); lum = src; fx, fy = 243, 195
    for k in range(n):
        a = 2 * math.pi * k / n; w = np.exp(-(((xx - fx) / 80) ** 2 + ((yy - 150) / 120) ** 2) ** 2); dx = w * (2.6 * math.sin(a) + 1.0 * math.sin(3 * a)); dy = w * (1.8 * math.cos(2 * a)); jaw = talk[k % 14] * 6.5; m = np.exp(-(((xx - fx) / 30) ** 2 + ((yy - 212) / 20) ** 2) ** 2) * (yy > 193); dy = dy - m * jaw; f = mc(lum, [yy + dy, xx - dx], order=1, mode='nearest'); gap = np.exp(-(((xx - fx - 2.6 * math.sin(a)) / 13) ** 2 + ((yy - 194.5 - jaw * .4) / (1 + jaw * .42)) ** 2) ** 2) * talk[k % 14]; f = f * (1 - .72 * gap); f = gf(f, (0.9, 1.5)); f = f + .35 * (f - gf(f, (0, 6)))      # broadcast ringing
        f *= .90 + .10 * np.cos(yy * math.pi) + .05 * np.cos(2 * math.pi * (yy / H - k / n)); f += rng.normal(0, 7, f.shape) + 3 * gf(rng.normal(0, 1, f.shape), (0, 5)) * 3; v = 1 - .28 * (((xx / W - .5) * 2) ** 2 + ((yy / H - .5) * 2) ** 2) / 2 * 1.4; f = np.clip(f * v + 9, 0, 255); rgb = np.stack([f * .93, f * .98, f * 1.05], -1).clip(0, 255); Image.fromarray(rgb.astype('uint8')).save(f'{OUT}/tv70_{k:02d}.jpg', quality=90)
    print('tv', H, W)

def view():
    """The old mill is flats now. Winter light, low sun from the right."""
    W, H = 1500, 1300; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); r = random.Random(8); c1, c2 = cloud(W, H, 31, 1.35), cloud(W, H, 32, 1.1); sky = np.array((150, 178, 206)) * (1 - (yy / 900).clip(0, 1))[..., None] + np.array((214, 220, 222)) * (yy / 900).clip(0, 1)[..., None]; k = ((c1 * .75 + c2 * .25 - .42) * 2.2).clip(0, 1)[..., None]; a = sky * (1 - k * .8) + np.array((236, 236, 234)) * k * .8; night = np.zeros((H, W, 3), np.float32)
    hill = 640 - 40 * np.sin(xx / 260 + 2.2) - 26 * np.sin(xx / 97) - 9 * np.sin(xx / 31); m = gf(((yy > hill).astype(np.float32)), 1.5)[..., None]; a = a * (1 - m) + (np.array((122, 134, 118)) * (.86 + .28 * cloud(W, H, 7, .9))[..., None]) * m
    im = Image.fromarray(a.clip(0, 255).astype('uint8')); d = ImageDraw.Draw(im); n = Image.new('RGB', (W, H)); nd = ImageDraw.Draw(n)
    for x, y, s in ((330, 470, 1.), (470, 500, .8), (1180, 500, 1.25), (1310, 520, 1.)):
        d.line((x, y, x, y + 150 * s), fill=(232, 234, 236), width=4)
        for q in range(3): t = 2.1 * q + x; d.line((x, y, x + 74 * s * math.cos(t), y + 74 * s * math.sin(t)), fill=(238, 240, 242), width=3)
    b = np.asarray(im).astype(np.float32).copy()
    def brick(x0, y0, x1, y1, col, seed, shade=1.):
        h, w = y1 - y0, x1 - x0; g = np.random.default_rng(seed); bw, bh = 9, 4; rows = np.arange(h) // bh; cols = (np.arange(w)[None] + (rows[:, None] % 2) * bw // 2) // bw; t = g.normal(1, .11, (h // bh + 2, w // bw + 3)); v = t[rows[:, None], cols]; j = ((np.arange(h) % bh == 0)[:, None] * .10); st = cloud(w, h, seed + 1, .9); out = np.array(col)[None, None] * (v * (.80 + .34 * st) - j)[..., None] * shade; b[y0:y1, x0:x1] = out
    brick(596, 170, 648, 562, (156, 84, 58), 3); b[170:562, 596:648] *= np.linspace(.72, 1.18, 52)[None, :, None]; b[160:184, 588:656] = (120, 74, 56); b[230:238, 590:654] = (112, 68, 52); brick(300, 560, 880, 1010, (166, 92, 64), 5); b[548:566, 292:888] = (150, 128, 108); b[566:572, 300:880] *= .6
    fl, bays = 6, 12; ww, wh = 28, 46
    for f in range(fl):
        for q in range(bays):
            X = 318 + q * 47; Y = 590 + f * 70; g = np.linspace(0, 1, wh)[:, None]; refl = np.array((132, 156, 180)) * (1 - g)[..., None] + np.array((70, 78, 88)) * g[..., None]; refl = np.repeat(refl, ww, 1) * r.uniform(.55, 1.25); s = r.random()
            if s < .22: refl[:int(wh * r.uniform(.3, .9))] = np.array((206, 202, 192)) * r.uniform(.8, 1)      # a blind
            elif s < .42: refl[:, :7] = refl[:, -7:] = np.array(r.choice(((168, 150, 130), (120, 128, 140), (176, 120, 96)))) * .9
            elif s < .60: refl *= .5
            b[Y - 5:Y, X - 4:X + ww + 4] = (176, 150, 126); b[Y + wh:Y + wh + 5, X - 4:X + ww + 4] = (188, 176, 160); b[Y:Y + wh, X:X + ww] = refl; b[Y:Y + wh, X - 2:X + 1] *= .45; b[Y:Y + 3, X:X + ww] *= .45; b[Y:Y + wh, X + ww // 2 - 1:X + ww // 2 + 1] = (52, 56, 60); b[Y + wh // 2:Y + wh // 2 + 2, X:X + ww] = (52, 56, 60)
            p = r.random()
            if p < .52:
                col = np.array(r.choice(((255, 196, 120), (255, 214, 160), (255, 176, 92), (232, 236, 255), (150, 180, 255), (255, 206, 140)))) * r.choice((.35, .55, .8, 1.)); lit = np.ones((wh, ww, 3)) * col
                if s < .22: lit[:int(wh * .7)] *= .55
                elif s < .42: lit[:, :9] *= .45; lit[:, -9:] *= .45
                else: lit *= (np.linspace(1.15, .55, wh)[:, None, None]); lit[r.randint(20, 32):, r.randint(2, 10):r.randint(14, 26)] *= .35
                lit[:, ww // 2 - 1:ww // 2 + 1] *= .15; lit[wh // 2:wh // 2 + 2] *= .15; night[Y:Y + wh, X:X + ww] = lit
    def roof(y0, y1, col, seed, chim, sd):
        sl = np.random.default_rng(seed); h = y1 - y0; rows = (np.arange(h) // 7); t = sl.normal(1, .10, (h // 7 + 2, W // 13 + 2)); v = t[rows[:, None], ((np.arange(W)[None] + (rows[:, None] % 2) * 6) // 13).clip(0, W // 13 + 1)]; lines_ = (np.arange(h) % 7 == 0)[:, None] * .22; b[y0:y1] = np.array(col)[None, None] * (v * (.85 + .3 * cloud(W, h, seed + 2, .8)) - lines_)[..., None]; b[y0 - 5:y0 + 2] = np.array(col) * 1.35; rr = random.Random(sd)
        for x in chim: brick(x, y0 - 78, x + 62, y0 + 14, (132, 82, 62), x); b[y0 - 84:y0 - 76, x - 4:x + 66] = (150, 134, 116); [b.__setitem__((slice(y0 - 108, y0 - 84), slice(x + 6 + 15 * q, x + 16 + 15 * q)), np.array((176, 112, 78)) * rr.uniform(.7, 1.1)) for q in range(4)]
    roof(850, 1012, (92, 96, 104), 11, (130, 420, 760, 1090, 1380), 1); roof(1010, H, (70, 72, 80), 14, (250, 690, 1130), 2); im = Image.fromarray(b.clip(0, 255).astype('uint8')); d = ImageDraw.Draw(im)
    for x, y in ((492, 760), (1160, 760)): d.line((x, y + 20, x, y - 60), fill=(60, 62, 66), width=3); [d.line((x - 26 + 3 * q, y - 56 + 7 * q, x + 26 - 3 * q, y - 56 + 7 * q), fill=(70, 72, 76), width=2) for q in range(5)]
    d.ellipse((800, 905, 836, 941), fill=(196, 198, 200)); d.line((818, 923, 838, 905), fill=(90, 90, 94), width=3)
    def tree(x, y, a, L, w):
        if L < 9: return
        x1, y1 = x + L * math.cos(a), y - L * math.sin(a); d.line((x, y, x1, y1), fill=(62, 54, 48), width=max(1, round(w)))
        for q in range(r.choice((2, 2, 3))): tree(x1, y1, a + r.uniform(-.62, .62), L * r.uniform(.66, .84), w * .68)
    tree(1000, 900, 1.6, 86, 11); tree(210, 880, 1.5, 78, 10); a = np.asarray(im).astype(np.float32); haze = np.exp(-((yy - 700) / 190) ** 2)[..., None] * .16; a = a * (1 - haze) + np.array((214, 218, 220)) * haze; a = np.stack([gf(a[..., c], 2.0) for c in range(3)], -1); save(Image.fromarray(a.clip(0, 255).astype('uint8')), 'skyline_2026.jpg')
    L = a.mean(-1, keepdims=True) / 255; base = np.array((.030, .034, .046)) * (.25 + .9 * L) * (1 - .35 / (1 + np.exp(-(yy - 600) / 25)))[..., None] + np.array((.050, .036, .024)) * np.exp(-((yy - 640) / 260) ** 2)[..., None] * (1 / (1 + np.exp((yy - 640) / 30)))[..., None] * .8; N = np.stack([gf(night[..., c] / 255, 1.8) for c in range(3)], -1) ** 1.6; glow = np.stack([gf(N[..., c], 16) for c in range(3)], -1); out = base + N * .62 + glow * .30
    for x, y, q in ((960, 872, 1.), (120, 878, .8)): d2 = np.hypot(xx - x, yy - y)[..., None]; out += np.array((1., .93, .82)) * (np.exp(-(d2 / 7) ** 2) * .9 + .10 / (1 + (d2 / 26) ** 2)) * q
    save(Image.fromarray(((out.clip(0, 1) ** (1 / 2.2)) * 255).astype('uint8')), 'skyline_night_2026.jpg')

cereal(); powder('pack_soap.jpg', 'BRISK', 'WASHES WHITER', (18, 62, 128), (244, 226, 90), (206, 40, 28), 11); powder('pack_starch.jpg', 'Lune', 'COLD WATER STARCH', (190, 38, 28), (238, 230, 208), (22, 40, 90), 12, 560, 820, ('SuperClarendon.ttc', 2)); tealabel()
powder('pack_auto.jpg', 'Zephyr', 'AUTOMATIC  LOW SUDS', (214, 92, 24), (244, 238, 222), (24, 62, 128), 13, 640, 1000, ('Futura.ttc', 4), False); powder('pack_soft.jpg', 'nimbus', 'FABRIC CONDITIONER', (30, 82, 150), (232, 238, 244), (30, 110, 170), 14, 560, 720, ('GillSans.ttc', 1), False); laptop(); news(); view()
