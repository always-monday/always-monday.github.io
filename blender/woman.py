"""Builds the two clothed figures. Needs the MPFB extension enabled.
ERA=1900 blender -b -P woman.py -- assets/woman_1900.blend      (and the same with 1935)
Body parts hidden by clothes are deleted; what remains is head, forearms and hands."""
import bpy, bmesh, sys, os, math
from mathutils import Vector, Matrix, noise
HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
import addon_utils; addon_utils.enable("bl_ext.blender_org.mpfb", default_set=False)
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
from bl_ext.blender_org.mpfb.services.targetservice import TargetService

ERA_ = os.environ.get('ERA', '1900')                                                    # two women: a worn forty-five in 1900, a rounder thirty-five in 1935
MAN = ERA_ == '2026m'; KID = ERA_ == '2021k'; NEWER = ERA_ in ('1970', '2026', '2026m', '2021k'); JEANS = ERA_[:4] == '2026' or KID; HK = 1.25 if KID else 1.        # HK: a child's head is a quarter larger for its height. 
#         # KID: nine years old, a jumper and jeans like everybody else
LOOK = {'1970': dict(age=.52, weight=.52, t={'cheek/?-cheek-bones-incr': .35, 'nose/nose-scale-vert-decr': .15, 'chin/chin-width-decr': .25, 'mouth/mouth-lowerlip-volume-incr': .25, 'eyes/?-eye-bag-incr': .15, 'mouth/mouth-laugh-lines-in': .15}), '2026': dict(age=.49, weight=.50, t={'cheek/?-cheek-volume-incr': .15, 'chin/chin-height-decr': .10, 'nose/nose-point-up': .20, 'mouth/mouth-scale-horiz-incr': .20, 'eyes/?-eye-bag-incr': .20}), '2026m': dict(age=.52, weight=.52, t={}), '2021k': dict(age=.165, weight=.50, t={'cheek/?-cheek-volume-incr': .35, 'nose/nose-point-up': .20, 'expression/units/caucasian/eyebrows-left-inner-up': .55, 'expression/units/caucasian/eyebrows-right-inner-up': .55, 'expression/units/caucasian/eye-left-closure': .22, 'expression/units/caucasian/eye-right-closure': .22})}.get(ERA_) or (dict(age=.70, weight=.55, t={'cheek/?-cheek-volume-decr': .55, 'cheek/?-cheek-inner-decr': .45, 'cheek/?-cheek-bones-incr': .30, 'eyes/?-eye-bag-incr': .60, 'eyes/?-eye-bag-out': .3, 'mouth/mouth-angles-down': .45, 'mouth/mouth-laugh-lines-in': .55, 'mouth/mouth-upperlip-volume-decr': .5, 'nose/nose-hump-incr': .35, 'chin/chin-prominent-incr': .25, 'forehead/forehead-temple-decr': .4}) if ERA_ == '1900' else \
       dict(age=.55, weight=.62, t={'cheek/?-cheek-volume-incr': .40, 'nose/nose-curve-concave': .45, 'nose/nose-scale-vert-decr': .35, 'nose/nose-point-up': .35, 'chin/chin-width-incr': .35, 'chin/chin-height-decr': .30, 'mouth/mouth-lowerlip-volume-incr': .25, 'mouth/mouth-scale-horiz-incr': .25, 'eyes/?-eye-bag-incr': .30, 'mouth/mouth-laugh-lines-in': .30, 'head/head-round': .12}))
d = TargetService.get_default_macro_info_dict(); d.update(gender=1.0 if MAN else .5 if KID else 0.0, age=LOOK['age'], muscle=.52, weight=LOOK['weight'], height=.50 if MAN else .44 if NEWER else .42, proportions=.5, cupsize=.55, firmness=.45); d['race'].update(asian=0., caucasian=1., african=0.)
base = HumanService.create_human(mask_helpers=False, detailed_helpers=True, extra_vertex_groups=True, feet_on_ground=True, scale=.1, macro_detail_dict=d)
import bl_ext.blender_org.mpfb as _mp
for k, w_ in LOOK['t'].items():
    for k_ in ({k.replace('?', q) for q in 'lr'}):
        f_ = os.path.join(os.path.dirname(_mp.__file__), 'data', 'targets', k_ + '.target.gz')
        if os.path.exists(f_): TargetService.load_target(base, f_, weight=w_, name=os.path.basename(k_))
        else: print('NO TARGET', k_)
rig = HumanService.add_builtin_rig(base, "game_engine"); rig.name = 'rig'
# eyes, brows and lashes are fitted while the figure still has its shape keys
FACE = os.path.join(HERE, 'assets', 'face'); face = {}
for n, f, kind in (('eyes', 'high-poly/high-poly.mhclo', 'Eyes'), ('brows', 'eyebrow010/eyebrow010.mhclo', 'Eyebrows'), ('lashes', 'eyelashes01/eyelashes01.mhclo', 'Eyelashes')):
    o = HumanService.add_mhclo_asset(os.path.join(FACE, f), base, asset_type=kind, subdiv_levels=0, material_type='MAKESKIN'); bpy.context.view_layer.update(); fm = o.matrix_world.copy(); face[n] = (o, fm)
# the body shape lives in shape keys: bake the mix into the mesh so every measurement below sees the real figure
if base.data.shape_keys:
    base.shape_key_add(name='mix', from_mix=True); co = [k.co.copy() for k in base.data.shape_keys.key_blocks['mix'].data]; base.shape_key_clear()
    for v, c in zip(base.data.vertices, co): v.co = c
bpy.context.view_layer.update(); mw = base.matrix_world.copy(); base.parent = None; base.data.transform(mw); base.matrix_world.identity(); rw = rig.matrix_world.copy(); rig.data.transform(rw); KS = 1.
if KID:                                                                                  # worked on at the size of a grown-up, so that every measure below holds; the figure is set back to its own size when it is used
    bi = {g.index for g in base.vertex_groups if g.name == 'body'}; HT = max(v.co.z for v in base.data.vertices if any(g.group in bi for g in v.groups)); KS = 1.66 / HT; base.data.transform(Matrix.Scale(KS, 4)); rig.data.transform(Matrix.Scale(KS, 4)); print('KID', round(HT, 3))
rig['k'] = (1.33 / 1.66) if KID else 1.;                     # nine years old: 1.33 m rig.matrix_world.identity(); bpy.context.view_layer.update()
for n, (o, fm) in face.items():
    o.parent = None; o.data.transform(Matrix.Scale(KS, 4) @ fm); o.matrix_world.identity(); o.name = n; o.data.materials.clear(); o.modifiers.clear(); o.vertex_groups.clear(); g = o.vertex_groups.new(name='head'); g.add(range(len(o.data.vertices)), 1, 'REPLACE'); m = o.modifiers.new('Armature', 'ARMATURE'); m.object = rig
    for q in o.data.polygons: q.use_smooth = True
for sg in (1, -1):                                                                      # she looks at her work, not up from under her brows
    ev = [v for v in face['eyes'][0].data.vertices if v.co.x * sg > 0]; c_ = Vector([(max(v.co[k] for v in ev) + min(v.co[k] for v in ev)) / 2 for k in range(3)]); R_ = Matrix.Rotation(math.radians(15), 3, 'X')
    for v in ev: v.co = c_ + R_ @ (v.co - c_)
vg = {g.name: g.index for g in base.vertex_groups}
W = [{g.group: g.weight for g in v.groups} for v in base.data.vertices]; P = [v.co.copy() for v in base.data.vertices]
inb = lambda i, n: W[i].get(vg[n], 0) > 0 if n in vg else False
bones = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in rig.data.bones}; print('BONES', list(bones))

def part(name, keep, push=0.0, smooth=0, extra=None):
    """Copy of the base mesh limited to vertices where keep(i) is true, pushed out along its normals."""
    o = base.copy(); o.data = base.data.copy(); o.name = name; bpy.context.scene.collection.objects.link(o); o.data.materials.clear()
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); K = [keep(i) for i in range(len(P))]
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not K[v.index]], context='VERTS'); bm.normal_update()
    if smooth:
        for _ in range(smooth): bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        bm.normal_update()
    N = {v: v.normal.copy() for v in bm.verts}
    for v in bm.verts: v.co += N[v] * (push(v.co) if callable(push) else push)
    if extra: extra(bm)
    bm.to_mesh(o.data); bm.free()
    for p in o.data.polygons: p.use_smooth = True
    for m in list(o.modifiers):
        if m.type != 'ARMATURE': o.modifiers.remove(m)
    return o

head_z = bones['head'][0].z; neck_z = bones['neck_01'][0].z; elbow_x = abs(bones['lowerarm_l'][0].x); wrist_x = abs(bones['hand_l'][0].x); waist_z = bones['spine_02'][0].z + .015; hip_z = bones['thigh_l'][0].z; knee_z = bones['calf_l'][0].z
armw = lambda i, *names: sum(W[i].get(vg[n], 0) for n in names if n in vg)
ARM = [f'{b}_{s}' for s in 'lr' for b in ('lowerarm', 'hand', 'thumb_01', 'thumb_02', 'thumb_03', 'index_01', 'index_02', 'index_03', 'middle_01', 'middle_02', 'middle_03', 'ring_01', 'ring_02', 'ring_03', 'pinky_01', 'pinky_02', 'pinky_03')]
isbody = lambda i: inb(i, 'body')
skin = part('skin', lambda i: isbody(i) and (P[i].z > neck_z - .035 and abs(P[i].x) < .11 or abs(P[i].x) > elbow_x - .035 and P[i].z > waist_z - .40))
hem_z = waist_z - .105                                                                 # where the jumper ends; the jeans go on under it, well inside
def leg_(co):                                                                           # straight-legged jeans: close at the seat, standing away from the calf
    in_ = min(1, max(0, (co.z - hem_z + .012) / .030)); in_ = in_ * in_ * (3 - 2 * in_)
    k = min(1, max(0, (knee_z + .10 - co.z) / .30)); low_ = math.exp(-((co.z - .125) / .045) ** 2); return -.022 * in_ + (.0155 if MAN else .0095) + (.021 if MAN else .017) * k + .0050 * low_ * math.sin(co.z * 170 + 3 * noise.noise(co * 9)) + .0035 * noise.noise(co * 14) * (1 if co.z < hip_z else .3) + .0045 * max(0, noise.noise(Vector((co.x * 8, co.y * 8, co.z * 38)))) * math.exp(-((co.z - knee_z) / .10) ** 2)
legs = part('legs', lambda i: inb(i, 'helper-tights') and P[i].z < hem_z + .070 and P[i].z > .075 and abs(P[i].x) < .30, leg_, smooth=2, extra=lambda bm: bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True, smooth=.5)) if JEANS else part('legs', lambda i: isbody(i) and P[i].z < knee_z + (.20 if NEWER else .06) and P[i].z > .05, .004)
if JEANS:                                                                                # cut and sewn, not poured on: a tube from the seat down, no cleft, creases where cloth has nowhere to go
    Lv = legs.data.vertices; crotch = min(v.co.z for v in Lv if abs(v.co.x) < .012 and v.co.z > knee_z + .10); lo_ = min(v.co.z for v in Lv); hi_ = max(v.co.z for v in Lv); print('CROTCH', round(crotch, 3), 'knee', round(knee_z, 3), 'top', round(hi_, 3))
    zs, xs, ys = [], [], []
    for k in range(24):
        z = lo_ + .03 + (crotch - .03 - lo_ - .03) * k / 23; q = [v.co for v in Lv if v.co.x > 0 and abs(v.co.z - z) < .010]
        if len(q) > 5: zs.append(z); xs.append((min(p.x for p in q) + max(p.x for p in q)) / 2); ys.append((min(p.y for p in q) + max(p.y for p in q)) / 2)
    import numpy as np
    fx, fy = np.polyfit(zs, xs, 2), np.polyfit(zs, ys, 3); cx = lambda z: float(np.polyval(fx, min(z, crotch))); cy_ = lambda z: float(np.polyval(fy, min(z, crotch - .02)))
    RK, RH = (.086, .083) if MAN else (.077, .073); env_ = {}
    for v in Lv:
        if v.co.y > 0 and .035 < abs(v.co.x) < .075 and v.co.z > crotch: b_ = round(v.co.z / .012); env_[b_] = max(env_.get(b_, -1), v.co.y)
    for v in Lv:
        p = v.co; s_ = 1 if p.x > 0 else -1
        if p.z > crotch - .004:                                                           # over the seat the cloth spans what is under it
            e_ = [env_[b] for b in (round(p.z / .012) + j for j in (-1, 0, 1)) if b in env_]
            if e_ and p.y > 0 and abs(p.x) < .060: k = 1 - abs(p.x) / .060; k = k * k * (3 - 2 * k); p.y = max(p.y, p.y + (sum(e_) / len(e_) - .0035 - p.y) * k * min(1, (hi_ - .05 - p.z) / .04 if p.z > hi_ - .09 else 1))
            continue
        k = min(1, (crotch - p.z) / .20); k = k * k * (3 - 2 * k); c_ = Vector((s_ * cx(p.z), cy_(p.z), p.z)); d = p - c_; r = d.length or 1e-6; R_ = RH + (RK - RH) * min(1, max(0, (p.z - lo_) / (knee_z - lo_))) + .010 * max(0, (p.z - knee_z) / (crotch - knee_z)); an = math.atan2(d.y, d.x * s_)
        f1 = noise.noise(Vector((an * .8 + s_ * 5, p.z * 13 + math.sin(an) * .9, 3))); f2 = noise.noise(Vector((an * 1.1, p.z * 27 + math.cos(an + 1) * 1.6, 9 + s_))); kn = math.exp(-((p.z - knee_z + .01) / .075) ** 2) * max(0, math.sin(an)) + .5 * math.exp(-((p.z - crotch + .05) / .06) ** 2); an_ = math.exp(-((p.z - lo_ - .045) / .060) ** 2)
        new = r + (max(R_, r * .55 + R_ * .45) - r) * .85 * k + (.0055 * f1 + .0035 * f2) * (.45 + 1.1 * kn + 1.5 * an_) * k; p.x, p.y = c_.x + d.x / r * new, c_.y + d.y / r * new
        if p.x * s_ < .004: p.x = s_ * .004
    rig['jean'] = [float(q) for q in (hi_, crotch, knee_z, lo_, *fx, *fy)]
    if MAN:                                                                              # a belt over the edge of the tucked shirt
        from mathutils.bvhtree import BVHTree as _BT
        b_ = bmesh.new(); b_.from_mesh(legs.data); t_ = _BT.FromBMesh(b_); nb = 96; zb = hi_ - .030; q = [v.co for v in Lv if abs(v.co.z - zb) < .012]; c0 = Vector((0, (min(p.y for p in q) + max(p.y for p in q)) / 2, 0)); rr = []
        for k in range(nb):
            a_ = 2 * math.pi * k / nb; dr = Vector((math.cos(a_), math.sin(a_), 0)); h_ = [t_.ray_cast(c0 + Vector((0, 0, z)) + dr * .4, -dr, .4) for z in (zb - .014, zb - .006, zb, zb + .006)]; rr.append(max([(h[0] - c0 - Vector((0, 0, h[0].z))).length for h in h_ if h[0]] or [0]))
        rr = [max(rr[(k + j) % nb] for j in range(-2, 3)) for k in range(nb)]; rr = [sum(rr[(k + j) % nb] for j in range(-4, 5)) / 9 for k in range(nb)]; VB = []
        for o_, z_ in ((.0010, -.0170), (.0050, -.0165), (.0056, 0), (.0050, .0165), (.0010, .0170)):
            for k in range(nb): a_ = 2 * math.pi * k / nb; VB.append((c0.x + math.cos(a_) * (rr[k] + o_), c0.y + math.sin(a_) * (rr[k] + o_), zb + z_))
        me = bpy.data.meshes.new('belt'); me.from_pydata(VB, [], [(j * nb + i, j * nb + (i + 1) % nb, (j + 1) * nb + (i + 1) % nb, (j + 1) * nb + i) for j in range(4) for i in range(nb)]); belt = bpy.data.objects.new('belt', me); bpy.context.scene.collection.objects.link(belt); [setattr(q, 'use_smooth', True) for q in me.polygons]
        from mathutils.kdtree import KDTree as _KD
        kl = _KD(len(Lv)); [kl.insert(q.co, q.index) for q in Lv]; kl.balance(); gn = {g_.index: g_.name for g_ in legs.vertex_groups if g_.name in bones}
        for i, q in enumerate(belt.data.vertices):
            W_ = {}
            for c_, j_, d_ in kl.find_n(q.co, 14):
                for g_ in Lv[j_].groups:
                    if g_.group in gn: W_[gn[g_.group]] = W_.get(gn[g_.group], 0) + g_.weight / (.01 + d_)
            for n_, w_ in W_.items(): (belt.vertex_groups.get(n_) or belt.vertex_groups.new(name=n_)).add([i], w_ / sum(W_.values()), 'REPLACE')
        m = belt.modifiers.new('Armature', 'ARMATURE'); m.object = rig; b_.free(); print('BELT r', round(min(rr), 3), round(max(rr), 3))
def shoe(sd):
    """A last drawn round the foot: closed toe, firm sides, a welt, a sole and a low heel."""
    F = [P[i] for i in range(len(P)) if isbody(i) and P[i].z < .115 and P[i].x * (1 if sd == 'l' else -1) > 0]; y0, y1 = min(p.y for p in F), max(p.y for p in F); L_ = y1 - y0; nu, rows, V, FF = 40, [], [], []; NS = 34; gz = min(p.z for p in F)
    def slab(y): q = [p for p in F if abs(p.y - y) < .011]; return (min(p.x for p in q), max(p.x for p in q), max(p.z for p in q)) if len(q) > 3 else None
    raw = [slab(y0 + L_ * k / (NS - 1)) for k in range(NS)]; ok = [k for k, r in enumerate(raw) if r]; raw = [raw[k] or raw[min(ok, key=lambda j: abs(j - k))] for k in range(NS)]
    sm = lambda j: [sum(raw[min(NS - 1, max(0, k + d))][j] * w for d, w in ((-3, 1), (-2, 2), (-1, 3), (0, 4), (1, 3), (2, 2), (3, 1))) / 16 for k in range(NS)]; X0, X1, ZT = sm(0), sm(1), sm(2); WM = max((b - a) / 2 for a, b in zip(X0, X1)); toe = lambda t: max(0, 1 - t / .36)                      # a roomy round toe, not the shape of bare toes
    for k in range(NS):                                                                 # -Y is the toe
        t = k / (NS - 1); end = min(1, math.sqrt(max(0, min(t, 1 - t)) / (.16 if t < .5 else .07))); w = max(.004, (((X1[k] - X0[k]) / 2 + .0045) * (1 - toe(t)) + WM * .94 * toe(t)) * (.34 + .66 * end)); cx = (X0[k] + X1[k]) / 2; top_ = gz + max(.046, min(ZT[k] - gz + .004, .105)) * (.60 + .40 * end); lift = .0035 * max(0, 1 - t / .22) ** 2; heel = .016 if t > .70 else 0; y = y0 - .008 + (L_ + .014) * t; row = []
        for i in range(nu):
            a = 2 * math.pi * i / nu; c, s_ = math.cos(a), math.sin(a); sole = .022 + lift; z = gz + sole + (top_ - gz - sole) * max(0, s_) ** .85 if s_ >= 0 else gz + sole - .0001; row.append((cx + w * math.copysign(abs(c) ** .82, c), y, z))
        rows.append(row)
    V = [v for r in rows for v in r]; FF = [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for j in range(NS - 1) for i in range(nu)] + [tuple(range(nu)), tuple(range((NS - 1) * nu, NS * nu))[::-1]]
    def plate(k0, k1, out, za, zb):                                                     # sole and heel follow the outline
        ks = list(range(k0, k1)); o_ = []
        for k in ks: r = rows[k]; o_.append((min(v[0] for v in r) - out, r[0][1]))
        for k in ks[::-1]: r = rows[k]; o_.append((max(v[0] for v in r) + out, r[0][1]))
        b0 = len(V); n = len(o_); li = lambda y: .0035 * max(0, 1 - (y - y0) / L_ / .22) ** 2; V.extend((x, y, gz + za + li(y)) for x, y in o_); V.extend((x, y, gz + zb + li(y)) for x, y in o_); FF.extend((b0 + i, b0 + (i + 1) % n, b0 + n + (i + 1) % n, b0 + n + i) for i in range(n)); FF.extend([tuple(range(b0, b0 + n))[::-1], tuple(range(b0 + n, b0 + 2 * n))])
    plate(0, NS, .0035, .012, .0225); plate(int(NS * .70), NS, .001, -.004, .012)
    return V, FF
VV, FF = [], []; nL = 0
for sd in 'lr':
    v_, f_ = shoe(sd); k_ = len(VV); VV += v_; FF += [tuple(i + k_ for i in f) for f in f_]; nL = nL or len(VV)
me = bpy.data.meshes.new('shoes'); me.from_pydata(VV, [], FF); shoes = bpy.data.objects.new('shoes', me); bpy.context.scene.collection.objects.link(shoes); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
for sd, r_ in (('l', range(nL)), ('r', range(nL, len(VV)))):
    fo, ba = shoes.vertex_groups.new(name='foot_' + sd), shoes.vertex_groups.new(name='ball_' + sd); by = bones['ball_' + sd][0].y
    for i in r_: w_ = min(1, max(0, (by + .012 - VV[i][1]) / .024)); ba.add([i], w_, 'REPLACE'); fo.add([i], 1 - w_, 'REPLACE')
m = shoes.modifiers.new('Armature', 'ARMATURE'); m.object = rig; me.set_sharp_from_angle(angle=math.radians(48)); [setattr(q, 'use_smooth', True) for q in me.polygons]

def wrinkle(amp, f, seed):
    return lambda co: amp[0] + amp[1] * (noise.noise(Vector((co.x * f, co.y * f, co.z * f * .7)) + Vector((seed, 0, 0))) + .6 * noise.noise(co * f * 2.3 + Vector((0, seed, 0))))
# blouse: neck to just above the elbow, cuffs rolled
cuff = wrist_x - .035 if KID else elbow_x + .045; tuck = waist_z - .105 if JEANS else waist_z                       # tucked into a waistband, or a jumper pulled down over the jeans
worn = lambda i: inb(i, 'helper-tights') and P[i].z > tuck - .06 and (abs(P[i].x) > .085 or P[i].z < neck_z + .028) and abs(P[i].x) < cuff
def loose(co):
    """How far the cotton stands off: nothing at collar, waistband and cuff, most over the back, the blouson and the upper sleeve."""
    w = min(1, max(0, (co.z - tuck) / .07)); c = min(1, max(0, (cuff - abs(co.x)) / .06)); n_ = 1 - max(min(1, max(0, (co.z - neck_z + .02) / .05)) * (abs(co.x) < .10), min(1, max(0, (co.z - neck_z + .075) / .05)) * min(1, max(0, (.165 - abs(co.x)) / .05))); return (.011 if JEANS else .006) + (.020 if NEWER else .027) * w * c * n_
def garment(bm):
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True, smooth=.6)
blouse = part('blouse', worn, loose, smooth=6, extra=garment); g = blouse.vertex_groups.new(name='pinb'); edge = set()
for e in blouse.data.edges: pass
cnt = {}
for f in blouse.data.polygons:
    for k in f.edge_keys: cnt[k] = cnt.get(k, 0) + 1
for k, c in cnt.items():
    if c == 1: edge.update(k)
bv = [blouse.data.vertices[i].co.copy() for i in edge]
from mathutils.kdtree import KDTree
kd = KDTree(len(bv)); [kd.insert(c, i) for i, c in enumerate(bv)]; kd.balance()
for v in blouse.data.vertices:
    d_ = kd.find(v.co)[2]; w = 1 if (v.co.z > neck_z - .035 and abs(v.co.x) < .09 and d_ < .034) else max(0, 1 - max(0, d_ - .022) / .035) if (v.co.z > neck_z - .085 and abs(v.co.x) < .15) else max(0, 1 - max(0, d_ - .006) / .010) if v.co.z > tuck + .02 else (1 if v.co.z < tuck + .004 else max(0, 1 - (v.co.z - tuck - .004) / .016))
    if w > .02: g.add([v.index], w, 'REPLACE')
yoke = part('yoke', lambda i: isbody(i) and P[i].z > neck_z - .150 and P[i].z < neck_z + .020 and abs(P[i].x) < .165, .0075, smooth=2)      # the lining that shows where the neck of the blouse stands away
torso = part('torso', lambda i: inb(i, 'helper-tights') and P[i].z > tuck - .14 and (abs(P[i].x) > .085 or P[i].z < neck_z + .045) and abs(P[i].x) < cuff + .03, -.001, smooth=2)
from mathutils.bvhtree import BVHTree
_b = bmesh.new(); _b.from_mesh(skin.data); _t = BVHTree.FromBMesh(_b); ax_ = (bones['neck_01'][1] - bones['neck_01'][0]).normalized(); ax_ = (ax_ + Vector((0, .10, .25))).normalized(); nc = bones['neck_01'][0] + ax_ * .030; e1 = Vector((1, 0, 0)); e2 = ax_.cross(e1).normalized(); nn = 64; VV = []; prof = [(-.030, .019), (-.022, .0170), (-.012, .0115), (-.004, .0075), (.008, .0062), (.022, .0066), (.0265, .0070), (.0275, .0056), (.024, .0040), (.008, .0036)]; prof = [(-.062, .030), (-.048, .0275), (-.034, .024), (-.026, .0225), (-.014, .0150), (-.002, .0105), (.010, .0100), (.024, .0112), (.036, .0118), (.042, .0104), (.040, .0070), (.026, .0050), (.004, .0046)] if ERA_ == '1970' else [(-.036, .022), (-.029, .0215), (-.021, .0190), (-.014, .0165), (-.0085, .0150), (-.0065, .0125), (-.010, .0090), (-.020, .0080)] if JEANS else prof     # a stand collar cut to her neck, over the edge of the blouse
rad_ = []
for k_ in range(nn):
    t_ = 2 * math.pi * k_ / nn; dr = e1 * math.cos(t_) + e2 * math.sin(t_); r_ = [h[3] for h in (_t.ray_cast(nc + ax_ * z_, dr, .2) for z_ in (-.012, 0, .012, .024)) if h[0]]; rad_.append(max(r_) if r_ else .06)
rad_ = [sum(rad_[(k_ + j) % nn] for j in range(-2, 3)) / 5 for k_ in range(nn)]; print('NECK r', round(min(rad_), 3), round(max(rad_), 3))
for z_, o_ in prof:
    for k_ in range(nn): t_ = 2 * math.pi * k_ / nn; dr = e1 * math.cos(t_) + e2 * math.sin(t_); VV.append(nc + ax_ * (z_ + .0012 * noise.noise(Vector((math.cos(t_) * 2, math.sin(t_) * 2, 7)))) + dr * (rad_[k_] + o_ + .0010 * noise.noise(Vector((math.cos(t_) * 3, math.sin(t_) * 3, z_ * 60)))))
me_ = bpy.data.meshes.new('collar'); me_.from_pydata(VV, [], [(j * nn + i, j * nn + (i + 1) % nn, (j + 1) * nn + (i + 1) % nn, (j + 1) * nn + i) for j in range(len(prof) - 1) for i in range(nn)]); t = bpy.data.objects.new('collar', me_); bpy.context.scene.collection.objects.link(t); ga, gb = t.vertex_groups.new(name='spine_03'), t.vertex_groups.new(name='neck_01')
for i, v in enumerate(t.data.vertices): w_ = min(1, max(0, (prof[i // nn][0] + .030) / .045)); w_ = .85 * w_; gb.add([i], w_, 'REPLACE'); ga.add([i], 1 - w_, 'REPLACE')
if JEANS:                                                                                # a knitted neckband lies on the jumper and goes where the jumper goes
    b_ = bmesh.new(); b_.from_mesh(blouse.data); b_.normal_update(); bt_ = BVHTree.FromBMesh(b_); k_b = KDTree(len(blouse.data.vertices)); [k_b.insert(q.co, q.index) for q in blouse.data.vertices]; k_b.balance(); gn = {g_.index: g_.name for g_ in blouse.vertex_groups if g_.name in bones}
    for i, v in enumerate(t.data.vertices):
        h_ = bt_.find_nearest(v.co); d_ = (v.co - h_[0]).dot(h_[1]) if h_[0] else 0; lim = (.0030, .0036, .0044, .0050, .0052, .0046, .0030, .0010)[i // nn]
        if h_[0] and lim < d_ < .030 and v.co.y < bones['neck_01'][0].y: v.co -= h_[1] * (d_ - lim)
        W_ = {}
        for c_, j_, _d in k_b.find_n(v.co, 8):
            for g_ in blouse.data.vertices[j_].groups:
                if g_.group in gn: W_[gn[g_.group]] = W_.get(gn[g_.group], 0) + g_.weight / (.004 + _d)
        s_w = sum(W_.values())
        for g_ in t.vertex_groups: g_.remove([i])
        for n_, w_ in W_.items(): (t.vertex_groups.get(n_) or t.vertex_groups.new(name=n_)).add([i], w_ / s_w, 'REPLACE')
    b_.free()
if ERA_ == '1935':                                                                       # by then a soft flat collar, lying on the blouse and open at the throat
    bpy.context.view_layer.update(); bb = bmesh.new(); bb.from_mesh(blouse.data); bt = BVHTree.FromBMesh(bb); VV, WW = [], []; S_ = (.10, .28, .50, .75, .93, 1.0)
    for z_, o_ in ((-.016, .0035), (.002, .0040), (.0095, .0062), (.0105, .0090)):
        for k_ in range(nn): t_ = 2 * math.pi * k_ / nn; dr = e1 * math.cos(t_) + e2 * math.sin(t_); fr = max(0, -math.sin(t_)) ** 6; VV.append(nc + ax_ * (z_ - .010 * fr) + dr * (rad_[k_] + o_)); WW.append(.75)
    for s_ in S_ + (.98, .5):
        back = s_ != S_[-1] and len(VV) >= (4 + len(S_)) * nn
        for k_ in range(nn):
            t_ = 2 * math.pi * k_ / nn; dr = e1 * math.cos(t_) + e2 * math.sin(t_); off = abs(((math.degrees(t_) - 270 + 180) % 360) - 180); L_ = (.044 + .020 * math.exp(-((off - 24) / 14) ** 2)) * min(1, max(.06, (off - 3) / 13)); fr = max(0, -math.sin(t_)) ** 6
            q_ = nc + ax_ * (.004 - .010 * fr) + dr * (rad_[k_] + .009 + s_ * L_) - Vector((0, 0, s_ * L_ * .55)); loc, no, _i, _d = bt.find_nearest(q_); VV.append(loc + no * ((.0012 if back else .0062 - .0030 * s_) + .0008 * noise.noise(q_ * 60))); WW.append(.60 * (1 - s_) ** 1.5)
    rows_ = len(VV) // nn; me_ = bpy.data.meshes.new('collar'); me_.from_pydata(VV, [], [(j * nn + i, j * nn + (i + 1) % nn, (j + 1) * nn + (i + 1) % nn, (j + 1) * nn + i) for j in range(rows_ - 1) for i in range(nn)]); t.data = me_; bb.free()
    for g_ in list(t.vertex_groups): t.vertex_groups.remove(g_)
    ga, gb = t.vertex_groups.new(name='spine_03'), t.vertex_groups.new(name='neck_01')
    for i, w_ in enumerate(WW): gb.add([i], w_, 'REPLACE'); ga.add([i], 1 - w_, 'REPLACE')
m = t.modifiers.new('Armature', 'ARMATURE'); m.object = rig; _b.free(); [setattr(p, 'use_smooth', True) for p in t.data.polygons]
for s in 'lr':   # rolled cuff
    a, b = bones['lowerarm_' + s]; dirn = (b - a).normalized(); R_ = dirn.to_track_quat('Z', 'Y').to_matrix(); nn, prof = 40, [(.0405, -.026), (.049, -.027), (.0515, -.018), (.050, -.008), (.0525, -.004), (.054, .006), (.0520, .012), (.0535, .017), (.052, .026), (.046, .028), (.0395, .020)]; VV = []
    for r_, z_ in prof:
        for k_ in range(nn): t_ = 2 * math.pi * k_ / nn; q_ = Vector((math.cos(t_), math.sin(t_), z_ * 30)); rr = r_ + .0035 * noise.noise(q_ * 1.6 + Vector((a.x * 9, 0, 0))) + .0012 * noise.noise(q_ * 5); VV.append(a + dirn * .030 + R_ @ Vector((rr * math.cos(t_), rr * math.sin(t_), z_ + .004 * noise.noise(q_ * 1.2 + Vector((3, 1, 0))))))
    me_ = bpy.data.meshes.new('cuff'); me_.from_pydata(VV, [], [(j * nn + i, j * nn + (i + 1) % nn, (j + 1) * nn + (i + 1) % nn, (j + 1) * nn + i) for j in range(len(prof) - 1) for i in range(nn)]); t = bpy.data.objects.new('cuff_' + s, me_); bpy.context.scene.collection.objects.link(t); bpy.context.view_layer.update(); t.data.transform(t.matrix_world); t.matrix_world.identity(); t.matrix_basis.identity(); g = t.vertex_groups.new(name='lowerarm_' + s); g.add(range(len(t.data.vertices)), 1, 'REPLACE'); m = t.modifiers.new('Armature', 'ARMATURE'); m.object = rig
    for p in t.data.polygons: p.use_smooth = True
# hair: a cap grown from the scalp, and a bun
hb = [P[i] for i in range(len(P)) if isbody(i) and P[i].z > head_z]; top = max(p.z for p in hb); cy = sum(p.y for p in hb) / len(hb); front = min(p.y for p in hb); back = max(p.y for p in hb); hh = top - head_z
def hairline(p):
    """Height above which hair grows, as a curve running back from the forehead: high at the temple, down in front of the ear, over it, down to the nape."""
    t = (p.y - front) / (back - front); e = min(1, abs(p.x) / (.07 * HK)); K = [(.0, .027), (.13, .030), (.24, .037), (.32, .050), (.38, .080), (.43, .106), (.475, .104), (.52, .090), (.62, .092), (.70, .128), (.80, .152), (1.2, .156)]
    for (t0, a0), (t1, a1) in zip(K, K[1:]):
        if t <= t1: f = min(1, max(0, (t - t0) / (t1 - t0))); return top - HK * (a0 + (a1 - a0) * f * f * (3 - 2 * f)) + (.006 * e * e if t < .24 else 0)
    return top - .156 * HK
def scalp(i): return isbody(i) and abs(P[i].x) < .088 * HK and P[i].z > max(hairline(P[i]) - .010, head_z - .012)
def under(co):                                                                          # the cap dips below the skin at the hairline, so no edge shows
    d_ = co.z - hairline(co); return .0005 + .0022 * min(1, max(0, (d_ - .006) / .030)) + .004 * min(1, max(0, (co.z - (top - .040)) / .03))
hair = part('hair', scalp, under, smooth=0); e_ = hair.data.attributes.new('edge', 'FLOAT', 'POINT'); e_.data.foreach_set('value', [v.co.z - hairline(v.co) for v in hair.data.vertices])
ear = [p for p in hb if abs(p.x) > .070]; print('EAR t', [round((f(q.y for q in ear) - front) / (back - front), 3) for f in (min, max)], 'z', [round(top - f(q.z for q in ear), 3) for f in (min, max)], 'back', round(back - front, 3))
def blob(name, c, r, sc, bone, seed=0, amp=.10):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=36, v_segments=22, radius=r)
    for v in bm.verts: a = math.atan2(v.co.x, v.co.z); v.co *= 1 + amp * .2 * math.sin(a * 3 + v.co.y * 60 + seed); v.co = Vector((v.co.x * sc[0], v.co.y * sc[1], v.co.z * sc[2])) + c
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); [setattr(p, 'use_smooth', True) for p in me.polygons]; g = o.vertex_groups.new(name=bone); g.add(range(len(me.vertices)), 1, 'REPLACE'); m = o.modifiers.new('Armature', 'ARMATURE'); m.object = rig; return o
B00, B35 = Vector((0, back + .008, top - .040)), Vector((0, back + .002, top - .128))
if not NEWER: bun00 = blob('bun_1900', B00 + Vector((0, -.006, -.004)), .029, (1, .8, 1), 'head'); bun35 = blob('bun_1935', B35 + Vector((0, -.006, 0)), .029, (1.15, .55, .72), 'head', 2)
from mathutils.bvhtree import BVHTree
import random
def slerp(a, b, t):
    w = a.angle(b, 0); return a.copy() if w < 1e-4 else (a * math.sin((1 - t) * w) + b * math.sin(t * w)) / math.sin(w)
def strands(name, bun, R_, part_x, puff, wave, count, seed):
    """Hair drawn back from a parting to a coil. Roots thin out across the hairline; locks gather and separate; some works loose."""
    rn = random.Random(seed); bm = bmesh.new(); bm.from_mesh(hair.data); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bvh = BVHTree.FromBMesh(bm); sm = bmesh.new(); sm.from_mesh(skin.data); sb = BVHTree.FromBMesh(sm); C = Vector((0, cy + .012, top - .088)); fs = bm.faces[:]; cum, tot = [], 0; G_ = lambda q: Vector((noise.noise(q), noise.noise(q + Vector((9, 0, 0))), noise.noise(q + Vector((0, 9, 0)))))
    for f in fs: tot += f.calc_area(); cum.append(tot)
    import bisect
    def reach(d):
        h = max((q[0] - C).length if q[0] else 0 for q in (bvh.ray_cast(C + d * .4, -d, .4), sb.ray_cast(C + d * .4, -d, .4))); return h or None
    low = name[8:] in ('1935', '1970', '2026'); ear_y = [f(q.y for q in ear) for f in (min, max)]
    lines, rad = [], []; d1 = (bun - C).normalized()
    def add(l, r): lines.append(l); m_ = len(l) - 1; rad.append([r * min(1, .45 + i / m_ * 4) * (1 if i < m_ else .4) for i in range(m_ + 1)])
    while len(lines) < count:
        f = fs[bisect.bisect(cum, rn.random() * tot) % len(fs)]; a, b, c = (v.co for v in f.verts); u, v = rn.random(), rn.random(); (u, v) = (1 - u, 1 - v) if u + v > 1 else (u, v); r0 = a + (b - a) * u + (c - a) * v; edge = r0.z - hairline(r0) + .007 * noise.noise(r0 * 38 + Vector((seed, 0, 4))) + .005 * noise.noise(r0 * 110)      # nobody's hairline is a line
        if low and abs(r0.x) > .066 and top - .150 < r0.z < top - .080 and ear_y[0] - .006 < r0.y < ear_y[1] + .004: continue      # nothing grows on the ear itself
        if edge < .034 and rn.random() > max(0, .06 + .94 * (max(0, edge + .004) / .038) ** 1.25): continue                   # sparse where it starts
        d0 = (r0 - C).normalized(); ang = d0.angle(d1)
        if ang < .22: continue
        fr = min(1, max(0, (cy + .012 - r0.y) / .05)) * min(1, max(0, (r0.z - (top - .075)) / .04)); s_ = 1 if r0.x > part_x else -1; near = math.exp(-((r0.x - part_x) / .034) ** 2) * fr; dm = (slerp(d0, d1, .42) + Vector((s_, .05, -.10)) * (.62 * near + .10 * fr)).normalized()
        k = max(9, int(ang * (17 if wave > .002 else 9))); pts = []; lift = rn.uniform(0, .0045) * (1 if rn.random() < .93 else 1.9); lock = noise.noise(r0 * 55 + Vector((seed, 0, 0))); last = (r0 - C).length; pd = None
        for i in range(k + 1):
            t = i / k; d = slerp(slerp(d0, dm, t), slerp(dm, d1, t), t); h = reach(d); last = h if h else last; w = math.sin(math.pi * min(1, (t * 1.12) ** .85)) if t < .893 else 0; side = d.cross(d1); side = side.normalized() if side.length > 1e-4 else Vector((1, 0, 0)); sl = ang * t * last
            comb = 1 - 2 * abs(noise.noise(r0 * 46 + Vector((0, seed * 3, 0)))); q = C + d * (last + .0012 + lift * w + puff * w * (.34 + .70 * fr) * (1 + .8 * lock + .9 * noise.noise(r0 * 19 + Vector((seed, 5, 0)))) + .0042 * comb * w)
            ph = (q.z + .35 * abs(q.x)) / .0052 + lock * .35 + 5 * q.y; e_ = min(1, t * 4) * min(1, (1 - t) * 4); q += d * (wave * .75 * math.sin(ph) * e_) + side * (wave * s_ * math.cos(ph) * e_)      # waves set across the whole head, crest beside crest
            q += (G_(r0 * 17 + d * 1.6) * .0085 + G_(r0 * 60 + d * 3.0) * .0026) * min(1, t * 3) * min(1, (1 - t) * 3); pts.append(q)
        add(pts, .00020)
    ax = (d1 + Vector((0, .5, .1))).normalized(); U = ax.cross(Vector((1, 0, .02))).normalized(); V_ = ax.cross(U); squash = 1 if name.endswith('1900') else .72             # the coil: one thick lock wound on itself
    def rope(th): g = min(1, max(0, th - 1.5) / 10); return bun + (U * math.cos(th) * squash + V_ * math.sin(th) * (1 if squash == 1 else 1.25)) * (R_ * (1 - .80 * g)) + ax * (-.004 + .022 * g)
    for n_ in range(int(count * .55)):
        th0, L_ = rn.uniform(-1.5, 11), rn.uniform(2.2, 4.5); ph0, rr = rn.uniform(0, 6.283), .0165 * (1 if rn.random() < .8 else rn.uniform(.6, 1.12)); pts = []; m_ = 16
        for i in range(m_ + 1):
            th = max(0, min(11.5, th0 + L_ * i / m_)); c_ = rope(th); tn = (rope(th + .05) - rope(th - .05)).normalized(); e1 = tn.cross(ax).normalized(); e2 = e1.cross(tn); ph1 = ph0 + (th0 + L_ * i / m_) * .55; r1 = rr * (1 - .35 * th / 11.5) * (1 + .10 * noise.noise(c_ * 70)); pts.append(c_ + (e1 * math.cos(ph1) + e2 * math.sin(ph1)) * r1)
        if (pts[0] - pts[-1]).length > .004: add(pts, .00020)
    rim = [r0 for r0 in (f.calc_center_median() for f in fs) if 0 < r0.z - hairline(r0) < .010 and not (low and abs(r0.x) > .066 and ear_y[0] - .006 < r0.y < ear_y[1] + .004)]
    for n_ in range(1500):                                                               # down at the hairline, combed the same way
        r0 = rn.choice(rim) + G_(Vector((n_, 0, 0)) * 3.7) * .013; d = (r0 - C).normalized(); h = reach(d); to = (bun - r0); to = (to - d * to.dot(d)).normalized(); L_ = rn.uniform(.005, .030); base = C + d * (h or (r0 - C).length); add([base + (to + G_(r0 * 40 + d * n_) * .95) * L_ * t + d * (.0006 + .0035 * math.sin(math.pi * t * .8)) for t in (0, .2, .4, .6, .8, 1)], rn.uniform(.00004, .00009))
    for n_ in range(46):                                                                 # what works loose by mid-morning, in wisps of a few hairs: at the temples and the nape
        cand = [rn.choice(rim) for _ in range(4)]; r1 = max(cand, key=lambda q: abs(q.x) + .4 * max(0, q.y - cy)); L1 = rn.uniform(.024, .080); g_ = Vector((rn.gauss(0, .25), rn.gauss(.05, .30), -.55))
        for h_ in range(rn.randint(3, 9)): r0 = r1 + G_(Vector((n_, h_, 1)) * 3.3) * .004; d = (r1 - C).normalized(); L_ = L1 * rn.uniform(.7, 1.1); add([r0 + (d * .55 * t * (1 - .55 * t) + g_ * t * t) * L_ + G_(r1 * 30 + Vector((h_ * .12, 0, t * 1.6 + n_))) * .013 * t for t in [i / 11 for i in range(12)]], .00016)
    for n_ in range(1100):                                                               # the fuzz that stands off combed hair and catches the light
        f = fs[bisect.bisect(cum, rn.random() * tot) % len(fs)]; r0 = f.calc_center_median() + G_(Vector((n_, 3, 0)) * 2.3) * .006; d = (r0 - C).normalized(); h = reach(d); to = bun - r0; to = to - d * to.dot(d)
        if to.length < .02 or not h: continue
        to.normalize(); L_ = rn.uniform(.02, .075); up = rn.uniform(.12, .60); base = C + d * (h + puff * .5 * min(1, max(0, (r0.z - (top - .09)) / .05))); add([base + (to * (1 - .3 * t) + d * up * math.sin(math.pi * min(1, t * 1.1)) + G_(r0 * 25 + Vector((0, n_, t * 1.3))) * .6 * t) * L_ * t for t in [i / 8 for i in range(9)]], .00017)
    cu = bpy.data.hair_curves.new(name); cu.add_curves([len(l) for l in lines]); flat = [x for l in lines for p_ in l for x in p_]; cu.position_data.foreach_set('vector', flat); ra = cu.attributes.get('radius') or cu.attributes.new('radius', 'FLOAT', 'POINT'); ra.data.foreach_set('value', [x for r in rad for x in r]); o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); bm.free(); sm.free(); print('STRANDS', name, len(lines)); return o
def cropped(name, count, seed):
    """A man's short back and sides: every hair its own, longer on the crown, combed forward and down from it."""
    import bisect
    rn = random.Random(seed); fs = [p for p in hair.data.polygons]; V = [v.co.copy() for v in hair.data.vertices]; cum, tot = [], 0; crown = Vector((0, cy + .030, top)); lines, rad = [], []; ey = [f(q.y for q in ear) for f in (min, max)]
    for f in fs: tot += f.area; cum.append(tot)
    while len(lines) < count:
        f = fs[bisect.bisect(cum, rn.random() * tot) % len(fs)]; q = [V[i] for i in f.vertices]; a, b, c = (q[0], q[1], q[2]) if len(q) == 3 or rn.random() < .5 else (q[0], q[2], q[3]); u, v = rn.random(), rn.random(); (u, v) = (1 - u, 1 - v) if u + v > 1 else (u, v); r0 = a + (b - a) * u + (c - a) * v; edge = r0.z - hairline(r0) + .006 * noise.noise(r0 * 40)
        if edge < .012 and rn.random() > max(0, .1 + .9 * edge / .012): continue
        if abs(r0.x) > .066 and top - .150 < r0.z < top - .080 and ey[0] - .004 < r0.y < ey[1] + .002: continue
        n = f.normal.copy(); hgt = min(1, max(0, (r0.z - (top - .115)) / .080)); L_ = (.009 + .034 * hgt ** 1.3) * rn.uniform(.75, 1.15); away = r0 - crown; away -= n * away.dot(n); away = away.normalized() if away.length > .004 else Vector((0, -1, 0)); swirl = n.cross(away) * .35; jit = Vector((noise.noise(r0 * 45), noise.noise(r0 * 45 + Vector((7, 0, 0))), noise.noise(r0 * 45 + Vector((0, 7, 0))))) * .8 + Vector((rn.gauss(0, .16), rn.gauss(0, .16), rn.gauss(0, .16))); d = (away + swirl + jit - Vector((0, 0, .5 * (1 - hgt)))); up = .85 - .35 * (1 - hgt)
        lines.append([r0 + (n * up * t * (1 - .50 * t) + d.normalized() * t * (.45 + .55 * t)) * L_ for t in (0, .2, .4, .6, .8, 1)]); rad.append([.00022, .00022, .00021, .00019, .00015, .00008])
    cu = bpy.data.hair_curves.new(name); cu.add_curves([len(l) for l in lines]); cu.position_data.foreach_set('vector', [x for l in lines for p_ in l for x in p_]); ra = cu.attributes.get('radius') or cu.attributes.new('radius', 'FLOAT', 'POINT'); ra.data.foreach_set('value', [x for r in rad for x in r]); o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); print('STRANDS', name, len(lines))
def mop(name, count, seed):
    """A child's hair, a few weeks overdue for a cut: it lies on the head, turns out from the crown and hangs into the forehead."""
    import bisect
    rn = random.Random(seed); fs = [p for p in hair.data.polygons]; V = [v.co.copy() for v in hair.data.vertices]; cum, tot = [], 0; crown = Vector((.012, cy + .052, top - .004)); lines, rad = [], []; ey = [f(q.y for q in ear) for f in (min, max)]; T_ = []
    for o_ in (hair, skin): b_ = bmesh.new(); b_.from_mesh(o_.data); b_.normal_update(); T_.append(BVHTree.FromBMesh(b_)); b_.free()
    def near(p):
        h = [t.find_nearest(p) for t in T_]; h = [q for q in h if q[0]]; a = min(h, key=lambda q: q[3]); return max(h, key=lambda q: (q[0] - Vector((0, cy + .012, top - .088 * HK))).length)[0] if abs(h[0][3] - h[-1][3]) < .006 else a[0], a[1]
    for f in fs: tot += f.area; cum.append(tot)
    while len(lines) < count:
        f = fs[bisect.bisect(cum, rn.random() * tot) % len(fs)]; q = [V[i] for i in f.vertices]; a, b, c = (q[0], q[1], q[2]) if len(q) == 3 or rn.random() < .5 else (q[0], q[2], q[3]); u, v = rn.random(), rn.random(); (u, v) = (1 - u, 1 - v) if u + v > 1 else (u, v); r0 = a + (b - a) * u + (c - a) * v; edge = r0.z - hairline(r0) + .006 * noise.noise(r0 * 40)
        if edge < .012 and rn.random() > max(0, .1 + .9 * edge / .012): continue
        if abs(r0.x) > .066 * HK and top - .150 * HK < r0.z < top - .080 * HK and ey[0] - .004 < r0.y < ey[1] + .002: continue
        n = f.normal.copy(); hgt = min(1, max(0, (r0.z - (top - .125 * HK)) / (.085 * HK))); fr = min(1, max(0, (cy - .040 - r0.y) / .05)); lock = noise.noise(r0 * 26 + Vector((seed, 0, 0))); L_ = (.026 + .040 * hgt - .008 * fr) * rn.uniform(.80, 1.12) * (1 + .22 * lock)
        d = r0 - crown; d -= n * d.dot(n); d = d.normalized() if d.length > .004 else Vector((rn.gauss(0, 1), rn.gauss(0, 1), 0)).normalized(); d = (d + n.cross(d) * (.34 + .40 * lock) + Vector((noise.noise(r0 * 60), noise.noise(r0 * 60 + Vector((7, 0, 0))), noise.noise(r0 * 60 + Vector((0, 7, 0))))) * .45 + Vector((rn.gauss(0, .07), rn.gauss(0, .07), rn.gauss(0, .07)))).normalized()
        lift = (.0030 + .0085 * hgt) * rn.random() ** .8 * (1 + .5 * lock) + (.004 if rn.random() < .03 else 0); p = r0.copy(); pts = [r0 - n * .0008]; m_ = 8
        for i in range(1, m_ + 1):
            p = p + d * (L_ / m_); s_, nn_ = near(p); nn_ = nn_ if nn_.dot(p - Vector((0, cy + .012, top - .088 * HK))) > 0 else -nn_; t = i / m_; p = s_.copy(); d = d - nn_ * d.dot(nn_) + Vector((0, 0, -.10)); d.normalize(); pts.append(s_ + nn_ * (.0008 + lift * math.sin(min(1, t * 1.5) * math.pi / 2) * (1 - .35 * t)))
        lines.append(pts); rad.append([.00026 * (1 if i < m_ - 1 else .75 if i < m_ else .35) for i in range(m_ + 1)])
    cu = bpy.data.hair_curves.new(name); cu.add_curves([len(l) for l in lines]); cu.position_data.foreach_set('vector', [x for l in lines for p_ in l for x in p_]); ra = cu.attributes.get('radius') or cu.attributes.new('radius', 'FLOAT', 'POINT'); ra.data.foreach_set('value', [x for r in rad for x in r]); o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); print('STRANDS', name, len(lines))
def bob(name, part_x, z_end, vol, count, seed):
    """Set hair of about 1970: a side parting, a full round shape over the ears, the ends turned under."""
    import bisect
    rn = random.Random(seed); bm = bmesh.new(); bm.from_mesh(hair.data); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bvh = BVHTree.FromBMesh(bm); sm = bmesh.new(); sm.from_mesh(skin.data); sb = BVHTree.FromBMesh(sm); C = Vector((0, cy + .012, top - .088)); fs = bm.faces[:]; cum, tot = [], 0; lines, rad = [], []; ab = lambda x: abs(x)
    for f in fs: tot += f.calc_area(); cum.append(tot)
    N3 = lambda q: Vector((noise.noise(q), noise.noise(q + Vector((9, 0, 0))), noise.noise(q + Vector((0, 9, 0)))))
    def reach(d): return max((q[0] - C).length if q[0] else 0 for q in (bvh.ray_cast(C + d * .4, -d, .4), sb.ray_cast(C + d * .4, -d, .4)))
    def env(d):                                                                          # the outline she was given at the hairdresser's
        a, b, c = .086 + vol, (.092 if d.y < 0 else .100) + vol, .088 + vol * (.95 if d.y > -.3 else .6); return 1 / math.sqrt((d.x / a) ** 2 + (d.y / b) ** 2 + (d.z / c) ** 2)
    aim = lambda az, el: Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))       # az 0 is the face, +-pi the nape
    crown_ = [f for f in fs if (f.calc_center_median() - C).normalized().z > .84]            # thick where it falls apart
    while len(lines) < count:
        f = rn.choice(crown_) if rn.random() < .16 else fs[bisect.bisect(cum, rn.random() * tot) % len(fs)]; a, b, c = (v.co for v in f.verts); u, v = rn.random(), rn.random(); (u, v) = (1 - u, 1 - v) if u + v > 1 else (u, v); r0 = a + (b - a) * u + (c - a) * v; edge = r0.z - hairline(r0) + .006 * noise.noise(r0 * 38 + Vector((seed, 0, 4)))
        if edge < .020 and rn.random() > max(0, .10 + .9 * (max(0, edge + .004) / .024)): continue
        d0 = (r0 - C).normalized(); az0 = math.atan2(d0.x, -d0.y); el0 = math.asin(max(-1, min(1, d0.z)))
        if r0.z < C.z - .035 or (ab(az0) > 1.5 and el0 < .42 + .10 * noise.noise(r0 * 30)): continue      # the lowest hair is hidden under the rest; started here it would only stand out in a ridge
        s_ = 1 if r0.x > part_x or az0 > 2.2 else -1
        if ab(az0) > 1.9: s_ = 1 if az0 > 0 else -1
        lock = noise.noise(Vector((az0 * 3.2, el0 * 2.4, seed))); fine = noise.noise(r0 * 60 + Vector((seed, 0, 0))); az1 = s_ * max(1.12 + .10 * lock + .06 * rn.random(), min(3.12, ab(az0) * 1.02 + .10)) if s_ * az0 > -.9 else s_ * 1.2
        front_ = max(0, 1 - ab(az0) / 1.1); depth = rn.random() ** 1.6; layer = -vol * .85 * depth; zE = z_end + (.012 * math.cos(az1)) + .010 * lock + rn.uniform(-.005, .005) - .018 * max(0, ab(az1) - 2.0); pts = []; base = (r0 - C).length; nA = 15; nB = 9
        dA = aim(az1, -.02 + (rn.uniform(-.30, .12) if ab(az1) > 1.5 else 0))                      # they leave the head at different heights
        crest = d0.lerp(aim(s_ * .55 if front_ > .2 else az0, min(1.35, el0 + .28)), .45 * front_).normalized()
        for i in range(nA + 1):
            t = i / nA; d = slerp(slerp(d0, crest, t), dA, t) if front_ > .02 else slerp(d0, dA, t); g = min(1, t * (3.2 if front_ < .3 else 2.4)); g = g * g * (3 - 2 * g); R_ = max(reach(d) + .0015, env(d) + layer) if g > .3 else env(d) + layer; q = C + d * (base * (1 - g) + max(R_, base) * g + .0024 * lock * g + .0016 * fine * g)
            w = math.sin((q.z + .5 * ab(q.y - cy)) / .0075 + 2.4 * lock); pts.append(q + (d * .0011 * w + N3(r0 * 20 + d * 2) * .0045 + N3(r0 * 70 + d * 3) * .0014) * g)
        e_ = pts[-1]; out = Vector((e_.x, e_.y - C.y, 0)); r1 = out.length; out.normalize(); H_ = e_.z - zE
        for i in range(1, nB + 1):
            u = i / nB; rr = r1 + .004 * math.sin(math.pi * min(1, u * 1.25)) - (.030 + .010 * depth) * max(0, u - .45) ** 1.6 * 2.4; pts.append(Vector((0, C.y, 0)) + out * rr + Vector((0, 0, e_.z - H_ * (u - .10 * max(0, u - .6)))) + (N3(r0 * 20 + Vector((0, 0, u * 2))) - N3(r0 * 20)) * .0045 + (N3(r0 * 70 + Vector((0, u * 3, 0))) - N3(r0 * 70)) * .0014)
        lines.append(pts); m_ = len(pts) - 1; rad.append([.00020 * min(1, .5 + k / m_ * 4) * (1 if k < m_ - 1 else .5) for k in range(m_ + 1)])
    for n_ in range(900):                                                                # a few stand off and catch the light
        l = lines[rn.randrange(count)]; k = rn.randint(5, len(l) - 7); p0 = l[k]; tn = (l[k + 1] - l[k - 1]).normalized(); up = (p0 - C).normalized(); L_ = rn.uniform(.015, .045); lines.append([p0 + tn * L_ * t + up * (L_ * rn.uniform(.10, .35) * math.sin(math.pi * .8 * t)) + N3(p0 * 40 + Vector((n_, t, 0))) * .006 * t for t in [j / 7 for j in range(8)]]); rad.append([.00015] * 8)
    cu = bpy.data.hair_curves.new(name); cu.add_curves([len(l) for l in lines]); cu.position_data.foreach_set('vector', [x for l in lines for p_ in l for x in p_]); ra = cu.attributes.get('radius') or cu.attributes.new('radius', 'FLOAT', 'POINT'); ra.data.foreach_set('value', [x for q in rad for x in q]); o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); bm.free(); sm.free(); print('STRANDS', name, len(lines))
if ERA_ == '1970': B70 = Vector((0, back + .000, top - .082)); blob('bun_1970', B70 + Vector((0, -.030, -.004)), .012, (1, 1, 1), 'head', 4); bob('strands_1970', .026, top - .172, .017, 15000, 3)
elif MAN: cropped('strands_2026m', 21000, 5)
elif KID: mop('strands_2021k', 34000, 8)
elif JEANS: B26 = Vector((0, back + .006, top - .066)); blob('bun_2026', B26 + Vector((0, -.004, 0)), .027, (1.1, .85, .95), 'head', 6); strands('strands_2026', B26, .027, -.018, .012, .0022, 12500, 4)
else: strands('strands_1900', B00, .027, .000, .016, .0014, 12000, 1); strands('strands_1935', B35, .025, .024, .010, .0056, 13000, 2)
# skirts: cone from the waist, pinned at the top, draped later by simulation
def skirt(name, hem, flare, gathers, pin):
    ring = [P[i] for i in range(len(P)) if inb(i, 'helper-tights') and abs(P[i].z - waist_z) < .03 and abs(P[i].x) < .3]; cx, cyy = 0, sum(p.y for p in ring) / len(ring); rx = max(abs(p.x) for p in ring) + .012; ry = max(abs(p.y - cyy) for p in ring) + .014
    hips = [P[i] for i in range(len(P)) if inb(i, 'helper-tights') and abs(P[i].z - hip_z) < .05 and abs(P[i].x) < .3]; hx = max(abs(p.x) for p in hips) + .028; hy0 = min(p.y for p in hips) - .024; hy1 = max(p.y for p in hips) + .030
    nu, nv = 132, 54; bm = bmesh.new(); V = []; z0 = waist_z + .015
    for j in range(nv + 1):
        t = j / nv; z = z0 + (hem - z0) * t; k = min(1, (z0 - z) / (z0 - hip_z)); k = math.sin(k * math.pi / 2); f = max(0, (hip_z - z) / (hip_z - hem)); row = []
        for i in range(nu):
            a = 2 * math.pi * i / nu; c, s = math.cos(a), math.sin(a); X = rx + (hx - rx) * k + flare * f; Yb = ry + ((hy1 - cyy) - ry) * k + flare * 1.15 * f; Yf = ry + ((cyy - hy0) - ry) * k + flare * .85 * f; g = 1 + (.016 + .05 * f) * math.sin(gathers * a + .8 * math.sin(3 * a)) * (1.25 if s > 0 else .7)
            row.append(bm.verts.new((cx + X * c * g, cyy + (Yb if s > 0 else Yf) * s * g, z)))
        V.append(row)
    for a, b in zip(V, V[1:]):
        for i in range(nu): bm.faces.new((a[i], b[i], b[(i + 1) % nu], a[(i + 1) % nu]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); [setattr(p, 'use_smooth', True) for p in me.polygons]
    gp = o.vertex_groups.new(name='pelvis'); gp.add(range(len(me.vertices)), 1, 'REPLACE'); pn = o.vertex_groups.new(name='pin')
    for j in range(nv + 1):
        w = 1.0 if j <= pin else 0.0
        if w: pn.add(range(j * nu, (j + 1) * nu), w, 'REPLACE')
    o['nu'], o['nv'] = nu, nv; m = o.modifiers.new('Armature', 'ARMATURE'); m.object = rig; return o
if ERA_ == '1970': skirt('skirt_1970', .505, .040, 6, 3)                                 # a straight nylon overall to the knee
elif not JEANS: skirt('skirt_1900', .070, .150, 19, 2); skirt('skirt_1935', .315, .085, 12, 3)
# what the cloth collides with: smooth capsules for hips, thighs and calves, nothing to snag on
bm = bmesh.new(); vgs = []
def capsule(p, q, r0, r1, bone, n=20, m=9):
    d = (q - p); L = d.length; R = d.normalized().to_track_quat('Z', 'Y').to_matrix(); prof = [(r0 * math.sin(k / m * math.pi / 2), -r0 * math.cos(k / m * math.pi / 2)) for k in range(m + 1)] + [(r1 * math.cos(k / m * math.pi / 2), L + r1 * math.sin(k / m * math.pi / 2)) for k in range(m + 1)]; rings = []
    for r, z in prof: rings.append([bm.verts.new(p + R @ Vector((max(r, 1e-4) * math.cos(2 * math.pi * i / n), max(r, 1e-4) * math.sin(2 * math.pi * i / n), z))) for i in range(n)])
    for a, b in zip(rings, rings[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    vgs.append((bone, len(prof) * n))
for s_ in 'lr':
    h, k, f = bones['thigh_' + s_][0], bones['calf_' + s_][0], bones['foot_' + s_][0]; capsule(h, k, .092, .062, 'thigh_' + s_); capsule(k, f, .060, .046, 'calf_' + s_)
hc = (bones['thigh_l'][0] + bones['thigh_r'][0]) / 2; capsule(hc + Vector((-.055, .012, .01)), hc + Vector((.055, .012, .01)), .118, .118, 'pelvis')
me = bpy.data.meshes.new('collider'); bm.normal_update(); bm.to_mesh(me); bm.free(); col = bpy.data.objects.new('collider', me); bpy.context.scene.collection.objects.link(col); k0 = 0
for bone, n in vgs: g = col.vertex_groups.get(bone) or col.vertex_groups.new(name=bone); g.add(range(k0, k0 + n), 1, 'REPLACE'); k0 += n
m = col.modifiers.new('Armature', 'ARMATURE'); m.object = rig
bpy.data.objects.remove(base)
rig['top'], rig['front'], rig['shoulder_x'], rig['shoulder_z'], rig['mid_y'], rig['neck_z'] = top, front, abs(bones['upperarm_l'][0].x), bones['upperarm_l'][0].z, bones['upperarm_l'][0].y, neck_z; print('DIMS', dict(rig.items()))
for o in bpy.data.objects:
    if o.type in ('MESH', 'CURVES') and o.parent is None: o.parent = rig
print('HEIGHT', round(top, 3), 'waist', round(waist_z, 3), 'objects', [o.name for o in bpy.data.objects]); bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else os.path.join(HERE, 'assets', f'woman_{ERA_}.blend'), compress=True)
