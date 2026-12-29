"""The two who live here in 2036. Imagined: no real product looks like this.
One wears a linen apron and knitted socks (it runs Claude), the other is plain grey with a round lamp of a face on dark cloth (it runs GPT).
Stiff shells over dark joints, posed by saying where hands, feet and hips go."""
from kit import *
import numpy as np, later as Q, surfaces as sf
V = Vector
U = V((0, 0, 1))
def fwd_(face): f = math.radians(face); return V((-math.sin(f), math.cos(f), 0))
def basis(z, y):
    """Z along z, Y as near y as it can be."""
    z = V(z).normalized(); y = V(y); x = y.cross(z); x = x.normalized() if x.length > 1e-5 else z.orthogonal().normalized(); return Matrix((x, z.cross(x), z)).transposed()
def at_(p, R): return Matrix.Translation(V(p)) @ R.to_4x4()

# ---------------------------------------------------------------- shapes
def full(s): return tuple(s) + (0, 2.2)[len(s) - 3:]
def curve(secs, n=7):
    """Sections (z, rx, ry, y offset, squareness) joined by a smooth curve."""
    S = [full(s) for s in secs]; out = []
    for i in range(len(S) - 1):
        a, b, c, d = S[max(0, i - 1)], S[i], S[i + 1], S[min(len(S) - 1, i + 2)]
        for k in range(n):
            t = k / n; q = [.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in range(5)]; q[0] = b[0] + (c[0] - b[0]) * t if (c[0] - b[0]) * (c[0] - a[0]) < 0 else q[0]; q[1], q[2] = max(q[1], 0), max(q[2], 0); out.append(tuple(q))
    return out + [S[-1]]
def around(s, a, d=0.):
    """The point at angle a from straight ahead (positive to the right) on section s."""
    z, rx, ry, oy, e = s; c, q = math.cos(a), math.sin(a); return V((math.copysign(abs(q) ** (2 / e), q) * (rx + d), math.copysign(abs(c) ** (2 / e), c) * (ry + d) + oy, z))
def skin(name, rows, m, M, closed=True, thick=0, sub=0, split=38):
    """A net of points as one smooth surface; it remembers its unbent shape for the weave."""
    bm = bmesh.new(); R = [[bm.verts.new(p) for p in r] for r in rows]; n = len(rows[0])
    for A, B in zip(R, R[1:]):
        for i in range(n if closed else n - 1): bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    if closed:
        for r, flip in ((R[0], True), (R[-1], False)):
            if (r[0].co - r[n // 2].co).length > 1e-4: bm.faces.new(r[::-1] if flip else r)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = from_bm(name, bm); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); at = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', co)
    o = obj(name, me, m, smooth=True); o.matrix_world = M
    if thick: t = o.modifiers.new('t', 'SOLIDIFY'); t.thickness = thick; t.offset = 1
    if sub: u = o.modifiers.new('u', 'SUBSURF'); u.levels = u.render_levels = sub
    if split: e = o.modifiers.new('e', 'EDGE_SPLIT'); e.split_angle = math.radians(split)
    return o
def loft(name, secs, m, M, seg=52, n=7, d=0., crease=0., **k):
    """crease: how far a cloth sleeve wrinkles, most of all near its two ends."""
    C = curve(secs, n if not crease else 14); z0, z1 = C[0][0], C[-1][0]; rows = []
    for s in C:
        row = []
        for i in range(seg):
            a = 2 * math.pi * i / seg; q = around(s, a, d)
            if crease: t = (s[0] - z0) / (z1 - z0); e = .35 + .65 * abs(2 * t - 1) ** 1.5; f = noise.noise(V((math.sin(a) * 1.1 + 3, math.cos(a) * 1.1, s[0] * 34 + .8 * math.sin(a + 1)))); q = around(s, a, d + crease * e * (f * 2 - .2) * (0 if s in (C[0], C[-1]) else 1))
            row.append(q)
        rows.append(row)
    return skin(name, rows, m, M, **k)
def shell(name, secs, cuts, m, dark, M, seg=52, gap=.0022, rim=.0035):
    """A shell in several pieces with a real gap between them, and the dark inside showing through it. Each piece turns in at its edge."""
    C = curve(secs, 9); z0, z1 = C[0][0], C[-1][0]; loft(name + '_i', [(s[0], max(s[1] - .005, 0), max(s[2] - .005, 0), s[3], s[4]) for s in map(full, secs)], dark, M, seg)
    E = [z0] + sorted(cuts) + [z1]
    for k, (a, b) in enumerate(zip(E, E[1:])):
        a_, b_ = a + (gap / 2 if k else 0), b - (gap / 2 if k < len(E) - 2 else 0); rows = [at_z(C, a_)] + [s for s in C if a_ + .0012 < s[0] < b_ - .0012] + [at_z(C, b_)]; pts = [[around(s, 2 * math.pi * i / seg) for i in range(seg)] for s in rows]
        if k: s = rows[0]; pts = [[around((s[0] + .0004, max(s[1] - rim, 0), max(s[2] - rim, 0), *s[3:]), 2 * math.pi * i / seg) for i in range(seg)]] + pts
        if k < len(E) - 2: s = rows[-1]; pts = pts + [[around((s[0] - .0004, max(s[1] - rim, 0), max(s[2] - rim, 0), *s[3:]), 2 * math.pi * i / seg) for i in range(seg)]]
        skin(name, pts, m, M)
def at_z(C, z):
    for a, b in zip(C, C[1:]):
        if a[0] <= z <= b[0]: t = (z - a[0]) / max(1e-9, b[0] - a[0]); return tuple(x + (y - x) * t for x, y in zip(a, b))
    return C[-1] if z > C[-1][0] else C[0]
def patch(name, secs, a0, z0, wa, hz, m, M, d=.002, e=3.6, rings=9, seg=56, bulge=0.):
    """A round-cornered window laid on a surface: centre a0 (degrees), z0; half width wa (degrees), half height hz."""
    C = curve(secs, 14); rows = []
    for k in range(rings + 1):
        r = k / rings; row = []
        for i in range(seg):
            t = 2 * math.pi * i / seg; c, s = math.cos(t), math.sin(t); u, v = math.copysign(abs(c) ** (2 / e), c) * r, math.copysign(abs(s) ** (2 / e), s) * r; row.append(around(at_z(C, z0 + v * hz), math.radians(a0 + u * wa), d + bulge * (1 - r * r)))
        rows.append(row)
    return skin(name, rows, m, M, split=0)
def pill(name, a, b, r0, r1, m, seg=20):
    """A finger bone: a tapering rod with round ends."""
    a, b = V(a), V(b); L = (b - a).length; prof = [(r0 * math.sin(math.pi / 2 * k / 5), -r0 * math.cos(math.pi / 2 * k / 5)) for k in range(6)] + [(r1 * math.cos(math.pi / 2 * k / 5), L + r1 * math.sin(math.pi / 2 * k / 5)) for k in range(6)]; return lathe(name, prof, m, a, (b - a).to_track_quat('Z', 'Y').to_euler(), seg=seg)
def drum(name, c, ax, r, h, m, cap=None, screws=0):
    """A joint: a disc on its axle, a lid each side."""
    ax = V(ax).normalized(); q = ax.to_track_quat('Z', 'Y').to_euler(); c = V(c); lathe(name, [(0, -h), (r - .004, -h), (r, -h + .004), (r, h - .004), (r - .004, h), (0, h)], m, c, q, seg=44)
    if cap:
        for s in (-1, 1): lathe(name + 'c', [(0, .0022), (r * .66, .0022), (r * .72, .0004), (r * .72, -.001)], cap, c + ax * s * h, (ax * s).to_track_quat('Z', 'Y').to_euler(), seg=40)

# ---------------------------------------------------------------- the two of them
def dress(who):
    dark = mat('bt_dark', (.030, .031, .034), .50, bump=.25, bscale=500); pad = mat('bt_pad', (.060, .058, .058), .82, bump=.35, bscale=900); knit = MATS.get('bt_knit') or sf.garment('bt_knit', (.050, .052, .056), .05, thru=0, crumple=.25, weave=1.1, sheen=.3)
    if who == 'C': return dict(shell=mat('bt_c', (.60, .53, .43), .46, bump=.10, bscale=900, vary=.05, **{'Coat Weight': .10, 'Coat Roughness': .5}), limb=MATS.get('bt_cl') or sf.garment('bt_cl', (.315, .088, .040), .06, thru=0, crumple=.28, weave=1.0, sheen=.35), leg=MATS.get('bt_lg') or sf.garment('bt_lg', (.088, .074, .062), .08, thru=0, crumple=.35, weave=1.0, sheen=.3), dark=dark, pad=pad, knit=knit, sock=MATS.get('bt_so') or sf.garment('bt_so', (.46, .27, .045), .10, thru=0, crumple=.35, weave=1.2, sheen=.4), eye=MATS.get('bt_ec') or emit('bt_ec', (1., .56, .26), 7.5, 'gas'), apron=MATS.get('bt_ap') or sf.garment('bt_ap', (.040, .070, .135), .12, thru=.02, crumple=.55, weave=.9, stripe=((.50, .48, .42), .030, .13)), brass=mat('bt_br', (.50, .32, .11), .34, 1))
    if 'bt_gl' not in MATS: sf.garment('bt_gl', (.085, .115, .115), .06, thru=0, crumple=.28, weave=1.0, sheen=.35)
    return dict(shell=mat('bt_g', (.50, .52, .53), .40, bump=.10, bscale=900, vary=.05, **{'Coat Weight': .15, 'Coat Roughness': .4}), limb=MATS.get('bt_gl') or sf.garment('bt_gl', (.085, .115, .115), .06, thru=0, crumple=.28, weave=1.0, sheen=.35), leg=MATS['bt_gl'], dark=dark, pad=pad, knit=knit, sock=None, eye=MATS.get('bt_eg') or emit('bt_eg', (.66, .93, 1.), 6., 'gas'), apron=None, brass=mat('bt_al', (.55, .56, .58), .30, 1))
HEAD = [tuple(q * 1.09 for q in s[:4]) + s[4:] for s in [(0, .046, .050, -.004), (.022, .066, .074, 0, 2.3), (.062, .080, .092, .002, 2.5), (.112, .084, .098, .002, 2.6), (.160, .080, .092, -.002, 2.5), (.196, .062, .070, -.006, 2.3), (.214, .034, .038, -.008), (.219, 0, 0, -.008)]]
HEADG = [tuple(q * 1.09 for q in s[:4]) + s[4:] for s in [(0, .050, .052, -.004), (.020, .072, .076, 0, 2.6), (.060, .087, .090, 0, 2.9), (.112, .090, .094, 0, 3.0), (.158, .087, .090, 0, 2.9), (.192, .070, .072, -.002, 2.6), (.206, .036, .038, -.003), (.209, 0, 0, -.003)]]
CHEST = [(0, .112, .084, 0, 2.3), (.05, .130, .098, .004, 2.4), (.13, .146, .110, .008, 2.5), (.215, .154, .111, .006, 2.5), (.285, .150, .100, 0, 2.4), (.335, .120, .080, -.004, 2.3), (.358, .074, .058, -.006), (.362, .050, .042, -.006)]
HIPS = [(-.165, .050, .058, 0), (-.140, .092, .084, 0, 2.3), (-.085, .128, .098, 0, 2.5), (-.030, .130, .094, 0, 2.5), (.004, .112, .082, 0, 2.3), (.012, .080, .060, 0)]
L1, L2, T1, T2, SHO, HIPW, ANK, STAND = .285, .262, .385, .385, .187, .086, .070, .858
def bones(a, b, L, M_, pole):
    """Where the middle joint goes."""
    v = b - a; d = min(v.length, (L + M_) * .998); u = v.normalized(); b = a + u * d; c = max(-1, min(1, (L * L + d * d - M_ * M_) / (2 * L * d))); p = V(pole); p = p - u * p.dot(u); p = p.normalized() if p.length > 1e-4 else u.orthogonal().normalized(); return a + u * L * c + p * L * math.sqrt(max(0, 1 - c * c)), b, v.length - d
def hand(w, d, n, side, K, curl=20, thumb=20, fan=3., curls=None, pinch=0):
    """w wrist, d where the fingers point, n out of the palm. side: +1 left, -1 right (the thumb is on that side of X). curl: how far each joint of the fingers closes."""
    R = basis(d, n); M = at_(w, R); P = lambda x, y, z: M @ V((x, y, z)); loft('bh_p', [(.006, .020, .013, 0, 2.6), (.022, .031, .0155, 0, 2.8), (.055, .0385, .0150, 0, 3.0), (.082, .0400, .0128, 0, 3.0), (.090, .0375, .0095, 0, 2.6)], K['shell'], M, seg=36, n=5); rb_ = Q.rb('bh_q', tuple(P(0, .0128, .052)), (.056, .006, .050), K['pad'], .0028, 3, M.to_euler()); X, Y, Z = (R @ V(q) for q in ((1, 0, 0), (0, 1, 0), (0, 0, 1)))
    for k in range(4):                                                               # first finger next to the thumb
        x = side * (.0285 - .019 * k); c = (curls or (curl,) * 4)[k]; sp = math.radians(fan * (1.5 - k)) * side; f = (Z * math.cos(sp) + X * math.sin(sp)).normalized(); q = P(x, .001, .089 - .004 * abs(k - 1.4)); a = 0; ln = ((.040, .026, .021), (.044, .029, .022), (.041, .027, .021), (.033, .021, .019))[k]
        for j, (l, g) in enumerate(zip(ln, (.80, 1.15, .85))):
            a += math.radians(c * g); v = f * math.cos(a) + Y * math.sin(a); e = q + v * l; drum('bh_j', q, X * math.cos(sp) - Z * math.sin(sp), .0088 - .0008 * j, .0075 - .0005 * j, K['dark']); pill('bh_f', q + v * .008, e - v * (.0070 if j < 2 else .0035), .0080 - .0007 * j, .0074 - .0007 * j, K['shell'] if j < 2 else K['pad']); q = e
    b = P(side * .031, .004, .030); t = math.radians(thumb); v = (X * side * math.cos(t) * .80 + Z * .62 + Y * math.sin(t) * 1.15).normalized(); e = b + v * .040; drum('bh_j', b, X.cross(v) + Y * .2, .0105, .0085, K['dark']); pill('bh_f', b + v * .009, e - v * .007, .0092, .0084, K['shell']); v2 = (v * .72 + Z * .55 + Y * math.sin(t) * .75 - X * side * math.sin(t) * .35).normalized(); drum('bh_j', e, v.cross(v2) if v.cross(v2).length > 1e-3 else Y, .0088, .0074, K['dark']); pill('bh_f', e + v2 * .008, e + v2 * .030, .0084, .0076, K['pad'])
def bot(who, at, face, hips=(0, 0, 0), tilt=0, bend=0, side=0, twist=0, head=(0, 0), L=None, R=None, elL=(.75, -.55, -.75), elR=(-.75, -.55, -.75), footL=(.095, .02), footR=(-.095, -.02), kneel=False, sit=False, apron=True, shut=0., knees=None, tag='bt'):
    """hips, feet and elbows: x to its left, y ahead, z up, from where it stands. L, R: (point in the palm, way the fingers point, out of the palm, curl[, thumb])."""
    K = dress(who); f = fwd_(face); l = V((0, 0, 1)).cross(f); g = V((*at, 0)); w = lambda q: g + l * q[0] + f * q[1] + U * q[2]; rt = -l; H = w((hips[0], hips[1], STAND + hips[2])); B = Matrix((rt, f, U)).transposed(); rot = lambda ax, a: Matrix.Rotation(math.radians(a), 3, ax)
    Rp = rot(rt, -tilt) @ B; Rc = rot(U, twist) @ rot(rt, -(tilt + bend)) @ rot(f, side) @ B; Rw = rot(U, twist / 2) @ rot(rt, -(tilt + bend * .5)) @ rot(f, side / 2) @ B; wa = H + Rp @ V((0, 0, .018)); ch = wa + Rw @ V((0, 0, .058)); Mp, Mc = at_(H, Rp), at_(ch, Rc)
    loft('bt_h', HIPS, K['leg'], Mp, seg=72, crease=.0040); a, b = wa, ch; n_ = 9                                                                       # the waist is a sleeve of ribbed stuff
    rows = []
    for k in range(n_ * 4 + 1):
        t = k / (n_ * 4); q = a.lerp(b, t) + Rw @ V((0, 0, -.010 + .020 * t)); r_ = 1 + .035 * math.cos(t * n_ * 2 * math.pi); rows.append([q + Rw @ V((math.sin(z) * .106 * r_, math.cos(z) * .079 * r_, 0)) for z in (2 * math.pi * i / 48 for i in range(48))])
    skin('bt_w', rows, K['knit'], Matrix(), split=0)
    shell('bt_c', CHEST, (.062, .262), K['shell'], K['dark'], Mc, seg=64); patch('bt_v', CHEST, 180, .185, 34, .052, K['dark'], Mc, d=.0012, e=5); [patch('bt_v2', CHEST, 180, .150 + .014 * k, 26, .0024, K['pad'], Mc, d=.0022, e=6, rings=3, seg=32) for k in range(6)]
    if who == 'G': patch('bt_l', CHEST, 0, .300, 3.4, .0024, K['eye'], Mc, d=.0012, e=2.2, rings=3, seg=28)
    # neck and head
    nk = ch + Rc @ V((0, -.006, .352)); Rh = Rc @ rot(V((1, 0, 0)), -(head[0] - bend * .0)) @ rot(V((0, 0, 1)), head[1]); hb = nk + Rc @ V((0, 0, .030)) + Rh @ V((0, .004, .026)); rows = []
    for k in range(25): t = k / 24; q = nk.lerp(hb, t) + (Rc if t < .5 else Rh) @ V((0, 0, .004 if t else -.006)); r_ = .043 * (1 + .035 * math.cos(t * 5 * 2 * math.pi)); rows.append([q + Rc.lerp(Rh, t) @ V((math.sin(z) * r_, math.cos(z) * r_, 0)) for z in (2 * math.pi * i / 36 for i in range(36))])
    skin('bt_n', rows, K['knit'], Matrix(), split=0); Mh = at_(hb, Rh); HD = HEAD if who == 'C' else HEADG
    shell('bt_k', HD, (.1635,) if who == 'C' else (.039,), K['shell'], K['dark'], Mh, seg=64); glass = mat('bt_gls', (.008, .008, .010), .09, **{'Coat Weight': .6})
    if who == 'C': patch('bt_fr', HD, 0, .109, 58, .0485, K['dark'], Mh, d=.0008, e=3.2); patch('bt_fg', HD, 0, .109, 54, .0442, glass, Mh, d=.0020, e=3.2, bulge=.0012); [patch('bt_ey', HD, s * 17, .112, 4.0, max(.0016, .0147 * (1 - shut)), K['eye'], Mh, d=.0036, e=2.6, rings=4, seg=28) for s in (-1, 1)]
    else: patch('bt_fr', HD, 0, .1155, 47, .0578, K['dark'], Mh, d=.0008, e=2.3); patch('bt_fg', HD, 0, .1155, 43, .0534, glass, Mh, d=.0020, e=2.3, bulge=.0012); [patch('bt_ey', HD, s * 16, .118, 5.2, max(.0016, .0088 * (1 - shut)), K['eye'], Mh, d=.0036, e=2.0, rings=4, seg=28) for s in (-1, 1)]
    for s in (-1, 1): c = Mh @ V((s * (.0885 if who == 'C' else .0962), -.009, .113)); drum('bt_e', c, Rh @ V((1, 0, 0)), .024, .0065, K['limb'] if who == 'C' else K['dark'], K['brass'])
    worst = 0
    for s, hd, el in ((1, L, elL), (-1, R, elR)):                                      # arms; s = +1 is its left
        S = ch + Rc @ V((-s * SHO, -.002, .286)); axs = Rc @ V((1, 0, 0)); hd = hd or (S + l * s * .05 + f * .06 - U * .52, -U + f * .12, -l * s, 16); p, d, n = V(hd[0]), V(hd[1]).normalized(), V(hd[2]); n = (n - d * n.dot(d)).normalized(); W = p - d * .056 - n * .017
        E, W, over = bones(S, W, L1, L2, l * el[0] + f * el[1] + U * el[2]); worst = max(worst, over); loft('ba_s', [(-.052, 0, 0), (-.048, .024, .024), (-.030, .046, .046), (-.002, .0535, .0525), (.028, .048, .047), (.045, .031, .030), (.049, 0, 0)], K['shell'], at_(S, basis((axs * -s * .8 + (E - S).normalized() * .6), f)), seg=44)
        u = (E - S).normalized(); v = (W - E).normalized(); ax = u.cross(v); ax = ax.normalized() if ax.length > .05 else (Rc @ V((1, 0, 0))); loft('ba_u', [(.030, .046, .046), (.075, .0465, .0465), (.150, .0420, .0420), (.215, .0375, .0375), (.246, .0350, .0350), (.250, .0300, .0300)], K['limb'], at_(S, basis(u, ax)), seg=56, crease=.0042); drum('ba_e', E, ax, .0335, .0325, K['dark'], K['brass'])
        shell('ba_f', [(.030, .028, .030), (.040, .034, .036), (.080, .0385, .0400), (.150, .0345, .0355), (.212, .0270, .0280), (.226, .0235, .0240), (.229, .017, .018)], (.176,), K['shell'], K['dark'], at_(E, basis(v, ax)), seg=40); pill('ba_w', E + v * .22, W + d * .012, .0165, .0165, K['dark']); hand(W, d, n, s, K, *hd[3:])
    # legs
    kn = {}
    if sit:                                                                          # sitting, the cloth spans the seat from side to side instead of following each thigh
        c_ = H + Rp @ V((0, -.004, -.050)); loft('bl_h', [(-.150, .020, .022, 0, 2.6), (-.146, .050, .054, 0, 2.6), (-.128, .078, .084, 0, 2.6), (-.090, .088, .094, 0, 2.6), (.0, .090, .096, 0, 2.6), (.090, .088, .094, 0, 2.6), (.128, .078, .084, 0, 2.6), (.146, .050, .054, 0, 2.6), (.150, .020, .022, 0, 2.6)], K['leg'], at_(c_, basis(rt, f)), seg=64, crease=.003)
    for s, ft in ((1, footL), (-1, footR)):
        ft = tuple(ft) + (0, 0)[len(ft) - 2:]; J = H + Rp @ V((-s * HIPW, 0, -.062)); A = w((ft[0], ft[1], ANK + ft[2])); pole = f + l * s * .10 if not knees else l * s * knees[0] + f * knees[1] + U * knees[2]; k_, A, over = bones(J, A, T1, T2, pole); worst = max(worst, over); u, v = (k_ - J).normalized(), (A - k_).normalized(); ax = rt; kn[s] = (J, k_, A)
        loft('bl_t', [(-.030, .040, .042), (-.010, .066, .070), (.050, .0730, .0780), (.150, .0685, .0720), (.260, .0590, .0610), (.330, .0520, .0540), (.350, .0440, .0460)], K['leg'], at_(J, basis(u, f)), seg=64, crease=.0055); drum('bl_k', k_, ax, .0455, .0440, K['dark'], K['brass'])
        shell('bl_s', [(.034, .038, .040), (.048, .046, .050, .004), (.110, .0520, .0580, -.002), (.190, .0480, .0530, -.004), (.290, .0390, .0420, 0), (.330, .0350, .0380, 0), (.336, .028, .030)], (.262,), K['shell'], K['dark'], at_(k_, basis(v, f - v * f.dot(v) if abs(v.dot(f)) < .95 else U)), seg=44)
        fa = math.radians(ft[3] if len(ft) > 3 else 0); td = f * math.cos(fa) - U * math.sin(fa); up = f * math.sin(fa) + U * math.cos(fa); Mf = at_(A, Matrix((td.cross(up), up * -1, td)).transposed() if False else basis(td, up)); m = K['sock'] or K['shell']; pill('bl_a', A - v * .06, A, .026, .026, K['dark'])
        so = [(-.078, .020, .014, -.045, 2.4), (-.070, .031, .026, -.040, 2.6), (-.040, .037, .044, -.026, 2.6), (.000, .038, .050, -.020, 2.6), (.050, .042, .036, -.033, 2.8), (.105, .046, .027, -.042, 2.8), (.142, .042, .021, -.047, 2.7), (.162, .028, .014, -.052, 2.4), (.167, .010, .006, -.055, 2.2)]; loft('bl_f', so, m, Mf, seg=40)
        if K['sock']: loft('bl_c', [(-.135, .0415, .0440), (-.125, .0440, .0470), (-.112, .0425, .0450), (-.060, .0385, .0410), (-.010, .0375, .0400), (.020, .030, .034)], m, at_(A, basis(v, f)), seg=52, crease=.0035)
        else: loft('bl_o', [(-.080, .030, .006, -.0655, 3), (-.040, .0385, .0065, -.0655, 3), (.050, .0435, .0065, -.0655, 3), (.120, .046, .0065, -.0655, 3), (.166, .020, .006, -.0655, 2.6)], K['pad'], Mf, seg=36)
    if K['apron'] and apron: pinny(K, Mc, Mp, ch, f, l, kn, sit)
    if worst > .006: print('REACH', who, round(worst * 1000), 'mm short', flush=True)
def pinny(K, Mc, Mp, ch, f, l, kn, sit):
    """A linen apron: a bib that lies on the chest, a skirt that hangs from the waist and clears the legs, tapes round the neck and back."""
    C = curve(CHEST, 14); H = curve(HIPS, 14); rows = []; N = 33; bib = [Mc @ around(at_z(C, .275 - .235 * j / 14), math.radians((-1 + 2 * i / (N - 1)) * (34 + 24 * (j / 14) ** 1.5)), .0085 + .0016 * noise.noise(V((i * .35, j * .4, 2)))) for j in range(15) for i in range(N)]
    rows = [bib[j * N:(j + 1) * N] for j in range(15)]; top = [Mp @ around(at_z(H, .004), math.radians((-1 + 2 * i / (N - 1)) * 122), .013) for i in range(N)]; mid = [a.lerp(b, .5) + f * .004 for a, b in zip(rows[-1], top)]; rows += [mid, top]; Lr = .47
    for j in range(1, 23):
        t = j / 22; row = []
        for i in range(N):
            a = (-1 + 2 * i / (N - 1)); p = top[i] - U * Lr * t + f * (.020 * t + .012 * t * math.sin(a * 9 + 1.) + .006 * t * math.sin(a * 21)) + l * (-a * .030 * t) * -1 * -1
            for s, (J, k_, A) in kn.items():                                            # push the cloth out past thigh, knee and shin
                for q0, q1, r0, r1 in ((J, k_, .080, .058), (k_, A, .060, .046)):
                    e = q1 - q0; z = max(0, min(1, (p - q0).dot(e) / e.length_squared)); c = q0 + e * z; r = r0 + (r1 - r0) * z + .014; h = p - c; h.z *= .3
                    if h.length < r: p = p + (f * .75 + (h.normalized() if h.length > 1e-4 else f) * .25).normalized() * (r - h.length)
            row.append(p)
        rows.append(row)
    for _ in range(3): rows = rows[:17] + [[rows[j][i] * .5 + (rows[j][max(0, i - 1)] + rows[j][min(N - 1, i + 1)] + rows[j - 1][i] + rows[min(len(rows) - 1, j + 1)][i]) * .125 for i in range(N)] for j in range(17, len(rows))]
    o = skin('bp_a', rows, K['apron'], Matrix(), closed=False, thick=.0016, sub=1, split=0); r0 = [V(((-1 + 2 * i / (N - 1)) * .30, 0, -j * .028)) for j in range(len(rows)) for i in range(N)]
    if len(o.data.vertices) == len(r0): o.data.attributes['rest'].data.foreach_set('vector', np.array([tuple(q) for q in r0], np.float32).ravel())
    band = [Mp @ around(at_z(H, .004), 2 * math.pi * i / 60, .0145) for i in range(60)]; skin('bp_b', [[q + (Mp.to_3x3() @ U) * z for q in band] for z in (-.013, -.006, .006, .013)], K['apron'], Matrix(), thick=.0014, split=0) if False else skin('bp_b', [[q + (Mp.to_3x3() @ U) * z for q in band + band[:1]] for z in (-.013, -.006, .006, .013)], K['apron'], Matrix(), closed=False, thick=.0014, split=0)
    for s in (-1, 1): a = Mc @ around(at_z(C, .272), math.radians(27 * s), .009); pipe_ = Q.pipe('bp_t', [a, Mc @ V((s * .074, .040, .352)), Mc @ V((s * .062, -.020, .372)), Mc @ V((s * .030, -.056, .362)), Mc @ V((0, -.062, .356))], .0048, K['apron'])

# ---------------------------------------------------------------- where they stand when there is nothing to do
def dock(who):
    """A pad and a slim post against the wall: heels on the one, back to the other. Front towards -y."""
    K = dress(who); w = mat('bt_dk', (.42, .42, .41), .5, bump=.1, bscale=700); Q.rb('dk_p', (0, -.06, .011), (.40, .42, .022), w, .010, 5); Q.rb('dk_m', (0, -.06, .0225), (.33, .35, .004), K['pad'], .0018, 3); Q.rb('dk_s', (0, .125, .46), (.085, .030, .90), w, .012, 5); box('dk_l', (0, .1095, .885), (.030, .001, .0035), K['eye'], 0); [Q.rb('dk_c', (x, .108, .80), (.010, .006, .060), K['brass'], .002, 3) for x in (-.018, .018)]
HOME = {'C': (3.020, 3.690, 180), 'G': (4.215, 3.200, 138)}                               # x, y, which way it faces
def pad_(who): x, y, face = HOME[who]; Q.placed(Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(face - 180), 4, 'Z'), None, dock, who)
def rest(who):                                                                        # on its feet by its pad, the arms in; the strip of wall beside the chimney is narrower than its shoulders, so that one stands a step out from it
    x, y, face = HOME[who]
    if who == 'C': bot(who, (x + .010, y - .56), face - 8, head=(13, 5), bend=5, twist=5, shut=.12, footL=(.085, .03), footR=(-.085, -.02))
    else: bot(who, (x, y), face, head=(11, -3), bend=6, twist=-14, shut=.12, footL=(.090, -.01, .024), footR=(-.090, -.01, .024), hips=(0, 0, .024))
