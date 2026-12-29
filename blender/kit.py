"""Small modelling kit on top of bpy: metres, z up, every object can carry the years it exists."""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix, Euler, noise

HERE = os.path.dirname(os.path.abspath(__file__))
TEX, PAT, PROPS = (os.path.join(HERE, 'assets', d) for d in ('tex', 'patterns', 'props'))
MATS = {}
GROUP = {'day': [], 'fire': [], 'gas': [], 'bulb': [], 'copper': [], 'night': []}   # setters that scale each light group

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear()
    for v in GROUP.values(): v.clear()

# ---------------------------------------------------------------- objects
def link(o, years=None, coll=None):
    (coll or bpy.context.scene.collection).objects.link(o)
    if years: o['y0'], o['y1'] = years
    return o

def obj(name, mesh, mat=None, loc=(0, 0, 0), rot=(0, 0, 0), years=None, smooth=False, bevel=0, seg=2):
    o = bpy.data.objects.new(name, mesh); o.location = loc; o.rotation_euler = rot
    if mat: mesh.materials.append(mat)
    if smooth:
        for p in mesh.polygons: p.use_smooth = True
    if bevel:
        m = o.modifiers.new('b', 'BEVEL'); m.width = bevel; m.segments = seg; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(40)
        for p in mesh.polygons: p.use_smooth = True
        w = o.modifiers.new('w', 'WEIGHTED_NORMAL'); w.keep_sharp = True
    return link(o, years)

def from_bm(name, bm):
    me = bpy.data.meshes.new(name); bm.normal_update(); bm.to_mesh(me); bm.free(); return me

def box(name, c, s, mat, bevel=.004, rot=(0, 0, 0), years=None, jitter=0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=s, verts=bm.verts)
    if jitter:
        for v in bm.verts: v.co += Vector([random.uniform(-jitter, jitter) for _ in range(3)])
    return obj(name, from_bm(name, bm), mat, c, rot, years, bevel=min(bevel, min(s) * .45) if bevel else 0)

def timber(name, a, b, w, h, mat, seed=0, wane=.016, step=.035):
    """A beam squared with an adze: wandering edges, shallow scallops, corners lost where the bark was. a, b = ends of its axis, along x or y."""
    a, b = Vector(a), Vector(b); L_ = (b - a).length; d = (b - a).normalized(); s = Vector((0, 0, 1)).cross(d).normalized(); up = Vector((0, 0, 1)); n = max(2, int(L_ / step)); V = []; F = []; o_ = Vector((seed * 5.3, seed * 1.7, 0)); m = 0
    for j in range(n + 1):
        x = L_ * j / n; ring = []; bend = Vector((noise.noise(Vector((x * .45, seed, 0))), noise.noise(Vector((x * .45, seed, 7))), 0)) * .012
        for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):                 # corner arcs with a strip of flat between them
            r = .007 + wane * max(0, noise.noise(Vector((x * 1.6, k * 9, seed))) + .15) * 1.6 + .004 * noise.noise(Vector((x * 9, k * 5, seed))); r = max(.004, r); a0 = (0, 90, 180, 270)[k]
            for q in range(5): t = math.radians(a0 + q * 22.5); ring.append((sx * (w / 2 - r) + r * math.cos(t), sy * (h / 2 - r) + r * math.sin(t)))
            nx_ = ((-1, 1), (-1, -1), (1, -1), (1, 1))[k]; p, q_ = ring[-1], (nx_[0] * (w / 2 - .02) if k % 2 == 0 else p_x(k, w), nx_[1] * (h / 2 - .02) if k % 2 else p_y(k, h))
            for t in (.2, .4, .6, .8): ring.append((p[0] + (q_[0] - p[0]) * t, p[1] + (q_[1] - p[1]) * t))
        m = len(ring)
        for u, v in ring:
            q = d * x + s * u + up * v; g = q * 1 + o_; k = .0035 * noise.noise(Vector((x * 5.5, u * 9 + seed, v * 9))) + .0022 * abs(noise.noise(Vector((x * 13, u * 22, v * 22 + seed)))) + .0045 * noise.noise(Vector((x * 1.4, u * 5, v * 5 + seed))); nn = Vector((u / w, v / h, 0)); nn = nn.normalized() if nn.length else nn
            V.append(a + d * x + s * (u + bend.x + nn.x * k) + up * (v + bend.y * .6 + nn.y * k))
    F = [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(n) for i in range(m)] + [tuple(range(m))[::-1], tuple(n * m + i for i in range(m))]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return obj(name, me, mat, smooth=True)
def p_x(k, w): return -(w / 2) if k == 1 else w / 2
def p_y(k, h): return h / 2 if k == 0 else -(h / 2)

def slab(name, cx, cy, w, d, top, thick, mat, seed=0, rough=.010):
    """A stone flag: its outline broken by the chisel and by feet, its arris worn round."""
    rn = random.Random(seed); P = []
    def side(x0, y0, x1, y1, nx, ny):
        n = max(3, int(math.hypot(x1 - x0, y1 - y0) / .035))
        for i in range(n):
            t = i / n; x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t; c = min(t, 1 - t) * n; k = rough * (.30 + .9 * abs(noise.noise(Vector((x * 6 + seed, y * 6, seed)))) + .6 * abs(noise.noise(Vector((x * 23, y * 23, seed))))) + (.010 * (1 - c) if c < 1 else 0); P.append((x - nx * k, y - ny * k))
    X0, X1, Y0, Y1 = -w / 2, w / 2, -d / 2, d / 2; side(X0, Y0, X1, Y0, 0, -1); side(X1, Y0, X1, Y1, 1, 0); side(X1, Y1, X0, Y1, 0, 1); side(X0, Y1, X0, Y0, -1, 0); n = len(P); tilt = (rn.uniform(-.004, .004), rn.uniform(-.004, .004)); V = []
    for inset, z in ((0, -thick), (0, -.010), (.004, -.0035), (.011, -.0008), (.026, 0)):
        for x, y in P: k = 1 - inset / max(.05, math.hypot(x, y)); V.append((x * k, y * k, z + tilt[0] * x + tilt[1] * y))
    F = [(r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i) for r in range(4) for i in range(n)] + [tuple(4 * n + i for i in range(n))]; me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); return obj(name, me, mat, (cx, cy, top), smooth=True)

def coal(name, c, r, mat, rn):
    """One lump, broken along flat faces: the hull of a few scattered points."""
    bm = bmesh.new(); [bm.verts.new(Vector((rn.gauss(0, 1), rn.gauss(0, 1), rn.gauss(0, .75))).normalized() * r * rn.uniform(.72, 1.1)) for _ in range(rn.randint(11, 19))]; h = bmesh.ops.convex_hull(bm, input=bm.verts[:]); bmesh.ops.delete(bm, geom=list({e for e in h['geom_interior'] + h['geom_unused'] if isinstance(e, bmesh.types.BMVert)}), context='VERTS')
    return obj(name, from_bm(name, bm), mat, c, tuple(rn.random() * 6.3 for _ in range(3)), bevel=r * .05, seg=1)

def lathe(name, prof, mat, loc=(0, 0, 0), rot=(0, 0, 0), seg=48, years=None, scale=(1, 1, 1), ribs=None, cap=True):
    """Revolve [(r,z),...]. ribs=(count, depth) gives fluting. cap: close an end that is still open."""
    bm = bmesh.new(); rings = []
    for r, z in prof:
        ring = []
        for i in range(seg):
            a = 2 * math.pi * i / seg; k = 1 + (ribs[1] * math.cos(ribs[0] * a) if ribs else 0)
            ring.append(bm.verts.new((r * k * math.cos(a) * scale[0], r * k * math.sin(a) * scale[1], z * scale[2])))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(seg): bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    for ring, flip in ((rings[0], True), (rings[-1], False)):
        if cap and (ring[0].co.xy - ring[seg // 2].co.xy).length > 1e-4: bm.faces.new(ring[::-1] if flip else ring)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    o = obj(name, from_bm(name, bm), mat, loc, rot, years, smooth=True)
    e = o.modifiers.new('e', 'EDGE_SPLIT'); e.split_angle = math.radians(38); return o

def cyl(name, p0, p1, r, mat, r2=None, seg=20, years=None):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    o = lathe(name, [(r, 0), (r if r2 is None else r2, d.length)], mat, p0, seg=seg, years=years)
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); return o

def tube(name, pts, r, mat, years=None, res=4, cyclic=False, smooth=True):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = res; cu.resolution_u = 10; cu.use_fill_caps = True
    if smooth and len(pts) > 2:
        sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
        for b, p in zip(sp.bezier_points, pts): b.co = p; b.handle_left_type = b.handle_right_type = 'AUTO'
    else:
        sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
        for b, p in zip(sp.points, pts): b.co = (*p, 1)
    sp.use_cyclic_u = cyclic
    o = bpy.data.objects.new(name, cu); cu.materials.append(mat); return link(o, years)

def cloth(name, w, h, mat, loc=(0, 0, 0), rot=(0, 0, 0), folds=5, depth=.03, seed=0, years=None, res=.018, sag=0, taper=0, thick=.0012):
    """A hanging cloth in the local xz plane, top edge at z=0, with drooping folds that grow downward."""
    nx, nz = max(8, int(w / res)), max(6, int(h / res)); bm = bmesh.new(); uv = bm.loops.layers.uv.new(); V = []
    for j in range(nz + 1):
        t = j / nz; row = []
        for i in range(nx + 1):
            s = i / nx; x = (s - .5) * w * (1 - taper * t)
            y = depth * (.25 + .75 * t) * (math.sin(s * folds * 2 * math.pi + seed + .6 * math.sin(t * 2 + seed)) * .6 + noise.noise(Vector((s * folds * 1.3, t * 1.6, seed))) * 1.1)
            z = -t * h - sag * math.sin(math.pi * s) * (1 - .5 * t) + .012 * noise.noise(Vector((s * 6, seed, 3)))* t
            row.append(bm.verts.new((x, y, z)))
        V.append(row)
    for j in range(nz):
        for i in range(nx):
            f = bm.faces.new((V[j][i], V[j + 1][i], V[j + 1][i + 1], V[j][i + 1]))
            for l, (a, b) in zip(f.loops, ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))): l[uv].uv = (a / nx * w, 1 - b / nz * h)
    o = obj(name, from_bm(name, bm), mat, loc, rot, years, smooth=True)
    if thick: s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = thick
    return o

def prop(asset, loc, rot=0, size=None, years=None, tint=None, tilt=(0, 0)):
    """Import a Poly Haven glTF; origin at base centre; size = target of the largest dimension."""
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(PROPS, asset, asset + '.gltf'))
    new = [o for o in bpy.data.objects if o not in before]; meshes = [o for o in new if o.type == 'MESH']
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ v.co for o in meshes for v in o.data.vertices]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    k = size / max(hi - lo) if size else 1; base = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    M = Matrix.Translation(loc) @ Euler((tilt[0], tilt[1], rot)).to_matrix().to_4x4() @ Matrix.Scale(k, 4) @ Matrix.Translation(-base)
    for o in meshes:
        o.matrix_world = M @ o.matrix_world; o.parent = None if o.parent is None else o.parent
        if years: o['y0'], o['y1'] = years
        if tint:
            for s in o.material_slots:
                nt = s.material.node_tree; b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
                if b and b.inputs['Base Color'].links:
                    src = b.inputs['Base Color'].links[0].from_socket; m = nt.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = 'MULTIPLY'; m.inputs[0].default_value = 1
                    nt.links.new(src, m.inputs[6]); m.inputs[7].default_value = (*tint, 1); nt.links.new(m.outputs[2], b.inputs['Base Color'])
    for o in new:
        if o.type == 'EMPTY':
            for c in list(o.children): mw = c.matrix_world.copy(); c.parent = None; c.matrix_world = mw
            bpy.data.objects.remove(o)
    return meshes

# ---------------------------------------------------------------- materials
def _new(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; return m, m.node_tree, m.node_tree.nodes['Principled BSDF']

def mat(name, color=(.5, .5, .5), rough=.5, metal=0, bump=0, bscale=60, vary=0, **kw):
    """Plain material with optional noise bump and tone variation."""
    if name in MATS: return MATS[name]
    m, nt, b = _new(name); N, L = nt.nodes, nt.links
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    for k, v in kw.items(): b.inputs[k].default_value = v
    if bump or vary:
        tc = N.new('ShaderNodeTexCoord'); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = bscale; n.inputs['Detail'].default_value = 6; L.new(tc.outputs['Object'], n.inputs['Vector'])
        if bump: bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .004; L.new(n.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal'])
        if vary:
            n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = bscale * .12; n2.inputs['Detail'].default_value = 5; L.new(tc.outputs['Object'], n2.inputs['Vector'])
            r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .3; r.inputs['From Max'].default_value = .7; r.inputs['To Min'].default_value = 1 - vary; r.inputs['To Max'].default_value = 1 + vary; L.new(n2.outputs['Fac'], r.inputs['Value'])
            mx = N.new('ShaderNodeVectorMath'); mx.operation = 'SCALE'; mx.inputs[0].default_value = color; L.new(r.outputs['Result'], mx.inputs['Scale']); L.new(mx.outputs['Vector'], b.inputs['Base Color'])
            r2 = N.new('ShaderNodeMapRange'); r2.inputs['To Min'].default_value = max(0, rough - .14); r2.inputs['To Max'].default_value = min(1, rough + .14); L.new(n2.outputs['Fac'], r2.inputs['Value']); L.new(r2.outputs['Result'], b.inputs['Roughness'])
    MATS[name] = m; return m

def img(path, nt, color=True):
    n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(path, check_existing=True)
    if not color: n.image.colorspace_settings.name = 'Non-Color'
    return n

def tmat(name, tex, tile=1.0, tint=(1, 1, 1), sat=1, val=1, rough=0, bump=.3, metal=0, rot=0, coat=0, gamma=1):
    """Photographed texture, box-projected in metres so nothing needs unwrapping."""
    if name in MATS: return MATS[name]
    m, nt, b = _new(name); N, L = nt.nodes, nt.links
    tc = N.new('ShaderNodeTexCoord'); oi = N.new('ShaderNodeObjectInfo'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / tile,) * 3; mp.inputs['Rotation'].default_value = (rot if isinstance(rot, tuple) else (0, 0, rot))
    sc = N.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; sc.inputs[0].default_value = (7.3, 3.1, 5.7); L.new(oi.outputs['Random'], sc.inputs['Scale']); L.new(sc.outputs['Vector'], mp.inputs['Location'])
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    d = img(f'{TEX}/{tex}/diff.jpg', nt); r = img(f'{TEX}/{tex}/rough.jpg', nt, False)
    for t in (d, r): t.projection = 'BOX'; t.projection_blend = .25; L.new(mp.outputs['Vector'], t.inputs['Vector'])
    h = N.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; h.inputs['Value'].default_value = val; L.new(d.outputs['Color'], h.inputs['Color'])
    g = N.new('ShaderNodeGamma'); g.inputs['Gamma'].default_value = gamma; L.new(h.outputs['Color'], g.inputs['Color'])
    x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs[7].default_value = (*tint, 1); L.new(g.outputs['Color'], x.inputs[6]); L.new(x.outputs[2], b.inputs['Base Color'])
    a = N.new('ShaderNodeMath'); a.operation = 'ADD'; a.use_clamp = True; a.inputs[1].default_value = rough; L.new(r.outputs['Color'], a.inputs[0]); L.new(a.outputs[0], b.inputs['Roughness'])
    bw = N.new('ShaderNodeRGBToBW'); L.new(d.outputs['Color'], bw.inputs['Color']); bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .006; L.new(bw.outputs['Val'], bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat
    MATS[name] = m; return m

def emit(name, color, strength, group):
    m, nt, b = _new(name); b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Emission Color'].default_value = (*color, 1)
    s = b.inputs['Emission Strength']; s.default_value = strength
    GROUP[group].append(lambda k, s=s, v=strength: setattr(s, 'default_value', v * k)); m['lg'] = 'fire' if group == 'copper' else group; MATS[name] = m; return m

def glow(name, color, strength, group):
    """A flame: light with nothing solid in it, so that it is simply not there when it is out."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.remove(N['Principled BSDF']); e, t, a = N.new('ShaderNodeEmission'), N.new('ShaderNodeBsdfTransparent'), N.new('ShaderNodeAddShader'); e.inputs[0].default_value = (*color, 1); s = e.inputs[1]; s.default_value = strength
    L.new(e.outputs[0], a.inputs[0]); L.new(t.outputs[0], a.inputs[1]); L.new(a.outputs[0], N['Material Output'].inputs['Surface']); GROUP[group].append(lambda k, s=s, v=strength: setattr(s, 'default_value', v * k)); m['lg'] = group; MATS[name] = m; return m

def light(name, kind, loc, energy, color, group, size=.1, rot=(0, 0, 0), size_y=None, spread=None, years=None):
    l = bpy.data.lights.new(name, kind); l.energy = energy; l.color = color
    if kind == 'AREA':
        l.size = size
        if size_y: l.shape = 'RECTANGLE'; l.size_y = size_y
        if spread: l.spread = spread
    elif kind != 'SUN': l.shadow_soft_size = size
    o = bpy.data.objects.new(name, l); o.location = loc; o.rotation_euler = rot; o.visible_camera = False
    GROUP[group].append(lambda k, l=l, e=energy: setattr(l, 'energy', e * k)); o['lg'] = 'fire' if group == 'copper' else group; return link(o, years)

def solo(group, k=1.0):
    """Leave one light group on. The web page adds the groups back together."""
    for g, fs in GROUP.items():
        for f in fs: f(k if g == group or (group == 'fire' and g == 'copper') else 0.0)

def set_year(y):
    for o in bpy.data.objects:
        if 'y0' in o: o.hide_render = not (o['y0'] <= y < o['y1'])
    for m in bpy.data.materials:
        for n in (m.node_tree.nodes if m.node_tree else []):
            if n.name.startswith('YEAR:'):
                pts = [float(v) for v in n['curve']]
                pts = list(zip(pts[0::2], pts[1::2])); v = pts[0][1]
                for (a, va), (b, vb) in zip(pts, pts[1:]):
                    if y >= b: v = vb
                    elif y > a: v = va + (vb - va) * (y - a) / (b - a)
                n.outputs[0].default_value = v

def year_value(nt, curve):
    """A value node that set_year() drives: curve = [(year, value), ...]."""
    n = nt.nodes.new('ShaderNodeValue'); n.name = 'YEAR:'; n['curve'] = [float(x) for p in curve for x in p]; n.outputs[0].default_value = curve[0][1]; return n
