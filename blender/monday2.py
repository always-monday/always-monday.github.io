"""Three more Mondays in the same room: 1970, 2026, and 2036, which is imagined."""
from monday import *
import monday as M, later as Q, room, kit, surfaces as sf, pose, decor
from kit import *
V = Vector
def bind(): globals().update({k: v for k, v in vars(room).items() if k.isupper() and isinstance(v, bpy.types.Material)})      # the house's own materials, once it is built
ARMS.update({
    'c01': {'L': {'elbow': (.8, -.25, .6), 'limit': 45, 'on': .761}, 'R': {'elbow': (-.8, -.1, .9), 'way': 1}},
    'c02': {'L': {'elbow': (1., -.55, .10), 'limit': 60}, 'R': {'elbow': (-.8, -.25, .6), 'way': 1}},
    'c03': {'L': {'elbow': (.8, -.25, .6), 'limit': 45}, 'R': {'elbow': (-.6, -.2, .9), 'way': 1}},
    'c04': {'R': {'elbow': (-.6, .1, .9)}, 'L': {'elbow': (.7, -.3, .6), 'way': 1}},
    'c06': {'R': {'elbow': (-.6, -.5, .7), 'way': 1}},
    'c07': {'L': {'elbow': (.7, -.2, .6)}, 'R': {'elbow': (-.7, -.2, .6), 'limit': 45}},
    'c08': {'L': {'elbow': (.8, .1, .3), 'way': 1}, 'R': {'elbow': (-.8, -.6, .6), 'limit': 45, 'on': .892}},
    'c09': {'L': {'elbow': (.6, -.1, .5), 'way': 1}, 'R': {'elbow': (-.6, -.1, .5), 'way': 1}},
    'd01': {'L': {'elbow': (.6, -.2, .5), 'limit': 50}, 'R': {'elbow': (-.6, -.2, .5), 'limit': 50}},
    'd03': {'L': {'elbow': (.5, -.1, .55), 'limit': 45}, 'R': {'elbow': (-.5, -.1, .55), 'limit': 45}},
    'f01': {'L': {'elbow': (.6, -.2, .4), 'way': 1}, 'R': {'elbow': (-.7, -.2, .5), 'limit': 50}},
    'f02': {'L': {'elbow': (.8, -.1, .5), 'limit': 60}, 'R': {'elbow': (-.8, -.1, .5), 'limit': 60}},
    'd06': {'L': {'elbow': (.8, -.25, .6)}, 'R': {'elbow': (-.8, -.25, .7), 'way': 1}},
    'd07': dict(ARMS['a12']),
    'd08': {'L': {'elbow': (.6, -.2, .4), 'way': 1}, 'R': {'elbow': (-.6, -.2, .4), 'way': 1}},
    'e02': {'L': {'elbow': (.6, -.1, .5), 'way': 1}, 'R': {'elbow': (-.6, -.1, .5), 'way': 1}},
    'e05': {'L': {'elbow': (.7, -.2, .6), 'limit': 50}, 'R': {'elbow': (-.7, -.2, .8), 'way': 1}}})
ease = lambda p: p * p * (3 - 2 * p)
HV = ('hv_b', 'hv_t', 'hv_g', 'hv_bag', 'hv_n', 'hv_l', 'hv_w', 'hv_e', 'hv_y', 'hv_sw', 'hv_z', 'hv_c', 'hv_k')
def tw(): return MATS.get('tw70') or sf.garment('tw70', (.56, .36, .13), .08, thru=.05, crumple=.3, weave=.8)
def grp(g, name, fn):
    """Anything that glows for one scene only."""
    return fn()
def wetshirt(): return MATS.get('wetshirt') or sf.garment('wetshirt', (.36, .43, .50), .07, thru=.10, sheen=.02, rough=.48)
def spoon(b, h, m=None): cyl('spoon', b, h, .0068, m or SYCAMORE)
def chrome_spoon(a, d): cyl('cs', a, V(a) + V(d) * .15, .0028, STEEL)
def bowl_(c, r=.075, m=None, fill=None):
    lathe('bwl', [(0, .003), (r * .45, .003), (r * .5, 0), (r * .55, .006), (r * .9, .030), (r, .052), (r - .004, .052), (r * .86, .032), (r * .5, .012), (0, .010)], m or WHITEWARE, c, seg=44)
    if fill: lathe('bwf', [(0, .036), (r * .5, .037), (r * .88, .034)], fill, c, seg=36)
def milk(c): lathe('mlk', [(0, 0), (.036, 0), (.038, .006), (.038, .105), (.030, .145), (.018, .175), (.0175, .205), (.020, .207), (.020, .214), (0, .214)], mat('milkgl', (.66, .65, .60), .12, **{'Coat Weight': .6}), c, seg=32); lathe('mlc', [(.021, 0), (.021, .010), (0, .012)], mat('foilr', (.42, .05, .04), .3, .8), V(c) + V((0, 0, .206)), seg=28)
def toastface():
    if 'toastf' in MATS: return MATS['toastf']
    g = sf.G('toastf'); P = g.geo(); n = g.noise(26, 6, P, .62); f = g.noise(150, 4, P, .7); c = g.mix(g.ramp(n, .36, .62), (.56, .33, .12), (.24, .105, .030)); c = g.mix(g.ramp(f, .60, .72, 0, .55), c, (.62, .43, .20)); return g.done(c, .88, g.bump(f, .9, .0016, g.bump(n, .4, .002)))
def toastslice(c, rot, seed):
    """One slice stood on edge: flat foot, domed top, a dark crust round a browned face."""
    rn = random.Random(seed); w, h, th = .092, .094, .0125; out = []
    for k in range(48):
        a = 2 * math.pi * k / 48; ca, sa = math.cos(a), math.sin(a); e = 5.; x = math.copysign(abs(ca) ** (2 / e), ca) * w / 2; z = math.copysign(abs(sa) ** (2 / e), sa) * h / 2; x *= 1 + (.05 * math.sin(max(0, z / h * 2) * math.pi) if z > 0 else 0); z += .008 * math.cos(x / w * math.pi) if z > 0 else 0; q = 1 + .018 * noise.noise(Vector((ca * 2, sa * 2, seed))); out.append((x * q, z * q))
    bm = bmesh.new(); R_ = [[bm.verts.new((s_ * (th / 2 - i_) + .0012 * noise.noise(Vector((x * 30, z * 30, seed))), x * k_, z * k_)) for x, z in out] for s_, i_, k_ in ((-1, 0, .955), (-1, .0022, 1.), (1, .0022, 1.), (1, 0, .955))]
    F = [bm.faces.new((A[i], A[(i + 1) % 48], B[(i + 1) % 48], B[i])) for A, B in zip(R_, R_[1:]) for i in range(48)]; f1, f2 = bm.faces.new(R_[0][::-1]), bm.faces.new(R_[3]); [setattr(f, 'material_index', 1) for f in F]; o = obj('tst', from_bm('tst', bm), toastface(), c, rot, smooth=False, bevel=0); o.data.materials.append(M.crust()); return o
def toast(T, x, y): [toastslice(T(x + .023 * k, y, .76 + .060), (rn_, .05, .10), k) for k, rn_ in zip(range(4), (.03, -.05, .02, .06))]; box('rack', T(x + .033, y, .766), (.12, .05, .008), Q.CHROME, .003, (0, 0, .10)); [tube('rk', [T(x - .011 + .023 * k, y - .045, .768), T(x - .011 + .023 * k, y - .045, .845), T(x - .011 + .023 * k, y + .045, .845), T(x - .011 + .023 * k, y + .045, .768)], .0016, Q.CHROME, smooth=False) for k in range(5)]
def flakes(c, r, n, seed=0):
    """Corn flakes, each curled its own way, afloat in milk."""
    rn = random.Random(seed); m = mat('flk', (.58, .29, .055), .62, bump=.6, bscale=260, vary=.45); lathe('bwm', [(0, .0345), (r * .84, .0345)], mat('milkl', (.70, .68, .62), .22), c, seg=36); bm = bmesh.new()
    for k in range(n):
        a, q = rn.uniform(0, 6.283), r * .78 * math.sqrt(rn.random()); s = rn.uniform(.0060, .0105); R_ = Euler((rn.gauss(0, .38), rn.gauss(0, .38), rn.uniform(0, 6.28))).to_matrix(); p = V((math.cos(a) * q, math.sin(a) * q, .0375 + rn.uniform(0, .012) * (1 - (q / r) ** 2))); cv = rn.uniform(12, 34); G_ = [[None] * 5 for _ in range(5)]
        for i in range(5):
            for j in range(5): x, y = (i / 2 - 1) * s * (1 - .16 * (j - 2) ** 2 / 4) * rn.uniform(.86, 1.12), (j / 2 - 1) * s * .74 * (1 - .20 * (i - 2) ** 2 / 4) * rn.uniform(.86, 1.12); G_[i][j] = bm.verts.new(p + R_ @ V((x, y, cv * x * x + .0012 * noise.noise(V((x * 300, y * 300, k))))))
        [bm.faces.new((G_[i][j], G_[i + 1][j], G_[i + 1][j + 1], G_[i][j + 1])) for i in range(4) for j in range(4)]
    o = obj('flk', from_bm('flk', bm), m, c, smooth=True); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .0007; return o
def openpot(c, rot, tea=.080):
    """The brown pot while it is being filled: no lid, a rim to pour over, tea in the dark of it."""
    m = mat('rockingham', (.055, .022, .010), .10, bump=.15, bscale=30, vary=.3, **{'Coat Weight': .7}); c = V(c); d = V((math.cos(rot), math.sin(rot), 0)); z = V((0, 0, 1)); prof = [(0, .002), (.044, .002), (.047, .006)] + [(.047 + .040 * math.sin(math.pi * k / 16) ** .8 - .012 * (k / 16) ** 3, .006 + .100 * k / 16) for k in range(1, 17)] + [(.0365, .1085), (.0345, .1125), (.0318, .1120), (.0305, .1070), (.0330, .1020)] + [(.042 + .035 * math.sin(math.pi * k / 10) ** .8, .100 - .086 * k / 10) for k in range(1, 10)] + [(0, .012)]
    lathe('tpot', prof, m, tuple(c), seg=56); sp = [c + d * r_ + z * h for r_, h in ((.066, .034), (.092, .046), (.108, .070), (.122, .098), (.134, .106))]; [cyl('spout', sp[k], sp[k + 1], (.0190, .0150, .0105, .0085)[k], m, r2=(.0150, .0105, .0085, .0085)[k], seg=20) for k in range(4)]; tube('tph', [tuple(c - d * r_ + z * h) for r_, h in ((.070, .090), (.100, .100), (.120, .078), (.112, .046), (.074, .032))], .0065, m); lathe('tpt', [(0, tea), (.066, tea)], mat('teaw', (.05, .018, .006), .06), tuple(c), seg=36)
def potlid(c, tilt=(0, 0, 0)): lathe('tpl', [(0, .002), (.026, .002), (.027, .000), (.030, .000), (.030, .008), (.036, .010), (.030, .018), (.014, .024), (.007, .027), (.007, .031), (.011, .035), (.010, .042), (0, .045)], mat('rockingham', (.055, .022, .010), .10, bump=.15, bscale=30, vary=.3, **{'Coat Weight': .7}), c, tilt, seg=44)
def moved(M_, fn, *a, **k): return Q.placed(M_, None, fn, *a, **k)
def steamlight(): pass

# ---------------------------------------------------------------- Monday, 1970
@clip('c01', 1970, 'day bulb', 14, 9, note='the kettle has its own plug')
def _(s):
    s.hide('k_b', 'k_l', 'k_s', 'k_h', 'k_c', 'k_p'); s.chair((2.13, 1.78), 92); T = s.world['table']; pot = V(T(.13, .13, .76)); openpot(tuple(pot), 2.6); potlid(T(.232, -.205, .760)); [(bowl_(T(x, y, .76)), flakes(T(x, y, .76), .075, 95, k)) for k, (x, y) in enumerate(((-.36, -.14), (.36, -.12)))]; [box('csp', T(x, y, .7625), (.13, .012, .0014), STEEL, .0006, (0, 0, a)) or lathe('csb', [(0, 0), (.008, .0006), (.013, .003), (.0125, .0036), (.007, .0014), (0, .001)], STEEL, T(x + .068 * math.cos(a), y + .068 * math.sin(a), .7615), seg=24) for x, y, a in ((-.24, -.17, 1.3), (.49, -.14, 1.5))]; milk(T(-.12, -.05, .76)); Q.carton(*T(-.42, .16, .76), .19, .06, .28, 'pack_cereal', (.55, .30, .03), 'pack_cereal_side', rot=.34); mug(T(-.14, -.21, .76), WHITEWARE, rot=4.0); mug(T(.10, -.17, .76), WHITEWARE, rot=5.2); toast(T, .40, .13)
    def act(p):
        t = turn_(p); th = math.radians(41 + 2.5 * t); R_ = Matrix.Rotation(-.30, 3, 'Z') @ Matrix.Rotation(th, 3, 'Y'); tip = pot + V((-.018, .004, .205 + .006 * t)); c = tip - R_ @ V((.125, 0, .105)); g = c + R_ @ V((.0, 0, .195)); ax = R_ @ V((1, 0, 0))
        def props(): moved(Matrix.Translation(c) @ R_.to_4x4(), Q.ekettle, (0, 0, 0), 0, 0); stream(tuple(tip + V((.004, 0, -.004))), tuple(pot + V((-.004, .002, .082))), .0046)
        return at_table(bend=17 + 1.5 * t, twist=6, L=((1.62, 1.92, .79), (.15, -.95, -.15)), palmL=(0, 0, -1), R=(g, (.25, -.90, -.25), ax, .0090, True), gripL=16, gripR=70, head=(20, 5), props=props)
    return act

def gasring(x, y):
    m = emit('gasblue', (.10, .28, 1.0), 9, 'fire')
    for k in range(20): a = 2 * math.pi * k / 20; o = lathe('gfl', [(0, 0), (.0042, .003), (.0030, .012), (0, .022)], m, (x + math.cos(a) * .039, y + math.sin(a) * .039, .9085), rot=(math.sin(a) * -.55, math.cos(a) * .55, 0), seg=8); o.visible_shadow = False
@clip('c02', 1970, 'day bulb fire', 14, 10, note='a flame at the turn of a tap')
def _(s):
    s.chair((2.13, 1.78), 92); c = V((2.115, 3.54, .9325)); a = -2.25; Q.pan(c, .098, .088, mat('orangepan', (.50, .13, .03), .2, **{'Coat Weight': .5}), a=a, inside=mat('porr', (.56, .47, .33), .5, bump=1.2, bscale=60)); gasring(2.115, 3.54); Q.pan((1.845, 3.79, .9325), .085, .11, STEEL, lid=True, a=2.6); T = s.world['table']; [bowl_(T(x, y, .76)) for x, y in ((-.36, -.14), (.36, -.12))]; milk(T(-.10, .0, .76)); d = V((math.cos(a), math.sin(a), 0))
    def act(p):
        w = 2 * math.pi * p; b = c + V((.045 * math.cos(w), .040 * math.sin(w), .025)); h = V((2.075 + .030 * math.cos(w), 3.330 + .026 * math.sin(w), 1.180))
        return dict(at=(1.850, 2.800), face=-6, L=((1.668, 2.835, 1.010), (.42, .80, -.42)), palmL=(1, -.25, 0), R=(h, (-.30, .85, -.05), h - b, .0068), hips=(0, 0, 0), tilt=6, bend=13 + 1.8 * math.sin(w), twist=2.5 * math.cos(w), head=(12 + 2 * math.sin(w), 6), footL=(.10, .05), footR=(-.10, -.04), gripL=20, gripR=70, props=lambda: spoon(b, h))
    return act

MC = V((2.03, 2.72, 0))                                                                  # where the twin tub is wheeled to on a Monday
def tongs(g, tip, open_=.0):
    g, tip = V(g), V(tip); d = (tip - g).normalized(); s = d.cross(V((1, 0, 0))).normalized(); wd = mat('beechw', (.62, .46, .28), .7, bump=.3, bscale=80, vary=.15)
    for k in (-1, 1): a = g - d * .16 + s * k * .004; b = g + d * .05 + s * k * .013; c = tip + s * k * (.006 + open_); tube('tng', [a, b, b.lerp(c, .5) + s * k * .008, c], .0082, wd)
@clip('c03', 1970, 'day bulb', 16, 8, loop=False, note='from the wash into the spin')
def _(s):
    s.hide('t_body', 't_trim', 't_cast', 't_top', 't_l1', 't_l2', 't_panel', 't_kn', 't_name'); s.chair((2.13, 1.78), 92); W_ = Q.at(MC.x, MC.y, 0, 90); moved(W_, Q.twintub, False); moved(W_, lambda: (box('t_w', (-.135, 0, .690), (.40, .34, .006), suds(), .002), heap((-.17, .02, .690), .13, .035, wetlinen(), 5, .9, 60)))
    tube('t_hose', [(1.80, 2.90, .34), (1.70, 2.92, .10), (1.52, 2.90, .022), (1.15, 2.86, .020), (.80, 2.82, .022), (.625, 2.80, .20), (.615, 2.79, .80), (.585, 2.78, .945), (.44, 2.77, .975), (.36, 2.77, .93)], .011, mat('hose', (.30, .31, .32), .5)); basket((3.18, 2.42), LINEN, .4, seed=2); folded((1.0, 1.55, .762), 3, .28, .22, [LINEN, tw()], .3, seed=4)
    P = [V((2.075, 2.600, 1.19)), V((2.105, 2.610, 1.455)), V((2.105, 2.86, 1.475)), V((2.075, 2.950, 1.315))]
    def act(p):
        u = ease(p) * 3; i = min(2, int(u)); f = u - i; a, b, c_, d_ = P[max(0, i - 1)], P[i], P[i + 1], P[min(3, i + 2)]; g = .5 * ((2 * b) + (c_ - a) * f + (2 * a - 5 * b + 4 * c_ - d_) * f * f + (3 * b - a - 3 * c_ + d_) * f ** 3); sway = .05 * math.sin(math.pi * p) * (1 if p < .6 else .4); tip = g + V((-.045, -sway * .6, -.295))
        def props():
            tongs(g, tip); q = tip + V((0, 0, .015)); L_ = .46
            for o in linen('sop', wetshirt(), Matrix.Translation(q) @ Matrix.Rotation(.9, 4, 'Z')):
                for v in o.data.vertices: k = max(0, -v.co.z / .40); w = o.matrix_world.to_3x3().inverted() @ V((.004 * k, -sway * 1.4 * k ** 1.4, 0)); v.co += w
            for k in range(3): z0 = q.z - L_ - .02 * k; p < .85 and cyl('drip', (q.x + .02 * (k - 1), q.y - sway * 1.4 + .015 * (k - 1), z0), (q.x + .02 * (k - 1), q.y - sway * 1.4 + .015 * (k - 1), z0 - .012), .0016, MATS.get('waterjet') or mat('waterjet', (.8, .85, .9), .05, **{'Transmission Weight': .9, 'IOR': 1.33}))
        y = ease(p); return dict(at=(2.53, 2.755), face=90, L=((2.235, 2.455, .835), (-.75, -.35, -.25)), palmL=(0, 0, -1), R=(g, (-.92, .05, -.05), (g - tip), .0145), hips=(-.02 * y, -.01, 0), tilt=5, bend=13 - 7 * math.sin(math.pi * min(1, p * 1.2)), twist=-4 - 12 * y, head=(16, -4 - 10 * y), footL=(.11, .05), footR=(-.12, -.05), gripL=24, gripR=70, props=props)
    return act

@clip('c04', 1970, 'day bulb', 12, 8, loop=False, note='out to work', who='1970o')
def _(s):
    for o in s.before:                                                                  # the orange coat is the one she takes
        if o.name.split('.')[0].startswith('coat') and o.get('y0') == 1963 and (sum(((o.matrix_world @ V(q)) for q in o.bound_box), V()) / 8).x < 4.36: o.hide_render = True
    s.hide(*HV); m = sf.garment('coat67x', (.46, .13, .05), .14, thru=0); bag = mat('hbag', (.055, .028, .018), .32, bump=.4, bscale=120); H = V((3.720, 3.355, .765))
    rb_ = Q.rb; rb_('bag', tuple(H + V((0, .02, -.29))), (.11, .27, .20), bag, .025, 5); tube('bagh', [H + V((0, -.07, -.19)), H + V((0, -.06, -.06)), H + V((0, -.012, 0)), H + V((0, .035, 0)), H + V((0, .09, -.06)), H + V((0, .10, -.19))], .0065, bag); box('bagc', tuple(H + V((.056, .02, -.215))), (.004, .05, .018), BRASS, .002)
    def act(p):
        t = ease(p); k = V((4.235 - .02 * t, 3.868 - .085 * t, 1.752 + .055 * t))
        def props(): decor.coat(4.24 - .02 * t, 3.955 - .085 * t, 1.74 + .055 * t, m, L=.92, seed=5, turn=.10 * t)
        return dict(at=(3.965, 3.455), face=-24, L=(H, (-.05, .15, -1), (0, 1, 0), .0075), R=(k, (.55, .75, .35)), palmR=(.2, .5, -.9), hips=(.01, .03 + .02 * t, .010 + .012 * t), tilt=2, bend=1, side=3 * t, head=(1 - 4 * t, -8), footL=(.09, -.03), footR=(-.09, .07), gripR=58, gripL=70, props=props)
    return act

def hoover(b, h): Q.upright(b, h)
@clip('c06', 1970, 'day bulb', 16, 10, note='the carpet sweeper was never like this')
def _(s):
    s.hide(*HV); s.chair((1.30, 2.30), 176)
    def act(p):
        t = wave(p); h = V((2.86 - .27 * t, 2.46, .985 - .075 * t)); L_ = 1.10; z = h.z - .085; b = V((h.x - math.sqrt(L_ * L_ - z * z), 2.44 + .012 * turn_(p), .085)); d = (h - b).normalized()
        def props():
            hoover(b, h); tube('hvc', [h + d * .07 + V((0, 0, .0)), h + V((.07, -.03, -.10)), h + V((.10, -.10, -.55)), (3.12 - .10 * t, 2.12, .10), (3.20, 2.02, .012), (3.55, 2.10, .008), (3.95, 2.45, .008), (4.40, 2.75, .010), (4.56, 2.92, .02), (4.585, 2.95, .25)], .0040, Q.GREYP)
        return dict(at=(3.10, 2.62), face=93, L=None, R=(h, (-.88, .0, -.30), d, .0130, True), hips=(-.01, .015 + .085 * t, -.018 - .020 * t), tilt=5 + 4 * t, bend=9 + 8 * t, twist=-6 - 6 * t, head=(24 - 3 * t, 3), footL=(.10, .20), footR=(-.10, -.20), gripR=74, props=props)
    return act

@clip('c07', 1970, 'day bulb', 14, 11, note='hot water from a tap')
def _(s):
    s.chair((2.13, 1.78), 92); box('sw_', (.275, 2.82, .862), (.40, .42, .006), suds(), .002); heap((.29, 2.90, .862), .085, .030, suds(), 3, 1., 50); heap((.22, 2.72, .862), .06, .022, suds(), 8, 1., 50)
    s.hide('dcl')
    def act(p):
        w = 2 * math.pi * p; c = V((.335, 2.755, .985)); n = V((.62, .10, .78)).normalized(); e1 = V((0, 1, 0)); e2 = n.cross(e1).normalized(); r = c + n * .030 + e1 * (.045 * math.cos(w)) + e2 * (.045 * math.sin(w)); l = c - e1 * .112 - n * .004
        def props():
            lathe('wpl', [(0, .003), (.062, .003), (.068, .008), (.112, .020), (.112, .023), (.066, .012), (0, .007)], WHITEWARE, c - n * .012, rot=n.to_track_quat('Z', 'Y').to_euler(), seg=48); heap(tuple(r - n * .018), .040, .026, mat('clothy', (.58, .50, .12), .9, bump=.6, bscale=280), 2, 1., 30); stream((.165, 2.76, .925), (.165, 2.76, .864), .0052)
        return dict(at=(.870, 2.815), face=93, L=(l, (-.72, .30, -.10), (n.cross(e1)).normalized(), .0072, True), R=(r + n * .012, (-.80, -.42, -.30)), palmR=-n, hips=(0, .02, -.01), tilt=6, bend=15 + .8 * math.sin(w), twist=2 * math.cos(w), head=(20, 2), footL=(.09, .04), footR=(-.10, -.06), gripL=55, gripR=34, props=props)
    return act

BZ, BC = .880, V((2.47, 2.20, 0))
def board(c, z):
    cv = MATS.get('ibcover') or printed_cover(); bm = bmesh.new(); n = 26; top = []
    for k in range(n + 1): x = -.62 + 1.24 * k / n; u = min(1, max(0, (.62 - abs(x)) / (.30 if x < 0 else .07))); top.append((x, .172 * (1 - (1 - u) ** 2.2) ** .5 * (1 if x > 0 else .98)))
    ring = [(x, y) for x, y in top] + [(x, -y) for x, y in top[::-1]]; a = [bm.verts.new((c.x + x, c.y + y, z)) for x, y in ring]; b = [bm.verts.new((c.x + x * .995, c.y + y * .985, z - .030)) for x, y in ring]; bm.faces.new(a); bm.faces.new(b[::-1]); [bm.faces.new((a[i], b[i], b[(i + 1) % len(a)], a[(i + 1) % len(a)])) for i in range(len(a))]; bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); obj('ibt', from_bm('ibt', bm), cv, smooth=False, bevel=.006)
    for s in (-1, 1): tube('ibl', [(c.x + s * .34, c.y - .02 * s, z - .035), (c.x - s * .36, c.y - .02 * s, .012)], .0105, Q.WPLAS); cyl('ibf', (c.x - s * .36, c.y - .19, .012), (c.x - s * .36, c.y + .19, .012), .0105, Q.WPLAS)
    tube('irest', [(c.x + .50, c.y - .10, z - .01), (c.x + .74, c.y - .10, z - .005), (c.x + .74, c.y + .10, z - .005), (c.x + .50, c.y + .10, z - .01)], .0045, Q.CHROME, smooth=False)
def nylon(k, col, line):
    return MATS.get('nyl' + str(k)) or sf.garment('nyl' + str(k), col, .04, thru=.20, rough=.58, crumple=.18, **({'stripe': (line, .0115, .22)} if line else {}))
def printed_cover():
    g = sf.G('ibcover'); X, Y, Z = g.xyz(); k = g.m('MULTIPLY', g.m('LESS_THAN', g.m('FRACT', g.m('DIVIDE', X, .052)), .46), 1.); c = g.mix(k, (.56, .53, .45), (.16, .30, .33)); return g.done(c, .92, g.bump(g.noise(600, 2), .3, .0006), Sheen_Weight=.2)
@clip('c08', 1970, 'bulb gas', 18, 12, note='nylon needs less of it')
def _(s):
    s.chair((3.34, 2.66), 60); board(BC, BZ); fwd, left = face_vec(180); z = BZ + .004; T = s.world['table']; sh = nylon(0, (.47, .55, .62), (.20, .32, .46)); wb = mat('btn', (.70, .69, .64), .25); B_ = Matrix.Translation((BC.x - .04, BC.y, BZ + .001))
    linen('nyl_board', sh, B_); pl = lambda x, y, z_=0.: B_ @ V((x, y, z_)); ribbon([pl(-.33 + .66 * k / 8, .002, .0078) for k in range(9)], .034, (0, 1, 0), sh, name='plk', amp=.0004, seed=3); [lathe('btn', [(0, .0016), (.0035, .0014), (.0052, .0020), (.0056, 0)], wb, pl(-.27 + .088 * k, .002, .0088), seg=20) for k in range(7)]
    for q in (-1, 1): ribbon([pl(.372, q * .002, .013), pl(.366, q * .030, .012), pl(.350, q * .060, .010), pl(.318, q * .090, .0085)], .046, (1, .0, .0), sh, name='clr', amp=.0006, seed=5 + q, thick=.0026)
    [ribbon([pl(x, y0, .0062), pl(x + .045, y0, .0070), pl(x + .100, y0, .0062)], .092, (0, 1, 0), sh, name='pkt', amp=.0003, seed=8, thick=.0014) for x, y0 in ((.085, -.092),)]; basket((1.95, 2.62), LINEN, .4, seed=2); folded(T(.02, .02, .762), 4, .27, .21, [nylon(1, (.58, .55, .47), None), nylon(2, (.46, .30, .30), None), nylon(0, (.47, .55, .62), (.20, .32, .46))], .12, seed=4)
    for k, (x, n_, turn, m) in enumerate(((3.325, 'nyl_hang_a', .95, nylon(1, (.58, .55, .47), None)), (3.455, 'nyl_hang_b', .82, nylon(2, (.46, .30, .30), None)), (3.60, 'nyl_hang_a', 1.02, nylon(3, (.24, .34, .46), (.55, .55, .52))))):
        H_ = Matrix.Translation((x, 3.905, 1.915)) @ Matrix.Rotation(turn, 4, 'Z'); linen(n_, m, H_); tube('hng', [H_ @ V(q) for q in ((-.185, 0, -.072), (-.10, 0, -.030), (-.012, 0, .008), (0, 0, .020), (0, 0, .050), (.014, 0, .066), (.028, 0, .080), (.018, 0, .100), (-.002, 0, .098), (-.010, 0, .086))], .0018, Q.CHROME); tube('hng', [H_ @ V(q) for q in ((0, 0, .020), (.012, 0, .008), (.10, 0, -.030), (.185, 0, -.072))], .0018, Q.CHROME)
    cyl('hrail', (3.22, 3.905, 2.010), (3.78, 3.905, 2.010), .0045, Q.CHROME); [cyl('hrail', (x, 3.905, 2.010), (x, 3.985, 2.010), .0045, Q.CHROME) for x in (3.24, 3.76)]
    def act(p):
        t = turn_(p); q = turn_(p, 1, -.09); c = V((2.47 + .155 * t, 2.205 + .032 * t, z + .004)); rot = 2.8 - .17 * t; R_ = Matrix.Rotation(rot, 3, 'Z'); grip = c + R_ @ V((.01, 0, .098))
        def props(): tail, _g = electric_iron(tuple(c), rot); tube('ilead', [tail, tail + V((.05, .03, .05)), (2.86 + .06 * t, 2.32 + .01 * q, .98), (3.02, 2.42, .70 + .03 * q), (3.06, 2.52, .28), (3.10, 2.74, .012), (3.14, 3.30, .008), (3.14, 3.88, .010), (3.14, 3.975, .24)], .0036, Q.GREYP)
        return dict(at=(2.44 + .03 * t, 2.60), face=180, R=((2.20, 2.255, BZ + .02), fwd * .85 + left * .15 - V((0, 0, .30))), palmR=(0, 0, -1), L=(grip, fwd * .85 - left * .1 - V((0, 0, .15)), R_ @ V((1, 0, 0)), .0120, True), hips=(.012 * t, -.02, -.005), tilt=7, bend=18 - 2 * t, twist=7 * t, head=(19, -4 * t), footL=(.10, .04), footR=(-.10, -.03), gripR=10, gripL=84, props=props)
    return act

@clip('c09', 1970, 'bulb gas', 14, 7, note='the news at nine')
def _(s):
    c = (2.60, 2.66); f = -16; s.chair(c, f, seat=True); fwd, left = face_vec(f); q = V((*c, 0)); tvm = MATS['tvpic']; tvn = next(n for n in tvm.node_tree.nodes if n.type == 'TEX_IMAGE'); pics = [bpy.data.images.load(f'{Q.PAT}/tv70_{k:02d}.jpg', check_existing=True) for k in range(14)]; scr = next(o for o in s.before if o.name.startswith('v_scr') and o.get('y0') == 1967); scr.hide_render = True; light('tvglow', 'AREA', (2.97, 3.46, .84), 5.5, (.74, .86, 1), 'gas', .30, rot=(math.radians(-90), 0, 0), size_y=.24); T = s.world['table']; folded(T(.30, .04, .762), 5, .28, .22, [LINEN, tw(), LINEN], .15, seed=6); mug(T(-.20, -.10, .76), WHITEWARE, rot=1.0)
    def screen_(p): tvn.image = pics[round(p * 14) % 14]; o = scr.copy(); o.data = scr.data.copy(); bpy.context.scene.collection.objects.link(o); o.hide_render = False; o.name = 'tvs'
    def act(p):
        t = turn_(p); m = q + fwd * .32 + left * .015 + V((0, 0, .775 + .004 * t))
        return seated(c, f, L=(m + left * .046 + V((0, 0, .045)), fwd * .8 - left * .55, V((0, 0, 1)), .030), R=(m - left * .046 + V((0, 0, .045)), fwd * .8 + left * .55, V((0, 0, 1)), .030), bend=7 + .8 * t, head=(7, -7 + 2 * turn_(p, 1, .2)), gripL=50, gripR=50, props=lambda: (screen_(p), mug(tuple(m), mat('brownmug', (.16, .075, .03), .2, vary=.3, bscale=30, **{'Coat Weight': .5}), rot=math.radians(f) + 1.57)))
    return act

# ---------------------------------------------------------------- Monday, 2026
def knit26(): return MATS.get('knit26') or sf.garment('knit26', (.56, .53, .46), .06, thru=.05, crumple=.45, weave=.6, stripe=((.075, .115, .20), .030, .34))
HORSE = Q.at(3.70, 3.10, 0, -7)
def knitpile(x): return MATS.get('lnd' + str(x)) or sf.garment('lnd' + str(x), ((.12, .22, .34), (.55, .52, .46), (.44, .16, .10), (.20, .30, .22), (.60, .47, .16))[x], .08, thru=0, crumple=.5)
@clip('d01', 2026, 'day bulb gas', 12, 9, note='forty seconds, then it is on its own')
def _(s):
    x0, y0 = 3.72, 4.74
    for o in s.before:
        if o.name.split('.')[0] in ('w_ring', 'w_glass') and abs((sum(((o.matrix_world @ V(q)) for q in o.bound_box), V()) / 8).x - x0) < .2: o.hide_render = True
    n = (V((-.90, -.42, 0))).normalized(); h = V((x0 - .205, y0 - .025, .40)); dc = h + V((-.42, -.90, 0)).normalized() * .205; e = V((-.90, .42, 0)).normalized().to_track_quat('Z', 'Y').to_euler(); lathe('wd_r', [(.165, -.012), (.165, .014), (.185, .022), (.205, .014), (.207, -.012)], Q.CHROME, dc, rot=e, seg=56, cap=False); lathe('wd_g', [(0, .050), (.09, .044), (.140, .030), (.166, .010)], Q.CLEAR, dc, rot=e, seg=56); lathe('wd_gs', [(.176, .004), (.176, -.006), (.190, -.008), (.196, .004)], Q.RUBBER, (x0, y0 - .012, .40), rot=(math.radians(90), 0, 0), seg=56, cap=False); m = sf.garment('bsk26', (.40, .28, .15), .1, thru=0, weave=1.); s.chair((2.13, 1.78), 92); MATS['washheap'] = knitpile(1); basket((3.50, 4.30), LINEN, .3, .42, seed=6)
    def act(p):
        t = wave(p); y = 4.62 + .075 * t; a, b = V((x0 + .070, y, .435)), V((x0 - .060, y - .01, .405))
        def props(): heap((x0 + .005, y + .065, .345), .118, .15, knitpile(3), 4, .95, 60); ribbon([(x0 + .02, y + .12, .42), (x0 + .02, y + .03, .455), (x0 + .015, y - .035, .40), (x0 + .01, y - .055, .33), (x0 + .01, y - .045, .25)], .22, (1, 0, 0), knitpile(3), amp=.018, seed=6)
        return dict(at=(3.950, 4.215), face=25, L=(b, (-.28, .90, -.10)), palmL=(.5, .15, -.8), R=(a, (-.52, .80, -.15)), palmR=(-.5, -.25, -.8), hips=(-.01 * t, -.03 + .03 * t, -.40), tilt=14, bend=16 + 5 * t, head=(8, 6), footL=(.11, -.12), footR=(-.11, -.08), kneel='lr', gripL=36, gripR=36, props=props)
    return act

def laptop(T, c, faces, open_=108):
    """faces: the way the person sits, as seen from the machine."""
    al = Q.brushed('alu', (.42, .43, .44)); R_ = Matrix.Translation(c) @ Matrix.Rotation(math.radians(faces), 4, 'Z')
    def go():
        Q.rb('lp_b', (0, 0, .008), (.325, .225, .014), al, .006, 4); box('lp_k', (0, .025, .0153), (.275, .105, .0012), Q.BLK, .001); box('lp_t', (0, -.066, .0153), (.105, .066, .0008), al, .001); [box('lp_r', (0, .025 - .0525 + .0175 * k + .00875, .0161), (.268, .0012, .0006), al, 0) for k in range(1, 6)]; [box('lp_q', (-.1375 + .275 * k / 14, .034, .0161), (.0011, .087, .0006), al, 0) for k in range(1, 14)]; S_ = Matrix.Translation((0, .112, .012)) @ Matrix.Rotation(math.radians(90 - open_), 4, 'X'); n0 = set(bpy.data.objects); Q.rb('lp_l', (0, .004, .108), (.325, .007, .216), al, .003, 3); pm = MATS.get('lppage') or Q.picmat('lppage', 'laptop.jpg', .25, 1.5); MATS['lppage'] = pm; Q.card('lp_s', (0, .0001, .108), .305, .196, pm); rb0 = box('lp_c', (0, -.0002, .2125), (.004, .0008, .004), Q.BLK, 0); bpy.context.view_layer.update()
        for o in set(bpy.data.objects) - n0: o.matrix_world = S_ @ o.matrix_world
    moved(R_, go)
@clip('d03', 2026, 'day gas', 24, 8, note='paid work, at the same table')
def _(s):
    moved(HORSE, Q.airer26); s.chair((2.11, 1.78), 92, seat=True); T = s.world['table']; c = V((1.565, 1.755, .762)); laptop(T, c, 90 + 2); mg = mat('mug26', (.10, .15, .16), .35, vary=.2, bscale=40, **{'Coat Weight': .3}); mug(T(-.13, -.10, .76), mg, rot=5.6); box('nbk', T(.10, -.22, .768), (.15, .21, .014), mat('nbkm', (.42, .13, .06), .7), .003, (0, 0, .35)); cyl('pen', T(.07, -.26, .780), T(.13, -.15, .780), .004, Q.BLK); light('lpglow', 'AREA', (1.50, 1.755, .90), .8, (.8, .9, 1), 'gas', .28, rot=(0, math.radians(-90), 0), size_y=.18)
    def act(p):
        w = 2 * math.pi * p; i = int(round(p * 24)) % 24; a, b = .0008 * math.sin(3 * w), .0008 * math.sin(4 * w + 1.3); fx, fy = .003 * math.sin(2 * w), .004 * math.cos(3 * w); hit = lambda T: {f: 1 for f in T.get(i, '').split()}
        TL, TR = {0: 'middle', 2: 'index', 5: 'ring', 7: 'index', 10: 'pinky', 12: 'middle', 13: 'index', 17: 'ring', 20: 'index', 22: 'middle'}, {1: 'index', 3: 'middle', 4: 'thumb', 6: 'ring', 8: 'index', 9: 'thumb', 11: 'middle', 14: 'index', 15: 'pinky', 18: 'middle', 19: 'thumb', 21: 'index', 23: 'ring'}
        return seated((2.11, 1.78), 92, L=((1.610 + fx, 1.705 + fy, .8165 + a), (-.97, .16, .09)), palmL=(0, -.05, -1), R=((1.610 - fx, 1.812 - fy, .8165 + b), (-.97, -.16, .09)), palmR=(0, .05, -1), keysL=(.7781, hit(TL)), keysR=(.7781, hit(TR)), bend=15 + .5 * math.sin(w), head=(15 + 1.2 * math.sin(w), 3 * math.sin(w)))
    return act

# ---------------------------------------------------------------- January 2021: nobody goes out
def school(s, kid=False):
    """What two people's work and one child's school put on one table."""
    T = s.world['table']; laptop(T, V((.835, 1.590, .762)) if kid else V((1.075, 1.700, .762)), 171 if kid else 270 + 4); sm = Q.picmat('sums21', 'sums_2021.jpg', .8); r = random.Random(8); at_ = lambda a, b: b if kid else a      # with the child at work the things lie where the child has them
    def sheet(x, y, a, k=0): c = T(x, y, .7612 + .0012 * k); o = Q.card('sums', (0, 0, 0), .190, .268, sm); o.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.radians(-90), 4, 'X')
    sheet(*at_((-.02, .30, 1.35), (-.245, .235, -.16))); sheet(*at_((-.44, -.24, 1.75, 1), (-.030, .262, -.55, 1)))
    for k, (c, w) in enumerate((((.50, .30, .04), .25), ((.05, .20, .36), .24), ((.42, .06, .05), .21))): box('sbk', T(at_(-.46, .02) + .01 * k, at_(.24, -.27), .769 + .015 * k), (w * .74, w, .014), mat('sbk' + str(k), c, .5), .002, (0, 0, .1 + .16 * k))
    P0 = T(*at_((-.18, .36), (.095, .045)), .76); lathe('ppot', [(0, 0), (.036, 0), (.038, .004), (.038, .092), (.035, .092), (.035, .006), (0, .006)], mat('ppotm', (.10, .24, .30), .4), P0, seg=30); [cyl('ppen', V(P0) + V((r.uniform(-.015, .015), r.uniform(-.015, .015), .01)), V(P0) + V((r.uniform(-.040, .040), r.uniform(-.040, .040), .175 + r.uniform(-.02, .015))), .0038, mat('pcl' + str(k), c, .5)) for k, c in enumerate(((.55, .07, .05), (.60, .42, .05), (.06, .28, .10), (.05, .15, .45), (.35, .08, .30), (.60, .25, .05)))]
    for x, y, a, k in ((-.10, .16, .5, 0), (-.07, .13, 2.2, 3), (.03, .13, 1.1, 1)): c = V(T(x, y, .766)); d = V((math.cos(a), math.sin(a), 0)) * .055; cyl('ppl', c - d, c + d, .0040, mat('pcl' + str(k), (.5, .1, .1), .5))
    bowl_(T(*at_((-.40, -.02), (-.27, -.29)), .76), .072, mat('stonew2', (.40, .42, .40), .5)); mug(T(*at_((-.30, -.27), (-.47, -.285)), .76), mat('mugk', (.52, .33, .06), .35, **{'Coat Weight': .3}), rot=2.2)
@clip('f01', 2021, 'day gas', 24, 8, note='lockdown: two jobs and a school at one table', who='2021')
def _(s):
    moved(HORSE, Q.airer26); s.chair((2.11, 1.78), 92, seat=True); T = s.world['table']; school(s, True); s.hide('chair21'); moved(Matrix.Translation((.970, 2.290, 0)) @ Matrix.Rotation(math.radians(176 + 180), 4, 'Z'), Q.chair01); laptop(T, V((1.560, 1.590, .762)), 90 - 8); light('lpglow', 'AREA', (1.50, 1.590, .90), .8, (.8, .9, 1), 'gas', .28, rot=(0, math.radians(-90), 0), size_y=.18); mug(T(.50, -.27, .76), mat('mug26', (.10, .15, .16), .35, vary=.2, bscale=40, **{'Coat Weight': .3}), rot=5.4); B = V((1.500, 1.880, .762))
    for k, (a, dy) in enumerate(((-.16, -.080), (-.16, .080))): c = B + V((0, dy, .003)); o = Q.card('exb', (0, 0, 0), .158, .215, Q.picmat('exb21', 'sums_2021.jpg', .8)); o.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(math.radians(90) + a, 4, 'Z') @ Matrix.Rotation(math.radians(-90), 4, 'X')
    box('exc', B + V((0, 0, .0010)), (.222, .325, .002), mat('excm', (.05, .16, .30), .6), 0, (0, 0, -.16))
    PZ, KEY = .7655, .7781; N_ = 24; ph = lambda p: int(round(p * N_)) % N_; e_ = lambda t: t * t * (3 - 2 * t); r_ = random.Random(11); JIG = [(r_.uniform(-.0009, .0009), (.0016 if k % 2 else -.0014) + r_.uniform(-.0007, .0007)) for k in range(N_)]
    def child(p):                                                                    # writes along the line, lifts the pencil, goes back and starts the next
        i = ph(p); w = 2 * math.pi * p; line = i < 19; t = i / 18 if line else 1 - e_((i - 18) / 6); up = 0 if line else .009 * math.sin(math.pi * (i - 18) / 6); jx, jy = JIG[i] if line else (0, 0); q = V((1.022 - .036 * t + jx, 1.862 + jy, PZ - .0005 + up))
        return dict(q=q, goal=seated((.970, 2.270), 178, L=((1.098, 1.905, .779), (-.50, -.86, -.04)), palmL=(0, 0, -1), penR=dict(tip=q, ax=(-.42, .42, .80), paper=PZ), gripL=15, hips=(0, -.09, -.178), bend=22 + .6 * math.sin(w + 1), head=(18 + .8 * math.sin(w), 5 - 5 * t), footL=(.10, .30), footR=(-.10, .20), elbowR=(-.62, .10, .72), elbowL=(.62, .10, .72)))
    s.second = ('2021k', 'kid', lambda p: child(p)['goal'])
    def pencil(q, ax, m): cyl('pnc', q + ax * .016, q + ax * .150, .0037, m, seg=6); cyl('pnt', q + ax * .004, q + ax * .016, .0012, mat('pncw', (.50, .34, .18), .7), r2=.0037); cyl('pnl', q, q + ax * .004, .0003, Q.BLK, r2=.0012); cyl('pne', q + ax * .150, q + ax * .156, .0037, mat('pnce', (.55, .22, .20), .7))
    TICK = {2: (0, 0, 0), 3: (.003, .003, 0), 4: (-.003, .008, 0), 5: (-.009, .012, .001)}
    def mark(i):                                                                     # two sums right, one after the other: over the line, tick, on to the next
        at_ = [V((.034, -.045, 0)), V((.008, -.045, 0))]; k = 0 if i < 12 else 1; u = i - 12 * k; a, b = at_[k], at_[1 - k]
        if u < 2: return a + V((0, 0, .006 * (2 - u) / 2))
        if u in TICK: return a + V(TICK[u])
        t = e_((u - 5) / 7); return (a + V((-.009, .012, 0))).lerp(b, t) + V((0, 0, .001 + .005 * t + .010 * math.sin(math.pi * t)))
    TAP = {1: 'index', 4: 'middle', 7: 'index', 8: 'ring', 11: 'middle', 15: 'index', 17: 'pinky', 18: 'middle', 21: 'index'}
    def act(p):                                                                      # one hand at work, the other at school
        i = ph(p); w = 2 * math.pi * p; q = V((B.x, B.y, PZ)) + mark(i); fx = .0025 * math.sin(2 * w); hit = {TAP[i]: 1} if i in TAP else {}
        return seated((2.11, 1.78), 92, L=((1.604 + fx, 1.560 + .003 * math.sin(3 * w), .8165), (-.985, .02, .09)), palmL=(0, -.05, -1), keysL=(KEY, hit), penR=dict(tip=q, ax=(.42, .42, .80), paper=PZ), bend=20 + .5 * math.sin(w), head=(21 + .7 * math.sin(w), -11 + 2 * math.sin(w)), props=lambda: (pencil(q, s.fig.penW['r'], mat('pcl1', (.60, .42, .05), .5)), pencil(child(p)['q'], s.fig2.penW['r'], mat('pcl0', (.55, .07, .05), .5))))
    return act
@clip('f02', 2021, 'day bulb gas', 14, 9, note='three meals a day at home', who='2026m')
def _(s):
    s.chair((2.13, 1.78), 92); T = s.world['table']; school(s); YD, FX = 3.065, .6215; st, rk = Q.STAIN, mat('rackw', (.60, .57, .50), .35); dark = mat('dwin', (.075, .078, .080), .28, 1.)
    box('dw_i', (FX, YD, .475), (.004, .385, .71), dark, 0); [box('dw_f', (FX + .004, YD + sy * .192, .475), (.008, .012, .72), st, .002) for sy in (-1, 1)]; box('dw_ft', (FX + .004, YD, .838), (.008, .396, .014), st, .002); [cyl('dw_r', (FX + .02, YD + sy * .182, .560), (FX + .46, YD + sy * .182, .560), .004, st) for sy in (-1, 1)]; Q.rb('dw_d', (FX + .365, YD, .120), (.72, .396, .040), Q.SHAKER, .003); box('dw_dl', (FX + .365, YD, .1415), (.68, .36, .003), st, .001)
    def basket_(z, x0, x1, h):
        y0, y1 = YD - .170, YD + .170; [Q.pipe('dw_w', [(x0, y0, q), (x1, y0, q), (x1, y1, q), (x0, y1, q), (x0, y0, q)], .0024, rk) for q in (z, z + h)]; [cyl('dw_w', (x0 + (x1 - x0) * k / 11, y0, z), (x0 + (x1 - x0) * k / 11, y1, z), .0014, rk) for k in range(12)]; [cyl('dw_w', (x, y, z), (x, y, z + h), .0016, rk) for k in range(9) for x, y in ((x0 + (x1 - x0) * k / 8, y0), (x0 + (x1 - x0) * k / 8, y1))]; [cyl('dw_w', (x, y0 + .34 * k / 6, z), (x, y0 + .34 * k / 6, z + h), .0016, rk) for k in range(7) for x in (x0, x1)]
    basket_(.555, .66, 1.10, .075); basket_(.215, .66, 1.12, .10); P_ = [(0, .003), (.062, .003), (.068, .008), (.112, .020), (.112, .023), (.066, .012), (0, .007)]; [lathe('dw_p', P_, Q.WHITE, (.72 + .040 * k, YD - .03, .350), rot=(0, math.radians(82), 0), seg=40) for k in range(8)]
    cups = [Q.WHITE, mat('mugk', (.52, .33, .06), .35), mat('mug26', (.10, .15, .16), .35), mat('cupr', (.40, .09, .06), .35)]; r = random.Random(3)
    def cup(c, m): lathe('dw_c', [(0, .088), (.034, .088), (.039, .080), (.041, 0), (.0375, 0), (.036, .078), (0, .082)], m, c, seg=32); tube('dw_h', [(c[0], c[1] + .038, c[2] + .070), (c[0], c[1] + .064, c[2] + .062), (c[0], c[1] + .064, c[2] + .030), (c[0], c[1] + .038, c[2] + .020)], .0045, m)
    [cup((x, y, .559), cups[(k * 3 + j) % 4]) for j, y in enumerate((YD - .115, YD - .005, YD + .105)) for k, x in enumerate((.715, .815, .915)) if (k, j) != (2, 0)]; [lathe('dw_g', [(0, .118), (.026, .118), (.034, 0), (.0325, 0), (.025, .114), (0, .114)], Q.CLEAR, (1.03, YD + dy, .559), seg=30) for dy in (-.01, .09)]
    dish = [Q.WHITE, mat('stonew2', (.40, .42, .40), .5)]; [lathe('dirty', P_, dish[k % 2], T(.36, .02, .762 + .0095 * k), rot=(0, 0, 0), seg=44) for k in range(4)]; bowl_(T(.36, .02, .800), .072, dish[1]); [lathe('tmb', [(0, 0), (.028, 0), (.034, .105), (.032, .105), (.0265, .005), (0, .005)], Q.CLEAR, T(x, y, .76), seg=30) for x, y in ((.20, .20), (.50, .19))]
    def act(p):
        t = .5 - .5 * math.cos(2 * math.pi * p); c = V((1.000 - .075 * t, YD - .105 + .004 * t, .775 - .115 * t)); g = c + V((0, 0, .045))
        return dict(at=(1.425, 3.050), face=90, R=(g, (-.80, -.20, -.52), (0, 0, 1), .0405), L=((.80, 2.800, .925), (-.92, .15, -.20)), palmL=(0, 0, -1), hips=(0, -.05, -.02), tilt=18 + 5 * t, bend=25 + 9 * t, twist=3 + 3 * t, head=(10 + 2 * t, 4), footL=(.13, .03), footR=(-.12, -.05), gripL=16, gripR=38, props=lambda: cup(tuple(c), cups[1]))
    return act

ROUTE = [(2.995, 3.80), (2.96, 3.45), (2.80, 3.10), (2.45, 2.80), (2.05, 2.70), (1.95, 2.42), (2.25, 2.22), (2.70, 2.28), (3.10, 2.36), (3.30, 2.12), (3.02, 1.86), (2.62, 1.82), (2.40, 1.62)]
@clip('d04', 2026, 'day', 26, 6, loop=False, note='nobody pushes it')
def _(s):
    moved(HORSE, Q.airer26); s.nobody = True; s.hide('rv_b', 'rv_t', 'rv_l'); s.chair((2.11, 1.78), 92)
    def act(p):
        u = p * (len(ROUTE) - 1); i = min(len(ROUTE) - 2, int(u)); f = u - i; q = [V((*ROUTE[min(len(ROUTE) - 1, max(0, i + k))], 0)) for k in (-1, 0, 1, 2)]; cr = lambda f: .5 * ((2 * q[1]) + (q[2] - q[0]) * f + (2 * q[0] - 5 * q[1] + 4 * q[2] - q[3]) * f * f + (3 * q[1] - q[0] - 3 * q[2] + q[3]) * f ** 3); c = cr(f); d = cr(min(1, f + .05)) - cr(max(0, f - .05)); return dict(props=lambda: moved(Matrix.Translation((c.x, c.y, .012)) @ Matrix.Rotation(math.atan2(d.y, d.x) + math.pi / 2, 4, 'Z') @ Matrix.Translation((0, .10, 0)), Q.robot))
    return act

def chopped(T, r):
    """A pepper in strips, an onion in half-moons, courgette in coins, some of each already pushed aside."""
    pe, pi = mat('pepr', (.46, .030, .014), .16, **{'Coat Weight': .5}), mat('pepi', (.56, .16, .06), .5); on, co, cs = mat('onw', (.62, .58, .46), .35, vary=.2), mat('cor', (.55, .58, .26), .45, vary=.2), mat('cos', (.05, .16, .025), .4); z = .7865
    for k in range(17): a = r.uniform(-.5, .5) + .3; x, y = -.135 + r.uniform(-.035, .045), .055 + r.uniform(-.050, .050); L = r.uniform(.030, .052); c0 = V(T(x, y, z + .004 + .006 * (k % 3))); d_ = V((math.cos(a), math.sin(a), 0)); b_ = r.uniform(.004, .010); ribbon([c0 - d_ * L / 2, c0 + V((0, 0, b_)), c0 + d_ * L / 2], .0085, d_.cross(V((0, 0, 1))), pe, name='pep', amp=.0006, seed=k, thick=.0034)
    for k in range(15):
        x, y = -.020 + r.uniform(-.040, .040), -.055 + r.uniform(-.030, .030); R0 = r.uniform(.012, .024); a = r.uniform(0, 6.28); c0 = V(T(x, y, z + .002 + .004 * (k % 3))); tube('oni', [c0 + V((math.cos(a + q) * R0, math.sin(a + q) * R0, .002 * math.sin(q * 3))) for q in (0, .6, 1.2, 1.8, 2.4, 3.0)], .0021, on)
    for k in range(11): x, y = -.035 + r.uniform(-.045, .055), .055 + r.uniform(-.045, .045); tl = (r.gauss(0, .16), r.gauss(0, .16), 0); c0 = T(x, y, z + .001 + .0045 * (k % 3)); lathe('cou', [(0, .0050), (.0150, .0050), (.0158, .0030), (.0150, 0), (0, 0)], co, c0, tl, seg=26); lathe('cok', [(.0156, .0004), (.0166, .0025), (.0156, .0046)], cs, c0, tl, seg=26, cap=False)
    lathe('coe', [(0, 0), (.0150, .001), (.0170, .01), (.0175, .085), (.0150, .100), (.006, .104), (.005, .112), (0, .113)], cs, T(.045, .085, z + .017), (0, math.radians(90), .35), seg=28)
@clip('d06', 2026, 'day bulb gas', 14, 10, note='he cooks', who='2026m')
def _(s):
    q_ = [float(v) for v in os.environ.get('D6', '3.05,.265,.55,.75,-.35,1.80,3.00,-28,.04,-.10,.24,.1,.95,-.2,2.25,3.53').split(',')]      # the handle points to his left: that hand comes to it from the elbow, straight, and does not have to fold back over it
    light('d6fill', 'AREA', (2.6, -1.56, 1.5), 62, (1, .86, .70), 'bulb', 1.3, rot=(math.radians(84), 0, 0));                 # the lamp of the room behind us: without it his own shadow lies on him like a stain
    moved(HORSE, Q.airer26); s.chair((2.13, 1.78), 92); c = V((q_[14], q_[15], .9045)); a = q_[0]; d = V((math.cos(a), math.sin(a), 0)); lathe('fpan', [(0, 0), (.105, 0), (.118, .006), (.140, .046), (.143, .046), (.120, .004), (0, .004)], mat('nonst', (.018, .018, .02), .35), tuple(c), seg=56); cyl('fpanh', c + d * .135 + V((0, 0, .040)), c + d * .325 + V((0, 0, .072)), .0105, Q.BLK); veg = [mat('vg' + str(k), q, .5) for k, q in enumerate(((.50, .06, .02), (.58, .36, .03), (.10, .26, .03), (.55, .44, .28)))]; r = random.Random(4); T = s.world['table']; Q.rb('cbd', T(-.05, .02, .775), (.36, .24, .022), Q.OAKN, .004, 2, (0, 0, .2)); chopped(T, r); knife(T(.115, -.045, .794), V(T(-.4, .25, 0)) - V(T(0, 0, 0))); [bowl_(T(x, y, .76), .09, mat('stonew2', (.40, .42, .40), .5)) for x, y in ((-.42, -.14), (.38, -.13))]; bits = [(r.uniform(0, 6.28), .095 * math.sqrt(r.random()), r.randrange(4), r.random() * 6) for _ in range(70)]; Q.pan((2.33, 3.80, .9045), .10, .12, Q.STAIN, a=.5, inside=mat('passata', (.36, .050, .012), .30, bump=.8, bscale=50, vary=.2))
    def act(p):
        w = 2 * math.pi * p; b = c + V((.055 * math.cos(w), .050 * math.sin(w), .020)); h = V((c.x + q_[8] + .044 * math.cos(w), c.y + q_[9] + .036 * math.sin(w), c.z + q_[10]))
        def props():
            spoon(b, h, Q.OAKN); [box('vgb', (c.x + math.cos(q + .35 * math.sin(w + q)) * rr, c.y + math.sin(q + .35 * math.sin(w + q)) * rr, c.z + .014 + .004 * math.sin(w + z)), (.017, .013, .009), veg[k], .002, (z, z * 1.3, z * .7)) for q, rr, k, z in bits]
        return dict(at=(q_[5], q_[6]), face=q_[7], L=(c + d * q_[1] + V((0, 0, .040 + .032 * (q_[1] - .135) / .19)), q_[2:5], d, .0105, True), R=(h, q_[11:14], h - b, .0068), hips=(0, 0, -.01), tilt=7, bend=15 + 1.8 * math.sin(w), twist=2.5 * math.cos(w), head=(16 + 2 * math.sin(w), 4), footL=(.12, .05), footR=(-.12, -.04), gripL=64, gripR=70, props=props)
    return act

@clip('d07', 2026, 'bulb', 14, 9, note='folding is still done by hand')
def _(s):
    moved(HORSE, Q.airer26, .36); s.chair((2.13, 1.78), 92); T = s.world['table']; col = [knitpile(k) for k in range(5)]; folded(T(-.44, .04, .76), 6, .27, .22, col, .1, seed=1); folded(T(.45, .10, .76), 3, .25, .21, col[2:], .15, seed=2); linen('damp_case', knit26(), Matrix.Translation(T(-.02, 0, .760)) @ Matrix.Rotation(.10, 4, 'Z')); MATS['washheap'] = col[2]; basket((2.72, 2.36), LINEN, .3, .46, seed=6)
    def act(p): t = wave(p); return at_table(x=1.24, spreadL=.07 + .11 * t, spreadR=.07 + .11 * t, yL=1.84 - .07 * t, yR=1.84 - .07 * t, zL=.80, zR=.80, bend=22 + 4 * t, dl=(-.22, -.9, -.24), dr=(.22, -.9, -.24), palmL=(0, -.1, -1), palmR=(0, -.1, -1), gripL=14, gripR=16)
    return act

def phone(c, n, up):
    """n: out of the glass."""
    n, up = V(n).normalized(), V(up).normalized(); x = up.cross(n).normalized(); Rm = Matrix((x, up, n)).transposed().to_4x4(); moved(Matrix.Translation(c) @ Rm, lambda: (Q.rb('ph_b', (0, 0, 0), (.071, .148, .0085), Q.BLK, .004, 4), box('ph_s', (0, 0, .0046), (.066, .140, .0006), MATS.get('phscr') or emit('phscr', (.80, .88, 1.0), 3.2, 'gas'), 0), [box('ph_r', (-.018 + .004 * (k % 2), .050 - .022 * k, .0052), (.018, .014, .0003), mat('phi' + str(k % 4), ((.45, .10, .05), (.10, .30, .12), (.50, .38, .08), (.10, .18, .40))[k % 4], .5), 0) for k in range(5)]))
def tablet(c, n, up, scroll=0.):
    """n: out of the glass. A shopping list with little pictures, moving up under her thumb."""
    n, up = V(n).normalized(), V(up).normalized(); x = up.cross(n).normalized(); Rm = Matrix((x, up, n)).transposed().to_4x4()
    def go():
        Q.rb('ph_b', (0, 0, 0), (.240, .168, .0066), mat('tabback', (.30, .31, .32), .35, .6), .0032, 4); box('ph_g', (0, 0, .0034), (.236, .164, .0004), Q.BLKGLASS, 0); box('ph_s', (0, 0, .0037), (.222, .150, .0003), MATS.get('phscr') or emit('phscr', (.80, .88, 1.0), 1.5, 'gas'), 0); box('ph_t', (0, .068, .0040), (.222, .012, .0002), mat('phh', (.05, .22, .13), .5), 0)
        for k in range(-1, 5):
            y = .040 - .030 * k + .030 * scroll
            if not -.066 < y < .056: continue
            box('ph_r', (-.088, y, .0040), (.024, .020, .0002), mat('phi' + str(k % 4), ((.45, .10, .05), (.10, .30, .12), (.50, .38, .08), (.10, .18, .40))[k % 4], .5), 0); box('ph_w', (-.030 - .008 * (k % 3), y + .004, .0040), (.070 - .016 * (k % 3), .0045, .0002), Q.BLK, 0); box('ph_w', (-.040, y - .006, .0040), (.050, .003, .0002), mat('phy', (.22, .23, .25), .6), 0); box('ph_w', (.086, y, .0040), (.030, .011, .0002), mat('phh', (.05, .22, .13), .5), 0)
    moved(Matrix.Translation(c) @ Rm, go)
@clip('d08', 2026, 'bulb gas', 16, 9, note='the shopping, from a chair')
def _(s):
    c = (2.86, 2.62); s.chair(c, 114, seat=True); fwd, left = face_vec(114); q = V((*c, 0)); pc = q + fwd * .372 + V((0, 0, .832)); n = (-fwd * .62 + V((0, 0, .78))).normalized(); up = (fwd * .78 + V((0, 0, .62))).normalized(); T = s.world['table']; light('phglow', 'AREA', tuple(pc + n * .03), .16, (.8, .9, 1), 'gas', .10, rot=(-n).to_track_quat('-Z', 'Y').to_euler()); mug(T(.36, .02, .76), mat('mug26', (.10, .15, .16), .35, vary=.2, bscale=40, **{'Coat Weight': .3}), rot=.4)
    def act(p):
        b = .8 * math.sin(2 * math.pi * p); z = ease(min(1, max(0, (p - .15) / .25))) + ease(min(1, max(0, (p - .60) / .25)))
        return seated(c, 114, L=(pc + left * .1165 - up * .020 + n * .001, fwd * .80 - left * .30 + V((0, 0, .35)), up, .0062), R=(pc - left * .1165 - up * .020 + n * .001, fwd * .80 + left * .30 + V((0, 0, .35)), up, .0062), bend=10 + b, head=(20, 3 - 3 * wave(p)), gripL=50, gripR=50, props=lambda: tablet(pc, n, up, z % 1.))
    return act

# ---------------------------------------------------------------- Monday, 2036: made up. Two robots live here
import bots
def D_(x, y, z=0): return V((x, y, z))
def dough(c, sq, seed=1):
    """A lump of bread dough being pushed out and folded back."""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=28, radius=1)
    for v in bm.verts:
        q = v.co.copy(); w = 1 + .10 * noise.noise(q * 1.7 + V((seed, 0, 0))) + .035 * noise.noise(q * 5); v.co = V((q.x * .118 * (1 + .10 * sq) * w, q.y * .088 * (1 + .42 * sq) * w - .030 * sq * (1 - q.z * q.z), max(-.0, q.z * .5 + .42) * .078 * (1 - .34 * sq) * w))
    o = obj('dough', from_bm('dough', bm), mat('dough', (.62, .50, .34), .62, bump=.35, bscale=45, vary=.10), tuple(c), smooth=True); u = o.modifiers.new('u', 'SUBSURF'); u.levels = u.render_levels = 1; return o
def flour(T, x, y, r_, n, seed):
    rn = random.Random(seed); bm = bmesh.new()
    for k in range(n):
        a, q = rn.uniform(0, 6.283), r_ * abs(rn.gauss(0, .55)); s = rn.uniform(.0010, .0034); c = V(T(x + math.cos(a) * q * 1.35, y + math.sin(a) * q, .7606)); vs = [bm.verts.new(c + V((math.cos(z) * s * rn.uniform(.6, 1.3), math.sin(z) * s * rn.uniform(.6, 1.3), 0))) for z in (0, 1.2, 2.4, 3.6, 4.9)]; bm.faces.new(vs)
    obj('flour', from_bm('flour', bm), mat('flourm', (.72, .69, .62), .95))
def tin(c, rot=0): moved(Matrix.Translation(c) @ Matrix.Rotation(rot, 4, 'Z'), lambda: (Q.rb('tn', (0, 0, .034), (.235, .115, .068), mat('tinm', (.10, .10, .11), .38, .7), .012, 4), box('tn_i', (0, 0, .0685), (.215, .096, .001), mat('tini', (.020, .020, .022), .6), 0)))
def lampat(name, p, to, e, col, size=.10): d = V(to) - V(p); light(name, 'AREA', tuple(p), e, col, 'gas', size, rot=d.to_track_quat('-Z', 'Y').to_euler())
WARM, COOL = (1, .66, .38), (.70, .90, 1)

@clip('e01', 2036, 'gas', 14, 9, note='ten past five: no lamp lit, they do not need one')
def _(s):
    s.nobody = True; s.hide('bots'); s.chair((2.13, 1.78), 92); T = s.world['table']; c = V((1.235, 1.665, .7605)); flour(T, 0, .04, .20, 420, 3); bowl_(T(-.34, .10, .76), .125, mat('stonew2', (.40, .42, .40), .5)); tin(T(.37, .12, .7605), .3); n = V((-.90, -.42, 0)).normalized(); lampat('e1a', (1.24, 2.02, 1.40), (1.24, 1.60, .78), 9.0, WARM, .16); lampat('e1b', (3.86, 4.02, 1.20), (3.72, 4.62, .42), 5.5, COOL, .14); MATS['washheap'] = knitpile(1); basket((3.46, 4.26), LINEN, .3, .42, seed=6)
    def act(p):
        w = 2 * math.pi * p; q = .5 - .5 * math.cos(w); z = .5 + .5 * math.sin(w); y = 1.745 - .095 * q; h = .842 - .022 * q; t = wave(p, 1, .3)
        def props():
            dough(c, q); bots.bot('C', (1.25, 2.200), 178, hips=(0, -.02 + .025 * q, -.028), tilt=9 + 2 * q, bend=19 + 4 * q, head=(15, 0), L=(D_(1.290, y, h), (-.24, -.90, -.34), (0, -.30, -1), 24), R=(D_(1.185, y + .012, h + .006), (.24, -.90, -.34), (0, -.30, -1), 24), elL=(.85, -.25, -.55), elR=(-.85, -.25, -.55), footL=(.10, .05), footR=(-.10, -.06))
            y2 = 4.42 + .06 * t; bots.bot('G', (3.85, 4.055), 8, hips=(0, -.05, -.37), tilt=26, bend=22 + 4 * t, head=(-2, 6), L=(D_(3.665, y2, .47), (-.05, .95, -.25), (.5, 0, -.8), 34), R=(D_(3.815, y2 - .01, .47), (.05, .95, -.25), (-.5, 0, -.8), 34), footL=(.12, .10), footR=(-.12, -.22, .02, 38)); ribbon([(3.74, y2 + .10, .43), (3.74, y2 + .03, .46), (3.735, y2 - .04, .40), (3.73, y2 - .05, .30)], .20, (1, 0, 0), knitpile(3), amp=.016, seed=6)
        return dict(props=props)
    return act

def egg(c, r_=.036, seed=0):
    rn = random.Random(seed); lathe('egw', [(0, .004), (r_ * .5, .005), (r_ * .85, .004), (r_, .001), (r_, 0), (0, 0)], mat('eggw', (.70, .68, .60), .30, **{'Coat Weight': .3}), c, (0, 0, rn.uniform(0, 6)), seg=40, scale=(1, rn.uniform(.82, .95), 1), ribs=(3, .06)); lathe('egy', [(.0135, 0), (.0125, .005), (.008, .0088), (0, .0100)], mat('eggy', (.72, .27, .010), .22, **{'Coat Weight': .5}), V(c) + V((.004, .003, .003)), seg=28)
@clip('e02', 2036, 'day bulb gas', 14, 8, note='breakfast is brought to the table')
def _(s):
    s.hide('bots'); s.chair((2.11, 1.78), 92, seat=True); T = s.world['table']; fwd, left = face_vec(92); q0 = V((2.11, 1.78, 0)); mg = mat('mug26', (.10, .15, .16), .35, vary=.2, bscale=40, **{'Coat Weight': .3}); c = V((1.985, 3.60, .9045)); d = V((math.cos(-1.95), math.sin(-1.95), 0)); lathe('fpan', [(0, 0), (.105, 0), (.118, .006), (.140, .046), (.143, .046), (.120, .004), (0, .004)], mat('nonst', (.018, .018, .02), .35), tuple(c), seg=56); cyl('fpanh', c + d * .135 + V((0, 0, .040)), c + d * .325 + V((0, 0, .072)), .0105, Q.BLK); [egg(c + V((x, y, .005)), .040, k) for k, (x, y) in enumerate(((-.045, .02), (.05, .035), (.005, -.055)))]; toast(T, -.36, .02); milk(T(-.12, .17, .76)); Q.rb('jam', T(-.05, -.16, .797), (.058, .058, .074), mat('jamg', (.20, .012, .012), .08, **{'Coat Weight': .6}), .012, 4); lathe('jaml', [(0, .012), (.030, .012), (.031, 0)], Q.CHROME, T(-.05, -.16, .834), seg=30)
    pl = mat('pl36', (.62, .60, .54), .30, vary=.1, **{'Coat Weight': .4})
    def act(p):
        t = turn_(p); u = wave(p); w = 2 * math.pi * p; m = q0 + fwd * .315 + left * .02 + V((0, 0, .885 + .005 * t)); P = V((1.52, 1.90, .800 + .030 * u)); b = c + V((.040 * math.cos(w), -.045 + .022 * math.sin(w), .014)); h = V((2.115 + .030 * math.cos(w), 3.300 + .018 * math.sin(w), 1.140))
        def props():
            mug(tuple(m), mg, rot=math.radians(92) + 1.57); plate(tuple(P), .118, pl); [egg(P + V((x, y, .010)), .036, k + 4) for k, (x, y) in enumerate(((-.030, .018), (.034, -.012)))]; cyl('slh', b + (h - b) * .18, h + (h - b).normalized() * .07, .0060, Q.BLK); Q.rb('slb', tuple(b + V((0, .02, .004))), (.070, .085, .0028), Q.BLK, .001, 2, (.25, 0, .1))
            bots.bot('C', (2.15, 2.840), 6, hips=(0, 0, -.012), tilt=5, bend=11, head=(17, 3), L=(c + d * .250 + V((0, 0, .062)), (-.10, .92, -.25), (.35, 0, -1), 62), R=(h, (-.25, .90, -.05), (-.75, .1, -.65), 66), elL=(.80, -.30, -.75), elR=(-.85, -.30, -.55), footL=(.10, .04), footR=(-.10, -.04))
            bots.bot('G', (1.42, 2.330), 172, hips=(0, -.01, -.02), tilt=8, bend=17 - 2 * u, head=(12, 10), L=(P + V((.128, .012, .008)), (-.35, -.90, -.05), (-.55, 0, .85), 34, 55), R=(P + V((-.128, .012, .008)), (.35, -.90, -.05), (.55, 0, .85), 34, 55), elL=(.75, -.30, -.70), elR=(-.75, -.30, -.70), footL=(.09, .03), footR=(-.09, -.04))
        return seated((2.11, 1.78), 92, L=(m + left * .046 + V((0, 0, .045)), fwd * .8 - left * .55, V((0, 0, 1)), .030), R=(m - left * .046 + V((0, 0, .045)), fwd * .8 + left * .55, V((0, 0, 1)), .030), bend=8 + .8 * t, head=(4, 8 + 2 * turn_(p, 1, .2)), gripL=50, gripR=50, props=props)
    return act

@clip('e03', 2036, 'day', 14, 10, note='the floor, where she knelt in 1900')
def _(s):
    s.nobody = True; s.hide('bots', 'arm'); s.chair((2.13, 1.78), 92); m = mat('bkt36', (.30, .36, .36), .42, bump=.1, bscale=300); lathe('bk', [(0, 0), (.105, 0), (.112, .008), (.138, .235), (.143, .240), (.138, .243), (.131, .236), (.108, .014), (0, .012)], m, (2.10, 2.98, 0), seg=56); lathe('bkw', [(0, .170), (.127, .170)], mat('bkwm', (.30, .33, .32), .12), (2.10, 2.98, 0), seg=40); heap((2.10, 2.98, .166), .10, .035, suds(), 3, 1., 50); tube('bkh', [(2.10 + .139 * math.cos(a), 2.98 + .02 + .11 * math.sin(a) * .9, .236 - .10 * math.sin(a)) for a in (0, .5, 1.05, 1.57, 2.1, 2.64, 3.14)], .003, Q.CHROME); wet((2.36, 2.64), .46, .26, 2); box('sw_', (.275, 2.82, .862), (.40, .42, .006), suds(), .002); heap((.29, 2.90, .862), .085, .030, suds(), 3, 1., 50); cl = sf.garment('flc36', (.52, .40, .12), .08, thru=0, crumple=.6, weave=1.1)
    def act(p):
        a = 2 * math.pi * p; q = V((2.460 + .070 * math.cos(a), 2.690 + .060 * math.sin(a), .0)); t = math.cos(a); c = V((.335, 2.755, 1.000)); n = V((.62, .10, .78)).normalized(); e1 = V((0, 1, 0)); e2 = n.cross(e1).normalized(); rr = c + n * .032 + e1 * (.050 * math.cos(a)) + e2 * (.045 * math.sin(a)); l = c - e1 * .118 - n * .002
        def props():
            Q.chef(p); heap(tuple(q + V((0, 0, .003))), .125, .024, cl, 5, .8, 60); cyl('plth', c - e2 * .115 + n * .030, c - e2 * .275 + n * .052, .0105, Q.BLK); lathe('plt', [(0, 0), (.088, 0), (.098, .005), (.116, .040), (.119, .040), (.100, .002), (.088, -.004), (0, -.004)], mat('pan36', (.020, .020, .022), .30, **{'Coat Weight': .3}), tuple(c), n.to_track_quat('Z', 'Y').to_euler(), seg=56); heap(tuple(rr - n * .020), .045, .026, MATS['towelg'] if 'towelg' in MATS else cl, 2, 1., 40)
            bots.bot('G', (2.800, 2.62), 97, hips=(0, -.13 - .012 * t, -.425), tilt=60, bend=20 - 1.5 * t, twist=3 * math.sin(a), head=(-60, 0), L=(D_(2.570, 2.40, .012), (-.93, -.25, -.10), (0, 0, -1), 6), R=(q + V((0, 0, .030)), (-.93, .22, -.14), (0, 0, -1), 14), elL=(.55, -.2, .5), elR=(-.75, -.2, .55), footL=(.115, -.50, -.022, 172), footR=(-.115, -.47, -.022, 172), knees=(.12, .5, -1.), tag='g')
            bots.bot('C', (.790, 2.900), 92, hips=(0, -.02, -.015), tilt=9, bend=15, head=(17, 2 * t), L=(l, (-.72, .55, -.10), (.45, .60, .65), 40, 50), R=(rr + n * .012, (-.80, -.42, .28), -n, 20), elL=(.80, -.30, -.65), elR=(-.80, -.30, -.65), footL=(.10, .03), footR=(-.10, -.05))
        return dict(props=props)
    return act

@clip('e04', 2036, 'day', 22, 6, loop=False, note='a sheet takes two')
def _(s):
    light('e04fill', 'AREA', (1.7, -1.3, 1.9), 34, (.90, .95, 1), 'day', 1.5, rot=(math.radians(78), 0, math.radians(-16)));                 # what comes back from the room behind us: linen that only gets light from the back is a grey wall
    s.nobody = True; s.hide('bots'); s.chair((2.13, 1.78), 92); T = s.world['table']; col = [knitpile(k) for k in range(5)]; folded(T(-.42, .06, .76), 7, .27, .22, col, .1, seed=1); folded(T(-.06, .02, .76), 5, .25, .21, col[2:], .1, seed=5); folded(T(.33, .06, .76), 3, .30, .24, [LINEN, knit26()], .1, seed=8); sh = sf.garment('sheet36', (.74, .72, .66), .04, thru=.08, crumple=.65, weave=.5, press=(.29, .29)); MATS['washheap'] = LINEN; basket((2.58, 3.02), LINEN, .5, .46, seed=6)
    LS, W_, X, Y0 = 1.52, .62, 2.60, 2.44; em = lambda q, a, b: (lambda z: z * z * (3 - 2 * z))(max(0., min(1., (q - a) / (b - a))))
    def hang(D):                                                                      # a sheet of a given length between two pairs of hands: a chain, deeper the nearer they come
        lo, hi = .004, 60.
        for _ in range(70):
            a = (lo + hi) / 2; q = D / 2 / a; ln = 2 * a * math.sinh(q) if q < 200 else 1e9; lo, hi = (a, hi) if ln > LS else (lo, a)
        P = []
        for n in range(15): s = -LS / 2 + LS * n / 14; x = a * math.asinh(s / a); P.append((x, a * math.cosh(x / a) - a * math.cosh(D / 2 / a)))
        return P
    def act(p):
        go = em(p, .05, .70); meet = em(p, .70, .86); let = em(p, .84, .97); D = 1.34 - 1.18 * go - .07 * meet; z0 = 1.045 + .055 * go + .012 * math.sin(6.28 * p)
        C = [V((X + x, Y0, z0 + dz)) for x, dz in hang(D)]; sd = V((.42 * go, .72, .69)).normalized()                      # they turn a little as they meet, or it would end as a line
        def props():
            ribbon([c + V((0, 0, .010 * math.sin(2.2 * n + 5 * p))) if 0 < n < 14 else c for n, c in enumerate(C)], W_, sd, sh, amp=.010 + .006 * go, seed=3, thick=.0065)
            for who, sx, face in (('C', -1, 270), ('G', 1, 90)):
                e = C[0] if sx < 0 else C[-1]; bx = sx * (.670 - .590 * em(p, .03, .70) + .385); step = [em(p, .06, .24) * .5 + em(p, .46, .64) * .5, em(p, .22, .48)]; up = [.045 * (math.sin(math.pi * min(1, max(0, (p - .06) / .18))) + math.sin(math.pi * min(1, max(0, (p - .46) / .18)))), .055 * math.sin(math.pi * min(1, max(0, (p - .22) / .26)))]
                gone = [.590 * (s - em(p, .03, .70)) for s in step]; far = lambda h: (h == 'L') == (sx < 0); H_ = {}
                for h in 'LR':
                    q = e + sd * ((W_ / 2 - (.028 if sx < 0 else .028 + .112)) * (1 if far(h) else -1)) + V((-sx * .020, 0, -.004)); q = q + V((sx * .17, 0, .03)) * (let if sx > 0 else 0); H_[h] = (q, (-sx, 0, -.30), (0, -.25 if far(h) else .25, -1), 66 - 40 * (let if sx > 0 else 0), 70)
                a, b = (0, 1) if sx < 0 else (1, 0)
                bots.bot(who, (X + bx, Y0), face, hips=(0, 0, -.006 - .010 * math.sin(math.pi * go) ** 2), tilt=2 + 2 * math.sin(math.pi * go), bend=7 + 2 * meet, head=(15 + 5 * go, -5 * sx), L=H_['L'], R=H_['R'], elL=(.70, -.60, -.70), elR=(-.70, -.60, -.70), footL=(.095, .03 + gone[a], up[a]), footR=(-.095, -.03 + gone[b], up[b]))
        return dict(props=props)
    return act

@clip('e05', 2036, 'day bulb', 16, 8, note='the plant is hers; they may look')
def _(s):
    s.hide('bots'); s.chair((2.13, 1.78), 92); jm = mat('cane', (.50, .26, .030), .38, vary=.10, bscale=9, **{'Coat Weight': .35}); ji = mat('canei', (.16, .09, .02), .6); pot = V((-.05, 3.18, 1.10))
    for o in s.before:
        if o.name.split('.')[0] == 'pot': b = [o.matrix_world @ V(v) for v in o.bound_box]; pot = sum(b, V()) / 8; pot.z = max(v.z for v in b)
    def act(p):
        t = turn_(p); u = wave(p); tip = pot + V((.028, -.010, .098 + .004 * t)); th = math.radians(33 + 4 * t); R_ = Matrix.Rotation(math.radians(196), 3, 'Z') @ Matrix.Rotation(th, 3, 'Y'); TIP = V((.212, 0, .134)); c = tip - R_ @ TIP; hd = c + R_ @ V((-.108, 0, .082)); ax = R_ @ V((.20, 0, 1)).normalized()
        def props():
            def jug(): lathe('jg', [(0, 0), (.056, 0), (.059, .004), (.058, .012), (.056, .100), (.0585, .106), (.0585, .110), (.055, .110), (.0535, .102), (.054, .070), (0, .068)], jm, (0, 0, 0), seg=56); tube('jgh', [(-.030, 0, .108), (-.052, 0, .134), (-.084, 0, .138), (-.106, 0, .112), (-.108, 0, .078), (-.092, 0, .048), (-.054, 0, .030)], .0056, jm); tube('jgs', [(.046, 0, .026), (.082, 0, .040), (.118, 0, .070), (.150, 0, .104), (.182, 0, .127), (.212, 0, .134)], .0074, jm); cyl('jgc', (.044, 0, .024), (.070, 0, .034), .013, jm, r2=.008); lathe('jgw', [(0, .0690), (.0536, .0690)], ji, (0, 0, 0), seg=40)
            moved(Matrix.Translation(c) @ R_.to_4x4(), jug); stream(tuple(tip), tuple(pot + V((.012, -.006, .004))), .0062)
            bots.bot('C', (1.60, 2.86), 78, hips=(.02 * u, 0, 0), tilt=1, bend=5 + 1.5 * u, side=3 - 2 * u, head=(5 + 3 * u, 4), L=(D_(1.395, 2.775, 1.000), (-.25, .93, .05), (1, .2, .1), 30), R=(D_(1.385, 2.865, 1.020), (-.25, -.93, .05), (1, .2, .1), 30), footL=(.09, .02), footR=(-.09, -.02), shut=.9 if .42 < p < .50 else 0)
            bots.bot('G', (2.10, 2.70), 84, hips=(-.015 * u, 0, 0), tilt=1, bend=4, twist=4 * u, head=(3, 10 - 8 * u), footL=(.09, 0), footR=(-.09, -.03), shut=.9 if .74 < p < .82 else 0)
        return dict(at=(.88, 3.02), face=88, L=((.42, 2.76, .925), (-.85, -.1, -.25)), palmL=(0, 0, -1), R=(hd, (-.90, .10, -.10), ax, .0072), hips=(0, .03, 0), tilt=7, bend=12 + t, head=(12, -4), footL=(.10, .06), footR=(-.10, -.05), gripL=20, gripR=60, props=props)
    return act

def chessman(kind, c, m):
    H = dict(p=(.0085, .030), r=(.0100, .036), n=(.0100, .041), b=(.0100, .046), q=(.0110, .055), k=(.0112, .062))[kind]; r_, h = H; top = dict(p=[(.0040, h * .60), (.0058, h * .64), (.0036, h * .68), (.0056, h * .80), (.0050, h * .93), (0, h)], r=[(.0056, h * .66), (.0074, h * .72), (.0074, h), (.0050, h), (.0050, h * .9), (0, h * .9)], b=[(.0040, h * .62), (.0066, h * .65), (.0040, h * .69), (.0064, h * .80), (.0034, h * .94), (.0018, h * .97), (0, h)], q=[(.0044, h * .66), (.0074, h * .69), (.0046, h * .73), (.0078, h * .94), (.0040, h * .95), (.0022, h), (0, h)], k=[(.0046, h * .62), (.0076, h * .65), (.0048, h * .69), (.0076, h * .88), (.0030, h * .91), (.0018, h), (0, h)], n=[(.0050, h * .50), (.0070, h * .53), (0, h * .55)])[kind]; lathe('cm', [(0, 0), (r_, 0), (r_, h * .07), (r_ * .80, h * .13), (r_ * .50, h * .24)] + top, m, c, seg=26)
    if kind == 'n': Q.rb('cmn', tuple(V(c) + V((.001, 0, h * .74))), (.0085, .015, h * .42), m, .0035, 3, (.35, 0, .4))
@clip('e06', 2036, 'bulb gas', 16, 7, loop=False, note='everyone is asleep, the work is done')
def _(s):
    s.nobody = True; s.hide('bots'); s.chair((2.11, 1.78), 92); T = s.world['table']; moved(Matrix.Translation((1.22, 2.36, 0)) @ Matrix.Rotation(math.radians(178 + 180), 4, 'Z'), Q.chair01); lt, dk = mat('cml', (.56, .40, .22), .35, **{'Coat Weight': .3}), mat('cmd', (.055, .028, .016), .30, **{'Coat Weight': .4}); B0 = V(T(.22, .10, .7605)); q = .036; rz = .10; ex, ey = V((math.cos(rz), math.sin(rz), 0)), V((-math.sin(rz), math.cos(rz), 0)); at_sq = lambda i, j, z=.0125: tuple(B0 + ex * ((i - 3.5) * q) + ey * ((j - 3.5) * q) + V((0, 0, z)))
    Q.rb('cbb', tuple(B0 + V((0, 0, .006))), (q * 8.9, q * 8.9, .012), mat('cbm', (.11, .052, .026), .40), .003, 3, (0, 0, rz)); [box('cbs', at_sq(i, j, .0122), (q, q, .0005), (lt if (i + j) % 2 else dk), 0, (0, 0, rz)) for i in range(8) for j in range(8)]
    men = dict(l=[('k', 7, 1), ('r', 7, 2), ('p', 6, 0), ('p', 6, 1), ('p', 5, 2), ('n', 4, 3), ('p', 4, 4), ('q', 5, 4), ('p', 6, 6), ('r', 7, 5)], d=[('k', 1, 7), ('r', 3, 7), ('p', 0, 6), ('p', 1, 6), ('p', 2, 5), ('b', 3, 5), ('p', 3, 3), ('q', 2, 3), ('p', 5, 6), ('r', 5, 7)]); [chessman(k, at_sq(i, j), lt if c == 'l' else dk) for c in 'ld' for k, i, j in men[c] if (k, i, j) != ('n', 4, 3)]; [chessman(k, T(-.12 + .032 * i, .30 - .02 * (i % 2), .7605), dk) for i, k in enumerate('ppbn')]; [chessman(k, T(.56, .02 + .034 * i, .7605), lt) for i, k in enumerate('pppb')]
    A, B = V(at_sq(4, 3)), V(at_sq(2, 4)); col = [knitpile(k) for k in range(5)]; folded(T(-.44, -.02, .76), 7, .27, .22, col, .1, seed=1); sh = SEAT + .155 - bots.STAND
    def act(p):                                                                      # it has thought long enough: reaches, lifts the knight, sets it down, sits back
        g = ease(min(1, p / .22)); m = ease(min(1, max(0, (p - .30) / .34))); bk = ease(min(1, max(0, (p - .74) / .24))); N = A.lerp(B, m) + V((0, 0, .055 * math.sin(math.pi * m))); restp = V((1.80, 1.93, .800)); hp = N + V((.012, .004, .052)); P = restp.lerp(hp, g) if p < .30 else hp.lerp(restp, bk); P = P + V((0, 0, .05 * math.sin(math.pi * (g if p < .30 else bk)) * (1 if 0 < (g if p < .30 else bk) < 1 else 0)))
        def props():
            chessman('n', tuple(N), lt); reach = g * (1 - bk)
            bots.bot('C', (2.075, 1.775), 92, hips=(0, 0, sh), tilt=2 + 4 * reach, bend=10 + 10 * reach, twist=-6 * reach, head=(17 - 5 * reach, -3), R=(P, (-.90, -.12, -.42), (-.40, 0, -.90), 38 + 8 * reach, 58), L=(D_(1.845, 1.600, .795), (-.80, .45, -.10), (0, 0, -1), 14), elL=(.80, -.1, -.45), elR=(-.80, -.1, -.40), footL=(.11, .34), footR=(-.11, .28), sit=True, apron=False)
            bots.bot('G', (1.225, 2.300), 178, hips=(0, 0, sh), tilt=6, bend=22 - 3 * bk, head=(10 + 4 * m - 7 * bk, -4 + 5 * m), L=(D_(1.440, 1.900, .795), (-.35, -.93, -.06), (0, 0, -1), 12), R=(D_(1.045, 1.890, .795), (.80, -.60, -.06), (0, 0, -1), 16), elL=(.85, .2, -.35), elR=(-.85, .2, -.35), footL=(.11, .30), footR=(-.11, .34), sit=True, shut=.9 if .52 < p < .60 else 0)
        return dict(props=props)
    return act
