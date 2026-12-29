"""The two Mondays, moment by moment: where she stands, what she holds, what is lying about.
Every entry in SHOTS builds one still on top of the empty room and is cleared away afterwards."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import room, pose, kit, numpy as np
from room import *

SEAT = .455
WALL_Y = 3.62                                                            # the chimney breast
def face_vec(face): f = math.radians(face); return Vector((-math.sin(f), math.cos(f), 0)), Vector((-math.cos(f), -math.sin(f), 0))
def to_local(at, face, p): fwd, left = face_vec(face); d = Vector(p) - Vector((at[0], at[1], 0)); return (d.dot(left), d.dot(fwd), d.z)
def dir_local(face, v): fwd, left = face_vec(face); v = Vector(v).normalized(); return (v.dot(left), v.dot(fwd), v.z)

# ---------------------------------------------------------------- things she works with
def bucket(loc, m=None, size=1.0, water=None, handle='up', rot=0, tilt=0):
    m = m or ZINC; T = Matrix.Translation(loc) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'X') @ Matrix.Scale(size, 4); out = []
    out.append(lathe('bk', [(0, 0), (.095, 0), (.100, .01), (.128, .15), (.131, .155), (.134, .16), (.142, .24), (.150, .246), (.144, .252), (.136, .24), (.094, .015), (0, .012)], m)); hz = .47 if handle == 'up' else .30
    pts = [(-.142, 0, .235), (-.13, 0, .33), (-.06, 0, hz - .02), (0, 0, hz), (.06, 0, hz - .02), (.13, 0, .33), (.142, 0, .235)] if handle == 'up' else [(-.142, 0, .235), (-.10, .13, .245), (0, .175, .25), (.10, .13, .245), (.142, 0, .235)]
    out.append(tube('bkh', pts, .0042, STEEL))
    if water: out.append(lathe('bkw', [(0, 0), (.128, 0)], suds() if water == 'suds' else clear_water(), (0, 0, .19), seg=32))
    for o in out: o.matrix_world = T @ o.matrix_world
    return out

def suds():
    if 'suds' in MATS: return MATS['suds']
    return mat('suds', (.62, .62, .58), .35, bump=1.0, bscale=46, vary=.18, **{'Subsurface Weight': .3})
def lather(c, z, r, seed=0, wash=3, level=0., push=None):
    """Soapy water with a wash in it: foam in clumps, thinner where the water shows, wet cloth breaking the surface. push: where something is being worked, the foam gives way."""
    m = MATS.get('lather')
    if not m:
        g = sf.G('lather'); P = g.geo(); b = g.noise(170, 3, P, .7); f = g.noise(60, 4, P); thin = g.ramp(g.noise(9, 4, P), .30, .46); col = g.mix(thin, (.34, .345, .33), (.74, .74, .71)); m = g.done(col, g.m('ADD', .20, g.m('MULTIPLY', thin, .35)), g.bump(b, .8, .0022, g.bump(f, .8, .005)), Subsurface_Weight=.25, Subsurface_Scale=.006); MATS['lather'] = m
    n, k = 120, 34; bm = bmesh.new(); V = []; off = Vector((seed * 2.3, seed, 0)); rnd = random.Random(seed + 40)
    for j in range(k + 1):
        t = j / k; row = []
        for i in range(n):
            a = 2 * math.pi * i / n; x, y = math.cos(a) * t * r, math.sin(a) * t * r; q = Vector((x, y, 0)); h = .020 * max(0, noise.noise(q * 13 + off) + .25) + .010 * abs(noise.noise(q * 31 + off)) + .004 * noise.noise(q * 85 + off) + .010 * t ** 6
            if push: h -= .030 * math.exp(-((q - Vector((push[0] - c[0], push[1] - c[1], 0))).length / .055) ** 2)
            row.append(bm.verts.new((c[0] + x, c[1] + y, z + level + h)))
        V.append(row)
    for a, b in zip(V, V[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); obj('lather', from_bm('lather', bm), m, smooth=True)
    for q in range(wash): a = seed + q * 2.2; d = r * rnd.uniform(.42, .60); heap((c[0] + math.cos(a) * d, c[1] + math.sin(a) * d, z + level - .012), rnd.uniform(.085, .115), rnd.uniform(.050, .066), wetlinen(), seed + q, rnd.uniform(.65, .95), 70)
def clear_water(): return mat('waterm', (.03, .035, .035), .04, **{'Specular IOR Level': .6})

def tub(c, years=None, foam=True, idle=True):
    """Ribbed zinc dolly tub, full enough to see what is in it. idle: nobody is working in it, so the lather stands still."""
    z0 = MATS.get('tubzinc') or sf.zinc('tubzinc', .80); R_ = lambda z: .228 + .058 * z; prof = [(0, .0), (.218, .0), (.226, .004), (.228, .012), (R_(.05), .05)]
    for z, h in ((.085, .006), (.112, .006), (.139, .006), (.245, .0075), (.285, .0075), (.395, .006), (.420, .006)): prof += [(R_(z - .011), z - .011), (R_(z - .006) + h * .7, z - .006), (R_(z) + h, z), (R_(z + .006) + h * .7, z + .006), (R_(z + .011), z + .011)]
    prof += [(R_(.488), .488), (R_(.496) + .006, .496), (R_(.505) + .012, .505), (R_(.513) + .010, .514), (R_(.513) + .001, .518), (R_(.51) - .004, .510), (.236, .10), (0, .09)]
    lathe('tub', prof, z0, (*c, 0), seg=64); idle and lather(c, SUDS, .2535, 5)
    for a in (.5, .5 + math.pi): p = lambda dz, r, da: (c[0] + math.cos(a + da) * r, c[1] + math.sin(a + da) * r, dz); tube('tubh', [p(.40, .262, -.20), p(.41, .305, -.16), p(.415, .312, 0), p(.41, .305, .16), p(.40, .262, .20)], .008, z0)

SUDS = .448                                                                             # how high the wash stands in the tub
def posser(foot, top):
    foot, top = Vector(foot), Vector(top); d = (top - foot).normalized(); cyl('pstick', foot, top, .0135, SYCAMORE); q = d.to_track_quat('Z', 'Y').to_euler()
    lathe('pbell', [(.105, 0), (.108, .004), (.100, .05), (.072, .085), (.026, .105), (.022, .15), (0, .15)], COPPER, foot, rot=q, seg=40); s = d.cross(Vector((0, 1, 0))).normalized(); cyl('phandle', top - s * .10, top + s * .10, .0125, SYCAMORE)

def washboard(foot, top, normal):
    """Ribbed zinc in a wooden frame, leaning from foot to top, ribs facing `normal`."""
    foot, top = Vector(foot), Vector(top); u = (top - foot); L = u.length; u.normalize(); n = Vector(normal); n = (n - u * n.dot(u)).normalized(); s = u.cross(n); M = Matrix((( s.x, n.x, u.x, foot.x), (s.y, n.y, u.y, foot.y), (s.z, n.z, u.z, foot.z), (0, 0, 0, 1)))
    parts = [box('wbr', (x, 0, L / 2), (.030, .022, L), SYCAMORE, .004) for x in (-.155, .155)] + [box('wbt', (0, 0, L - .05), (.30, .020, .10), SYCAMORE, .006), box('wbb', (0, 0, L * .30), (.30, .018, .04), SYCAMORE, .004)]
    bm = bmesh.new(); nx, nz = 2, 150; z0, z1 = L * .32, L - .10; g = [[bm.verts.new((-.142 + .284 * i / nx, .006 + .0045 * math.sin(j / nz * 2 * math.pi * 17), z0 + (z1 - z0) * j / nz)) for i in range(nx + 1)] for j in range(nz + 1)]
    for a, b in zip(g, g[1:]):
        for i in range(nx): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    parts.append(obj('wbz', from_bm('wbz', bm), STEEL, smooth=True))
    bpy.context.view_layer.update()
    for o in parts: o.matrix_world = M @ o.matrix_world

def heap(c, r, h, m, seed=0, squash=1.0, n=90):
    """A pile of wet washing: a dome broken up by ridged folds."""
    bm = bmesh.new(); V = []
    for j in range(n // 2 + 1):
        t = j / (n // 2); row = []
        for i in range(n):
            a = 2 * math.pi * i / n; p = Vector((math.cos(a) * t, math.sin(a) * t, seed * 3.1)); rid = sum((1 - abs(noise.noise(p * f + Vector((seed, f, 0))))) * w for f, w in ((2.2, .5), (4.6, .3), (9.0, .16))); z = h * (1 - t ** 2.4) * (.45 + .75 * (rid - .35)); rr = r * t * (1 + .07 * noise.noise(p * 3)); row.append(bm.verts.new((c[0] + math.cos(a) * rr, c[1] + math.sin(a) * rr * squash, c[2] + z)))
        V.append(row)
    for a, b in zip(V, V[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return obj('heap', from_bm('heap', bm), m, smooth=True)

def basket(c, load=None, rot=0, size=.56, seed=1):
    ms = prop('wicker_basket_01', (*c, 0), rot, size); bpy.context.view_layer.update(); zs = [(o.matrix_world @ v.co).z for o in ms for v in o.data.vertices]; top = max(zs)
    if load: k = size / .56; linen('heap_a' if seed % 2 == 0 else 'heap_b', MATS.get('washheap') or sf.garment('washheap', (.64, .60, .51), .10, thru=.16, sheen=.1), Matrix.Translation((c[0], c[1], top - .030 * k)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((k, k, k, 1)))
    return top

def folded(c, n, w, d, m, rot=0, h=.022, seed=0):
    """A pile of ironed things, each one length of cloth turned back on itself four times."""
    r = random.Random(seed); z = c[2]
    for i in range(n):
        k = 1 - r.uniform(0, .15); W_, D_ = w * k, d * k; L = r.choice((3, 4, 4, 5)); g = h * r.uniform(.8, 1.2) / L; path = []
        for l in range(L):
            sg = 1 if l % 2 == 0 else -1; path += [(sg * (-D_ / 2 + D_ * t / 9 + r.uniform(-.002, .002) * (t in (0, 9))), (l + .5) * g) for t in range(10)]
            if l < L - 1: path += [(sg * (D_ / 2 + g * .5 * math.sin(math.pi * t / 5)), (l + .5) * g + g * .5 * (1 - math.cos(math.pi * t / 5))) for t in range(1, 5)]
        nx = 12; R = Matrix.Translation((c[0] + r.uniform(-.010, .010), c[1] + r.uniform(-.008, .008), z)) @ Matrix.Rotation(rot + r.uniform(-.05, .05), 4, 'Z'); V = []
        for y, zz in path:
            for j in range(nx + 1): x = (j / nx - .5) * W_; q = Vector((x * 9, y * 9, seed + i * 3)); V.append(R @ Vector((x + .003 * noise.noise(q * 2 + Vector((0, 0, zz * 300))), y + .0025 * noise.noise(q * 1.5), zz * (1 - .16 * abs(2 * x / W_) ** 5 - .10 * abs(2 * y / D_) ** 6) + .0062 * noise.noise(q * .7) * (.4 + zz / h) + .0022 * noise.noise(q * 2.2) + .0008 * noise.noise(q * 5))))
        F = [(a * (nx + 1) + j, a * (nx + 1) + j + 1, (a + 1) * (nx + 1) + j + 1, (a + 1) * (nx + 1) + j) for a in range(len(path) - 1) for j in range(nx)]; me = bpy.data.meshes.new('fold'); me.from_pydata(V, [], F); o = obj('fold', me, m[i % len(m)] if isinstance(m, list) else m, smooth=True); t_ = o.modifiers.new('t', 'SOLIDIFY'); t_.thickness = g * .72; t_.offset = 0; z += g * L * .96

def bunch(c, u, side, L, W, h, m, seed=0, nx=84, ny=64):
    """Wet cloth rucked up on a board under two hands: folds run across the way it is pushed. u: along the board; the height goes along side x u."""
    c, u, side = Vector(c), Vector(u).normalized(), Vector(side).normalized(); n = side.cross(u).normalized(); n = n if n.z > 0 else -n; bm = bmesh.new(); V = []
    for j in range(ny + 1):
        r = j / ny; row = []
        for i in range(nx):
            a = 2 * math.pi * i / nx; x, y = math.cos(a) * r, math.sin(a) * r; o = 1 + .16 * noise.noise(Vector((math.cos(a) * 1.7, math.sin(a) * 1.7, seed))) + .06 * noise.noise(Vector((math.cos(a) * 5, math.sin(a) * 5, seed)))
            w = .35 * noise.noise(Vector((x * 1.3, y * 1.3, seed + 3))); q = Vector((x * 1.5 + seed, y * 3.4 + w * 2.2, seed * .7)); z = (1 - r ** 3.2) * (.42 + .80 * (1 - abs(noise.noise(q) * 2.0)) ** 2 * .75 + .30 * (1 - abs(noise.noise(q * 2.1) * 2)) + .10 * noise.noise(q * 5))
            row.append(bm.verts.new(c + side * (x * o * W) + u * (y * o * L) + n * (h * max(z, -.02))))
        V.append(row)
    for a, b in zip(V, V[1:]):
        for i in range(nx): bm.faces.new((a[i], a[(i + 1) % nx], b[(i + 1) % nx], b[i]))
    bmesh.ops.remove_doubles(bm, verts=V[0], dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return obj('bunch', from_bm('bunch', bm), m, smooth=True)
def strand(pts, m, r=.0011, gap=.0010, turns=90, span=1.3):
    """Plied yarn through the points."""
    P = [Vector(p) for p in pts]; out = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for k in range(8): x = k / 8; out.append(tuple(.5 * ((2 * b) + (c - a) * x + (2 * a - 5 * b + 4 * c - d) * x * x + (3 * b - a - 3 * c + d) * x ** 3)))
    twist('yarn', out + [tuple(P[-1])], None, r=r, gap=gap, turns=turns, span=span, m=m)
def ribbon(pts, width, side, m, name='sheet', seed=0, amp=.012, gather=.0, thick=.0018, run=None):
    """A length of cloth following a path; `side` is the direction of its width. run 0..1: the folds travel one repeat along the path, so that cloth is seen to go through."""
    P = [Vector(p) for p in pts]; side = Vector(side).normalized(); fine = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for k in range(14): t = k / 14; fine.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    fine.append(P[-1]); nx = 40; bm = bmesh.new(); V = []
    for j, p in enumerate(fine):
        tan = (fine[min(j + 1, len(fine) - 1)] - fine[max(j - 1, 0)]).normalized(); nrm = side.cross(tan).normalized(); t = j / (len(fine) - 1); g = 1 - gather * abs(2 * t - 1); row = []
        for i in range(nx + 1): s = i / nx - .5; w = 2 * math.pi * (t * 3 - (run or 0)); q = Vector((s * 9, t * 5, seed)) if run is None else Vector((s * 6, .42 * math.cos(w), seed + .42 * math.sin(w))); row.append(bm.verts.new(p + side * (s * width * g) + nrm * (amp * (1.1 * noise.noise(q) + .5 * noise.noise(q * 2.3) + (1 - g + .25) * (.25 + 1.3 * abs(noise.noise(q * .55 + Vector((4, 0, 0))))) * math.sin(s * 21 + 7 * noise.noise(Vector((s * 2.6, t * 1.3, seed + 5))))))))
        V.append(row)
    for a, b in zip(V, V[1:]):
        for i in range(nx): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    o = obj(name, from_bm(name, bm), m, smooth=True); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = thick; return o

LINEN_FILE = os.path.join(kit.HERE, 'assets', 'linen.blend')
def linen(want, m, M=None):
    """Bring in pieces dropped by linen.py. want = name or prefix, m = material or {tag: material}."""
    with bpy.data.libraries.load(LINEN_FILE) as (a, b): b.objects = [n for n in a.objects if n.startswith(want)]
    for o in b.objects:
        o.data.materials.clear(); o.data.materials.append(m[o.name.split('_')[1]] if isinstance(m, dict) else m); w_ = o.modifiers.new('w', 'SMOOTH'); w_.factor = .5; w_.iterations = 5; u = o.modifiers.new('u', 'SUBSURF'); u.levels = u.render_levels = 1; t = o.modifiers.new('t', 'SOLIDIFY'); t.thickness = .0011; link(o)
        if M: o.matrix_world = M @ o.matrix_world
    return list(b.objects)
def wetlinen(): return MATS.get('wetlinen') or sf.garment('wetlinen', (.44, .42, .37), .06, thru=.10, sheen=.02, rough=.55)

def washing(era, red=False):
    """What hangs from the airer after noon."""
    f = lambda n, *a, **k: MATS.get(n) or sf.garment(n, *a, **k); W1 = f('wash1', (.70, .67, .59), .07, thru=.30, sheen=.1); W2 = f('wash2', (.58, .53, .42), .12, thru=.26, stain=.12, sheen=.1); ST = f('shirting', (.54, .52, .46), .07, thru=.24, stripe=((.13, .17, .27), .015, .16)); BL = f('workblue2', (.098, .120, .160), .24, thru=.10); RD = f('flannel', (.26, .062, .045), .16, thru=.08); TG = f('towelg', (.36, .43, .33), .10, thru=.12, stripe=((.60, .58, .48), .115, .10)); SB = f('shirtblue', (.27, .345, .44), .12, thru=.22)
    MATS['oldwhite'] = W2
    for o in linen('h00' if era == '1900' else 'h35', dict(W1=W1, W2=W2, ST=ST, BL=BL, RD=RD, TG=TG, SB=SB), Matrix.Translation((0, AIR, 0))):
        if o.name.startswith(('h00_RD', 'h00_W2_5')): o.hide_render = True          # the red flannel takes their place
        if o.name.startswith('h00_BL'): o.matrix_world = Matrix.Translation((.065, .015, 0)) @ o.matrix_world
    if not red: flannel(0, MATS['flannel' if era == '1900' else 'towelg'])
def flannel(u, m):
    """A length of cloth over the front lath, to one side of the lamp, its hem pulled down by u."""
    x, y = 2.19, 2.80 + AIR; ribbon([(x, y + .05, 1.90), (x, y + .025, 2.05), (x, y, 2.124), (x, y - .022, 2.05), (x, y - .034 - .018 * u, 1.88), (x, y - .048 - .055 * u, 1.650 - .030 * u)], .35, (1, 0, 0), m, name='flannel', amp=.010 * (1 - .6 * u), gather=.10 * (1 - u), seed=11, thick=.0022)

def crust():
    """Baked at the back of the range: brown on top, golden down the sides, paler where it split, floury."""
    if 'crust' in MATS: return MATS['crust']
    g = sf.G('crust'); X, Y, Z = g.xyz(g.obj()); n = g.noise(30, 6, rough=.6); f = g.noise(150, 4); up = g.ramp(g.m('ADD', Z, g.m('MULTIPLY', n, .034)), .044, .108); c = g.mix(up, g.mix(n, (.52, .30, .120), (.42, .205, .068)), g.mix(n, (.33, .140, .042), (.19, .070, .020)))
    d = g.m('ADD', X, g.m('MULTIPLY', Y, .55)); s_ = g.m('ABSOLUTE', g.m('SUBTRACT', g.m('MODULO', g.m('ADD', d, .396), .072), .036)); s_ = g.m('SUBTRACT', .036, s_); c = g.mix(g.m('MULTIPLY', g.ramp(g.m('ADD', s_, g.m('MULTIPLY', n, .004)), .0095, .0045), g.ramp(Z, .068, .084)), c, (.62, .42, .20)); c = g.mix(g.m('MULTIPLY', g.ramp(f, .50, .72), .38), c, (.60, .48, .32)); return g.done(c, .84, g.bump(n, .6, .0030, g.bump(f, .7, .0014)), Specular_IOR_Level=.18)
def loaf(c, rot=0, cut=None):
    """A batch loaf baked on the oven shelf: long and low, rounded all over, slashed three times before it went in."""
    m = crust(); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=120, v_segments=80, radius=1); sg = lambda v, p: math.copysign(abs(v) ** p, v)
    for v in bm.verts:
        q = v.co.copy(); lump = noise.noise(q * 1.6 + Vector((3, 0, 0))); x, y = sg(q.x, .86) * .135 * (1 + .05 * lump), sg(q.y, .92) * .064 * (1 + .07 * lump); z = .036 + (.066 * q.z ** .92 if q.z > 0 else .036 * -(-q.z) ** .62) * (1 + .05 * lump); s_ = min(abs(x + .55 * y - k) for k in (-.072, 0, .072)); up = max(0, q.z - .35); z -= .012 * up * math.exp(-(s_ / .0065) ** 2) - .004 * up * math.exp(-((s_ - .013) / .006) ** 2); v.co = Vector((x, y, max(0, z + .0016 * noise.noise(q * 9))))
    if cut is not None:
        r_ = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(cut, 0, 0), plane_no=(-1, 0, 0), clear_outer=True); e_ = [g for g in r_['geom_cut'] if isinstance(g, bmesh.types.BMEdge)]; ring = {v for q in e_ for v in q.verts}; ys, zs = [v.co.y for v in ring], [v.co.z for v in ring]
        crumb([(y, z) for y, z in slice_outline(max(ys), min(zs), max(zs))], Vector(c), rot, cut - .0004)
    obj('loaf', from_bm('loaf', bm), m, c, (0, 0, rot), smooth=True)
def slice_outline(w, z0, z1, n=36): h = (z1 - z0) / 2; return [(w * .97 * math.cos(2 * math.pi * k / n), z0 + h + h * .97 * math.sin(2 * math.pi * k / n)) for k in range(n)]
def crumb(out, c, rot, x):
    me = bpy.data.meshes.new('crumb'); me.from_pydata([(x, y, z) for y, z in out], [], [tuple(range(len(out)))]); obj('crumb', me, mat('crumbm', (.60, .47, .30), .95, bump=1.0, bscale=130, vary=.25), c, (0, 0, rot))
def breadslice(c, rot, seed=0):
    out = slice_outline(.060, -.045, .045); bm = bmesh.new(); A = [bm.verts.new((y, z, 0)) for y, z in out]; B_ = [bm.verts.new((y, z, .012)) for y, z in out]; bm.faces.new(A[::-1]); bm.faces.new(B_)
    for k in range(len(out)): bm.faces.new((A[k], A[(k + 1) % len(out)], B_[(k + 1) % len(out)], B_[k]))
    o = obj('slice', from_bm('slice', bm), mat('crumbm', (.60, .47, .30), .95, bump=1.0, bscale=130, vary=.25), c, (0, 0, rot)); o.data.materials.append(crust())
    for f in o.data.polygons: f.material_index = 1 if abs(f.normal.z) < .5 else 0
def plate(c, r=.11, m=None): lathe('plt', [(0, .004), (r * .6, .004), (r, .018), (r, .022), (r * .60, .010), (0, .008)], m or WHITEWARE, c, seg=40)
def mug(c, m=None, rot=0, tilt=0):
    c = tuple(c); n0 = set(bpy.data.objects); m = m or mat('enamel', (.66, .64, .56), .16, **{'Coat Weight': .5}); lathe('mug', [(0, 0), (.036, 0), (.040, .006), (.040, .078), (.042, .082), (.037, .082), (.035, .01), (0, .008)], m, c, seg=32); lathe('tea', [(0, 0), (.036, 0)], mat('teaw', (.05, .018, .006), .06), (c[0], c[1], c[2] + .070), seg=24); a = (math.cos(rot), math.sin(rot)); tube('mugh', [(c[0] + a[0] * r, c[1] + a[1] * r, c[2] + z) for r, z in ((.040, .068), (.060, .070), (.077, .062), (.077, .030), (.060, .022), (.040, .024))], .0045, m)
    if tilt:
        M = Matrix.Translation(c) @ Matrix.Rotation(tilt, 4, 'Y') @ Matrix.Translation(-Vector(c)); bpy.context.view_layer.update()
        for o in set(bpy.data.objects) - n0: o.matrix_world = M @ o.matrix_world
def knife(p, d): p, d = Vector(p), Vector(d).normalized(); cyl('knh', p, p - d * .10, .011, OAK); q = d.to_track_quat('X', 'Z').to_euler(); box('knb', p + d * .11, (.22, .0018, .028), STEEL, 0, q)

def teapot(c, rot):
    """Brown Betty: round body, short spout, ear handle, knobbed lid."""
    m = mat('rockingham', (.055, .022, .010), .10, bump=.15, bscale=30, vary=.3, **{'Coat Weight': .7}); c = Vector(c); d = Vector((math.cos(rot), math.sin(rot), 0)); z = Vector((0, 0, 1)); prof = [(0, .002), (.044, .002), (.047, .006)] + [(.047 + .040 * math.sin(math.pi * k / 16) ** .8 - .012 * (k / 16) ** 3, .006 + .100 * k / 16) for k in range(1, 17)] + [(.034, .110), (.034, .113), (.037, .113), (.030, .121), (.014, .127), (.007, .130), (.007, .134), (.011, .138), (.010, .145), (0, .148)]
    lathe('tpot', prof, m, tuple(c), seg=48); sp = [c + d * r + z * h for r, h in ((.066, .034), (.092, .046), (.108, .070), (.122, .098), (.134, .106))]
    for k in range(4): cyl('spout', sp[k], sp[k + 1], (.0190, .0150, .0105, .0085)[k], m, r2=(.0150, .0105, .0085, .0085)[k], seg=20)
    tube('tph', [tuple(c - d * r + z * h) for r, h in ((.070, .090), (.100, .100), (.120, .078), (.112, .046), (.074, .032))], .0065, m)

def fork(h, tip):
    h, tip = Vector(h), Vector(tip); d = (tip - h).normalized(); cyl('forkh', h - d * .05, h + d * .045, .0075, OAK); cyl('forks', h + d * .045, tip - d * .035, .0028, STEEL); s_ = d.cross(Vector((0, 0, 1))).normalized(); cyl('forkb', tip - d * .035 - s_ * .008, tip - d * .035 + s_ * .008, .0022, STEEL)
    for k in (-1, 0, 1): cyl('forkt', tip - d * .035 + s_ * .008 * k, tip + s_ * .008 * k - Vector((0, 0, .004)), .0012, STEEL)
def joint(c):
    """What is left of Sunday's beef: a dark outside, a cut face, two slices beside it."""
    g = sf.G('meat'); n = g.noise(46, 6); m = g.done(g.mix(g.ramp(n, .36, .64), (.070, .028, .015), (.190, .085, .042)), .55, g.bump(n, .9, .004)); g = sf.G('meatcut'); n = g.noise(70, 5, g.map(g.obj(), (1, .35, 1))); r = g.m('SQRT', g.m('ADD', g.m('POWER', g.xyz(g.obj())[1], 2), g.m('POWER', g.m('SUBTRACT', g.xyz(g.obj())[2], .018), 2))); c_ = g.mix(g.ramp(n, .35, .68), (.29, .125, .090), (.42, .235, .175)); c_ = g.mix(g.ramp(r, .034, .043), c_, (.66, .56, .40)); cut = g.done(c_, .40, g.bump(n, .5, .0015)); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1)
    for v in bm.verts: q = v.co.copy(); r_ = 1 + .30 * noise.noise(q * 1.4) + .11 * noise.noise(q * 4.3); v.co = Vector((max(-.030 + .004 * noise.noise(q * 3), q.x * .080 * r_), q.y * .056 * r_, max(0, (q.z + .55) * .046 * r_)))
    o = obj('meat', from_bm('meat', bm), m, c, (0, 0, 1.75), smooth=True); o.data.materials.append(cut)
    for f in o.data.polygons: f.material_index = 1 if f.normal.x < -.80 and f.center.x < -.026 else 0
    for k in range(2):
        bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=28, radius=1)
        for v in bm.verts: q = v.co.copy(); r_ = 1 + .16 * noise.noise(q * 1.6 + Vector((k * 4, 0, 0))); v.co = Vector((q.x * .036 * r_, q.y * .026 * r_, .004 * k + .003 * noise.noise(q * 2.2 + Vector((0, k * 3, 0)))))
        s_ = obj('meatslice', from_bm('ms', bm), cut, (c[0] + .020 - .034 * k, c[1] - .058 + .006 * k, c[2] + .004), (0, .06, 1.6 + .5 * k)); t = s_.modifiers.new('t', 'SOLIDIFY'); t.thickness = .004
def supper(T):
    """Potatoes half peeled on a sheet of newspaper: tea for four is on its way."""
    rnd = random.Random(4); g = sf.G('newsp'); X, Y, Z = g.xyz(g.obj()); col = g.m('FRACT', g.m('DIVIDE', X, .052)); ink = g.m('MULTIPLY', g.m('MULTIPLY', g.ramp(g.m('SINE', g.m('MULTIPLY', Y, 2 * math.pi / .0052)), -.2, .3), g.ramp(g.noise(260, 2), .40, .50)), g.m('MULTIPLY', g.ramp(col, .05, .08), g.ramp(col, .97, .94))); news = g.done(g.mix(g.m('MULTIPLY', ink, .62), g.scale((.46, .425, .35), g.m('ADD', .85, g.m('MULTIPLY', g.noise(9, 4), .3))), (.06, .058, .055)), .95, g.bump(g.noise(14, 4), .4, .004)); box('news', T(.17, -.03, .7612), (.40, .29, .0012), news, 0, (0, 0, .22)); raw = mat('spudraw', (.30, .200, .105), .8, bump=.6, bscale=70, vary=.35); bare = mat('spudbare', (.62, .52, .27), .38, bump=.25, bscale=50, vary=.12)
    def one(c, r, m, k):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1)
        for v in bm.verts: q = v.co.copy(); n = noise.noise(q * 1.1 + Vector((k * 3.1, 0, 0))) * .20 + noise.noise(q * 2.6 + Vector((0, k * 2.3, 0))) * .07; v.co = Vector((q.x * 1.32, q.y, q.z * .84)) * r * (1 + n)
        obj('spud1', from_bm('spud1', bm), m, (c[0], c[1], c[2] + r * .80), (0, 0, rnd.random() * 6), smooth=True)
    for k, (x, y, r) in enumerate(((.27, .06, .033), (.33, -.01, .029), (.25, -.03, .030), (.32, .075, .027), (.205, .035, .028))): one(T(x, y, .7618), r, raw, k)
    lathe('pan', [(0, .004), (.105, .004), (.118, .012), (.135, .085), (.139, .088), (.139, .083), (.122, .010), (0, .008)], WHITEWARE, T(-.18, .06, .760), seg=48)
    for k, (x, y, r) in enumerate(((-.20, .09, .031), (-.14, .05, .029), (-.215, .03, .028), (-.165, .115, .026), (-.18, .055, .030))): one(T(x, y, .772 + .030 * (k == 4)), r, bare, k + 9)
    for k in range(9):
        c = Vector(T(.09 + rnd.uniform(-.05, .06), -.07 + rnd.uniform(-.04, .05), .7640)); a = rnd.random() * 6.3; n = 9; R = rnd.uniform(.012, .022); bm = bmesh.new(); prev = None
        for i in range(n): w = a + i / (n - 1) * rnd.choice((3.2, 3.2)); p = c + Vector((math.cos(w) * R, math.sin(w) * R, .002 + .010 * math.sin(math.pi * i / (n - 1)))); e = Vector((math.cos(w) * .004, math.sin(w) * .004, .004)); cur = (bm.verts.new(p - e), bm.verts.new(p + e)); prev and bm.faces.new((prev[0], prev[1], cur[1], cur[0])); prev = cur
        obj('peel', from_bm('peel', bm), raw if k % 3 else bare, (0, 0, 0), smooth=True)
    p, d = Vector(T(.055, -.165, .7700)), Vector((.97, .22, 0)).normalized(); cyl('pkh', p, p - d * .085, .0085, OAK); box('pkb', p + d * .048 - Vector((0, 0, .004)), (.098, .015, .0014), STEEL, 0, (0, 0, math.atan2(d.y, d.x)))
def potato(c):
    m = mat('spud', (.62, .47, .22), .6, bump=.4, bscale=60, vary=.2)
    for k, (x, y, r) in enumerate(((0, 0, .022), (.036, .018, .019), (.004, .042, .020), (-.034, .020, .018))): lathe('spud', [(0, 0), (r * .8, .004), (r, r * .7), (r * .75, r * 1.3), (0, r * 1.5)], m, (c[0] + x, c[1] + y, c[2]), seg=16)

def wet(c, rx, ry, seed=0):
    """Just-scrubbed stone: darker, patchy, with a broken shine that fades out at the edge."""
    m = bpy.data.materials.new('wetfilm'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
    def math_(op, *v):
        n = N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = op != 'SQRT'
        for i, q in enumerate(v): (L.new(q, n.inputs[i]) if hasattr(q, 'node') else setattr(n.inputs[i], 'default_value', q))
        return n.outputs[0]
    g = N.new('ShaderNodeNewGeometry'); mp = N.new('ShaderNodeMapping'); mp.vector_type = 'TEXTURE'; mp.inputs['Location'].default_value = (c[0], c[1], 0); mp.inputs['Scale'].default_value = (rx, ry, 1e3); L.new(g.outputs['Position'], mp.inputs[0]); ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(mp.outputs[0], ln.inputs[0])
    def noise_(scale, det=4): n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = det; L.new(g.outputs['Position'], n.inputs['Vector']); return n.outputs[0]
    edge = math_('SUBTRACT', 1.12, math_('ADD', ln.outputs['Value'], math_('MULTIPLY', math_('SUBTRACT', noise_(5.5), .42), 1.5))); edge = math_('MULTIPLY', edge, 3.2); film = math_('MULTIPLY', edge, math_('MULTIPLY', math_('SUBTRACT', noise_(11), .40), 5.5))
    mc = N.new('ShaderNodeMix'); mc.data_type = 'RGBA'; L.new(edge, mc.inputs[0]); mc.inputs[6].default_value = (1, 1, 1, 1); mc.inputs[7].default_value = (.52, .50, .47, 1); tr = N.new('ShaderNodeBsdfTransparent'); L.new(mc.outputs[2], tr.inputs[0])
    gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .20; bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .5; bp.inputs['Distance'].default_value = .004; L.new(noise_(38, 6), bp.inputs['Height']); L.new(bp.outputs[0], gl.inputs['Normal']); fr = N.new('ShaderNodeFresnel'); fr.inputs[0].default_value = 1.33; L.new(bp.outputs[0], fr.inputs['Normal'])
    mx = N.new('ShaderNodeMixShader'); L.new(math_('MULTIPLY', fr.outputs[0], math_('MULTIPLY', film, .8)), mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], N['Material Output'].inputs['Surface'])
    k = 1.5; me = bpy.data.meshes.new('wet'); me.from_pydata([(c[0] + x * rx * k, c[1] + y * ry * k, .0125) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [], [(0, 1, 2, 3)]); return obj('wet', me, m)

def electric_iron(c, rot, lampcord=True, lift=0):
    """Chromed iron, its cotton flex running up to an adaptor in the ceiling lamp."""
    ch = mat('chrome', (.62, .63, .65), .12, 1); bk = MATS['bakelite']; R = Matrix.Rotation(rot, 3, 'Z'); P = lambda x, y, z: Vector((c[0], c[1], c[2] + lift)) + R @ Vector((x, y, z)); bm = bmesh.new(); pr = [(-.075, -.048), (.0, -.050), (.05, -.036), (.085, -.012), (.092, 0), (.085, .012), (.05, .036), (.0, .050), (-.075, .048)]; rings = []
    for z, k in ((0, 1), (.012, 1), (.013, .94), (.030, .90), (.048, .62)): rings.append([bm.verts.new((x * k, y * k, z)) for x, y in pr])
    for a, b in zip(rings, rings[1:]):
        for i in range(len(pr)): bm.faces.new((a[i], a[(i + 1) % len(pr)], b[(i + 1) % len(pr)], b[i]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1]); obj('eiron', from_bm('eiron', bm), ch, P(0, 0, 0), (0, 0, rot), bevel=.003)
    for x in (-.040, .045): cyl('eip', P(x, 0, .045), P(x, 0, .092), .006, ch)
    cyl('eih', P(-.062, 0, .098), P(.062, 0, .098), .0135, bk); return P(-.075, 0, .06), P(.01, 0, .098)

def flex(a, b, sag, turns=70, rest=None, bow=0):                                          # rest: height of what it lies on; bow: swings towards us, clear of her arm
    a, b = Vector(a), Vector(b); pts = []
    for i in range(25): t = i / 24; p = a.lerp(b, t); p.z -= sag * 4 * t * (1 - t) * (.6 + .8 * (1 - t)); p.y -= bow * math.sin(math.pi * min(1, t / .55)) ** 2; p.z = p.z if rest is None else rest + .5 * (p.z - rest + math.sqrt((p.z - rest) ** 2 + .0004)) ; pts.append(tuple(p))
    twist('ironflex', pts, None, r=.0018, gap=.0019, turns=turns, span=1.8, m=mat('ironflexm', (.34, .215, .095), .9, bump=.6, bscale=420, vary=.3))

# ---------------------------------------------------------------- the stage
def cam_box(pts, pad=.03):
    """Screen rectangle (0..1, y down) that holds all the points."""
    from bpy_extras.object_utils import world_to_camera_view as wv
    sc = bpy.context.scene; q = [wv(sc, sc.camera, Vector(p)) for p in pts]; x0, x1 = min(v.x for v in q), max(v.x for v in q); y0, y1 = 1 - max(v.y for v in q), 1 - min(v.y for v in q)
    return [max(0, x0 - pad), max(0, y0 - pad * 1.4), min(1, x1 + pad), min(1, y1 + pad * 1.6)]

COPPER_LIT = ('a03', 'a04', 'a05', 'a06', 'a07', 'b03', 'b04')
class Stage:
    """Dresses the empty room for one clip, runs the action through once with real cloth, and puts everything back."""
    def __init__(self, world): self.world = world; self.before = None; globals().update({k: v for k, v in vars(room).items() if k.isupper() and isinstance(v, bpy.types.Material)})
    def open(self, name):
        c = CLIPS[name]; self.name = name; self.clip, self.year = c, c['year']; self.era = c.get('who') or ('1900' if c['year'] < 1920 else '1935' if c['year'] < 1960 else '1970' if c['year'] < 2000 else '2026' if c['year'] < 2030 else '2036'); kit.set_year(c['year']); bpy.context.view_layer.update(); self.before = set(bpy.data.objects); self.saved = {o.name: (o.matrix_world.copy(), o.hide_render) for o in self.before}; self.lights = {g: len(v) for g, v in GROUP.items()}; self.mats = set(MATS); self.fig = None; self.nobody = False; self.moving = set()
        for f in GROUP['copper']: f(1.0 if name in COPPER_LIT else 0.0)                 # the wash copper burns only while there is washing to boil
        self.second = None; self.act = c['fn'](self); return self
    def simulate(self):
        """Pose every phase of the action, let the clothes follow, keep the shapes."""
        if getattr(self, 'nobody', False): return self                                 # an empty room
        n = self.clip['n']; goals = []; pose.ERA['1900']['apron'] = (-104, 104, .02, .93) if self.name == 'a08' else (-62, 62, .02, .93); self.fig = f = pose.Figure(self.era, 'her')
        for i in range(n): goals.append(f.pose(**self._goal(self.act(i / n if self.clip['loop'] else i / (n - 1)))).goal)
        f.run(goals, loop=self.clip['loop'], colliders=self.colliders if hasattr(self, 'colliders') else ())
        if self.second:                                                                # someone else in the room: (era, tag, action), measured in their own size
            era, tag, act = self.second; g = pose.Figure(era, tag); goals = [g.pose(**self._goal(act(i / n), g.k, {})).goal for i in range(n)]; g.run(goals, loop=self.clip['loop']); f.baked = f.baked + g.baked; one = f.show; f.show = lambda i: (one(i), g.show(i)); self.fig2 = g
        return self
    def _goal(self, a, k=1., arms=None):
        a = dict(a); at, face = a['at'], a['face']
        for s in 'LR':
            if a.get('pen' + s): v = a['pen' + s]; a['pen' + s] = dict(tip=tuple(x / k for x in to_local(at, face, v['tip'])), ax=dir_local(face, v['ax']), r=v.get('r', .0038) / k, grip=v.get('grip', .031 * (1 + k) / 2) / k, paper=v['paper'] / k)
            if a.get('keys' + s): a['keys' + s] = (a['keys' + s][0] / k, a['keys' + s][1])
            v = a.pop(s, None)
            if v:
                p, d = Vector(v[0]), Vector(v[1]).normalized(); loc = lambda q: tuple(x / k for x in to_local(at, face, q)); a[s] = loc(p - d * .075 * k); a['hand' + s] = dir_local(face, d)
                if len(v) > 2: a['hold' + s] = (loc(p), dir_local(face, v[2]), (v[3] if len(v) > 3 else .013) / k, *v[4:])                # v[2]: which way the handle runs
        for s, q in (ARMS.get(TWIN.get(self.name, self.name), {}) if arms is None else arms).items(): q = dict(q); a['elbow' + s] = q.pop('elbow'); a['arm' + s] = {**({'follow': .95} if 'hold' + s in a else {}), **q}
        for s in 'LR':
            if a.get('palm' + s): a['palm' + s] = dir_local(face, Vector(a['palm' + s]))
        a.pop('props', None); return a
    def frame(self, i):
        """Show phase i: her shape, and whatever moves with her."""
        n = self.clip['n']; self.fig and self.fig.show(i)
        for o in self.moving: bpy.data.objects.remove(o)
        now = set(bpy.data.objects); keep = {g: len(v) for g, v in GROUP.items()}; self._unhide(); a = self.act(i / n if self.clip['loop'] else i / (n - 1)); self.moving = set()
        if a.get('props'): a['props']()
        self.moving = set(bpy.data.objects) - now; bpy.context.view_layer.update()
    def _unhide(self):
        for o in self.before:
            if 'tmp_hidden' in o: o.hide_render = False; del o['tmp_hidden']
    def bounds(self):
        pts = []; n = self.clip['n']
        for i in range(0, n, max(1, n // 6)):
            self.frame(i)
            for o in list(self.moving) + (self.fig.baked if self.fig else []):
                if o.hide_render: continue
                if o.type == 'MESH':
                    v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
                    if not np.isfinite(v).all(): print('NAN', o.name, i)
                    v = v[np.isfinite(v).all(1)]; lo, hi = v.min(0), v.max(0); pts += [o.matrix_world @ Vector((x, y, z)) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
                elif o.type == 'CURVE': pts += [o.matrix_world @ Vector(q.co[:3]) for sp in o.data.splines for q in (sp.bezier_points or sp.points)]
        return cam_box(pts)
    def close(self):
        self._unhide()
        for o in set(bpy.data.objects) - self.before: bpy.data.objects.remove(o)
        for o in self.before: o.matrix_world, o.hide_render = self.saved[o.name]
        for g, k in self.lights.items(): del GROUP[g][k:]
        for k in set(MATS) - self.mats: del MATS[k]
        self.colliders = ()
        for b in (bpy.data.meshes, bpy.data.curves, bpy.data.armatures, bpy.data.actions):
            for d in list(b):
                if d.users == 0: b.remove(d)
    def hide(self, *keys):
        for o in self.before:
            if any(k in o for k in keys) or o.name.split('.')[0] in keys: o.hide_render = True
    def chair(self, at, faces, seat=False):
        """Move the kitchen chair so that whoever sits on it looks along `faces`."""
        old = Matrix.Translation((3.02, 2.98, 0)) @ Matrix.Rotation(math.radians(118), 4, 'Z'); new = Matrix.Translation((*at, 0)) @ Matrix.Rotation(math.radians(faces + 180), 4, 'Z')
        for o in self.before:
            if 'chair' in o: o.matrix_world = new @ old.inverted() @ self.saved[o.name][0]
            elif 'chair26' in o: o.matrix_world = new @ (Matrix.Translation((2.11, 1.78, 0)) @ Matrix.Rotation(math.radians(272), 4, 'Z')).inverted() @ self.saved[o.name][0]
        if seat: c = box('seatcol', (at[0], at[1], SEAT - .03), (.47, .46, .05), MATS['iron'], .03, (0, 0, math.radians(faces))); c.hide_render = True; self.colliders = [c]
    def crank(self, turn):
        """Turn the mangle wheel; returns where the handle is."""
        P = self.world['mangle']; c = Vector(P(-.47, 0, .80)); ax = (Vector(P(1, 0, .8)) - Vector(P(0, 0, .8))).normalized(); M = Matrix.Translation(c) @ Matrix.Rotation(math.radians(turn - 40), 4, ax) @ Matrix.Translation(-c)
        for o in self.before:
            if o.name.split('.')[0] in ('wheel', 'spoke', 'mcrank'): o.matrix_world = M @ self.saved[o.name][0]
        t = math.radians(turn); return Vector(P(-.545, CRANK * math.cos(t), .80 + CRANK * math.sin(t)))
    def swing(self, dx, dy):
        for o in self.before:
            if o.name.split('.')[0] in ('drop', 'holder', 'bulb', 'filament', 'crose') and not o.hide_render: o.hide_render = True; o['tmp_hidden'] = 1
        room.electric(swing=(dx, dy), pendant_only=True); return Vector((LAMP.x + dx, LAMP.y + dy, 1.955))

CRANK = .185
TUB = (2.42, 2.60)
CLIPS = {}
TWIN = dict(b02='a01', b03='a06', b04='a07', b05='a08', b09='a09', b10='a11')      # the same work in 1935
ARMS = {                                                                           # for each scene: where the elbows point, which way round a hand takes a handle, how far a flat hand may bend back
    'a01': {'L': {'elbow': (0.8, -0.25, 0.6), 'way': 1}, 'R': {'elbow': (-0.8, 0.1, 0.3), 'way': 1}},
    'a02': {'L': {'elbow': (0.8, -0.25, 0.6), 'way': 1}, 'R': {'elbow': (-0.8, -0.25, 0.9)}},
    'a03': {'L': {'elbow': (0.8, -0.6, 0.3)}, 'R': {'elbow': (-0.5, -0.6, 1.2)}},
    'a04': {'L': {'elbow': (0.8, -0.25, 0.6), 'limit': 45}, 'R': {'elbow': (-0.8, -0.25, 0.6), 'way': 1}},
    'a05': {'L': {'elbow': (0.5, -0.25, 0.6), 'way': 1}, 'R': {'elbow': (-0.8, -0.25, 0.6), 'way': 1}},
    'a06': {'L': {'elbow': (0.3, 0.4, 1.2), 'limit': 45}, 'R': {'elbow': (-0.3, 0.4, 1.2), 'limit': 45}},
    'a07': {'L': {'elbow': (0.8, -0.2, -0.2), 'way': 1}, 'R': {'elbow': (-0.8, -0.35, 0.1), 'way': 1}},
    'a08': {'L': {'elbow': (0.5, 0.4, 0.3), 'way': 1}, 'R': {'elbow': (-0.6, -0.5, -0.1), 'limit': 62, 'on': 0.761}},
    'a09': {'L': {'elbow': (0.5, 0.4, 0.3), 'way': 1}, 'R': {'elbow': (-0.3, 0.1, 0.6), 'way': -1}},
    'a10': {'L': {'elbow': (0.3, -0.6, 0.3), 'limit': 62, 'on': 0.001}, 'R': {'elbow': (-0.8, 0.1, 0.6), 'way': -1}},
    'a11': {'R': {'elbow': (-0.8, -0.25, 0.6), 'way': 1}},
    'a12': {'L': {'elbow': (0.5, -0.25, 0.3), 'limit': 45, 'on': 0.779}, 'R': {'elbow': (-0.5, -0.25, 0.6), 'limit': 45, 'on': 0.779}},
    'a13': {'L': {'elbow': (0.5, 0.1, 0.9), 'way': 1}, 'R': {'elbow': (-0.45, 0.05, 0.2), 'way': -1}},
    'a14': {'L': {'elbow': (0.8, -0.25, 0.3), 'way': 1}, 'R': {'elbow': (-0.5, -0.25, 0.3), 'way': 1}},
    'b01': {'R': {'elbow': (-0.8, -0.6, 0.6)}},
    'b06': {'L': {'elbow': (0.8, -0.25, 0.3), 'way': 1}, 'R': {'elbow': (-0.8, 0.1, 0.2), 'limit': 60}},
    'b07': {'L': {'elbow': (0.8, 0.1, 0.3), 'way': 1}, 'R': {'elbow': (-0.8, -0.6, 0.6), 'limit': 45, 'on': 0.786}},
    'b08': {'L': {'elbow': (0.8, -0.25, 0.6), 'way': 1}, 'R': {'elbow': (-0.8, -0.25, 0.6), 'way': 1}},
    't01': {'R': {'elbow': (-0.5, -0.25, 0.6)}},
    't02': {'L': {'elbow': (0.5, -0.4, 0.9), 'limit': 60, 'on': 1.4185}, 'R': {'elbow': (-0.9, 0, 0.9), 'limit': 60}},
}
def clip(name, year, groups, n=16, fps=12, loop=True, note='', who=None):
    def deco(fn): CLIPS[name] = dict(year=year, groups=groups.split(), n=n, fps=fps, loop=loop, fn=fn, note=note, who=who); return fn
    return deco
def wave(p, k=1, shift=0): return .5 - .5 * math.cos(2 * math.pi * (p * k + shift))       # 0..1..0
def turn_(p, k=1, shift=0): return math.sin(2 * math.pi * (p * k + shift))                 # -1..1
def mix(a, b, t): return Vector(a).lerp(Vector(b), t)

# ---------------------------------------------------------------- actions both Mondays share
def washday(s): s.hide('washday_off'); s.chair((2.13, 1.78), 92)

def poker(tip, h, d):
    """Iron poker with a brass knob; h is where the fist closes."""
    tip, h, d = Vector(tip), Vector(h), Vector(d).normalized(); cyl('pokr', h - d * .075, tip, .0058, STEEL); q = d.to_track_quat('Z', 'Y').to_euler(); lathe('pokg', [(0, -.105), (.010, -.102), (.013, -.092), (.010, -.082), (.0075, -.076), (.0085, -.06), (.0085, .055), (.0065, .062), (0, .062)], BRASS, h, rot=q, seg=20)
def kneel_fire(s):
    s.hide('washday_off', 'poker', 'pokerk')
    for k in range(7): cyl('kind', (1.66 + k * .016, 3.06 + .02 * (k % 3), .012 + .012 * (k % 2)), (1.90 + k * .012, 3.18 - .015 * (k % 4), .014 + .012 * (k % 2)), .007, SYCAMORE)
    def act(p):
        t = wave(p) ** 1.3; d = mix((.60, .72, .20), (.64, .69, .10), t).normalized(); tip = mix((1.945, 3.440, .575), (2.045, 3.535, .540), t) + Vector((0, 0, .022 * math.sin(6 * math.pi * p) * t)); h = tip - d * .640; lh = Vector((1.568, 3.158, .470)); la = Vector((.62, .10, .42)).normalized()
        return dict(at=(1.25, 2.72), face=-52, L=(tuple(lh), (.35, .80, -.40), la, .011), R=(h, (.2, .1, -.97), d), hips=(0, -.02 + .025 * t, -.36), tilt=10 + 2 * t, bend=16 + 7 * t, head=(8 - 3 * t, 0), footL=(.10, -.06), footR=(-.10, -.02), kneel='lr', gripL=60, gripR=72, props=lambda: (poker(tip, h, d), [cyl('kin2', lh - la * .13 + Vector(q), lh + la * .15 + Vector(q) * 1.6, .0062, SYCAMORE, seg=8) for q in ((0, 0, .003), (.006, .006, -.004), (-.005, .008, 0))]))
    return act

def scrub(s):
    """She stands behind the board: its feet in the suds, its head against her waist, the ribs away from her, and she leans over the top and rubs the cloth down it."""
    washday(s); tub(TUB); q_ = [float(v) for v in os.environ.get('SC', '118,.56,20,34,.05,.50').split(',')]; d, side = face_vec(q_[0]); P = lambda f, l, z: Vector((TUB[0], TUB[1], 0)) + d * f + side * l + Vector((0, 0, z))
    foot, top = P(.07, 0, .13), P(-.385, 0, .735); u = (top - foot).normalized(); n = d - u * d.dot(u); n.normalize(); washboard(foot, top, n); basket((3.34, 2.50), LINEN, .4, seed=2); mid = foot + u * q_[5] + n * .022
    def act(p):
        t = turn_(p); c = mid + u * (.066 * t); a, b = c + side * .055 + n * .040, c - side * .055 + n * .040
        def props():
            wet_ = wetlinen(); A = Matrix(((side.x, n.x, u.x), (side.y, n.y, u.y), (side.z, n.z, u.z))).to_4x4()
            for o in linen('sop', wet_, Matrix.Translation(c + n * .040) @ A @ Matrix.Diagonal((1.25, .42, .86, 1))):
                for v in o.data.vertices: v.co.y = max(v.co.y, -.105 + .012 * noise.noise(v.co * 14))
            bunch(c - u * .004 - n * .008, u, side, .112, .128, .046, wet_, 4); h1, h2 = c + d * .050 + side * .030 - Vector((0, 0, .050)), c + d * .022 - side * .070 - Vector((0, 0, .012)); heap(h1, .030, .015, MATS['lather'], 3, .9, 30); heap(h2, .026, .014, MATS['lather'], 7, .8, 30)
        go = d * .30 - u * .9
        return dict(at=tuple(P(-q_[1], 0, 0))[:2], face=q_[0], L=(a, go), R=(b, go), palmL=-n, palmR=-n, gripL=40, gripR=44, hips=(0, -q_[4] - .015 * t, -.04), tilt=q_[2], bend=q_[3] - 5 * t, head=(10 + 3 * t, 0), footL=(.11, .06), footR=(-.12, -.18), props=props)
    return act

def wring(s):
    washday(s); tub(TUB); P = s.world['mangle']; X = (Vector(P(1, 0, 0)) - Vector(P(0, 0, 0))).normalized(); Y = (Vector(P(0, 1, 0)) - Vector(P(0, 0, 0))).normalized(); c = P(.06, -.50, 0); basket((c[0], c[1]), LINEN, .1, .50, seed=3); c = P(.06, .40, 0); basket((c[0], c[1]), LINEN, .3, .50, seed=5); at = P(-.70, -.44, 0)[:2]; fwd, left = face_vec(-40); q_ = [float(v) for v in os.environ.get('WR', '.09,-.015,-45,-10,10,.0').split(',')]; at = (at[0] + left.x * q_[0] + fwd.x * q_[1], at[1] + left.y * q_[0] + fwd.y * q_[1])      # the hand towards the room turns the crank, the other holds on to the frame
    def act(p):
        h = s.crank(90 - 360 * p); f = Y.dot(h - Vector(P(-.545, 0, 0))) / CRANK; z = (h.z - .8) / CRANK
        def props(): ribbon([P(.03, -.52, .10), P(.03, -.475, .26), P(.03, -.425, .55), P(.04, -.385, .725), P(.05, -.33, .752), P(.05, -.20, .785), P(.055, -.09, .845), P(.06, 0, .873), P(.06, .09, .845), P(.06, .20, .785), P(.065, .33, .752), P(.07, .385, .72), P(.07, .42, .50), P(.07, .43, .26), P(.07, .46, .10)], .42, X, wetlinen(), amp=.024, seed=3, gather=.10, run=p)
        return dict(at=at, face=q_[2], R=(h, X * .25 + Y * .75 - Vector((0, 0, .20)), X, .014), L=(P(-.36, -.03, 1.200), X * .55 + Y * .75 - Vector((0, 0, .10)), Vector((0, 0, 1)), .020), hips=(q_[5], .06 + .055 * f, -.035 + .015 * z), tilt=8 + 4 * f, bend=13 + 8 * f - 6 * z, twist=q_[3] + q_[4] * f, head=(14 - 4 * f, -6), footL=(.12, .14), footR=(-.12, -.10), gripL=60, gripR=74, props=props)
    return act

def at_table(x=1.24, spreadL=.24, spreadR=.24, yL=1.86, yR=1.86, zL=.80, zR=.80, bend=22, dl=(-.1, -.9, -.35), dr=(.1, -.9, -.35), **kw):
    d = dict(at=(1.26, 2.23), face=176, L=((x + spreadL, yL, zL), dl), R=((x - spreadR, yR, zR), dr), hips=(0, -.03, -.01), tilt=7, bend=bend, head=(16, 0), footL=(.10, .04), footR=(-.10, -.03), gripL=25, gripR=25); d.update(kw); return d
def hang(s, era):
    washday(s); washing(era, red=True); basket((2.86, 2.60), LINEN, .5, seed=5)
    def act(p):
        t, u = turn_(p), wave(p); x, y, z = 2.19, 2.748 + AIR - .055 * u, 1.668 - .030 * u; return dict(at=(x, 2.46 + AIR), face=4, L=((x - .112, y - .004, z + .012), (.05, .30, .95), (1, 0, 0), .004), R=((x + .112, y - .004, z + .012), (-.05, .30, .95), (1, 0, 0), .004), hips=(.008 * t, .02 - .012 * u, .0), tilt=0, bend=-6 + 3 * u, side=1.5 * t, head=(-20 + 3 * u, 5 * t), footL=(.09, .04), footR=(-.09, -.05), gripL=62, gripR=62, props=lambda: flannel(u, MATS['flannel' if era == '1900' else 'towelg']))
    return act
KETTLE = ('kettle', 'spout', 'khandle')
def cook(s, era):
    washday(s); s.hide('potb', 'potl', 'poth', *KETTLE); washing(era); supper(s.world['table']); room.kettle((1.60, 3.77, .856), room.IRON, 1.05, rot=2.6); c = Vector((2.02, 3.665, .855))      # the stew has the place over the fire, the kettle keeps warm beside it
    lathe('potn', [(0, 0), (.115, 0), (.132, .02), (.137, .150), (.143, .156), (.132, .156), (.122, .02), (0, .012)], room.IRON, tuple(c)); lathe('stew', [(0, .118), (.08, .1185), (.129, .117)], mat('stewm', (.115, .055, .022), .30, bump=.9, bscale=60, vary=.3), tuple(c), seg=40); tube('potnh', [tuple(c + Vector(q)) for q in ((-.137, 0, .128), (-.150, -.050, .10), (-.095, -.128, .086), (0, -.158, .082), (.095, -.128, .086), (.150, -.050, .10), (.137, 0, .128))], .006, room.IRON)
    def act(p):
        a = 2 * math.pi * p; b = c + Vector((.058 * math.cos(a), .050 * math.sin(a), .075)); h = Vector((1.985 + .040 * math.cos(a), 3.385 + .034 * math.sin(a), 1.200))
        return dict(at=(1.725, 2.925), face=-10, L=None, R=(h, (-.30, .85, -.05), h - b, .007), hips=(0, 0, 0), tilt=8, bend=14 + 2.2 * math.sin(a), twist=2.5 * math.cos(a), head=(11 + 2 * math.sin(a), 5), footL=(.10, .05), footR=(-.10, -.04), gripL=40, gripR=70, props=lambda: cyl('spoon', b, h, .007, SYCAMORE))
    return act
def seated(at, face, L=None, R=None, bend=8, head=(16, 0), **kw):
    fwd, left = face_vec(face); a = Vector((*at, 0)) + fwd * .06; d = dict(at=(a.x, a.y), face=face, L=L, R=R, hips=(0, -.09, -.245), tilt=-4, bend=bend, head=head, footL=(.10, .36), footR=(-.09, .30)); d.update(kw); return d
def eat(s, setting, lip=(1.893, 1.774, 1.075)):       # lip: where the mug stands when its rim is at her mouth
    s.chair((2.11, 1.78), 92, seat=True); T = s.world['table']; setting(T); cup = Vector(T(.50, -.13, .76)); ear = -.95       # the mug's handle points back towards her and the light
    def act(p):
        t = min(1, max(0, (p - .05) / .60)); t = t * t * (3 - 2 * t); m = mix(cup, lip, t) + Vector((-.05, 0, .02)) * math.sin(math.pi * t); tilt = .56 * t; R = Matrix.Rotation(tilt, 3, 'Y'); h = m + R @ Vector((.076 * math.cos(ear), .076 * math.sin(ear), .046)); up = R @ Vector((0, 0, 1))
        return seated((2.11, 1.78), 92, L=(h, mix((-.92, .35, .02), (-.80, .55, .20), t), up, .0076), R=(T(.50, .19, .778), (-.95, -.30, .02)), palmR=(.0, -.04, -1), gripR=6, bend=24 - 17 * t, head=(24 - 21 * t, -6 + 6 * t), elbowL=(.42, .10, .55), elbowR=(-.50, .10, .55), props=lambda: mug(m, rot=ear, tilt=tilt))
    return act

# ---------------------------------------------------------------- Monday, 1900
@clip('a01', 1900, 'gas fire', 18, 9, note='lighting the range')
def _(s): return kneel_fire(s)

def stream(p, q, r=.006): cyl('water', p, q, r, MATS.get('waterjet') or mat('waterjet', (.8, .85, .9), .05, **{'Transmission Weight': .9, 'IOR': 1.33}), r2=r * .8, seg=10)
@clip('a02', 1900, 'gas fire', 12, 6, note='one cold tap')
def _(s):
    washday(s); s.hide('gbucket', 'ghandle'); bucket((.80, 2.98, 0), handle='down')
    def act(p):
        t = turn_(p)
        def props(): bucket((.245, 2.47, .826), rot=1.57, handle='down'); stream((.203, 2.46, 1.10), (.203, 2.46, .86))
        return dict(at=(.73, 2.53), face=94, L=((.128, 2.46, 1.226), (-.75,0,-.65), (0, 1, 0), .0075, True), R=((.25, 2.61, 1.09), (-.9, -.2, -.3)), palmR=(0, 0, -1), hips=(.006 * t, .02, -.01), tilt=6, bend=17 + 2.4 * t, head=(14 + 4 * t, 0), footL=(.09, .05), footR=(-.10, -.06), gripL=50, gripR=60, props=props)
    return act

@clip('a03', 1900, 'gas fire', 14, 6, loop=False, note='six bucketfuls into the copper')
def _(s):
    washday(s); s.hide('gbucket', 'ghandle', 'copperlid', 'lidh'); bucket((.80, 2.98, 0), handle='down'); cyl('candle', (3.02, 5.70, .84), (3.02, 5.70, .96), .012, MATS['tallow']); fl = lathe('cflame', [(0, 0), (.007, .010), (.006, .022), (0, .042)], emit('cflamem', (1, .55, .16), 60, 'copper'), (3.02, 5.70, .965), seg=12); fl.visible_shadow = False; light('candle', 'POINT', (3.04, 5.62, 1.02), 15, (1, .62, .27), 'copper', .02)
    def act(p):
        t = p * p * (3 - 2 * p); c = mix((3.47, 5.40, .90), (3.47, 5.44, 1.04), t)
        def props():
            bucket(c, rot=.1, tilt=-.25 - .95 * t, handle='down')
            if t > .3: stream((3.45, c.y + .20 * t, c.z + .16), (3.44, c.y + .28, .72), .012)
        return dict(at=(3.56, 5.06), face=10, L=(c + Vector((-.14, -.02, .12)), (0, 1, .1)), R=(c + Vector((.15, -.04, .12)), (0, 1, .1)), palmL=(1, 0, 0), palmR=(-1, 0, 0), hips=(0, 0, 0), tilt=5, bend=10 + 4 * t, head=(12, 0), footL=(.10, .08), footR=(-.10, -.10), gripL=60, gripR=60, props=props)
    return act

@clip('a04', 1900, 'gas fire day', 10, 12, note='bread and tea before the others go to the mill')
def _(s):
    washday(s); basket((3.06, 2.62), LINEN, .4, seed=2); T = s.world['table']; loaf(T(.12, .13, .765), 0, cut=-.085); breadslice(T(-.30, -.16, .772), .4); breadslice(T(-.285, -.145, .785), 1.1); breadslice(T(.24, -.17, .772), .2); mug(T(-.42, -.02, .76), rot=2); mug(T(.44, -.10, .76), rot=5); plate(T(-.30, -.16, .76)); plate(T(.24, -.17, .76)); teapot(T(-.14, .02, .76), 2.7)
    def act(p):
        t = turn_(p); k = Vector((.10, -.96, -.20)).normalized(); e = Vector(T(.12, .13, .765)); h = Vector((e.x - .100, e.y + .105, .846)) - k * (.050 * t)
        return at_table(bend=24 + 1.5 * t, twist=3 * t, L=((e.x + .035, e.y + .035, .885), (-.35, -.85, -.22)), palmL=(-.1, -.2, -1), R=(h - k * .052, (.55, -.70, -.35), k, .011), gripL=38, gripR=70, elbowR=(-.62, -.22, .80), head=(12, 0), props=lambda: knife(h, k))
    return act

@clip('a05', 1900, 'day fire', 16, 14, note='possing')
def _(s):
    washday(s); tub(TUB, idle=False); basket((3.38, 2.46), LINEN, .4, seed=2); face = 92; at = (2.86, 2.66); fwd, left = face_vec(face); C = Vector((*TUB, 0))
    def act(p):
        t = wave(p) ** .8; z = .165 * t; foot = C + Vector((0, .02 * turn_(p), .215 + z)); top = C - fwd * (.13 - .03 * t) + left * (.02 * turn_(p)) + Vector((0, 0, 1.00 + z)); d = (top - foot).normalized(); r, l = top - d * .06, top - d * .17
        return dict(at=(2.90, 2.66), face=face, L=(l, fwd * .6 - left * .75 + Vector((0, 0, .1)), d), R=(r, fwd * .6 + left * .75 + Vector((0, 0, .1)), d), hips=(0, -.03, -.05 + .05 * t), tilt=10 - 6 * t, bend=23 - 14 * t, head=(27 - 5 * t, 3), footL=(.13, .05), footR=(-.13, -.08), gripL=74, gripR=74, props=lambda: (posser(foot, top), lather(TUB, SUDS, .2535, 5, level=.016 * (1 - t), push=foot.lerp(top, .3))))
    return act
@clip('a06', 1900, 'day fire', 12, 14, note='washboard')
def _(s): return scrub(s)
@clip('a07', 1900, 'day fire', 18, 12, note='mangle')
def _(s): return wring(s)

@clip('a08', 1900, 'day fire', 28, 12, loop=False, note="Sunday's joint, cold")
def _(s):
    washday(s); tub(TUB)
    def setting(T): plate(T(.34, .05, .76), .12); fork(T(.455, .015, .786), T(.335, .045, .790)); joint(T(.325, .055, .772)); plate(T(-.12, .08, .76), .15); loaf(T(-.28, -.10, .76), -.3); heap(T(-.44, .14, .765), .14, .12, LINEN, 9, .8)
    return eat(s, setting)

@clip('a09', 1900, 'day fire', 14, 8, note='no drying weather: everything goes over the range')
def _(s):
    return hang(s, '1900')

@clip('a10', 1900, 'day fire', 14, 14, note='the suds do the floor')
def _(s):
    washday(s); s.chair((1.93, 1.76), 92); washing('1900'); s.hide('scuttle', 'sch', 'ck'); wet((2.30, 2.54), .46, .26, 2); bucket((2.02, 2.90, 0), water='suds', handle='down', rot=.5)
    def act(p):
        a = 2 * math.pi * p; q = Vector((2.425 + .085 * math.cos(a), 2.57 + .075 * math.sin(a), .03)); t = math.cos(a); al = Vector((math.cos(2.0), math.sin(2.0), 0))
        def props(): box('brush', q + Vector((0, 0, .012)), (.17, .046, .032), SYCAMORE, .008, (0, 0, 2.0)); box('bristle', q, (.158, .044, .02), mat('bristle', (.20, .13, .05), 1), .002, (0, 0, 2.0))
        return dict(at=(2.80, 2.62), face=97, L=((2.50, 2.37, .045), (-.85, -.25, -.12)), palmL=(0, 0, -1), R=(q + Vector((0, 0, .022)), (-.85, .25, -.35), al, .020), hips=(0, -.12 - .015 * t, -.40), tilt=50, bend=26 - 1.5 * t, head=(-6 + 2 * t, 0), footL=(.12, -.14), footR=(-.12, -.10), kneel='lr', gripL=8, gripR=52, twist=3 * math.sin(a), props=props)
    return act

@clip('a11', 1900, 'day gas fire', 14, 10, note='tea for four, on the same fire')
def _(s):
    return cook(s, '1900')

@clip('a12', 1900, 'gas fire', 14, 9, note='damp it down, fold it, ready to iron')
def _(s):
    s.chair((2.13, 1.78), 92); washing('1900'); T = s.world['table']; folded(T(-.42, .02, .76), 7, .30, .26, LINEN, .1, seed=1); folded(T(.42, .06, .76), 4, .28, .24, [LINEN, MATS['oldwhite']], .15, seed=2); linen('damp_case', LINEN, Matrix.Translation(T(-.02, 0, .760)) @ Matrix.Rotation(.10, 4, 'Z'))
    def act(p): t = wave(p); return at_table(x=1.24, spreadL=.07 + .11 * t, spreadR=.07 + .11 * t, yL=1.77 - .07 * t, yR=1.77 - .07 * t, zL=.797, zR=.797, bend=23 + 4 * t, dl=(-.22, -.9, -.24), dr=(.22, -.9, -.24), palmL=(0, -.1, -1), palmR=(0, -.1, -1), gripL=14, gripR=16)
    return act

@clip('a13', 1900, 'gas fire', 12, 8, loop=False, note='another penny')
def _(s):
    washing('1900'); s.chair((2.62, 2.30), 100); c = Vector((2.86, 3.12, 1.14))
    for o in s.before:                                                                  # one of the pair from the mantelpiece
        if o.name.split('.')[0] in ('cstick', 'cnd') and sum((o.matrix_world @ Vector(q)).x for q in o.bound_box) / 8 > 2.2: o.hide_render = True
    lathe('hstick', [(0, 0), (.045, 0), (.045, .010), (.014, .022), (.012, .06), (.020, .075), (.010, .09), (.012, .15), (.024, .165), (.014, .175), (.014, .195), (0, .195)], BRASS, tuple(c - Vector((0, 0, .10))), seg=28); cyl('hcnd', c + Vector((0, 0, .08)), c + Vector((0, 0, .150)), .010, MATS['tallow'])
    for o in s.before:                                                                  # a card calendar has no glass to catch the candle
        if 'glass' in o.name.lower() and ((sum(((o.matrix_world @ Vector(q)) for q in o.bound_box), Vector()) / 8) - Vector((2.93, 3.985, 1.40))).length < .15: o.hide_render = True
    coin = lambda t: mix((2.95, 3.50, 1.30), (3.05, 3.745, 1.70), t)                    # the penny on its way to the slot
    fl = lathe('hflame', [(0, 0), (.0055, .008), (.005, .019), (0, .036)], emit('hflamem', (1, .50, .13), 34, 'fire'), tuple(c + Vector((0, 0, .156))), seg=12); fl.visible_shadow = False; light('hcandle', 'POINT', tuple(c + Vector((0, 0, .176))), 3.2, (1, .56, .20), 'fire', .012)
    def act(p): t = p * p * (3 - 2 * p); return dict(at=(3.14, 3.46), face=52, L=(tuple(c), (-.92, .10, .1), (0, 0, 1), .012), R=(coin(t), mix((-.7, .5, .2), (-.3, .7, .6), t), (0, 1, .2), .0016), props=lambda: cyl('penny', coin(t) + Vector((-.0008, .008, .004)), coin(t) + Vector((.0008, .008, .004)), .0150, mat('bronze', (.20, .095, .045), .42, .8)), hips=(0, .03 * t, .022 * t), tilt=-2, bend=-2, side=5 * t, head=(10 - 26 * t, 4 - 22 * t), footL=(.09, .02), footR=(-.09, -.02), gripL=62, gripR=58)
    return act

@clip('a14', 1900, 'gas fire', 18, 9, note='mending')
def _(s):
    washing('1900'); c = (2.86, 2.62); s.chair(c, 114, seat=True); fwd, left = face_vec(114); q = Vector((*c, 0)) + fwd * .34; basket((3.16, 2.28), LINEN, .2, .40, seed=5); linen('mend', MATS['workblue2'], Matrix.Translation((*c, 0)) @ Matrix.Rotation(math.radians(114), 4, 'Z'))
    def act(p):
        t = wave(p) ** 1.4; h = q + left * .062 + fwd * .010 + Vector((0, 0, .742)); e = q + left * .040 + fwd * .030 + Vector((0, 0, .818)); r = e - left * (.030 + .20 * t) - fwd * .012 + Vector((0, 0, .012 + .16 * t))
        def props():
            cyl('thread', e, r, .0006, LINEN); cyl('sneedle', r - left * .012, r + left * .024, .0009, STEEL)
        return seated(c, 114, L=(h, fwd * .78 - left * .55 + Vector((0, 0, .12))), palmL=(0, 0, 1), R=(r, fwd * .75 + left * .55, Vector((0, 0, 1)) + left * .25, .004), bend=20, head=(26 - 3 * t, -4 * t), gripL=30, gripR=52, props=props)
    return act

# ---------------------------------------------------------------- Monday, 1935
@clip('b01', 1935, 'bulb fire', 10, 8, loop=False, note='the switch')
def _(s):
    def act(p): t = p * p * (3 - 2 * p); return dict(at=(3.05, 3.46), face=-8, L=None, R=((3.15, 3.882 - .10 * (1 - t), 1.335 - .10 * (1 - t)), (.1, 1, .1)), hips=(0, 0, 0), tilt=0, bend=2, head=(-4, 6 + 20 * t), footL=(.09, .05), footR=(-.09, -.04), gripR=30)
    return act
@clip('b02', 1935, 'bulb fire', 18, 9, note='still a coal fire to light')
def _(s): return kneel_fire(s)
@clip('b03', 1935, 'day fire', 12, 14, note='still by hand')
def _(s): return scrub(s)
@clip('b04', 1935, 'day fire', 18, 12, note='still the mangle')
def _(s): return wring(s)
@clip('b05', 1935, 'day fire', 28, 12, loop=False, note='dinner')
def _(s):
    washday(s); washing('1935')
    def setting(T): plate(T(.34, .05, .76), .12); fork(T(.455, .015, .786), T(.335, .045, .790)); potato(T(.32, .07, .772)); loaf(T(-.20, -.02, .76), -.3); plate(T(-.02, .12, .76), .10)
    return eat(s, setting, (1.903, 1.774, 1.084))
@clip('b09', 1935, 'day fire', 12, 8, note='still over the fire')
def _(s): return hang(s, '1935')
@clip('b10', 1935, 'day bulb fire', 14, 10, note='still the same fire')
def _(s): return cook(s, '1935')
def duster(): return MATS.get('duster36') or sf.garment('duster36', (.58, .40, .10), .10, thru=.05, crumple=.5, weave=.9)
@clip('b06', 1935, 'day fire bulb', 14, 11, note='dust shows now')
def _(s):
    washing('1935')
    for o in s.before:                                                                  # she has picked one of the pair up, to dust where it stood
        if o.name.split('.')[0] in ('cstick', 'cnd') and sum((o.matrix_world @ Vector(q)).x for q in o.bound_box) / 8 < 2.2: o.hide_render = True
    def stick(c): lathe('hstick', [(0, 0), (.045, 0), (.045, .010), (.014, .022), (.012, .06), (.020, .075), (.010, .09), (.012, .15), (.024, .165), (.014, .175), (.014, .195), (0, .195)], BRASS, tuple(c - Vector((0, 0, .115))), seg=28); cyl('hcnd', c + Vector((0, 0, .065)), c + Vector((0, 0, .145)), .010, MATS['tallow'])
    def act(p):
        t = turn_(p); h = Vector((2.480 + .085 * t, 3.385, 1.432)); c = Vector((2.150, 3.195, 1.190 + .006 * t))
        return dict(at=(2.33, 2.80), face=-6, L=(c, (.6,.75,.1), (0, 0, 1), .0125), R=(h + Vector((0, -.012, .016)), (-.10, .98, .06)), palmR=(0, .05, -1), hips=(0, .03, .0), tilt=6, bend=8, twist=-3 * t, head=(2, -5 * t), footL=(.09, .05), footR=(-.09, -.05), gripL=20, gripR=30, elbowL=(.42, .02, .55), elbowR=(-.75, -.20, .75), props=lambda: (stick(c), heap(h - Vector((0, -.01, .021)), .098, .030, duster(), 3, .8, 60), ribbon([h + Vector((0, .02, -.006)), h + Vector((0, -.055, -.006)), h + Vector((.004, -.098, -.026)), h + Vector((.008, -.104, -.085)), h + Vector((.004, -.100, -.120))], .15, (1, .06, 0), duster(), 'dst', seed=4, amp=.010, thick=.0016)))
    return act

@clip('b07', 1935, 'bulb fire', 18, 12, note='the iron and the lamp share one wire')
def _(s):
    washing('1935'); T = s.world['table']; box('blanket', T(-.06, .0, .768), (.98, .60, .012), mat('blanketm', (.50, .43, .32), .97, bump=.6, bscale=240), .005, (0, 0, .10)); ic = linen('iron', MATS['shirtblue'], Matrix.Translation(T(0, 0, .760)) @ Matrix.Rotation(.10, 4, 'Z'))
    for v in (v for o in ic for v in o.data.vertices if v.co.z < -.004): k = min(1, -v.co.z / .22); x = v.co.x; v.co.y += k * (.020 * math.sin(17 * x + .6 + v.co.z * 1.5) + .011 * math.sin(35 * x + 2)) - .012 * k; v.co.x = x * (1 - .09 * k) + .015 * k; v.co.z += .02 * k * math.sin(9 * x + 1)
    folded(T(.50, .10, .775), 4, .20, .24, [LINEN, MATS['towelg']], .1, seed=3); fwd, left = face_vec(178)
    def act(p):
        t = turn_(p); q = turn_(p, 1, -.09); c = T(.02 + .15 * t, .055 + .045 * t, .784); rot = 2.8 - .17 * t; R = Matrix.Rotation(rot, 3, 'Z'); grip = Vector(c) + R @ Vector((.01, 0, .098)); dx, dy = -.075 + .040 * q, -.034 + .017 * q
        def props():
            lamp = s.swing(dx, dy); tail, _g = electric_iron(c, rot); lathe('adaptor', [(0, 0), (.016, 0), (.016, .05), (0, .05)], MATS['bakelite'], lamp + Vector((-.004, 0, .012)), seg=20); flex(tail, lamp + Vector((-.012, 0, .02)), .24 + .03 * t, 46, rest=c[2] + .001, bow=.17)
        return dict(at=(1.17 + .03 * t, 2.155), face=178, R=(Vector(T(-.335, .11, .797)), fwd * .85 + left * .12 - Vector((0, 0, .30))), palmR=(0, 0, -1), L=(grip, fwd * .85 - left * .1 - Vector((0, 0, .15)), R @ Vector((1, 0, 0)), .0135, True), hips=(.012 * t, -.03, -.01), tilt=10, bend=28 - 3 * t, twist=8 * t, head=(16, -4 * t), footL=(.10, .04), footR=(-.10, -.03), gripR=10, gripL=75, props=props)
    return act

@clip('b08', 1935, 'bulb fire', 36, 8, loop=False, note='the wireless')
def _(s):
    washing('1935'); box('wdialon', (.62, 3.6495, .985), (.058, .002, .013), emit('dial', (1, .62, .24), .55, 'bulb'), .001); c = (2.86, 2.62); s.chair(c, 114, seat=True); fwd, left = face_vec(114); up = Vector((0, 0, 1)); q = Vector((*c, 0)) + fwd * .34; wool = mat('wool', (.075, .145, .130), .98, bump=1.6, bscale=170, vary=.2); B = Vector((3.13, 2.34, .012)); lathe('ball', [(.042 * math.sin(math.pi * k / 14), .042 - .042 * math.cos(math.pi * k / 14)) for k in range(15)], wool, tuple(B), seg=28)
    for k in range(9):                                                                  # turns of yarn on the ball
        A = Matrix.Rotation(k * 2.4, 3, 'Z') @ Matrix.Rotation(.5 + k * .9, 3, 'X'); strand([B + up * .042 + A @ Vector((.0425 * math.cos(2 * math.pi * i / 14), .0425 * math.sin(2 * math.pi * i / 14), .006 * math.sin(k))) for i in range(15)], wool, .0014, .0010, 40, .27)
    def act(p):
        g = min(1, max(0, (p - .36) / .13)); g = g * g * (3 - 2 * g); e = min(1, max(0, (p - .70) / .13)); g -= e * e * (3 - 2 * e); k = (1 - .88 * g); t, u = k * turn_(p, 4), k * turn_(p, 4, .25)
        a, b = q + left * (.066 + .010 * t) + up * (.742 + .010 * u), q - left * (.066 + .010 * u) + up * (.742 + .012 * t); na, nb = (-left * .95 + fwd * .42 + up * .30).normalized(), (left * .95 + fwd * .42 + up * .30).normalized()
        def props():
            m_ = (a + b) / 2 + fwd * .040 + up * .020; ribbon([m_ + up * .006, m_ + fwd * .004 - up * .03, m_ + fwd * .006 - up * .075, q + fwd * .058 + up * .628, q + fwd * .095 + up * .604, q + fwd * .150 + up * .575], .13, left, wool, amp=.007, seed=4, thick=.004)
            for h, d, w in ((a, na, .010 * t), (b, nb, -.010 * t)): cyl('needle', h - d * .10 + up * w, h + d * .13 + up * w, .0020, STEEL); lathe('knob', [(0, -.004), (.005, 0), (0, .004)], MATS['bakelite'], h - d * .10 + up * w, seg=12)
            strand([a + na * .085 + up * (.010 * t + .004), a + fwd * .035 + up * .012, a + left * .030 - fwd * .015 - up * .015, q + left * .185 - fwd * .06 + up * (.615 + .004 * u), q + left * .275 - fwd * .12 + up * .44, q + left * .30 - fwd * .20 + up * .20, Vector((3.03, 2.305, .016)), Vector((3.075, 2.318, .013)), B + Vector((-.030, -.020, .020))], wool)
        return seated(c, 114, L=(a, fwd * .9 - left * .3, na, .0085, True), R=(b, fwd * .9 + left * .3, nb, .0085, True), bend=10 - 5 * g, head=(15 - 15 * g, 6 - 32 * g), gripL=60, gripR=60, props=props)
    return act

# ---------------------------------------------------------------- the night the light came on
@clip('t01', 1933.6, 'bulb fire', 12, 8, loop=False, note='click')
def _(s):
    def act(p): t = p * p * (3 - 2 * p); return dict(at=(3.05, 3.46), face=-4, L=None, R=((3.15, 3.882, 1.335), (.1, 1, .1)), hips=(0, 0, 0), tilt=-1, bend=-2, twist=4 + 20 * t, head=(-2 - 14 * t, 4 + 44 * t), footL=(.09, .05), footR=(-.09, -.04), gripR=30)
    return act
@clip('t02', 1933.6, 'bulb fire', 12, 10, note='the soot')
def _(s):
    UP = .23                                                             # she stands on a low stool to reach over the shelf
    def props(k):
        o = heap((0, 0, 0), .072, .022, LINEN, 3, .8, 40); o.data.transform(Matrix.Translation((k.x, WALL_Y - .001, k.z + .01)) @ Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Rotation(math.radians(15), 4, 'Z'))      # a folded cloth, flat to the wall under her palm
        box('stool', (2.20, 3.075, UP + .010 - .014), (.40, .25, .028), SYCAMORE, bevel=.006)
        for x in (-1, 1): box('stoolleg', (2.20 + .155 * x, 3.075, (UP - .018 + .030) / 2), (.026, .21, UP - .048), SYCAMORE, bevel=.004, rot=(0, .07 * x, 0))
        box('stoolrail', (2.20, 3.075, .11), (.30, .022, .045), SYCAMORE, bevel=.004)
    def act(p):                                                          # she wipes at the wall beside the clean square where the picture hung
        t, u = turn_(p), turn_(p, 1, .25); k = Vector((2.322 + .038 * t, WALL_Y - .036, 1.735 + .035 * u))
        return dict(at=(2.20, 3.07), face=-2, L=((1.750, 3.412, 1.440), (-.62, .78, -.05)), palmL=(0, 0, -1), R=(k, (-.10, .10, 1)), palmR=(0, 1, 0), hips=(.010 * t, .03, UP), tilt=5, bend=9 + 1.5 * u, twist=7 - 2 * t, head=(-8 - 2 * u, -6 - 3 * t), footL=(.085, .03, UP), footR=(-.085, .0, UP), gripL=14, gripR=6, props=lambda: props(k))
    return act
