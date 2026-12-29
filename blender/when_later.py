"""For every pixel, the moment it changes between two rendered states.
blender -b --factory-startup -P when_later.py -- <renders dir> <width>      writes states/w{i}.npy: R = when (0..1 of the gap), G = how gradually, B = known (pack.py spreads it to the rest)
The years after 1935. Things flip in their own year; the paper goes up drop by drop, paint wall by wall."""
import sys, os, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import bpy, numpy as np, kit, room, surfaces as sf
from mathutils import Vector
out, w = sys.argv[sys.argv.index('--') + 1:][:2]; w = int(w); h = w * 9 // 16; YEARS = [1935, 1941, 1954, 1959, 1964, 1970, 1979, 1989, 2002, 2014, 2021, 2026, 2036]; FIRST = 4; room.build(); import later; later.build(); sc = bpy.context.scene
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
WALL = ('w_alc', 'w_rgt', 'w_far', 'w_over', 'w_br', 'w_bl', 'w_brr', 'w_l', 'w_r', 'w_la', 'w_lb', 'w_lu', 'w_ld', 'w_rw')
def drops(t):
    """53 cm of paper at a time, from the window round to the door, each hung from the top."""
    a = max(.02, min(.97, t) - .16); k = (min(.97, t) - a) / 17
    return lambda q: (lambda X, Y, Z: q.m('ADD', q.m('ADD', a, q.m('MULTIPLY', q.m('FLOOR', q.m('DIVIDE', q.m('ADD', X, q.m('ADD', Y, 1.6)), .53)), k)), q.m('MULTIPLY', q.m('SUBTRACT', 2.42, Z), k * .45)))(*q.xyz())
def render(tag):
    f = f'{out}/states/_{tag}.exr'; sc.render.filepath = f; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f); im.colorspace_settings.name = 'Non-Color'; a = np.empty(w * h * im.channels, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, im.channels)[::-1, :, :3].copy(); bpy.data.images.remove(im); os.remove(f); return a
for i, (ya, yb) in enumerate(zip(YEARS, YEARS[1:])):
    if os.environ.get('ONLY') and str(ya) not in os.environ['ONLY'].split(','): continue
    mats = {}; pick = {}
    for o in objs:
        m = black; e = [y for y in (o.get('y0'), o.get('y1')) if y is not None and ya < y <= yb and not o.name.startswith('glass')]
        if e:
            k = round(min(.97, max(.03, (e[0] - ya) / (yb - ya))), 3); n = o.name.split('.')[0]
            if n in WALL and o.get('y0') == e[0]: m = mats.setdefault(f'd{k}', flat(f'{i}_d{k}', drops(k), .0, 1))
            else: m = mats.setdefault(k, flat(f'{i}_{k}', k, .0, 1))
        pick[o] = m
    for o, m in pick.items():
        me = o.data
        if not me.materials: me.materials.append(m)
        for s in range(len(me.materials)): me.materials[s] = m
    kit.set_year(ya); nocards(); A = render('a'); kit.set_year(yb); nocards(); B = render('b')
    on = (A[..., 2] > .5) | (B[..., 2] > .5); R = np.where(B[..., 2] > .5, B[..., 0], A[..., 0]); G = np.where(B[..., 2] > .5, B[..., 1], A[..., 1])
    np.save(f'{out}/states/w{i + FIRST}.npy', np.stack([R, G, on], -1).astype(np.float16)); print('WHEN', i + FIRST, 'changed', f'{on.mean():.3f}', 'times', sorted(map(str, mats))[:20], flush=True)
print('WHEN OK', flush=True)
