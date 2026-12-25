"""Fire simulated with Blender's own fluid solver and kept as grids of smoke and flame; fx.py lights them and packs the frames.
Run: Blender -b --factory-startup -P fire.py -- <out dir> <set> ...     sets: blaze0 blaze1 inferno"""
import bpy, sys, os, math, random, shutil, time
import numpy as np
from mathutils import Vector
A = sys.argv[sys.argv.index('--') + 1:]; OUT = A[0]; os.makedirs(OUT, exist_ok=True)
# size of the box in metres (x, y, z), resolution, first kept frame, kept frames, step, crossfade, picture height, sources (x, y, r, fuel)
SETS = {
    'blaze0': dict(box=(3.2, 2.4, 5.2), res=120, first=46, n=20, step=2, fade=6, px=208, src=[(-.45, 0, .34, 1.1), (.25, .1, .42, 1.3), (.75, -.1, .22, .9)], smoke=.5, seed=1),
    'blaze1': dict(box=(2.6, 2.2, 4.4), res=110, first=46, n=20, step=2, fade=6, px=176, src=[(-.2, 0, .30, 1.0), (.32, .1, .26, 1.1)], smoke=.4, seed=5),
    'inferno': dict(box=(5.6, 3.6, 7.6), res=136, first=52, n=20, step=2, fade=6, px=304, src=[(-1.25, 0, .5, 1.2), (-.2, .2, .7, 1.5), (.9, -.1, .55, 1.3), (1.6, .2, .3, 1.0)], smoke=1.1, seed=9),
}
def run(name, s):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; R = random.Random(s['seed']); X, Y, Z = s['box']; last = s['first'] + (s['n'] + s['fade']) * s['step']; sc.frame_start, sc.frame_end = 1, last; sc.render.fps = 24
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, Z / 2)); dom = bpy.context.object; dom.scale = (X, Y, Z); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    m = dom.modifiers.new('f', 'FLUID'); m.fluid_type = 'DOMAIN'; d = m.domain_settings; d.domain_type = 'GAS'; d.resolution_max = int(s['res'] * float(os.environ.get('RES', .62))); cache = os.path.join(OUT, 'cache_' + name); shutil.rmtree(cache, ignore_errors=True); d.cache_directory = cache; d.cache_type = 'ALL'; d.cache_frame_start, d.cache_frame_end = 1, last
    d.vorticity = .22; d.alpha = .6; d.beta = 2.2; d.burning_rate = .36 if not s.get('burst') else .5; d.flame_smoke = s['smoke']; d.flame_vorticity = .75; d.flame_ignition = 1.4; d.flame_max_temp = 2.8; d.use_dissolve_smoke = True; d.dissolve_speed = 34 if not s.get('burst') else 60; d.use_dissolve_smoke_log = True
    for k in ('use_collision_border_front', 'use_collision_border_back', 'use_collision_border_left', 'use_collision_border_right', 'use_collision_border_top'): setattr(d, k, False)
    for i, (x, y, r, fuel) in enumerate(s['src']):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=r, location=(x, y, .30 if not s.get('burst') else .9)); o = bpy.context.object; o.scale.z = .42 if not s.get('burst') else .8; o.hide_render = True
        q = o.modifiers.new('f', 'FLUID'); q.fluid_type = 'FLOW'; w = q.flow_settings; w.flow_type = 'BOTH'; w.density = 1.0 if s.get('burst') else .9; w.flow_behavior = 'INFLOW'; w.fuel_amount = fuel; w.surface_distance = .6
        tx = bpy.data.textures.new(f't{i}', 'CLOUDS'); tx.noise_scale = .30; w.use_texture = True; w.noise_texture = tx; w.texture_size = 1.0
        for f in range(1, last + 1, 5): w.texture_offset = f * .16 + i * 3; w.keyframe_insert('texture_offset', frame=f); w.fuel_amount = fuel * R.uniform(.55, 1.25); w.keyframe_insert('fuel_amount', frame=f)
        if s.get('burst'):
            w.use_initial_velocity = True; w.velocity_normal = 5.5; w.velocity_coord = (0, 0, 2.4)
            for f, v in ((1, True), (s['burst'], True), (s['burst'] + 1, False)): w.use_inflow = v; w.keyframe_insert('use_inflow', frame=f)
        else: w.use_initial_velocity = True; w.velocity_coord = (0, 0, 1.3)
    t = time.time(); bpy.context.view_layer.objects.active = dom; [o.select_set(o == dom) for o in sc.objects]; bpy.ops.fluid.bake_all(); print('FIRE baked', name, f'{time.time() - t:.0f}s', flush=True)
    dg = bpy.context.evaluated_depsgraph_get(); raw = []
    for i in range(s['n'] + s['fade']):
        sc.frame_set(s['first'] + i * s['step']); e = dom.evaluated_get(bpy.context.evaluated_depsgraph_get()).modifiers['f'].domain_settings; rx, ry, rz = e.domain_resolution; g = lambda k: (np.array(getattr(e, k), 'f4').reshape(rz, ry, rx).transpose(0, 2, 1) if len(getattr(e, k)) == rx * ry * rz else np.zeros((rz, rx, ry), 'f4')); raw.append((g('density_grid'), g('flame_grid')))
    np.savez_compressed(os.path.join(OUT, name + '.npz'), D=np.array([q[0] for q in raw], 'f2'), F=np.array([q[1] for q in raw], 'f2')); shutil.rmtree(cache, ignore_errors=True); print('FIRE done', name, raw[0][0].shape, f'{time.time() - t:.0f}s', flush=True)
for n in A[1:]: run(n, SETS[n])
