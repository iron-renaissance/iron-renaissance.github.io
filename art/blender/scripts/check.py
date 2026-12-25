"""Build assets without rendering; report failures, polygon counts and height in soldiers.
blender -b --factory-startup -P check.py -- [shard/of] [category ...]   (default: every asset, wall damage and ruins)"""
import sys, os, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from assets import *
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
i, n_ = (int(q) for q in args.pop(0).split('/')) if args and '/' in args[0] else (0, 1)
todo = [n for c in (args or sorted({r['cat'] for r in REG.values()}) + ['wall_damage', 'ruins']) for n in names(c)][i::n_]; bad = []
for n in todo:
    try:
        a = make(n); zs = [v.co.z + o.location.z for o in a.objs if o.type == 'MESH' for v in o.data.vertices]
        if not zs: raise ValueError('empty model')
        print(f"OK {REG[n.split('__')[0]]['cat']:9} {n:32} polys {sum(len(o.data.polygons) for o in a.objs if o.type == 'MESH'):6} height {max(zs):5.1f} m = {max(zs) / 1.9:4.1f} soldiers", flush=True)
        for o in a.objs: m = o.data; bpy.data.objects.remove(o); isinstance(m, bpy.types.Mesh) and m.users == 0 and bpy.data.meshes.remove(m)
    except Exception as e: bad.append(n); print('FAIL', n, repr(e), flush=True); traceback.print_exc(limit=-2)
print('TOTAL', len(todo), 'FAILED', len(bad), bad)
