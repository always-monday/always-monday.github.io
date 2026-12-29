"""For every pixel, the moment it changes between two rendered states.
blender -b --factory-startup -P when.py -- <renders dir> <width>      writes states/w{i}.npy: R = when (0..1 of the gap), G = how gradually, B = known (pack.py spreads it to the rest)
Things flip in their own year, the cable grows from switch to lamp, the paper goes up drop by drop."""
import sys, os, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import bpy, numpy as np, kit, room, surfaces as sf
from mathutils import Vector
out, w = sys.argv[sys.argv.index('--') + 1:][:2]; w = int(w); h = w * 9 // 16; YEARS = [1900, 1916, 1932.9, 1933.6, 1935]; room.build(); sc = bpy.context.scene
sc.render.engine = 'CYCLES'; c = sc.cycles; c.samples = 1; c.use_denoising = False; c.use_adaptive_sampling = False; c.pixel_filter_type = 'BOX'; c.filter_width = .01; c.transparent_max_bounces = 2; sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.use_compositing = False; sc.view_settings.view_transform = 'Raw'; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '32'
if sc.world: sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0
def nocards():
    for o in bpy.data.objects:
        if o.name.startswith('flamecard'): o.hide_render = True
def flat(name, r=0., g=0., on=0.):
    """An unlit material that writes numbers; r may be a function building a socket from the position."""
    q = sf.G('when_' + name); N, L = q.N, q.L; e = N.new('ShaderNodeEmission'); cc = N.new('ShaderNodeCombineColor'); q.put(cc.inputs[0], r(q) if callable(r) else r); cc.inputs[1].default_value = g; cc.inputs[2].default_value = on; L.new(cc.outputs[0], e.inputs[0]); L.new(e.outputs[0], N['Material Output'].inputs['Surface']); return q.mat
black = flat('none'); objs = [o for o in bpy.data.objects if o.type in ('MESH', 'CURVE') and not o.name.startswith('flamecard')]; nocards()
own = {o: (o.data.materials[0].name if o.data.materials and o.data.materials[0] else '') for o in objs}
# decorating, winter 1933 to 1935: ceiling, paint, then the paper, one 53 cm drop after another
def drops(q): X, Y, Z = q.xyz(); s = q.m('FLOOR', q.m('DIVIDE', q.m('ADD', X, Y), .53)); return q.m('ADD', q.m('ADD', .40, q.m('MULTIPLY', s, .024)), q.m('MULTIPLY', q.m('SUBTRACT', 2.42, Z), .012))
def brush(a, b): return lambda q: q.m('ADD', a, q.m('MULTIPLY', q.m('FLOOR', q.m('MULTIPLY', q.noise(1.1, 2, q.geo()), 9)), (b - a) / 9))
deco = {'paper': flat('paper', drops, .0, 1), 'limewash': flat('lime', brush(.10, .26), .02, 1)}
deco['limejoist'] = deco['limebeam'] = deco['limewash']
for n in ('trim', 'dado', 'cupboard', 'whitepaint'): deco[n] = flat(n, brush(.24, .38), .02, 1)
# the cable: from the switch by the door, up, along the ceiling, to the lamp
route = [Vector(p) for p in ((3.16, 3.985, 1.33), (3.16, 3.985, 2.31), (3.16, 2.46, 2.312), (2.14, 2.455, 2.312), (2.12, 2.36, 2.312))]; run = [0]
for a, b in zip(route, route[1:]): run.append(run[-1] + (b - a).length)
def crawl(q): X, Y, Z = q.xyz(); s = q.m('ADD', q.m('MAXIMUM', q.m('SUBTRACT', Z, 1.33), 0), q.m('ADD', q.m('MAXIMUM', q.m('SUBTRACT', 3.985, Y), 0), q.m('MAXIMUM', q.m('SUBTRACT', 3.16, X), 0))); return q.m('ADD', .06, q.m('MULTIPLY', q.m('DIVIDE', s, run[-1]), .46))
cable = flat('cable', crawl, .0, 1)
def render(tag):
    f = f'{out}/states/_{tag}.exr'; sc.render.filepath = f; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f); im.colorspace_settings.name = 'Non-Color'; a = np.empty(w * h * im.channels, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, im.channels)[::-1, :, :3].copy(); bpy.data.images.remove(im); os.remove(f); return a
for i, (ya, yb) in enumerate(zip(YEARS, YEARS[1:])):
    mats = {}; pick = {}
    for o in objs:
        m = black; e = [y for y in (o.get('y0'), o.get('y1')) if y is not None and ya < y <= yb]
        if e:
            t = (e[0] - ya) / (yb - ya)
            if i == 2: t = .56 if o.get('y1') == e[0] else .60; m = cable if o.name.startswith(('batten', 'sw')) else None
            else: m = None
            if m is None: k = round(min(.97, max(.03, t)), 3); m = mats.setdefault(k, flat(f'{i}_{k}', k, .0, 1))
        elif i == 3 and own[o] in deco: m = deco[own[o]]
        pick[o] = m
    for o, m in pick.items():
        me = o.data
        if not me.materials: me.materials.append(m)
        for s in range(len(me.materials)): me.materials[s] = m
    kit.set_year(ya); nocards(); A = render('a'); kit.set_year(yb); nocards(); B = render('b')
    on = (A[..., 2] > .5) | (B[..., 2] > .5); R = np.where(B[..., 2] > .5, B[..., 0], A[..., 0]); G = np.where(B[..., 2] > .5, B[..., 1], A[..., 1])
    np.save(f'{out}/states/w{i}.npy', np.stack([R, G, on], -1).astype(np.float16)); print('WHEN', i, 'changed', f'{on.mean():.3f}', 'times', sorted(mats)[:20], flush=True)
print('WHEN OK', flush=True)
