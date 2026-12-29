"""The clutter a kitchen gathers: pictures, coats, crocks, things on nails. Each knows the years it hung there."""
import surfaces as sf
from kit import *

def picture(name, loc, w, h, facing=(0, -1), years=None, wood=None, border=.022, tilt=.05, mount=0, string=True):
    """A framed print under old glass, hung from a nail and leaning forward a little."""
    import room as R
    g = sf.G('pic_' + name + str(loc[0])); v = g.uv(); t = img(f'{PAT}/{name}.jpg', g.nt); g.L.new(v, t.inputs[0]); fox = g.ramp(g.noise(11, 6), .55, .72, 0, .45); c = g.mix(fox, t.outputs[0], (.32, .22, .11)); m = g.done(c, .55, Coat_Weight=.55, Coat_Roughness=g.m('MULTIPLY', g.smear('surfaceimperfections001', .3), .35))
    f = Vector((*facing, 0)); s = Vector((-f.y, f.x, 0)); M = Matrix.Translation(loc) @ Matrix(((s.x, -f.x, 0, 0), (s.y, -f.y, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))) @ Matrix.Rotation(-tilt, 4, 'X'); wood = wood or R.DARKWOOD; out = []; D = .020
    me = bpy.data.meshes.new('pic'); y = -.006; W, H_ = w / 2 - border * .8, h / 2 - border * .8; me.from_pydata([(-W, y, -H_), (W, y, -H_), (W, y, H_), (-W, y, H_)], [], [(0, 1, 2, 3)]); u = me.uv_layers.new(); [setattr(u.data[i], 'uv', q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; out.append(obj('pic', me, m, years=years))
    if mount: me = bpy.data.meshes.new('mt'); a, b = W, H_; c_, d = W - mount, H_ - mount; me.from_pydata([(-a, y - .002, -b), (a, y - .002, -b), (a, y - .002, b), (-a, y - .002, b), (-c_, y - .002, -d), (c_, y - .002, -d), (c_, y - .002, d), (-c_, y - .002, d)], [], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); out.append(obj('mt', me, mat('mount', (.50, .42, .28), .9, vary=.12), years=years))
    prof = [(0, 0), (0, -D * .7), (border * .25, -D), (border * .55, -D * .9), (border * .7, -D * .55), (border * .85, -D * .6), (border, -D * .3), (border, 0)]
    for (cx, cz, L_, a) in ((0, h / 2, w, 0), (0, -h / 2, w, math.pi), (-w / 2, 0, h, math.pi / 2), (w / 2, 0, h, -math.pi / 2)):
        ca, sa = math.cos(a), math.sin(a); V = []
        for e in (-1, 1):
            for p, q in prof: lx, lz = e * (L_ / 2 - p), -p; V.append((cx + ca * lx + sa * lz, q, cz - sa * lx * -1 + ca * lz if a in (math.pi / 2, -math.pi / 2) else cz + ca * lz))
        n = len(prof); me = bpy.data.meshes.new('fr'); me.from_pydata(V, [], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]); out.append(obj('fr', me, wood, years=years))
    if string: out += [tube('wire', [(-w * .3, .008, h * .36), (0, .012, h / 2 + .07), (w * .3, .008, h * .36)], .0012, R.STEEL, years, smooth=False), cyl('nail', (0, .012, h / 2 + .072), (0, -.012, h / 2 + .078), .003, R.STEEL, years=years)]
    for o in out: o.matrix_world = M @ o.matrix_basis
    return out

PEGGED = {1: 'coat_shawl', 4: 'coat_long', 7: 'coat_other', 5: 'coat_other', 6: 'coat_long', 8: 'coat_long', 9: 'coat_short'}
def coat(x, y, z, m, L=.85, w=.36, seed=0, years=None, facing=-1, turn=0., lean=(0, 0)):
    """An outdoor coat on its peg, simulated in linen.py. x, y, z: the wall behind it and the loop it hangs from."""
    n = PEGGED[seed] if not (seed == 7 and L < .9) else 'coat_anorak'
    with bpy.data.libraries.load(os.path.join(HERE, 'assets', 'linen.blend')) as (a, b): b.objects = [q for q in a.objects if q == n]
    o = b.objects[0]; bpy.context.scene.collection.objects.link(o) if o.name not in bpy.context.scene.collection.objects else None; o.name = o.data.name = 'coat'; o.data.materials.clear(); o.data.materials.append(m)
    k = L / -min(v.co.z for v in o.data.vertices); o.matrix_world = Matrix.Translation((x, y - .045 * min(1, k), z + .03)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Diagonal((min(1, k ** .5), min(1, k), k, 1))
    s = o.modifiers.new('w', 'SMOOTH'); s.factor = .5; s.iterations = 4; u = o.modifiers.new('u', 'SUBSURF'); u.levels = u.render_levels = 1; t = o.modifiers.new('t', 'SOLIDIFY'); t.thickness = .0045
    if years: o['y0'], o['y1'] = years
    return o
def shirt_on_hanger(x, y, z, m, L=.85, w=.36, seed=0, years=None, facing=-1):
    """A coat or shawl hung by its loop: narrow at the hook, heavy folds below."""
    nx, nz = 46, 60; bm = bmesh.new(); V = []
    for j in range(nz + 1):
        t = j / nz; row = []; ww = w * (.30 + .70 * min(1, (t * 3.2) ** .7)) * (1 + .10 * t); drop = .055 * math.exp(-t * 9)
        for i in range(nx + 1):
            s_ = i / nx * 2 - 1; fold = math.cos(s_ * 8.5 + seed + .5 * math.sin(t * 3)) * (.012 + .026 * t) + .035 * noise.noise(Vector((s_ * 2.1 + seed, t * 2.4, seed))) * (.4 + t); d = (.055 + .045 * math.sin(min(1, t * 1.6) * math.pi * .5)) * math.sqrt(max(0, 1 - s_ ** 2 * .96)); row.append(bm.verts.new((x + s_ * ww / 2, y + facing * (d + fold), z - t * L - drop * -abs(s_) * 2 - abs(s_) ** 2 * .10 * math.exp(-t * 4) + .02 * noise.noise(Vector((s_ * 3, seed, 9))) * t)))
        V.append(row)
    for a, b in zip(V, V[1:]):
        for i in range(nx): bm.faces.new((a[i], b[i], b[i + 1], a[i + 1]))
    o = obj('coat', from_bm('coat', bm), m, years=years, smooth=True); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .006; u = o.modifiers.new('u', 'SUBSURF'); u.levels = u.render_levels = 1; return o

def clog(c, rot, years=None):
    """Lancashire clog: waxed leather on an alder sole shod with iron."""
    import room as R
    M = Matrix.Translation(c) @ Matrix.Rotation(rot, 4, 'Z'); le = sf.MATS.get('clogleather') or sf.wood('clogleather', 'dark_wood', .3, (.16, .11, .09), sat=.4, val=.8, rough=-.25, scrub=.25); out = []; n = 28
    def ring(z, k, heel, toe): return [((toe if math.cos(a) > 0 else heel) * math.cos(a), k * math.sin(a) * (1 - .16 * max(0, -math.cos(a))), z + .012 * max(0, math.cos(a)) ** 2) for a in [2 * math.pi * i / n for i in range(n)]]
    def shell_(name, rings, m):
        V = [p for r in rings for p in r]; F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(rings) - 1) for i in range(n)]; me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); o = obj(name, me, m, years=years, smooth=True); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .004; u = o.modifiers.new('u', 'SUBSURF'); u.levels = u.render_levels = 2; out.append(o)
    shell_('clogsole', [ring(.0, .040, .115, .130), ring(.022, .044, .118, .138), ring(.026, .043, .117, .136)], R.SYCAMORE); up = []
    for z, k, he, to in ((.027, .043, .115, .134), (.045, .044, .114, .128), (.062, .040, .112, .100), (.078, .034, .110, .040), (.092, .031, .108, .012), (.100, .030, .107, .006)): up.append(ring(z, k, he, to))
    shell_('clogup', up, le)
    for o in out: o.matrix_world = M @ o.matrix_basis
    return out

def onions(p, years=None):
    sk = sf.G('onionskin'); c = sk.mix(sk.noise(18, 4, sk.map(sk.obj(), (1, 1, .1))), (.30, .115, .030), (.52, .27, .09)); sk.done(c, .34, Coat_Weight=.2); r = random.Random(4); tube('ostr', [p, (p[0], p[1], p[2] - .62)], .004, MATS['towel'], years)
    for k in range(11): a = k * 2.4; z = p[2] - .12 - k * .045; q = r.uniform(.026, .036); o = lathe('onion', [(0, -q * .9), (q * .5, -q * .82), (q, -q * .1), (q * .8, q * .55), (q * .28, q * .95), (.004, q * 1.7), (0, q * 1.7)], MATS['onionskin'], (p[0] + math.cos(a) * .036, p[1] + math.sin(a) * .036, z), (r.uniform(-.7, .7), r.uniform(-.7, .7), 0), 20, years)

def geranium(c, years=None, seed=2):
    """A leggy window-sill geranium in a clay pot."""
    r = random.Random(seed); clay = mat('clay', (.36, .15, .075), .85, bump=.3, bscale=60, vary=.3); lathe('pot', [(0, 0), (.040, 0), (.052, .085), (.060, .085), (.062, .108), (.054, .108), (.048, .088), (0, .088)], clay, c, years=years, seg=32); lf = sf.G('leafm'); n = lf.noise(14, 4); lf.done(lf.mix(n, (.035, .085, .022), (.11, .17, .05)), .6, lf.bump(lf.noise(60, 3), .4, .002)); lf.thin(.35, (.75, 1, .45)); fl = mat('petal', (.42, .035, .030), .7, **{'Subsurface Weight': .3}); st = mat('stemm', (.12, .11, .045), .7)
    for i in range(9):
        a, L_ = r.uniform(0, 6.28), r.uniform(.10, .24); tip = Vector((c[0] + math.cos(a) * L_ * .45, c[1] + math.sin(a) * L_ * .55, c[2] + .10 + L_)); tube('stem', [(c[0], c[1], c[2] + .09), tuple(Vector((c[0] + math.cos(a) * L_ * .12, c[1] + math.sin(a) * L_ * .14, c[2] + .10 + L_ * .55))), tuple(tip)], .0032, st, years)
        for k in range(5):
            b = r.uniform(0, 6.28); q = r.uniform(.026, .046); p = tip + Vector((math.cos(b) * .045, math.sin(b) * .045, r.uniform(-.07, .02))); bm = bmesh.new(); cen = bm.verts.new((0, 0, -.006)); ring = [bm.verts.new((math.cos(t) * q * (1 + .10 * math.cos(7 * t)), math.sin(t) * q * (1 + .10 * math.cos(7 * t)), .008 * math.sin(3.5 * t))) for t in [2 * math.pi * j / 28 + .15 for j in range(27)]]
            for j in range(26): bm.faces.new((cen, ring[j], ring[j + 1]))
            obj('leaf', from_bm('leaf', bm), MATS['leafm'], p, (r.uniform(-.9, .9), r.uniform(-.9, .9), r.uniform(0, 6)), years, smooth=True)
        if i % 4 == 0:
            for k in range(16): d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(.4, .8))).normalized() * .024; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=.009); bmesh.ops.scale(bm, vec=(1, 1, .4), verts=bm.verts); obj('petals', from_bm('petals', bm), fl, tip + Vector((0, 0, .03)) + d, (r.uniform(-1, 1), r.uniform(-1, 1), 0), years, smooth=True)

def jug(c, m, k=1.0, rot=0, years=None):
    lathe('jug', [(0, 0), (.045, 0), (.052, .008), (.066, .05), (.064, .085), (.046, .13), (.047, .155), (.054, .168), (.050, .168), (.043, .152), (.040, .13), (.056, .08), (.045, .012), (0, .008)], m, c, scale=(k, k, k), years=years); a = (math.cos(rot), math.sin(rot)); tube('jugh', [(c[0] + a[0] * r * k, c[1] + a[1] * r * k, c[2] + z * k) for r, z in ((.046, .148), (.082, .150), (.094, .110), (.066, .062))], .0062 * k, m, years)
def tin(c, w, d, h, col, rot=0, years=None, lid=True):
    m = sf.MATS.get(f'tin{col}')
    if not m: g = sf.G(f'tin{col}'); band = g.ramp(g.m('SINE', g.m('MULTIPLY', g.xyz(g.obj())[2], 210)), .86, .95); chip = g.ramp(g.noise(24, 7, rough=.66), .62, .66); cc = g.mix(g.m('MULTIPLY', band, .8), col, (.45, .32, .11)); cc = g.mix(g.m('MULTIPLY', g.ramp(g.noise(16, 3, g.map(g.obj(), (1, 1, .6))), .52, .58), .35), cc, tuple(min(1, x * 2.6 + .04) for x in col)); cc = g.mix(chip, cc, (.13, .085, .05)); m = g.done(cc, g.m('ADD', .28, g.m('MULTIPLY', chip, .4)), None, .1)
    box('tinb', (c[0], c[1], c[2] + h / 2), (w, d, h), m, .005, (0, 0, rot), years)
    if lid: box('tinl', (c[0], c[1], c[2] + h + .006), (w * 1.02, d * 1.02, .016), m, .004, (0, 0, rot), years)

def build():
    import room as R
    A, OLD, NEW = (0, 9999), (0, R.PAPERED), (R.PAPERED + .2, 9999); wool = lambda n, c, t=.4: MATS.get(n) or sf.cloth(n, c, 'poly_wool_herringbone', t, .5, 0, .16, rough=1., sheen=.35)
    # --- walls: the old queen over the mantel until 1929, a sampler and prints by the window, an almanac under the meter
    picture('pic_queen', (1.98, 3.592, 1.905), .37, .46, years=(0, 1929), border=.034, mount=.03); picture('pic_sampler', (.014, 1.96, 1.52), .34, .44, (1, 0), OLD, border=.022); picture('pic_etching', (.014, 1.44, 1.60), .36, .46, (1, 0), border=.026, mount=.03)
    picture('pic_flock', (4.585, 2.95, 1.66), .50, .40, (-1, 0), border=.036)
    for f, y in (('cal_1900', (0, 1931)), ('cal_1935', (1931, 9999))): picture(f, (2.93, 3.985, 1.40), .165, .235, years=y, border=.004, tilt=.0, string=False)
    # --- the mirror that comes with the new paper
    mr = mat('mirror', (.72, .74, .74), .02, 1); bm = bmesh.new(); w, h, c = .33, .215, .085; P = [(-w + c, -h), (w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c), (-w, -h + c)]; a = [bm.verts.new((x, 0, z)) for x, z in P]; b = [bm.verts.new((x * .93, -.005, z * .89)) for x, z in P]; bm.faces.new(b); [bm.faces.new((a[i], a[(i + 1) % 8], b[(i + 1) % 8], b[i])) for i in range(8)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); obj('mirror', from_bm('mirror', bm), mr, (1.98, 3.585, 1.86), (-.07, 0, 0), NEW)
    for s in (-1, 1): tube('mchain', [(1.98 + s * .22, 3.585, 2.05), (1.98, 3.605, 2.27)], .0022, R.STEEL, NEW, smooth=False)
    # --- coats on the pegs by the scullery door
    box('pegrail', (4.36, 3.975, 1.74), (.44, .024, .085), R.TRIM, .006)
    for x in (4.24, 4.35, 4.46): tube('peg', [(x, 3.96, 1.755), (x, 3.90, 1.75), (x, 3.885, 1.79)], .007, R.BRASS); cyl('peg2', (x, 3.96, 1.72), (x, 3.915, 1.70), .006, R.BRASS)
    coat(4.24, 3.955, 1.72, wool('shawl', (.115, .085, .070)), .92, .34, 1, OLD); coat(4.46, 3.955, 1.72, wool('coatd', (.040, .040, .046)), 1.0, .32, 4, A); coat(4.24, 3.955, 1.72, wool('coatg', (.085, .095, .065)), .96, .34, 7, NEW)
    # --- mantelshelf: a pair of everything
    z = 1.418
    for s in (-1, 1): prop('brass_vase_03' if os.path.exists(PROPS + '/brass_vase_03') else 'brass_vase_01', (1.98 + s * .30, 3.545, z), 0, .17, OLD)
    tin((1.24, 3.535, z), .10, .075, .135, (.17, .030, .022)); tin((2.70, 3.535, z), .10, .08, .12, (.028, .060, .040), .06); tin((1.36, 3.55, z), .075, .06, .09, (.21, .14, .045), -.08); jug((2.585, 3.52, z), R.WHITEWARE, .72, .5); prop('ceramic_vase_01', (2.34, 3.54, z), .4, .16, NEW); prop('ceramic_vase_01', (1.62, 3.54, z), 1.4, .16, NEW)
    box('matches', (2.42, 3.475, z + .010), (.055, .036, .019), MATS.get('tin1') or mat('tin1', (.24, .035, .025), .35, .3), .002, (0, 0, .5)); lathe('spill', [(0, 0), (.024, 0), (.022, .055), (.030, .105), (.027, .105), (.019, .055), (0, .01)], R.BLUEWARE, (1.455, 3.49, z), years=A)
    r = random.Random(3)
    for k in range(9): a = r.uniform(0, 6.28); cyl('spl', (1.455, 3.49, z + .02), (1.455 + math.cos(a) * .028, 3.49 + math.sin(a) * .028, z + .17 + r.uniform(0, .03)), .0018, R.SYCAMORE)
    # --- hung on the brass rail and on nails round the range
    for i, (x, c_) in enumerate(((2.30, (.075, .070, .068)), (2.38, (.080, .072, .066)))): cloth('stocking', .085, .46, wool('stock' + str(i), c_, .15), (x, 3.468, 1.262), folds=.8, depth=.008, seed=i + 2, taper=-.15, years=OLD)
    cloth('ovencloth', .20, .24, sf.cloth('ovenc', (.36, .28, .19), 'hessian_230' if os.path.isdir(sf.T2 + '/hessian_230') else 'rough_linen', .2, stain=.6), (2.56, 3.468, 1.262), folds=1.2, depth=.012, seed=9)
    tube('fork', [(1.275, 3.555, 1.16), (1.275, 3.552, .74)], .0038, R.STEEL, smooth=False); [tube('tine', [(1.275 + d, 3.552, .74), (1.275 + d * 1.0, 3.55, .66)], .002, R.STEEL, smooth=False) for d in (-.014, 0, .014)]; tube('forkc', [(1.261, 3.552, .74), (1.289, 3.552, .74)], .0025, R.STEEL, smooth=False)
    prop('wooden_cutting_board', (2.70, 3.555, .84), 0, .30, tilt=(math.radians(90), 0)) if False else None
    # --- hearth
    for k, (x, y, a) in enumerate(((1.06, 3.30, 1.9), (1.17, 3.36, 1.75))): clog((x, y, .002), a, OLD)
    prop('wooden_stool_01', (.98, 2.98, 0), .4, .36, tint=(.55, .42, .32))
    tube('shovel', [(1.31, 3.31, .05), (1.27, 3.50, .58)], .0065, R.STEEL, smooth=False); box('shblade', (1.315, 3.295, .055), (.09, .012, .11), R.IRON, .004, (.35, 0, .2)); lathe('shknob', [(0, -.016), (.013, -.008), (.013, .008), (0, .016)], R.BRASS, (1.268, 3.505, .60), seg=16)
    # --- window sill, under the sink, by the sink
    geranium((-.06, 3.18, .982), A); jug((-.05, 2.44, .982), R.STONEWARE, .85, 2.2, A); box('soap', (.055, 2.62, .997), (.07, .045, .026), mat('soapm', (.50, .36, .15), .45, **{'Subsurface Weight': .4}), .008, (0, 0, .3)); box('soapd', (.05, 2.62, .985), (.10, .07, .006), R.WHITEWARE, .003)
    gk = sf.G('sinkcurtain'); X, Y, Z = gk.xyz(); f = lambda q, p: gk.ramp(gk.m('SINE', gk.m('MULTIPLY', q, p)), -.12, .12); ck = gk.mix(.5, gk.mix(f(Y, 260), (.46, .42, .34), (.12, .15, .22)), gk.mix(f(Z, 260), (.46, .42, .34), (.12, .15, .22))); ck = gk.mix(gk.ramp(Z, .25, .02, 0, .6), ck, (.07, .055, .04)); gk.done(ck, .95, gk.bump(gk.noise(300, 2), .2, .001)); gk.thin(.15); cloth('sinkcurt', .90, .70, MATS['sinkcurtain'], (.535, 2.76, .755), (0, 0, math.radians(90)), folds=9, depth=.020, seed=3, taper=.02, res=.010)
    # --- dresser top and shelves
    jug((.40, 3.74, .873), R.WHITEWARE, 1.0, 0.0); prop('tea_set_01', (.84, 3.74, .873), .5, .30, OLD); prop('wooden_bowl_01', (1.00, 3.70, .873), .2, .20) ; prop('brass_pot_01', (.14, 3.90, 2.012), .3, .17); prop('brass_pan_01', (.52, 3.90, 2.012), 1.3, .30); prop('wicker_basket_02', (.90, 3.90, 2.012), .3, .30)
    sc = mat('shelfpaper', (.50, .45, .34), .95, vary=.15, bscale=40)
    for zz in (1.19, 1.50, 1.80):
        n = 27; V, F = [], []
        for i in range(n * 8 + 1): x = .045 + i / (n * 8) * 1.08; t = (i % 8) / 8; V += [(x, 3.781, zz + .010), (x, 3.779 - .001 * math.sin(i), zz - .012 - .017 * math.sin(math.pi * t))]
        F = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n * 8)]; me = bpy.data.meshes.new('edging'); me.from_pydata(V, [], F); obj('edging', me, sc, years=OLD)
    onions((1.115, 3.40, 2.30), A); prop('wooden_broom', (3.20, 3.90, 0), 0, 1.35, tilt=(math.radians(-6), 0))
    # --- on the table when nobody is using it
