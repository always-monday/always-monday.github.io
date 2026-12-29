"""The wash, dropped by a cloth solver once and kept: what hangs on the airer, the heap in the basket, the piece on the ironing table.
blender -b --factory-startup -P linen.py [-- name ...]      writes assets/linen.blend; garments are cut from flat patterns, stripes follow the cut"""
import sys, os, math, random, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import bpy, bmesh, numpy as np; from mathutils import Vector, Matrix, noise
HERE = os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; BAR = 2.11; keep = []
def add(name, me): o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
def solid(name, V, F, thick=.004, fr=20): me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); o = add(name, me); o.modifiers.new('c', 'COLLISION'); o.collision.thickness_outer = thick; o.collision.cloth_friction = fr; o.collision.thickness_inner = .02; o.collision.use_culling = False; o.collision.use_normal = False; return o
def rod(y, x0=.9, x1=3.0, r=.010, n=14): return solid('rod', [(x, y + r * math.cos(2 * math.pi * i / n), BAR + r * math.sin(2 * math.pi * i / n)) for x in (x0, x1) for i in range(n)], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)])
def cut(inside, bx, by, res, layers=1, gap=.006, open_=None):
    """Cut a pattern (inside(x, y) true) out of a grid; two layers are sewn along the edge unless open_(x, y)."""
    nx, ny = round((bx[1] - bx[0]) / res), round((by[1] - by[0]) / res); X = lambda i: bx[0] + i * res; Y = lambda j: by[0] + j * res; cells = {(i, j) for i in range(nx) for j in range(ny) if inside(X(i + .5), Y(j + .5))}; V, F, idx = [], [], {}
    def vid(i, j, l):
        if (i, j, l) not in idx: idx[(i, j, l)] = len(V); V.append((X(i), Y(j), l * gap))
        return idx[(i, j, l)]
    for i, j in sorted(cells):
        for l in range(layers): q = [vid(i, j, l), vid(i + 1, j, l), vid(i + 1, j + 1, l), vid(i, j + 1, l)]; F.append(q if l else q[::-1])
    inv = {v: k for k, v in idx.items()}; edge = {}
    for i, j in cells:
        for (di, dj), (a, b) in (((-1, 0), ((0, 0), (0, 1))), ((1, 0), ((1, 1), (1, 0))), ((0, -1), ((1, 0), (0, 0))), ((0, 1), ((0, 1), (1, 1)))):
            if (i + di, j + dj) not in cells: u, v = (i + a[0], j + a[1]), (i + b[0], j + b[1]); edge.setdefault(u, set()).add(v); edge.setdefault(v, set()).add(u)
    pt = {k[:2]: Vector((X(k[0]), Y(k[1]))) for k in idx}; near = {k: [n for n in ((k[0] + 1, k[1]), (k[0] - 1, k[1]), (k[0], k[1] + 1), (k[0], k[1] - 1)) if n in pt] for k in pt}; corner = {k for k, n in edge.items() if len(cells) == nx * ny and k in ((0, 0), (nx, 0), (0, ny), (nx, ny))}
    for _ in range(14): pt = {k: (p * .4 + sum((pt[n] for n in edge[k]), Vector((0, 0))) / len(edge[k]) * .6) if k in edge and k not in corner else p for k, p in pt.items()}
    for _ in range(8): pt = {k: p if k in edge else p * .4 + sum((pt[n] for n in near[k]), Vector((0, 0))) / len(near[k]) * .6 for k, p in pt.items()}
    V = [(*pt[inv[n][:2]], V[n][2]) for n in range(len(V))]
    if layers == 2:
        for i, j in sorted(cells):
            for (di, dj), (a, b) in (((-1, 0), ((0, 0), (0, 1))), ((1, 0), ((1, 1), (1, 0))), ((0, -1), ((1, 0), (0, 0))), ((0, 1), ((0, 1), (1, 1)))):
                if (i + di, j + dj) in cells or (open_ and open_(X(i + .5), Y(j + .5), di, dj)): continue
                F.append([vid(i + a[0], j + a[1], 0), vid(i + b[0], j + b[1], 0), vid(i + b[0], j + b[1], 1), vid(i + a[0], j + a[1], 1)])
    return V, F
def drop(name, V, F, rest, pin, frames, quality=6, selfc=False, mass=.18, bend=.18, damp=3.5, shrink=0, tens=12):
    t = time.time(); me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); o = add(name, me); a = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.array(rest, np.float32).ravel())
    m = o.modifiers.new('cloth', 'CLOTH'); s = m.settings; s.quality = quality; s.mass = mass; s.tension_stiffness = s.compression_stiffness = tens; s.shear_stiffness = 4; s.bending_stiffness = bend; s.air_damping = damp; s.shrink_min = shrink; c = m.collision_settings; c.distance_min = .004; c.collision_quality = 4; c.use_self_collision = selfc; c.self_distance_min = .004; c.self_friction = 12
    if pin: g = o.vertex_groups.new(name='pin'); g.add(pin, 1, 'REPLACE'); s.vertex_group_mass = 'pin'
    m.point_cache.frame_start, m.point_cache.frame_end = 1, frames; sc.frame_start, sc.frame_end = 1, frames
    for f in range(1, frames + 1): sc.frame_set(f)
    e = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); e.transform(o.matrix_world); bpy.data.objects.remove(o); q = add(name, e); q.vertex_groups.clear(); [setattr(p, 'use_smooth', True) for p in e.polygons]; keep.append(q); zs = [v.co.z for v in e.vertices]; print('LINEN', name, len(e.vertices), 'verts z', round(min(zs), 2), round(max(zs), 2), round(time.time() - t, 1), 's', flush=True); return q
def over(name, V, F, x, y, line, seed, sew=lambda x_, y_: (x_, y_), gather=.05, res=.016, fold=.004, **kw):
    """Lay a flat pattern across a rod so that pattern line y=line rests on it, then let both ends fall."""
    r = random.Random(seed); P, pin = [], []
    for k, (a, b, h) in enumerate(V):
        d = b - line; u = a * (1 - gather * (.6 + .4 * noise.noise(Vector((a * 3, seed, 0))))) ; wob = .007 * noise.noise(Vector((a * 9, seed, 4))); ang = max(-1.35, min(1.35, d / .016)); pl = fold * min(1, abs(d) / .30) * (math.sin(a * 2 * math.pi / .19 + 2.2 * noise.noise(Vector((a * 3, seed, 1))) + seed) + .5 * noise.noise(Vector((a * 14, d * 2, seed)))); P.append((x + u, y + math.copysign(1, d) * pl * .835 + (.0145 + h) * math.sin(ang) + (d - math.copysign(.0216, d) if abs(d) > .0216 else 0) * .55 * 1, BAR + (.0145 + h) * math.cos(ang) - (abs(d) - .0216 if abs(d) > .0216 else 0) * .835 + pl * .55 + .004 * noise.noise(Vector((a * 8, d * 8, seed)))))
        if abs(d) < res * .75: pin.append(k)
    return drop(name, P, F, [(*sew(a, b), 0) for a, b, h in V], pin, **kw)
def shirt_cut(body=.27, length=.78, slv=.155, slen=.50, res=.0165):
    """A working man's collarless shirt laid flat: tail at y=0, shoulders at the top, arms out."""
    top = length; ins = lambda x, y: (abs(x) < body - .015 * math.sin(math.pi * y / length) and (y > .05 * (abs(x) / body) ** 3) and y < top - .05 * max(0, (abs(x) - .07) / (body - .07)) and not (abs(x) < .075 and y > top - .035 + (x / .075) ** 2 * .035)) or (body - .02 <= abs(x) < body + slen and abs(y - (top - .05 - slv / 2 - (abs(x) - body) * .16)) < slv / 2 * (1 - .32 * (abs(x) - body) / slen))
    op = lambda x, y, di, dj: (y < .08 and dj == -1 and abs(x) < body) or (abs(x) > body + slen - .03 and di != 0) or (abs(x) < .09 and y > top - .06 and dj == 1); V, F = cut(ins, (-body - slen, body + slen), (0, length), res, 2, .010, op); return V, F, lambda x, y: (x, y) if abs(x) < body else (y, abs(x))
def oblong(w, l, res=.016): return cut(lambda x, y: True, (-w / 2, w / 2), (0, l), res)
def stocking(res=.012): return cut(lambda x, y: (abs(x) < .045 and y > .06) or (-.045 < x < .15 - .5 * max(0, y - .05) and y <= .085), (-.045, .15), (0, .56), res, 2, .006, lambda x, y, di, dj: dj == 1 and y > .5)
def hang(era):
    Y = (2.80, 2.91, 3.02, 3.13); rods = [rod(y) for y in Y]; k = 0; S_ = dict(frames=70, selfc=True, bend=.12)
    def one(tag, pat, x, y, line, seed, **kw): nonlocal k; V, F, *s = pat; over(f'{era}_{tag}_{k}', V, F, x, y, line, seed, *(s or []), **kw); k += 1
    if era == 'h00':
        one('W1', oblong(.92, 1.22), 1.50, Y[3], .60, 2, frames=60, gather=.10, fold=.024); one('W2', oblong(.86, 1.10), 2.44, Y[2], .56, 5, frames=60, gather=.10, fold=.024); one('ST', shirt_cut(), 1.40, Y[0], .30, 3, **S_); one('W1', oblong(.50, .92), 1.98, Y[1], .44, 8, frames=60, gather=.06, fold=.013); one('BL', shirt_cut(.255, .74), 2.56, Y[0], .28, 6, **S_)
        for i, x in enumerate((1.93, 2.06)): one('RD' if i else 'W2', stocking(), x, Y[0], .46, 11 + i, gather=0, res=.012, **S_)
    else:
        one('W1', oblong(.88, 1.10), 1.47, Y[3], .54, 3, frames=60, gather=.10, fold=.024); one('TG', oblong(.46, .96, .014), 2.02, Y[2], .46, 5, frames=60, gather=.06, fold=.013); one('W1', shirt_cut(), 2.50, Y[1], .30, 4, **S_); one('SB', shirt_cut(.25, .72), 1.80, Y[0], .28, 7, **S_)
    [bpy.data.objects.remove(o) for o in rods]
def heap(name, seed, pieces, rx=.228, ry=.165, h=.15):
    """A basketful: a sheet let fall over lumps of other washing, its corners spilling across the rim. z = 0 is the rim."""
    n, mm = 56, 26; V = []; off = Vector((seed * 3.7, seed, 0))
    for j in range(mm + 1):
        t = j / mm * 1.10
        for i in range(n):
            a = 2 * math.pi * i / n; q = Vector((math.cos(a) * t, math.sin(a) * t, 0)); lump = max(noise.noise(q * 2.1 + off), noise.noise(q * 2.1 + off + Vector((5, 5, 0)))); z = -.02 + h * max(0, 1 - t ** 2) ** .8 * (.45 + 1.25 * lump) if t < 1 else .012 * (1 - (t - 1) / .1) - .05 * ((t - 1) / .1) ** 2; V.append((rx * q.x, ry * q.y, z))
    b = solid('mound', V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(mm) for i in range(n)], .004, 18); w, l, k = .86, .74, .70; V, F = oblong(w, l, .0145); ang = .35 + seed; P = []
    for x, y, _h in V: X, Y = x * k, (y - l / 2) * k; q = Vector((x * 7, y * 7, seed)); X += .035 * noise.noise(q * .9); Y += .035 * noise.noise(q * .9 + Vector((4, 4, 0))); P.append((X * math.cos(ang) - Y * math.sin(ang), (X * math.sin(ang) + Y * math.cos(ang)) * .86, h + .10 + .045 * noise.noise(q * 1.1) + .020 * noise.noise(q * 2.4)))
    drop(name, P, F, V, None, 80, quality=8, selfc=True, mass=.30, bend=.10, damp=2.0, tens=10); bpy.data.objects.remove(b)
def ironing():
    """A shirt-length of cotton on the blanketed table, near edge hanging. Local to the table: x along, y across, 0 = table top."""
    T = solid('top', [(x, y, z) for z in (-.03, .013) for x, y in ((-.62, -.36), (.62, -.36), (.62, .36), (-.62, .36))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], .003, 40); V, F = oblong(.62, .94, .015); drop('iron_cloth', [(x - .06 + .006 * noise.noise(Vector((y * 5, 2, 0))), y - .74, .024 + .010 * noise.noise(Vector((x * 5, y * 5, 3))) + (.012 * noise.noise(Vector((x * 11, y * 9, 7))) if y < .42 else 0)) for x, y, h in V], F, V, [i for i, (x, y, h) in enumerate(V) if y > .90], 70, bend=.25, damp=2.5); bpy.data.objects.remove(T)
def damp():
    """A pillowcase just sprinkled, thrown on the bare table to be folded: still creased from the line, one end over the edge."""
    T = solid('top', [(x, y, z) for z in (-.03, 0) for x, y in ((-.62, -.36), (.62, -.36), (.62, .36), (-.62, .36))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], .003, 30); V, F = cut(lambda x, y: True, (-.27, .27), (0, .80), .0145, 2, .012, lambda x, y, di, dj: dj == 1); P = []
    for x, y, h in V: q = Vector((x * 5, y * 5, 2.7)); r = 1 - abs(noise.noise(q * 1.1)); P.append((x * .93 + .012 * noise.noise(q * 1.3), y * .95 - .49 + .012 * noise.noise(q * 1.2 + Vector((5, 0, 0))), .030 + h + .060 * max(0, r - .62) + .012 * noise.noise(q * 3)))
    drop('damp_case', P, F, V, None, 60, quality=8, selfc=True, mass=.22, bend=.05, damp=2.0, tens=14); bpy.data.objects.remove(T)
def capsule(name, a, b, r0, r1, n=18, m=6):
    a, b = Vector(a), Vector(b); d = b - a; R = d.normalized().to_track_quat('Z', 'Y').to_matrix(); L = d.length; pr = [(r0 * math.sin(k / m * math.pi / 2), -r0 * math.cos(k / m * math.pi / 2)) for k in range(m + 1)] + [(r1 * math.cos(k / m * math.pi / 2), L + r1 * math.sin(k / m * math.pi / 2)) for k in range(m + 1)]
    V = [a + R @ Vector((max(r, 1e-4) * math.cos(2 * math.pi * i / n), max(r, 1e-4) * math.sin(2 * math.pi * i / n), z)) for r, z in pr for i in range(n)]; return solid(name, V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(pr) - 1) for i in range(n)], .004, 24)
def mend():
    """A work shirt across the lap of someone sewing: x to her right, y the way she faces, z from the floor; her left hand holds it up from below."""
    B = [capsule('th', (s * .085, .02, .545), (s * .105, .45, .540), .082, .070) for s in (-1, 1)] + [capsule('mid', (-.09, .10, .555), (.09, .10, .555), .075, .075), capsule('mid2', (-.09, .30, .545), (.09, .30, .545), .070, .070), capsule('hand', (-.120, .300, .735), (-.048, .372, .752), .026, .024)]
    V, F, sew = shirt_cut(.235, .70, .150, .40, .0150); P = []; pin = []
    for k, (x, y, h) in enumerate(V):
        q = Vector((x * 5, y * 5, 6.1)); X = x + .02; Y = .62 - y * .80; lift = .150 * math.exp(-(((X + .06) / .12) ** 2 + ((Y - .355) / .10) ** 2)); P.append((X * .95 + .015 * noise.noise(q), Y + .012 * noise.noise(q + Vector((3, 0, 0))), .660 + h + lift + .035 * noise.noise(q * .8) + .012 * noise.noise(q * 2.2)))
        if (X + .045) ** 2 + (Y - .372) ** 2 < .014 ** 2: pin.append(k)
    drop('mend_shirt', P, F, [(*sew(x, y), 0) for x, y, h in V], pin, 90, quality=9, selfc=True, mass=.26, bend=.10, damp=2.0, tens=12); [bpy.data.objects.remove(o) for o in B]
def sop():
    """A wet shirt fished out by its middle: everything falls from one grip at the origin."""
    V, F, sew = shirt_cut(.24, .72, .15, .40, .0150); P = []; pin = []
    for k, (x, y, h) in enumerate(V):
        q = Vector((x * 6, y * 6, 9.3)); Y = y - .40; r = math.hypot(x, Y); P.append((x * .80 + .02 * noise.noise(q), Y * .80 + .02 * noise.noise(q + Vector((3, 0, 0))), h - .35 * r ** 1.4 + .03 * noise.noise(q * .9)))
        if r < .030: pin.append(k)
    drop('sop_shirt', P, F, [(*sew(x, y), 0) for x, y, h in V], pin, 80, quality=9, selfc=True, mass=.45, bend=.04, damp=2.5, tens=14)
def pegged(name, body, length, slv, slen, seed, bend=.40, wall=.128, slit=True):
    """A coat on a peg, hung by the loop in its collar (the origin), between its neighbours: x along the wall, the wall at y=+.045."""
    B = [solid('w', [(x, y, z) for z in (-1.6, .3) for x, y in ((-.6, .045), (.6, .045), (.6, .145), (-.6, .145))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], .003, 12)] + [solid('s', [(s * (wall + k), y, z) for z in (-1.6, .3) for k, y in ((0, -.5), (.1, -.5), (.1, .2), (0, .2))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)] if s > 0 else [(0, 1, 2, 3), (7, 6, 5, 4), (4, 5, 1, 0), (5, 6, 2, 1), (6, 7, 3, 2), (7, 4, 0, 3)], .003, 3) for s in (-1, 1)]
    res = .0165; V, F, sew = shirt_cut(body, length, slv, slen, res); hf = max(h for _, _, h in V)
    if slit: F = [f for f in F if not (all(V[i][2] > hf / 2 for i in f) and abs(sum(V[i][0] for i in f) / 4) < res * .55)]           # open down the front
    P, pin = [], []; T_, A_ = .118, .036
    for k, (x, y, h) in enumerate(V):
        q = Vector((x * 5, y * 5, seed)); s = 1 if x > 0 else -1; u = min(abs(x), body); z = y - length + .035; X = s * u * .46; Y = -.050 - h + A_ * math.sin(2 * math.pi * u / T_ + seed) * min(1, (length - y) / .16) * .85 - .010
        if abs(x) > body: d = abs(x) - body; X = s * (body * .46 - .012 + .004 * math.sin(d * 30)); a_ = (y - (length - .05 - slv / 2)) ; Y = -.115 - h + a_ * .75; z = .035 - .10 - d * .98 - .02 * abs(a_)
        P.append((X + .006 * noise.noise(q), min(.035, Y + .006 * noise.noise(q + Vector((3, 0, 0)))), z))
        if abs(x) < .034 and y > length - .055: pin.append(k)
    drop(name, P, F, [(*sew(x, y), 0) for x, y, h in V], pin, 110, quality=10, selfc=True, mass=.55, bend=bend, damp=4.0, tens=16); [bpy.data.objects.remove(o) for o in B]
def pegs():
    pegged('coat_long', .27, 1.0, .18, .50, 2.6); pegged('coat_other', .265, .96, .18, .50, 4.1); pegged('coat_short', .27, .72, .19, .50, 7.7, .6); pegged('coat_anorak', .30, .74, .18, .46, 7.7, .9, wall=.165, slit=False)
    B = solid('w', [(x, y, z) for z in (-1.6, .3) for x, y in ((-.6, .045), (.6, .045), (.6, .145), (-.6, .145))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], .003, 12); V, F = cut(lambda x, y: True, (-.50, .50), (0, .94), .0165); P, pin = [], []
    for k, (x, y, h) in enumerate(V):
        q = Vector((x * 5, y * 5, 2.2)); d = .94 - y; c = min(1, .10 + d * 1.6); P.append((x * .26 * c + .006 * noise.noise(q), -.045 + .040 * math.sin(x * 2 * math.pi / .11) * min(1, d / .2 + .15) - .02 * c, -d + .01 + abs(x) * -.55 * (1 - min(1, d / .6))))
        if abs(x) < .03 and y > .90: pin.append(k)
    drop('coat_shawl', P, F, [(x, y, 0) for x, y, h in V], pin, 110, quality=9, selfc=True, mass=.45, bend=.25, damp=4.0, tens=16); bpy.data.objects.remove(B)
def nylon():
    """1970: a drip-dry shirt over the ironing board, collar to +x, and two on wire hangers (hook at the origin)."""
    B = solid('brd', [(x, y, z) for z in (-.030, 0) for x, y in ((-.60, -.150), (-.30, -.168), (.60, -.168), (.66, -.12), (.66, .12), (.60, .168), (-.30, .168), (-.60, .150))], [(7, 6, 5, 4, 3, 2, 1, 0), tuple(range(8, 16))] + [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)], .003, 60); V, F, sew = shirt_cut(.265, .74, .165, .46, .0145); P = []; pin = []
    for k, (x, y, h) in enumerate(V):
        q = Vector((x * 6, y * 6, 4.4)); d = max(0, abs(x) - .150); X = y - .37; Z = .006 + h * .35 + .003 * max(0, noise.noise(q * 1.6)) - d * .10; P.append((X + .004 * noise.noise(q), -x * .985, Z))
        if abs(x) < .125: pin.append(k)
    drop('nyl_board', P, F, [(*sew(x, y), 0) for x, y, h in V], pin, 90, quality=9, selfc=True, mass=.16, bend=.10, damp=2.4, tens=14); bpy.data.objects.remove(B)
    for name, seed, body in (('nyl_hang_a', 3.3, .255), ('nyl_hang_b', 6.9, .245)):
        B = [capsule('hg', (0, 0, -.012), (s * .180, 0, -.086), .010, .012) for s in (-1, 1)]; V, F, sew = shirt_cut(body, .74, .16, .47, .0150); P = []; pin = []
        for k, (x, y, h) in enumerate(V):
            q = Vector((x * 5, y * 5, seed)); s = 1 if x > 0 else -1; u = abs(x); f = 1 if h > .005 else -1; z = y - .74 + .012; down = -z
            if u <= body: p = (x * .955, f * (.016 + .050 * min(1, down / .25)) + .012 * math.sin(x * 26 + seed) * min(1, down / .3), z)
            else: d = u - body; a_ = y - (.74 - .05 - .08) + d * .16; th = min(1, d / .15); th = 1.40 * th * th * (3 - 2 * th); r_ = max(.004, (a_ + .085) * (1 - .35 * min(1, d / .15))); d1 = max(0, d - .075); p = (s * (body * .955 + math.sin(th) * r_ + .012 - .10 * d1), f * (.018 - .006 * min(1, d / .1)) + .010 * math.sin(d * 17 + seed + s) * min(1, d / .2) + s * .05 * d1, -.225 + math.cos(th) * r_ + .02 - d1 * .97)          # the sleeve turns down at the shoulder and hangs
            P.append((p[0] + .005 * noise.noise(q), p[1] + .006 * noise.noise(q + Vector((3, 0, 0))), p[2]))
            if u < body - .05 and y > .74 - .05 * max(0, (u - .07) / (body - .07)) - .034 and u > .045: pin.append(k)
            elif u > body + .12 and abs(y - (.74 - .05 - .08) + (u - body) * .16) < .012: pin.append(k)
        drop(name, P, F, [(*sew(x, y), 0) for x, y, h in V], pin, 110, quality=10, selfc=True, mass=.20, bend=.08, damp=3.0, tens=12); [bpy.data.objects.remove(o) for o in B]
JOBS = dict(nylon=nylon, pegs=pegs, sop=sop, damp=damp, mend=mend, h00=lambda: hang('h00'), h35=lambda: hang('h35'), heap_a=lambda: heap('heap_a', 3, 1), heap_b=lambda: heap('heap_b', 8, 1, h=.09), iron=ironing); want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else list(JOBS); out = os.path.join(HERE, 'assets', 'linen.blend'); old = []
if os.path.exists(out) and len(want) < len(JOBS):
    with bpy.data.libraries.load(out) as (a, b): b.objects = [n for n in a.objects if not any(n.startswith({'iron': 'iron_', 'pegs': 'coat_', 'nylon': 'nyl_'}.get(w, w)) for w in want)]
    old = list(b.objects)
for w in want: JOBS[w]()
bpy.data.libraries.write(out, set(keep) | set(old), fake_user=True); print('LINEN OK', [o.name for o in keep + old])
