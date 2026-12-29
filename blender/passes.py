"""Cycles settings, and one path-traced render split into its light sources.
Every lamp and glowing thing belongs to a light group; the compositor denoises each group on its own."""
import bpy, os, glob, numpy as np, time

def cycles(samples=128, res=None, noise=.02):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
    for d in p.devices: d.use = d.type == 'METAL'
    c = s.cycles; c.device = 'GPU'; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = noise; c.use_denoising = False
    c.max_bounces = 7; c.diffuse_bounces = 4; c.glossy_bounces = 4; c.transmission_bounces = 6; c.transparent_max_bounces = 12; c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 3; c.sample_clamp_direct = 0; c.blur_glossy = 1; c.seed = 7
    s.render.use_persistent_data = bool(os.environ.get('PERSIST'));                                # keeping the scene between frames costs 3 GB, too much for an 8 GB machine
    s.view_settings.view_transform = 'Standard'; s.render.film_transparent = False
    if res: s.render.resolution_x, s.render.resolution_y = res
    lim = os.environ.get('TEXLIMIT')            # previews on a small machine: cap texture size
    if lim: s.render.use_simplify = True; c.texture_limit_render = lim

def groups_for(names):
    """Tag objects with the light group of their material or lamp, and build the denoising graph."""
    s = bpy.context.scene; vl = s.view_layers[0]
    for g in list(vl.lightgroups): vl.lightgroups.remove(g)
    for g in names: vl.lightgroups.add(name=g)
    for o in bpy.data.objects:
        g = o.get('lg')
        if g is None and o.type in ('MESH', 'CURVE'): g = next((m['lg'] for m in o.data.materials if m and 'lg' in m), None)
        if g: o.lightgroup = g
    vl.cycles.denoising_store_passes = True; t = s.compositing_node_group
    if t: s.compositing_node_group = None; bpy.data.node_groups.remove(t)
    t = bpy.data.node_groups.new('split', 'CompositorNodeTree'); s.compositing_node_group = t; s.render.use_compositing = True; s.render.compositor_device = 'GPU'
    rl = t.nodes.new('CompositorNodeRLayers'); fo = t.nodes.new('CompositorNodeOutputFile'); f = fo.format
    if hasattr(f, 'media_type'): f.media_type = 'IMAGE'
    f.file_format = 'OPEN_EXR'; f.color_mode = 'RGB'; f.color_depth = '16'; f.exr_codec = 'ZIP'
    for g in names:
        d = t.nodes.new('CompositorNodeDenoise'); t.links.new(rl.outputs['Combined_' + g], d.inputs['Image']); t.links.new(rl.outputs['Denoising Albedo'], d.inputs['Albedo']); t.links.new(rl.outputs['Denoising Normal'], d.inputs['Normal']); fo.file_output_items.new('RGBA', g); t.links.new(d.outputs[0], fo.inputs[g])
    return fo

def shoot(path, names, crop=None, quiet=False):
    """Render once and return {group: float32 RGB}, top row first. crop = (x0, y0, x1, y1) in 0..1, y down."""
    s = bpy.context.scene; r = s.render; r.use_border = r.use_crop_to_border = bool(crop)
    if crop: ex, ey = .25 / r.resolution_x, .25 / r.resolution_y; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = crop[0] + ex, crop[2] + ex, 1 - crop[3] + ey, 1 - crop[1] + ey      # a quarter pixel in, so rounding never moves the edge
    fo = groups_for(names); d = path + '_tmp'; os.makedirs(d, exist_ok=True)
    for f in glob.glob(d + '/*'): os.remove(f)
    fo.directory = d; fo.file_name = 'p_'; r.filepath = d + '/main'; t = time.time(); bpy.ops.render.render(write_still=False); out = {}
    for f in sorted(glob.glob(d + '/p_*.exr')):
        g = next(n for n in names if n in os.path.basename(f)[2:]); im = bpy.data.images.load(f); im.colorspace_settings.name = 'Non-Color'; w, h = im.size; a = np.empty(w * h * im.channels, np.float32); im.pixels.foreach_get(a); out[g] = a.reshape(h, w, im.channels)[::-1, :, :3].copy(); bpy.data.images.remove(im); os.remove(f); keep(f'{path}_{g}.npy', np.minimum(out[g], 6e4).astype(np.float16))
    os.rmdir(d) if not os.listdir(d) else None
    if not quiet: print(f'SHOT {os.path.basename(path)} {time.time() - t:.1f}s ' + ' '.join(f'{g} {a.mean():.4f}/{np.percentile(a, 99):.2f}' for g, a in out.items()), flush=True)
    return out

def keep(f, a):
    """Saved under another name first: a file that is there is a whole file."""
    np.save(f + '.part.npy', a); os.replace(f + '.part.npy', f)

def shoot_strips(path, names, n=3, lap=40):
    """A whole frame in n strips, one above the other, blended where they overlap: a third of the memory."""
    r = bpy.context.scene.render; w, h = r.resolution_x, r.resolution_y; acc = {g: np.zeros((h, w, 3), np.float32) for g in names}; wt = np.zeros((h, 1, 1), np.float32); t = time.time()
    for k in range(n):
        y0, y1 = max(0, h * k // n - lap), min(h, h * (k + 1) // n + lap); part = shoot(f'{path}_strip{k}', names, (0, y0 / h, 1, y1 / h), quiet=True); a = next(iter(part.values())); q, c = a.shape[:2]; y0 = y1 - q; assert 0 <= y0 and w - c in (0, 1), a.shape     # a crop may lose its top row or right column
        ramp = np.ones(q, np.float32); m = np.arange(q, dtype=np.float32)
        if k: ramp = np.minimum(ramp, np.clip((m + .5) / (2 * lap), 0, 1))
        if k < n - 1: ramp = np.minimum(ramp, np.clip((q - m - .5) / (2 * lap), 0, 1))
        ramp = np.maximum(ramp, 1e-4)[:, None, None]; wt[y0:y1] += ramp
        for g in names: a = part[g]; a = np.pad(a, ((0, 0), (0, w - c), (0, 0)), 'edge') if c < w else a; acc[g][y0:y1] += a * ramp
        [os.remove(f'{path}_strip{k}_{g}.npy') for g in names]
    for g in names: acc[g] /= wt; keep(f'{path}_{g}.npy', np.minimum(acc[g], 6e4).astype(np.float16))
    print(f'SHOT {os.path.basename(path)} {time.time() - t:.1f}s ' + ' '.join(f'{g} {a.mean():.4f}/{np.percentile(a, 99):.2f}' for g, a in acc.items()), flush=True); return acc
