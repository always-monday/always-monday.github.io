"""The same street after dark: town glow behind the stacks, a mill working by gas (1900) or half idle on electric light (1935).
python3 night_skyline.py <patterns dir>   (after make_skyline.py and weather_skyline.py)"""
import sys, os, random, numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as gf
d = sys.argv[1]; W, H = 1500, 1300; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); rng = np.random.default_rng(8)
def cloud(s, q=2.): x = gf(rng.normal(size=(H, W)), (s, s * q)); return x / x.std()
lin = lambda a: np.where(a < .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4); enc = lambda a: np.where(a < .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055)
def mask(polys): m = Image.new('L', (W, H), 0); q = ImageDraw.Draw(m); [q.rectangle(p, fill=255) for p in polys]; return np.asarray(m).astype(np.float32) / 255
for year in ('1900', '1935'):
    late = year == '1935'; r = random.Random(12 if late else 7); day = lin(np.asarray(Image.open(f'{d}/skyline_{year}.jpg').convert('RGB')).astype(np.float32) / 255); L = day.mean(-1)
    glow = np.exp(-((yy - 640) / 330.) ** 2) * (.75 + .25 * np.exp(-((xx - 300) / 420.) ** 2)) * (1 + .16 * cloud(60)); sky = (.0045 + .016 * glow)[..., None] * np.array((1.0, .74, .50)) + .0028 * np.array((.62, .8, 1.15))
    out = sky * (np.clip(L / .55, 0, 1.1) ** 1.35)[..., None]                                                        # what is dark by day stands dark against the glow
    a = np.zeros((H, W, 3), np.float32)
    def mill(x0, x1, top, floors, bays, share, warm):
        for f in range(floors):
            on = r.random() < share; run = r.uniform(.55, 1.0); level = r.uniform(.5, 1.0); start = r.randint(0, 5)
            for b in range(bays):
                lit = (on and b >= start * (f % 2) and r.random() < .93) or r.random() < .05
                if not lit: continue
                X = x0 + 16 + b * (x1 - x0 - 26) / bays; Y = top + 22 + f * 56; w = (x1 - x0) / bays * .52; k = level * run * r.uniform(.55, 1.12) * (1 if r.random() > .12 else .35)
                m = np.zeros((H, W), np.float32); y0, y1, u0, u1 = int(Y), int(Y + 32), int(X), int(X + w); col = np.array(warm) * r.uniform(.92, 1.08)
                v = np.linspace(1.15, .42, y1 - y0)[:, None] * np.ones((1, u1 - u0)); c = (u1 - u0) // 2; v[:, c - 1:c + 1] *= .35; v[15:17] *= .35                             # brighter near the lamps; glazing bars
                if r.random() < .3: v[:, :c] *= r.uniform(.3, .8)
                a[y0:y1, u0:u1] += (v * k)[..., None] * col
    mill(300, 880, 560, 6, 17, .42 if late else .9, (1.0, .70, .36) if late else (1.0, .60, .24))
    if late: mill(960, 1420, 610, 5, 13, .3, (1.0, .72, .40))
    dirt = np.clip(1 + .28 * cloud(5, 1) + .2 * cloud(30), .2, 1.6)[..., None]
    a = np.stack([gf(a[..., c], 2.2) for c in range(3)], -1) * dirt; halo = np.stack([gf(a[..., c], 26) * .42 + gf(a[..., c], 80) * .22 for c in range(3)], -1)      # damp, smoky air
    roof = gf((yy > 797).astype(np.float32), 1.5); smoke = np.clip(1 - .35 * gf(np.clip(cloud(24, 2.4), 0, 2), 6), .35, 1)
    out = out + a * .55 * (1 - np.clip(roof, 0, 1))[..., None] * smoke[..., None] + halo * .55
    h = np.zeros((H, W, 3), np.float32)                                                                             # the houses opposite: a few lamps behind blinds, low in the back row
    for X, Y, w, t, k in ((392, 902, 26, 34, .30), (690, 896, 26, 34, .20), (742, 898, 24, 32, .12), (1130, 900, 26, 34, .26)):
        if late or X != 742: h[Y:Y + t, X:X + w] += np.linspace(.8, 1.1, t)[:, None, None] * k * np.array((1, .52, .20)); h[Y:Y + t, X + w // 2 - 1:X + w // 2 + 1] *= .3
    h = np.stack([gf(h[..., c], 1.8) + gf(h[..., c], 20) * .5 for c in range(3)], -1); lamp = np.exp(-(((xx - 520) / 210.) ** 2 + ((yy - 1230) / 170.) ** 2)) * .020 * (1 + .2 * cloud(12, 1)) * np.clip(.4 + L * 6, 0, 1.4); out = out + h * .55 + lamp[..., None] * np.array((1, .62, .28))
    o = f'{d}/skyline_night_{year}.jpg'; Image.fromarray((enc(np.clip(out, 0, 1)) * 255 + rng.uniform(0, 1, out.shape)).clip(0, 255).astype('uint8')).save(o, quality=95); print(o, out.max(), np.median(out))
