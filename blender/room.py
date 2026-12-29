"""The room: a former weaver's cottage north of Manchester, looking at the chimney breast.
x runs right, y away from the camera, z up, in metres. Left wall faces east onto the street."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import surfaces as sf, decor

W, D, H = 4.6, 4.0, 2.42
BX0, BX1, BY = 1.18, 2.78, 3.62            # chimney breast
DX0, DX1, DH = 3.30, 4.08, 1.98            # doorway to the old loom-shop, now the scullery
WY0, WY1, WZ0, WZ1 = 2.30, 3.40, 0.98, 2.06  # window in the left wall
LAMP = Vector((2.12, 2.35, 1.90)); BEAM_Z = 2.22
SKY = 3.1
AIR = .17                                   # how far back the airer hangs, clear of the lamp
WIRED, PAPERED = 1933, 1934.4              # the house gets electricity; the walls get new paper
ALL = (0, 9999)

def paper(name, wallaxis=0): return MATS.get(name) or sf.paper(name, tuple(LAMP), PAPERED, H)
def limewash(name): return MATS.get(name) or sf.lime(name, (LAMP.x, LAMP.y, 2.38), PAPERED)

def materials():
    g = globals(); w = sf.wood
    g['IRON'] = sf.iron(); g['STEEL'] = sf.steel(); g['ZINC'] = sf.zinc(); g['BRASS'] = sf.yellow('brass', (.70, .49, .20), (.085, .050, .022)); g['COPPER'] = sf.yellow('coppermetal', (.64, .29, .16), (.075, .035, .022)); g['LEAD'] = mat('lead', (.13, .13, .14), .6, .5, vary=.2)
    g['PINE'] = w('pine', 'oak_veneer_01', .62, (1.0, .88, .70), sat=.72, val=.92, scrub=.35, grease=.50, rot=(0, 0, math.pi / 2)); g['PINE_WET'] = w('pinewet', 'oak_veneer_01', .55, (.72, .58, .42), sat=.7, val=.62, rough=-.2, scrub=.2, grease=.5, rot=(0, 0, math.pi / 2)); g['SYCAMORE'] = w('sycamore', 'oak_veneer_01', .8, (1.0, .90, .76), sat=.42, val=.86, scrub=.3, grease=.35)
    g['OAK'] = w('oak', 'fine_grained_wood', .7, (1.0, .80, .62), sat=.9, val=1.5, scrub=.35, grease=.4); g['DARKWOOD'] = w('darkwood', 'dark_wood', .8, (.42, .33, .29), rough=-.15, scrub=.15)
    g['FLAG'] = sf.flag(); g['MORTAR'] = mat('mortar', (.030, .025, .020), .95, bump=.6, bscale=80); g['WHITEBRICK'] = sf.brick(); g['BRICK'] = tmat('brick', 'red_brick_03', 1.4, (.55, .45, .42), bump=1)
    g['LINEN'] = sf.cloth('linen', (.76, .725, .64)); g['TOWEL'] = sf.cloth('towel', (.52, .47, .38), 'waffle_pique_cotton', .25, stain=.35)
    g['WHITEWARE'] = mat('whiteware', (.66, .63, .55), .14, vary=.08, bscale=30, **{'Coat Weight': .5}); g['STONEWARE'] = mat('stoneware', (.27, .15, .07), .28, vary=.35, bump=.1, bscale=20, **{'Coat Weight': .3}); g['BLUEWARE'] = willow()
    g['TRIM'] = sf.paint('trim', (.040, .021, .012), (.300, .345, .235), .24, .55, PAPERED, grain=True); g['DADO'] = sf.paint('dado', (.046, .025, .014), (.315, .360, .250), .28, .6, PAPERED, grain=True); g['CUPBOARD'] = sf.paint('cupboard', (.055, .029, .016), (.56, .49, .34), .26, .5, PAPERED, grain=True); g['WHITEPAINT'] = sf.paint('whitepaint', (.40, .35, .26), (.66, .62, .51), .32, .45, PAPERED)

def willow():
    """Blue transfer print on white, good enough for a plate across the room."""
    g = sf.G('blueware'); x, y, z = g.xyz(g.obj()); r = g.m('SQRT', g.m('ADD', g.m('MULTIPLY', x, x), g.m('MULTIPLY', y, y))); q = g.m('DIVIDE', r, .105); fine = g.ramp(g.noise(95, 4), .46, .54); big = g.ramp(g.noise(34, 5, rough=.65), .47, .53); rim = g.m('MULTIPLY', g.ramp(q, .66, .68), g.ramp(q, .97, .95)); line = g.m('MAXIMUM', g.m('MULTIPLY', g.ramp(q, .60, .615), g.ramp(q, .655, .64)), g.ramp(q, .95, .965)); mid = g.m('MULTIPLY', big, g.ramp(q, .56, .52)); a = g.m('MAXIMUM', g.m('MULTIPLY', rim, g.m('ADD', .45, g.m('MULTIPLY', fine, .5))), g.m('MAXIMUM', line, g.m('MULTIPLY', mid, .8)), clamp=True); return g.done(g.mix(a, (.62, .62, .58), (.045, .075, .20)), .12, Coat_Weight=.5)

# ---------------------------------------------------------------- shell
def shell():
    P1, P2 = paper('paper', 0), None
    def wall(name, verts, m, wave=.0055, res=.07):
        A, B, C, D_ = (Vector(v) for v in verts); nu, nv = max(2, int((B - A).length / res)), max(2, int((D_ - A).length / res)); nr = (B - A).cross(D_ - A).normalized(); V = []
        for j in range(nv + 1):
            for i in range(nu + 1):
                u, v = i / nu, j / nv; p = A.lerp(B, u).lerp(D_.lerp(C, u), v); e = min(1, min(u, 1 - u) * nu / 2.5, min(v, 1 - v) * nv / 2.5); V.append(p + nr * (wave * e * (noise.noise(p * 1.25) * 1.3 + .35 * noise.noise(p * 4.1))))
        me = bpy.data.meshes.new(name); me.from_pydata(V, [], [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]); return obj(name, me, m, smooth=True)
    def boards(name, a, b, z1, out, m=None):
        """Tongue-and-groove boarding with a bead on every joint, from a to b along the wall."""
        a, b, out = Vector((*a, 0)), Vector((*b, 0)), Vector((*out, 0)); L_ = (b - a).length; d = (b - a).normalized(); pr = []; x = 0; rn = random.Random(len(name) * 7 + int(L_ * 100))
        while x < L_:
            w = min(.092, L_ - x); k = rn.uniform(0, .0016); pr += [(x, -.004), (x + .0025, k), (x + w - .017, k), (x + w - .0155, -.004 + k), (x + w - .0125, .0005 + k), (x + w - .0085, .0022 + k), (x + w - .0045, .0005 + k), (x + w - .0015, -.004 + k)] if w > .03 else [(x, 0), (x + w, 0)]; x += w
        V = [a + d * u + out * (.012 + h) + Vector((0, 0, z)) for z in (0, z1 * .5, z1) for u, h in pr]; n = len(pr); me = bpy.data.meshes.new(name); me.from_pydata(V, [], [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(2) for i in range(n - 1)]); return obj(name, me, m or DADO)
    def rect_y(name, x0, x1, z0, z1, y, m): return wall(name, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], m)
    def rect_x(name, y0, y1, z0, z1, x, m): return wall(name, [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], m)
    dz = .92
    def rail(name, a, b, out):
        """Moulded dado rail."""
        a, b, out = Vector((*a, dz)), Vector((*b, dz)), Vector((*out, 0)); pr = [(.0, -.030), (.016, -.030), (.018, -.020), (.026, -.014), (.030, -.004), (.030, .004), (.036, .010), (.036, .020), (.030, .026), (.0, .028)]; V = [q + out * u + Vector((0, 0, v)) for q in (a, b) for u, v in pr]; n = len(pr); me = bpy.data.meshes.new(name); me.from_pydata(V, [], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]); return obj(name, me, TRIM)
    for n, x0, x1, y in (('alcove', 0, BX0, D), ('right', BX1, DX0, D), ('far_r', DX1, W, D)):
        rect_y('p_' + n, x0, x1, dz, H, y, P1); boards('d_' + n, (x0, y), (x1, y), dz, (0, -1)); rail('dr_' + n, (x0, y), (x1, y), (0, -1)); box('sk_' + n, ((x0 + x1) / 2, y - .018, .07), (x1 - x0, .022, .14), TRIM, .006)
    rect_y('p_overdoor', DX0, DX1, DH, H, D, P1)
    rect_y('p_breast', BX0, BX1, 1.2, H, BY, P1); rect_x('p_br_l', BY, D, 0, H, BX0, P1); rect_x('p_br_r', BY, D, 0, H, BX1, P1)
    y0 = -1.6
    rect_x('p_left_a', y0, WY0, dz, H, 0, P1); rect_x('p_left_b', WY1, D, dz, H, 0, P1); rect_x('p_left_u', WY0, WY1, WZ1, H, 0, P1); boards('d_left', (0, y0), (0, D), dz, (1, 0)); rect_x('d_left2', WY0, WY1, dz, WZ0, .004, DADO); box('lwall', (-.17, (y0 + D) / 2, .42), (.32, D - y0 + .4, 1.06), WHITEBRICK, 0); box('sk_left', (.018, (y0 + D) / 2, .07), (.022, D - y0, .14), TRIM, .006); box('sk_rightw', (W - .018, (y0 + D) / 2, .07), (.022, D - y0, .14), TRIM, .006); rail('dr_left_a', (0, y0), (0, WY0), (1, 0)); rail('dr_left_b', (0, WY1), (0, D), (1, 0))
    rect_x('p_rightw', y0, D, dz, H, W, P1); boards('d_rightw', (W, y0), (W, D), dz, (-1, 0)); rail('dr_rightw', (W, y0), (W, D), (-1, 0)); back = rect_y('p_back', 0, W, 0, H, y0, P1); back.visible_camera = False
    # ceiling boards, joists, one big beam carrying the lamp
    LW = limewash('limewash'); wall('ceil', [(0, y0, H), (W, y0, H), (W, D, H), (0, D, H)], LW)
    for i in range(11): timber(f'joist{i}', (.18 + i * .43, y0, H - .05), (.18 + i * .43 + .02 * (-1) ** i, D + .02, H - .05), .066, .102, sf.MATS.get('limejoist') or sf.lime('limejoist', (LAMP.x, LAMP.y, 2.38), PAPERED, grain='y'), seed=i + 3, wane=.010)
    timber('beam', (-.02, LAMP.y, H - .10), (W + .02, LAMP.y, H - .10), .19, .20, sf.lime('limebeam', (LAMP.x, LAMP.y, 2.38), PAPERED, grain='x'), seed=1, wane=.026)
    for x_, z_ in ((.74, -.02), (1.31, -.055), (2.83, -.03), (3.46, -.06)): tube('hook', [(x_, LAMP.y - .096, BEAM_Z + .07 + z_), (x_, LAMP.y - .112, BEAM_Z + .06 + z_), (x_, LAMP.y - .124, BEAM_Z + .035 + z_), (x_ + .004, LAMP.y - .136, BEAM_Z + .030 + z_), (x_ + .004, LAMP.y - .146, BEAM_Z + .045 + z_)], .0032, IRON)
    # window reveal, sill, sashes
    t = .34; RV = WHITEPAINT
    rect_y('rv0', -t, 0, WZ0, WZ1, WY0, RV); rect_y('rv1', -t, 0, WZ0, WZ1, WY1, RV); wall('rvt', [(-t, WY0, WZ1), (0, WY0, WZ1), (0, WY1, WZ1), (-t, WY1, WZ1)], RV); box('sill', (-.10, (WY0 + WY1) / 2, WZ0 - .015), (.42, WY1 - WY0 + .10, .03), RV)
    for s, (z0, z1, x) in enumerate(((WZ0, (WZ0 + WZ1) / 2 + .02, -.20), ((WZ0 + WZ1) / 2 - .02, WZ1, -.24))):
        for yy in (WY0 + .025, WY1 - .025): box('st', (x, yy, (z0 + z1) / 2), (.036, .05, z1 - z0), RV)
        for zz in (z0 + .025, z1 - .025): box('rl', (x, (WY0 + WY1) / 2, zz), (.033, WY1 - WY0 - .096, .05), RV)
        for k in (1, 2): box('mu', (x, WY0 + (WY1 - WY0) * k / 3, (z0 + z1) / 2), (.022, .022, z1 - z0), RV, .003)
        box('mh', (x, (WY0 + WY1) / 2, (z0 + z1) / 2), (.019, WY1 - WY0 - .096, .022), RV, .003)
    g = sf.G('pane'); P = g.geo(); yy, zz = g.xyz()[1:]; dirt = g.m('ADD', g.m('MULTIPLY', g.smear('surfaceimperfections001', 1.7, P), .035), g.m('MULTIPLY', g.ramp(g.noise(5, 6, P), .4, .8), .035)); base = g.ramp(g.m('ADD', zz, g.m('MULTIPLY', g.noise(6, 4, P), .12)), WZ0 + .16, WZ0 + .02, 0, .20); dirt = g.m('ADD', dirt, base, clamp=True); tr = g.N.new('ShaderNodeBsdfTransparent'); gl = g.N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .02; g.L.new(g.bump(g.noise(3.5, 2, P), .25, .01), gl.inputs['Normal']); df = g.N.new('ShaderNodeBsdfTranslucent'); df.inputs[0].default_value = (.20, .19, .165, 1); m1 = g.N.new('ShaderNodeMixShader'); g.put(m1.inputs[0], dirt); g.L.new(tr.outputs[0], m1.inputs[1]); g.L.new(df.outputs[0], m1.inputs[2]); m2 = g.N.new('ShaderNodeMixShader'); m2.inputs[0].default_value = .13; g.L.new(m1.outputs[0], m2.inputs[1]); g.L.new(gl.outputs[0], m2.inputs[2]); g.L.new(m2.outputs[0], g.N['Material Output'].inputs['Surface']); o = wall('glass', [(-.225, WY0, WZ0), (-.225, WY1, WZ0), (-.225, WY1, WZ1), (-.225, WY0, WZ1)], g.mat, 0); o.visible_shadow = False
    # York stone flags, laid in rough courses
    rnd = random.Random(11); y = 1.2; k = 0; wall('bed', [(-.1, y0, -.03), (W + .6, y0, -.03), (W + .6, 6.7, -.03), (-.1, 6.7, -.03)], MORTAR)
    while y < 6.6:
        d = rnd.uniform(.46, .66); x = -.1 - rnd.uniform(0, .3)
        while x < W + .6:
            w = rnd.uniform(.5, 1.0); o = slab(f'flag{k}', x + w / 2, y + d / 2, w - .006, d - .006, rnd.uniform(-.003, .003), .05, FLAG, seed=k); o['floor'] = 1; x += w; k += 1
        y += d
    # 1920s lino over the flags, with a worn path
    LN = sf.lino()
    o = box('lino', (W / 2, 2.2, .006), (W, 3.58, .008), LN, .002, years=(1922, 9999)); o['floor'] = 1

def scullery():
    """Glimpsed through the doorway: whitewashed brick, the copper, a tin bath on its nail."""
    x0, x1, y0, y1 = 2.7, 5.1, D + .14, 6.5
    def q(v, m, n='sc'): me = bpy.data.meshes.new(n); me.from_pydata(v, [], [(0, 1, 2, 3)]); return obj(n, me, m)
    q([(x0, y1, 0), (x1, y1, 0), (x1, y1, 2.3), (x0, y1, 2.3)], WHITEBRICK); q([(x0, y0, 0), (x0, y1, 0), (x0, y1, 2.3), (x0, y0, 2.3)], WHITEBRICK); q([(x1, y0, 0), (x1, y1, 0), (x1, y1, 2.3), (x1, y0, 2.3)], WHITEBRICK); q([(x0, y0, 2.3), (x1, y0, 2.3), (x1, y1, 2.3), (x0, y1, 2.3)], MATS['limewash']); q([(x0, y0, 0), (DX0, y0, 0), (DX0, y0, 2.3), (x0, y0, 2.3)], WHITEBRICK); q([(DX1, y0, 0), (x1, y0, 0), (x1, y0, 2.3), (DX1, y0, 2.3)], WHITEBRICK)
    for x in (DX0, DX1): q([(x, D, 0), (x, y0, 0), (x, y0, DH), (x, D, DH)], TRIM)
    q([(DX0, D, DH), (DX1, D, DH), (DX1, y0, DH), (DX0, y0, DH)], TRIM)
    for x in (DX0 - .045, DX1 + .045): box('arch', (x, D - .015, DH / 2), (.09, .035, DH), TRIM)
    box('archt', ((DX0 + DX1) / 2, D - .018, DH + .046), (DX1 - DX0 + .186, .041, .09), TRIM); box('step', ((DX0 + DX1) / 2, D + .07, .012), (DX1 - DX0, .20, .03), FLAG, .01)
    c = (3.36, 5.75); lathe('copperbrick', [(.42, 0), (.42, .80), (.40, .83), (.30, .83)], WHITEBRICK, (*c, 0), seg=40); lathe('copperpan', [(.31, .835), (.33, .85), (.30, .84), (.28, .70), (0, .62)], COPPER, (*c, 0)); lathe('copperlid', [(0, 0), (.33, 0), (.33, .025), (0, .025)], PINE_WET, (c[0], c[1], .855), rot=(.05, .02, 0)); box('lidh', (*c, .90), (.26, .035, .03), PINE_WET)
    box('cdoor', (c[0] + .10, c[1] - .415, .28), (.20, .03, .18), IRON); m = emit('copperfire', (1, .30, .06), 9, 'copper'); box('cglow', (c[0] + .10, c[1] - .432, .245), (.13, .004, .035), m, 0); light('cfire', 'AREA', (c[0] + .12, c[1] - .5, .22), 1.7, (1, .42, .14), 'copper', .22, rot=(math.radians(-80), 0, 0))
    # tin bath hung on the wall
    bz = sf.zinc('bathzinc', .46); lathe('tinbath', [(0, .296), (.02, .2965), (.05, .298), (.09, .299), (.12, .300), (.150, .300), (.156, .306), (.205, .306), (.212, .300), (.216, .285), (.235, .20), (.240, .20), (.243, .192), (.240, .184), (.268, .04), (.285, .015), (.292, .0), (.280, .0)], bz, (4.16, 6.48, 1.30), rot=(math.radians(90), 0, 0), scale=(.92, 1.78, 1)); tube('bathh', [(4.11, 6.40, 1.80), (4.11, 6.36, 1.88), (4.21, 6.36, 1.88), (4.21, 6.40, 1.80)], .009, bz); cyl('nail', (4.16, 6.5, 1.89), (4.16, 6.34, 1.90), .008, IRON)
    light('sc_window', 'AREA', (5.05, 5.2, 1.6), 13, (.80, .90, 1), 'day', .8, rot=(0, math.radians(90), 0), size_y=.8)

# ---------------------------------------------------------------- the range
def coals():
    rnd = random.Random(5); m = bpy.data.materials.new('coal'); m['lg'] = 'fire'; m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (.012, .011, .010, 1); b.inputs['Roughness'].default_value = .7
    geo = N.new('ShaderNodeNewGeometry'); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 26; n.inputs['Detail'].default_value = 5; L.new(geo.outputs['Position'], n.inputs[0]); sp = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], sp.inputs[0]); low = N.new('ShaderNodeMapRange'); L.new(sp.outputs[2], low.inputs[0]); low.inputs[1].default_value = .72; low.inputs[2].default_value = .49; low.inputs[3].default_value = -.16; low.inputs[4].default_value = .24
    a = N.new('ShaderNodeMath'); a.operation = 'ADD'; L.new(n.outputs[0], a.inputs[0]); L.new(low.outputs[0], a.inputs[1]); cr = N.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].position = .56; e[0].color = (.004, .0004, 0, 1); e[1].position = .93; e[1].color = (1, .36, .060, 1); q = e.new(.70); q.color = (.46, .042, .004, 1); L.new(a.outputs[0], cr.inputs[0]); L.new(cr.outputs[0], b.inputs['Emission Color']); s = b.inputs['Emission Strength']; s.default_value = 3.2; GROUP['fire'].append(lambda k, s=s: setattr(s, 'default_value', 3.2 * k))
    for i in range(85):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=rnd.uniform(.022, .042)); sd = rnd.random() * 99
        for v in bm.verts: v.co *= .72 + .75 * abs(noise.noise(v.co * 34 + Vector((sd, 0, 0))))
        x, y = rnd.uniform(1.875, 2.125), rnd.uniform(3.60, 3.84); o = obj(f'coal{i}', from_bm('coal', bm), m, (x, y, rnd.uniform(.46, .69 - 1.4 * abs(x - 2.0))), (rnd.random() * 6, rnd.random() * 6, 0), smooth=True)

def arch(x0, x1, z0, z1, rise, n=18):
    """Outline of a door with a cambered top, anticlockwise seen from the room."""
    return [(x0, z0), (x1, z0)] + [(x1 + (x0 - x1) * k / n, z1 - rise + rise * (1 - (2 * k / n - 1) ** 2)) for k in range(n + 1)]

def casting(name, line, y, d, m, bevel=.004, years=None):
    """A flat casting: outline in x and z, front face at y, d thick."""
    bm = bmesh.new(); f = [bm.verts.new((x, y, z)) for x, z in line]; k = [bm.verts.new((x, y + d, z)) for x, z in line]; n = len(line); bm.faces.new(f); bm.faces.new(k[::-1])
    for i in range(n): bm.faces.new((f[i], k[i], k[(i + 1) % n], f[(i + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return obj(name, from_bm(name, bm), m, years=years, bevel=bevel)

def moulding(name, line, prof, y, m):
    """Run a profile (inset, height towards the room) round a closed outline."""
    n = len(line); P = [Vector(q) for q in line]; V = []
    for i in range(n):
        e0, e1 = (P[i] - P[i - 1]).normalized(), (P[(i + 1) % n] - P[i]).normalized(); n0, n1 = Vector((-e0.y, e0.x)), Vector((-e1.y, e1.x)); mi = (n0 + n1).normalized(); mi /= max(.5, mi.dot(n0)); V += [(P[i].x + mi.x * u, y - h, P[i].y + mi.y * u) for u, h in prof]
    k = len(prof); me = bpy.data.meshes.new(name); me.from_pydata(V, [], [(i * k + j, i * k + j + 1, (i + 1) % n * k + j + 1, (i + 1) % n * k + j) for i in range(n) for j in range(k - 1)]); o = obj(name, me, m, smooth=True); e = o.modifiers.new('e', 'EDGE_SPLIT'); e.split_angle = math.radians(38); return o

def rivet(x, y, z, r=.0055, m=None): return lathe('rivet', [(0, r * .7), (r * .6, r * .55), (r, 0)], m or STEEL, (x, y, z), rot=(math.radians(90), 0, 0), seg=12)

def strap(x0, x1, z, y, w=.030):
    """Polished strap hinge from its knuckle at x0 to a round end at x1."""
    s_ = 1 if x1 > x0 else -1; q = w * .36; tip = [(x1 - s_ * .016 + s_ * .021 * math.cos(t), z + .021 * math.sin(t)) for t in [math.radians(-125 + 250 * k / 14) for k in range(15)]]; line = [(x0, z - w / 2)] + [(x0 + (x1 - x0) * .5, z - q)] + tip + [(x0 + (x1 - x0) * .5, z + q)] + [(x0, z + w / 2)]
    if s_ < 0: line = line[::-1]
    casting('strap', line, y - .008, .010, STEEL, .0025); cyl('knuckle', (x0, y - .004, z - w * .85), (x0, y - .004, z + w * .85), .010, STEEL)
    for t in (.10, .52, .97): rivet(x0 + (x1 - x0) * t, y - .008, z)

def flame_card():
    """An invisible card where the flames stand. Its layer says how much of them the camera can see; the page draws the fire."""
    m = bpy.data.materials.new('flamecard'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.remove(N['Principled BSDF']); e = N.new('ShaderNodeEmission'); t = N.new('ShaderNodeBsdfTransparent'); a = N.new('ShaderNodeAddShader'); L.new(e.outputs[0], a.inputs[0]); L.new(t.outputs[0], a.inputs[1]); L.new(a.outputs[0], N['Material Output'].inputs['Surface']); m['lg'] = 'flame'; MATS['flamecard'] = m
    me = bpy.data.meshes.new('flamecard'); me.from_pydata([(1.850, 3.597, .44), (2.150, 3.597, .44), (2.150, 3.597, 1.04), (1.850, 3.597, 1.04)], [], [(0, 1, 2, 3)]); o = obj('flamecard', me, m); o.visible_diffuse = o.visible_glossy = o.visible_transmission = o.visible_volume_scatter = o.visible_shadow = False; o['lg'] = 'flame'; return o

def kitchen_range():
    xl, xr, yf = 1.36, 2.60, 3.60; cx = (xl + xr) / 2; void = MATS.get('void') or mat('void', (.001, .001, .001), 1)
    def q(v, m, n): me = bpy.data.meshes.new(n); me.from_pydata(v, [], [(0, 1, 2, 3)]); return obj(n, me, m)
    OG = [(0, 0), (.002, .007), (.007, .009), (.011, .005), (.015, .006), (.019, .0015), (.021, 0)]; rect = lambda x0, x1, z0, z1: [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    box('rback', (cx, 3.965, .60), (xr - xl, .05, 1.22), IRON)
    for x in (xl + .012, xr - .012): box('rcheek', (x, 3.79, .60), (.024, .36, 1.22), IRON, .004)
    q([(xl, BY + .01, 1.20), (xr, BY + .01, 1.20), (xr, D, 1.20), (xl, D, 1.20)], IRON, 'rtop')
    for x, w in ((1.603, .484), (2.377, .444)): box('rbody', (x, 3.775, .47), (w, .35, .72), IRON, .006)
    # --- the oven, hinged on the side next to the fire
    ox0, ox1 = 1.392, 1.812; line = arch(ox0, ox1, .305, .800, .040); moulding('ovenrim', arch(ox0 - .012, ox1 + .012, .293, .812, .040), [(0, 0), (.001, .008), (.006, .011), (.012, .009), (.013, 0)], yf, IRON); casting('ovendoor', line, yf - .022, .024, IRON, .005); moulding('ovenin', arch(ox0 + .022, ox1 - .022, .327, .774, .036), OG, yf - .022, IRON); yd = yf - .024
    for z in (.395, .700): strap(ox1 + .004, ox0 + .095, z, yd)
    lathe('ovenboss', [(r * .70, z * .8) for r, z in ((0, .034), (.010, .033), (.015, .026), (.013, .020), (.024, .018), (.030, .012), (.040, .010), (.044, .004), (.050, .003), (.052, 0))], STEEL, (1.602, yd, .548), rot=(math.radians(90), 0, 0), seg=40); casting('latchbar', [(ox0 - .010, .537), (1.700, .539), (1.716, .548), (1.700, .557), (ox0 - .010, .559)], yd - .007, .009, STEEL, .002); casting('latchkeep', rect(ox0 - .014, ox0 + .016, .518, .578), yd - .013, .015, STEEL, .003); rivet(1.700, yd - .007, .548)
    for z, w in ((.765, .075), (.338, .075)): casting('vent', arch(1.602 - w / 2, 1.602 + w / 2, z - .010, z + .010, .004, 6), yd - .006, .008, STEEL, .002); [cyl('venth', (1.602 + d, yd - .0055, z), (1.602 + d, yd - .0068, z), .0042, void) for d in (-.022, 0, .022)]
    casting('drawer', rect(1.392, 1.812, .130, .270), yf - .010, .012, IRON, .004); moulding('drawerm', rect(1.410, 1.794, .145, .255), OG, yf - .010, IRON); casting('drawerp', rect(1.545, 1.660, .182, .222), yf - .016, .008, IRON, .003); tube('drawerh', [(1.570, yf - .016, .204), (1.574, yf - .040, .200), (1.630, yf - .040, .200), (1.634, yf - .016, .204)], .0045, STEEL)
    # --- the boiler side: panelled front, brass tap, flue door
    bx0, bx1 = 2.190, 2.570; casting('boilerf', arch(bx0, bx1, .375, .800, .030), yf - .014, .016, IRON, .005); moulding('boilerm', arch(bx0 + .020, bx1 - .020, .395, .776, .028), OG, yf - .014, IRON); moulding('boilerm2', arch(bx0 + .062, bx1 - .062, .440, .728, .020), [(0, 0), (.002, .004), (.006, .004), (.008, 0)], yf - .014, IRON)
    for k in range(12): a = k * math.pi / 6; lathe('petal', [(0, .007), (.008, .005), (.011, 0)], IRON, (2.38 + math.cos(a) * .043, yf - .014, .585 + math.sin(a) * .043), rot=(math.radians(90), 0, 0), seg=10, scale=(1, 1, 1))
    lathe('rose', [(0, .014), (.012, .012), (.018, .005), (.027, .006), (.030, 0)], IRON, (2.38, yf - .014, .585), rot=(math.radians(90), 0, 0), seg=28)
    casting('flued', rect(bx0, bx1, .130, .345), yf - .012, .014, IRON, .004); moulding('fluem', rect(bx0 + .018, bx1 - .018, .147, .328), OG, yf - .012, IRON); lathe('fluek', [(0, .030), (.009, .028), (.011, .020), (.005, .014), (.005, .006), (.013, .003), (.014, 0)], STEEL, (2.290, yf - .012, .237), rot=(math.radians(90), 0, 0), seg=24)
    cyl('tapb', (2.460, yf - .008, .262), (2.460, yf - .085, .262), .0105, BRASS); lathe('tapf', [(0, .006), (.017, .005), (.020, 0)], BRASS, (2.460, yf - .012, .262), rot=(math.radians(90), 0, 0), seg=24); lathe('tapv', [(0, .052), (.006, .050), (.008, .030), (.014, .022), (.016, 0), (.014, -.018), (0, -.020)], BRASS, (2.460, yf - .058, .262), seg=24); tube('tapn', [(2.460, yf - .080, .262), (2.460, yf - .102, .258), (2.460, yf - .106, .222)], .0095, BRASS); cyl('taph', (2.430, yf - .058, .312), (2.490, yf - .058, .312), .0050, BRASS)
    # --- the fire: bowed bars between two slim columns, a pierced cover over the ash
    for x in (1.838, 2.162): lathe('column', [(0, 0), (.017, 0), (.017, .020), (.011, .030), (.010, .045), (.0085, .30), (.010, .56), (.011, .575), (.016, .585), (.016, .605), (0, .605)], IRON, (x, yf - .022, .235), seg=20)
    bow = lambda z, k=1., r=.0085, m=IRON: tube('bar', [(1.842, yf - .012, z), (1.872, yf - .012 - .030 * k, z), (1.935, yf - .012 - .046 * k, z), (2.0, yf - .012 - .051 * k, z), (2.065, yf - .012 - .046 * k, z), (2.128, yf - .012 - .030 * k, z), (2.158, yf - .012, z)], r, m)
    for z in (.452, .500, .548, .596): bow(z)
    bow(.648, 1.08, .0105, STEEL)
    for x, d in ((1.935, .044), (2.065, .044)): box('barst', (x, yf - .013 - d, .550), (.010, .010, .205), IRON, .003)
    box('grate', (2.0, 3.72, .435), (.29, .28, .02), IRON)
    n = 24; V = []; ash = lambda t, z, g=0: (2.0 + .158 * math.sin(t), yf + .022 - .092 * math.cos(t) ** .8 - g if abs(t) < math.pi / 2 else yf + .022, z)
    T = [math.radians(-89 + 178 * k / n) for k in range(n + 1)]; rows = [(.118, .010), (.140, .010), (.146, 0), (.372, 0), (.378, .008), (.398, .008), (.402, 0)]; me = bpy.data.meshes.new('ashcover'); me.from_pydata([ash(t, z, g) for z, g in rows for t in T], [], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(len(rows) - 1) for i in range(n)]); obj('ashcover', me, IRON, smooth=True)
    tube('ashnose', [ash(t, .402, .006) for t in T[::2]], .0085, STEEL)
    for cxh in (-.62, 0, .62):                                                           # three pierced roses, holes let in as dark studs
        for r, m_ in ((0, 1), (.026, 6), (.046, 10)):
            for k in range(m_): a = 2 * math.pi * k / m_ + r * 9; t = cxh + r * math.cos(a) / .150; c = Vector(ash(t, .262 + r * math.sin(a))); d = Vector((math.sin(t), -math.cos(t), 0)); cyl('hole', tuple(c + d * -.002), tuple(c + d * .0012), .0088 if r else .011, void)
    fb = sf.firebrick()
    box('fbk', (2.0, 3.885, .66), (.30, .04, .46), fb); box('fbl', (1.842, 3.74, .62), (.016, .30, .40), fb); box('fbr', (2.158, 3.74, .62), (.016, .30, .40), fb); coals(); flame_card()
    # --- hobs with a polished nosing
    for x0, x1 in ((xl, 1.852), (2.148, xr)): box('hob', ((x0 + x1) / 2, 3.765, .842), (x1 - x0, .40, .026), IRON, .006); cyl('hobn', (x0, yf - .036, .842), (x1, yf - .036, .842), .0135, STEEL); lathe('hobring', [(.082, 0), (.083, .003), (.089, .003), (.090, 0)], IRON, ((x0 + x1) / 2, 3.76, .855), seg=48); lathe('hobring', [(.0, .001), (.060, .0012), (.061, .003), (.066, .003), (.067, 0)], IRON, ((x0 + x1) / 2, 3.76, .855), seg=48)
    # --- behind the hobs: moulded panels, dampers, and an arched throat over the fire
    for x0, x1 in ((1.385, 1.822), (2.178, 2.575)):
        casting('bpanel', rect(x0, x1, .872, 1.188), 3.925, .016, IRON, .004); moulding('bpm', rect(x0 + .018, x1 - .018, .890, 1.170), OG, 3.925, IRON); m_ = (x0 + x1) / 2; casting('damperp', arch(m_ - .085, m_ + .085, 1.000, 1.066, .010, 8), 3.916, .012, IRON, .003); lathe('damper', [(0, .030), (.014, .028), (.018, .020), (.008, .012), (.008, .004), (.020, .002), (.022, 0)], BRASS, (m_, 3.916, 1.032), rot=(math.radians(90), 0, 0), seg=24)
    k_ = 24; V, F = [], []
    for i in range(k_ + 1): t = i / k_; x = 1.838 + .324 * t; z = .868 + .175 * math.sqrt(max(0, 1 - ((x - 2.0) / .128) ** 2)) if abs(x - 2.0) < .128 else .855; V += [(x, 3.690, z), (x, 3.690, 1.20), (x, 3.715, z)]
    for i in range(k_): F += [(3 * i, 3 * i + 3, 3 * i + 4, 3 * i + 1), (3 * i + 2, 3 * i + 5, 3 * i + 3, 3 * i)]
    me = bpy.data.meshes.new('throat'); me.from_pydata(V, [], F); obj('throat', me, IRON); tube('throatm', [(2.0 + .137 * math.cos(a), 3.688, .868 + .184 * math.sin(a)) for a in [math.pi * k / 20 for k in range(21)]], .0055, STEEL); q([(1.84, 3.72, 1.20), (2.16, 3.72, 1.20), (2.16, 3.87, .92), (1.84, 3.87, .92)], IRON, 'hood')
    # --- pans on the hearth
    pan = lathe('fryingpan', [(0, 0), (.098, 0), (.128, .034), (.131, .034), (.101, -.004), (0, -.004)], IRON, (1.535, 3.415, .036), seg=48); tube('panh', [(1.418, 3.375, .062), (1.340, 3.348, .092), (1.270, 3.325, .108)], .0085, IRON)
    # surround, shelf, brass rail
    for x in (1.27, 2.69): box('pil', (x, 3.60, .62), (.145, .06, 1.24), TRIM, .006); box('pilb', (x, 3.595, .09), (.165, .075, .18), TRIM, .006); box('pilc', (x, 3.595, 1.19), (.165, .075, .05), TRIM, .006)
    box('frieze', (1.98, 3.605, 1.295), (1.60, .055, .17), TRIM, .006); box('shelf', (1.98, 3.515, 1.40), (1.80, .27, .036), TRIM, .008); box('shelfm', (1.98, 3.545, 1.372), (1.70, .16, .022), TRIM, .008)
    cyl('rail', (1.24, 3.475, 1.255), (2.72, 3.475, 1.255), .009, BRASS)
    for x in (1.26, 1.98, 2.70): cyl('railb', (x, 3.475, 1.255), (x, 3.60, 1.265), .006, BRASS)
    # fender and irons
    box('fend', (1.98, 3.255, .035), (1.56, .035, .07), STEEL, .008); [cyl('fp', (x, 3.255, .06), (x, 3.255, .16), .007, STEEL) for x in (1.22, 1.60, 1.98, 2.36, 2.74)]; cyl('fr', (1.21, 3.255, .165), (2.75, 3.255, .165), .010, STEEL)
    for x in (1.215, 2.745): box('fends', (x, 3.42, .035), (.03, .33, .07), STEEL, .006); cyl('frs', (x, 3.255, .165), (x, 3.58, .165), .009, STEEL)
    box('hearth', (1.98, 3.42, .012), (1.62, .42, .034), FLAG, .008)
    tube('poker', [(2.64, 3.31, .03), (2.70, 3.45, .60)], .007, STEEL, smooth=False); lathe('pokerk', [(0, -.018), (.012, -.010), (.013, .006), (0, .018)], BRASS, (2.704, 3.459, .615), seg=16)

def kettle(loc, m, s=1.0, rot=0, years=None):
    k = lathe('kettle', [(0, 0), (.085, 0), (.112, .025), (.118, .06), (.105, .10), (.070, .132), (.052, .140), (.050, .146), (.015, .156), (.010, .164), (.016, .172), (.010, .182), (0, .184)], m, loc, years=years, scale=(s, s, s)); c, sn = math.cos(rot), math.sin(rot); P = lambda x, z: (loc[0] + c * x * s, loc[1] + sn * x * s, loc[2] + z * s)
    tube('spout', [P(.095, .05), P(.145, .075), P(.165, .125), P(.185, .140)], .012 * s, m, years); tube('khandle', [P(-.07, .125), P(-.085, .20), P(0, .245), P(.085, .20), P(.07, .125)], .0065 * s, m, years); return k

def flatiron(loc, rot=0, up=False, years=None, m=None):
    bm = bmesh.new(); pr = [(-.055, -.045), (.02, -.045), (.075, 0), (.02, .045), (-.055, .045)]; lo = [bm.verts.new((x, y, 0)) for x, y in pr]; hi = [bm.verts.new((x * .9, y * .85, .028)) for x, y in pr]; bm.faces.new(lo[::-1]); bm.faces.new(hi)
    for i in range(5): bm.faces.new((lo[i], lo[(i + 1) % 5], hi[(i + 1) % 5], hi[i]))
    R = Euler((0, math.radians(-80) if up else 0, rot)).to_matrix(); o = obj('flatiron', from_bm('fi', bm), m or IRON, loc, (0, math.radians(-80) if up else 0, rot), years, bevel=.004); P = lambda x, z: tuple(Vector(loc) + R @ Vector((x, 0, z)))
    tube('fih', [P(-.035, .026), P(-.040, .075), P(-.02, .088), P(.025, .088), P(.040, .070), P(.030, .026)], .0065, m or IRON, years); return o

# ---------------------------------------------------------------- furniture and things
def dresser():
    x0, x1 = .03, 1.14; cx, w = (x0 + x1) / 2, x1 - x0
    box('dbase', (cx, 3.785, .43), (w, .39, .82), CUPBOARD, .006); box('dtop', (cx, 3.775, .855), (w + .03, .43, .035), PINE, .006); box('dkick', (cx, 3.60, .04), (w, .02, .08), TRIM)
    for i in range(2):
        x = x0 + w * (.25 + .5 * i); box('ddoor', (x, 3.584, .34), (w / 2 - .045, .020, .50), CUPBOARD, .006); box('ddp', (x, 3.572, .34), (w / 2 - .17, .010, .37), CUPBOARD, .008); box('ddr', (x, 3.584, .70), (w / 2 - .045, .020, .15), CUPBOARD, .006)
        cyl('knob', (x, 3.575, .70), (x, 3.545, .70), .014, BRASS); cyl('knob2', (x + (.20 if i == 0 else -.20), 3.575, .40), (x + (.20 if i == 0 else -.20), 3.548, .40), .011, BRASS)
    for x in (x0 + .012, x1 - .012): box('dside', (x, 3.885, 1.42), (.024, .20, 1.10), CUPBOARD, .004)
    for z in (1.19, 1.50, 1.80): box('dshelf', (cx, 3.885, z), (w, .20, .022), CUPBOARD, .004); box('dlip', (cx, 3.792, z + .018), (w, .012, .016), CUPBOARD, .003)
    box('dcorn', (cx, 3.88, 1.985), (w + .05, .23, .05), CUPBOARD, .01); rnd = random.Random(3)
    def plate(x, z, r, m): lathe('plate', [(0, .004), (r * .55, .004), (r * .62, .010), (r, .022), (r, .026), (r * .60, .015), (0, .010)], m, (x, 3.93, z + r * .97), rot=(math.radians(78), 0, 0), seg=36)
    for i, x in enumerate((.20, .43, .66, .89)): plate(x, 1.512, .105, BLUEWARE if i % 2 else WHITEWARE)
    for i, x in enumerate((.17, .36, .55)): plate(x, 1.202, .085, WHITEWARE)
    for x in (.18, .34, .50, .66, .82, .98): lathe('cup', [(0, 0), (.022, 0), (.036, .03), (.040, .062), (.036, .062), (.030, .03), (0, .008)], WHITEWARE, (x, 3.82, 1.395 + rnd.uniform(-.006, .006)), rot=(math.radians(90), 0, rnd.uniform(-.4, .4)), seg=24); cyl('hook', (x, 3.80, 1.49), (x, 3.80, 1.44), .0025, BRASS)
    TIN = [mat('tin1', (.24, .035, .025), .35, .3, vary=.3), mat('tin2', (.05, .10, .07), .35, .3, vary=.3), mat('tin3', (.42, .27, .08), .35, .3, vary=.3)]
    for i, (x, z, w2, h) in enumerate(((.74, 1.202, .10, .14), (.87, 1.202, .09, .17), (.99, 1.202, .10, .12), (.25, 1.812, .13, .11), (.62, 1.812, .10, .13), (.80, 1.812, .14, .10))): box('tin', (x, 3.89, z + h / 2), (w2, .08, h), TIN[i % 3], .006, years=(0, 1927)); lathe('tinlid', [(0, 0), (.030, 0), (.030, .010), (0, .012)], TIN[i % 3], (x, 3.89, z + h), seg=20, years=(0, 1927))
    cream, green = mat('encream', (.60, .55, .40), .22, vary=.08), mat('engreen', (.07, .20, .13), .22, vary=.12)
    for x, z, r, h in ((.73, 1.202, .050, .150), (.855, 1.202, .046, .125), (.97, 1.202, .042, .100), (.25, 1.812, .055, .13)): lathe('canister', [(0, 0), (r, 0), (r + .001, .004), (r, h * .30), (r, h - .004), (r - .003, h), (0, h)], cream, (x, 3.885, z), years=(1927, 9999), seg=40); lathe('canlid', [(r + .003, -.012), (r + .003, .002), (r * .8, .012), (.012, .016), (.010, .024), (.013, .030), (0, .034)], green, (x, 3.885, z + h), years=(1927, 9999), seg=40)
    lathe('crock', [(0, 0), (.075, 0), (.085, .02), (.088, .15), (.075, .175), (.080, .19), (.070, .19), (.065, .17)], STONEWARE, (.20, 3.76, .873)); pass
    lathe('bowl', [(0, 0), (.05, 0), (.06, .012), (.13, .10), (.135, .105), (.125, .105), (.05, .02), (0, .015)], mat('bowlm', (.52, .36, .16), .3), (.66, 3.74, .873), years=(0, 1934.6))

def trough(name, c, size, wall, depth, m, r, years, wear=.003):
    """A sink cut from one block: outside box, hollowed, every arris rounded."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=size, verts=bm.verts); bm.faces.ensure_lookup_table(); top = max(bm.faces, key=lambda f: f.calc_center_median().z); bmesh.ops.inset_region(bm, faces=[top], thickness=wall); bm.faces.ensure_lookup_table(); g = bmesh.ops.extrude_discrete_faces(bm, faces=[top])['faces'][0]
    for v in g.verts: v.co.z -= depth; v.co.x *= .95; v.co.y *= .97
    o = obj(name, from_bm(name, bm), m, c, years=years); e = o.modifiers.new('b', 'BEVEL'); e.width = r; e.segments = 4; e.limit_method = 'ANGLE'; e.angle_limit = math.radians(30); [setattr(p_, 'use_smooth', True) for p_ in o.data.polygons]; w = o.modifiers.new('wn', 'WEIGHTED_NORMAL'); w.keep_sharp = False; return o

def sink():
    """Brown slopstone with one cold tap; later a white glazed sink in the same place."""
    y0, y1 = 2.34, 3.18; cy = (y0 + y1) / 2; g = sf.G('slop'); n = g.noise(9, 7, g.geo()); st = g.done(g.mix(g.m('MULTIPLY', g.crevice(.07), .8), g.mix(g.ramp(n, .3, .7), (.155, .098, .058), (.235, .160, .102)), (.03, .02, .013)), g.m('ADD', .36, g.m('MULTIPLY', n, .3)), g.bump(g.noise(60, 4, g.geo()), .25, .002, g.bump(n, .3, .006)))
    trough('ss', (.27, cy, .835), (.50, y1 - y0, .125), .052, .085, st, .013, (0, 1911)); trough('wb', (.27, cy, .775), (.50, y1 - y0 - .05, .235), .034, .195, WHITEWARE, .012, (1911, 9999))
    for y in (y0 + .10, y1 - .10): box('pier', (.23, y, .37), (.40, .13, .76), WHITEBRICK, .006)
    yt = y0 + .12; tube('pipe', [(.03, y0 + .03, .10), (.03, y0 + .03, .72), (.128, yt, .905), (.128, yt, 1.00), (.128, yt, 1.150)], .0125, LEAD); [lathe('union', [(.0125, -.016), (.021, -.014), (.021, .014), (.0125, .016)], BRASS, (.128, yt, z), seg=6) for z in (.985, 1.128)]      # the supply comes up the wall behind the sink and stands in front of the sill
    lathe('tapbody', [(0, 0), (.0145, 0), (.0165, .010), (.0165, .034), (.012, .042), (.012, .052), (.0155, .055), (.0155, .062), (.006, .066), (.006, .082), (0, .083)], BRASS, (.128, yt, 1.142), seg=24); tube('tapspout', [(.134, yt, 1.162), (.168, yt, 1.166), (.192, yt, 1.158), (.202, yt, 1.138), (.203, yt, 1.108)], .0105, BRASS); lathe('taplip', [(.0085, 0), (.0135, .001), (.0135, .010), (.0105, .012)], BRASS, (.203, yt, 1.100), seg=20)
    cyl('taphand', (.128, yt - .036, 1.226), (.128, yt + .036, 1.226), .0062, BRASS); [lathe('tapknob', [(0, -.009), (.0075, -.005), (.0088, 0), (.0075, .005), (0, .009)], BRASS, (.128, yt + q, 1.226), rot=(math.radians(90), 0, 0), seg=14) for q in (-.036, .036)]
    lathe('gbucket', [(0, 0), (.105, 0), (.110, .01), (.150, .27), (.157, .275), (.150, .28), (.143, .27), (.103, .015), (0, .012)], ZINC, (.72, 2.62, 0)); tube('ghandle', [(.57, 2.62, .27), (.60, 2.50, .33), (.72, 2.46, .35), (.84, 2.50, .33), (.87, 2.62, .27)], .004, STEEL)

def table(c=(1.24, 1.62), rot=.10, h=.76):
    R = Matrix.Rotation(rot, 3, 'Z'); P = lambda x, y, z: tuple(Vector((c[0], c[1], 0)) + R @ Vector((x, y, z)))
    top = sf.tabletop(c, rot)
    for i in range(4): box('tt', P((.004, -.006, .003, -.002)[i], -.27 + i * .18, h - .014 - (0, .0012, .0004, .0016)[i]), (1.24, .1765, .028), top, .0045, (0, 0, rot))
    for x, y in ((-.54, -.28), (.54, -.28), (-.54, .28), (.54, .28)): lathe('leg', [(.018, 0), (.024, .03), (.030, .10), (.024, .16), (.034, .40), (.028, .52), (.036, .56), (.036, .72)], OAK, P(x, y, 0), seg=20)
    for y in (-.28, .28): box('apr', P(0, y, h - .085), (1.04, .022, .11), OAK, .003, (0, 0, rot))
    for x in (-.54, .54): box('apr2', P(x, 0, h - .085), (.022, .52, .11), OAK, .003, (0, 0, rot))
    return P

def mangle(loc=(3.86, 2.95), rot=math.radians(-28), turn=40):
    R = Matrix.Rotation(rot, 3, 'Z'); P = lambda x, y, z: tuple(Vector((loc[0], loc[1], 0)) + R @ Vector((x, y, z))); red = MATS.get('manglepaint') or sf.paint('manglepaint', (.050, .017, .013), (.044, .016, .012), .32, .7, PAPERED)
    for x in (-.36, .36):
        for y in (-.22, .22): tube('mf', [P(x, y, 0), P(x, y * .55, .45), P(x, y * .32, .95), P(x, y * .25, 1.16)], .019, red); box('foot', P(x, y, .02), (.05, .11, .04), red, .01, (0, 0, rot))
        box('mb', P(x, 0, .42), (.03, .30, .05), red, .008, (0, 0, rot)); box('mt', P(x, 0, 1.17), (.045, .17, .05), red, .01, (0, 0, rot)); box('mside', P(x, 0, .86), (.030, .16, .56), red, .012, (0, 0, rot))
    for z in (.80, .945): cyl('roller', P(-.33, 0, z), P(.33, 0, z), .068, SYCAMORE, seg=32); cyl('axle', P(-.46, 0, z), P(.40, 0, z), .014, STEEL)
    for x in (-.36, .36): box('mpost', P(x, 0, 1.235), (.042, .075, .13), red, .008, (0, 0, rot)); lathe('mfinial', [(.030, 0), (.030, .010), (.016, .018), (.022, .034), (.014, .050), (0, .054)], red, P(x, 0, 1.318), seg=20); box('mbrg', P(x, 0, .945), (.050, .085, .085), red, .010, (0, 0, rot)); cyl('mrod', P(x * .86, 0, .985), P(x * .86, 0, 1.165), .009, STEEL)
    tube('mrail', [P(-.36, 0, 1.285), P(-.20, 0, 1.310), P(0, 0, 1.320), P(.20, 0, 1.310), P(.36, 0, 1.285)], .021, red); lathe('mboss', [(0, -.034), (.026, -.034), (.034, -.022), (.034, .022), (.026, .034), (0, .034)], red, P(0, 0, 1.320), seg=24)
    for k, (w_, z_) in enumerate(((.32, 1.165), (.24, 1.176), (.15, 1.187))): tube('spring', [P(-w_, 0, z_), P(-w_ * .5, 0, z_ + .022), P(0, 0, z_ + .030), P(w_ * .5, 0, z_ + .022), P(w_, 0, z_)], .0065, STEEL)
    cyl('screw', P(0, 0, 1.215), P(0, 0, 1.425), .011, STEEL); lathe('screww', [(.050, -.006), (.062, -.006), (.062, .006), (.050, .006), (.050, -.006)], red, P(0, 0, 1.425), seg=36); cyl('screwh', P(-.056, 0, 1.425), P(.056, 0, 1.425), .006, red); cyl('screwh', P(0, -.056, 1.425), P(0, .056, 1.425), .006, red)
    wc = P(-.47, 0, .80); a = Euler((0, math.radians(90), rot)); r = lathe('wheel', [(.255, -.014), (.285, -.014), (.285, .014), (.255, .014), (.255, -.014)], red, wc, rot=(0, math.radians(90), rot), seg=56)
    ta = math.radians(turn)
    for k in range(6): t = k * math.pi / 3 + ta; tube('spoke', [wc, tuple(Vector(wc) + R @ Vector((0, math.cos(t) * .26, math.sin(t) * .26)))], .010, red, smooth=False)
    h = Vector(wc) + R @ Vector((0, .185 * math.cos(ta), .185 * math.sin(ta))); cyl('mcrank', h, h + R @ Vector((-.13, 0, 0)), .014, PINE)
    box('tray', P(0, .24, .74), (.62, .24, .016), PINE_WET, .003, (math.radians(-14), 0, rot)); box('tray2', P(0, -.24, .74), (.62, .24, .016), PINE_WET, .003, (math.radians(14), 0, rot)); return P

def airer(years=None):
    for y in (2.80 + AIR, 2.91 + AIR, 3.02 + AIR, 3.13 + AIR): cyl('ar', (1.02, y, 2.11), (2.86, y, 2.11), .010, PINE, years=years)
    for x in (1.18, 2.70): box('aend', (x, 2.965 + AIR, 2.115), (.014, .40, .035), IRON, .005, years=years); cyl('rope', (x, 2.965 + AIR, 2.13), (x, 2.965 + AIR, H - .1), .0035, TOWEL, years=years)

# ---------------------------------------------------------------- light, and what carries it into the house
def gas_lamp(years):
    x, y = LAMP.x, LAMP.y; m = BRASS; opal = mat('opal', (.86, .88, .78), .18, **{'Transmission Weight': .35, 'Subsurface Weight': .3})
    lathe('rose', [(.0, 0), (.05, 0), (.042, -.018), (.014, -.030), (0, -.030)], m, (x, y, BEAM_Z), years=years); cyl('gp', (x, y, BEAM_Z), (x, y, 2.135), .0075, m, years=years); cyl('gtap', (x - .028, y, 2.15), (x + .028, y, 2.15), .0045, m, years=years)
    for s in (-1, 1): tube('harp', [(x, y, 2.135), (x + s * .085, y, 2.105), (x + s * .135, y, 2.00), (x + s * .115, y, 1.86), (x + s * .04, y, 1.775), (x, y, 1.765)], .0055, m, years)
    lathe('burner', [(0, 0), (.010, 0), (.012, .02), (.0085, .035), (.009, .045), (0, .046)], m, (x, y, 1.765), years=years)
    fan = [(-.004, 0), (-.018, .018), (-.034, .040), (-.030, .052), (-.016, .058), (-.006, .070), (0, .074), (.008, .068), (.018, .060), (.031, .050), (.033, .038), (.018, .017), (.004, 0)]; bm = bmesh.new(); vs = [bm.verts.new((u, 0, v)) for u, v in fan]; bm.faces.new(vs); fl = obj('fishtail', from_bm('fishtail', bm), glow('flame', (1, .56, .16), 13, 'gas'), (x, y, 1.813), (0, 0, .55), years); sm = fl.modifiers.new('s', 'SOLIDIFY'); sm.thickness = .005; fl.visible_shadow = False
    lathe('gshade', [(.030, .075), (.055, .070), (.125, .005), (.128, .0), (.121, .003), (.052, .064), (.030, .068)], opal, (x, y, 1.905), years=years); lathe('bell', [(.0, .035), (.012, .030), (.050, .010), (.062, 0), (.050, .006), (0, .024)], m, (x, y, 2.045), years=years)
    light('gas', 'POINT', (x, y, 1.858), 62, (1.0, .68, .32), 'gas', .070, years=years)
    # penny-in-the-slot meter by the doorway, and the pipe to the beam
    a = (1896, 1936); box('meter', (3.02, 3.90, 1.86), (.24, .16, .27), mat('meterp', (.10, .12, .10), .5, .4, bump=.3, vary=.25), .012, years=a); box('mcoin', (3.02, 3.81, 1.80), (.13, .03, .09), BRASS, .006, years=a); lathe('mdial', [(0, .006), (.040, .006), (.046, .010), (.046, 0)], WHITEWARE, (3.02, 3.818, 1.925), rot=(math.radians(90), 0, 0), years=a, seg=28); box('mshelf', (3.02, 3.90, 1.715), (.30, .19, .02), TRIM, .004, years=a)
    tube('gpipe', [(3.09, 3.93, 2.00), (3.09, 3.93, 2.30), (3.09, 2.50, 2.32), (3.09, 2.45, 2.32), (2.14, 2.45, 2.30)], .010, LEAD, (0, 1936), smooth=False)

def twist(name, pts, years, r=.0022, gap=.0026, turns=70, m=None, span=None):
    """Two-strand cotton-covered flex following a path. span: a fixed length to count turns by, so that a cord that moves keeps its points."""
    m = m or mat('flex', (.17, .105, .05), .9, bump=.4, bscale=500); P = [Vector(p) for p in pts]; L_ = [0]
    for a, b in zip(P, P[1:]): L_.append(L_[-1] + (b - a).length)
    def at(t):
        s = t * L_[-1]
        for i in range(len(P) - 1):
            if s <= L_[i + 1] + 1e-9: return P[i].lerp(P[i + 1], (s - L_[i]) / max(1e-9, L_[i + 1] - L_[i]))
        return P[-1]
    S_ = span or L_[-1]; n = int(turns * S_ * 8) + 8
    for ph in (0, math.pi):
        q = []
        for i in range(n + 1):
            t = i / n; c = at(t); d = (at(min(1, t + .01)) - at(max(0, t - .01))).normalized(); u = d.orthogonal().normalized(); v = d.cross(u); a = ph + 2 * math.pi * turns * S_ * t; q.append(tuple(c + (u * math.cos(a) + v * math.sin(a)) * gap))
        tube(name, q, r, m, years, res=2, smooth=False)

def electric(swing=(0, 0), pendant_only=False):
    """One bare bulb where the gas used to be, and the surface cable that feeds it."""
    Y = (WIRED, 9999); x, y = LAMP.x, LAMP.y; bk = mat('bakelite', (.022, .012, .008), .22); wood = DARKWOOD
    tip = Vector((x + swing[0], y + swing[1], 1.955)); lathe('crose', [(0, 0), (.040, 0), (.040, -.012), (.020, -.030), (0, -.030)], bk, (x, y, BEAM_Z), years=Y); twist('drop', [(x, y, BEAM_Z - .02), tuple(tip + Vector((0, 0, .045)))], Y, span=BEAM_Z - .02 - 2.0 if swing[0] or swing[1] else None)
    d = (tip - Vector((x, y, BEAM_Z))).normalized(); R = d.to_track_quat('-Z', 'Y').to_euler(); lathe('holder', [(0, .05), (.010, .05), (.017, .035), (.020, .01), (.020, -.012), (.0165, -.014), (0, -.014)], BRASS, tip, rot=R, years=Y, seg=28)
    g = mat('bulbglass', (1, 1, 1), .0, **{'Transmission Weight': 1.0, 'IOR': 1.08}); prof = [(.012, -.012), (.0135, -.030), (.022, -.052), (.030, -.075), (.029, -.092), (.020, -.107), (.009, -.113), (0, -.114)]; b = lathe('bulb', prof, g, tip, rot=R, years=Y, seg=32); b.visible_shadow = False
    q = lambda a, r, z: tuple(tip + R.to_matrix() @ Vector((math.cos(a) * r, math.sin(a) * r, z))); fil = emit('filament', (1, .80, .50), 300, 'bulb'); f = tube('filament', [q(k * math.pi / 4, .013 if k % 2 else .0145, -.078 if k % 2 else -.058) for k in range(9)], .0011, fil, Y, res=2, smooth=False); f.visible_shadow = False
    light('bulb', 'POINT', tuple(tip + d * .072), 62, (1.0, .88, .70), 'bulb', .022, years=Y)
    if pendant_only: return
    # cable on wooden batten: switch by the doorway, up the wall, along the ceiling to the beam
    path = [(3.16, 3.985, 1.36), (3.16, 3.985, 2.31), (3.16, 2.46, 2.312), (2.14, 2.455, 2.312), (2.12, 2.36, 2.312)]
    for a, b in zip(path, path[1:]):
        a, b = Vector(a), Vector(b); s = [max(.022, abs(b[i] - a[i]) + .022) for i in range(3)]; ax = max(range(3), key=lambda i: s[i]); s = [s[i] if i == ax else (.026 if i != 1 or ax == 1 else .014) for i in range(3)]; box('batten', tuple((a + b) / 2), s, wood, .003, years=Y)
    box('swb', (3.16, 3.975, 1.33), (.085, .022, .085), wood, .008, years=Y); lathe('sw', [(0, .026), (.012, .024), (.026, .012), (.029, 0)], BRASS, (3.16, 3.962, 1.33), rot=(math.radians(90), 0, 0), years=Y, seg=28); cyl('swt', (3.16, 3.94, 1.335), (3.16, 3.915, 1.325), .005, BRASS, r2=.007, years=Y)
    box('emeter', (3.02, 3.92, 1.86), (.17, .12, .22), bk, .02, years=(1936, 9999))

def daylight():
    w = bpy.data.worlds.new('sky'); bpy.context.scene.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.60, .74, 1, 1); bg.inputs[1].default_value = .0
    light('win', 'AREA', (-1.35, (WY0 + WY1) / 2 - .15, 2.25), 1250, (.84, .92, 1.0), 'day', 2.0, rot=(0, math.radians(-90 + 24), 0), size_y=1.9)
    light('fill', 'AREA', (1.2, -1.2, 2.0), 5, (.84, .90, 1), 'day', 1.6, rot=(math.radians(62), 0, 0))
    light('fireglow', 'AREA', (2.0, 3.50, .58), 17, (1, .43, .13), 'fire', .26, rot=(math.radians(-82), 0, 0), size_y=.24)
    light('firetop', 'AREA', (2.0, 3.70, .76), 1.5, (1, .36, .09), 'fire', .20, rot=(math.radians(155), 0, 0))

def skyline():
    """Painted backcloths outside the window: one lit by day, and in front of it the mill windows that show by night."""
    def cloth_(name, x, lg):
        me = bpy.data.meshes.new(name); me.from_pydata([(x, 5.44, .15), (x, 8.44, .15), (x, 8.44, 2.75), (x, 5.44, 2.75)], [], [(0, 1, 2, 3)]); u = me.uv_layers.new(); [setattr(u.data[i], 'uv', c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; m = bpy.data.materials.new(name); m['lg'] = lg; m.use_nodes = True; o = obj(name, me, m)
        for a in ('visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_shadow'): setattr(o, a, False)
        return m.node_tree
    nt = cloth_('skyline', -3, 'day'); N, L = nt.nodes, nt.links; a, b = (img(f'{PAT}/skyline_{k}.jpg', nt) for k in ('1900', '1935')); x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; L.new(year_value(nt, [(1908, 0), (1924, 1)]).outputs[0], x.inputs[0]); L.new(a.outputs[0], x.inputs[6]); L.new(b.outputs[0], x.inputs[7]); e = N.new('ShaderNodeEmission'); L.new(x.outputs[2], e.inputs[0]); L.new(e.outputs[0], N['Material Output'].inputs['Surface']); GROUP['day'].append(lambda k, s=e.inputs[1]: setattr(s, 'default_value', SKY * k))
    nt = cloth_('skynight', -2.98, 'night'); N, L = nt.nodes, nt.links; a, b = (img(f'{PAT}/skyline_night_{k}.jpg', nt) for k in ('1900', '1935')); x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; L.new(year_value(nt, [(1908, 0), (1924, 1)]).outputs[0], x.inputs[0]); L.new(a.outputs[0], x.inputs[6]); L.new(b.outputs[0], x.inputs[7]); f, t, add = N.new('ShaderNodeEmission'), N.new('ShaderNodeBsdfTransparent'), N.new('ShaderNodeAddShader'); L.new(x.outputs[2], f.inputs[0]); L.new(f.outputs[0], add.inputs[0]); L.new(t.outputs[0], add.inputs[1]); L.new(add.outputs[0], N['Material Output'].inputs['Surface']); GROUP['night'].append(lambda k, s=f.inputs[1]: setattr(s, 'default_value', 1.0 * k))

def camera(res=(1600, 900)):
    s = bpy.context.scene; c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera = c; c.data.lens = 30.5; c.data.clip_start = .05
    c.location = (3.22, -1.32, 1.50); aim = Vector((1.86, 3.62, 1.12)); c.rotation_euler = (aim - c.location).to_track_quat('-Z', 'Y').to_euler(); s.render.resolution_x, s.render.resolution_y = res; s.render.resolution_percentage = 100; return c

def numerals(x, z, y, years, r=.0440, size=.0150):
    m = mat('dialink', (.012, .011, .010), .5)
    for n, t in enumerate('XII I II III IIII V VI VII VIII IX X XI'.split()):
        a = n * math.pi / 6; cu = bpy.data.curves.new('num', 'FONT'); cu.body = t; cu.size = size; cu.align_x = cu.align_y = 'CENTER'; cu.offset = .0002; o = bpy.data.objects.new('num', cu); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.materials.clear()
        me.transform(Matrix.Translation((x + r * math.sin(a), y, z + r * math.cos(a))) @ Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Rotation(-a, 4, 'Z') @ Matrix.Diagonal((.62, 1, 1, 1))); obj('numeral', me, m, years=years)
    for k in range(60):
        a = k * math.pi / 30; w = .0010 if k % 5 else .0018; box('minute', (x + .0530 * math.sin(a), y, z + .0530 * math.cos(a)), (w, .0004, .0026), m, 0, (0, a, 0), years=years)
def slate_clock(years):
    """Black Belgian slate with red marble pillars: the clock a mill family bought with club money."""
    g = sf.G('slateclock'); n = g.noise(14, 6, dist=.8); v = g.ramp(g.m('ABSOLUTE', g.m('SUBTRACT', n, .5)), .012, .002, 0, .35); sl = g.done(g.mix(v, (.010, .010, .011), (.10, .10, .095)), g.m('ADD', .16, g.m('MULTIPLY', g.noise(40, 4), .18)), g.bump(n, .05, .002)); g = sf.G('redmarble'); n = g.noise(38, 6, dist=1.2); mb = g.done(g.mix(g.ramp(n, .40, .62), (.115, .022, .014), (.27, .12, .085)), .18); x, z0 = 1.98, 1.418
    for w, d, z, h, b in ((.330, .150, 0, .022, .003), (.306, .132, .022, .016, .003), (.216, .100, .038, .150, .002), (.300, .128, .188, .014, .003), (.316, .140, .202, .010, .002), (.232, .104, .212, .020, .003), (.176, .084, .232, .014, .003)): box('slate', (x, 3.456 + .050, z0 + z + h / 2), (w, d, h), sl, b, years=years)
    for s in (-1, 1):
        for q in (0, 1): cyl('pillar', (x + s * (.123 + .0 * q), 3.470 + .068 * q, z0 + .044), (x + s * (.123 + .0 * q), 3.470 + .068 * q, z0 + .182), .0105, mb, years=years); [lathe('cap', [(0, 0), (.0145, 0), (.0145, .004), (.0115, .007), (0, .007)], BRASS, (x + s * .123, 3.470 + .068 * q, z0 + zz), years=years, seg=20) for zz in (.038, .181)]
    lathe('sdial', [(0, .0012), (.0565, .0012), (.0565, 0)], mat('enameldial', (.66, .63, .54), .22, vary=.06), (x, 3.4555, 1.5238), rot=(math.radians(90), 0, 0), years=years, seg=56); lathe('bezel', [(.0560, .001), (.0580, .0055), (.0620, .0068), (.0655, .0045), (.0670, 0)], BRASS, (x, 3.4560, 1.5238), rot=(math.radians(90), 0, 0), years=years, seg=56); numerals(x, 1.5238, 3.4538, years)

def rag_rug(c, w, d, rot):
    """Pegged from worn-out clothes: strips of cloth pushed through sacking, a black border, a red diamond in the middle."""
    rn = random.Random(5); V, F, C = [], [], []; step = .0155; R = Matrix.Rotation(rot, 3, 'Z'); dark = ((.016, .016, .019), (.024, .021, .020), (.020, .026, .040), (.013, .013, .014)); mixd = ((.075, .068, .060), (.040, .046, .062), (.105, .080, .052), (.028, .030, .030), (.060, .070, .055), (.135, .115, .088), (.050, .032, .026)); red = ((.165, .024, .020), (.125, .020, .018), (.20, .045, .030)); nx, ny = int(w / step), int(d / step)
    for j in range(ny + 1):
        for i in range(nx + 1):
            for k in (0, 1):
                x, y = -w / 2 + i * step + rn.uniform(-.004, .004) + k * .005, -d / 2 + j * step + rn.uniform(-.004, .004); e = min(w / 2 - abs(x), d / 2 - abs(y)); m_ = abs(x) / .36 + abs(y) / .20; pal = dark if e < .075 or 1.0 < m_ < 1.18 else red if m_ < 1 else mixd; col = [q * rn.uniform(.7, 1.35) for q in rn.choice(pal)]; a = rn.random() * 6.283; u = Vector((math.cos(a), math.sin(a), 0)) * rn.uniform(.0042, .0062); lean = Vector((rn.gauss(0, .009), rn.gauss(-.002, .009), 0)); h = rn.uniform(.013, .021) * (1 - .30 * max(0, noise.noise(Vector((x * 5, y * 5, 2)))) - .25 * math.exp(-((x + .1) / .3) ** 2)); b = Vector((x, y, .004)); n = len(V)
                for t in (0, .55, 1): p = b + lean * t * t + Vector((0, 0, h * t * (1 - .15 * t))); q = u * (.7 + .3 * t); V += [R @ (p - q), R @ (p + q)]; C += [[v * (.35 + .65 * t) for v in col]] * 2
                F += [(n, n + 1, n + 3, n + 2), (n + 2, n + 3, n + 5, n + 4)]
    me = bpy.data.meshes.new('rug'); me.from_pydata(V, [], F); at = me.color_attributes.new('rag', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', [x for q in C for x in (*q, 1)]); g = sf.G('ragm'); g.done(g.node('ShaderNodeVertexColor', 0, layer_name='rag'), .95, g.bump(g.noise(900, 2), .4, .0006), Sheen_Weight=.25); g.thin(.12); o = obj('rug', me, g.mat, (c[0], c[1], .010), smooth=True); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .0014
    b = box('rugback', (c[0], c[1], .0125), (w, d, .005), mat('sacking', (.030, .024, .018), 1.), .001, rot=(0, 0, rot)); b['washday_off'] = 1; return o

def dressing():
    """Small things on the mantel and around the hearth, each with its own years."""
    slate_clock((0, 1922)); numerals(1.98, 1.5238, 3.4600, (1922, 9999))
    ck = prop('mantel_clock_01', (1.98, 3.52, 1.418), 0, .40, years=(1922, 9999)); bpy.context.view_layer.update()
    for o in ck:                                                                         # take the hands off; the page draws them at the hour it is showing
        if o.name.startswith('mantel_clock_01_glass'): continue
        bm = bmesh.new(); bm.from_mesh(o.data); W_ = o.matrix_world; seen = set(); gone = []
        for v in bm.verts:
            if v in seen: continue
            st, isl = [v], []; seen.add(v)
            while st:
                q = st.pop(); isl.append(q)
                for e in q.link_edges:
                    w = e.other_vert(q)
                    if w not in seen: seen.add(w); st.append(w)
            P = [W_ @ q.co for q in isl]; dx, dz = max(q.x for q in P) - min(q.x for q in P), max(q.z for q in P) - min(q.z for q in P)
            if 3.4615 < min(q.y for q in P) < 3.467 and max(((q.x - 1.98) ** 2 + (q.z - 1.524) ** 2) ** .5 for q in P) < .06 and max(dx, dz) > .035 and min(dx, dz) < .02: gone += isl
        o.data = o.data.copy(); bmesh.ops.delete(bm, geom=gone, context='VERTS'); bm.to_mesh(o.data); bm.free()
    me = bpy.data.meshes.new('flamecard_clock'); me.from_pydata([(1.98 + .056 * math.cos(a), 3.4505, 1.5238 + .056 * math.sin(a)) for a in [2 * math.pi * k / 40 for k in range(40)]], [], [tuple(range(40))]); o = obj('flamecard_clock', me, MATS['flamecard']); o.visible_diffuse = o.visible_glossy = o.visible_transmission = o.visible_volume_scatter = o.visible_shadow = False; o['lg'] = 'flame'
    for x in (1.52, 2.44): lathe('cstick', [(0, 0), (.045, 0), (.045, .010), (.014, .022), (.012, .06), (.020, .075), (.010, .09), (.012, .15), (.024, .165), (.014, .175), (.014, .195), (0, .195)], BRASS, (x, 3.50, 1.418), seg=28); cyl('cnd', (x, 3.50, 1.60), (x, 3.50, 1.68), .010, mat('tallow', (.72, .64, .46), .5, **{'Subsurface Weight': .3}))
    c = cloth('mantelcloth', 1.80, .15, sf.cloth('velvet', (.046, .010, .010), 'velour_velvet', .3, .3, 0, .22, rough=1., sheen=.18), (1.98, 3.376, 1.424), folds=15, depth=.006, seed=2, years=(0, 1928), res=.010)
    for k in range(60): lathe('bob', [(0, -.012), (.0055, -.006), (0, 0)], MATS['velvet'], (1.095 + k * .030, 3.374, 1.272), seg=8, years=(0, 1928))
    f = prop('standing_picture_frame_02', (2.275, 3.47, 1.418), math.radians(-76), .205, years=(1915.5, 9999), tint=(.16, .085, .045)); m, = [bpy.data.materials.new('photo')]; m.use_nodes = True; t = img(f'{PAT}/portrait.jpg', m.node_tree); m.node_tree.links.new(t.outputs[0], m.node_tree.nodes['Principled BSDF'].inputs['Base Color']); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .35
    for o in (f if isinstance(f, (list, tuple)) else [f]):                                  # our own picture in the frame, filling it
        k = [i for i, q in enumerate(o.data.materials) if q and ('artwork' in q.name or 'glass' in q.name)]     # the asset's glass renders black: the print goes on both
        if k:
            o.data = o.data.copy(); me = o.data; [me.materials.__setitem__(i, m) for i in k]; F = [q for q in me.polygons if q.material_index in k]; V = [me.vertices[i].co for q in F for i in q.vertices]; y0, y1, z0, z1 = min(v.y for v in V), max(v.y for v in V), min(v.z for v in V), max(v.z for v in V); uv = me.uv_layers.active.data
            for q in F:
                for l in q.loop_indices: v = me.vertices[me.loops[l].vertex_index].co; uv[l].uv = ((v.y - y0) / (y1 - y0), (v.z - z0) / (z1 - z0))
    globals()['PHOTO'] = m
    kettle((2.0, 3.70, .855), IRON, 1.05, rot=2.6); box('trivet', (2.0, 3.70, .848), (.33, .22, .012), IRON, .004)
    lathe('potb', [(0, 0), (.11, 0), (.125, .02), (.13, .15), (.135, .155), (.125, .155), (.115, .02), (0, .012)], IRON, (1.60, 3.77, .856)); lathe('potl', [(.135, 0), (.10, .022), (.02, .03), (.012, .045), (.02, .055), (0, .06)], IRON, (1.60, 3.77, 1.012)); tube('poth', [(1.47, 3.77, .98), (1.50, 3.77, 1.09), (1.60, 3.77, 1.135), (1.70, 3.77, 1.09), (1.73, 3.77, .98)], .006, IRON)
    flatiron((2.36, 3.70, .858), 1.9, years=(0, 1934.8)); flatiron((2.50, 3.74, .925), 2.2, up=True, years=(0, 1934.8))
    lathe('scuttle', [(0, 0), (.10, 0), (.105, .01), (.150, .30), (.158, .31), (.150, .31), (.10, .02), (0, .015)], mat('japan', (.012, .012, .014), .25, .3), (2.93, 3.30, .0)); tube('sch', [(2.78, 3.30, .30), (2.81, 3.30, .42), (2.93, 3.30, .46), (3.05, 3.30, .42), (3.08, 3.30, .30)], .005, STEEL)
    rnd = random.Random(8); g = sf.G('coalcold'); lay = g.noise(38, 4, g.map(g.obj(), (1, .25, 3.2), spread=True), .6); dust = g.ramp(g.noise(30, 5, g.map(g.obj(), 1., spread=True)), .52, .72); ck = g.done(g.mix(g.m('MULTIPLY', dust, .7), g.mix(lay, (.0045, .0045, .005), (.016, .015, .015)), (.050, .046, .041)), g.m('ADD', g.ramp(lay, .40, .52, .30, .66), g.m('MULTIPLY', dust, .4), clamp=True), g.bump(lay, .6, .002, g.bump(g.noise(120, 4), .4, .0012)))
    for i in range(70): a, u = rnd.random() * 6.3, rnd.random() ** .5; r = u * .128; coal('ck', (2.93 + math.cos(a) * r, 3.30 + math.sin(a) * r, .272 + .062 * (1 - u * u) * rnd.uniform(.5, 1.1)), rnd.choice((.013, .018, .022, .027, .034)), ck, rnd)
    cloth('teatowel', .34, .46, TOWEL, (1.52, 3.462, 1.264), folds=2, depth=.012, seed=4, years=(0, 1926)); cloth('teatowel2', .30, .38, sf.cloth('towel35', (.60, .60, .52), 'waffle_pique_cotton', .15, stain=.12), (1.56, 3.462, 1.264), folds=2.6, depth=.010, seed=9, years=(1926, 9999))
    # curtains: lace first, plain checked cotton later
    lc = bpy.data.materials.new('lacem'); lc.use_nodes = True; nt = lc.node_tree; N, L = nt.nodes, nt.links; b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (.70, .64, .50, 1); b.inputs['Roughness'].default_value = .95; tc = N.new('ShaderNodeUVMap'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (2.2, 2.2, 1); L.new(tc.outputs[0], mp.inputs[0]); t = img(f'{PAT}/lace.png', nt, False); L.new(mp.outputs[0], t.inputs[0]); L.new(t.outputs[0], b.inputs['Alpha']); tl = b.inputs['Transmission Weight']; tl.default_value = .15
    cy = (WY0 + WY1) / 2; cloth('lace', 1.12, .56, lc, (-.10, cy, 1.53), (0, 0, math.radians(90)), folds=8, depth=.018, seed=6, years=(0, 1925), res=.012, thick=0); cyl('lrod', (-.10, WY0, 1.53), (-.10, WY1, 1.53), .005, BRASS, years=(0, 1925))
    dk = mat('drape', (.115, .040, .030), .95, bump=.4, bscale=260); ck2 = mat('gingham', (.70, .62, .48), .92, bump=.3, bscale=260)
    for s, yy in ((-1, WY0 + .02), (1, WY1 - .02)):
        for o in (cloth('drape', .30, 1.22, dk, (.078, yy, 2.12), (0, 0, math.radians(90)), folds=3.5, depth=.035, seed=s + 3, years=(0, 1925)), cloth('drape2', .30, 1.16, ck2, (.078, yy, 2.12), (0, 0, math.radians(90)), folds=3.5, depth=.032, seed=s + 5, years=(1925, 9999))):
            bpy.context.view_layer.update(); M_ = o.matrix_world.copy(); I_ = M_.inverted()
            for v in o.data.vertices: q = M_ @ v.co; k = max(0, min(1, (WZ0 + .30 - q.z) / .28)); k = k * k * (3 - 2 * k); q.x = q.x + .030 * k; q.x = max(q.x, .1155 + .10 * max(0, min(q.x, .06))) if q.z < WZ0 + .012 and q.z > WZ0 - .05 else q.x; v.co = I_ @ q                       # the hem hangs out over the sill
    cyl('crod', (.078, WY0 - .16, 2.13), (.078, WY1 + .16, 2.13), .011, BRASS)
    # rag rug
    o = rag_rug((1.98, 2.86), 1.36, .62, .03); o['washday_off'] = 1
    # by the fire: one chair
    for m_ in prop('painted_wooden_chair_01', (3.02, 2.98, 0), math.radians(118), .92, tint=(.30, .205, .135)): m_['chair'] = 1

def wireless():
    """Round bakelite set, the first outside voice in the room."""
    Y = (1934.6, 9999); bk = MATS.get('bakelite') or mat('bakelite', (.022, .012, .008), .22); c = (.62, 3.72, 1.03); R = (math.radians(90), 0, 0); br = mat('bakelite2', (.055, .022, .012), .16, vary=.15)
    lathe('wbody', [(0, -.09), (.140, -.09), (.158, -.075), (.163, -.03), (.163, .03), (.158, .055), (.148, .062), (.128, .062), (.124, .052), (0, .052)], br, c, rot=R, years=Y, seg=64)
    lathe('wcloth', [(0, .053), (.123, .053)], mat('spk', (.36, .24, .11), .9, bump=.6, bscale=500), c, rot=R, years=Y, seg=48)
    for x in (-.042, 0, .042): box('wbar', (c[0] + x, c[1] - .060, c[2] - .01), (.012, .014, .20), br, .004, years=Y)
    lathe('wdial', [(.066, .058), (.108, .058), (.108, .066), (.066, .066), (.066, .058)], mat('dialoff', (.22, .15, .07), .25), (c[0], c[1], c[2]), rot=R, years=Y, seg=48); box('wdialmask', (c[0], c[1] - .064, c[2] - .062), (.235, .012, .124), br, .004, years=Y)
    for x in (-.09, 0, .09): cyl('wknob', (c[0] + x, c[1] - .055, c[2] - .105 + abs(x) * .25), (c[0] + x, c[1] - .090, c[2] - .105 + abs(x) * .25), .017, bk, years=Y)
    box('wfoot', (c[0], c[1], .888), (.22, .13, .03), br, .008, years=Y)

def build(swing=(0, 0), turn=40):
    reset(); random.seed(1); materials(); shell(); scullery(); kitchen_range(); dresser(); sink(); T = table(); M = mangle(turn=turn); airer(); gas_lamp((0, WIRED + .35)); electric(swing=swing); daylight(); dressing(); wireless(); skyline(); decor.build()
    camera(); return dict(table=T, mangle=M)
