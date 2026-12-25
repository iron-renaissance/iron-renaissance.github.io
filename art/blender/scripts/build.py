"""Build one category into a .blend library: blender -b --factory-startup -P build.py -- units
FACTION=azure|crimson|lagoon chooses the livery. Neutral categories are written once."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from assets import *; from render import *
NEUTRAL = {'nature', 'terrain', 'props', 'animals'}
cat = sys.argv[sys.argv.index('--') + 1]; LIB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'library')
out = os.path.join(LIB, *([] if cat in NEUTRAL else [kit.FACTION]), cat + '.blend'); os.makedirs(os.path.dirname(out), exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; t0 = time.time(); items = []
for n in names(cat):
    a = make(n); sc.collection.children.link(a.col); bpy.context.view_layer.update()
    bb = [o.matrix_world @ Vector(c) for o in a.objs if '.wake' not in o.name for c in o.bound_box]; items.append((n, a, max(math.hypot(p.x, p.y) for p in bb)))
    a.col.asset_mark(); a.col.asset_data.description = label(n); a.col.asset_data.tags.new(cat); cat in NEUTRAL or a.col.asset_data.tags.new(kit.FACTION)
cols = math.ceil(math.sqrt(len(items))); y = 0; ext = []
notes = bpy.data.collections.new('_labels'); sc.collection.children.link(notes)
for i in range(0, len(items), cols):
    row = items[i:i + cols]; R = max(q[2] for q in row); x = 0; y -= R
    for n, a, r in row:
        x += r + .5; a.root.location = (x, y, 0); o = text(sc, label(n), (x, y - R - .5, .02), max(.16, min(.7, r * .16)), (0, 0, 0), (.05, .05, .05)); sc.collection.objects.unlink(o); notes.objects.link(o); x += r + .5
    ext.append(x); y -= R + 1.6
setup(sc, 1920, 1080); iso_cam(sc, (max(ext) / 2, y / 2, 0), max(max(ext), -y) * 1.35); sc.frame_end = 97; sc.unit_settings.system = 'METRIC'
for s in bpy.data.screens:
    for ar in s.areas:
        for sp in ar.spaces:
            if sp.type == 'VIEW_3D': sp.shading.type = 'MATERIAL'; sp.clip_end = 2000
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print(f'SAVED {out[len(LIB) + 1:]} assets {len(items)} polys {sum(len(o.data.polygons) for _, a, _ in items for o in a.objs)} actions {len(bpy.data.actions)} MB {os.path.getsize(out) / 1e6:.1f} s {time.time() - t0:.0f}')
