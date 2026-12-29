"""Poses the figure by saying where hands, feet and hips go, then lets the skirt fall by simulation.
Local frame of the figure: X = her left, Y = the way she faces, Z = up. Everything in metres."""
import random, bpy, bmesh, math, os, numpy as np
from mathutils import Vector, Matrix, Quaternion, noise
from mathutils.bvhtree import BVHTree
from kit import HERE, mat, obj, from_bm, noise as _n
import surfaces as sf

SCALE = 1.0
ERA = {
    '1900': dict(skirt='skirt_1900', bun='bun_1900', apron=(-62, 62, .02, .93), bib=False),
    '1935': dict(skirt='skirt_1935', bun='bun_1935', apron=(-152, 152, .0, .97), bib=True),
    '1970': dict(skirt='skirt_1970', bun='bun_1970', apron=None, belt=True),
    '1970o': dict(skirt='skirt_1970', bun='bun_1970', apron=None, belt=True, file='1970'),      # the overall taken off to go out: jumper and skirt
    '2026': dict(skirt=None, bun='bun_2026', apron=None),
    '2026m': dict(skirt=None, bun=None, apron=None),
    '2021': dict(skirt=None, bun='bun_2026', apron=None, file='2026'),                    # five years younger, in what one wears when nobody looks
    '2021k': dict(skirt=None, bun=None, apron=None),                                      # the child of the house, nine years old
    '2036': dict(skirt=None, bun='bun_2026', apron=None, file='2026'),                    # the same woman ten years on
}

def stripes(name, base, line, period, width, rough=.9):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = rough
    t = N.new('ShaderNodeTexCoord'); w = N.new('ShaderNodeTexWave'); w.bands_direction = 'X'; w.inputs['Scale'].default_value = 1 / period / 6.2832 * 2; w.inputs['Distortion'].default_value = .4; L.new(t.outputs['Object'], w.inputs['Vector'])
    c = N.new('ShaderNodeValToRGB'); e = c.color_ramp.elements; e[0].position = 1 - width - .05; e[0].color = (*base, 1); e[1].position = 1 - width; e[1].color = (*line, 1); L.new(w.outputs['Fac'], c.inputs[0]); L.new(c.outputs[0], b.inputs['Base Color'])
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 420; bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .3; bp.inputs['Distance'].default_value = .002; L.new(t.outputs['Object'], n.inputs['Vector']); L.new(n.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal']); return m

def sprigged(name, base, a, c, scale=46):
    """Small printed cotton of the 1930s."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = .9; t = N.new('ShaderNodeTexCoord'); v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = scale; L.new(t.outputs['Object'], v.inputs['Vector']); s = N.new('ShaderNodeSeparateColor'); L.new(v.outputs['Color'], s.inputs[0])
    def lt(sock, x): n = N.new('ShaderNodeMath'); n.operation = 'LESS_THAN'; n.inputs[1].default_value = x; L.new(sock, n.inputs[0]); return n.outputs[0]
    def mx(f, p, q): n = N.new('ShaderNodeMix'); n.data_type = 'RGBA'; L.new(f, n.inputs[0]); (L.new(p, n.inputs[6]) if hasattr(p, 'node') else setattr(n.inputs[6], 'default_value', (*p, 1))); n.inputs[7].default_value = (*q, 1); return n.outputs[2]
    k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; L.new(lt(v.outputs['Distance'], .42), k.inputs[0]); L.new(lt(s.outputs[0], .5), k.inputs[1]); L.new(mx(k.outputs[0], mx(lt(v.outputs['Distance'], .34), base, a), c), b.inputs['Base Color']); return m

def wardrobe(era, k):
    cut = dict(sx=k['shoulder_x'], sz=k['shoulder_z'], mid=k['mid_y'], yoke=k['shoulder_z'] - .035, arm=k['shoulder_x'] + .012, pit=k['shoulder_z'] - .105, button=(.42, .40, .36) if era == '1900' else (.20, .11, .06))
    M = {}; F = sf.FACE; M['skin'] = sf.skin(top=k['top'], front=k['front'], worn=1. if era == '1900' else .75 if era == '1935' else .45); M['strands'] = sf.hair(); M['hair'] = sf.haircap(); M['eyes'] = sf.cutout('eyem', F + '/materials/grey_eye.png', rough=.08); M['brows'] = sf.cutout('browm', F + '/eyebrow010/eyebrow010.png', (.030, .017, .010)); M['lashes'] = sf.cutout('lashm', F + '/eyelashes01/eyelashes01.png', (.012, .008, .006))
    M['boots'] = mat('bootleather', (.020, .015, .012) if era == '1900' else (.045, .024, .014), .40, bump=.35, bscale=90, vary=.35)
    if era == '1900':
        M['blouse'] = sf.garment('blouse00', (.235, .250, .275), .20, thru=.18, cut=cut, stripe=((.075, .092, .140), .0135, .30), crumple=.85); M['skirt'] = sf.garment('skirt00', (.036, .029, .027), .25, thru=0, sheen=.35, damp=.18, crumple=.55); M['apron'] = sf.garment('apron00', (.50, .455, .375), .10, stain=.30, damp=.42, thru=.10, crumple=.80, press=(.24, .27)); M['legs'] = M['boots']; M['under'] = M['blouse']
    elif era[:4] == '1970':                                                                    # a nylon overall in a loud print over a polo-neck jumper
        JU, OV, SP = (.47, .27, .055), (.040, .175, .205), ((.66, .56, .40), (.60, .20, .055), 30); M['under'] = sf.garment('under70', JU, .08, thru=0, crumple=.18, weave=.7, sheen=.4); M['blouse'] = sf.garment('blouse70', OV, .05, print_=SP, thru=.05, cut=dict(cut, plain=True), crumple=.45, rough=.55, over=(JU, (.62, .52, .36))); M['skirt'] = M['apron'] = sf.garment('skirt70', OV, .05, print_=SP, thru=.05, rough=.55, crumple=.40); M['legs'] = mat('tights', (.33, .185, .115), .48); M['boots'] = mat('court', (.060, .026, .014), .38, bump=.2, bscale=120); M['strands'] = sf.hair(grey=.10, red=.58, roots=.32)
        if era == '1970o': M['blouse'] = sf.garment('blouse70o', JU, .08, thru=0, crumple=.22, weave=.8, sheen=.4); M['skirt'] = M['apron'] = sf.garment('skirt70o', (.085, .050, .036), .10, thru=0, crumple=.30, weave=.8, sheen=.35)
    elif era[:4] in ('2021', '2026', '2036'):
        man = era == '2026m'; c = (.215, .285, .375) if man else (.36, .115, .060) if era == '2026' else (.245, .235, .250) if era == '2021' else (.500, .270, .035) if era == '2021k' else (.105, .165, .150); M['under'] = sf.garment('under' + era, c, .06, thru=0, crumple=.22, weave=.8, sheen=.45); M['blouse'] = sf.garment('blouse' + era, c, .06, thru=0, crumple=.22, weave=.8, sheen=.45) if not man else sf.garment('blouse' + era, c, .08, thru=.08, cut=cut, crumple=.55); M['skirt'] = M['apron'] = M['blouse']; M['legs'] = sf.garment('jeans' + era, (.060, .090, .150) if not man else (.027, .042, .076), .22, thru=0, rough=.88, crumple=.45, weave=.6, jeans=(k['jean'], (.42, .27, .11) if not man else (.30, .19, .085)) if 'jean' in k else None); M['belt'] = mat('beltleather', (.060, .028, .014), .42, bump=.3, bscale=160, vary=.3); M['boots'] = mat('felt' + era, (.26, .25, .24), .95, bump=.9, bscale=300, **{'Sheen Weight': .5}); M['skin'] = sf.skin(top=k['top'], front=k['front'], worn=.62 if era == '2021k' else .35, young=era == '2021k'); M['strands'] = sf.hair(grey=.16 if era == '2026' else -.10 if man else .14 if era == '2021k' else .40, red=.40 if era != '2036' else .16, roots=0. if man or era == '2021k' else .20)
    else:
        CR, OV, SP = (.47, .41, .315), (.165, .215, .275), ((.60, .52, .42), (.34, .110, .085), 84)                          # cream blouse; a faded blue crossover overall with a small print
        M['under'] = sf.garment('under35', CR, .12, thru=.18, crumple=.60); M['blouse'] = sf.garment('blouse35', OV, .14, print_=SP, thru=.12, cut=cut, crumple=.80, over=(CR, (.055, .075, .105))); M['skirt'] = sf.garment('skirt35', (.120, .085, .068), .18, thru=0, crumple=.55); M['apron'] = sf.garment('pinny35', OV, .14, print_=SP, stain=.10, thru=.10, crumple=.70, press=(.24, .27)); M['legs'] = mat('stocking', (.30, .185, .125), .6)
    return M

SOLE = .091                                                                         # how far the ball of the foot lies below the ankle, per .13 of length
FINGERS = ('index', 'middle', 'ring', 'pinky')
class Figure:
    def __init__(self, era, tag='her'):
        self.era, self.E, self.tag, self.floor = era, ERA[era], tag, (0. if era == '1900' else .010); self.like = self.E.get('file', era); before = set(bpy.data.objects)
        with bpy.data.libraries.load(os.environ.get('WOMAN') or os.path.join(HERE, 'assets', f'woman_{self.like}.blend')) as (src, dst): dst.objects = src.objects
        self.o = {o.name.split('.')[0]: o for o in bpy.data.objects if o not in before}
        for n, o in self.o.items():
            if o.name not in bpy.context.scene.collection.objects: bpy.context.scene.collection.objects.link(o)
        self.rig = self.o['rig']; self.k = SCALE * self.rig.get('k', 1.); self.rig.scale = (self.k,) * 3
        for n in list(self.o):
            if (n.startswith('skirt') and n != self.E['skirt']) or (n.startswith('bun') and n != self.E['bun']) or (n.startswith('strands') and n != 'strands_' + self.like): bpy.data.objects.remove(self.o.pop(n))
        self.skirt = self.o.get(self.E['skirt']); self.bun = self.o.get(self.E['bun']); self.rest = {b.name: b.matrix_local.copy() for b in self.rig.data.bones}; self.baked = []
        self.hem()
    def hem(self, at=.030):
        """The sleeves were cut across the mesh and end in teeth: draw the raw edge to one line, inside the rolled cuff, and let the cuff follow the arm it sits on."""
        o = self.o['blouse']; me = o.data; B = self.rig.data.bones; cnt = {}
        for p in me.polygons:
            for k in p.edge_keys: cnt[k] = cnt.get(k, 0) + 1
        rim = {v for k, c in cnt.items() if c == 1 for v in k}
        for s in 'lr':
            a, b = B['lowerarm_' + s].head_local, B['lowerarm_' + s].tail_local; d = (b - a).normalized(); near = lambda q: (q - a).dot(d) > -.045 and (q - a - d * (q - a).dot(d)).length < .09; sk = [v.co for v in self.o['skin'].data.vertices if near(v.co) and (v.co - a).dot(d) < .09]
            u = d.orthogonal().normalized(); w = d.cross(u); ang = lambda q: math.atan2((q - a).dot(w), (q - a).dot(u)); rad = lambda q: (q - a - d * (q - a).dot(d)).length; N_ = 24; arm = [0.] * N_
            for q in sk: k = int((ang(q) / (2 * math.pi) % 1) * N_) % N_; arm[k] = max(arm[k], rad(q))
            for _ in range(N_):
                for k in range(N_):
                    if not arm[k]: arm[k] = max(arm[k - 1], arm[(k + 1) % N_]) * .99
            def limb(q): f = (ang(q) / (2 * math.pi) % 1) * N_ - .5; k = int(math.floor(f)); f -= k; return arm[k % N_] * (1 - f) + arm[(k + 1) % N_] * f
            for v in me.vertices:
                if not near(v.co): continue
                z = (v.co - a).dot(d)
                if v.index in rim: z1 = at
                elif z > at - .012: z1 = at - .012
                else: continue
                r = (v.co - a - d * z); v.co = a + d * z1 + r.normalized() * min(r.length, limb(v.co) + .0045)
            c = self.o['cuff_' + s].data
            for v in c.vertices:
                z = (v.co - a).dot(d); r = v.co - a - d * z; k = r.length - .0405; v.co = a + d * z + r.normalized() * (max(.0385, limb(v.co) + .0055) + max(-.004, k) * .85)
    # --- transforms in figure space (converted to armature space: the model faces -Y)
    def A(self, v): return Vector((v[0], -v[1], v[2])) / SCALE                                  # for a smaller figure these are its own measures, not the room's
    def upd(self): bpy.context.view_layer.update()
    def rot(self, bone, ax, deg):
        """Rotate a bone about its own head. 'x' pitches forward, 'y' leans to her left, 'z' turns to her left."""
        p = self.rig.pose.bones[bone]; h = p.head.copy(); axis = {'x': Vector((1, 0, 0)), 'y': Vector((0, -1, 0)), 'z': Vector((0, 0, 1))}[ax]
        p.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, axis) @ Matrix.Translation(-h) @ p.matrix; self.upd()
    def move(self, bone, d): p = self.rig.pose.bones[bone]; p.matrix = Matrix.Translation(self.A(d)) @ p.matrix; self.upd()
    def aim(self, bone, target):
        p = self.rig.pose.bones[bone]; h = p.head.copy(); cur = (p.tail - h).normalized(); want = (target - h).normalized(); q = cur.rotation_difference(want)
        p.matrix = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ p.matrix; self.upd()
    def ik(self, up, lo, end, target, pole):
        """Two-bone reach, solved directly so nothing flips."""
        P = self.rig.pose.bones; a = P[up].head.copy(); l1 = (P[lo].head - a).length; l2 = (P[end].head - P[lo].head).length; t = target.copy(); d = t - a; L_ = min(d.length, (l1 + l2) * .998); d.normalize(); t = a + d * L_
        c = max(-1, min(1, (l1 * l1 + L_ * L_ - l2 * l2) / (2 * l1 * L_))); pv = pole - a; pv = (pv - d * pv.dot(d)); pv.normalize(); e = a + d * (l1 * c) + pv * (l1 * math.sqrt(max(0, 1 - c * c))); self.aim(up, e); self.aim(lo, t); return e
    def fingers(self, s, curl, thumb=.6):
        """A living hand is never flat: fingers lie together, each bent a little more than its neighbour, the thumb near the forefinger."""
        self.gather(s, .92); c = .85 * curl - 2
        for f, m in (('index', .70), ('middle', .90), ('ring', 1.08), ('pinky', 1.20)):
            for k, g in (('01', .72), ('02', 1.12), ('03', .62)): self.curl(f'{f}_{k}_{s}', c * g * m, s)
        P = self.rig.pose.bones; mid, hh, lat, N = self.palm(s); j = P['index_02_' + s].head; self.thumb(s, [(j + N * (.016 + .010 * q) + lat * (.010 + .006 * q) - hh * (.010 + .012 * q), mid) for q in (0, .5, 1, 1.6)], None)
    def curl(self, b, deg, s):
        P = self.rig.pose.bones; h = P['hand_' + s]; palm = (P['index_01_' + s].head - P['pinky_01_' + s].head).normalized(); p = P[b]; c = p.head.copy(); sg = -1 if s == 'l' else 1
        p.matrix = Matrix.Translation(c) @ Matrix.Rotation(math.radians(deg) * sg, 4, palm) @ Matrix.Translation(-c) @ p.matrix; self.upd()

    def pose(self, at, face, hips=(0, 0, 0), tilt=0, spine=(0, 0, 0), bend=0, twist=0, side=0, head=(0, 0), L=None, R=None, elbowL=None, elbowR=None, footL=(.10, 0), footR=(-.10, 0), kneel=None, gripL=35, gripR=35, handL=None, handR=None, holdL=None, holdR=None, toes=(8, -8), palmL=None, palmR=None, armL=None, armR=None, penL=None, penR=None, keysL=None, keysR=None):
        """at=(x,y) in the room; face=degrees, 0 looks away from camera (+y), 90 looks left (-x). L/R are hand goals in figure space."""
        for p in self.rig.pose.bones: p.matrix_basis.identity()
        self.rig.location = (at[0], at[1], 0); self.rig.rotation_euler = (0, 0, math.radians(180 + face)); self.upd()
        self.move('pelvis', hips); self.rot('pelvis', 'x', tilt)
        for b, k in (('spine_01', .30), ('spine_02', .38), ('spine_03', .32)):
            if bend: self.rot(b, 'x', bend * k)
            if twist: self.rot(b, 'z', twist * k)
            if side: self.rot(b, 'y', side * k)
        self.rot('neck_01', 'x', head[0] * .45); self.rot('head', 'x', head[0] * .55)
        if head[1]: self.rot('neck_01', 'z', head[1] * .4); self.rot('head', 'z', head[1] * .6)
        an = .077 + self.floor
        for s, f, ty in (('l', footL, toes[0]), ('r', footR, toes[1])):
            f = (*f, 0) if len(f) == 2 else f; tgt = self.A((f[0], f[1] - .03, an + f[2])); sx = 1 if s == 'l' else -1
            if kneel and s in kneel: tgt = self.A((f[0], f[1] - .30, .102 + self.floor)); self.ik('thigh_' + s, 'calf_' + s, 'foot_' + s, tgt, self.A((sx * .12, 1.2, -.6))); self.aim('foot_' + s, tgt + self.A((0, -.10, -.03)))
            else:
                self.ik('thigh_' + s, 'calf_' + s, 'foot_' + s, tgt, self.A((sx * .14, 2.0, .5))); ft = Matrix.Rotation(math.radians(ty), 3, 'Z') @ Vector((0, .13, 0)); self.aim('foot_' + s, self.rig.pose.bones['foot_' + s].head + self.A((ft.x, ft.y, -SOLE)))
        for s, t, el, g, hd, hl, pm, am, pn, ky in (('l', L, elbowL, gripL, handL, holdL, palmL, armL, penL, keysL), ('r', R, elbowR, gripR, handR, holdR, palmR, armR, penR, keysR)):
            if pn: self.pen(s, self.A(pn['tip']), self.A(pn['ax']).normalized(), self.A(el or ((1 if s == 'l' else -1) * .75, -.45, .75)), pn['r'], pn['grip'], pn['paper']); continue
            sx = 1 if s == 'l' else -1; t = t or (sx * .215, .065, .815); self.ik('upperarm_' + s, 'lowerarm_' + s, 'hand_' + s, self.A(t), self.A(el or (sx * .75, -.45, .75)))
            if hl: self.hold(s, self.A(hl[0]), self.A(hd).normalized(), self.A(hl[1]).normalized(), self.A(el or (sx * .75, -.45, .75)), *hl[2:], **{k: v for k, v in (am or {}).items() if k not in ('limit', 'on')})
            elif hd:                                                                    # a wrist gives way so far and no further
                b = self.rig.pose.bones; fa = (b['hand_' + s].head - b['lowerarm_' + s].head).normalized(); v = self.A(hd).normalized(); w = math.degrees(fa.angle(v, 0)); lim = (am or {}).get('limit', 28); v = fa.slerp(v, lim / w) if w > lim else v; self.aim('hand_' + s, b['hand_' + s].head + v)
                if pm: self.level(s, self.A(pm).normalized())
            if not hl:
                self.keys(s, *ky) if ky else self.fingers(s, g); on = (am or {}).get('on')
                for _ in range(3 if on else 0):
                    b = self.rig.pose.bones; low = min(min(b[f'{f}_0{k}_{s}'].tail.z for f in FINGERS for k in (2, 3)) - .0075, min(b[f'{f}_01_{s}'].head.z for f in FINGERS) - .013); up = on + .0015 - low
                    if abs(up) < .001: break
                    keep = {q.name: q.matrix_basis.copy() for q in b if q.name.endswith('_' + s) and q.name.split('_')[0] in (*FINGERS, 'thumb')}; hv = (b['hand_' + s].tail - b['hand_' + s].head).normalized(); w_ = b['hand_' + s].head + Vector((0, 0, up)); self.ik('upperarm_' + s, 'lowerarm_' + s, 'hand_' + s, w_, self.A(el or (sx * .75, -.45, .75))); self.aim('hand_' + s, b['hand_' + s].head + hv)
                    if pm: self.level(s, self.A(pm).normalized())
                    for q, m_ in keep.items(): b[q].matrix_basis = m_
                    self.upd()
        self.kneeling = bool(kneel); self.seated = hips[2] < -.2 and not kneel; self.goal = {p.name: p.matrix_basis.copy() for p in self.rig.pose.bones}; return self
    # --- hands that touch what they hold
    def turn(self, b, ax, deg):
        p = self.rig.pose.bones[b]; h = p.head.copy(); p.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, ax) @ Matrix.Translation(-h) @ p.matrix; self.upd()
    def level(self, s, want):
        """Roll forearm and hand until the palm faces `want`."""
        P = self.rig.pose.bones; lo = P['lowerarm_' + s]; hd = (P['hand_' + s].tail - P['hand_' + s].head).normalized()
        for bone, share in (('lowerarm_', .95), ('hand_', 1.)):
            _, hh, _l, N = self.palm(s); w = want - hh * want.dot(hh)
            if w.length < .15: return
            w.normalize(); a = math.degrees(math.atan2(hh.dot(N.cross(w)), N.dot(w))) * share; self.turn(bone + s, (lo.tail - lo.head).normalized() if bone[0] == 'l' else hh, a); bone[0] == 'l' and self.aim('hand_' + s, P['hand_' + s].head + hd)
    def palm(self, s):
        """Hand axes: where the fingers point, across the knuckles towards the index, out of the palm (checked against the rest pose: fingertips and thumb lie on that side)."""
        P = self.rig.pose.bones; k = [P[f'{f}_01_{s}'].head for f in FINGERS]; mid = sum((v for v in k), Vector()) / 4; hd = (mid - P['hand_' + s].head).normalized(); lat = k[0] - k[3]; lat = (lat - hd * lat.dot(hd)).normalized(); return mid, hd, lat, (lat * (-1 if s == 'l' else 1)).cross(hd)
    def hold(self, s, pt, hd, sh, pole, r=.013, over=False, way=0, follow=0, slant=.60):
        """Bring the hand to a shaft (point, direction, radius) and close it: a fist round a handle, finger and thumb on anything thin."""
        P = self.rig.pose.bones; thin = r < .0075; want = (Vector((0, 0, -1)) if over else None); hd = (hd - sh * hd.dot(sh) * .75).normalized(); arm = ['upperarm_' + s, 'lowerarm_' + s, 'hand_' + s]; start = [P[b].matrix_basis.copy() for b in arm]; best = (9, None); self.ways = getattr(self, 'ways', {}); kept = way or self.ways.get(s, 0)      # from one phase to the next the hand stays the same way round
        def back(m):
            for b, q in zip(arm, m): P[b].matrix_basis = q
            self.upd()
        for soft, held in ((1., kept), (.65, kept), (.3, kept), (0., kept)) + (((.5, -kept),) if kept and not way else ()):                                                  # how far the wrist follows the forearm; stiffer if the hand cannot get there otherwise
            back(start); w = pt - hd * .085; way_ = held
            for it in range(16):
                self.ik('upperarm_' + s, 'lowerarm_' + s, 'hand_' + s, w, pole); lo = P['lowerarm_' + s]; fa = (P['hand_' + s].head - lo.head).normalized()
                q = fa - sh * fa.dot(sh); k_ = (.55 + .33 * min(1, max(0, (math.degrees(fa.angle(hd, 0)) - 25) / 40))) * soft; h = (hd * (1 - k_) + q.normalized() * k_).normalized() if q.length > .25 else hd
                if follow:                                                              # the hand goes on in line with the forearm; the handle may slant across the palm
                    c_ = fa.dot(sh) * (way_ or 1); c_ = max(-.18, min(slant, c_)) * (way_ or 1); u_ = (q.normalized() if q.length > .1 else hd) * math.sqrt(1 - c_ * c_) + sh * c_; h = (hd * (1 - follow * soft) + u_ * follow * soft).normalized()
                def across():
                    _, hh, lat, N = self.palm(s); tv = (sh - hh * sh.dot(hh)).normalized(); tv = tv * way_ if way_ else self.side(s, hh, tv, lat, want); return hh, lat, tv
                self.aim('hand_' + s, P['hand_' + s].head + h); hh, lat, tv = across(); a = math.degrees(math.atan2(hh.dot(lat.cross(tv)), lat.dot(tv)))
                self.turn('lowerarm_' + s, (lo.tail - lo.head).normalized(), a * .95); self.aim('hand_' + s, P['hand_' + s].head + h); hh, lat, tv = across(); self.turn('hand_' + s, hh, math.degrees(math.atan2(hh.dot(lat.cross(tv)), lat.dot(tv))))
                if it == 1 and not way_: way_ = 1 if tv.dot(sh) >= 0 else -1                          # settle which way round the hand goes on, then keep to it
                mid, hh, lat, N = self.palm(s); hold = mid + hh * .014 + N * (r + .0125)
                if thin:
                    for q in (1., 1.12, 1.25, 1.4, 1.55, 1.7):                          # bend the forefinger until the thumb can meet it
                        J = self.closed(s, 'index', lat, (34 * q, 40 * q, 22 * q)); d3 = (J[3] - J[2]).normalized(); pd = (lat * (-1 if s == 'l' else 1)).cross(d3).normalized(); T_ = J[3] - d3 * .006 + pd * (2 * r + .0147); b = P['thumb_01_' + s]; self.pinch = q; ax = (b.tail - b.head).cross(T_ - b.head).normalized(); g = min(46, math.degrees((b.tail - b.head).angle(T_ - b.head)) * .62)
                        if (T_ - (b.head + Matrix.Rotation(math.radians(g), 3, ax) @ (b.tail - b.head))).length < .053: break
                    d3 = (J[3] - J[2]).normalized(); pad = (lat * (-1 if s == 'l' else 1)).cross(d3).normalized(); hold = J[3] - d3 * .006 + pad * (r + .0062); self.pad = pad
                off = (pt - hold).length
                if off < best[0] - (.04 if held != kept else 0): best = (off, [P[b].matrix_basis.copy() for b in arm], getattr(self, 'pinch', 1), getattr(self, 'pad', None), way_)
                if off < .0008: break
                w = w + (pt - hold) * (1 if it < 5 else .6)
            if best[0] < .003: break
        off = best[0]; back(best[1]); self.pinch, self.pad = best[2], best[3]; self.ways[s] = best[4] or kept; self.gather(s, .85)
        mid, hh, lat, N = self.palm(s); sg = -1 if s == 'l' else 1
        for f, rest in zip(FINGERS, ((34, 40, 22), (54, 62, 32), (68, 78, 38), (74, 86, 40))):
            a = [g * self.pinch for g in rest] if thin and f == 'index' else rest if thin else self.wrap(s, f, lat, pt, sh, r)
            for k, g in enumerate(a): self.turn(f'{f}_0{k + 1}_{s}', lat * sg, g)
        if os.environ.get('GRIP'): print('GRIP', s, 'miss mm', round(off * 1000, 1), 'reach', round((P['hand_' + s].head - P['upperarm_' + s].head).length, 3), 'r', r)
        if thin: self.thumb(s, pt + self.pad * (r + .0085), pt)
        else:
            c0 = pt + sh * (P['index_01_' + s].head - pt).dot(sh); k = 1 if lat.dot(sh) >= 0 else -1
            self.thumb(s, [(c0 + sh * k * z + (N * math.sin(f) - hh * math.cos(f)) * (r + .0088), c0 + sh * k * z) for f in [math.radians(g) for g in range(115, -31, -5)] for z in (.012, .020, .028)], None)
    def pen(self, s, tip, ax, pole, r=.0038, grip=.031, paper=0.):
        """Writing: the pencil between thumb, forefinger and the side of the middle finger, its shaft against the big knuckle, the edge of the hand on the paper.
        The grip is worked out once, in the hand; then the hand is turned about the pencil until its edge lies on the paper and the wrist is easy. After that it only travels."""
        P = self.rig.pose.bones; sg = -1 if s == 'l' else 1; self.penF, self.penW = getattr(self, 'penF', {}), getattr(self, 'penW', {}); FB = [f'{f}_0{k}_{s}' for f in (*FINGERS, 'thumb') for k in (1, 2, 3)]; up, lo, ha = 'upperarm_' + s, 'lowerarm_' + s, 'hand_' + s
        if s not in self.penF:
            for b in FB: P[b].matrix_basis.identity()
            self.upd(); self.gather(s, .95); _, hh, lat, N = self.palm(s); cx = lat * sg; rn = random.Random(7); base = {f: self.chainpos(s, f) for f in FINGERS}
            def chain(f, lean, ang):                                                    # joints of a finger leant sideways (towards the thumb) and then bent
                J = [v.copy() for v in base[f]]; Q = Matrix.Rotation(math.radians(lean) * (1 if hh.cross(lat).dot(N) > 0 else -1), 3, N); J = [J[0] + Q @ (v - J[0]) for v in J]; ax_ = Q @ cx
                for k, g in enumerate(ang):
                    R = Matrix.Rotation(math.radians(g), 3, ax_)
                    for m in range(k + 1, 4): J[m] = J[k] + R @ (J[m] - J[k])
                return J, ax_
            PRI = ((34, 9), (38, 6), (10, 6), (0, 16), (2, 4), (46, 10), (52, 8), (6, 5), (.0125, .004))      # forefinger: three knuckles, how the pad is turned, lean; middle finger: two knuckles, lean; how far out the shaft lies at the big knuckle
            def look(x):
                J, ax_ = chain('index', x[4], x[:3]); d3 = (J[3] - J[2]).normalized(); pad = Matrix.Rotation(math.radians(x[3]), 3, d3) @ ax_.cross(d3).normalized(); C = J[3] - d3 * .0085 + pad * (r + .0062); K = J[0] + lat * x[8] + (J[1] - J[0]) * .14 - N * .002; a = (K - C).normalized(); m, _x = chain('middle', x[7], (x[5], x[6], .45 * x[6])); q = []
                for e in (.30, .45, .60, .75, .90): v = m[2].lerp(m[3], e) - C; q.append(((v - a * v.dot(a)).length, v.dot(a), v - a * v.dot(a)))
                d_, u_, v_ = min(q, key=lambda e: e[0]); ui, um = -(pad - a * pad.dot(a)).normalized(), v_.normalized(); near = min((w := J[1].lerp(J[2], e) - C, (w - a * w.dot(a)).length)[1] for e in (0, .3, .6, .9)); c = sum(((v - p) / w) ** 2 for v, (p, w) in zip(x, PRI)) * .35 + ((d_ - r - .0072) / .0008) ** 2 + ((u_ + .004) / .006) ** 2 + ((ui.dot(um) + .40) / .22) ** 2 + (max(0, r + .0078 - near) / .001) ** 2 + ((a.dot(hh) + .38) / .14) ** 2                        # the tips are out in front of the knuckles, the shaft leans back over the hand
                return c, C, a, ui, um, d_
            best = (1e9,)
            for go in range(6):
                x = [p + rn.gauss(0, w * .5) for p, w in PRI]; c = look(x)[0]; st = 1.
                for it in range(700):
                    y = list(x); k = rn.randrange(9); y[k] += rn.gauss(0, PRI[k][1] * st); e = look(y)[0]; st = max(.04, st * (1.04 if e < c else .992))
                    if e < c: x, c = y, e
                if c < best[0]: best = (c, x)
            x = best[1]; _c, C, a, ui, um, gap = look(x); self.lean(s, 'index', N, x[4]); self.lean(s, 'middle', N, x[7]); self.lean(s, 'ring', N, 4); self.lean(s, 'pinky', N, 6)
            for f, g in (('index', x[:3]), ('middle', (x[5], x[6], .45 * x[6])), ('ring', (x[5] + 10, max(66, x[6] + 18), 40)), ('pinky', (x[5] + 15, max(70, x[6] + 22), 42))):
                _c, ax_ = chain(f, dict(index=x[4], middle=x[7], ring=4, pinky=6)[f], (0, 0, 0))
                for k, e in enumerate(g): self.turn(f'{f}_0{k + 1}_{s}', ax_, e)
            ut = -(ui + um).normalized(); T_ = C + a * .006; self.thumb(s, T_ + ut * (r + .0088), T_); off = (P['index_03_' + s].tail - chain('index', x[4], x[:3])[0][3]).length; best = (0, [round(q, 3 if k == 8 else 0) for k, q in enumerate(x)], None, gap); print('GRASP', self.tag, s, best[1], 'cost', round(look(x)[0], 2), 'shaft on the finger mm', round((gap - r) * 1000, 1), 'thumb off mm', round(((P['thumb_03_' + s].tail - (T_ + ut * (r + .0088))).length) * 1000, 1), 'check', round(off * 1000, 2), 'between', round(math.degrees(ui.angle(um))), flush=True)
            H = P[ha].matrix.copy(); Hi = H.inverted(); loc = lambda v: Hi @ v; h0 = P[ha].head; pts = [(loc(h0 + hh * .016 - lat * .024 + N * .008), .013), (loc(P['pinky_02_' + s].head), .0088)] + [(loc(P[f'{f}_0{k}_{s}'].tail), .0076) for f in ('middle', 'ring', 'pinky') for k in (2, 3)] + [(loc(P['pinky_01_' + s].head), .012), (loc(P['thumb_02_' + s].tail), .0085), (Vector(), .019)]
            C_, a_, h_, l_ = loc(C), (Hi.to_3x3() @ a).normalized(), (Hi.to_3x3() @ hh).normalized(), (Hi.to_3x3() @ lat).normalized(); self.ik(up, lo, ha, tip + ax * .06 + Vector((ax.x, ax.y, 0)).normalized() * .07, pole); el = P[lo].head.copy(); reach = (P[lo].head - P[up].head).length + (P[ha].head - P[lo].head).length; best2 = (1e9,); side_ = ax.cross(Vector((0, 0, 1))).normalized(); gz = tip - Vector((0, 0, tip.z - paper))
            for ti in range(-20, 21, 5):
                for az in range(-40, 41, 10):
                    A_ = Matrix.Rotation(math.radians(az), 3, 'Z') @ (Matrix.Rotation(math.radians(ti), 3, side_) @ ax); q0 = a_.rotation_difference(A_).to_matrix()
                    for ph in range(0, 360, 5):
                        R = Matrix.Rotation(math.radians(ph), 3, A_) @ q0; W = gz + A_ * grip - R @ C_; z = [(W + R @ p).z - q - paper for p, q in pts]; low = min(z); fa = W - el; c = 60 * (min(0, low + .001) / .004) ** 2 + (z[1] / .008) ** 2 + (z[0] / .010) ** 2 + (math.degrees(fa.angle(R @ h_)) / 30) ** 2 + (ti / 14) ** 2 + (az / 18) ** 2 + (max(0, (W - P[up].head).length / reach - .97) / .02) ** 2
                        if c < best2[0]: best2 = (c, R, A_, [round(x * 1000) for x in z[:2]] + [round(low * 1000)], round(math.degrees(fa.angle(R @ h_))), (ti, az, ph))
            self.penF[s] = ({b: P[b].matrix_basis.copy() for b in FB}, best2[1], C_, l_, best2[2]); print('PEN', self.tag, s, 'edge/knuckle/lowest mm', best2[3], 'wrist', best2[4], 'turn', best2[5], 'cost', round(best2[0], 2), flush=True)
        F, R, C_, l_, A_ = self.penF[s]; W = tip + A_ * grip - R @ C_; self.ik(up, lo, ha, W, pole); fa = (P[lo].tail - P[lo].head).normalized(); u, v = self.palm(s)[2], R @ l_; u, v = (u - fa * u.dot(fa)), (v - fa * v.dot(fa)); self.turn(lo, fa, math.degrees(math.atan2(fa.dot(u.cross(v)), u.dot(v))) * .85); P[ha].matrix = Matrix.Translation(P[ha].head) @ R.to_4x4(); self.upd()
        for b, m in F.items(): P[b].matrix_basis = m
        self.upd(); self.penW[s] = (self.rig.matrix_world.to_3x3() @ A_).normalized(); miss = (P[ha].head - W).length
        if miss > .002: print('PEN MISS', self.tag, s, round(miss * 1000), 'mm', flush=True)
    def lean(self, s, f, N, deg):
        """Lean a finger sideways towards the thumb."""
        _, hh, lat, _n = self.palm(s); self.turn(f'{f}_01_{s}', N, deg * (1 if hh.cross(lat).dot(N) > 0 else -1))
    def keys(self, s, z, press):
        """Typing: every fingertip hangs just over its key; the one that strikes goes down to it."""
        P = self.rig.pose.bones; self.gather(s, .60); bad = []
        for f, hov, b2, b3 in (('index', .0125, 40, 20), ('middle', .0105, 47, 25), ('ring', .0110, 46, 25), ('pinky', .0130, 34, 18)):
            p = press.get(f, 0); lat = self.palm(s)[2]; want = z + .0070 + hov * (1 - p) - .0006 * p; a1 = next((q * .5 for q in range(-70, 150) if self.closed(s, f, lat, (q * .5, b2, b3))[3].z <= want), None)
            if a1 is None or a1 == -35: bad.append(f)
            for k, g in enumerate((20 if a1 is None else a1, b2, b3)): self.turn(f'{f}_0{k + 1}_{s}', lat * (-1 if s == 'l' else 1), g)
        mid, hh, lat, N = self.palm(s); j = P['index_02_' + s].head; t = []
        for q in (0, .5, 1, 1.6): w_ = j + lat * (.020 - .004 * q) - hh * (.004 + .014 * q); w_.z = z + .0085 + .004 * (1 - press.get('thumb', 0)); t.append((w_, mid))
        self.thumb(s, t, None); bad and print('KEYS', self.tag, s, 'out of reach', bad, flush=True)
    def gather(self, s, k):
        """Bring spread fingers side by side."""
        _, hh, lat, N = self.palm(s)
        for f, lean in zip(FINGERS, (2, 0, -2, -4)):
            b = self.rig.pose.bones[f'{f}_01_{s}']; d = b.tail - b.head; d = (d - N * d.dot(N)).normalized(); a = math.degrees(math.atan2(d.cross(hh).dot(N), d.dot(hh))); self.turn(b.name, N, a * k)
    def side(self, s, hh, tv, lat, want):
        """Which way round the hand goes on: the nearer way, or with the palm facing `want`."""
        if want is None: return tv if tv.dot(lat) >= 0 else -tv
        return tv if (tv * (-1 if s == 'l' else 1)).cross(hh).dot(want) >= 0 else -tv
    def chainpos(self, s, f): P = self.rig.pose.bones; b = [P[f'{f}_0{k}_{s}'] for k in (1, 2, 3)]; return [b[0].head.copy(), b[1].head.copy(), b[2].head.copy(), b[2].tail.copy()]
    def closed(self, s, f, lat, ang):
        """Joints of a finger after bending each knuckle by ang, without touching the rig."""
        J = self.chainpos(s, f); ax = lat * (-1 if s == 'l' else 1)
        for k, g in enumerate(ang):
            R = Matrix.Rotation(math.radians(g), 3, ax)
            for m in range(k + 1, 4): J[m] = J[k] + R @ (J[m] - J[k])
        return J
    def wrap(self, s, f, lat, pt, sh, r):
        """Close the knuckles together; each stops when the finger beyond it meets the handle."""
        a, free, lim, sp, rf = [dict(ring=-14., pinky=-24.).get(f, -8.), 4. if f != 'pinky' else 0., 4. if f != 'pinky' else 0.], [True] * 3, (88, 104, 68), (2., 2.4, 1.5), (.0092, .0082, .0074)
        for _ in range(60):
            for k in range(3):
                if free[k]: a[k] = min(lim[k], a[k] + sp[k])
            J = self.closed(s, f, lat, a)
            for m in range(3):
                d = min(((q := J[m].lerp(J[m + 1], t) - pt) - sh * q.dot(sh)).length for t in (.35, .6, .85, 1.))
                if d <= r + rf[m]:
                    for k in range(m + 1): free[k] = False
            if not any(free) or all(not v or a[k] >= lim[k] for k, v in enumerate(free)): break
        return a
    def thumb(self, s, T, c):
        """Lay the ball of the thumb at T, bowed away from the thing held at c. T may be a list of (T, c), best first: the first within reach is used."""
        P = self.rig.pose.bones; b1, b2, b3 = (P[f'thumb_0{k}_{s}'] for k in (1, 2, 3)); h = b1.head.copy(); d0 = b1.tail - h; l1, l2 = (b3.head - b2.head).length, (b3.tail - b3.head).length * .86
        def swung(t): ang = math.degrees(d0.angle(t - h, 0)); ax = d0.cross(t - h); g = min(46, ang * .62); return ax.normalized() if ax.length > 1e-7 else d0.orthogonal().normalized(), g, h + Matrix.Rotation(math.radians(g), 3, ax) @ d0
        T = T if isinstance(T, list) else [(T, c)]; need = [(t - swung(t)[2]).length for t, _c in T]; ok = [i for i, q in enumerate(need) if q < (l1 + l2) * .985]; n = ok[0] if ok else min(range(len(T)), key=lambda i: need[i]); T, c = T[n]; ax, g, a = swung(T); self.turn(b1.name, ax, g)
        a = b2.head.copy(); d = T - a; L_ = min(d.length, (l1 + l2) * .985); d.normalize(); co = max(-1, min(1, (l1 * l1 + L_ * L_ - l2 * l2) / (2 * l1 * L_))); pv = (a + d * L_ * .5) - c; pv = pv - d * pv.dot(d); pv = pv.normalized() if pv.length > 1e-5 else d.orthogonal(); e = a + d * (l1 * co) + pv * (l1 * math.sqrt(max(0, 1 - co * co))); self.aim(b2.name, e); self.aim(b3.name, T)
        if os.environ.get('GRIP'): print('THUMB', s, 'choice', n, 'miss mm', round(max(0, (T - a).length - (l1 + l2)) * 1000, 1))
    def hand(self, s): return self.rig.matrix_world @ self.rig.pose.bones['hand_' + s].tail

    # --- the performance: stand, move into the first pose, repeat the action while the clothes follow
    STEP, LEAD, SETTLE = 3, 26, 16
    def run(self, goals, loop=True, colliders=(), floor=0.0):
        sc = bpy.context.scene; P = self.rig.pose.bones; n = len(goals); reps = 2 if loop else 1; bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
        for p in P: p.matrix_basis.identity()
        self.upd()
        for s, sx in (('l', 1), ('r', -1)): self.ik('thigh_' + s, 'calf_' + s, 'foot_' + s, self.A((sx * .075, -.02, .075)), self.A((sx * .1, 2.0, .5))); self.ik('upperarm_' + s, 'lowerarm_' + s, 'hand_' + s, self.A((sx * .33, .16, .92)), self.A((sx * .9, -.5, .8)))
        start = {p.name: p.matrix_basis.copy() for p in P}
        for p in P: p.rotation_mode = 'QUATERNION'
        f0 = self.LEAD + self.SETTLE * (1 if loop else 4); keys = [(1, start), (self.LEAD, goals[0]), (f0, goals[0])];      # a movement that does not repeat gets longer for the cloth to hang still first
        keys += [(f0 + (r * n + i) * self.STEP, goals[i]) for r in range(reps) for i in range(n) if r or i]; last = {p.name: None for p in P}
        for fr, src in keys:
            for p in P:
                l, q, _s = src[p.name].decompose()
                if last[p.name]: q.make_compatible(last[p.name])
                last[p.name] = q; p.location = l; p.rotation_quaternion = q; p.keyframe_insert('location', frame=fr); p.keyframe_insert('rotation_quaternion', frame=fr)
        end = keys[-1][0]; sc.frame_start, sc.frame_end = 1, end; rec = {f0 + ((reps - 1) * n + i) * self.STEP: i for i in range(n)}; self.tie = min(6, n // 3) if loop else 0; pre = {f0 + i * self.STEP: i for i in range(n - self.tie, n)} if loop else {}; self.early = {}
        c = self.o['collider']; c.hide_render = True; c.modifiers.new('hit', 'COLLISION'); c.collision.thickness_outer = .010; c.collision.cloth_friction = 12
        t = self.o['torso']; t.hide_render = True; t.modifiers.new('hit', 'COLLISION'); t.collision.thickness_outer = .003; t.collision.cloth_friction = 6
        me = bpy.data.meshes.new('fl'); me.from_pydata([(-9, -9, floor), (9, -9, floor), (9, 9, floor), (-9, 9, floor)], [], [(0, 1, 2, 3)]); fl = bpy.data.objects.new('fl', me); sc.collection.objects.link(fl); fl.hide_render = True; fl.modifiers.new('hit', 'COLLISION'); fl.collision.thickness_outer = .006; fl.collision.cloth_friction = 25
        for o in colliders: o.modifiers.new('hit', 'COLLISION'); o.collision.thickness_outer = .008
        hs, hb = bpy.data.collections.new('hitskirt'), bpy.data.collections.new('hitblouse'); [hs.objects.link(o) for o in (c, fl, *colliders)]; hb.objects.link(t); self.hits = (hs, hb)
        self.cloth_setup(end); self.shapes = {}; self.headM = [None] * n
        for f in range(1, end + 1):
            sc.frame_set(f)
            if f in pre: self.record(pre[f], n, self.early)
            if f in rec: self.record(rec[f], n)
        for k, e in self.early.items():                                              # so that the cloth does not jump where the loop closes
            for i, a in e.items(): w_ = (i - (n - self.tie) + 1) / (self.tie + 1); w_ = w_ * w_ * (3 - 2 * w_); self.seam = max(getattr(self, 'seam', 0), float(np.linalg.norm(self.shapes[k][i] - a, axis=1).max())); self.shapes[k][i] = self.shapes[k][i] * (1 - w_) + a * w_
        self.finish(); bpy.data.objects.remove(fl); [bpy.data.collections.remove(h) for h in self.hits]; return self

    def cloth_setup(self, end):
        if not self.skirt: return self.cloth_top(end)
        m = self.skirt.modifiers.new('cloth', 'CLOTH'); s = m.settings; s.quality = 7; s.mass = .32; s.tension_stiffness = 18; s.compression_stiffness = 18; s.shear_stiffness = 6; s.bending_stiffness = 6; s.air_damping = 2.2; s.vertex_group_mass = 'pin'; m.collision_settings.use_self_collision = False; m.collision_settings.distance_min = .008; m.collision_settings.collision_quality = 4; m.point_cache.frame_start, m.point_cache.frame_end = 1, end; m.collision_settings.collection = self.hits[0]
        if self.seated and self.era in ('1935', '1970'): s.shrink_min = -.13                       # cut generously, so that it still covers the knee when she sits
        if self.kneeling:                                                               # cloth that has to go somewhere: let it crumple instead of lying in a disc
            s.bending_stiffness = 14; s.tension_stiffness = 16; s.compression_stiffness = 16; s.shear_stiffness = 6; s.quality = 9; m.collision_settings.use_self_collision = True; m.collision_settings.self_distance_min = .010; m.collision_settings.self_friction = 8
        self.cloth_top(end)
    def cloth_top(self, end):
        m = self.o['blouse'].modifiers.new('cloth', 'CLOTH'); s = m.settings; s.quality = 7; s.mass = .11; s.tension_stiffness = 14; s.compression_stiffness = 9; s.shear_stiffness = 4; s.bending_stiffness = .22; s.tension_damping = 4; s.compression_damping = 4; s.shear_damping = 4; s.air_damping = 1.6; s.vertex_group_mass = 'pinb'; s.shrink_min = -.11; m.collision_settings.use_self_collision = False; m.collision_settings.distance_min = .004; m.collision_settings.collision_quality = 3; m.collision_settings.collection = self.hits[1]; m.point_cache.frame_start, m.point_cache.frame_end = 1, end

    def record(self, i, n, early=None):
        dg = bpy.context.evaluated_depsgraph_get(); hb = self.rig.pose.bones['head']; self.headM[i] = (self.rig.matrix_world @ hb.matrix @ self.rest['head'].inverted()).copy()
        for k, o in self.o.items():
            if o.type != 'MESH' or k in ('collider', 'torso'): continue
            e = o.evaluated_get(dg); me = e.data; a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', a); a = a.reshape(-1, 3); M = np.array(e.matrix_world); a = a @ M[:3, :3].T + M[:3, 3]
            if early is not None: early.setdefault(k, {})[i] = a.astype(np.float32); continue
            if k not in self.shapes: self.shapes[k] = np.zeros((n, *a.shape), np.float32)
            self.shapes[k][i] = a

    def thin_nape(self, sd):
        """The few loose wisps low on the neck: single hairs, or the fire turns them into one bright curl."""
        if self.like not in ('1900', '1935'): return
        L_ = np.array([c.points_length for c in sd.curves]); at_ = np.concatenate([[0], np.cumsum(L_)[:-1]]); P_ = np.empty(len(sd.points) * 3, np.float32); sd.position_data.foreach_get('vector', P_); P_ = P_.reshape(-1, 3); r = sd.attributes['radius']; q = np.empty(len(sd.points), np.float32); r.data.foreach_get('value', q); k = 0
        for a, n in zip(at_, L_):
            if n == 12 and P_[a, 1] > -.060 and P_[a, 2] < 1.452: q[a:a + n] *= .30; k += 1
        r.data.foreach_set('value', q); print('NAPE', k)

    def close_waist(self):
        """A bent back leaves the waistband standing off it: draw the band in to the bodice, and let the skirt below follow."""
        if self.era == '2026m':                                                 # his shirt is tucked in: what goes down inside the trousers stays inside them
            z = np.array([v.co.z for v in self.o['blouse'].data.vertices]); top = max(v.co.z for v in self.o['legs'].data.vertices); k = np.clip((top + .002 - z) / .016, 0, 1); q = np.where(k > 0)[0]; B = self.shapes['blouse']
            for i in range(len(B)): c = B[i][q].mean(0); B[i][q] += ((c - B[i][q]) * np.array((1, 1, 0)) * (.22 * k[q])[:, None]).astype(np.float32)
            print('TUCK', len(q), round(float(top), 3))
        K = self.shapes.get('collar')
        if self.era != '1935' and K is not None and len(K[0]) % 64 == 0:         # when the head goes down the neckband rides up at the nape: a longer foot to it, inside, so that nothing opens underneath
            for i in range(len(K)): R_ = K[i].reshape(-1, 64, 3); c0, c3 = R_[0].mean(0), R_[3].mean(0); d_ = (c0 - c3) / max(1e-6, np.linalg.norm(c0 - c3)); R_[1] += (d_ * .010 - (R_[1] - R_[1].mean(0)) * .05).astype(np.float32); R_[0] += (d_ * .030 - (R_[0] - c0) * .17).astype(np.float32); K[i] = R_.reshape(-1, 3)
        if not self.skirt: return
        S, B = self.shapes[self.E['skirt']], self.shapes['blouse']; nu, nv = self.skirt['nu'], self.skirt['nv']; F = [tuple(p.vertices) for p in self.o['blouse'].data.polygons]; R = np.array([v.co.z for v in self.skirt.data.vertices]).reshape(nv + 1, nu)[:, 0]; w = np.clip(1 - (R[0] - R - .035) / .20, 0, 1); w = (w * w * (3 - 2 * w))[:, None, None]; k = np.exp(-(np.arange(-9, 10) / 3.5) ** 2); k /= k.sum(); far = 0
        for i in range(len(S)):
            T = BVHTree.FromPolygons([Vector(q) for q in B[i]], F); D = np.zeros((nu, 3))
            for c in range(nu):
                p = Vector(S[i][c]); q, _n, _k, d = T.find_nearest(p)
                if q is None or d < .009: continue
                far = max(far, d); D[c] = (q - p) * (1 - .007 / d) * min(1, .11 / d)
            D = np.stack([np.convolve(np.concatenate([D[-9:, x], D[:, x], D[:9, x]]), k, 'valid') for x in range(3)], 1); S[i] += (w * D[None]).reshape(-1, 3).astype(np.float32)
            if self.era[:4] == '1970':                                           # a nylon overall is cut in one: nothing may show between the two halves
                k2 = np.exp(-(np.arange(-9, 10) / 1.6) ** 2); k2 /= k2.sum(); w2 = np.clip(1 - (R[0] - R - .030) / .13, 0, 1); w2 = (w2 * w2 * (3 - 2 * w2))[:, None, None]
                for _r in range(2):
                    D = np.zeros((nu, 3))
                    for c in range(nu):
                        p = Vector(S[i][c]); q, _n, _k, d = T.find_nearest(p)
                        if q is not None and d > .0055: D[c] = (q - p) * (1 - .0045 / d)
                    D = np.stack([np.convolve(np.concatenate([D[-9:, x], D[:, x], D[:9, x]]), k2, 'valid') for x in range(3)], 1); S[i] += (w2 * D[None]).reshape(-1, 3).astype(np.float32)
        print('WAIST', self.tag, 'gap closed', round(far * 1000), 'mm')
        if self.era[:4] == '1970':                                               # a thigh in tights must not come through a nylon skirt: whatever ends up inside the leg goes back outside it
            L, FL = self.shapes['legs'], [tuple(p.vertices) for p in self.o['legs'].data.polygons]; hit = 0
            for i in range(len(S)):
                T = BVHTree.FromPolygons([Vector(q) for q in L[i]], FL); g = S[i].reshape(nv + 1, nu, 3); D = np.zeros((nv + 1, nu, 3))
                for r in range(nv + 1):
                    for c in range(nu):
                        p = Vector(g[r, c]); q, n, _k, d = T.find_nearest(p, .07)
                        if q is None: continue
                        s = (p - q).dot(n)
                        if s < .014 and d < .070: D[r, c] = q + n * .014 - p; hit += s < 0
                m = np.linalg.norm(D, axis=2, keepdims=True); E = D.copy()
                for _r in range(3): E = np.maximum(m > 0, 0) * D + (m == 0) * .25 * (np.roll(E, 1, 1) + np.roll(E, -1, 1) + np.concatenate([E[:1], E[:-1]]) + np.concatenate([E[1:], E[-1:]]))      # the cloth round about gives a little too
                S[i] += E.reshape(-1, 3).astype(np.float32)
            print('THIGH', 'points put back outside', hit)

    def finish(self):
        """Swap the rig for plain meshes that can be set to any recorded phase."""
        self.close_waist()
        dg = bpy.context.evaluated_depsgraph_get(); out = {}; M = wardrobe(self.era, dict(self.rig.items()))
        for n, o in self.o.items():
            if o.type != 'MESH' or n in ('collider', 'torso'): continue
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.materials.clear(); rest = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', rest); at_ = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); at_.data.foreach_set('vector', rest); self.restco = getattr(self, 'restco', {}); self.restco[n] = rest.reshape(-1, 3).copy(); k = {'yoke': 'under', 'cuff_l': 'under', 'cuff_r': 'under', 'collar': 'under', 'shoes': 'boots', self.E['bun']: 'hair', self.E['skirt']: 'skirt'}.get(n, n); me.materials.append(M[k]); q = bpy.data.objects.new(f'{self.tag}_{n}', me); [setattr(p, 'use_smooth', True) for p in me.polygons]; out[n] = q
        self.nu, self.nv = (self.skirt['nu'], self.skirt['nv']) if self.skirt else (0, 0)
        sd = self.o['strands_' + self.like].data.copy(); sd.materials.clear(); sd.materials.append(M['strands']); self.thin_nape(sd); self.strands = bpy.data.objects.new(f'{self.tag}_strands', sd); bpy.context.scene.collection.objects.link(self.strands)
        for o in list(self.o.values()): bpy.data.objects.remove(o)
        for o in out.values(): bpy.context.scene.collection.objects.link(o)
        sk = out.get(self.E['skirt'])
        if sk: s = sk.modifiers.new('s', 'SMOOTH'); s.iterations = 3; s.factor = .4; u = sk.modifiers.new('u', 'SUBSURF'); u.levels = u.render_levels = 1; t = sk.modifiers.new('t', 'SOLIDIFY'); t.thickness = .003
        if self.era == '1900':                                                # nothing above the boot shows under the long skirt, so a calf is not there to come through it
            o = out['legs']; g = o.vertex_groups.new(name='seen'); g.add([i for i, z in enumerate(self.restco['legs'][:, 2]) if z < .22], 1, 'REPLACE'); k = o.modifiers.new('k', 'MASK'); k.vertex_group = 'seen'; print('LEGS', len(o.vertex_groups), g.index, len(self.restco['legs']), sum(self.restco['legs'][:, 2] < .22))
        for n in ('skin', 'blouse', 'legs', 'hair'): u = out[n].modifiers.new('u', 'SUBSURF'); u.levels = u.render_levels = 1
        self.parts = out; self.apron = self.band = None; self.E['apron'] and self.make_apron(M['apron']); self.E.get('belt') and self.make_belt(M['skirt']); t = out['blouse'].modifiers.new('t', 'SOLIDIFY'); t.thickness = .0014; self.baked = list(out.values()) + [q for q in (self.apron, self.band, self.strands) if q]; self.show(0)

    def make_apron(self, m):
        a0, a1, t0, t1 = self.E['apron']; nu, nv = self.nu, self.nv; ang = lambda i: ((360 * i / nu + 90 + 180) % 360) - 180; self.cols = sorted([i for i in range(nu) if a0 <= ang(i) <= a1], key=ang); self.rows = list(range(int(t0 * nv), int(t1 * nv) + 1)); c, r = len(self.cols), len(self.rows)
        me = bpy.data.meshes.new('apron'); me.from_pydata([(0, 0, j + i * .01) for j in range(r) for i in range(c)], [], [(j * c + i, (j + 1) * c + i, (j + 1) * c + i + 1, j * c + i + 1) for j in range(r - 1) for i in range(c - 1)]); o = obj(f'{self.tag}_apron', me, m, smooth=True); s = o.modifiers.new('s', 'SMOOTH'); s.iterations = 4; s.factor = .4; u = o.modifiers.new('u', 'SUBSURF'); u.levels = u.render_levels = 1; t = o.modifiers.new('t', 'SOLIDIFY'); t.thickness = .0025; self.apron = o
        at_ = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); R_ = self.restco[self.E['skirt']]; at_.data.foreach_set('vector', np.array([R_[j * nu + i] for j in self.rows for i in self.cols], np.float32).ravel())
        # waistband all the way round, tied in a bow at the back with two hanging ends
        self.back = max(range(nu), key=lambda i: math.sin(2 * math.pi * i / nu)); V = 2 * nu + 4 * 24 * 2; F = [(i, nu + i, nu + (i + 1) % nu, (i + 1) % nu) for i in range(nu)]; k0 = 2 * nu
        for r_ in range(4): F += [(k0 + 48 * r_ + 2 * i, k0 + 48 * r_ + 2 * i + 1, k0 + 48 * r_ + 2 * i + 3, k0 + 48 * r_ + 2 * i + 2) for i in range(23)]
        me = bpy.data.meshes.new('band'); me.from_pydata([(0, 0, i * .001) for i in range(V)], [], F); at_ = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); at_.data.foreach_set('vector', np.random.default_rng(1).normal(0, .02, V * 3).astype(np.float32) + np.tile((0, 0, 1.), V).astype(np.float32)); o = obj(f'{self.tag}_band', me, m, smooth=True); t = o.modifiers.new('t', 'SOLIDIFY'); t.thickness = .0016; t.offset = 0; self.band = o

    def make_belt(self, m):
        """The seam where the overall is taken in at the waist: a band of the same stuff, no bow."""
        nu = self.nu; me = bpy.data.meshes.new('band'); me.from_pydata([(0, 0, i * .001) for i in range(2 * nu)], [], [(i, nu + i, nu + (i + 1) % nu, (i + 1) % nu) for i in range(nu)]); at_ = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); at_.data.foreach_set('vector', self.restco[self.E['skirt']][:2 * nu].astype(np.float32).ravel()); o = obj(f'{self.tag}_band', me, m, smooth=True); t = o.modifiers.new('t', 'SOLIDIFY'); t.thickness = .0016; t.offset = 0; self.band = o

    def show(self, i):
        for n, o in self.parts.items(): o.data.vertices.foreach_set('co', self.shapes[n][i].ravel()); o.data.update()
        self.strands.matrix_world = self.headM[i]
        if self.band and not self.apron: v = self.shapes[self.E['skirt']][i]; nu = self.nu; r0, r2 = v[:nu], v[2 * nu:3 * nu]; out = lambda r: r + (r - r.mean(0)) / np.linalg.norm(r - r.mean(0), axis=1, keepdims=True) * .0035; up = (r0 - r2).mean(0); up /= np.linalg.norm(up); self.band.data.vertices.foreach_set('co', np.concatenate([out(r0) + up * .004, out(r2) + up * .002]).astype(np.float32).ravel()); self.band.data.update()
        if not self.apron: return bpy.context.view_layer.update()
        me = self.parts[self.E['skirt']].data; k = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('normal', k); k = k.reshape(-1, 3); v = self.shapes[self.E['skirt']][i]; idx = np.array([[j * self.nu + c for c in self.cols] for j in self.rows]).ravel(); mid = (len(self.cols) - 1) / 2; e = np.tile(1 - np.abs(np.arange(len(self.cols)) - mid) / (mid + .01), len(self.rows))
        if not hasattr(self, 'apn'): self.apn = np.array([noise.noise(Vector(v[q]) * 14) for q in idx])
        a = v[idx] + k[idx] * (.007 + .006 * self.apn + .004 * e)[:, None]; self.apron.data.vertices.foreach_set('co', a.astype(np.float32).ravel()); self.apron.data.update(); self.strands.matrix_world = self.headM[i]
        nu = self.nu; r0, r2 = v[:nu], v[2 * nu:3 * nu]; c = r0.mean(0); out = lambda r: r + (r - r.mean(0)) / np.linalg.norm(r - r.mean(0), axis=1, keepdims=True) * .0035; up = (r0 - r2).mean(0); up /= np.linalg.norm(up); B_ = self.back; O = out(r0)[B_] - up * .012; bk = O - c; bk -= up * bk.dot(up); bk /= np.linalg.norm(bk); sd = np.cross(up, bk); T = np.linspace(0, 1, 24)[:, None]; dn = np.array((0, 0, -1.)); pts = [out(r0) + up * .006, out(r2) + up * .004]
        for sg in (1, -1):                                                              # loops
            a_ = 2 * np.pi * T; mid = O + bk * .012 + sd * sg * (.062 * np.sin(a_ / 2) ** 2) + bk * .016 * np.sin(a_) - up * .020 * np.sin(a_ / 2) ** 2; pts.append(np.stack([mid + up * (.010 + .010 * np.sin(a_ / 2)), mid - up * (.010 + .010 * np.sin(a_ / 2))], 1).reshape(-1, 3))
        sk_, kn = v.reshape(-1, nu, 3), k.reshape(-1, nu, 3)
        for sg, L_ in ((1, 17), (-1, 14)):                                              # ends lie on the skirt
            j = np.linspace(0, L_, 24); j0 = np.floor(j).astype(int); f_ = (j - j0)[:, None]; q = lambda col: (sk_[j0, col] * (1 - f_) + sk_[j0 + 1, col] * f_) + kn[j0, col] * .012; c0, c1 = (B_ + sg * 2) % nu, (B_ + sg * 4) % nu; A_, C_ = q(c0), q(c1); g_ = (A_ + C_) / 2; w_ = (C_ - A_); w_ /= np.linalg.norm(w_, axis=1, keepdims=True); g_ = g_ * np.minimum(1, T * 6) + (O + bk * .012) * (1 - np.minimum(1, T * 6)); pts.append(np.stack([g_ - w_ * .012, g_ + w_ * .012], 1).reshape(-1, 3))
        self.band.data.vertices.foreach_set('co', np.concatenate(pts).astype(np.float32).ravel()); self.band.data.update(); bpy.context.view_layer.update()
