"""Draws the flat patterns the room needs: two wallpapers, lino, lace, a studio portrait, an almanac."""
import math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import numpy as np

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
SS = 2  # supersampling

def leaf(d, x, y, ang, L, W, col, vein=None, bend=0.0):
    """A pointed leaf from (x,y) along ang, with optional bend and midrib."""
    n = 14; left = []; right = []; mid = []
    for i in range(n + 1):
        t = i / n; a = ang + bend * t
        cx = x + math.cos(a) * L * t; cy = y + math.sin(a) * L * t
        w = W * math.sin(math.pi * t ** 0.8) * 0.5
        nx, ny = -math.sin(a), math.cos(a)
        left.append((cx + nx * w, cy + ny * w)); right.append((cx - nx * w, cy - ny * w)); mid.append((cx, cy))
    d.polygon(left + right[::-1], fill=col)
    if vein: d.line(mid[1:-1], fill=vein, width=max(1, int(W * 0.06)))

def flower(d, x, y, r, col, core, n=8, rot=0):
    for i in range(n):
        a = rot + i * 2 * math.pi / n
        px, py = x + math.cos(a) * r * 0.62, y + math.sin(a) * r * 0.62; q = r * 0.42
        d.ellipse((px - q, py - q, px + q, py + q), fill=col)
    q = r * 0.36; d.ellipse((x - q, y - q, x + q, y + q), fill=core)

def tiled(size, fn):
    """Draw with wrap-around so the tile repeats without a seam."""
    W, H = size; big = Image.new('RGB', (W * 3, H * 3)); d = ImageDraw.Draw(big)
    fn(d, W, H, big)
    return big.crop((W, H, 2 * W, 2 * H))

# --- 1900: a heavy, dark, dirt-hiding pattern -------------------------------------------------
def wp1900(d, W, H, big):
    d.rectangle((0, 0, W * 3, H * 3), fill=(62, 60, 42))
    stem = (104, 98, 62); lf = (92, 99, 63); lf2 = (118, 112, 70); vein = (62, 60, 42); red = (132, 62, 46); core = (176, 138, 74)
    def motif(cx, cy, s):
        for sx in (-1, 1):
            for k, (dy, an, L, Wd) in enumerate([(0.30, 0.55, .30, .11), (0.16, 0.25, .33, .12), (0.00, -0.05, .34, .12), (-.15, -.38, .29, .10), (-.27, -.75, .22, .08)]):
                a = an if sx > 0 else math.pi - an
                leaf(d, cx + sx * .02 * s, cy + dy * s, a, L * s, Wd * s, lf if k % 2 else lf2, vein, bend=-.7 * sx)
        d.line([(cx, cy - .42 * s), (cx, cy + .44 * s)], fill=stem, width=int(s * .016))
        flower(d, cx, cy - .03 * s, .115 * s, red, core, 9)
        flower(d, cx, cy - .36 * s, .06 * s, red, core, 7, .3); leaf(d, cx, cy - .40 * s, -math.pi / 2, .12 * s, .06 * s, lf2)
    for iy in range(-1, 5):
        for ix in range(-1, 5):
            for ox, oy in ((0, 0), (.5, .5)):
                cx, cy = (ix + ox) * W, (iy + oy) * H
                motif(cx, cy, W * .72)
    # ogee trellis
    for iy in range(-1, 4):
        for ix in range(-1, 4):
            for sg in (-1, 1):
                pts = [((ix + .5) * W + sg * (W * .25 + W * .25 * math.cos(2 * math.pi * t)), (iy + t) * H) for t in [j / 60 for j in range(61)]]
                d.line(pts, fill=stem, width=int(W * .008), joint='curve')
                for j in range(3, 60, 6):
                    x, y = pts[j]; r = W * .007; d.ellipse((x - r, y - r, x + r, y + r), fill=core)

# --- 1935: pale paper that only makes sense once the light is clean ----------------------------
def wp1935(d, W, H, big):
    d.rectangle((0, 0, W * 3, H * 3), fill=(236, 226, 200))
    rnd = random.Random(4); pts = [(.13, .16), (.55, .09), (.86, .30), (.33, .40), (.68, .55), (.10, .66), (.42, .78), (.88, .83)]
    for iy in range(3):
        for ix in range(3):
            for k, (u, v) in enumerate(pts):
                x, y = (ix + u) * W, (iy + v) * H; a = k * 1.9; s = W * .085
                for j, (da, col) in enumerate([(-.7, (196, 134, 84)), (0, (150, 160, 112)), (.7, (208, 162, 104))]):
                    leaf(d, x, y, a + da, s * (1.15 if j == 1 else .9), s * .42, col, (236, 226, 200))
                d.line([(x, y), (x - math.cos(a) * s * .7, y - math.sin(a) * s * .7)], fill=(150, 140, 100), width=int(W * .006))
                for q in range(3):
                    bx, by = x - math.cos(a + (q - 1) * .5) * s * .8, y - math.sin(a + (q - 1) * .5) * s * .8; r = W * .008
                    d.ellipse((bx - r, by - r, bx + r, by + r), fill=(188, 84, 62))
    for iy in range(3 * 24):  # faint laid stripe
        pass

def border(path):
    W, H = 1024, 160; im = Image.new('RGB', (W * SS, H * SS), (226, 205, 164)); d = ImageDraw.Draw(im); w, h = W * SS, H * SS
    d.rectangle((0, 0, w, h * .07), fill=(150, 92, 62)); d.rectangle((0, h * .90, w, h), fill=(150, 92, 62)); d.rectangle((0, h * .82, w, h * .86), fill=(150, 160, 112))
    for i in range(8):
        x = (i + .5) * w / 8
        for sg in (-1, 1): leaf(d, x, h * .48, (0 if sg > 0 else math.pi) - .35 * sg, w / 18, h * .30, (196, 134, 84) if i % 2 else (150, 160, 112), (226, 205, 164))
        flower(d, x, h * .46, h * .13, (188, 84, 62), (240, 214, 150), 6)
    im.resize((W, H), Image.LANCZOS).save(path, quality=93)

# --- 1920s lino -------------------------------------------------------------------------------
def lino(d, W, H, big):
    a, b, c = (118, 74, 52), (196, 176, 134), (62, 72, 66); n = 4; q = W / n
    for iy in range(n * 3):
        for ix in range(n * 3):
            x, y = ix * q, iy * q; d.rectangle((x, y, x + q, y + q), fill=b if (ix + iy) % 2 else a)
            m = q * .24; d.polygon([(x + q / 2, y + m), (x + q - m, y + q / 2), (x + q / 2, y + q - m), (x + m, y + q / 2)], fill=c if (ix + iy) % 2 else b)

def lace(path):
    N = 1024; im = Image.new('L', (N, N), 70); d = ImageDraw.Draw(im)
    for i in range(0, N, 16): d.line([(i, 0), (i, N)], fill=135, width=3); d.line([(0, i), (N, i)], fill=135, width=3)
    for iy in range(5):
        for ix in range(4):
            cx, cy = (ix + .5 + (iy % 2) * .5) * N / 4 % N, (iy + .3) * N / 5
            for k in range(10):
                a = k * math.pi / 5; x, y = cx + math.cos(a) * 58, cy + math.sin(a) * 58; d.ellipse((x - 24, y - 24, x + 24, y + 24), fill=238)
            d.ellipse((cx - 30, cy - 30, cx + 30, cy + 30), fill=90); d.ellipse((cx - 15, cy - 15, cx + 15, cy + 15), fill=245)
    for i in range(16):
        x = (i + .5) * N / 16; d.ellipse((x - 34, N - 74, x + 34, N - 6), fill=230)
    im.filter(ImageFilter.GaussianBlur(1.2)).save(path)

def portrait(path):
    """Invented studio portrait of a young soldier: a shape in sepia, not a real person."""
    W, H = 480, 640; im = Image.new('RGB', (W, H), (176, 152, 116)); d = ImageDraw.Draw(im)
    for r in range(330, 0, -6): d.ellipse((W * .5 - r, H * .40 - r, W * .5 + r, H * .40 + r), fill=tuple(int(c + (330 - r) * .13) for c in (176, 152, 116)))
    coat, dk, skin = (92, 74, 50), (62, 48, 32), (206, 176, 136)
    d.polygon([(40, H), (62, 480), (150, 418), (212, 396), (268, 396), (330, 418), (418, 480), (440, H)], fill=coat)
    d.rectangle((210, 340, 270, 412), fill=(186, 154, 114)); d.polygon([(204, 392), (240, 436), (276, 392), (292, 416), (240, 470), (188, 416)], fill=dk)
    d.ellipse((172, 178, 308, 366), fill=skin); d.ellipse((160, 256, 182, 306), fill=skin); d.ellipse((298, 256, 320, 306), fill=skin)
    d.pieslice((148, 116, 332, 270), 180, 360, fill=coat); d.rectangle((150, 190, 330, 218), fill=dk); d.pieslice((166, 190, 314, 250), 0, 180, fill=(48, 36, 24)); d.ellipse((226, 160, 254, 190), fill=(210, 180, 120))
    for x in (208, 272): d.ellipse((x - 10, 266, x + 10, 278), fill=(70, 52, 36)); d.line((x - 16, 254, x + 16, 252), fill=(96, 72, 48), width=5)
    d.line((240, 272, 236, 306), fill=(170, 136, 98), width=5); d.line((218, 330, 262, 330), fill=(140, 92, 70), width=6)
    for y in (470, 520, 572): d.ellipse((234, y, 246, y + 12), fill=(214, 184, 122))
    d.line((330, 420, 170, 640), fill=dk, width=20)
    im = im.filter(ImageFilter.GaussianBlur(3.2)); a = np.asarray(im).astype(float); yy, xx = np.mgrid[0:H, 0:W]
    v = 1 - .42 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / 1.6; a *= v[..., None]
    a += np.random.default_rng(1).normal(0, 4, a.shape); Image.fromarray(a.clip(0, 255).astype('uint8')).save(path, quality=92)

def grime(path):
    """Tileable cloudy noise used for soot, damp and wear."""
    N = 1024; rng = np.random.default_rng(7); f = np.fft.fftfreq(N)[:, None] ** 2 + np.fft.fftfreq(N)[None] ** 2; f[0, 0] = 1
    chans = []
    for p in (.95, 1.25, .7):
        s = np.fft.ifft2(np.fft.fft2(rng.normal(size=(N, N))) / f ** (p)).real; s = (s - s.min()) / (s.max() - s.min()); lo, hi = np.percentile(s, (2, 98)); chans.append(((s - lo) / (hi - lo)).clip(0, 1))
    Image.fromarray((np.stack(chans, -1) * 255).astype('uint8')).save(path, quality=93)

for name, fn, size in (('wall_1900', wp1900, 1024), ('wall_1935', wp1935, 1024), ('lino', lino, 512)):
    tiled((size * SS, size * SS), fn).resize((size, size), Image.LANCZOS).save(f'{OUT}/{name}.jpg', quality=93)
border(f'{OUT}/wall_1935_border.jpg'); lace(f'{OUT}/lace.png'); portrait(f'{OUT}/portrait.jpg'); grime(f'{OUT}/grime.jpg')
print(sorted(os.listdir(OUT)))
