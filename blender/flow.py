"""Where every visible point of the figure and her things goes from one phase to the next.
The page uses it to draw the moments in between, so a dozen rendered phases play as continuous movement.
Output per phase: float array (h/2, w/2, 5) = move to the next phase x, y and to the previous phase x, y, in fractions of the picture, y down;
then how far away the point is (0 at 2 m, 1 at 9 m), which settles what hides what."""
import passes, bpy, os, numpy as np

def project(co):
    """World points to picture fractions (x right, y down)."""
    s = bpy.context.scene; cam = s.camera; r = s.render; V = np.array(cam.matrix_world.inverted()); P = np.array(cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(), x=r.resolution_x, y=r.resolution_y)); q = np.c_[co, np.ones(len(co))] @ (P @ V).T
    return np.stack([q[:, 0] / q[:, 3] * .5 + .5, .5 - q[:, 1] / q[:, 3] * .5], 1)

def gather(stage):
    """Every phase as plain world-space meshes: {name: (faces, [coordinates per phase])} for whatever moves."""
    n = stage.clip['n']; out = {}
    for i in range(n):
        stage.frame(i); dg = bpy.context.evaluated_depsgraph_get(); mv = [o for o in list(stage.moving) + (stage.fig.baked if stage.fig else []) + [o for o in stage.before if o.matrix_world != stage.saved[o.name][0]] if o.type in ('MESH', 'CURVE') and not o.hide_render]
        for o in mv:
            e = o.evaluated_get(dg); me = e.to_mesh(); a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', a); M = np.array(o.matrix_world); a = a.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
            if o.name not in out: out[o.name] = ([tuple(p.vertices) for p in me.polygons], [None] * n)
            out[o.name][1][i] = a; e.to_mesh_clear()
    return out

def shoot(stage, d, res, crop):
    """crop as in passes.shoot; writes NN_flow.npy into d."""
    s = bpy.context.scene; r = s.render; n, loop = stage.clip['n'], stage.clip['loop']; G = gather(stage); res0 = (r.resolution_x, r.resolution_y); r.resolution_x, r.resolution_y = res[0] // 2, res[1] // 2
    m = bpy.data.materials.new('flowm'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'flow'; sc = nt.nodes.new('ShaderNodeVectorMath'); sc.operation = 'ADD'; sc.inputs[1].default_value = (.5, .5, 0); em = nt.nodes.new('ShaderNodeEmission'); o_ = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(a.outputs['Vector'], sc.inputs[0])
    cd, far, put, add = nt.nodes.new('ShaderNodeCameraData'), nt.nodes.new('ShaderNodeMapRange'), nt.nodes.new('ShaderNodeCombineXYZ'), nt.nodes.new('ShaderNodeVectorMath'); far.inputs['From Min'].default_value, far.inputs['From Max'].default_value = 2, 9; add.operation = 'ADD'; nt.links.new(cd.outputs['View Z Depth'], far.inputs['Value']); nt.links.new(far.outputs[0], put.inputs[2]); nt.links.new(sc.outputs[0], add.inputs[0]); nt.links.new(put.outputs[0], add.inputs[1]); nt.links.new(add.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], o_.inputs[0])
    vl = s.view_layers[0]; vl.material_override = m; s.render.use_compositing = False; c = s.cycles; keep = (c.samples, c.use_adaptive_sampling, c.max_bounces, c.pixel_filter_type, c.filter_width); c.samples = 1; c.use_adaptive_sampling = False; c.max_bounces = 0; c.pixel_filter_type = 'BOX'; c.filter_width = .01             # one clean reading per point: an average of two surfaces belongs to neither
    film = r.film_transparent; r.film_transparent = True
    hid = [o for o in bpy.data.objects if not o.hide_render and (o.type == 'LIGHT' or o.name in G or o in (stage.fig.baked if stage.fig else []) or o in stage.moving or o.name.startswith(('flamecard', 'glass')))]
    for o in hid: o.hide_render = True
    ex, ey = .25 / res[0], .25 / res[1]; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = crop[0] + ex, crop[2] + ex, 1 - crop[3] + ey, 1 - crop[1] + ey
    f = r.image_settings; old = (f.file_format,); f.media_type = 'IMAGE' if hasattr(f, 'media_type') else None; f.file_format = 'OPEN_EXR'; f.color_mode = 'RGBA'; f.color_depth = '32'; tmp = d + '/flow_tmp.exr'; tot = 0
    obs = {}
    for k, (F, C) in G.items():
        first = next(x for x in C if x is not None); me = bpy.data.meshes.new('fl_' + k); me.from_pydata([tuple(v) for v in first], [], F); me.attributes.new('flow', 'FLOAT_VECTOR', 'POINT'); o = bpy.data.objects.new('fl_' + k, me); s.collection.objects.link(o); obs[k] = o
    for i in range(*(map(int, __import__('os').environ['FR'].split(',')) if __import__('os').environ.get('FR') else (n,))):
        out = []
        for step in (1, -1):
            j = (i + step) % n if loop else min(n - 1, max(0, i + step))
            for k, (F, C) in G.items():
                o = obs[k]; a, b = C[i], C[j]; o.hide_render = a is None or len(a) != len(o.data.vertices)
                if o.hide_render: continue
                v = np.zeros((len(a), 3), np.float32)
                if b is not None and len(b) == len(a): v[:, :2] = project(b) - project(a)
                o.data.vertices.foreach_set('co', a.astype(np.float32).ravel()); o.data.attributes['flow'].data.foreach_set('vector', np.clip(v, -.4, .4).ravel()); o.data.update()
            r.filepath = tmp; bpy.context.view_layer.update(); bpy.ops.render.render(write_still=True); im = bpy.data.images.load(tmp); im.colorspace_settings.name = 'Non-Color'; w, h = im.size; q = np.empty(w * h * im.channels, np.float32); im.pixels.foreach_get(q); q = q.reshape(h, w, im.channels)[::-1]; out.append(q[..., :2] - .5 * q[..., 3:4]); near = np.where(q[..., 3:4] > .5, q[..., 2:3], 1); bpy.data.images.remove(im); os.remove(tmp)                     # nothing there = no movement, far away
        z = np.concatenate(out, -1); tot = max(tot, float(np.abs(z).max())); z = np.concatenate([z, near], -1); passes.keep(f'{d}/{i:02d}_flow.npy', z.astype(np.float32))
    for o in obs.values(): me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    for o in hid: o.hide_render = False
    r.film_transparent = film; f.color_mode = 'RGB'
    vl.material_override = None; bpy.data.materials.remove(m); c.samples, c.use_adaptive_sampling, c.max_bounces, c.pixel_filter_type, c.filter_width = keep; r.resolution_x, r.resolution_y = res0; print('FLOW', os.path.basename(d), n, 'phases, largest move', round(tot * res[0]), 'px', flush=True)
