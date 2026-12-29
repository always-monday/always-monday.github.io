"""The same room after 1935. Everything here carries its years, like the rest of the room.
1940 tape on the panes / 1953 television / 1958 range out, gas cooker in / 1963 done up, twin tub / 1967 fitted sink, refrigerator
1978 automatic, radiator / 1988 fitted kitchen, microwave / 2001 oak table, dishwasher / 2013 knocked back to brick / 2026 / 2036 (imagined)"""
from kit import *
import room as R, surfaces as sf, decor
from room import AIR as room_air
from room import W, D, H, BX0, BX1, BY, DX0, DX1, DH, WY0, WY1, WZ0, WZ1, LAMP, BEAM_Z, casting, trough
WAR, TELE, GASC, DONE, FIT, AUTO, EIGHT, OAKT, BRK, HOBE, NOW, NEXT, END = 1940, 1953, 1958, 1963, 1967, 1978, 1988, 2001, 2013, 2024, 2026, 2036, 9999
OX0, OX1, OZ = 1.36, 2.60, 1.20                                                          # the opening where the range stood
RUN_Y, TOP = 2.10, .90                                                                   # fitted units under the window: where they start, how high
TV_AT = (2.995, 3.74); WASH_AT = (3.72, 5.02)

def at(x, y, z=0, rot=0): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rot), 4, 'Z')
def placed(M, years, fn, *a, tag=None, **k):
    """Build something about its own origin, front towards -y, then set it down in the room for its years."""
    n0 = set(bpy.data.objects); r = fn(*a, **k); bpy.context.view_layer.update()
    for o in set(bpy.data.objects) - n0:
        o.matrix_world = M @ o.matrix_world
        if years: o['y0'], o['y1'] = years
        if tag: o[tag] = 1
    return r
def rb(name, c, s, m, r=.01, seg=4, rot=(0, 0, 0)):
    """A box with properly rounded edges."""
    o = box(name, c, s, m, min(r, min(s) * .49), rot)
    if o.modifiers: o.modifiers[0].segments = seg
    return o
def pipe(name, pts, r, m, **k): return tube(name, pts, r, m, None, **k)

# ---------------------------------------------------------------- finishes
def emulsion(name, col, rough=.82, dirt=.35, tex='white_rough_plaster', tile=1.1, bumps=.28, sheen=0):
    """Paint rolled on plaster that was never flat."""
    if name in MATS: return MATS[name]
    g = sf.G(name); P = g.geo(); n = g.noise(1.6, 6, P, .6, .4); f = g.noise(300, 3, P); c = g.hsv(col, 1., g.m('ADD', .93, g.m('MULTIPLY', n, .14))); z = g.xyz()[2]; low = g.m('MULTIPLY', g.ramp(g.m('ADD', z, g.m('MULTIPLY', n, .3)), .45, .05), dirt * .5); c = g.mix(low, c, tuple(x * .45 for x in col)); c = g.mix(g.m('MULTIPLY', g.crevice(.09), dirt), c, tuple(x * .30 for x in col)); d, r, h = g.photo(tex, tile, P, spread=False)
    return g.done(c, rough, g.bump(h, bumps, .003, g.bump(f, .10, .0007, g.bump(g.noise(3.1, 4, P), .45, .010))), Specular_IOR_Level=.35)
def gloss(name, col, rough=.22, wear=.2):
    if name in MATS: return MATS[name]
    g = sf.G(name); P = g.geo(); n = g.noise(5, 6, P); st = g.noise(60, 3, g.map(P, (1, 1, .06))); chip = g.m('MULTIPLY', g.ramp(g.m('ADD', g.noise(24, 8, P, .66), g.m('MULTIPLY', g.edge(.51, .60), .16)), .735, .75), wear * 3, clamp=True); c = g.hsv(col, 1., g.m('ADD', .93, g.m('MULTIPLY', n, .14))); c = g.mix(chip, c, (.30, .22, .14)); c = g.mix(g.m('MULTIPLY', g.crevice(.04), .55), c, tuple(x * .25 for x in col)); return g.done(c, g.m('ADD', rough, g.m('MULTIPLY', g.smear('smear007', .7, P), .16)), g.bump(st, .08, .0012, g.bump(chip, -.3, .001)))
def printed(name, file, w, h, plane='wall', rough=.6, spec=.3, worn=0., bumps=.1, dirt=.4):
    """A printed sheet: paper or vinyl, repeating every w by h metres."""
    if name in MATS: return MATS[name]
    g = sf.G(name); P = g.geo(); X, Y, Z = g.xyz(); co = g.node('ShaderNodeCombineXYZ', 0, {0: g.m('ADD', X, Y) if plane == 'wall' else X, 1: Z if plane == 'wall' else Y}); t = g.tex(f'{PAT}/{file}', g.map(co, (1 / w, 1 / h, 1)), box=False); n = g.noise(1.4, 6, P); c = g.hsv(t, .95, g.m('ADD', .90, g.m('MULTIPLY', n, .20))); r = g.m('ADD', rough, g.m('MULTIPLY', g.smear('surfaceimperfections001', .9, P), .22), clamp=True)
    if worn:
        near = lambda x, y, a, b: g.ramp(g.node('ShaderNodeVectorMath', 'Value', {0: g.node('ShaderNodeCombineXYZ', 0, {0: X, 1: Y}), 1: (x, y, 0)}, operation='DISTANCE'), b, a); wk = g.m('MULTIPLY', g.m('MAXIMUM', near(1.9, 3.0, .1, .9), g.m('MAXIMUM', near(.95, 2.75, .1, .8), near(3.6, 3.5, .1, .9))), g.ramp(g.noise(6, 7, P, .62), .30, .65)); c = g.mix(g.m('MULTIPLY', wk, worn), c, (.20, .15, .105)); r = g.m('ADD', r, g.m('MULTIPLY', wk, .2), clamp=True)
    c = g.mix(g.m('MULTIPLY', g.crevice(.07), dirt), c, (.05, .035, .022)); return g.done(c, r, g.bump(g.noise(3.2, 4, P), .30, .010, g.bump(g.noise(220, 3, P), bumps, .0006)), Specular_IOR_Level=spec)
def tiles(name, col, sx, sz, joint=(.42, .39, .34), jw=.0022, rough=.10, vary=.10, off=0., other=None, share=0.):
    """Glazed wall tiles set by hand: each a hair out of true, so each throws the light its own way."""
    if name in MATS: return MATS[name]
    g = sf.G(name); P = g.geo(); X, Y, Z = g.xyz(); row = g.m('FLOOR', g.m('DIVIDE', Z, sz)); u = g.m('DIVIDE', g.m('ADD', g.m('ADD', X, Y), g.m('MULTIPLY', row, off * sx)), sx); v = g.m('DIVIDE', Z, sz); cell = g.node('ShaderNodeCombineXYZ', 0, {0: g.m('FLOOR', u), 1: row}); wn = g.node('ShaderNodeTexWhiteNoise', 1, {0: cell}, noise_dimensions='3D'); wr, wg, wb = g.rgb(wn)
    fu, fv = g.m('ABSOLUTE', g.m('SUBTRACT', g.m('FRACT', u), .5)), g.m('ABSOLUTE', g.m('SUBTRACT', g.m('FRACT', v), .5)); j = g.m('MAXIMUM', g.ramp(fu, .5 - jw / sx * 1.6, .5 - jw / sx * .6), g.ramp(fv, .5 - jw / sz * 1.6, .5 - jw / sz * .6)); c = g.hsv(col, 1., g.m('ADD', 1 - vary, g.m('MULTIPLY', wr, 2 * vary)))
    if other: c = g.mix(g.m('LESS_THAN', wb, share), c, other)
    c = g.mix(j, c, joint); c = g.mix(g.m('MULTIPLY', g.crevice(.06), .4), c, tuple(x * .3 for x in joint)); tilt = g.m('ADD', g.m('MULTIPLY', g.m('SUBTRACT', wr, .5), fu), g.m('MULTIPLY', g.m('SUBTRACT', wg, .5), fv)); return g.done(c, g.m('ADD', rough, g.m('MULTIPLY', j, .7), clamp=True), g.bump(g.m('SUBTRACT', 1, j), .5, .0016, g.bump(tilt, .5, .004, g.bump(g.noise(26, 3, P), .10, .0015))), Coat_Weight=.4)
def planks(name, tex, tile, tint, sat=.8, val=1., rough=.0, along='y'):
    """Floor boards running away from us."""
    if name in MATS: return MATS[name]
    g = sf.G(name); P = g.geo(); X, Y, Z = g.xyz(); w = .165; row = g.m('FLOOR', g.m('DIVIDE', X, w)); wn = g.node('ShaderNodeTexWhiteNoise', 0, {1: row}, noise_dimensions='1D'); L = 1.9; v = g.m('DIVIDE', g.m('ADD', Y, g.m('MULTIPLY', wn, L)), L); cell = g.node('ShaderNodeCombineXYZ', 0, {0: row, 1: g.m('FLOOR', v)}); w2 = g.node('ShaderNodeTexWhiteNoise', 0, {0: cell}, noise_dimensions='3D'); co = g.node('ShaderNodeCombineXYZ', 0, {0: g.m('ADD', Y, g.m('MULTIPLY', w2, 9.)), 1: g.m('ADD', X, g.m('MULTIPLY', w2, 5.)), 2: 0.}); d, r, h = g.photo(tex, tile, co, spread=False); c = g.mix(1., g.hsv(d, sat, g.m('MULTIPLY', val, g.m('ADD', .84, g.m('MULTIPLY', w2, .32)))), tint, 'MULTIPLY')
    j = g.m('MAXIMUM', g.ramp(g.m('ABSOLUTE', g.m('SUBTRACT', g.m('FRACT', g.m('DIVIDE', X, w)), .5)), .487, .496), g.ramp(g.m('ABSOLUTE', g.m('SUBTRACT', g.m('FRACT', v), .5)), .4988, .4996)); c = g.mix(g.m('MULTIPLY', j, .85), c, (.02, .013, .008)); c = g.mix(g.m('MULTIPLY', g.crevice(.07), .5), c, (.03, .02, .013)); return g.done(c, g.m('ADD', g.m('ADD', .34 + rough, g.m('MULTIPLY', r, .2)), g.m('MULTIPLY', g.smear('surfaceimperfections001', 1.1, P), .18), clamp=True), g.bump(h, .22, .002, g.bump(j, -.5, .003)), Specular_IOR_Level=.4)
def brickface(name='barebrick'):
    if name in MATS: return MATS[name]
    g = sf.G(name); d, r, h = g.photo('red_brick_03', 1.02, g.geo(), spread=False); n = g.noise(2.1, 6, g.geo()); c = g.hsv(d, .80, g.m('ADD', .80, g.m('MULTIPLY', n, .55))); lime = g.ramp(g.noise(5.5, 7, g.geo(), .65, .6), .56, .70, 0, .42); c = g.mix(lime, c, (.60, .55, .48)); c = g.mix(g.m('MULTIPLY', g.crevice(.05), .6), c, (.05, .035, .026)); return g.done(c, .86, g.bump(h, .9, .008))
def fleck(name, col, spot, rough=.28, dens=.70):
    """Laminate with a printed fleck."""
    if name in MATS: return MATS[name]
    g = sf.G(name); P = g.geo(); f = g.ramp(g.noise(190, 4, P, .7), dens - .06, dens + .02); c = g.mix(f, col, spot); c = g.mix(g.m('MULTIPLY', g.crevice(.05), .4), c, tuple(x * .3 for x in col)); return g.done(c, g.m('ADD', rough, g.m('MULTIPLY', g.smear('smear007', .6, P), .22)), g.bump(g.noise(3, 2, P), .05, .003))
def picmat(name, file, rough=.4, lit=0.):
    """A picture, by its own texture coordinates; lit: how strongly it shines in the screen group."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; t = img(f'{PAT}/{file}', nt); b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough
    if not lit: nt.links.new(t.outputs[0], b.inputs['Base Color']); return m
    b.inputs['Base Color'].default_value = (.02, .022, .022, 1); nt.links.new(t.outputs[0], b.inputs['Emission Color']); s = b.inputs['Emission Strength']; s.default_value = lit; GROUP['gas'].append(lambda k, s=s, v=lit: setattr(s, 'default_value', v * k)); m['lg'] = 'gas'; return m
def card(name, c, w, h, m, rot=(0, 0, 0)):
    """A flat picture facing -y."""
    me = bpy.data.meshes.new(name); me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)]); u = me.uv_layers.new(); [setattr(u.data[i], 'uv', q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; return obj(name, me, m, c, rot)

def brushed(name='brushed', base=(.60, .60, .59)):
    """Clean brushed steel: a fine grain, a few finger marks, nothing worse."""
    g = sf.G(name); P = g.geo(); f = g.noise(900, 2, g.map(P, (1, 1, .012)), .6); f2 = g.noise(170, 2, g.map(P, (1, 1, .010)), .5); n = g.noise(1.1, 2, P); k = g.smear('fingerprints003', .30, P); st = g.m('ADD', g.m('MULTIPLY', f, .6), g.m('MULTIPLY', f2, .4)); c = g.hsv(base, 1., g.m('ADD', .97, g.m('MULTIPLY', st, .10))); return g.done(c, g.m('ADD', g.m('ADD', .26, g.m('MULTIPLY', st, .08)), g.m('MULTIPLY', k, .035)), g.bump(f, .05, .0004, g.bump(n, .03, .004)), 1.)
def stuff():
    """Plain materials of the later years."""
    g = globals(); g['WENAMEL'] = mat('wenamel', (.72, .715, .68), .16, vary=.04, bscale=14, **{'Coat Weight': .5}); g['CHROME'] = mat('chrome', (.62, .63, .65), .12, 1); g['BLK'] = mat('blkplastic', (.018, .018, .019), .38, bump=.1, bscale=300); g['BLKGLASS'] = mat('blkglass', (.008, .008, .009), .06, **{'Coat Weight': .6}); g['STAIN'] = brushed(); g['WPLAS'] = mat('wplastic', (.70, .69, .65), .34, vary=.04, bscale=20); g['CASTP'] = mat('castp', (.022, .022, .024), .55, bump=.3, bscale=220); g['RUBBER'] = mat('rubberg', (.16, .165, .17), .7, bump=.3, bscale=200)
    g['CLEAR'] = mat('clearg', (1, 1, 1), .02, **{'Transmission Weight': 1.0, 'IOR': 1.45}); g['WALNUT'] = tmat('walnut', 'dark_wood', .5, (.62, .42, .30), rough=-.25, coat=.5); g['OAKN'] = sf.wood('oaknew', 'oak_veneer_01', .62, (1.0, .80, .56), sat=.85, val=.80, scrub=.05, grease=.12, rot=(0, 0, math.pi / 2))
    g['BRASSN'] = mat('brassnew', (.60, .43, .20), .26, 1); g['GREYP'] = mat('greyp', (.34, .345, .35), .42); g['LEDW'] = emit('ledwhite', (1, .86, .66), 9, 'bulb'); g['LEDS'] = emit('ledsmall', (.45, .85, 1), 2.4, 'gas')

# ---------------------------------------------------------------- what goes, and when
def retire():
    """Give the old things the year they left the house."""
    bpy.context.view_layer.update()
    keep = ('flag', 'lino', 'bed', 'joist', 'beam', 'ceil', 'skyline', 'skynight', 'fill', 'win', 'lwall', 'glass', 'st', 'rl', 'mu', 'mh', 'rv', 'rvt', 'sill', 'pot', 'stem', 'leaf', 'petals', 'flamecard_clock', 'sw', 'swb', 'swt', 'copperbrick', 'mcoin', 'mdial', 'meter', 'mshelf', 'standing_picture_frame_')
    def end(o, y): o['y0'] = o.get('y0', 0); o['y1'] = min(o.get('y1', 9999), y)
    for o in list(bpy.data.objects):
        if o.type in ('CAMERA', 'EMPTY') or 'floor' in o and not o.name.startswith('lino'): continue
        n = o.name.split('.')[0].rstrip('0123456789'); q = [o.matrix_world @ Vector(c) for c in o.bound_box] if o.type != 'LIGHT' else [o.matrix_world.translation]; lo = Vector([min(p[i] for p in q) for i in range(3)]); hi = Vector([max(p[i] for p in q) for i in range(3)]); c = (lo + hi) / 2
        if n in ('lino', 'ceil', 'beam', 'joist') or n.startswith(('p_', 'd_', 'dr_', 'sk_')) and n != 'p_back' or n in ('hearth', 'arch', 'archt', 'step', 'sc', 'crod', 'drape', 'batten', 'crose', 'drop', 'holder', 'bulb', 'filament', 'emeter', 'hook') and c.y < 4.7 or n in ('sc',): end(o, DONE); continue
        if n in keep and not (n == 'pot' and c.y > 3.4) or n == 'fill': continue
        if n in ('fireglow', 'firetop', 'flamecard') or 1.15 < c.x < 2.82 and lo.y > 3.18 and c.z < 1.27 and hi.y < 4.01: end(o, DONE if n in ('pil', 'pilb', 'pilc', 'frieze') else GASC); continue
        if n in ('scuttle', 'sch', 'ck', 'gbucket', 'ghandle', 'rug', 'rugback', 'pokerk', 'poker', 'shovel', 'shknob', 'shblade', 'cstick', 'cnd', 'spill', 'spl', 'matches', 'tinb', 'tinl') or n.startswith('wooden_broom'): end(o, TELE if n.startswith('wooden_broom') or n in ('scuttle', 'sch', 'ck', 'pokerk', 'poker') else GASC); continue
        if c.y > 4.2: end(o, DONE); continue                                              # the scullery: copper, bath, whitewash
        if c.x > 3.2 and 2.4 < c.y < 3.5 and c.z < 1.5 and 'chair' not in o: end(o, DONE); continue      # the mangle
        if c.x > 4.0 and c.y > 3.7 and c.z > .6: end(o, DONE); continue                    # coats
        if n in ('ar', 'aend', 'rope'): end(o, FIT); continue
        if n in ('shelf', 'shelfm', 'mirror', 'mchain') or n.startswith('mantel_clock') or (c.x < .1 or c.x > 4.4) and c.y < 3.3 or n in ('onion', 'ostr', 'minute', 'numeral', 'dial', 'sdial') and c.y > 3.3: end(o, DONE); continue
        if c.x < 1.3 and c.y > 2.1 and n not in ('leg', 'apr', 'tt'): end(o, FIT); continue            # dresser, sink, stool
        if n in ('leg', 'apr', 'tt') or 'chair' in o: end(o, FIT); continue
    for o in bpy.data.objects:
        if o.name.startswith('pic') and o.get('y1', 9999) > 1963 or o.name.split('.')[0].startswith(('fr', 'mt', 'nail', 'wire')) and o.get('y1', 9999) > 1963: end(o, DONE)

def recolour(names, years, m):
    """The same timber or plaster under a new coat."""
    for o in list(bpy.data.objects):
        if o.name.split('.')[0].rstrip('0123456789') in names and 'later' not in o:
            q = o.copy(); q.data = o.data.copy(); q.data.materials.clear(); q.data.materials.append(m); q['y0'], q['y1'] = years; q['later'] = 1; bpy.context.scene.collection.objects.link(q)

# ---------------------------------------------------------------- walls, floor, ceiling
def flat(name, V, m, years, res=.09, wave=.0045):
    A, B, C, E = (Vector(v) for v in V); nu, nv = max(2, int((B - A).length / res)), max(2, int((E - A).length / res)); nr = (B - A).cross(E - A).normalized(); P = []
    for j in range(nv + 1):
        for i in range(nu + 1): u, v = i / nu, j / nv; p = A.lerp(B, u).lerp(E.lerp(C, u), v); e = min(1, min(u, 1 - u) * nu / 2.5, min(v, 1 - v) * nv / 2.5); P.append(p + nr * (wave * e * (noise.noise(p * 1.25) * 1.3 + .35 * noise.noise(p * 4.1))))
    me = bpy.data.meshes.new(name); me.from_pydata(P, [], [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]); return obj(name, me, m, years=years, smooth=True)
def ry(n, x0, x1, z0, z1, y, m, Y): return flat(n, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], m, Y)
def rx(n, y0, y1, z0, z1, x, m, Y): return flat(n, [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], m, Y)
def walls(Y, wall, breast, tile, skirt, sk=.10, border=None):
    y0 = -1.6
    for n, a, b in (('alc', 0, BX0), ('rgt', BX1, DX0), ('far', DX1, W)): ry('w_' + n, a, b, 0, H, D, wall, Y); box('w_sk', ((a + b) / 2, D - .010, sk / 2), (b - a, .018, sk), skirt, .005, years=Y)
    ry('w_over', DX0, DX1, DH, H, D, wall, Y); ry('w_br', BX0, BX1, OZ, H, BY, breast, Y); ry('w_bl', BX0, OX0, 0, OZ, BY, breast, Y); ry('w_brr', OX1, BX1, 0, OZ, BY, breast, Y); rx('w_l', BY, D, 0, H, BX0, breast, Y); rx('w_r', BY, D, 0, H, BX1, breast, Y)
    rx('w_la', y0, WY0, 0, H, 0, wall, Y); rx('w_lb', WY1, D, 0, H, 0, wall, Y); rx('w_lu', WY0, WY1, WZ1, H, 0, wall, Y); rx('w_ld', WY0, WY1, 0, WZ0, 0, wall, Y); rx('w_rw', y0, D, 0, H, W, wall, Y); box('w_skl', (.010, (y0 + D) / 2, sk / 2), (.018, D - y0, sk), skirt, .005, years=Y); box('w_skr', (W - .010, (y0 + D) / 2, sk / 2), (.018, D - y0, sk), skirt, .005, years=Y)
    hearth(Y, tile)
    for x in (DX0 - .040, DX1 + .040): box('w_ar', (x, D - .012, DH / 2), (.08, .026, DH), skirt, .006, years=Y)
    box('w_art', ((DX0 + DX1) / 2, D - .014, DH + .040), (DX1 - DX0 + .16, .030, .08), skirt, .006, years=Y); box('w_jl', (DX0 - .006, D + .07, DH / 2), (.012, .15, DH), skirt, 0, years=Y); box('w_jr', (DX1 + .006, D + .07, DH / 2), (.012, .15, DH), skirt, 0, years=Y); box('w_jt', ((DX0 + DX1) / 2, D + .07, DH + .006), (DX1 - DX0, .15, .012), skirt, 0, years=Y); box('w_thr', ((DX0 + DX1) / 2, D + .07, .010), (DX1 - DX0, .16, .012), STAIN if Y[0] < 2013 else OAKN, .003, years=Y)
def hearth(Y, tile):
    """The inside of the opening, tiled."""
    for n, V in (('back', [(OX0, D - .01, 0), (OX1, D - .01, 0), (OX1, D - .01, OZ), (OX0, D - .01, OZ)]), ('sl', [(OX0, BY, 0), (OX0, D, 0), (OX0, D, OZ), (OX0, BY, OZ)]), ('sr', [(OX1, D, 0), (OX1, BY, 0), (OX1, BY, OZ), (OX1, D, OZ)]), ('top', [(OX0, D, OZ), (OX1, D, OZ), (OX1, BY, OZ), (OX0, BY, OZ)])): flat('w_h' + n, V, tile, Y, wave=0)
def painted_brick(name, col):
    g = sf.G(name); d, r, h = g.photo('factory_brick', 1.6, g.geo(), spread=False); n = g.noise(2.2, 6, g.geo()); c = g.mix(.28, col, g.hsv(d, .10, 1.9)); c = g.hsv(c, 1., g.m('ADD', .88, g.m('MULTIPLY', n, .24))); c = g.mix(g.m('MULTIPLY', g.crevice(.06), .55), c, tuple(x * .3 for x in col)); return g.done(c, .62, g.bump(h, .9, .008), Specular_IOR_Level=.35)
def carton(x, y, z, w, d, h, art, col, side=None, rot=0., dent=1.):
    """A packet from an invented grocer (make_packs.py): printed card, a little bulged, its top not quite shut."""
    m = mat('pk' + art, col, .55, vary=.08, bscale=30); pm = MATS.get('pa' + art) or picmat('pa' + art, art + '.jpg', .46); MATS['pa' + art] = pm; sm = (MATS.get('pa' + side) or picmat('pa' + side, side + '.jpg', .46)) if side else None
    if side: MATS['pa' + side] = sm
    def face(w_, h_, mm, off, turn):
        n = 12; V = [((i / n - .5) * w_, -off - dent * .0035 * math.sin(math.pi * i / n) * math.sin(math.pi * j / n) * (1 + .6 * noise.noise(Vector((i * .4, j * .4, w_ * 40)))), (j / n - .5) * h_) for j in range(n + 1) for i in range(n + 1)]; me = bpy.data.meshes.new('pkf'); me.from_pydata(V, [], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]); u = me.uv_layers.new()
        for q in me.polygons:
            for l in q.loop_indices: v = me.loops[l].vertex_index; u.data[l].uv = (v % (n + 1) / n, v // (n + 1) / n)
        o = obj('pkf', me, mm, smooth=True); o.rotation_euler = (0, 0, turn); return o
    def go():
        rb('pk', (0, 0, h / 2), (w, d, h), m, .0025, 2); f = face(w * .996, h * .996, pm, d / 2 + .0006, 0); f.location = (0, 0, h / 2)
        for s in (-1, 1):
            if sm: f = face(d * .98, h * .996, sm, w / 2 + .0006, s * math.pi / 2); f.location = (0, 0, h / 2)
        box('pkt', (w * .10, -d * .14, h + .002), (w * .78, d * .60, .0012), m, 0, (math.radians(7), 0, math.radians(1.5)))
    placed(at(x, y, z, math.degrees(rot)), None, go)
def bottle(x, y, z, m, h=.20, r=.030): lathe('bt', [(0, 0), (r, 0), (r, h * .62), (r * .45, h * .80), (r * .34, h * .84), (r * .34, h), (0, h)], m, (x, y, z), seg=24)
def pantry():
    """What stands and hangs at the back of the old scullery, decade by decade. Its far wall is at y = 5.62."""
    y = 5.50; sh = gloss('ushelf', (.62, .60, .53), .3, .05); br = (.05, .20, .42); rd = (.52, .05, .035); yw = (.66, .46, .06); gn = (.06, .28, .12); wh = (.62, .61, .56); f = lambda Y, fn: placed(Matrix(), Y, fn)
    f((DONE, BRK), lambda: (box('us', (3.90, y, 1.33), (1.60, .20, .024), sh, .003), [box('usb', (x, 5.56, 1.27), (.022, .12, .11), sh, .002) for x in (3.30, 3.90, 4.50)]))
    f((DONE, AUTO), lambda: (carton(3.44, y, 1.342, .15, .06, .22, 'pack_soap', (.016, .065, .22), rot=.10), carton(3.615, y + .02, 1.342, .13, .055, .19, 'pack_starch', (.42, .03, .018), rot=-.16), bottle(3.74, y, 1.342, mat('wgreen', (.10, .42, .10), .25), .21), lathe('jarb', [(0, 0), (.05, 0), (.055, .12), (.05, .13), (0, .13)], R.WHITEWARE, (3.88, y, 1.342), seg=30), carton(4.08, y, 1.342, .17, .07, .125, 'pack_tea', (.010, .085, .032), rot=-.12)))
    f((DONE, AUTO), lambda: (rb('gey', (3.48, 5.50, 1.86), (.30, .20, .56), WENAMEL, .05, 6), box('geyw', (3.48, 5.398, 1.70), (.11, .006, .05), BLKGLASS, .002), pipe('geyp', [(3.48, 5.50, 1.58), (3.48, 5.50, 1.50), (3.34, 5.56, 1.48), (3.34, 5.58, .20)], .011, R.BRASS), pipe('geyq', [(3.40, 5.52, 1.58), (3.40, 5.55, 1.52), (3.29, 5.58, 1.50), (3.29, 5.58, .20)], .011, R.BRASS)))     # a gas geyser: hot water at last
    f((AUTO, BRK), lambda: (rb('boil', (3.50, 5.47, 1.80), (.40, .28, .70), WENAMEL, .012), box('boilp', (3.50, 5.327, 1.55), (.36, .006, .12), GREYP, .002), lathe('boilk', [(0, .018), (.018, .016), (.020, 0)], WPLAS, (3.42, 5.324, 1.55), rot=(math.radians(90), 0, 0), seg=20), [pipe('boilq', [(3.38 + k * .06, 5.50, 1.45), (3.38 + k * .06, 5.56, 1.36), (3.30 + k * .022, 5.59, 1.30), (3.30 + k * .022, 5.59, .1)], .0085, CHROME) for k in range(4)]))      # the boiler that feeds the radiator
    f((AUTO, BRK), lambda: (carton(3.86, y, 1.342, .16, .08, .25, 'pack_auto', (.62, .11, .015), rot=.08), bottle(4.02, y, 1.342, mat('bblue', (.08, .22, .55), .25), .24, .036), carton(4.18, y, 1.342, .14, .06, .18, 'pack_soft', (.018, .09, .30), rot=-.14)))
    ok = OAKN; bas = R.WICKER if hasattr(R, 'WICKER') else mat('seagrass', (.34, .235, .12), .95, bump=1.4, bscale=130, vary=.3)
    f((BRK, END), lambda: ([rb('us', (3.86, y, z), (1.36, .22, .030), ok, .003) for z in (1.32, 1.70)], [rb('uba', (3.45 + k * .34, y, 1.335 + .085), (.28, .19, .17), bas, .02, 4) for k in range(2)], [bottle(4.04 + .085 * k, y, 1.335, mat('amb', (.16, .055, .012), .12, **{'Transmission Weight': .5}), .19, .031) for k in range(3)], [rb('fold', (3.50 + .30 * k, y, 1.715 + .024 + j * .040), (.24, .18, .038), sf.garment('ut' + str((k + j) % 3), ((.55, .53, .48), (.23, .30, .33), (.45, .30, .22))[(k + j) % 3], .06, thru=0), .012, 3) for k in range(3) for j in range(3 + k % 2)]))
def utility(Y, wall, fl, lampy=True):
    """The scullery brought up to date: nearer back wall, painted brick, a light of its own."""
    x0, x1, y0, y1 = 2.7, 5.1, D + .14, 5.62
    for n, V in (('b', [(x0, y1, 0), (x1, y1, 0), (x1, y1, 2.3), (x0, y1, 2.3)]), ('l', [(x0, y0, 0), (x0, y1, 0), (x0, y1, 2.3), (x0, y0, 2.3)]), ('r', [(x1, y1, 0), (x1, y0, 0), (x1, y0, 2.3), (x1, y1, 2.3)]), ('c', [(x0, y0, 2.3), (x1, y0, 2.3), (x1, y1, 2.3), (x0, y1, 2.3)]), ('fl', [(x0, y0, 0), (DX0, y0, 0), (DX0, y0, 2.3), (x0, y0, 2.3)]), ('fr', [(DX1, y0, 0), (x1, y0, 0), (x1, y0, 2.3), (DX1, y0, 2.3)])): flat('u_' + n, V, wall, Y, wave=0)
    o = box('u_floor', ((x0 + x1) / 2, 4.86, .006), (x1 - x0, 1.62, .008), fl, 0, years=Y); o['floor'] = 1
    light('u_day', 'AREA', (5.02, 4.9, 1.6), 5.5, (.80, .90, 1), 'day', .8, rot=(0, math.radians(90), 0), size_y=.8, years=Y)
    light('u_lamp', 'AREA', (3.9, 4.75, 2.26), 8, (.88, 1, .88) if Y[0] < 1980 else (1, .87, .70), 'bulb', .5, years=Y)

# ---------------------------------------------------------------- units and appliances, each about its own origin
def front(x, z, w, h, style, handle='top', t=.019):
    """A door or drawer front, its face at y = -t."""
    if style == 'flat67': rb('u_door', (x, -t / 2, z), (w - .004, t, h - .004), LAM67, .003, 2); box('u_grip', (x, -t - .009, z + h / 2 - .030), (min(w * .5, .20), .016, .012), CHROME, .003)
    elif style == 'oak88': rb('u_door', (x, -t / 2, z), (w - .004, t, h - .004), LAM88, .002, 2); rb('u_rail', (x, -t - .004, z + h / 2 - .022), (w - .004, .026, .040), OAK88, .008, 3)
    else:
        f = .062 if h > .30 else .0; rb('u_door', (x, -t / 2 + .004, z), (w - .004, t - .008, h - .004), SHAKER, .0015, 2)
        if f:
            for q, s in (((x - w / 2 + f / 2 + .002, -t + .004, z), (f, .008, h - .004)), ((x + w / 2 - f / 2 - .002, -t + .004, z), (f, .008, h - .004)), ((x, -t + .004, z + h / 2 - f / 2 - .002), (w - 2 * f - .002, .008, f)), ((x, -t + .004, z - h / 2 + f / 2 + .002), (w - 2 * f - .002, .008, f))): box('u_fr', q, s, SHAKER, .0015)
        else: rb('u_fr', (x, -t + .004, z), (w - .004, .008, h - .004), SHAKER, .002, 2)
        lathe('u_knob', [(0, .030), (.011, .028), (.014, .022), (.010, .014), (.006, .010), (.007, 0)], BRASSN, (x + (w / 2 - .035 if handle == 'r' else -w / 2 + .035 if handle == 'l' else 0), -t, z + (h / 2 - .06 if h > .3 else 0)), rot=(math.radians(90), 0, 0), seg=18)
def run(L, fronts, style, top, d=.54, th=.032, sinkx=None, back=True):
    """A run of base units along x. fronts = [(width, 'door'|'drawers'|'gap'), ...]; sinkx = (x0, x1) of a hole for the bowl."""
    body = LAM88 if style == 'oak88' else LAM67 if style == 'flat67' else SHAKER; box('u_body', (L / 2, d / 2, .47), (L, d, .76), body, .001); box('u_kick', (L / 2, d / 2 + .025, .05), (L, d - .05, .10), BLK if style != 'shaker' else SHAKER, 0); x = 0
    for k, (w, kind) in enumerate(fronts):
        c = x + w / 2
        if kind == 'door': front(c, .47, w, .74, style, 'r' if k % 2 == 0 else 'l')
        elif kind == 'dd': front(c, .77, w, .14, style); front(c, .395, w, .59, style, 'l')
        elif kind == 'drawers': [front(c, z, w, h, style) for z, h in ((.77, .14), (.575, .24), (.275, .35))]
        x += w
    z = TOP - th / 2
    if sinkx: a, b = sinkx; P = [((a / 2, d / 2 - .012), (a, d + .024)), (((b + L) / 2, d / 2 - .012), (L - b, d + .024)), (((a + b) / 2, .035 - .012), (b - a, .070 + .0)), (((a + b) / 2, d - .035), (b - a, .070))]
    else: P = [((L / 2, d / 2 - .012), (L, d + .024))]
    for (cx, cy), (sx, sy) in P: rb('u_top', (cx, cy, z), (sx, sy, th), top, .004 if style != 'oak88' else .010, 3)
def bowl(x0, x1, d=.54, m=None, depth=.17):
    trough('u_bowl', ((x0 + x1) / 2, d / 2, TOP - .085 + .001), (x1 - x0 + .01, d - .13, .17), .012, depth - .015, m or STAIN, .012, None); lathe('u_waste', [(0, .002), (.018, .002), (.030, .004), (.034, 0)], CHROME, ((x0 + x1) / 2, d / 2, TOP - depth + .017), seg=24)
def pillar(x, y, z, dot):
    """One chrome pillar tap."""
    lathe('u_tap', [(.018, 0), (.020, .006), (.013, .012), (.013, .055), (.017, .060), (.017, .072), (.009, .076), (.009, .084), (.021, .087), (.021, .104), (.016, .110), (0, .110)], CHROME, (x, y, z), seg=24); pipe('u_spout', [(x, y - .008, z + .045), (x, y - .045, z + .056), (x, y - .085, z + .050), (x, y - .095, z + .030)], .0088, CHROME); lathe('u_dot', [(0, .0012), (.008, .001), (.009, 0)], mat('dot' + dot, (.55, .03, .02) if dot == 'h' else (.03, .10, .42), .3), (x, y, z + .110), seg=16)
def mixer(x, y, z, kind=0):
    if kind == 0: rb('u_mix', (x, y, z + .035), (.17, .045, .035), CHROME, .014); pipe('u_spout', [(x, y, z + .05), (x, y - .01, z + .15), (x, y - .08, z + .185), (x, y - .15, z + .15), (x, y - .155, z + .125)], .0095, CHROME); [lathe('u_tap', [(.012, 0), (.012, .02), (.022, .022), (.022, .042), (0, .045)], CHROME, (x + s * .070, y, z + .05), seg=20) for s in (-1, 1)]
    else: lathe('u_mix', [(.026, 0), (.026, .005), (.017, .008), (.017, .10), (.015, .102)], BRASSN, (x, y, z), seg=28); pipe('u_spout', [(x, y, z + .09), (x, y, z + .25), (x, y - .03, z + .335), (x, y - .095, z + .36), (x, y - .16, z + .335), (x, y - .185, z + .26), (x, y - .185, z + .225)], .0115, BRASSN); pipe('u_lever', [(x + .016, y, z + .07), (x + .05, y, z + .075), (x + .085, y, z + .095)], .005, BRASSN)
def ring(c, r, w, m, h=.004): lathe('u_ring', [(r - w, 0), (r - w, h), (r, h), (r, 0)], m, c, seg=40, cap=False)
def cooker(kind=0, w=.56, d=.58):
    """0: white gas cooker of the late 1950s; 1: slot-in with a glass lid; 2: wide induction range; 3: the wide gas range in steel that stood there before it."""
    y = -d / 2; m = WENAMEL if kind < 2 else SHAKER2
    if kind == 3:
        m = STAIN; rb('c_body', (0, 0, .485), (w, d, .81), BLK, .008); box('c_kick', (0, .02, .045), (w - .03, d - .06, .09), BLK, 0); rb('c_hob', (0, 0, .896), (w, d, .014), m, .005); box('c_well', (0, .012, .9035), (w - .06, d - .09, .002), m, .001); rb('c_pan', (0, y - .014, .805), (w - .006, .034, .118), m, .010)
        for x in (-.36, -.27, -.18, -.09, .16, .25, .34): lathe('c_tap', [(0, .034), (.016, .034), (.019, .030), (.021, .006), (.027, .004), (.027, 0)], BLK, (x, y - .030, .805), rot=(math.radians(90), 0, 0), seg=26); box('c_mark', (x, y - .0645, .817), (.003, .002, .014), WENAMEL, 0)
        rb('c_disp', (.035, y - .032, .805), (.085, .004, .046), BLKGLASS, .002)
        for x, dw, gw in ((-.292, .300, .170), (.155, .574, .430)):
            rb('c_door', (x, y - .012, .470), (dw, .030, .520), m, .008); rb('c_glass', (x, y - .0275, .440), (gw, .004, .270), BLKGLASS, .003); pipe('c_bar', [(x - dw * .42, y - .024, .690), (x - dw * .42, y - .060, .692), (x + dw * .42, y - .060, .692), (x + dw * .42, y - .024, .690)], .010, CHROME, smooth=False)
        rb('c_draw', (0, y - .010, .150), (w - .014, .024, .095), m, .006)
        for x, yy, r in ((-.30, -.13, 1.), (-.30, .13, .8), (.0, .0, 1.4), (.30, -.13, .8), (.30, .13, 1.)): lathe('c_bn', [(0, .018), (.026 * r, .018), (.031 * r, .013), (.035 * r, .012), (.037 * r, .003), (.050 * r, 0)], CASTP, (x, yy, .9045), seg=32)
        for x in (-.30, .0, .30):                                                            # three cast grates side by side
            a, b, c, e = x - .138, x + .138, -d / 2 + .055, d / 2 - .035; zt = .933
            for p, q in (((a, c), (b, c)), ((b, c), (b, e)), ((b, e), (a, e)), ((a, e), (a, c)), ((a, .0), (b, .0))) + ((((x, c), (x, -.045)), ((x, .045), (x, e))) if x else (((x, c), (x, -.055)), ((x, .055), (x, e)))): box('c_sup', ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, zt), (abs(p[0] - q[0]) + .013, abs(p[1] - q[1]) + .013, .014), CASTP, .004)
            for p in ((a, c), (b, c), (a, e), (b, e)): box('c_supf', (*p, .916), (.015, .015, .032), CASTP, .002)
        return
    rb('c_body', (0, 0, .485), (w, d, .81), m, .012); box('c_kick', (0, .02, .045), (w - .03, d - .06, .09), BLK, 0)
    if kind < 2:
        rb('c_door', (0, y - .012, .43), (w - .045, .030, .50), m, .012); pipe('c_bar', [(-w * .36, y - .028, .645), (-w * .36, y - .058, .652), (w * .36, y - .058, .652), (w * .36, y - .028, .645)], .008, CHROME, smooth=False); rb('c_draw', (0, y - .010, .125), (w - .045, .022, .085), m, .008); rb('c_pan', (0, y - .010, .795), (w, .036, .115), m if kind == 0 else BLKGLASS, .010)
        for k in range(5): x = (-.21, -.105, 0, .105, .21)[k]; lathe('c_tap', [(0, .030), (.013, .030), (.017, .024), (.019, .006), (.023, .004), (.023, 0)], BLK if kind == 0 else CHROME, (x, y - .028, .795), rot=(math.radians(90), 0, 0), seg=24); box('c_mark', (x, y - .059, .806), (.0025, .002, .013), WENAMEL, 0)
        if kind == 0: lathe('c_glass', [(0, .004), (.070, .004), (.078, 0)], BLKGLASS, (0, y - .027, .45), rot=(math.radians(90), 0, 0), seg=40); lathe('c_grim', [(.072, .008), (.078, .010), (.086, .008), (.088, 0)], CHROME, (0, y - .027, .45), rot=(math.radians(90), 0, 0), seg=40, cap=False)
        else: rb('c_glass', (0, y - .028, .45), (w - .13, .006, .30), BLKGLASS, .004)
        rb('c_hob', (0, 0, .893), (w, d, .016), m, .007); box('c_well', (0, .0, .9015), (w - .05, d - .10, .003), BLK if kind else WENAMEL, .001); [burner(x, yy) for x in (-.135, .135) for yy in (-.125, .125)]
        if kind == 0: rb('c_back', (0, d / 2 - .016, 1.01), (w, .030, .23), m, .012); [pipe('c_rack', [(-w * .44, d / 2 - .03, 1.115), (-w * .44, q, 1.125), (w * .44, q, 1.125), (w * .44, d / 2 - .03, 1.115)], .004, CHROME, smooth=False) for q in (d / 2 - .20, d / 2 - .12)]
        else: rb('c_lid', (0, d / 2 - .010, 1.10), (w - .02, .008, .40), CLEAR, .003); box('c_lidb', (0, d / 2 - .010, .905), (w - .02, .016, .012), CHROME, .003)
    else:
        rb('c_hob', (0, 0, .897), (w, d, .012), BLKGLASS, .004); rb('c_trim', (0, y + .004, .885), (w, .014, .030), STAIN, .005); rb('c_pan', (0, y - .010, .805), (w - .02, .026, .10), m, .006); [lathe('c_tap', [(0, .030), (.015, .030), (.018, .026), (.020, .004), (.026, .003), (.026, 0)], BRASSN, (x, y - .022, .805), rot=(math.radians(90), 0, 0), seg=26) for x in (-.34, -.24, -.14, .14, .24, .34)]; rb('c_disp', (0, y - .024, .805), (.13, .004, .034), BLKGLASS, .002); box('c_led', (0, y - .0275, .805), (.05, .001, .010), LEDS, 0)
        for s in (-1, 1): x = s * w * .247; rb('c_door', (x, y - .012, .44), (w * .47, .028, .57), m, .008); rb('c_glass', (x, y - .027, .43), (w * .34, .004, .30), BLKGLASS, .003); pipe('c_bar', [(x - w * .19, y - .022, .690), (x - w * .19, y - .060, .692), (x + w * .19, y - .060, .692), (x + w * .19, y - .022, .690)], .008, BRASSN, smooth=False)
        for x, yy, r in ((-.30, -.12, .095), (-.30, .14, .075), (.0, .0, .120), (.30, -.12, .075), (.30, .14, .095)): ring((x, yy, .9031), r, .0016, GREYP, .0003)
def burner(x, y):
    lathe('c_bn', [(0, .017), (.026, .017), (.030, .013), (.034, .012), (.036, .003), (.048, 0)], CASTP, (x, y, .902), seg=30)
    for k in range(4): a = k * math.pi / 2 + math.pi / 4; c, s = math.cos(a), math.sin(a); pipe('c_sup', [(x + c * .026, y + s * .026, .930), (x + c * .105, y + s * .105, .930), (x + c * .112, y + s * .112, .905)], .0042, CASTP, smooth=False)
def pan(c, r=.10, h=.095, m=None, lid=False, a=0, inside=None):
    """A saucepan standing at c, handle towards angle a."""
    m = m or STAIN; c = Vector(c); lathe('pn', [(0, 0), (r * .94, 0), (r, .006), (r, h - .003), (r + .004, h), (r - .003, h), (r - .003, .008), (0, .006)], m, c, seg=48); d = Vector((math.cos(a), math.sin(a), 0)); pipe('pnh', [c + d * (r - .002) + Vector((0, 0, h * .80)), c + d * (r + .07) + Vector((0, 0, h * .92)), c + d * (r + .17) + Vector((0, 0, h * .95))], .0085, BLK)
    if inside: lathe('pni', [(0, .004), (r * .5, .006), (r - .004, 0)], inside, c + Vector((0, 0, h * .66)), seg=32)
    if lid: lathe('pnl', [(0, .020), (r * .6, .014), (r, .002), (r + .002, 0)], m, c + Vector((0, 0, h)), seg=40); lathe('pnk', [(0, .030), (.014, .027), (.014, .018), (.007, .012), (.007, 0)], BLK, c + Vector((0, 0, h + .018)), seg=18)
def fridge(kind=0):
    """0: rounded refrigerator, 1967; 1: tall white fridge-freezer; 2: steel."""
    w, d, h = ((.52, .54, 1.18), (.55, .56, 1.70), (.59, .60, 1.86))[kind]; y = -d / 2; m = (WENAMEL, WPLAS, STAIN)[kind]
    if kind == 0: rb('f_body', (0, .02, h / 2 + .03), (w, d - .04, h - .06), m, .035, 6); rb('f_door', (0, y + .012, h / 2 + .035), (w, .060, h - .075), m, .030, 6); rb('f_h', (-w * .36, y - .040, h * .70), (.028, .024, .20), CHROME, .010); box('f_badge', (w * .24, y - .020, h * .86), (.085, .004, .014), CHROME, .002); box('f_kick', (0, .03, .025), (w - .04, d - .08, .05), BLK, 0)
    else:
        s = .62 if kind == 1 else .70; rb('f_body', (0, .03, h / 2), (w, d - .06, h), m if kind == 1 else GREYP, .008); rb('f_d1', (0, y + .02, s / 2 + .02), (w, .055, s - .02), m, .012); rb('f_d2', (0, y + .02, (h + s) / 2 + .008), (w, .055, h - s - .012), m, .012)
        for z, L in ((s - .16, .24), (s + .25, .34)): rb('f_h', (-w * .42, y - .035, z), (.018, .020, L), m if kind == 1 else BLK, .006); [rb('f_hs', (-w * .42, y - .018, z + q * L * .42), (.016, .030, .018), m if kind == 1 else BLK, .004) for q in (-1, 1)]
def twintub(lids=True, water=False):
    """Two tubs in one white box: the wide one washes, the narrow one spins."""
    w, d, h = .76, .43, .80; T = mat('ttop', (.40, .53, .56), .3, vary=.05, bscale=20); rb('t_body', (0, 0, .42), (w, d, .70), WENAMEL, .022, 5); box('t_trim', (0, -d / 2 - .002, .70), (w - .05, .006, .018), CHROME, .002); [lathe('t_cast', [(0, 0), (.022, 0), (.022, .02), (.008, .025), (.008, .06), (0, .06)], BLK, (x, y, 0), seg=16) for x in (-.33, .33) for y in (-.16, .16)]
    rim = lambda x0, x1, y0, y1, z, t, m: [rb('t_rim', q, s, m, .006) for q, s in ((((x0 + x1) / 2, y0 + t / 2, z), (x1 - x0, t, .03)), (((x0 + x1) / 2, y1 - t / 2, z), (x1 - x0, t, .03)), ((x0 + t / 2, (y0 + y1) / 2, z), (t, y1 - y0 - 2 * t, .03)), ((x1 - t / 2, (y0 + y1) / 2, z), (t, y1 - y0 - 2 * t, .03)))]
    if lids: rb('t_top', (0, 0, .785), (w + .008, d + .008, .034), T, .012); rb('t_l1', (-.135, -.02, .808), (.44, d - .09, .016), WPLAS, .008); rb('t_l2', (.235, -.02, .808), (.25, d - .09, .016), WPLAS, .008)
    else:
        for o in [o for o in bpy.data.objects if o.name.split('.')[0] == 't_body' and o.matrix_world.translation.length < 1.0]: o.hide_render = True; o['y0'], o['y1'] = -2, -1
        for q, s in (((0, -d / 2 + .009, .42), (w, .018, .70)), ((0, d / 2 - .009, .42), (w, .018, .70)), ((-w / 2 + .009, 0, .42), (.018, d - .03, .70)), ((w / 2 - .009, 0, .42), (.018, d - .03, .70)), ((0, 0, .10), (w - .02, d - .02, .05))): rb('t_side', q, s, WENAMEL, .008)
        rim(-w / 2 - .004, .105, -d / 2 - .004, d / 2 + .004, .785, .045, T); rim(.095, w / 2 + .004, -d / 2 - .004, d / 2 + .004, .785, .045, T); trough('t_tub', (-.135, 0, .53), (.415, d - .07, .49), .010, .46, STAIN, .010, None); lathe('t_drum', [(0, .30), (.115, .30), (.118, .32), (.118, .778), (.128, .782), (.128, .774), (.122, .770), (.122, .31), (0, .295)], STAIN, (.235, 0, 0), seg=40)
    rb('t_panel', (0, d / 2 - .030, .845), (w, .060, .10), T, .012); [lathe('t_kn', [(0, .024), (.018, .024), (.022, .018), (.024, .002), (.028, 0)], WPLAS, (x, d / 2 - .060, .85), rot=(math.radians(90), 0, 0), seg=26) for x in (-.20, .24)]; box('t_name', (.02, d / 2 - .061, .85), (.16, .002, .014), CHROME, .001)
def washer(kind=0, on=True):
    """Front loader. 0: 1978, white, small door; 1: today's."""
    w, d, h = .595, .56, .85; y = -d / 2; m = WPLAS if kind == 0 else mat('graph', (.085, .088, .092), .34); rb('w_body', (0, 0, h / 2), (w, d, h), m, .010); r = .135 if kind == 0 else .172; z = .40; f = lambda n, prof, mm, zz=z, dy=0, cap=True: lathe(n, prof, mm, (0, y - dy, zz), rot=(math.radians(90), 0, 0), seg=56, cap=cap)
    f('w_ring', [(r, .030), (r + .018, .032), (r + .034, .024), (r + .040, .004), (r + .040, 0)], CHROME if kind else GREYP, cap=False); kind and f('w_lip', [(r * .90, .0026), (r * .975, .0034)], STAIN, cap=False); f('w_dark', [(0, .002), (r, .002), (r, 0)], BLK); f('w_glass', [(0, .050), (r * .55, .044), (r * .86, .030), (r, .012)], BLKGLASS if kind == 0 else CLEAR); rb('w_panel', (0, y - .004, h - .070), (w - .006, .014, .115), m if kind == 0 else BLKGLASS, .005); rb('w_draw', (-w * .34, y - .012, h - .070), (.155, .010, .085), m, .004)
    f('w_knob', [(0, .028), (.024, .028), (.027, .022), (.028, .004), (.034, 0)], GREYP if kind == 0 else CHROME, h - .070, .008)
    if kind: box('w_led', (w * .27, y - .0125, h - .070), (.10, .001, .026), LEDS, 0); box('w_kick', (0, y - .002, .05), (w - .02, .006, .07), BLK, .001)
    else: [rb('w_btn', (w * .22 + k * .035, y - .014, h - .070), (.022, .012, .014), GREYP, .003) for k in range(3)]
def tv(kind=0):
    """0: walnut set of the coronation year; 1: white portable on a stalk; 2: the first colour set; all on a little table."""
    h0 = .60
    if kind == 2:
        teak, sil = gloss('tvteak', (.20, .085, .032), .30, .03), mat('tvsil', (.40, .40, .39), .32, 1.); rb('v_top', (0, 0, h0 - .012), (.46, .40, .020), WPLAS, .006); [cyl('v_leg', (x * .17, y * .15, h0 - .02), (x * .19, y * .17, 0), .010, BLK) for x in (-1, 1) for y in (-1, 1)]; rb('v_box', (0, .010, h0 + .180), (.480, .370, .350), teak, .010); rb('v_mask', (0, -.180, h0 + .180), (.462, .014, .332), sil, .008); rb('v_mask', (-.052, -.187, h0 + .188), (.336, .012, .270), BLK, .028, 5); screen((-.052, -.196, h0 + .188), .306, .234, True, 2.0, 'tvpic79', 'tv_1979.jpg')
        rb('v_pan', (.172, -.188, h0 + .180), (.086, .006, .300), BLK, .004); [rb('v_btn', (.172, -.193, h0 + .300 - k * .026), (.044, .010, .016), sil, .003) for k in range(6)]; [box('v_gr', (.172, -.1915, h0 + .120 - k * .012), (.066, .002, .005), sil, 0) for k in range(7)]; [cyl('v_ant', (0, .05, h0 + .35), (s * .19, .08, h0 + .70), .0022, CHROME) for s in (-1, 1)]; return
    if kind == 0: box('v_top', (0, 0, h0 - .012), (.44, .40, .022), WALNUT, .005); [cyl('v_leg', (x * .17, y * .15, h0 - .02), (x * .20, y * .18, 0), .014, WALNUT, r2=.009) for x in (-1, 1) for y in (-1, 1)]; rb('v_box', (0, .0, h0 + .185), (.42, .36, .37), WALNUT, .016); rb('v_mask', (0, -.183, h0 + .215), (.37, .016, .285), mat('vmask', (.55, .47, .34), .45), .030); screen((0, -.193, h0 + .215), .315, .24); [lathe('v_kn', [(0, .020), (.014, .020), (.017, .004), (.017, 0)], mat('vkn', (.10, .06, .035), .3), (x, -.180, h0 + .040), rot=(math.radians(90), 0, 0), seg=20) for x in (-.13, .13)]; rb('v_cloth', (0, -.181, h0 + .040), (.18, .005, .034), mat('vcl', (.35, .27, .17), .95, bump=1, bscale=400), .003)
    else: rb('v_top', (0, 0, h0 - .012), (.44, .40, .020), WPLAS, .006); [cyl('v_leg', (x * .17, y * .15, h0 - .02), (x * .19, y * .17, 0), .010, BLK) for x in (-1, 1) for y in (-1, 1)]; lathe('v_foot', [(0, 0), (.12, 0), (.12, .008), (.03, .020), (.024, .055), (0, .055)], WPLAS, (0, 0, h0), seg=36); rb('v_box', (0, 0, h0 + .215), (.42, .30, .33), WPLAS, .055, 7); rb('v_mask', (-.028, -.152, h0 + .215), (.325, .012, .275), BLK, .030, 5); screen((-.028, -.160, h0 + .215), .295, .225, kind == 1); [lathe('v_kn', [(0, .016), (.013, .016), (.016, .003), (.016, 0)], CHROME, (.170, -.150, h0 + z), rot=(math.radians(90), 0, 0), seg=20) for z in (.27, .22)]; [cyl('v_ant', (0, .05, h0 + .37), (s * .20, .08, h0 + .74), .0022, CHROME) for s in (-1, 1)]
def screen(c, w, h, on=True, lit=1.7, key='tvpic', pic='tv_1970.jpg'):
    """A bulging tube; what it shows belongs to the group that carries screens and small lights."""
    n = 18; V = [(c[0] + (i / n - .5) * w * (1 - .035 * abs(2 * j / n - 1) ** 4), c[1] - .012 * (1 - (2 * i / n - 1) ** 2) * (1 - (2 * j / n - 1) ** 2), c[2] + (j / n - .5) * h * (1 - .035 * abs(2 * i / n - 1) ** 4)) for j in range(n + 1) for i in range(n + 1)]; me = bpy.data.meshes.new('v_scr'); me.from_pydata(V, [], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]); u = me.uv_layers.new()
    for q in me.polygons:
        for l in q.loop_indices: v = me.loops[l].vertex_index; u.data[l].uv = (v % (n + 1) / n, v // (n + 1) / n)
    m = (MATS.get(key) or picmat(key, pic, .08, lit)) if on else mat('tvoff', (.030, .034, .032), .07, **{'Coat Weight': .5})
    if on: MATS[key] = m
    return obj('v_scr', me, m, smooth=True)
def coffee():
    """A small capsule machine: water tank behind, a head over the cup, a lever on top; the capsules in a jar beside it."""
    red, tank = gloss('cofred', (.33, .022, .020), .16, .02), mat('coftank', (.62, .70, .72), .08, **{'Transmission Weight': .85, 'IOR': 1.33})
    rb('cf_base', (0, -.045, .014), (.122, .245, .028), BLK, .008, 4); rb('cf_tray', (0, -.112, .034), (.098, .096, .014), STAIN, .004); [box('cf_gr', (0, -.150 + .0125 * k, .0415), (.086, .004, .0016), BLK, 0) for k in range(7)]
    for o in (rb('cf_b', (0, .012, .140), (.122, .105, .232), red, .020, 6), rb('cf_h', (0, -.070, .222), (.110, .170, .078), red, .024, 6)): o.visible_diffuse = False            # or the wall beside it turns pink
    rb('cf_hs', (0, -.070, .186), (.090, .140, .010), BLK, .004); rb('cf_t', (0, .092, .130), (.104, .062, .206), tank, .012, 5); rb('cf_tl', (0, .092, .240), (.108, .066, .014), BLK, .005)
    lathe('cf_sp', [(0, 0), (.009, 0), (.012, .006), (.017, .022), (.017, .030), (0, .030)], CHROME, (0, -.115, .158), seg=28); pipe('cf_lv', [(-.050, -.020, .235), (-.050, -.045, .288), (-.030, -.112, .292), (.030, -.112, .292), (.050, -.045, .288), (.050, -.020, .235)], .0052, CHROME); lathe('cf_bt', [(0, .004), (.009, .004), (.011, 0)], CHROME, (0, -.128, .262), seg=20)
    lathe('cf_cup', [(0, .002), (.018, .002), (.020, .006), (.030, .046), (.031, .054), (.0285, .054), (.027, .046), (.018, .009), (0, .008)], WHITE, (0, -.112, .042), seg=40); lathe('cf_in', [(0, .038), (.0245, .038)], mat('espresso', (.050, .020, .008), .12), (0, -.112, .042), seg=30, cap=False); tube('cf_hd', [(.029, -.112, .085), (.044, -.112, .080), (.043, -.112, .062), (.025, -.112, .056)], .0032, WHITE)
    J = (-.125, .0, 0); lathe('cf_j', [(0, .002), (.046, .002), (.050, .008), (.050, .128), (.046, .136), (.046, .142), (.0435, .142), (.0435, .134), (.0470, .126), (.0470, .010), (0, .006)], CLEAR, J, seg=48); lathe('cf_jl', [(0, .024), (.010, .022), (.012, .014), (.048, .010), (.050, 0), (0, 0)], OAKN, (J[0], J[1], .142), seg=40); rn = random.Random(5); cols = [mat('cap' + str(k), c, .28, .9) for k, c in enumerate(((.60, .36, .10), (.05, .09, .28), (.36, .03, .04), (.08, .22, .10), (.45, .45, .46), (.22, .06, .26)))]
    for z in range(6):
        for k in range(5): a = 2 * math.pi * (k / 5 + z * .13) + rn.uniform(-.2, .2); lathe('cf_c', [(0, 0), (.0085, 0), (.0135, .019), (.0165, .020), (.0165, .0215), (0, .0215)], cols[rn.randrange(6)], (J[0] + .0275 * math.cos(a), J[1] + .0275 * math.sin(a), .008 + z * .0205), rot=(rn.uniform(-.5, .5), rn.uniform(-.5, .5), 0), seg=20)
def pc():
    """The family computer of about 2001: flat-pack trolley, putty-coloured monitor, the case underneath."""
    bei, lam = mat('putty', (.52, .49, .42), .45), mat('beech01', (.50, .33, .17), .40, bump=.05, bscale=60); dk = mat('puttyd', (.30, .28, .24), .5); H = .700
    rb('pc_t', (0, .02, H), (.50, .44, .020), lam, .004); [rb('pc_s', (x * .235, .03, H / 2 + .02), (.018, .38, H - .06), lam, .003) for x in (-1, 1)]; rb('pc_b', (0, .19, .40), (.45, .012, .26), lam, .002); rb('pc_f', (0, .03, .085), (.45, .36, .016), lam, .003); [cyl('pc_w', (x * .21, y, .025), (x * .21 + .018, y, .025), .024, BLK) for x in (-1, 1) for y in (-.12, .18)]; rb('pc_tray', (0, -.20, H - .075), (.44, .25, .014), lam, .003)
    rb('pc_case', (-.10, .02, .093 + .205), (.185, .36, .41), bei, .008); box('pc_cd', (-.10, -.162, .455), (.150, .003, .042), dk, .001); box('pc_fd', (-.10, -.162, .400), (.105, .003, .024), dk, .001); lathe('pc_pw', [(0, .006), (.010, .005), (.012, 0)], dk, (-.10, -.160, .330), rot=(math.radians(90), 0, 0), seg=20); box('pc_led', (-.055, -.1615, .330), (.008, .002, .004), LEDS, 0)
    lathe('pc_foot', [(0, 0), (.115, 0), (.115, .010), (.050, .026), (.045, .040), (0, .040)], bei, (0, .05, H + .010), seg=36); rb('pc_m', (0, .045, H + .215), (.375, .20, .335), bei, .018, 5); rb('pc_m2', (0, .165, H + .215), (.29, .16, .25), bei, .040, 5); rb('pc_mk', (0, -.058, H + .225), (.325, .010, .255), dk, .016, 4); screen((0, -.066, H + .225), .290, .222, True, 1.35, 'pcpic', 'web_2002.jpg'); box('pc_ml', (.150, -.0565, H + .068), (.008, .002, .005), LEDS, 0)
    rb('pc_k', (-.045, -.215, H - .058), (.330, .125, .016), bei, .004); [box('pc_kk', (-.045 - .150 + .0205 * i + .010, -.215 - .046 + .0205 * j, H - .0475), (.0165, .0165, .006), WPLAS if (i + j) % 7 else dk, .0015) for i in range(15) for j in range(5)]; rb('pc_mo', (.172, -.215, H - .054), (.052, .090, .026), bei, .011, 5); tube('pc_wire', [(.172, -.170, H - .055), (.180, -.10, H - .056), (.205, -.07, H - .060)], .0022, bei)
def ekettle(c, kind=0, rot=0):
    c = Vector(c); d = Vector((math.cos(rot), math.sin(rot), 0))
    if kind == 0: lathe('k_b', [(0, 0), (.088, 0), (.095, .008), (.092, .06), (.078, .10), (.045, .122), (.040, .126), (0, .128)], CHROME, c, seg=44); lathe('k_l', [(0, .020), (.009, .018), (.010, .006), (.034, .002), (.040, 0)], BLK, c + Vector((0, 0, .126)), seg=24); cyl('k_s', c + d * .075 + Vector((0, 0, .055)), c + d * .125 + Vector((0, 0, .105)), .016, CHROME, r2=.010); pipe('k_h', [c - d * .075 + Vector((0, 0, .11)), c - d * .070 + Vector((0, 0, .175)), c + Vector((0, 0, .195)), c + d * .06 + Vector((0, 0, .180)), c + d * .068 + Vector((0, 0, .118))], .009, BLK)
    else: m = BLK if kind == 1 else mat('kmatt', (.045, .050, .052), .5); lathe('k_base', [(0, 0), (.080, 0), (.080, .016), (.070, .020), (0, .020)], BLK, c, seg=36); lathe('k_b', [(.074, .020), (.076, .03), (.066, .20), (.062, .212), (.02, .218), (0, .218)], m, c, seg=44); lathe('k_l', [(0, .014), (.012, .012), (.012, 0)], BRASSN if kind == 2 else BLK, c + Vector((0, 0, .218)), seg=18); cyl('k_s', c + d * .055 + Vector((0, 0, .165)), c + d * .100 + Vector((0, 0, .200)), .020, m, r2=.010); pipe('k_h', [c - d * .066 + Vector((0, 0, .195)), c - d * .115 + Vector((0, 0, .192)), c - d * .125 + Vector((0, 0, .12)), c - d * .108 + Vector((0, 0, .06)), c - d * .074 + Vector((0, 0, .055))], .010, BLK)
def toaster(c, m, rot=0): placed(Matrix.Translation(c) @ Matrix.Rotation(rot, 4, 'Z'), None, lambda: (rb('to_b', (0, 0, .095), (.27, .15, .17), m, .030, 6), [box('to_s', (0, y, .181), (.17, .024, .003), BLK, 0) for y in (-.032, .032)], rb('to_k', (.142, 0, .10), (.018, .030, .012), BLK, .004), rb('to_f', (0, 0, .008), (.25, .13, .016), BLK, .003)))
def radio70(c, rot=0): placed(Matrix.Translation(c) @ Matrix.Rotation(rot, 4, 'Z'), None, lambda: (rb('ra_b', (0, 0, .085), (.26, .070, .17), mat('ralea', (.10, .035, .022), .5, bump=.6, bscale=260), .012), box('ra_g', (-.03, -.037, .075), (.17, .004, .11), CHROME, .002), box('ra_d', (-.03, -.038, .148), (.17, .004, .022), WPLAS, .001), [lathe('ra_k', [(0, .014), (.013, .014), (.015, 0)], CHROME, (.095, -.036, z), rot=(math.radians(90), 0, 0), seg=20) for z in (.12, .07)], pipe('ra_h', [(-.115, 0, .165), (-.10, 0, .195), (.10, 0, .195), (.115, 0, .165)], .006, BLK, smooth=False)))
def microwave(m, door):
    rb('mw_b', (0, 0, .15), (.48, .36, .29), m, .010); rb('mw_d', (-.055, -.183, .15), (.35, .014, .27), door, .008); rb('mw_w', (-.055, -.191, .15), (.25, .003, .17), BLKGLASS, .003); rb('mw_h', (.108, -.200, .15), (.012, .022, .21), m, .004); box('mw_l', (.180, -.1815, .225), (.080, .002, .026), LEDS, 0); [rb('mw_k', (.180 + (k % 3 - 1) * .026, -.184, .165 - (k // 3) * .028), (.019, .006, .018), GREYP, .002) for k in range(12)]
def radiator(w=.40, h=.60):
    n = int(w / .034); [rb('rd', ((k - (n - 1) / 2) * .034, 0, h / 2 + .12), (.027, .040, h), WENAMEL, .012, 5) for k in range(n)]; [box('rdr', (0, 0, z), (w, .026, .022), WENAMEL, .008) for z in (.14, h + .10)]; lathe('rdv', [(.012, 0), (.012, .03), (.020, .034), (.020, .075), (0, .08)], WPLAS, (w / 2 + .012, 0, .10), seg=20); cyl('rdp', (w / 2 + .012, 0, 0), (w / 2 + .012, 0, .11), .0075, CHROME)
def panelrad(w=.44, h=.60):
    """The flat steel panel that came with small-bore central heating."""
    rb('rd', (0, 0, h / 2 + .12), (w, .022, h), WENAMEL, .006, 4); n = 13; [rb('rdf', ((k - (n - 1) / 2) * (w - .06) / n, -.0125, h / 2 + .12), (.016, .006, h - .09), WENAMEL, .003, 3) for k in range(n)]; [box('rdr', (0, -.0125, z), (w - .03, .004, .016), WENAMEL, .002) for z in (.150, h + .090)]; lathe('rdv', [(.012, 0), (.012, .03), (.020, .034), (.022, .070), (.016, .080), (0, .082)], WPLAS, (w / 2 + .012, 0, .10), seg=20); cyl('rdp', (w / 2 + .012, 0, 0), (w / 2 + .012, 0, .11), .0075, CHROME); cyl('rdp', (-w / 2 - .012, 0, 0), (-w / 2 - .012, 0, .15), .0075, CHROME)
def barfire(w=.40, h=.27):
    """Two bars of an electric fire: what kept the kitchen warm between the range and the radiators."""
    en = mat('barenam', (.155, .085, .045), .34, vary=.12, bscale=40, **{'Coat Weight': .3}); ce = mat('barcer', (.62, .56, .46), .7); glow = emit('barglow', (1., .16, .025), 9., 'bulb'); dish = mat('bardish', (.60, .58, .54), .10, 1); z0 = .075; n, k = 24, 18; V = []
    for j in range(k + 1):
        a = -math.pi * .5 + math.pi * j / k
        for i in range(n + 1): V.append(((i / n - .5) * (w - .05), .012 + .062 * math.cos(a), z0 + h / 2 + (h / 2 - .022) * math.sin(a)))
    me = bpy.data.meshes.new('bf_d'); me.from_pydata(V, [], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(k) for i in range(n)]); obj('bf_d', me, dish, smooth=True)
    rb('bf_t', (0, .035, z0 + h - .008), (w, .115, .024), en, .010, 4); rb('bf_b', (0, .035, z0 + .008), (w, .115, .024), en, .010, 4); [rb('bf_s', (s * (w / 2 - .012), .035, z0 + h / 2), (.024, .115, h), en, .009, 4) for s in (-1, 1)]; rb('bf_k', (0, .090, z0 + h / 2), (w - .01, .012, h - .01), en, .004); [cyl('bf_l', (s * w * .38, .035 + q * .075, .008), (s * w * .38, .035, z0 + .006), .008, BLK) for s in (-1, 1) for q in (-1, 1)]; pipe('bf_h', [(-w * .22, .04, z0 + h), (-w * .20, .04, z0 + h + .035), (w * .20, .04, z0 + h + .035), (w * .22, .04, z0 + h)], .0055, CHROME, smooth=False)
    for z in (z0 + h * .33, z0 + h * .68):
        cyl('bf_r', (-w / 2 + .035, .006, z), (w / 2 - .035, .006, z), .0070, ce, seg=16); c = []; T_ = 46
        for q in range(T_ * 8 + 1): a = 2 * math.pi * q / 8; c.append((-w / 2 + .048 + (w - .096) * q / (T_ * 8), .006 + .0084 * math.cos(a), z + .0084 * math.sin(a)))
        pipe('bf_c', c, .0013, glow, res=1); [cyl('bf_e', (s * (w / 2 - .040), .006, z), (s * (w / 2 - .024), .006, z), .011, CHROME, seg=16) for s in (-1, 1)]
    for q in range(5): z = z0 + .036 + (h - .072) * q / 4; pipe('bf_g', [(-w / 2 + .020, -.018, z), (-w / 2 + .030, -.034, z), (w / 2 - .030, -.034, z), (w / 2 - .020, -.018, z)], .0016, CHROME, smooth=False)
    [pipe('bf_g', [(x, -.020, z0 + .018), (x, -.0345, z0 + .030), (x, -.0345, z0 + h - .030), (x, -.020, z0 + h - .018)], .0016, CHROME, smooth=False) for x in (-w * .22, w * .22)]
def upright(b, h):
    """Upright cleaner: head on the floor at b, the hand at h. Hood, bumper, wheels, headlamp, a bag that hangs from a spring clip."""
    b, h = Vector(b), Vector(h); d = (h - b).normalized(); body = mat('hoov', (.10, .16, .19), .30, vary=.10, bscale=30, **{'Coat Weight': .35}); trim = mat('hoovtr', (.55, .53, .47), .35); fl = Vector((d.x, d.y, 0)); fl = fl.normalized() if fl.length > .02 else Vector((0, 1, 0)); rz = math.atan2(fl.y, fl.x); W_ = lambda q: b + fl * q[0] + Vector((-fl.y, fl.x, 0)) * q[1] + Vector((0, 0, q[2])); F_ = lambda c, s, m, r=.004, n='hv_b', sg=4: rb(n, tuple(W_(c)), s, m, r, sg, (0, 0, rz))
    prof = [(-.185, .030), (-.182, .052), (-.150, .078), (-.080, .098), (.0, .102), (.070, .092), (.100, .060), (.104, .024)]; nn = 22; V = []; Fc = []      # the hood, pressed from one sheet: low at the lip, highest over the motor
    for j in range(nn + 1):
        v = 2 * j / nn - 1; pinch = 1 - abs(v) ** 5 * .55
        for x, z in prof: V.append(tuple(W_((x * (1 - .05 * abs(v) ** 4), v * .150, -.085 + .020 + (z - .020) * pinch))))
    m_ = len(prof); Fc = [(j * m_ + i, j * m_ + i + 1, (j + 1) * m_ + i + 1, (j + 1) * m_ + i) for j in range(nn) for i in range(m_ - 1)] + [tuple(range(m_ - 1, -1, -1)), tuple(nn * m_ + i for i in range(m_))]; me = bpy.data.meshes.new('hv_b'); me.from_pydata(V, [], Fc); o = obj('hv_b', me, body, smooth=True); u = o.modifiers.new('u', 'SUBSURF'); u.levels = u.render_levels = 2
    bump = [W_((-.196 * math.cos(a) ** .5 if math.cos(a) > 0 else 0, .158 * math.sin(a), -.046)) for a in [math.pi * (k / 16 - .5) for k in range(17)]]; bump[0], bump[-1] = W_((.02, -.158, -.046)), W_((.02, .158, -.046)); pipe('hv_n', bump, .0085, BLK); F_((-.03, 0, -.071), (.27, .285, .016), BLK, .004, 'hv_n')
    [lathe('hv_w', [(0, -.011), (.020, -.011), (.026, -.006), (.026, .006), (.020, .011), (0, .011)], RUBBER, tuple(W_((x, s * .135, -.058))), rot=(math.radians(90), 0, rz + math.pi / 2), seg=24) for x, s in ((.055, -1), (.055, 1))]
    F_((-.176, 0, -.018), (.012, .110, .022), trim, .004, 'hv_l'); lm = MATS.get('hvlamp') or emit('hvlamp', (1, .85, .55), 7, 'bulb'); box('hv_l', tuple(W_((-.1835, 0, -.018))), (.003, .092, .013), lm, .001, (0, 0, rz)); F_((.0, 0, .028), (.120, .110, .030), body, .012, 'hv_e'); [F_((-.02 + .016 * k, 0, .0445), (.006, .075, .003), BLK, .001, 'hv_e', 2) for k in range(4)]; F_((-.095, 0, .020), (.030, .070, .004), CHROME, .0015, 'hv_e', 2)
    cyl('hv_t', b + d * .05, h + d * .02, .0105, CHROME); cyl('hv_y', b + d * .02, b + d * .10, .019, trim, r2=.014); g0, g1 = h - d * .055, h + d * .075; cyl('hv_g', g0, g1, .0135, BLK, r2=.0125); [cyl('hv_g', h + d * q, h + d * (q + .004), .0145, BLK) for q in (-.050, -.036, -.022, .058)]; rb('hv_sw', tuple(h - d * .075), (.022, .030, .036), BLK, .005, 3, d.to_track_quat('Z', 'Y').to_euler())
    up = d.cross(Vector((0, 0, 1)).cross(d)).normalized(); up = up if up.z < 0 else -up; q0 = b + d * .15 + up * .022; L_ = .66; bg = MATS.get('hvbag2') or sf.garment('hvbag2', (.30, .085, .04), .12, thru=0, crumple=.75, weave=.8); Rm = (Matrix((up.cross(d).normalized(), up, d)).transposed()).to_4x4(); n1, n2 = 40, 44; bm = bmesh.new(); VV = []
    for j in range(n2 + 1):
        t = j / n2; R_ = (.034 + .052 * math.sin(math.pi * min(1, t * 1.02) ** .82) ** .9) * (1 if t < .90 else 1 - (t - .90) / .10 * .55); row = []
        for i in range(n1):
            a = 2 * math.pi * i / n1; c_, s_ = math.cos(a), math.sin(a); fold = 1 + .10 * noise.noise(Vector((c_ * 1.6, s_ * 1.6, t * 5.5))) + .045 * noise.noise(Vector((c_ * 4, s_ * 4, t * 13))) + .05 * math.sin(a * 6 + 3 * t) * (max(0, .22 - t) / .22 + max(0, t - .80) / .20); row.append(bm.verts.new((c_ * R_ * 1.12 * fold, .012 + (s_ * .68 + .55) * R_ * fold + .014 * math.sin(math.pi * t), t * L_ - .010 * abs(c_) * math.sin(math.pi * t))))
        VV.append(row)
    for A_, B_ in zip(VV, VV[1:]): [bm.faces.new((A_[i], A_[(i + 1) % n1], B_[(i + 1) % n1], B_[i])) for i in range(n1)]
    bm.faces.new(VV[0][::-1]); bm.faces.new(VV[-1]); o = obj('hv_bag', from_bm('hv_bag', bm), bg, smooth=True); o.matrix_world = Matrix.Translation(q0) @ Rm; u = o.modifiers.new('u', 'SUBSURF'); u.levels = u.render_levels = 1; F2 = lambda q: q0 + (Rm.to_3x3() @ Vector(q))
    pipe('hv_z', [F2((.0, .012 + (1.23) * (.034 + .052 * math.sin(math.pi * t ** .82) ** .9) * 1.02 + .014 * math.sin(math.pi * t) + .001, t * L_)) for t in [k / 16 for k in range(1, 15)]], .0022, trim); lathe('hv_c', [(.030, 0), (.034, .004), (.034, .016), (.030, .020)], CHROME, tuple(F2((0, .020, -.012))), rot=d.to_track_quat('Z', 'Y').to_euler(), seg=28, cap=False); pipe('hv_c', [F2((-.020, .024, L_ - .006)), F2((0, .020, L_ + .014)), F2((.020, .024, L_ - .006))], .0028, CHROME); pipe('hv_c', [F2((0, .020, L_ + .012)), F2((.004, .014, L_ + .050)), F2((0, -.004, L_ + .070))], .0016, CHROME)
    for q, s in ((.40, 1), (.80, -1)): p = b + d * (h - b).length * q; pipe('hv_k', [p, p - up * .030, p - up * .036 + d * .022 * s], .0034, BLK)
def airer26(full=1.):
    """A folding clothes-horse by the door: central heating dries what is on it by evening."""
    wt = mat('airerw', (.62, .63, .63), .34, .3); X0, X1, D_ = -.40, .40, .30; rails = [(-D_, .52), (-D_ * .62, .80), (-.10, .985), (.10, .985), (D_ * .62, .80), (D_, .52)]
    for x in (X0, X1): pipe('ah', [(x, -D_ - .06, .012), (x, -.02, .60), (x, .115, .99)], .0062, wt, smooth=False); pipe('ah', [(x, D_ + .06, .012), (x, .02, .60), (x, -.115, .99)], .0062, wt, smooth=False); pipe('ah', [(x, -D_ - .01, .50), (x, -.115, .99)], .0045, wt, smooth=False); pipe('ah', [(x, D_ + .01, .50), (x, .115, .99)], .0045, wt, smooth=False)
    [cyl('ah', (X0, y, z), (X1, y, z), .0050, wt) for y, z in rails]; [cyl('ah', (X0, s * (D_ + .06), .012), (X1, s * (D_ + .06), .012), .0062, wt) for s in (-1, 1)]; c = lambda k, q, th=.0: MATS.get('ahc' + str(k)) or sf.garment('ahc' + str(k), q, .07, thru=th, crumple=.6); N_ = c(0, (.070, .100, .165)); L_ = c(1, (.60, .585, .54), .10); G_ = c(2, (.30, .33, .34)); O_ = c(3, (.48, .20, .10)); S_ = c(4, (.30, .36, .27))
    items = [(0, -.20, .30, .34, L_, .30), (0, .14, .26, .30, S_, .22), (1, -.02, .44, .46, N_, .40), (2, -.24, .24, .52, O_, .34), (2, .16, .30, .40, L_, .44), (3, -.06, .50, .56, G_, .40), (4, -.18, .30, .42, N_, .30), (4, .20, .22, .36, O_, .26), (5, .0, .56, .30, L_, .24)]
    for k, (r_, x, w, h, m, bk) in enumerate(items):
        if k % 9 >= round(full * 9): continue
        y, z = rails[r_]; drape('ahd', x, y, z - .004, w, h, m, None, back=bk, seed=k * 3 + 2)
def clockface(Y, kind):
    """A clock at the old place on the shelf; the page moves its hands."""
    c = Vector((1.98, 3.4525, 1.5238)); dial = mat('dialcream', (.66, .62, .52), .4) if kind == 0 else mat('dialwhite', (.70, .70, .68), .4); f = mat('ck' + str(kind), ((.16, .075, .035), (.42, .09, .05), (.03, .03, .032))[kind], .3)
    if kind == 0: rb('ck_b', (1.98, 3.495, 1.500), (.175, .075, .160), WALNUT, .018)
    elif kind == 1: rb('ck_b', (1.98, 3.495, 1.502), (.155, .075, .165), WPLAS, .030, 6)
    else: lathe('ck_b', [(0, .055), (.066, .055), (.071, .050), (.071, 0), (0, 0)], f, (1.98, 3.5125, 1.5238), rot=(math.radians(90), 0, 0), seg=60); box('ck_f', (1.98, 3.485, 1.435), (.07, .045, .036), f, .006)
    lathe('ck_d', [(0, .001), (.058, .001), (.058, 0)], dial, c + Vector((0, .002, 0)), rot=(math.radians(90), 0, 0), seg=60); lathe('ck_r', [(.057, 0), (.057, .005), (.062, .006), (.064, 0)], R.BRASS if kind == 0 else CHROME if kind == 1 else f, c + Vector((0, .003, 0)), rot=(math.radians(90), 0, 0), seg=60, cap=False)
    for k in range(12): a = k * math.pi / 6; L = .010 if k % 3 == 0 else .006; box('ck_t', tuple(c + Vector((math.sin(a) * .049, .0002, math.cos(a) * .049))), (.0026, .0008, L), BLK, 0, (0, a, 0))

# ---------------------------------------------------------------- table and chairs on the old spots
def table67(c=(1.24, 1.62), rot=.10, h=.76):
    P = at(c[0], c[1], 0, math.degrees(rot)); top = fleck('form67', (.60, .50, .30), (.40, .30, .15), .24); placed(P, (FIT, OAKT), lambda: (rb('tb_t', (0, 0, h - .013), (1.24, .72, .026), top, .010, 4), box('tb_e', (0, 0, h - .015), (1.244, .724, .014), CHROME, .004), box('tb_r', (0, 0, h - .065), (1.00, .50, .06), WPLAS, .004), [cyl('tb_l', (x * .47, y * .23, h - .03), (x * .55, y * .30, .0), .018, BLK, r2=.010) for x in (-1, 1) for y in (-1, 1)], [lathe('tb_f', [(0, 0), (.012, 0), (.012, .025), (0, .025)], R.BRASS, (x * .55, y * .30, 0), seg=16) for x in (-1, 1) for y in (-1, 1)]))
def table01(c=(1.24, 1.62), rot=.10, h=.76): placed(at(c[0], c[1], 0, math.degrees(rot)), (OAKT, END), lambda: ([rb('tb_t', (0, -.27 + i * .18, h - .018), (1.26, .179, .036), OAKN, .003, 2) for i in range(4)], [rb('tb_l', (x * .56, y * .29, (h - .036) / 2), (.070, .070, h - .036), OAKN, .004) for x in (-1, 1) for y in (-1, 1)], [box('tb_r', (0, y * .29, h - .085), (1.05, .022, .09), OAKN, .003) for y in (-1, 1)], [box('tb_r2', (x * .56, 0, h - .085), (.022, .51, .09), OAKN, .003) for x in (-1, 1)]))
CHAIR = Matrix.Translation((3.02, 2.98, 0)) @ Matrix.Rotation(math.radians(118), 4, 'Z')          # where the old chair stood; its back is to +y of its own frame
CHAIR26 = Matrix.Translation((2.11, 1.78, 0)) @ Matrix.Rotation(math.radians(272), 4, 'Z')        # pushed in at the table, so that the machine can get by
def chair67():
    v = mat('vinylc', (.52, .16, .045), .36, bump=.25, bscale=240, vary=.08); z = .455; rb('ch_s', (0, 0, z - .022), (.40, .39, .044), v, .020, 5); rb('ch_b', (0, .205, .735), (.38, .030, .20), v, .014, 5, (math.radians(-9), 0, 0))
    for x in (-1, 1): pipe('ch_t', [(x * .175, -.20, .0), (x * .175, -.175, z - .06), (x * .175, -.14, z - .046), (x * .175, .15, z - .046), (x * .175, .180, z - .02), (x * .175, .222, .84)], .0105, CHROME); pipe('ch_t2', [(x * .175, .24, 0), (x * .175, .165, z - .06)], .0105, CHROME)
def chair01():
    """Moulded shell on dowel legs."""
    m = mat('shellw', (.62, .62, .59), .42, bump=.1, bscale=120); z = .455; n, k = 26, 34; V = []
    for j in range(k + 1):
        t = j / k; y, h = (-.21 + .36 * (t / .5), -.004 * math.sin(math.pi * t / .5) - .010 * (1 - t / .5) * 0) if t < .5 else (.15 + .115 * math.sin((t - .5) / .5 * math.pi * .5) , .37 * ((t - .5) / .5) ** 1.35); half = (.205 + .030 * math.sin(math.pi * min(1, t * 1.25))) * (1 - .42 * max(0, (t - .80) / .20) ** 2.2) * (1 - .10 * max(0, 1 - t / .12) ** 2)
        for i in range(n + 1): u = 2 * i / n - 1; V.append((u * half, y - (.070 * u * u * max(0, (t - .42) / .58) if t > .42 else 0) + .02 * u * u * max(0, .1 - t) * 10 * 0, z - .008 + h + .055 * abs(u) ** 2.6 * (1 - max(0, (t - .6) / .4)) * (.3 + .7 * min(1, t * 4))))
    me = bpy.data.meshes.new('ch_shell'); me.from_pydata(V, [], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(k) for i in range(n)]); o = obj('ch_shell', me, m, smooth=True); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .007; s.offset = -1; b = o.modifiers.new('b', 'BEVEL'); b.width = .003; b.segments = 2; b.limit_method = 'ANGLE'
    [cyl('ch_leg', (x * .10, y * .10 - .01, z - .035), (x * .215, y * .205 - .01, 0), .015, OAKN, r2=.010) for x in (-1, 1) for y in (-1, 1)]; [cyl('ch_w', (x * .125, -.125, z - .13), (-x * .125, .105, z - .13), .0035, BLK) for x in (-1, 1)]

# ---------------------------------------------------------------- window dressing, lamps, shelves
def dressings():
    d70 = MATS.get('drape70')
    if not d70:
        g = sf.G('drape70'); t = g.tex(f'{PAT}/drape_1970.jpg', g.map(g.uv(), (1 / .40, 1 / .40, 1)), box=False); n = g.noise(240, 3); d70 = g.done(t, .9, g.bump(n, .3, .0006), Sheen_Weight=.1); g.thin(.26)
    for s, yy in enumerate((2.24, 3.46)): cloth('drape3', .34, 1.20, d70, (.082, yy, 2.13), (0, 0, math.radians(90)), folds=4, depth=.032, seed=s + 8, years=(DONE, EIGHT))
    cloth('pelmet', 1.36, .20, d70, (.105, 2.85, 2.16), (0, 0, math.radians(90)), folds=11, depth=.016, seed=21, years=(DONE, EIGHT)); cyl('crod2', (.08, 2.08, 2.145), (.08, 3.60, 2.145), .008, WPLAS, years=(DONE, EIGHT))
    bl = mat('blind88', (.66, .55, .42), .8, bump=.2, bscale=300, **{'Subsurface Weight': .1}); box('rblind', (-.06, 2.85, 1.86), (.003, 1.08, .40), bl, 0, years=(EIGHT, BRK)); cyl('rbar', (-.06, 2.31, 1.66), (-.06, 3.39, 1.66), .008, WPLAS, years=(EIGHT, BRK))
    ln = sf.cloth('romanlinen', (.52, .48, .41), thru=.4); [cloth('roman', 1.09, .13 + .02 * k, ln, (-.035 + .012 * k, 2.85, 2.05 - .035 * k), (0, 0, math.radians(90)), folds=1, depth=.006, seed=30 + k, years=(BRK, END)) for k in range(4)]
def lamps():
    x, y = LAMP.x, LAMP.y; Y = (DONE, EIGHT); tube_ = emit('fluor', (.90, 1.0, .90), 11, 'bulb'); rb('fl_b', (2.10, y, BEAM_Z - .022), (1.24, .062, .040), WPLAS, .006)['y0'] = 0; o = [q for q in bpy.data.objects if q.name.startswith('fl_b')]; [q.__setitem__('y0', Y[0]) or q.__setitem__('y1', Y[1]) for q in o]
    cyl('fl_t', (1.50, y, BEAM_Z - .062), (2.70, y, BEAM_Z - .062), .013, tube_, seg=24, years=Y); [box('fl_e', (q, y, BEAM_Z - .058), (.022, .034, .044), WPLAS, .004, years=Y) for q in (1.492, 2.708)]; light('fluor', 'AREA', (2.10, y, BEAM_Z - .080), 58, (.88, 1.0, .88), 'bulb', 1.18, size_y=.03, years=Y)
    Y = (EIGHT, BRK); rb('sp_b', (2.10, y, BEAM_Z - .012), (.86, .055, .022), WPLAS, .006); [q.__setitem__('y0', Y[0]) or q.__setitem__('y1', Y[1]) for q in bpy.data.objects if q.name.startswith('sp_b')]; hot = emit('halogen', (1, .80, .55), 60, 'bulb')
    for k, (dx, dy, dz) in enumerate(((-.62, -.18, -1.), (.0, .62, -1.), (.45, -.35, -1.))):
        p = Vector((1.74 + .36 * k, y, BEAM_Z - .070)); v = Vector((dx, dy, dz)).normalized(); cyl('sp_h', p - v * .035, p + v * .055, .030, WPLAS, r2=.038, years=Y); cyl('sp_g', p + v * .0545, p + v * .056, .031, hot, years=Y); cyl('sp_s', p - v * .02, (p.x, y, BEAM_Z - .02), .006, WPLAS, years=Y); l = light('spot', 'SPOT', tuple(p + v * .065), 46, (1, .82, .60), 'bulb', .03, years=Y); l.rotation_euler = v.to_track_quat('-Z', 'Y').to_euler(); l.data.spot_size = math.radians(118); l.data.spot_blend = .8
    light('spfill', 'POINT', (2.1, y, 1.95), 20, (1, .84, .64), 'bulb', .10, years=Y)
    Y = (BRK, END); shade = mat('domeout', (.030, .034, .036), .45); inn = mat('domein', (.70, .60, .42), .5)
    for px in (1.62, 2.54): cyl('pd_c', (px, y, BEAM_Z), (px, y, 1.965), .0028, BLK, years=Y); cyl('pd_r', (px, y, BEAM_Z), (px, y, BEAM_Z - .02), .045, BRASSN, years=Y); lathe('pd_o', [(.018, .12), (.030, .118), (.060, .105), (.120, .055), (.150, 0)], shade, (px, y, 1.850), seg=56, years=Y, cap=False); lathe('pd_i', [(.148, .001), (.118, .054), (.058, .103), (.0, .112)], inn, (px, y, 1.849), seg=56, years=Y, cap=False); b = lathe('pd_b', [(0, 0), (.020, .008), (.030, .028), (.026, .050), (.013, .070), (0, .072)], emit('ledbulb', (1, .84, .60), 26, 'bulb') if 'ledbulb' not in MATS else MATS['ledbulb'], (px, y, 1.862), seg=28, years=Y); b.visible_shadow = False; light('pend', 'POINT', (px, y, 1.872), 34, (1, .86, .66), 'bulb', .085, years=Y)
    Y = (BRK, END)
    box('hd_led', (1.98, 3.70, 1.193), (.80, .020, .006), LEDW, 0, years=Y); light('hood', 'AREA', (1.98, 3.72, 1.185), 5, (1, .88, .70), 'bulb', .80, size_y=.04, years=Y); light('undershelf', 'AREA', (.32, 3.86, 1.44), 2.6, (1, .88, .70), 'bulb', .50, size_y=.04, years=Y)
def shelves():
    wood = gloss('shelf63', (.66, .63, .56), .25, .03); o = rb('sh_a', (1.98, 3.50, 1.400), (1.66, .24, .036), wood, .006); o['y0'], o['y1'] = DONE, BRK; o = timber('sh_b', (1.12, 3.495, 1.335), (2.84, 3.495, 1.335), .25, .166, sf.wood('oldbeam', 'rough_wood', 1.1, (.86, .64, .44), sat=.85, val=.95, scrub=.1, grease=.12), seed=9, wane=.012); o['y0'], o['y1'] = BRK, END
def frames():
    """More faces join the soldier on the shelf."""
    for x, f, Y, tint in ((2.10 + .62, 'photo_1975.jpg', (AUTO, END), (.45, .30, .16)), (1.40, 'photo_2012.jpg', (BRK, END), (.55, .55, .52))):
        for o in prop('standing_picture_frame_02', (x, 3.475, 1.418), math.radians(-86 if x > 2 else -96), .165, years=Y, tint=tint):
            k = [i for i, q in enumerate(o.data.materials) if q and ('artwork' in q.name or 'glass' in q.name)]
            if k:
                o.data = o.data.copy(); me = o.data; m = picmat('ph_' + f, f, .35); [me.materials.__setitem__(i, m) for i in k]; F = [q for q in me.polygons if q.material_index in k]; V = [me.vertices[i].co for q in F for i in q.vertices]; a, b, c, d = min(v.y for v in V), max(v.y for v in V), min(v.z for v in V), max(v.z for v in V); uv = me.uv_layers.active.data
                for q in F:
                    for l in q.loop_indices: v = me.vertices[me.loops[l].vertex_index].co; uv[l].uv = (.2 + .6 * (v.y - a) / (b - a), (v.z - c) / (d - c))
def wallcup(Y, style):
    """Cupboards over the corner."""
    if style == 'flat67': placed(at(.60, 3.70, 1.52), Y, lambda: (rb('wc_b', (0, .15, .28), (1.12, .30, .56), LAM67, .004, 2), [rb('wc_d', (s * .275, -.008 - .009 * (s > 0), .28), (.56, .010, .52), (LAM67B, LAM67)[s > 0], .003, 2) for s in (-1, 1)], [lathe('wc_g', [(.010, 0), (.016, .001), (.016, .004), (0, .002)], CHROME, (s * .06, -.022, .28), rot=(math.radians(90), 0, 0), seg=20) for s in (-1, 1)]))
    elif style == 'oak88': placed(at(.02, 3.70, 1.46), Y, lambda: (box('wc_b', (.285, .15, .32), (.57, .30, .64), LAM88, .002), front(.1425, .32, .285, .64, 'oak88'), front(.4275, .32, .285, .64, 'oak88'), rb('wc_c', (.285, .13, .655), (.60, .33, .030), OAK88, .008)))
def shelf13(Y):
    """Open oak shelves with what is left of the old plates."""
    for k, z in enumerate((1.46, 1.80)): rb('os_b', (.30, 3.885, z), (.56, .22, .030), OAKN, .003, years=None).__setitem__('y0', Y[0]) if False else placed(Matrix(), Y, lambda: rb('os_b', (.30, 3.885, z), (.56, .22, .030), OAKN, .003))
    pl = lambda x, z, r, m: lathe('os_p', [(0, .004), (r * .55, .004), (r * .62, .010), (r, .022), (r, .025), (r * .60, .014), (0, .008)], m, (x, 3.955, z + r + .008), rot=(math.radians(78), 0, 0), seg=44, years=Y)
    pl(.13, 1.475, .105, R.BLUEWARE); pl(.36, 1.475, .105, R.BLUEWARE); st = mat('stonew2', (.40, .42, .40), .5, vary=.2, bump=.1, bscale=60)
    for i in range(4): lathe('os_c', [(0, 0), (.030, 0), (.038, .006), (.040, .075), (.037, .076), (.034, .008), (0, .006)], st if i % 2 else WHITE, (.10 + i * .105, 3.86, 1.815), seg=30, years=Y)
    lathe('os_j', [(0, 0), (.045, 0), (.052, .02), (.052, .13), (.040, .15), (.040, .165), (.036, .165), (.036, .15), (0, .15)], CLEAR, (.50, 3.88, 1.815), seg=32, years=Y); lathe('os_jf', [(0, .004), (.048, .004), (.048, .10), (0, .11)], mat('oats', (.55, .42, .24), .95, bump=1.2, bscale=240, vary=.2), (.50, 3.88, 1.815), seg=28, years=Y)

# ---------------------------------------------------------------- the house, year by year
def war():
    tp = mat('gumtape', (.36, .27, .15), .8, bump=.2, bscale=90); Y = (WAR, 1945.6)
    for s, (z0, z1, x) in enumerate(((WZ0, (WZ0 + WZ1) / 2 + .02, -.182), ((WZ0 + WZ1) / 2 - .02, WZ1, -.222))):
        for k in range(3):
            a, b = WY0 + .05 + k * .348, WY0 + .05 + k * .348 + .306; m0, m1 = z0 + .05, z1 - .05; L = math.hypot(b - a, m1 - m0); t = math.atan2(m1 - m0, b - a); [box('tape', (x, (a + b) / 2, (m0 + m1) / 2), (.0015, L, .024), tp, 0, (q * t, 0, 0), years=Y) for q in (1, -1)]
    bk = mat('blackout', (.012, .012, .014), .96, bump=.4, bscale=260); [cloth('blackout', .26, 1.24, bk, (.060, yy, 2.13), (0, 0, math.radians(90)), folds=3.2, depth=.034, seed=s + 40, years=Y) for s, yy in enumerate((2.12, 3.60))]; bx = mat('gasbox', (.30, .20, .11), .9, bump=.3, bscale=80); box('gasmask', (4.12, 3.90, 1.34), (.17, .14, .17), bx, .004, years=Y); tube('gasstr', [(4.05, 3.90, 1.42), (4.10, 3.93, 1.72), (4.14, 3.93, 1.73), (4.19, 3.90, 1.42)], .0035, R.TOWEL, Y)
def build():
    global LAM67, LAM67B, LAM88, OAK88, SHAKER, SHAKER2, WHITE
    n0 = set(bpy.data.objects); retire(); stuff(); LAM67, LAM67B = gloss('lam67', (.66, .64, .58), .24, .05), gloss('lam67b', (.56, .235, .055), .24, .05); LAM88 = gloss('lam88', (.60, .52, .40), .34, .05); OAK88 = sf.wood('oak88', 'oak_veneer_01', .5, (1., .62, .34), sat=1., val=.72, scrub=.05, grease=.25, rot=(0, 0, math.pi / 2)); SHAKER = emulsion('shaker', (.040, .072, .078), .42, .3, bumps=.03); SHAKER2 = mat('rangeink', (.022, .030, .033), .22, **{'Coat Weight': .4}); WHITE = R.WHITEWARE
    war()
    for o in bpy.data.objects:
        if o.name.split('.')[0] == 'sill' and o.type == 'MESH' and 'later' not in o: o['y0'], o['y1'] = 0, FIT; q = o.copy(); q.data = o.data.copy(); q['y0'], q['y1'], q['later'] = FIT, END, 1; q.scale.x *= 1.; bpy.context.scene.collection.objects.link(q); xs = [v.co.x for v in q.data.vertices]; mx = max(xs); [setattr(v.co, 'x', v.co.x - .096) for v in q.data.vertices if v.co.x > mx - .03]
    # 1958: the range goes; its hole is tiled and holds a gas cooker
    cr = tiles('tile58', (.66, .58, .40), .108, .108, (.34, .29, .20), vary=.12, rough=.14); hearth((GASC, DONE), cr); placed(at(1.98, 3.665), (GASC, EIGHT), cooker, 0)
    # 1963: walls boarded flat, papered and painted; vinyl; strip light
    wt = gloss('gloss63', (.66, .63, .55), .20, .035); walls((DONE, AUTO), emulsion('emul63', (.60, .50, .33)), printed('pap70', 'wall_1970.jpg', .53, .53, rough=.55), tiles('tile67', (.64, .60, .50), .108, .108, (.36, .32, .25), other=(.60, .25, .06), share=.16), wt); cw = emulsion('ceil63', (.62, .58, .48), dirt=.5); recolour(('ceil', 'joist', 'beam'), (DONE, BRK), cw)
    o = box('fl63', (W / 2, 2.2, .006), (W, 3.60, .008), printed('vin63', 'vinyl_1963.jpg', .60, .60, 'floor', .30, .4, .45), .002, years=(DONE, EIGHT)); o['floor'] = 1; utility((DONE, BRK), painted_brick('utilw', (.58, .57, .49)), MATS['vin63']); placed(at(WASH_AT[0] - .02, WASH_AT[1] + .10, 0, 4), (DONE, AUTO), twintub, True); lamps(); dressings(); shelves(); placed(Matrix(), (DONE, EIGHT), clockface, None, 0); placed(Matrix(), (EIGHT, BRK), clockface, None, 1); placed(Matrix(), (BRK, END), clockface, None, 2)
    # 1967: fitted sink with hot water, refrigerator, laminate table
    def fit(style, top, Y, tap):
        def go():
            fr = [(.44, 'door'), (.44, 'dd'), (.44, 'dd'), (.58, 'gap')] if style != 'shaker' else [(.60, 'door'), (.36, 'drawers'), (.40, 'door'), (.54, 'gap')]; run(1.90, fr, style, top, sinkx=(.50, .94)); bowl(.50, .94, m=WHITE if style == 'shaker' else None)
            if tap == 0: pillar(.66, .485, TOP, 'h'); pillar(.78, .485, TOP, 'c')
            elif tap == 1: mixer(.72, .485, TOP, 0)
            else: mixer(.72, .485, TOP, 1)
            if style != 'shaker': rb('u_drain', (.26, .27, TOP + .003), (.46, .44, .006), STAIN, .003, 2); [box('u_rib', (.26, .10 + k * .038, TOP + .007), (.40, .008, .003), STAIN, .001) for k in range(10)]
        placed(at(.555, RUN_Y, 0, 90), Y, go)
    fit('flat67', fleck('work67', (.62, .57, .46), (.42, .36, .26)), (FIT, EIGHT), 0); placed(at(.895, 3.700), (FIT, EIGHT), fridge, 0); wallcup((FIT, EIGHT), 'flat67'); table67()
    placed(CHAIR, (FIT, OAKT), chair67, tag='chair'); placed(CHAIR, (OAKT, 2020), chair01, tag='chair'); placed(CHAIR26, (2020, END), chair01, tag='chair26')
    placed(Matrix(), (FIT, EIGHT), lambda: (ekettle((.32, 3.50, TOP), 0, -.6), radio70((.27, 3.80, TOP), .5))); tb = lambda Y, k: placed(at(*TV_AT, 0, 4), Y, tv, k); tb((TELE, FIT), 0); tb((FIT, 1976), 1); tb((1976, EIGHT), 2); placed(at(3.000, 3.735, 0, 4), (OAKT, BRK), pc)                    # by then more homes had colour than not
    # 1978: water-heated radiator, automatic, brown gives way to beige
    walls((AUTO, EIGHT), emulsion('emul78', (.56, .45, .30), tex='plastered_wall_04', tile=.8, bumps=.7), emulsion('emul78b', (.40, .24, .12), tex='plastered_wall_04', tile=.8, bumps=.7), MATS['tile67'], wt); placed(at(4.32, 3.965), (AUTO, BRK), panelrad); placed(at(1.31, 3.40, 0, 9), (GASC, AUTO), barfire); light('barl', 'AREA', (1.33, 3.33, .20), 2.6, (1, .30, .07), 'bulb', .30, rot=(math.radians(-78), 0, math.radians(9)), size_y=.16, years=(GASC, AUTO)); tube('bf_w', [(1.12, 3.45, .09), (1.05, 3.52, .012), (.98, 3.80, .010), (.96, 3.96, .05)], .0036, BLK, (GASC, AUTO)); placed(at(*WASH_AT, 0), (AUTO, BRK), washer, 0)
    # 1988: cream and oak
    mg = emulsion('magnolia', (.64, .56, .44)); walls((EIGHT, BRK), mg, mg, tiles('tile88', (.60, .50, .38), .152, .152, (.44, .37, .28), other=(.52, .36, .26), share=.10), gloss('gloss88', (.68, .66, .60), .20, .03)); bd = printed('bord88', 'border_1988.jpg', .53, .132, rough=.6)
    for n, a, b, y in (('a', 0, BX0, D), ('b', BX0, BX1, BY), ('c', BX1, W, D)): ry('bord', a, b, 2.178, 2.31, y - .004, bd, (EIGHT, OAKT))
    fit('oak88', fleck('work88', (.50, .40, .28), (.34, .25, .16), dens=.60), (EIGHT, BRK), 1); placed(at(1.98, 3.665), (EIGHT, BRK), cooker, 1); placed(at(.895, 3.700), (EIGHT, BRK), fridge, 1); wallcup((EIGHT, BRK), 'oak88'); placed(at(.30, 3.745, TOP, 14), (EIGHT, BRK), microwave, WPLAS, WPLAS); o = box('fl88', (W / 2, 2.2, .006), (W, 3.60, .008), printed('vin88', 'vinyl_1988.jpg', .60, .60, 'floor', .34, .4, .35), .002, years=(EIGHT, BRK)); o['floor'] = 1; placed(Matrix(), (EIGHT, BRK), lambda: ekettle((.33, 3.46, TOP), 1, -.6)); table01()
    # 2013: back to brick and oak, inky units, warm light
    wh = emulsion('white13', (.70, .685, .65)); walls((BRK, END), wh, brickface(), tiles('metro', (.70, .69, .66), .150, .075, (.46, .45, .43), off=.5, vary=.05, rough=.08), gloss('gloss13', (.70, .69, .66), .24, .012), .12); bm_ = sf.wood('beamoak', 'rough_wood', 1.3, (.92, .70, .49), sat=.80, val=1.0, scrub=.1, grease=.08, rot=(0, 0, 0)); recolour(('joist', 'beam'), (BRK, END), bm_); recolour(('ceil',), (BRK, END), wh); o = box('fl13', (W / 2, 2.2, .006), (W, 3.60, .008), planks('oakfl', 'oak_wood_planks' if False else 'oak_veneer_01', .9, (1.0, .82, .60), .75, .62), .002, years=(BRK, END)); o['floor'] = 1; utility((BRK, END), painted_brick('utilw13', (.62, .61, .585)), tiles('ufl13', (.30, .30, .29), .30, .30, (.18, .18, .17), rough=.4))
    fit('shaker', fleck('quartz', (.64, .63, .60), (.50, .49, .46), .16, .66), (BRK, END), 2); placed(at(1.98, 3.665), (BRK, HOBE), cooker, 3, w=.90); placed(at(1.98, 3.665), (HOBE, END), cooker, 2, w=.90); placed(at(.880, 3.690), (BRK, END), fridge, 2); shelf13((BRK, END)); placed(at(*WASH_AT, 0), (BRK, END), washer, 1); placed(at(WASH_AT[0] - .60, WASH_AT[1]), (BRK, END), washer, 1); rb_ = lambda: rb('u_wtop', (3.42, 5.02, .872), (1.26, .60, .036), OAKN, .004); placed(Matrix(), (BRK, END), rb_); placed(at(4.32, 3.955), (BRK, END), radiator, .40, .60); placed(Matrix(), (BRK, END), lambda: (ekettle((.17, 3.50, TOP), 2, -.6), toaster((.33, 3.80, TOP), STAIN, .3))); placed(at(.180, 2.265, TOP, 52), (2017, END), coffee)              # by 2016 about three in ten had one; most still drank instant
    frames(); coats(); skyviews(); extras(); lived(); lock(); pantry(); future()
    for o in bpy.data.objects:
        if o.name.split('.')[0] in ('w_br', 'w_bl', 'w_brr') and o.get('y0') == DONE: pass
def lock():
    """The two winters when nobody went out: a child's rainbow in the window, masks on the pegs, parcels, a third chair at the table."""
    Y = (2020.25, 2022.6); placed(at(-.150, 2.640, 1.245, 90), Y, card, 'rnb', (0, 0, 0), .40, .28, picmat('rnbm', 'rainbow_2020.jpg', .8, .10)); tp = mat('rnbt', (.50, .52, .50), .5); [placed(at(-.148, 2.640 + sx * .185, 1.245 + sz * .128, 90), Y, box, 'rnbs', (0, 0, 0), (.05, .001, .018), tp, 0, (0, sx * sz * .8, 0)) for sx in (-1, 1) for sz in (-1, 1)]
    mk, lp = sf.garment('maskc', (.27, .45, .58), .05, thru=.1, crumple=.2, weave=.5), mat('maskl', (.62, .64, .64), .8)
    for x, z, a in ((4.215, 1.560, 10), (4.430, 1.520, -6)):
        def go(z=z):
            n, r_ = 14, 9; V = [((-.5 + i / n) * .172, -.030 * math.cos(math.pi * (-.5 + i / n)) - .004 * math.cos(6 * math.pi * j / r_), (-.5 + j / r_) * .088 * (1 - .10 * abs(-1 + 2 * i / n))) for j in range(r_ + 1) for i in range(n + 1)]; me = bpy.data.meshes.new('mask'); me.from_pydata(V, [], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(r_) for i in range(n)]); o = obj('mask', me, mk, (0, 0, 0), (0, math.radians(68), 0), smooth=True); o.modifiers.new('t', 'SOLIDIFY').thickness = .0012
            for s in (-1, 1): tube('maskq', [(s * .030, -.004, .082), (s * .022, .030, .150), (0, .140, 1.752 - z), (s * .010, .020, .120), (s * -.020, -.004, .080)], .0011, lp)
        placed(at(x, 3.735, z, a), Y, go)
    cb, pt, lb = mat('cboard', (.36, .235, .125), .85, bump=.15, bscale=120, vary=.12), mat('ctape', (.42, .29, .15), .28), mat('clabel', (.68, .68, .66), .6)
    def parcel(c, s, a): placed(at(c[0], c[1], c[2], a), Y, lambda: (box('prc', (0, 0, s[2] / 2), s, cb, .004), box('prt', (0, 0, s[2] / 2), (.050, s[1] + .001, s[2] + .001), pt, 0), box('prl', (s[0] * .27, -s[1] / 2 - .0006, s[2] * .52), (s[0] * .30, .001, s[2] * .42), lb, 0)))
    parcel((2.990, 3.790, .010), (.360, .270, .230), 7); parcel((3.005, 3.800, .241), (.290, .220, .150), -9); parcel((2.985, 3.810, .392), (.210, .160, .070), 14)
    for i in range(6): lathe('lroll', [(.021, 0), (.054, 0), (.056, .006), (.056, .094), (.054, .100), (.021, .100), (.020, .05), (.021, 0)], mat('lrollm', (.70, .69, .67), .95, bump=.2, bscale=200), (3.50 + .118 * (i % 3), 4.90, .892 + .101 * (i // 3)), seg=36, years=Y)
    placed(at(.385, 1.640, 0, 86), Y, chair01, tag='chair21')
    placed(at(3.04, 3.9815, 1.60), Y, card, 'cal21', (0, -.004, 0), .27, .38, picmat('cal21m', 'cal_2021.jpg', .5))
def coats():
    for (x, m, L, s), Y in (((4.24, sf.garment('coat67', (.46, .13, .05), .14, thru=0), .92, 5), (DONE, AUTO)), ((4.46, sf.garment('coat67b', (.10, .115, .14), .14, thru=0), 1.0, 6), (DONE, AUTO)), ((4.24, sf.garment('anorak', (.045, .075, .16), .12, thru=0), .80, 7), (AUTO, BRK)), ((4.26, sf.garment('parka', (.105, .115, .085), .12, thru=0), .90, 8), (BRK, END)), ((4.46, sf.garment('rainy', (.55, .37, .05), .10, thru=0), .62, 9), (BRK, END))): decor.coat(x, 3.955, 1.74, m, L=L, seed=s, years=Y)
    for Y, m in (((DONE, BRK), gloss('shelf63', (.66, .63, .56), .25, .03)), ((BRK, END), OAKN)): box('pegr', (4.35, 3.982, 1.74), (.44, .022, .07), m, .004, years=Y); [cyl('pegp', (x, 3.97, 1.735), (x, 3.915, 1.750), .0055, CHROME if Y[0] < 2000 else BRASSN, years=Y) for x in (4.24, 4.46)]
def skyviews():
    for name in ('skyline', 'skynight'):
        nt = bpy.data.materials[name].node_tree; N, L = nt.nodes, nt.links; e = next(n for n in N if n.type == 'EMISSION'); src = e.inputs[0].links[0].from_socket; f = 'skyline_{}.jpg' if name == 'skyline' else 'skyline_night_{}.jpg'
        for k, c in ((1970, [(1945, 0), (1963, 1)]), (2026, [(1990, 0), (2008, 1)])): t = img(f'{PAT}/' + f.format(k), nt); x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; L.new(year_value(nt, c).outputs[0], x.inputs[0]); L.new(src, x.inputs[6]); L.new(t.outputs[0], x.inputs[7]); src = x.outputs[2]
        L.new(src, e.inputs[0])
def extras():
    """The odds and ends that tell the decade."""
    placed(Matrix(), (DONE, EIGHT), upright, (4.25, 3.32, .085), (4.42, 3.52, 1.12))
    k = picmat('kid', 'kid_2026.jpg', .7); placed(at(.880, 3.690), (BRK, END), lambda: (card('fr_k', (.06, -.3135, 1.34), .148, .21, k, (0, .06, 0)), [lathe('fr_m', [(0, .006), (.009, .005), (.010, 0)], mat('mag' + str(i), c, .3), (.06 + dx, -.313, z), rot=(math.radians(90), 0, 0), seg=16) for i, (dx, z, c) in enumerate(((0, 1.435, (.60, .08, .05)), (-.20, 1.50, (.08, .30, .45)), (-.13, 1.56, (.75, .50, .06))))]))
    placed(at(3.16, 3.985, 1.33), (EIGHT, END), lambda: (rb('sw88', (0, -.004, 0), (.086, .010, .086), WPLAS, .004), rb('sw88r', (0, -.011, 0), (.024, .008, .042), WPLAS, .003, 3, (math.radians(5), 0, 0))))
    for o in bpy.data.objects:
        if o.name.split('.')[0] in ('sw', 'swb', 'swt'): o['y1'] = min(o.get('y1', 9999), EIGHT)
    pl = sf.G('fig'); n = pl.noise(8, 4); lf = pl.done(pl.mix(n, (.030, .075, .022), (.055, .125, .035)), .32, pl.bump(pl.noise(30, 3), .2, .002)); pl.thin(.18, (.7, 1., .35)); Y = (BRK, NEXT); rn = random.Random(6); lathe('pt', [(0, 0), (.12, 0), (.15, .02), (.165, .27), (.172, .28), (.155, .28), (.150, .24), (0, .24)], mat('ptm', (.44, .42, .39), .75, bump=.3, bscale=50, vary=.12), (4.26, 3.30, 0), seg=44, years=Y); base = Vector((4.26, 3.30, .235)); tips = []; so = mat('soil', (.030, .019, .012), .97, bump=2.2, bscale=70, vary=.5); bm = bmesh.new(); RR = [[bm.verts.new((r_ * math.cos(2 * math.pi * i / 40), r_ * math.sin(2 * math.pi * i / 40), .012 * noise.noise(Vector((r_ * 30 * math.cos(2 * math.pi * i / 40), r_ * 30 * math.sin(2 * math.pi * i / 40), 3))) + .010 * (1 - r_ / .15))) for i in range(40)] for r_ in [.002 + .1495 * k / 14 for k in range(15)]]; [bm.faces.new((A[i], A[(i + 1) % 40], B[(i + 1) % 40], B[i])) for A, B in zip(RR, RR[1:]) for i in range(40)]; obj('pts', from_bm('pts', bm), so, (4.26, 3.30, .250), years=Y, smooth=True); lathe('ptu', [(0, .0), (.165, .0), (.185, .012), (.188, .030), (.180, .030), (.176, .014), (0, .010)], mat('ptm', (.44, .42, .39), .75), (4.26, 3.30, 0), seg=44, years=Y); old = sf.G('figold'); nn = old.noise(9, 4); lf2 = old.done(old.mix(nn, (.16, .14, .020), (.085, .115, .028)), .45, old.bump(old.noise(30, 3), .3, .002)); young = sf.G('figyoung'); lf3 = young.done((.075, .19, .040), .26); young.thin(.25, (.7, 1., .35))
    for q in range(3): a = q * 2.1 + .5; pts = [base + Vector((math.cos(a) * .03 * t, math.sin(a) * .03 * t, 0)) + Vector((math.cos(a) * .10 * t * t, math.sin(a) * .10 * t * t, 1.05 * t * (1 - .12 * q))) for t in (0, .25, .5, .75, 1)]; tube('pt_s', pts, .009 - .001 * q, mat('ptst', (.12, .085, .05), .9, bump=.4, bscale=80), Y); tips.append(pts)
    for q in range(46):
        P = tips[q % 3]; t = .30 + .70 * (q / 46); f = t * 4; i = min(3, int(f)); p = P[i].lerp(P[i + 1], f - i); a = q * 2.4; top_ = q / 46; L_ = rn.uniform(.10, .27) * (1 - .35 * max(0, top_ - .85) / .15); wd = L_ * rn.uniform(.34, .47); a += rn.uniform(-.5, .5); up = rn.uniform(-.55, .35) if top_ < .35 else rn.uniform(-.1, .85); wv, tw_ = rn.uniform(0, 6), rn.uniform(-.35, .35); leaf_ = lf2 if q in (1, 4, 9) else lf3 if top_ > .88 else lf; bm = bmesh.new(); rows = []
        for j in range(9): s_ = j / 8; half = wd * math.sin(math.pi * min(1, .06 + .94 * s_) ** .75) * (.55 + .45 * s_); r_ = .05 + L_ * s_; zz = up * r_ - .9 * r_ * r_ * 2.2; rows.append([bm.verts.new((r_, u * half, zz + abs(u) * half * .30 + u * half * tw_ * s_ + .010 * abs(u) * math.sin(9 * s_ + wv + (2 if u > 0 else 0)))) for u in (-1, -.5, 0, .5, 1)])
        [bm.faces.new((A[i_], A[i_ + 1], B[i_ + 1], B[i_])) for A, B in zip(rows, rows[1:]) for i_ in range(4)]; (lambda o_: (lambda sb: (setattr(sb, 'levels', 1), setattr(sb, 'render_levels', 1)))(o_.modifiers.new('u', 'SUBSURF')))(obj('pt_l', from_bm('pt_l', bm), leaf_, p, (0, 0, a), Y, smooth=True)); d_ = Vector((math.cos(a), math.sin(a), up)) * .05; cyl('pt_p', p, p + d_, .0022, lf, years=Y, seg=8)
    dk = lambda: (rb('rv_d', (0, .03, .07), (.16, .10, .14), BLK, .02), robot())
    placed(at(2.995, 3.90), (2023, NEXT), dk)
RAIL_Y, RAIL_Z = 2.35, 2.14                                                   # the arm runs under the beam, where every lamp has hung
def drape(name, x, y, z, w, h, m, Y, back=.12, seed=1):
    """A tea towel folded over a bar that runs along x."""
    o = cloth(name, w, h, m, (x, y - .013, z + .006), (0, 0, 0), folds=1.6, depth=.010, seed=seed, years=Y); q = cloth(name, w, back, m, (x, y + .013, z + .006), (0, 0, 0), folds=1.4, depth=.004, seed=seed + 1, years=Y); cyl(name, (x - w / 2, y, z + .003), (x + w / 2, y, z + .003), .0135, m, years=Y); return o, q
def teatowel(name, base, line, period, share, cross):
    """Linen with woven stripes, a band across near the hem; washed until it is soft."""
    g = sf.G(name); X, Y_, Z = g.xyz(); st = g.m('LESS_THAN', g.m('FRACT', g.m('ADD', g.m('DIVIDE', X, period), 40.3)), share); bd = g.m('LESS_THAN', g.m('ABSOLUTE', g.m('ADD', Z, -.372)), .009); k = g.m('MULTIPLY', g.m('MAXIMUM', st, bd), .85); n = g.noise(6, 4); c = g.mix(k, base, line); return g.done(g.hsv(c, 1., g.m('ADD', .90, g.m('MULTIPLY', n, .2))), .95, g.bump(g.noise(700, 2), .35, .0006, g.bump(g.noise(26, 4), .35, .003)), Sheen_Weight=.2)
def socket(x, y, z, rot, Y, double=False):
    w = .146 if double else .086
    placed(at(x, y, z, rot), Y, lambda: (rb('sk', (0, -.005, 0), (w, .010, .086), WPLAS, .003), [(box('sk_h', (q + dx, -.0102, dz), (.004 if dx else .005, .0012, .008), BLK, 0), rb('sk_s', (q, -.0115, .030), (.012, .005, .018), WPLAS, .002)) for q in ((-.036, .036) if double else (0,)) for dx, dz in ((-.011, -.012), (.011, -.012), (0, .010))]))
def calendar(file, w, h, x, z, Y): placed(at(x, 3.984, z), Y, lambda: (card('cal_', (0, -.004, 0), w, h, picmat('cal_' + file, file, .5)), box('cal_b', (0, -.002, 0), (w, .003, h), WPLAS, 0), cyl('cal_n', (0, 0, h / 2 - .008), (0, -.012, h / 2 - .008), .002, CHROME)))
def rackful(style):
    """What was washed and left to dry by itself on the drainer."""
    P = [(0, .003), (.062, .003), (.068, .008), (.112, .020), (.112, .023), (.066, .012), (0, .007)]; rk = mat('rackw', (.60, .57, .50), .35)
    for k in range(5): lathe('dr_p', P, (R.WHITEWARE, R.BLUEWARE)[k % 3 == 1], (.27, 2.20 + .036 * k, TOP + .012 + .100), rot=(math.radians(-76), 0, 0), seg=44)
    [cyl('dr_w', (x, 2.17, .925), (x, 2.50, .925), .0026, rk) for x in (.18, .27, .36)]; [tube('dr_w', [(x, 2.185 + .036 * k, .925), (x, 2.180 + .036 * k, 1.00), (x, 2.178 + .036 * k, 1.03)], .0022, rk) for k in range(9) for x in (.18, .36)]
    [lathe('dr_c', [(0, .078), (.024, .078), (.036, .040), (.040, 0), (.037, 0), (.033, .040), (.021, .074), (0, .074)], m, (.27 + dx, 2.425 + dy, .930), seg=30) for dx, dy, m in ((-.045, .010, style), (.050, .015, R.WHITEWARE))]
def lived():
    """What a kitchen gathers when somebody lives in it."""
    A, B, C = (DONE, EIGHT), (EIGHT, BRK), (BRK, END); g70, g88, g26 = teatowel('tt70', (.62, .57, .45), (.50, .14, .04), .052, .30, .10), teatowel('tt88', (.62, .58, .48), (.10, .22, .13), .040, .22, .08), teatowel('tt26', (.64, .62, .57), (.10, .15, .24), .078, .10, .078)
    drape('tt_a', 2.10, 3.317, .652, .23, .34, g70, A, seed=3); drape('tt_b', 1.88, 3.317, .652, .22, .36, g88, B, seed=6); drape('tt_c', 2.20, 3.315, .692, .24, .38, g26, C, seed=9)
    calendar('cal_1970.jpg', .20, .30, 3.02, 1.66, (DONE, AUTO)); calendar('cal_1989.jpg', .22, .31, 2.98, 1.62, (AUTO, BRK)); calendar('cal_2026.jpg', .27, .38, 3.04, 1.60, C)
    for x, y, z, r in ((3.14, 3.985, .25, 0), (4.585, 2.95, .25, -90)): socket(x, y, z, r, (DONE, BRK)); socket(x, y, z, r, C, True)
    socket(.014, 3.62, 1.12, 90, (FIT, BRK)); socket(.014, 3.62, 1.12, 90, C, True); sk_ = lambda p: [p, Vector(p) + Vector((-.05, .02, .004)), (.075, 3.60, TOP + .010), (.040, 3.61, TOP + .06), (.030, 3.62, 1.10)]
    for p, Y in (((.235, 3.52, TOP + .008), (FIT, EIGHT)), ((.25, 3.48, TOP + .008), B), ((.10, 3.52, TOP + .008), C)): tube('k_c', sk_(p), .0032, BLK, Y); placed(at(.014, 3.62, 1.108, 90), Y, lambda: rb('k_p', (0, -.024, 0), (.046, .030, .046), BLK, .010))
    # 1967: canisters, rack, bin, vegetables, the bread bin on the refrigerator
    Y = (FIT, EIGHT); can = gloss('canor', (.56, .20, .035), .22, .06); lab = mat('canlab', (.66, .62, .50), .5)
    for k, (r, h) in enumerate(((.050, .165), (.045, .140), (.040, .118))): placed(at(.085, 3.24 + .108 * k, TOP), Y, lambda: (lathe('cn', [(0, 0), (r, 0), (r, h), (0, h)], can, seg=44), lathe('cn_l', [(r + .002, 0), (r + .002, .018), (r - .008, .022), (.010, .024), (.012, .036), (0, .040)], R.SYCAMORE if hasattr(R, 'SYCAMORE') else OAKN, (0, 0, h), seg=44), lathe('cn_b', [(r + .0006, h * .35), (r + .0006, h * .62)], lab, seg=44, cap=False)))
    placed(Matrix(), (FIT, BRK), lambda: (rackful(can), bottle(.17, 3.12, TOP + .002, mat('wgreen', (.10, .42, .10), .25), .21), heap_cloth(.10, 2.60, TOP + .002, mat('clothy', (.58, .50, .12), .9, bump=.6, bscale=280))))
    placed(at(.90, 3.74, 1.183, 3), Y, lambda: (rb('bb', (0, 0, .085), (.36, .24, .17), WENAMEL, .030, 6), rb('bb_l', (0, 0, .176), (.365, .245, .018), can, .008), lathe('bb_k', [(0, .022), (.014, .020), (.014, .012), (.006, .008), (.006, 0)], BLK, (0, 0, .185), seg=20)))
    vegrack((DONE, BRK)); pb = lambda m, l: (lathe('pbn', [(0, .012), (.108, .012), (.112, .02), (.118, .30), (.121, .305), (.121, .315), (0, .315)], m, (0, 0, 0), seg=52), lathe('pbn_l', [(.123, 0), (.123, .012), (.100, .030), (0, .036)], l, (0, 0, .315), seg=52), rb('pbn_p', (0, -.130, .022), (.055, .045, .010), BLK, .004)); placed(at(2.445, 3.62), A, pb, WPLAS, can); placed(at(2.445, 3.62), B, pb, WPLAS, WPLAS)
    ev = mat('envel', (.66, .63, .55), .8); ev2 = mat('envel2', (.55, .44, .28), .85)
    for Y_, x in ((A, 1.835), (B, 1.835), (C, 1.80)): placed(at(x, 3.555, 1.419, 4), Y_, lambda: (box('en', (0, 0, .055), (.165, .0016, .108), ev, 0, (math.radians(-9), 0, 0)), box('en', (.022, .010, .062), (.150, .0016, .120), ev2, 0, (math.radians(-8), math.radians(3), 0))))
    # 1988: a mug tree, boards
    Y = B; placed(at(.10, 3.22, TOP), Y, lambda: (lathe('mt', [(0, 0), (.065, 0), (.065, .012), (.012, .016), (.010, .30), (.013, .31), (0, .32)], OAK88, seg=32), [placed(Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation((.062, 0, z)) @ Matrix.Rotation(math.radians(18), 4, 'Y'), None, lambda: (lathe('mt_m', [(0, 0), (.036, 0), (.039, .004), (.040, .085), (.037, .085), (.036, .008), (0, .006)], m, seg=32), tube('mt_h', [(-.038, 0, .070), (-.060, 0, .066), (-.064, 0, .042), (-.056, 0, .020), (-.038, 0, .018)], .0045, m))) for a, z, m in ((-.6, .19, R.WHITEWARE), (1.5, .16, mat('mugbr', (.18, .085, .035), .25)), (3.4, .19, mat('mugbl', (.07, .13, .24), .25)), (-2.0, .08, R.WHITEWARE))]))
    # 2013: knives, spoons, soap, boards against the wall, a plant pot's worth of clutter
    Y = C; soap = lambda x, y, m, h: placed(at(x, y, TOP + .002, 90), Y, lambda: (lathe('sp', [(0, 0), (.030, 0), (.032, .004), (.032, h - .02), (.026, h - .004), (.012, h), (.012, h + .012), (0, h + .012)], m, seg=36), cyl('sp_n', (0, 0, h + .01), (0, 0, h + .045), .0045, BLK), rb('sp_t', (0, -.012, h + .049), (.018, .048, .010), BLK, .004), box('sp_l', (0, -.0322, h * .45), (.030, .0008, h * .45), lab, 0))); soap(.075, 2.575, mat('amber', (.20, .075, .015), .12, **{'Transmission Weight': .5}), .135); soap(.080, 2.660, mat('sageb', (.30, .36, .30), .3), .120)
    placed(at(.095, 3.17, TOP + .002, 78), Y, lambda: (lathe('cr', [(0, 0), (.050, 0), (.056, .008), (.056, .140), (.052, .142), (.051, .012), (0, .012)], mat('crockw', (.60, .57, .50), .35, vary=.15, bscale=30), seg=44), [(cyl('cr_s', (.02 * math.cos(a), .02 * math.sin(a), .015), (.052 * math.cos(a), .052 * math.sin(a), .22 + .02 * (k % 3)), .0055, m), lathe('cr_h', [(0, -.030), (.014, -.022), (.022, 0), (.018, .022), (0, .030)], m, (.056 * math.cos(a), .056 * math.sin(a), .245 + .02 * (k % 3)), rot=(math.radians(90), .3 * math.cos(a), a), seg=24, scale=(1, 1, .3) if False else None or (1, 1, 1)) if k % 2 else None) for k, (a, m) in enumerate(((.4, OAKN), (1.7, STAIN), (2.9, OAKN), (4.1, BLK), (5.2, OAKN)))]))
    placed(at(.105, 3.315, TOP + .002, 70), Y, lambda: (rb('kb', (0, .01, .115), (.095, .125, .215), OAKN, .006, 3, (math.radians(-14), 0, 0)), [rb('kb_h', (-.030 + .020 * (k % 4), -.030 - .040 * (k // 4) + .012, .245 - .012 * (k // 4)), (.012, .020, .070), BLK, .004, 3, (math.radians(-14), 0, 0)) for k in range(7)]))
    [placed(at(.012 + .026 * k, 3.70 - .02 * k, TOP + .001, 90), Y, lambda: rb('cbo', (0, -.030, h / 2), (w, .018, h), m, .008, 4, (math.radians(-7), 0, 0))) for k, (w, h, m) in enumerate(((.27, .38, WALNUT), (.21, .30, OAKN)))]
    placed(at(1.66, 3.545, 1.419, -8), Y, lambda: (card('inv', (0, 0, .078), .108, .150, picmat('invite', 'card_2026.jpg', .5), (math.radians(-9), 0, 0)), box('inv_b', (0, .002, .078), (.108, .0012, .150), ev, 0, (math.radians(-9), 0, 0))))
def heap_cloth(x, y, z, m):
    """A wrung-out dishcloth."""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=36, v_segments=20, radius=1)
    for v in bm.verts: n = noise.noise(v.co * 2.1 + Vector((3, 1, 5))) + .5 * noise.noise(v.co * 5); v.co = Vector((v.co.x * .048, v.co.y * .062, max(0, v.co.z * .5 + .42) * .036)) * (1 + .35 * n)
    return obj('dcl', from_bm('dcl', bm), m, (x, y, z), smooth=True)
def vegrack(Y):
    """Three wire baskets in the dead corner beside the cooker: potatoes, onions, carrots."""
    rn = random.Random(11); wr = mat('rackw', (.60, .57, .50), .35); pot = mat('spud', (.33, .21, .10), .9, bump=.6, bscale=70, vary=.3); on = mat('onio', (.46, .22, .06), .35, vary=.3, bscale=30); ca = mat('carr', (.62, .20, .03), .6, bump=.3, bscale=60); x0, y0, w, d = 1.535, 3.66, .25, .24
    def go():
        for lv in range(3):
            z = .10 + .21 * lv; [tube('vr', [(x0 + s * w / 2, y0 - d / 2, zz), (x0 + s * w / 2, y0 + d / 2, zz)], .0026, wr) for s in (-1, 1) for zz in (z, z + .085)]; [tube('vr', [(x0 - w / 2, y0 + s * d / 2, zz), (x0 + w / 2, y0 + s * d / 2, zz)], .0026, wr) for s in (-1, 1) for zz in (z, z + .085)]; [cyl('vr', (x0 - w / 2 + w * k / 9, y0 - d / 2, z), (x0 - w / 2 + w * k / 9, y0 + d / 2, z), .0014, wr) for k in range(1, 9)]; [cyl('vr', (x0 - w / 2 + w * k / 9, y0 - d / 2, z), (x0 - w / 2 + w * k / 9, y0 - d / 2, z + .085), .0014, wr) for k in range(1, 9)]
            for k in range((9, 8, 7)[lv]):
                x, y = x0 + rn.uniform(-.085, .085), y0 + rn.uniform(-.08, .08); r = rn.uniform(.027, .038)
                if lv == 2: a = rn.uniform(-.5, .5); lathe('vg', [(0, 0), (.004, .01), (.013, .10), (.015, .128), (0, .134)], ca, (x0 - .07 * math.cos(a), y, z + .022 + .012 * (k % 3)), rot=(0, math.radians(88), a), seg=18)
                else:
                    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=14, radius=r); sd = Vector((k, lv, 2))
                    for v in bm.verts: v.co = Vector((v.co.x * (1.35 if lv == 0 else 1), v.co.y, v.co.z * .9)) * (1 + .25 * noise.noise(v.co * 22 + sd)) + (Vector((0, 0, .014 * max(0, v.co.z / r) ** 8)) if lv else Vector())
                    obj('vg', from_bm('vg', bm), pot if lv == 0 else on, (x, y, z + r * .9 + .020 * (k % 2)), (rn.uniform(-.4, .4), rn.uniform(-.4, .4), rn.uniform(0, 3)), smooth=True)
        [cyl('vr', (x0 + sx * w / 2, y0 + sy * d / 2, 0), (x0 + sx * w / 2, y0 + sy * d / 2, .64), .0035, wr) for sx in (-1, 1) for sy in (-1, 1)]
    placed(Matrix(), Y, go)
ARMY = 2035; RAIL_Y, RAIL_Z = 2.72, 2.12                                                # imagined: an arm on a rail behind the lamps, put up just before the two move in
def arm(grip, d, open_=.03, x=None, pole=(1, .35, .15)):
    """The arm with its fingers at `grip`, pointing along d. Two links hang from a carriage on the rail."""
    g = Vector(grip); d = Vector(d).normalized(); x = g.x if x is None else x; top = Vector((x, RAIL_Y, RAIL_Z)); sh = mat('armshell', (.62, .62, .60), .32, **{'Coat Weight': .3}); jt = mat('armjoint', (.055, .058, .062), .42); w = g - d * .20; a = top - Vector((0, 0, .06)); L1, L2 = .74, .70; v = w - a; L_ = min(v.length, (L1 + L2) * .995); u = v.normalized(); w = a + u * L_; c = max(-1, min(1, (L1 * L1 + L_ * L_ - L2 * L2) / (2 * L1 * L_))); pole = Vector(pole); pole = (pole - u * pole.dot(u)).normalized(); e = a + u * L1 * c + pole * L1 * math.sqrt(max(0, 1 - c * c))
    rb('ar_c', tuple(top + Vector((0, 0, .012))), (.17, .085, .055), sh, .018, 5); ball = lambda q, r: lathe('ar_j', [(r * math.sin(math.pi * k / 12), -r * math.cos(math.pi * k / 12)) for k in range(13)], jt, q, seg=32); link = lambda p, q, r0, r1: (lambda n: lathe('ar_l', [(0, .02), (r0 * .8, .022), (r0, .05), (r0 * .94, n * .5), (r1, n - .05), (r1 * .8, n - .022), (0, n - .02)], sh, p, rot=(q - p).to_track_quat('Z', 'Y').to_euler(), seg=36))((q - p).length)
    ball(a, .046); link(a, e, .040, .034); ball(e, .040); link(e, w, .034, .028); ball(w, .033); lathe('ar_w', [(0, .015), (.026, .018), (.028, .05), (.022, .085), (0, .088)], sh, w, rot=d.to_track_quat('Z', 'Y').to_euler(), seg=30); s = d.cross(Vector((0, 0, 1))); s = s.normalized() if s.length > .1 else Vector((1, 0, 0))
    ax = (e - a).cross(w - e); ax = ax.normalized() if ax.length > 1e-4 else Vector((0, 1, 0)); qa = ax.to_track_quat('Z', 'Y').to_euler(); scr = mat('armscrew', (.45, .45, .46), .25, 1)
    for q, r_ in ((a, .046), (e, .040), (w, .033)):                                      # each joint is a drum on a shaft, with a cover held by four screws
        h_ = r_ * 1.02; lathe('ar_d', [(0, -h_), (r_ * .86, -h_), (r_ * .92, -h_ + .003), (r_ * .92, h_ - .003), (r_ * .86, h_), (0, h_)], jt, q, qa, seg=40); u1 = ax.orthogonal().normalized(); u2 = ax.cross(u1)
        for sd in (-1, 1): c_ = q + ax * sd * h_; lathe('ar_q', [(0, .0030), (r_ * .62, .0030), (r_ * .70, .0006), (r_ * .70, 0)], sh, c_, (ax * sd).to_track_quat('Z', 'Y').to_euler(), seg=36); [lathe('ar_z', [(0, .0016), (.0030, .0014), (.0034, 0)], scr, c_ + ax * sd * .0028 + (u1 * math.cos(z_) + u2 * math.sin(z_)) * r_ * .48, (ax * sd).to_track_quat('Z', 'Y').to_euler(), seg=12) for z_ in (.78, 2.35, 3.93, 5.5)]
    for p, q, r0, r1 in ((a, e, .040, .034), (e, w, .034, .028)):                        # where the two halves of the shell meet, and a flat cover along the side
        v_ = (q - p); n = v_.length; v_.normalize(); rr = v_.to_track_quat('Z', 'Y').to_euler(); [lathe('ar_s', [(R_ * 1.004, -.0012), (R_ * 1.008, 0), (R_ * 1.004, .0012)], jt, p + v_ * n * f_, rr, seg=36, cap=False) for f_, R_ in ((.16, r0 * .985), (.84, r1 * 1.01))]; Mx = Matrix((ax.cross(v_).normalized(), ax, v_)).transposed().to_euler()
        for sd in (-1, 1): rb('ar_p', tuple(p + v_ * n * .5 + ax * sd * (r0 + r1) / 2 * .955), (.020, .007, n * .46), jt if sd > 0 else sh, .003, 3, Mx)
    side = ax if ax.y < 0 else -ax; k1, k2 = a + side * .058, e + side * .052; out_ = ((e - a).normalized() - (w - e).normalized()); out_ = out_.normalized() if out_.length > .01 else Vector((0, 0, 1)); pipe('ar_k', [top + side * .030, k1 + (e - a) * .06, k1.lerp(k2, .5) + side * .002, k2 - (e - a) * .10 + out_ * .012, k2 + out_ * .040 + side * .010, k2 + (w - e) * .12 + out_ * .010, (e + w) / 2 + side * .036, w - (w - e) * .10 + side * .034], .0045, jt); [rb('ar_b', tuple(q), (.018, .018, .010), jt, .003, 3, rr) for q in (a.lerp(e, .5) + side * .046, e.lerp(w, .5) + side * .036)]
    [lathe('ar_v', [(0, -.006), (.013, -.006), (.015, -.003), (.015, .003), (.013, .006), (0, .006)], RUBBER, top + Vector((dx, sy * .036, .036)), rot=(math.radians(90), 0, 0), seg=22) for dx in (-.055, .055) for sy in (-1, 1)]; box('ar_o', tuple(top + Vector((0, -.0432, .012))), (.030, .0012, .004), LEDS, 0); lathe('ar_i', [(0, .003), (.0065, .003), (.0085, 0)], BLKGLASS, w + d * .030 + ax * .0275, ax.to_track_quat('Z', 'Y').to_euler(), seg=20)
    rb('ar_m', tuple(w + d * .088), (.058, .030, .022), jt, .006, 3, Matrix((s, d.cross(s), d)).transposed().to_euler()); pad = mat('armpad', (.50, .20, .05), .75, bump=.4, bscale=200)
    for k in (-1, 1): p0 = w + d * .092 + s * k * .018; p1 = w + d * .134 + s * k * (.028 + open_ * .5); p2 = g + s * k * (.010 + open_ * .5); pipe('ar_f', [p0, p1, p1.lerp(p2, .5), p2], .0066, jt); [lathe('ar_n', [(0, -.009), (.0085, -.009), (.0085, .009), (0, .009)], sh, q, d.cross(s).to_track_quat('Z', 'Y').to_euler(), seg=18) for q in (p0, p1)]; rb('ar_t', tuple(p2 - s * k * .0045 - d * .006), (.0050, .018, .034), pad, .0022, 3, Matrix((s, d.cross(s), d)).transposed().to_euler())
    return top
def chef(ph=0.):
    """A pan on the hob and nobody at it: the arm goes round with the spoon. ph 0..1 is once round."""
    w = 2 * math.pi * ph; c = Vector((2.25, 3.53, .9045)); a = 3.05; d = Vector((math.cos(a), math.sin(a), 0)); lathe('fpan', [(0, 0), (.105, 0), (.118, .006), (.140, .046), (.143, .046), (.120, .004), (0, .004)], mat('nonst', (.018, .018, .02), .35), tuple(c), seg=56); cyl('fpanh', c + d * .135 + Vector((0, 0, .040)), c + d * .325 + Vector((0, 0, .072)), .0105, BLK)
    b = c + Vector((.055 * math.cos(w), .050 * math.sin(w), .020)); h = Vector((c.x - .02 + .046 * math.cos(w), c.y - .11 + .038 * math.sin(w), c.z + .235)); u = (h - b).normalized(); cyl('spoon', b, h + u * .035, .0068, OAKN); r = random.Random(4); veg = [mat('vg' + str(k), q, .5) for k, q in enumerate(((.50, .06, .02), (.58, .36, .03), (.10, .26, .03), (.55, .44, .28)))]
    for _ in range(44): q, rr, k, z = r.uniform(0, 6.28), .095 * math.sqrt(r.random()), r.randrange(4), r.uniform(0, 3); box('vgb', (c.x + math.cos(q + .35 * math.sin(w + q)) * rr, c.y + math.sin(q + .35 * math.sin(w + q)) * rr, c.z + .014 + .004 * math.sin(w + z)), (.017, .013, .009), veg[k], .002, (z, z * 1.3, z * .7))
    arm(tuple(h), (-.34, .52, -.78), .004, x=2.86 + .030 * math.cos(w - .5), pole=(1, -.25, .30))
def parked():
    """Folded up under the rail, between the lamps, out of everybody's way."""
    q = [float(v) for v in os.environ.get('PK', '2.494,1.79,4,2.30,-1,0').split(',')]; arm((q[0], RAIL_Y - .02, q[1]), (q[2], 0, -1), x=q[3], pole=(q[4], 0, q[5]))
def rail():
    rb('rl', (2.06, RAIL_Y, RAIL_Z + .055), (2.10, .050, .030), WPLAS, .006); [rb('rl_c', (2.06 + s * 1.056, RAIL_Y, RAIL_Z + .055), (.014, .058, .038), GREYP, .004, 3) for s in (-1, 1)]; [box('rl_g', (2.06, RAIL_Y + s * .0253, RAIL_Z + .052), (2.07, .0012, .006), BLK, 0) for s in (-1, 1)]; [(cyl('rl_r', (x, RAIL_Y, RAIL_Z + .07), (x, RAIL_Y, H), .007, GREYP), rb('rl_h', (x, RAIL_Y, RAIL_Z + .078), (.05, .034, .020), GREYP, .003, 3)) for x in (1.14, 2.06, 2.98)]
def future():
    """2036, imagined: two robots live here. Between jobs they stand on their pads; the little round sweeper has gone, there is no more need of it."""
    import bots
    placed(Matrix(), (ARMY, END), rail); placed(Matrix(), (ARMY, END), parked, tag='arm')
    for w in ('C', 'G'): placed(Matrix(), (NEXT, END), bots.pad_, w); placed(Matrix(), (NEXT, END), bots.rest, w, tag='bots')
def robot():
    lathe('rv_b', [(0, .012), (.150, .012), (.166, .022), (.170, .040), (.168, .072), (.158, .084), (.05, .086), (0, .086)], BLK, (0, -.10, 0), seg=64); lathe('rv_t', [(0, .010), (.040, .010), (.046, .004), (.046, 0)], GREYP, (0, -.08, .086), seg=40); box('rv_l', (0, -.19, .0862), (.030, .004, .001), LEDS, 0)
