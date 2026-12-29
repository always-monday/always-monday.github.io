"""Materials that show use: every surface carries its own dirt, wear and unevenness, and ages with the year."""
import bpy, os, math
from kit import MATS, PAT, HERE, img, year_value
T1, T2 = (os.path.join(HERE, 'assets', d) for d in ('tex', 'tex2'))

class G:
    """A material under construction. Everything returns a socket, numbers and colours are accepted anywhere."""
    def __init__(s, name, rest=False): s.rest = rest; s.name = name; s.mat = bpy.data.materials.new(name); s.mat.use_nodes = True; s.nt = s.mat.node_tree; s.N, s.L = s.nt.nodes, s.nt.links; s.b = s.N['Principled BSDF']; s._c = {}
    def put(s, sock, v):
        if v is None: return
        if hasattr(v, 'node'): s.L.new(v, sock)
        elif isinstance(v, tuple) and len(v) == 3 and sock.type == 'RGBA': sock.default_value = (*v, 1)
        else: sock.default_value = v
    def node(s, t, out=0, inp=None, **kw):
        n = s.N.new(t); [setattr(n, k, v) for k, v in kw.items()]; [s.put(n.inputs[k], v) for k, v in (inp or {}).items()]; return n.outputs[out]
    def geo(s, k='Position'):
        if 'geo' not in s._c: s._c['geo'] = s.N.new('ShaderNodeNewGeometry')
        return s._c['geo'].outputs[k]
    def obj(s):
        if s.rest:                          # clothes: a coordinate sewn into the cloth, so nothing swims when she moves
            if 'rest' not in s._c: a = s.N.new('ShaderNodeAttribute'); a.attribute_name = 'rest'; s._c['rest'] = a.outputs['Vector']
            return s._c['rest']
        if 'tc' not in s._c: s._c['tc'] = s.N.new('ShaderNodeTexCoord')
        return s._c['tc'].outputs['Object']
    def uv(s):
        if 'tc' not in s._c: s._c['tc'] = s.N.new('ShaderNodeTexCoord')
        return s._c['tc'].outputs['UV']
    def rand(s):
        if 'oi' not in s._c: s._c['oi'] = s.N.new('ShaderNodeObjectInfo')
        return s._c['oi'].outputs['Random']
    def xyz(s, v=None):
        v = v or s.geo(); n = s.N.new('ShaderNodeSeparateXYZ'); s.L.new(v, n.inputs[0]); return n.outputs[0], n.outputs[1], n.outputs[2]
    def rgb(s, v): n = s.N.new('ShaderNodeSeparateColor'); s.L.new(v, n.inputs[0]); return n.outputs[0], n.outputs[1], n.outputs[2]
    def m(s, op, a, c=None, d=None, clamp=False): return s.node('ShaderNodeMath', 0, {k: v for k, v in enumerate((a, c, d)) if v is not None}, operation=op, use_clamp=clamp)
    def ramp(s, v, a, c, lo=0., hi=1.): return s.node('ShaderNodeMapRange', 0, {0: v, 1: a, 2: c, 3: lo, 4: hi}, interpolation_type='SMOOTHSTEP')
    def mix(s, f, a, c, mode='MIX'): return s.node('ShaderNodeMix', 2, {0: f, 6: a, 7: c}, data_type='RGBA', blend_type=mode)
    def scale(s, c, k): return s.node('ShaderNodeVectorMath', 0, {0: c, 'Scale': k}, operation='SCALE')
    def hsv(s, c, sat=1., val=1., hue=.5): return s.node('ShaderNodeHueSaturation', 0, {'Hue': hue, 'Saturation': sat, 'Value': val, 'Color': c})
    def bw(s, c): return s.node('ShaderNodeRGBToBW', 0, {0: c})
    def noise(s, scale, detail=5, co=None, rough=.55, dist=0., out=0): return s.node('ShaderNodeTexNoise', out, {'Vector': co or s.obj(), 'Scale': scale, 'Detail': detail, 'Roughness': rough, 'Distortion': dist})
    def map(s, co, scale=1., rot=(0, 0, 0), loc=(0, 0, 0), spread=False):
        n = s.N.new('ShaderNodeMapping'); s.put(n.inputs['Vector'], co); n.inputs['Scale'].default_value = (scale,) * 3 if isinstance(scale, (int, float)) else scale; n.inputs['Rotation'].default_value = rot
        if spread: s.L.new(s.node('ShaderNodeVectorMath', 0, {0: (7.3, 3.1, 5.7), 'Scale': s.rand()}, operation='SCALE'), n.inputs['Location'])
        else: n.inputs['Location'].default_value = loc
        return n.outputs[0]
    def tex(s, path, co, color=True, box=True, blend=.25):
        t = img(path, s.nt, color); s.L.new(co, t.inputs['Vector'])
        if box: t.projection = 'BOX'; t.projection_blend = blend
        return t.outputs[0]
    def photo(s, name, tile, co=None, rot=(0, 0, 0), spread=True, root=None):
        """diff, rough, height of a photographed surface, repeating every `tile` metres."""
        d = next(p for p in (f'{T2}/{name}', f'{T1}/{name}') if os.path.isdir(p)); v = s.map(co or s.obj(), 1 / tile, rot, spread=spread); c = s.tex(d + '/diff.jpg', v); r = s.tex(d + '/rough.jpg', v, False); h = s.tex(d + '/disp.jpg', v, False) if os.path.exists(d + '/disp.jpg') else s.bw(c); return c, r, h
    def smear(s, name, tile, co=None): return s.tex(f'{T2}/im_{name}.jpg', s.map(co or s.obj(), 1 / tile, spread=True), False)
    def crevice(s, dist=.06, inside=False): return s.m('SUBTRACT', 1, s.node('ShaderNodeAmbientOcclusion', 'AO', {'Distance': dist}, samples=5, inside=inside), clamp=True)
    def edge(s, lo=.51, hi=.60): return s.ramp(s.geo('Pointiness'), lo, hi)
    def up(s, lo=.55, hi=.95): return s.ramp(s.xyz(s.geo('Normal'))[2], lo, hi)
    def year(s, *curve): return year_value(s.nt, list(curve)).outputs[0]
    def bump(s, h, k=.3, d=.004, base=None): return s.node('ShaderNodeBump', 0, {'Strength': k, 'Distance': d, 'Height': h, 'Normal': base})
    def done(s, color=None, rough=None, normal=None, metal=None, **kw):
        for k, v in (('Base Color', color), ('Roughness', rough), ('Normal', normal), ('Metallic', metal)): s.put(s.b.inputs[k], v)
        for k, v in kw.items(): s.put(s.b.inputs[k.replace('_', ' ')], v)
        MATS[s.name] = s.mat; return s.mat
    def thin(s, k=.3, tint=(1, .96, .88)):
        """Let some light through, as cotton and paper do."""
        o = s.N['Material Output']; t = s.N.new('ShaderNodeBsdfTranslucent'); mx = s.N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = k; src = s.b.inputs['Base Color']
        if src.links: s.L.new(s.mix(1., src.links[0].from_socket, tint, 'MULTIPLY'), t.inputs['Color'])
        else: t.inputs['Color'].default_value = src.default_value
        if s.b.inputs['Normal'].links: s.L.new(s.b.inputs['Normal'].links[0].from_socket, t.inputs['Normal'])
        s.L.new(s.b.outputs[0], mx.inputs[1]); s.L.new(t.outputs[0], mx.inputs[2]); s.L.new(mx.outputs[0], o.inputs['Surface'])

# ---------------------------------------------------------------- metals
def iron(name='iron', near_fire=True):
    """Cast iron, black-leaded once a week: smeary graphite sheen, bright where brushed, ash on the flats."""
    g = G(name); sm = g.smear('surfaceimperfections013', .55); n = g.noise(120, 4); n2 = g.noise(7, 5); c = g.mix(g.ramp(n2, .35, .75, 0, .6), (.011, .011, .013), (.030, .029, .030)); c = g.mix(g.m('MULTIPLY', g.edge(.505, .56), .55), c, (.12, .12, .125))
    if near_fire: d = g.node('ShaderNodeVectorMath', 'Value', {0: g.geo(), 1: (2.0, 3.62, .72)}, operation='DISTANCE'); hot = g.m('MULTIPLY', g.ramp(d, .42, .16), g.ramp(n2, .3, .6)); c = g.mix(g.m('MULTIPLY', hot, .7), c, (.055, .036, .026))
    ash = g.m('MULTIPLY', g.up(), g.ramp(g.noise(16, 6), .48, .78, 0, .38)); c = g.mix(ash, c, (.11, .10, .09)); r = g.m('ADD', g.m('MULTIPLY', sm, .24), g.m('ADD', .19, g.m('MULTIPLY', ash, .5)), clamp=True); return g.done(c, r, g.bump(n, .22, .0016, g.bump(n2, .25, .006)), .55, Specular_IOR_Level=.6)
def steel(name='steel', base=(.46, .45, .44), rough=.24, spots=.35):
    g = G(name); s = g.smear('scratches004', .25); k = g.smear('surfaceimperfections001', .4); rust = g.m('MULTIPLY', g.ramp(g.noise(26, 6), .60, .76), spots); cr = g.crevice(.025); c = g.mix(g.m('MAXIMUM', rust, g.m('MULTIPLY', cr, .7)), base, (.085, .048, .028)); r = g.m('ADD', rough, g.m('ADD', g.m('MULTIPLY', k, .28), g.m('MULTIPLY', rust, .5)), clamp=True); return g.done(c, r, g.bump(s, .06, .0006, g.bump(g.noise(9, 3), .10, .004)), g.m('SUBTRACT', 1., g.m('MULTIPLY', rust, .8)))
def zinc(name='zinc', dark=1.):
    """Galvanised sheet: spangle, dull oxide, water marks, a dent or two."""
    g = G(name); v = g.N.new('ShaderNodeTexVoronoi'); s_ = g.map(g.obj(), 1., spread=True); g.L.new(s_, v.inputs['Vector']); v.inputs['Scale'].default_value = 48; cell = g.rgb(v.outputs['Color'])[0]; ox = g.ramp(g.noise(9, 7, dist=.6), .40, .70); drip = g.ramp(g.noise(7, 6, g.map(g.obj(), (1., 1., .12), spread=True)), .5, .72); c = g.mix(cell, (.34 * dark, .355 * dark, .365 * dark), (.46 * dark, .47 * dark, .475 * dark)); c = g.mix(g.m('MULTIPLY', ox, .55), c, (.42 * dark, .41 * dark, .39 * dark)); c = g.mix(g.m('MULTIPLY', drip, .35), c, (.20, .19, .17)); c = g.mix(g.m('MULTIPLY', g.crevice(.05), .8), c, (.06, .055, .05)); r = g.m('ADD', .36, g.m('ADD', g.m('MULTIPLY', ox, .30), g.m('MULTIPLY', cell, .08)), clamp=True); return g.done(c, r, g.bump(g.noise(11, 3), .5, .010), g.m('SUBTRACT', .9, g.m('MULTIPLY', ox, .5)))
def yellow(name, base, tarnish, k=.6, rough=.20):
    g = G(name); t = g.m('MAXIMUM', g.m('MULTIPLY', g.ramp(g.noise(13, 6), .42, .72), k), g.m('MULTIPLY', g.crevice(.03), .95)); c = g.mix(t, base, tarnish); r = g.m('ADD', rough, g.m('ADD', g.m('MULTIPLY', t, .32), g.m('MULTIPLY', g.smear('fingerprints003', .16), .16)), clamp=True); return g.done(c, r, g.bump(g.noise(30, 3), .08, .002), 1.)

# ---------------------------------------------------------------- wood, stone, lime
def wood(name, tex='raw_wooden_floor_01', tile=1.1, tint=(1, 1, 1), sat=.7, val=1., rot=(0, 0, 0), rough=0., scrub=0., grease=.3, co=None):
    g = G(name); d, r, h = g.photo(tex, tile, co, rot); c = g.mix(1., g.hsv(d, sat, val), tint, 'MULTIPLY'); c = g.hsv(c, 1., g.m('ADD', .82, g.m('MULTIPLY', g.rand(), .36))); st = g.m('MULTIPLY', g.ramp(g.noise(5.5, 6, dist=.5), .52, .72), grease); c = g.mix(st, c, (.055, .034, .020)); c = g.mix(g.m('MULTIPLY', g.edge(.51, .57), scrub), c, (.52, .42, .29)); c = g.mix(g.m('MULTIPLY', g.crevice(.05), .85), c, (.022, .015, .010)); rr = g.m('ADD', g.m('MULTIPLY', r, .8), g.m('ADD', rough, g.m('MULTIPLY', g.smear('smear007', .6), -.18)), clamp=True); return g.done(c, rr, g.bump(h, .35, .003))
def tabletop(c, rot):
    """Deal boards scrubbed with sand and soda every week: pale in the middle, grey at the edge, ridged where the soft wood has gone, ringed by hot pots."""
    g = G('tabletop'); q = g.map(g.geo(), 1., (0, 0, -rot)); X, Y, Z = g.xyz(q); cx, cy = c[0] * math.cos(rot) + c[1] * math.sin(rot), -c[0] * math.sin(rot) + c[1] * math.cos(rot); x, y = g.m('SUBTRACT', X, cx), g.m('SUBTRACT', Y, cy); co = g.node('ShaderNodeCombineXYZ', 0, {0: x, 1: y, 2: g.rand()}); K = lambda a, b: g.map(co, (a, b, 9.))
    wav = g.m('MULTIPLY', g.noise(3.2, 3, g.map(co, (.5, 1, 9.))), .30); ring_ = g.node('ShaderNodeCombineXYZ', 0, {0: g.m('MULTIPLY', x, .035), 1: g.m('ADD', y, g.m('MULTIPLY', wav, .10)), 2: g.m('MULTIPLY', g.rand(), 9.)}); gr = g.noise(62, 4, ring_, .60, .3); fine = g.noise(240, 3, ring_, .6); base = g.mix(g.ramp(gr, .34, .66), (.40, .285, .165), (.235, .140, .070)); base = g.mix(g.m('MULTIPLY', g.ramp(fine, .5, .75), .35), base, (.16, .095, .050)); base = g.hsv(base, 1., g.m('ADD', .80, g.m('MULTIPLY', g.rand(), .40)))
    far = g.m('MAXIMUM', g.m('DIVIDE', g.m('ABSOLUTE', x), .62), g.m('DIVIDE', g.m('ABSOLUTE', y), .36)); mid = g.ramp(g.m('ADD', far, g.m('MULTIPLY', g.m('SUBTRACT', g.noise(4.2, 5, co), .5), .55)), 1.02, .55); c_ = g.mix(g.m('MULTIPLY', mid, .55), base, g.mix(gr, (.56, .455, .315), (.40, .30, .19))); c_ = g.mix(g.m('MULTIPLY', g.ramp(far, .90, 1.02), .55), c_, (.085, .055, .033))
    knot = g.node('ShaderNodeTexVoronoi', 0, {'Vector': g.map(co, (1.9, 5.2, 9.)), 'Scale': 1.}); c_ = g.mix(g.ramp(knot, .10, .04, 0, .85), c_, (.095, .045, .020)); c_ = g.mix(g.ramp(g.noise(6.5, 6, co, .62, .6), .56, .72, 0, .55), c_, (.12, .078, .045))
    for a, b, r_, w_, k in ((.33, .06, .058, .0030, .60), (.38, .10, .060, .0024, .40), (-.18, -.13, .043, .0026, .55), (-.41, .15, .082, .0040, .55), (.02, .19, .040, .0022, .45), (.21, -.20, .046, .0026, .42)):
        d = g.m('SQRT', g.m('ADD', g.m('POWER', g.m('SUBTRACT', x, a), 2), g.m('POWER', g.m('SUBTRACT', y, b), 2))); e = g.m('MULTIPLY', g.ramp(g.m('ABSOLUTE', g.m('SUBTRACT', d, r_)), w_, w_ * .3), g.ramp(g.noise(17, 3, co), .30, .55)); c_ = g.mix(g.m('MULTIPLY', e, k), c_, (.060, .036, .020)); c_ = g.mix(g.ramp(d, r_, r_ * .9, 0, .10), c_, (.10, .065, .038))
    c_ = g.mix(g.m('MULTIPLY', g.crevice(.030), .95), c_, (.014, .010, .007)); return g.done(c_, g.m('ADD', .50, g.m('MULTIPLY', gr, .28)), g.bump(gr, -.55, .0035, g.bump(g.noise(5, 3, co), .45, .010)), Specular_IOR_Level=.4)
def firebrick(name='firebrick'):
    """The back of the fire: brick crusted with soot, burnt pale only where the flames keep it clean."""
    g = G(name); P = g.geo(); X, Y, Z = g.xyz(); row = g.m('FLOOR', g.m('DIVIDE', Z, .078)); u = g.m('ADD', X, g.m('MULTIPLY', row, .115)); j = g.m('MAXIMUM', g.ramp(g.m('ABSOLUTE', g.m('SUBTRACT', g.m('FRACT', g.m('DIVIDE', Z, .078)), .5)), .455, .485), g.ramp(g.m('ABSOLUTE', g.m('SUBTRACT', g.m('FRACT', g.m('DIVIDE', u, .23)), .5)), .480, .492)); n = g.noise(17, 7, P, .65); n2 = g.noise(55, 5, P)
    c = g.mix(g.ramp(n, .40, .64), (.0075, .0060, .0050), (.040, .026, .017)); hot = g.m('MULTIPLY', g.ramp(g.m('ADD', Z, g.m('MULTIPLY', n, .16)), .80, .62), g.ramp(n2, .3, .7, .4, 1.)); c = g.mix(g.m('MULTIPLY', hot, .55), c, (.105, .066, .042)); c = g.mix(g.m('MULTIPLY', j, .8), c, (.004, .003, .003)); return g.done(c, .95, g.bump(g.m('SUBTRACT', n, j), .9, .008, g.bump(n2, .5, .003)))
def lino(name='lino'):
    """Inlaid lino, waxed at the edges, worn dull and through to the jute where she stands and walks."""
    g = G(name); P = g.geo(); X, Y, Z = g.xyz(); t = g.tex(f'{PAT}/lino.jpg', g.map(P, 1 / .84), box=False); n = g.noise(1.3, 6, P); f = g.noise(7, 7, P, .62)
    near = lambda x, y, a, b: g.ramp(g.node('ShaderNodeVectorMath', 'Value', {0: g.node('ShaderNodeCombineXYZ', 0, {0: X, 1: Y}), 1: (x, y, 0)}, operation='DISTANCE'), b, a)
    walk = g.m('MAXIMUM', g.m('MAXIMUM', near(2.0, 3.0, .1, .9), near(1.0, 2.75, .1, .75)), g.m('MAXIMUM', near(3.6, 3.5, .1, .85), near(2.75, 2.9, .1, .7))); w = g.m('MULTIPLY', walk, g.ramp(f, .30, .62), clamp=True); thru = g.m('MULTIPLY', w, g.ramp(g.noise(15, 7, P, .66), .56, .64)); c = g.hsv(t, .82, g.m('ADD', .62, g.m('MULTIPLY', n, .5))); c = g.mix(g.m('MULTIPLY', w, .45), c, (.135, .100, .066)); c = g.mix(g.m('MULTIPLY', thru, .75), c, (.095, .062, .036))
    seam = g.ramp(g.m('ABSOLUTE', g.m('SUBTRACT', Y, 2.52)), .004, .0015); c = g.mix(g.m('MULTIPLY', seam, .85), c, (.02, .014, .010)); c = g.mix(g.m('MULTIPLY', g.crevice(.06), .7), c, (.02, .015, .010)); r = g.m('ADD', g.m('ADD', .50, g.m('MULTIPLY', w, .26)), g.m('MULTIPLY', g.smear('surfaceimperfections001', .9, P), .25), clamp=True); return g.done(c, r, g.bump(g.noise(3.2, 4, P), .35, .012, g.bump(thru, -.3, .002)), Specular_IOR_Level=.20)
def flag(name='flag'):
    """York stone worn into shallow dishes by a century of clogs; every slab a slightly different colour."""
    g = G(name); d, r, h = g.photo('grey_plaster_02', 1.35); d2, _r, h2 = g.photo('concrete_floor_worn_001', 1.1); c = g.mix(.5, g.hsv(d, .55, 1.0), g.hsv(d2, .35, 1.25)); tone = g.mix(g.rand(), (.86, .78, .66), (1.0, .95, .86)); c = g.mix(1., c, tone, 'MULTIPLY'); c = g.hsv(c, 1., g.m('ADD', .78, g.m('MULTIPLY', g.rand(), .5))); cr = g.crevice(.07); c = g.mix(g.m('MULTIPLY', cr, .9), c, (.018, .014, .011)); w = g.ramp(g.noise(1.4, 4, g.geo()), .38, .66); st = g.ramp(g.noise(3.1, 7, g.geo(), dist=.8), .56, .70, 0, .45); c = g.mix(st, c, (.05, .042, .034)); r2 = g.m('SUBTRACT', g.m('MULTIPLY', r, .95), g.m('MULTIPLY', w, .40), clamp=True); return g.done(c, r2, g.bump(h2, .35, .006, g.bump(g.noise(3.5, 3, g.geo()), .5, .02)), Specular_IOR_Level=.45)
def brick(name='whitebrick'):
    g = G(name); d, r, h = g.photo('factory_brick', 1.6, g.geo(), spread=False); c = g.mix(1., g.hsv(d, .14, 1.75), (1., .965, .88), 'MULTIPLY'); z = g.xyz()[2]; dp = g.m('MULTIPLY', g.ramp(g.m('ADD', z, g.m('MULTIPLY', g.noise(2.2, 6, g.geo()), .9)), 1.35, .55), .6); c = g.mix(dp, c, (.16, .135, .095)); c = g.mix(g.ramp(g.noise(4, 7, g.geo(), dist=.7), .60, .74, 0, .5), c, (.28, .24, .18)); c = g.mix(g.m('MULTIPLY', g.crevice(.05), .6), c, (.04, .034, .028)); return g.done(c, .88, g.bump(h, .9, .008))
def lime(name='limewash', lamp=(2.12, 2.35, 2.38), papered=1934.4, grain=None):
    """Ceiling: many coats of whitewash, brushed on, sooted above the lamp and the range."""
    g = G(name); P = g.geo(); d, r, h = g.photo('beige_wall_001', .9, P, spread=False); br = g.noise(26, 5, g.map(P, (1., .10, 1.)), .6); hal = lambda c, a, b_: g.ramp(g.node('ShaderNodeVectorMath', 'Value', {0: P, 1: c}, operation='DISTANCE'), b_, a); n = g.noise(1.7, 7, P, .6, .5)
    f = g.m('MAXIMUM', hal(lamp, .05, .8), g.m('MULTIPLY', hal((1.98, 3.6, 2.42), .1, 1.35), .9)); f = g.m('ADD', f, g.m('MULTIPLY', g.m('SUBTRACT', n, .42), 1.0), clamp=True); f = g.m('MULTIPLY', f, g.year((1900, .50), (1916, .78), (1932, .97), (papered - .01, .97), (papered, .08))); c = g.mix(g.ramp(br, .3, .75), (.58, .52, .40), (.70, .645, .52)); c = g.mix(f, c, (.030, .024, .017)); flake = g.ramp(g.noise(9, 7, P, .65), .66, .69); c = g.mix(g.m('MULTIPLY', flake, g.year((1900, .55), (papered - .01, .8), (papered, .0))), c, (.13, .085, .05)); c = g.mix(g.m('MULTIPLY', g.crevice(.05), .75), c, (.03, .024, .018))
    extra = None
    if grain:                                                                           # old timber under the lime: grain, shakes, knots
        K = lambda a: (a, 1, 1) if grain == 'x' else (1, a, 1); gr = g.noise(85, 5, g.map(P, K(.022)), .62, .25); sh = g.noise(21, 6, g.map(P, K(.020)), .62, .10); crack = g.m('MULTIPLY', g.ramp(g.m('ABSOLUTE', g.m('SUBTRACT', sh, .5)), .010, .001), g.ramp(g.noise(1.9, 3, P), .50, .62)); c = g.mix(g.m('MULTIPLY', g.ramp(gr, .50, .72), .42), c, g.scale(c, .42)); c = g.mix(g.m('MULTIPLY', crack, .60), c, g.scale(c, .16)); worn = g.m('MULTIPLY', g.edge(.515, .56), g.ramp(g.noise(6, 5, P), .42, .60)); c = g.mix(g.m('MULTIPLY', worn, .55), c, (.17, .105, .058)); extra = g.bump(gr, .80, .0050, g.bump(crack, -.8, .006))
    return g.done(c, .92, g.bump(br, .30, .004, g.bump(n, .4, .02, g.bump(flake, .5, .003, extra))))

# ---------------------------------------------------------------- paint
def paint(name, before, after, rough=.30, wear=.5, papered=1934.4, grain=False):
    """Oil paint put on by hand, chipped at the edges, greasy where hands go, repainted when the room is done up."""
    g = G(name); P = g.geo(); isnew = g.year((papered - .01, 0), (papered, 1)); n = g.noise(6, 6, P); strokes = g.noise(70, 3, g.map(P, (1., 1., .05)), .5); old = before
    if grain: w = g.noise(34, 6, g.map(P, (1., 1., .06)), .6, 1.2); old = g.mix(g.ramp(w, .38, .66), before, tuple(x * 2.3 for x in before))
    c = g.mix(isnew, old, after); c = g.hsv(c, 1., g.m('ADD', .84, g.m('MULTIPLY', n, .32))); chip = g.m('MULTIPLY', g.ramp(g.m('ADD', g.m('ADD', g.noise(27, 8, P, .66), g.m('MULTIPLY', g.m('SUBTRACT', g.noise(2.1, 3, P), .5), .30)), g.m('MULTIPLY', g.edge(.51, .60), .15)), .725, .740), g.m('SUBTRACT', 1., g.m('MULTIPLY', isnew, .62))); c = g.mix(g.m('MULTIPLY', chip, wear * 1.5), c, g.mix(g.noise(40, 3, P), (.10, .060, .034), (.20, .145, .090))); z = g.xyz()[2]; low = g.m('MULTIPLY', g.ramp(g.m('ADD', z, g.m('MULTIPLY', n, .25)), .42, .10), .55); c = g.mix(low, c, (.035, .026, .018)); c = g.mix(g.m('MULTIPLY', g.crevice(.04), g.m('SUBTRACT', .9, g.m('MULTIPLY', isnew, .35))), c, (.020, .014, .010)); r = g.m('ADD', rough, g.m('ADD', g.m('MULTIPLY', g.smear('smear007', .7, P), .24), g.m('MULTIPLY', low, .4)), clamp=True); return g.done(c, r, g.bump(chip, -.35, .0015, g.bump(strokes, .10, .0015)))

# ---------------------------------------------------------------- cloth
def cloth(name, color, weave='rough_linen', tile=.35, k=.35, thru=.28, fade=.12, stain=0., rough=.93, sheen=.15):
    g = G(name); d, r, h = g.photo(weave, tile); n = g.noise(4.5, 5); c = g.scale(color, g.m('ADD', 1 - fade, g.m('MULTIPLY', n, 2 * fade))); c = g.hsv(c, 1., g.m('ADD', .80, g.m('MULTIPLY', h, .4)))
    if stain: c = g.mix(g.ramp(g.noise(6, 6, dist=.8), .56, .74, 0, stain), c, (.10, .075, .045))
    m = g.done(c, rough, g.bump(h, k, .0016), 0., Sheen_Weight=sheen); thru and g.thin(thru); return m

def garment(name, color, fade=.16, stain=0., damp=None, print_=None, thru=.12, rough=.92, sheen=.2, weave=.35, stripe=None, cut=None, crumple=.30, press=None, over=None, jeans=None):
    """Worn cotton or wool. print_ = (petal, leaf, scale) scatters a small sprig; damp = height below which it is wet from the tub."""
    # over = (blouse, binding): a crossover overall of the printed stuff, worn on top of a plain blouse
    g = G(name, rest=True); co = g.obj(); n = g.noise(5, 5); f = g.noise(1100, 2); c = g.scale(color, g.m('ADD', 1 - fade, g.m('MULTIPLY', n, 2 * fade)))
    if stripe:
        sc_, per, wid = stripe; X, Y, Z = g.xyz(co); ph = g.m('MULTIPLY', X, 2 * math.pi / per)
        if cut:                                                                         # sleeves are cut along the arm, so their stripes run down it and turn at the armhole
            ax = g.m('ABSOLUTE', X); dx, dz = g.m('SUBTRACT', ax, cut['sx']), g.m('SUBTRACT', Z, cut['sz']); up = g.m('ADD', g.m('MULTIPLY', dx, .7226), g.m('MULTIPLY', dz, .691)); al = g.m('SUBTRACT', g.m('MULTIPLY', dx, .691), g.m('MULTIPLY', dz, .7226)); ang = g.m('ARCTAN2', g.m('ADD', g.m('SUBTRACT', Y, cut['mid']), g.m('MULTIPLY', al, .039)), up)
            slv = g.m('MULTIPLY', g.m('GREATER_THAN', g.m('SUBTRACT', ax, g.m('MULTIPLY', g.m('SUBTRACT', cut['yoke'], Z), .16)), cut['arm']), g.m('GREATER_THAN', g.m('ADD', dx, g.m('MULTIPLY', dz, .956)), -.105)); ph = g.m('ADD', g.m('MULTIPLY', ph, g.m('SUBTRACT', 1, slv)), g.m('MULTIPLY', g.m('MULTIPLY', ang, round(2 * math.pi * .062 / per)), slv))
        q = g.m('SINE', ph); c = g.mix(g.m('MULTIPLY', g.ramp(q, 1 - wid * 2 - .12, 1 - wid * 2 + .12), .72), c, sc_)
    if print_:
        a, b_, k = print_; v = g.N.new('ShaderNodeTexVoronoi'); g.L.new(co, v.inputs['Vector']); v.inputs['Scale'].default_value = k; d, r = v.outputs['Distance'], g.rgb(v.outputs['Color'])[0]; w = g.m('ADD', d, g.m('MULTIPLY', g.noise(k * 6, 2), .16)); c = g.mix(g.m('MULTIPLY', g.ramp(w, .44, .40), .75), c, g.mix(g.m('GREATER_THAN', r, .5), a, b_)); c = g.mix(g.m('MULTIPLY', g.ramp(w, .15, .10), .8), c, (.42, .27, .07))
    c = g.hsv(c, 1., g.m('ADD', .90, g.m('MULTIPLY', f, .20)))
    fold = None
    if cut:                                                                             # sewn, not poured: yoke, armholes, side seams, a buttoned front
        X, Y, Z = g.xyz(co); ax = g.m('ABSOLUTE', X); ln = lambda v, at, w=.0016: g.ramp(g.m('ABSOLUTE', g.m('SUBTRACT', v, at)), w, w * .3); back = g.m('GREATER_THAN', Y, cut['mid']); front = g.m('SUBTRACT', 1, back)
        pl = 1.
        if over:
            sv = g.m('MULTIPLY', g.m('GREATER_THAN', g.m('SUBTRACT', ax, g.m('MULTIPLY', g.m('SUBTRACT', cut['yoke'], Z), .16)), cut['arm'] - .012), g.m('GREATER_THAN', g.m('ADD', g.m('SUBTRACT', ax, cut['sx']), g.m('MULTIPLY', g.m('SUBTRACT', Z, cut['sz']), .956)), -.105)); zv = cut['sz'] - .125; vee = g.m('SUBTRACT', g.m('MULTIPLY', g.m('SUBTRACT', Z, zv), .46), ax)
            neck = g.m('MAXIMUM', g.m('MULTIPLY', front, g.m('GREATER_THAN', vee, 0)), g.m('GREATER_THAN', Z, cut['sz'] + .050)); zb = g.m('ADD', cut['sz'] + (.012 if cut.get('plain') else .050), g.m('MULTIPLY', g.m('MULTIPLY', ax, ax), 3.2)); neck = g.m('MAXIMUM', neck, g.m('MULTIPLY', back, g.m('GREATER_THAN', Z, zb))) if cut.get('plain') else neck; pl = g.m('MAXIMUM', sv, neck); pr_ = c; c = g.mix(pl, c, g.scale(over[0], g.m('ADD', .88, g.m('MULTIPLY', n, .24))))
            hem_ = g.m('MAXIMUM', g.m('MULTIPLY', ln(vee, 0, .0050), g.m('MULTIPLY', front, g.m('GREATER_THAN', Z, zv - .004))), g.m('MAXIMUM', g.m('MULTIPLY', ln(g.m('SUBTRACT', ax, g.m('MULTIPLY', g.m('SUBTRACT', cut['yoke'], Z), .16)), cut['arm'] - .014, .0050), g.m('GREATER_THAN', Z, cut['pit'])), g.m('MULTIPLY', ln(X, g.m('MULTIPLY', g.m('SUBTRACT', zv, Z), .40), .0050), g.m('MULTIPLY', front, g.m('LESS_THAN', Z, zv)))))
            if cut.get('plain'): hem_ = g.m('MAXIMUM', hem_, g.m('MULTIPLY', ln(Z, zb, .0045), g.m('MULTIPLY', back, g.m('LESS_THAN', ax, cut['arm'] - .010))))      # bound at the back of the neck too
        yoke = g.m('MULTIPLY', ln(g.m('ADD', Z, g.m('MULTIPLY', ax, .10)), cut['yoke']), g.m('LESS_THAN', ax, cut['arm'])); arm = g.m('MULTIPLY', ln(g.m('SUBTRACT', ax, g.m('MULTIPLY', g.m('SUBTRACT', cut['yoke'], Z), .16)), cut['arm']), g.m('GREATER_THAN', Z, cut['pit'])); side = g.m('MULTIPLY', ln(Y, cut['mid'], .0022), g.m('LESS_THAN', Z, cut['pit']))
        edge = g.m('MULTIPLY', ln(ax, .0155), front); band = g.m('MULTIPLY', g.ramp(ax, .0165, .0145), front); zz = g.m('SUBTRACT', g.m('MULTIPLY', g.m('FRACT', g.m('DIVIDE', Z, .062)), .062), .031); bd = g.m('SQRT', g.m('ADD', g.m('MULTIPLY', X, X), g.m('MULTIPLY', zz, zz))); but = g.m('MULTIPLY', g.ramp(bd, .0056, .0046), front); hole = g.m('MULTIPLY', g.ramp(bd, .0018, .0012), front)
        if over: yoke, edge, band, but, hole = (g.m('MULTIPLY', q, 0. if cut.get('plain') else pl) for q in (yoke, edge, band, but, hole)); c = g.mix(hem_, c, over[1])
        seams = g.m('MAXIMUM', g.m('MAXIMUM', yoke, arm), g.m('MAXIMUM', side, edge)); c = g.mix(g.m('MULTIPLY', seams, .55), c, g.scale(c, .35)); c = g.mix(but, c, cut.get('button', (.50, .46, .38))); c = g.mix(hole, c, (.05, .04, .03))
        gath = g.m('MULTIPLY', g.m('MULTIPLY', g.m('SINE', g.m('MULTIPLY', X, 520)), g.ramp(g.m('ADD', Z, g.m('MULTIPLY', ax, .10)), cut['yoke'] - .055, cut['yoke'] - .004)), g.m('LESS_THAN', g.m('ADD', Z, g.m('MULTIPLY', ax, .10)), cut['yoke'])); gath = g.m('MULTIPLY', gath, pl) if over else gath; fold = g.m('ADD', g.m('SUBTRACT', g.m('ADD', g.m('MULTIPLY', band, .5), g.m('MULTIPLY', but, 1.4)), g.m('MULTIPLY', seams, .9)), g.m('MULTIPLY', gath, .35))
    if jeans is not None:                                                                # waistband, yoke, two back pockets, seams down the legs, a turned hem; all sewn with a thread that shows
        J, th = jeans; hi, cr, kn, lo = J[:4]; X, Y, Z = g.xyz(co); ax = g.m('ABSOLUTE', X); ln = lambda v, at, w=.0016: g.ramp(g.m('ABSOLUTE', g.m('SUBTRACT', v, at)), w, w * .35); less, more = (lambda a, b: g.m('LESS_THAN', a, b)), (lambda a, b: g.m('GREATER_THAN', a, b)); A = lambda *q: __import__('functools').reduce(lambda a, b: g.m('MULTIPLY', a, b), q); O = lambda *q: __import__('functools').reduce(lambda a, b: g.m('MAXIMUM', a, b), q)
        poly = lambda P, z: __import__('functools').reduce(lambda a, b: g.m('ADD', g.m('MULTIPLY', a, z), b), P[1:], P[0]); zc = g.m('MINIMUM', Z, cr); cx, cy = poly(list(J[4:7]), zc), poly(list(J[7:11]), g.m('MINIMUM', Z, cr - .02)); back = more(Y, -.020); wb = hi - .050; out_ = more(ax, cx)
        side = A(ln(Y, cy), O(less(Z, cr), more(ax, .10)), less(Z, wb)); mid = A(ln(X, 0), more(Z, cr - .01), less(Z, wb)); yk = g.m('SUBTRACT', Z, g.m('MULTIPLY', ax, .24)); yoke = A(ln(yk, wb - .062), back, less(Z, wb)); band = ln(Z, wb); hem = ln(Z, lo + .017, .0010)
        px = g.m('ABSOLUTE', g.m('SUBTRACT', ax, .076)); pz = g.m('SUBTRACT', Z, g.m('MULTIPLY', ax, .06)); zt = wb - .082; sd_ = O(g.m('SUBTRACT', px, g.m('ADD', .052, g.m('MULTIPLY', g.m('SUBTRACT', pz, zt), .07))), g.m('SUBTRACT', pz, zt), g.m('ADD', g.m('SUBTRACT', zt - .132, pz), g.m('MULTIPLY', px, .34))); pk = A(back, less(sd_, .004)); edge = A(pk, ln(sd_, -.0006, .0017)); st = A(pk, O(ln(sd_, -.0060, .0008), ln(g.m('SUBTRACT', pz, zt), -.018, .0008)), less(sd_, -.004))
        seams = O(side, mid, yoke, band, edge); stitch = O(st, A(O(ln(yk, wb - .067, .0008), 0), back, less(Z, wb)), ln(Z, wb + .0045, .0008), ln(Z, wb + .031, .0008), hem, A(ln(X, .0055, .0008), more(Z, cr + .01), less(Z, wb), back)); inside = A(pk, less(sd_, 0))
        worn_ = g.m('ADD', .84, g.m('MULTIPLY', g.noise(3.2, 4), .34)); seat = A(back, g.ramp(g.m('ABSOLUTE', g.m('SUBTRACT', Z, cr + .055)), .10, .0)); knee = g.ramp(g.m('ABSOLUTE', g.m('SUBTRACT', Z, kn)), .13, .0); c = g.hsv(c, 1., g.m('ADD', worn_, g.m('ADD', g.m('MULTIPLY', seat, .30), g.m('MULTIPLY', knee, .26))))
        c = g.mix(g.m('MULTIPLY', seams, .70), c, g.scale(c, .30)); c = g.mix(g.m('MULTIPLY', stitch, .80), c, th); fold = g.m('ADD', g.m('SUBTRACT', g.m('MULTIPLY', inside, .55), g.m('MULTIPLY', seams, .9)), g.m('ADD', g.m('MULTIPLY', stitch, .25), g.m('MULTIPLY', more(Z, wb), .5)))
    if stain: c = g.mix(g.ramp(g.noise(7, 6, dist=.9), .55, .72, 0, stain), c, (.12, .085, .05))
    r_ = rough
    if damp: z = g.xyz(co)[2]; q = g.ramp(g.m('ADD', z, g.m('MULTIPLY', g.noise(6, 5), .22)), damp + .16, damp + .06, 0, .55); c = g.mix(q, c, g.scale(c, .55)); r_ = g.m('SUBTRACT', rough, g.m('MULTIPLY', q, .20))
    if crumple or press:                                                              # sharp little ridges between soft hollows; the iron's own folds
        rid = lambda k, d_, o: g.m('SUBTRACT', 1, g.m('MULTIPLY', g.m('ABSOLUTE', g.m('SUBTRACT', g.noise(k, 3, g.map(co, (1, 1, .55), loc=(o, o, 0)), .5, d_), .5)), 5.), clamp=True); a_, b2 = rid(8.5, .7, 3.1), rid(21, .5, 8.4); cr_ = g.m('ADD', g.m('MULTIPLY', a_, .75), g.m('MULTIPLY', b2, .35)); fold = g.bump(cr_, min(1., crumple), .0065, None if fold is None else g.bump(fold, .8, .0022)); c = g.hsv(c, 1., g.m('ADD', 1 - .16 * crumple, g.m('MULTIPLY', cr_, .20 * crumple)))
        if press:
            X, Y, Z = g.xyz(co); ln = lambda v, per: g.ramp(g.m('ABSOLUTE', g.m('SUBTRACT', g.m('FRACT', g.m('ADD', g.m('DIVIDE', v, per), .5)), .5)), .010, .001); pr = g.m('MAXIMUM', ln(X, press[0]), ln(Z, press[1])); fold = g.bump(pr, .7, .0030, fold); c = g.mix(g.m('MULTIPLY', pr, .28), c, g.scale(c, 1.35))
    elif fold is not None: fold = g.bump(fold, .8, .0022)
    m = g.done(c, r_, g.bump(f, weave, .0009, g.bump(g.noise(60, 4), .25, .0025, fold)), 0., Sheen_Weight=sheen); thru and g.thin(thru); return m

# ---------------------------------------------------------------- the person
FACE = os.path.join(HERE, 'assets', 'face')
def skin(name='skin', top=1.557, front=-.12, worn=1., young=False):
    """Weathered skin: ruddy cheeks, nose and knuckles, shadows under the eyes, forearms reddened by hot water and soda."""
    g = G(name, rest=True); t = img(FACE + ('/young_caucasian_female/young_lightskinned_female_diffuse.png' if young else '/middleage_caucasian_female/middleage_lightskinned_female_diffuse.png'), g.nt); g.L.new(g.uv(), t.inputs[0]); X, Y, Z = g.xyz(g.obj()); x = g.m('ABSOLUTE', X); hand = g.ramp(x, .30, .55); n = g.noise(22, 5); fine = g.noise(75, 4); c = g.hsv(t.outputs[0], .95, .76)
    spot = lambda sx, z, y, r: g.ramp(g.m('SQRT', g.m('ADD', g.m('ADD', g.m('POWER', g.m('SUBTRACT', x, sx), 2), g.m('POWER', g.m('MULTIPLY', g.m('SUBTRACT', Z, top - z), 1.15), 2)), g.m('POWER', g.m('MULTIPLY', g.m('SUBTRACT', Y, front + y), .7), 2))), r, r * .25)
    red = g.m('MAXIMUM', g.m('MULTIPLY', spot(.040, .142, .030, .034), g.m('ADD', .35, g.m('MULTIPLY', n, .8))), g.m('MULTIPLY', spot(0., .140, .0, .020), .75)); c = g.mix(g.m('MULTIPLY', red, .50 * worn), c, (.44, .150, .105)); c = g.mix(g.m('MULTIPLY', spot(.032, .124, .018, .017), .38 * worn), c, (.20, .105, .080))
    c = g.mix(g.m('MULTIPLY', hand, .62), c, g.mix(g.ramp(n, .3, .7), (.40, .165, .115), (.50, .245, .175)), 'MIX'); c = g.mix(.55, c, g.scale(c, g.m('ADD', .72, g.m('MULTIPLY', fine, .56)))); c = g.mix(g.ramp(g.noise(190, 2), .66, .74, 0, .30), c, (.22, .11, .07))
    if young:                                                                          # nobody of nine has an even face: a red nose, freckles
        fr = g.m('MULTIPLY', g.ramp(g.noise(230, 1.5), .56, .66), g.m('MAXIMUM', spot(.026, .136, .020, .046), g.m('MULTIPLY', spot(0., .128, .0, .030), .9))); c = g.mix(g.m('MULTIPLY', fr, .55), c, (.27, .125, .062));
    shine = g.m('MAXIMUM', g.m('MAXIMUM', spot(0., .066, .012, .050), spot(0., .132, .0, .022)), g.m('MULTIPLY', hand, .12)); r = g.m('SUBTRACT', g.m('ADD', .47, g.m('MULTIPLY', g.noise(140, 3), .20)), g.m('MULTIPLY', shine, .17)); b = g.bump(g.noise(520, 3), .30, .0008, g.bump(g.noise(110, 5), .34, .0016, g.bump(g.m('MULTIPLY', g.noise(62, 3), hand), .55, .0045))); return g.done(c, r, b, 0., Subsurface_Weight=.10, Subsurface_Radius=(.010, .0036, .0018), Subsurface_Scale=1., Specular_IOR_Level=.42)
def cutout(name, path, color=None, rough=.6):
    g = G(name); t = img(path, g.nt); g.L.new(g.uv(), t.inputs[0]); g.done(color or t.outputs[0], rough); g.L.new(t.outputs['Alpha'], g.b.inputs['Alpha']); return g.mat
def haircap(name='haircap'):
    """What shows between the hairs: dark, and fading into the skin at the hairline instead of stopping at an edge."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (.034, .020, .013, 1); b.inputs['Roughness'].default_value = .95; b.inputs['Specular IOR Level'].default_value = .05; at = N.new('ShaderNodeAttribute'); at.attribute_name = 'edge'; rs = N.new('ShaderNodeAttribute'); rs.attribute_name = 'rest'; nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 420; nz.inputs['Detail'].default_value = 3; L.new(rs.outputs['Vector'], nz.inputs['Vector'])
    k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY_ADD'; L.new(nz.outputs[0], k.inputs[0]); k.inputs[1].default_value = .024; k.inputs[2].default_value = -.012; a = N.new('ShaderNodeMath'); a.operation = 'ADD'; L.new(at.outputs['Fac'], a.inputs[0]); L.new(k.outputs[0], a.inputs[1]); r = N.new('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; L.new(a.outputs[0], r.inputs[0]); r.inputs[1].default_value = .003; r.inputs[2].default_value = .030; L.new(r.outputs[0], b.inputs['Alpha']); MATS[name] = m; return m
def hair(name='hairm', grey=0., red=.34, roots=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; h = nt.nodes.new('ShaderNodeBsdfHairPrincipled'); h.parametrization = 'MELANIN'
    for k, v in (('Melanin', .62 - grey), ('Melanin Redness', red), ('Roughness', .36), ('Radial Roughness', .52), ('Coat', .0), ('Random Color', .50), ('Random Roughness', .4)):
        if k in h.inputs: h.inputs[k].default_value = v
    if roots:                                                            # darker where it grows, a little lighter where the weather has been at it; under a strip light the crown would burn out otherwise
        hi = nt.nodes.new('ShaderNodeHairInfo'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; nt.links.new(hi.outputs['Intercept'], mr.inputs[0]); [setattr(mr.inputs[i], 'default_value', q) for i, q in ((1, .0), (2, .75), (3, min(1, .62 - grey + roots)), (4, .62 - grey + roots * .34))]; nt.links.new(mr.outputs[0], h.inputs['Melanin']); h.inputs['Roughness'].default_value = .56; h.inputs['Radial Roughness'].default_value = .78; h.inputs['IOR'].default_value = 1.36
    nt.links.new(h.outputs[0], nt.nodes['Material Output'].inputs['Surface']); MATS[name] = m; return m

# ---------------------------------------------------------------- wallpaper
def paper(name, lamp, papered, H=2.42):
    """1900: roses on a drab ground, hung in 53 cm drops, slowly blackened. 1935: oatmeal paper with a border."""
    g = G(name); X, Y, Z = g.xyz(); U = g.m('ADD', X, Y); W = .53; strip = g.m('FLOOR', g.m('DIVIDE', U, W)); u = g.m('FRACT', g.m('DIVIDE', U, W)); wn = g.node('ShaderNodeTexWhiteNoise', 0, {1: strip}, noise_dimensions='1D'); wn2 = g.node('ShaderNodeTexWhiteNoise', 0, {1: g.m('ADD', strip, 37.3)}, noise_dimensions='1D')
    v = g.m('ADD', Z, g.m('MULTIPLY', g.m('SUBTRACT', wn, .5), .012)); co = g.node('ShaderNodeCombineXYZ', 0, {0: U, 1: v}); T = lambda f, sx, sy, c=True: g.tex(f'{PAT}/{f}', g.map(co, (1 / sx, 1 / sy, 1)), c, box=False)
    old, new, bord = T('wall_1900.jpg', W, W), T('wall_1935.jpg', W, W), T('wall_1935_border.jpg', 1.06, .132); P = g.geo(); n1 = g.noise(1.5, 7, P, .62, .4); n2 = g.noise(5.5, 7, P, .6, .3); n3 = g.noise(.9, 5, P, .55, 1.0)
    X0 = g.m('ABSOLUTE', g.m('SUBTRACT', X, 1.98)); up = g.m('MULTIPLY', g.ramp(Z, 1.35, 2.3), g.ramp(X0, 1.0, .15)); top = g.ramp(Z, 1.7, 2.42, 0, .75); corner = g.m('MAXIMUM', g.ramp(X, .4, 0, 0, .5), g.ramp(Y, 3.55, 4.0, 0, .22)); low = g.ramp(Z, 1.15, .85, 0, .35)
    where = g.m('ADD', g.m('MAXIMUM', g.m('MAXIMUM', up, top), g.m('MAXIMUM', corner, low)), g.m('MULTIPLY', g.m('SUBTRACT', n1, .46), 1.3), clamp=True); soot = g.m('MULTIPLY', g.m('MULTIPLY', where, g.ramp(n2, .1, .8, .6, 1.1)), g.year((1900, .34), (1916, .70), (1932, .96)), clamp=True)
    dx = g.ramp(X0, .190, .182); dz = g.ramp(g.m('ABSOLUTE', g.m('SUBTRACT', Z, 1.905)), .238, .228); patch = g.m('MULTIPLY', g.m('MULTIPLY', dx, dz), g.m('LESS_THAN', Y, 3.7)); soot = g.m('MULTIPLY', soot, g.m('SUBTRACT', 1, g.m('MULTIPLY', patch, .86)))
    faded = g.mix(g.m('MULTIPLY', g.year((1900, .10), (1932, .42)), g.m('SUBTRACT', 1., patch)), g.hsv(old, .95, 1.12), (.215, .165, .090)); faded = g.hsv(faded, 1., g.m('ADD', .93, g.m('MULTIPLY', wn2, .13)))
    tide = g.m('MULTIPLY', g.m('MULTIPLY', g.ramp(n3, .585, .60), g.ramp(n3, .66, .60, .25, 1.)), g.m('MULTIPLY', g.ramp(Z, 1.2, 2.2), g.year((1900, .30), (1932, .55)))); faded = g.mix(tide, faded, (.10, .066, .032)); rub = g.m('MULTIPLY', g.ramp(g.m('ABSOLUTE', g.m('SUBTRACT', Z, 1.12)), .16, .02), g.ramp(n2, .45, .7, 0, .35)); faded = g.mix(rub, faded, (.26, .205, .125))
    seam = g.m('MAXIMUM', g.ramp(u, .006, .0), g.ramp(u, .996, 1.0)); lift = g.m('MULTIPLY', seam, g.ramp(g.noise(2.4, 3, P), .45, .65)); dirty = g.mix(g.m('MULTIPLY', soot, .93), faded, (.0125, .010, .0075)); dirty = g.mix(g.m('MULTIPLY', lift, .8), dirty, (.02, .015, .010))
    fresh = g.hsv(new, .9, g.m('ADD', .93, g.m('MULTIPLY', n1, .10))); fresh = g.mix(g.m('MULTIPLY', seam, .22), fresh, (.35, .28, .18)); fresh = g.mix(g.m('GREATER_THAN', Z, H - .132), fresh, bord); cr = g.crevice(.10); isnew = g.year((papered - .01, 0), (papered, 1)); fresh = g.mix(g.m('MULTIPLY', cr, .35), fresh, (.10, .075, .05)); dirty = g.mix(g.m('MULTIPLY', cr, .75), dirty, (.012, .009, .007))
    fib = g.noise(260, 3, P); lump = g.noise(3.2, 4, P); bub = g.m('MULTIPLY', g.ramp(g.noise(7.5, 3, P), .60, .72), .8); return g.done(g.mix(isnew, dirty, fresh), g.m('ADD', .74, g.m('MULTIPLY', n2, .16)), g.bump(fib, .12, .0008, g.bump(g.m('ADD', lift, bub), .5, .003, g.bump(lump, .55, .014))), Specular_IOR_Level=.3)
