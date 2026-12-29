"""Paints the backcloth seen through the window: roofs, mills, stacks and smoke. night_skyline.py does the same street after dark."""
import sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT = sys.argv[1]; W, H = 1500, 1300; rng = np.random.default_rng(3)
def cloud(p, seed, sx=1, sy=1):
    r = np.random.default_rng(seed); f = (np.fft.fftfreq(H)[:, None] * sy) ** 2 + (np.fft.fftfreq(W)[None] * sx) ** 2; f[0, 0] = 1
    s = np.fft.ifft2(np.fft.fft2(r.normal(size=(H, W))) / f ** p).real; lo, hi = np.percentile(s, (1, 99)); return ((s - lo) / (hi - lo)).clip(0, 1)
yy, xx = np.mgrid[0:H, 0:W]
def lay(base, mask, col, soft=0):
    m = mask.filter(ImageFilter.GaussianBlur(soft)) if soft else mask; m = np.asarray(m).astype(float)[..., None] / 255; return base * (1 - m) + np.array(col) * m
def smoke(base, x, y, seed, L=620, dark=.35, lean=.55):
    """A plume leaving a stack at (x,y), drifting right and spreading."""
    n = cloud(1.25, seed, 1.0, 1.6); t = ((xx - x) / L).clip(0, 1.4); cy = y - 210 * (1 - np.exp(-t * 2.2)) * lean * 2; w = 9 + 105 * t ** .8; a = np.exp(-((yy - cy + (n - .5) * 120 * t) / w) ** 2) * (xx > x - 6) * np.exp(-t * 1.7) * (.45 + .75 * n); a = (a * .95).clip(0, 1)[..., None]
    return base * (1 - a) + np.array((dark * 120 + 60, dark * 112 + 56, dark * 100 + 52)) * a
def scene(year):
    late = year > 1920; g = (yy / H)[..., None]; sky = np.array((214, 206, 186)) * (1 - g) + np.array((232, 214, 178)) * g; sky = sky * (.90 + .14 * cloud(1.3, 21, .6, 1.8)[..., None]); night = Image.new('L', (W, H), 0); nd = ImageDraw.Draw(night); r = random.Random(5)
    stacks = [(250, 300, 26, .80), (610, 180, 34, .66), (905, 380, 22, .84), (1210, 250, 30, .72)] + ([(430, 420, 20, .88), (770, 330, 24, .82), (1390, 400, 20, .86)] if late else [])
    for k, (x, top, w, tone) in enumerate(sorted(stacks, key=lambda s: -s[3])):
        m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m); d.polygon([(x - w * .62, top), (x + w * .62, top), (x + w, 900), (x - w, 900)], fill=255); d.rectangle((x - w * .82, top, x + w * .82, top + 16), fill=255); d.rectangle((x - w * .74, top + 40, x + w * .74, top + 48), fill=255)
        col = tuple(int(c * tone + 40 * (1 - tone)) for c in (176, 164, 144)); sky = lay(sky, m, tuple(c * .62 + 30 for c in col), 1.2); sky = smoke(sky, x, top, 40 + k, 700, .30 + .1 * (k % 3))
    def mill(x0, x1, top, floors, tone, bays):
        nonlocal sky
        m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m); d.rectangle((x0, top, x1, 960), fill=255); d.rectangle((x0 - 6, top - 12, x1 + 6, top), fill=255); d.rectangle((x0 + 20, top - 60, x0 + 74, top), fill=255); sky = lay(sky, m, tone, 1); w = Image.new('L', (W, H), 0); wd = ImageDraw.Draw(w)
        for f in range(floors):
            for b in range(bays):
                X = x0 + 16 + b * (x1 - x0 - 26) / bays; Y = top + 22 + f * 56; box = (X, Y, X + (x1 - x0) / bays * .52, Y + 32); wd.rectangle(box, fill=255)
                if r.random() < .86: nd.rectangle(box, fill=r.randint(150, 255))
        sky = lay(sky, w, tuple(c * .72 + 34 for c in tone), .8)
    mill(300, 880, 560, 6, (138, 118, 98), 17)
    if late: mill(960, 1420, 610, 5, (146, 128, 108), 13)
    haze = np.exp(-((yy - 760) / 210.) ** 2)[..., None] * .42; sky = sky * (1 - haze) + np.array((206, 192, 164)) * haze
    def roofs(y, h, tone, n, seed):
        nonlocal sky
        q = random.Random(seed); m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m); d.rectangle((0, y + h, W, H), fill=255); step = W / n
        for i in range(-1, n + 1):
            X = i * step + q.uniform(-8, 8); d.polygon([(X, y + h), (X + step * .12, y), (X + step * .92, y), (X + step * 1.04, y + h)], fill=255); cx = X + step * .5; d.rectangle((cx - 22, y - 56, cx + 22, y + 4), fill=255)
            for p in (-15, -5, 5, 15): d.rectangle((cx + p - 3, y - 74, cx + p + 3, y - 54), fill=255)
        sky = lay(sky, m, tone, .8)
        for i in range(0, n): sky = smoke(sky, i * step + step * .5, y - 72, seed * 7 + i, 240, .38, .35)
    roofs(800, 70, (122, 106, 92), 7, 2); roofs(945, 110, (74, 64, 58), 4, 9)
    Image.fromarray(sky.clip(0, 255).astype('uint8')).save(f'{OUT}/skyline_{year}.jpg', quality=92); return night
scene(1900); scene(1935)                                                                  # the night views are painted over these by night_skyline.py
