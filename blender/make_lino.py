"""1920s inlaid lino: small blocks, marbled through, nothing quite one colour. python3 make_lino.py <patterns dir>"""
import sys, numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter as gf, map_coordinates as mc
N = 1024; r = np.random.default_rng(7); per = lambda s: (lambda a: (a - a.mean()) / a.std())(gf(r.normal(size=(N, N)), s, mode='wrap')); y, x = np.mgrid[0:N, 0:N].astype(float); wx, wy = per(9) * 1.6, per(9) * 1.6; X, Y = (x + wx) % N, (y + wy) % N; q = N / 6
ix, iy = (X // q).astype(int), (Y // q).astype(int); fx, fy = X % q / q - .5, Y % q / q - .5; chk = (ix + iy) % 2; dia = (np.abs(fx) + np.abs(fy)) < .17; line = np.minimum(.5 - np.abs(fx), .5 - np.abs(fy)) < .018
A, B, C, D = (np.array(c, float) for c in ((104, 70, 52), (156, 134, 100), (78, 80, 70), (88, 66, 50))); im = np.where(chk[..., None] == 1, B, A); im = np.where((dia & (chk == 1))[..., None], C, im); im = np.where((dia & (chk == 0))[..., None], B * .92, im); im = np.where(line[..., None], D, im)
v = np.abs(per(14) + .5 * per(5)); vein = np.exp(-(v / .10) ** 2); blot = per(30) * 5 + per(3) * 5 + per(1) * 4; block = np.random.default_rng(3).normal(0, 6, (6, 6))[iy % 6, ix % 6]; im = im + (blot + block)[..., None] + vein[..., None] * np.where(chk[..., None] == 1, -22, 20)
Image.fromarray(im.clip(0, 255).astype('uint8')).save(sys.argv[1] + '/lino.jpg', quality=92)
