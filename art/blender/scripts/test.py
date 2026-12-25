"""Labelled contact sheets. One process renders many sheets, because Metal compiles the shaders once per process.
blender -b --factory-startup -P test.py -- <out.png> name1 name2 ... [-- <out2.png> name3 ...]
cat:units or cat:units:0-12 selects a category. Env: SPP, W, FIT, ANIM, FRAME, FACTION."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from assets import *; from render import *
names_of = names; AN = os.environ.get('ANIM')


def sheet(out, names):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for c in list(bpy.data.collections): bpy.data.collections.remove(c)
    for m in list(bpy.data.meshes): m.users == 0 and bpy.data.meshes.remove(m)
    sc = bpy.context.scene
    if names[0].startswith('cat:'): c, _, rg = names[0][4:].partition(':'); names = names_of(c); lo, hi = (int(q) for q in rg.split('-')) if rg else (0, 999); names = names[lo:hi]
    if not names: return
    cols = math.ceil(math.sqrt(len(names) * 1.5)); items = []; t0 = time.time()
    for n in names:
        a = make(n); a.name in sc.collection.children or sc.collection.children.link(a.col); bpy.context.view_layer.update()
        bb = [o.matrix_world @ Vector(c) for o in a.objs if '.wake' not in o.name for c in o.bound_box]; items.append((n, a.root, max(max(math.hypot(p.x, p.y) for p in bb), max(p.z for p in bb) * .62)))
    cell = max(1.9 * i[2] for i in items); rt = Vector((math.cos(D(45)), math.sin(D(45)), 0)); fw = Vector((-rt.y, rt.x, 0)); fit = os.environ.get('FIT', '1') == '1'
    for i, (n, root, R) in enumerate(items):
        arm = next((o for o in root.children if o.type == 'ARMATURE'), None)
        if arm and AN: c = REG[n.split('__')[0]]['kw'].get('cls'); act_ = next((x for x in bpy.data.actions if f'{c}_{AN}' in x.name and not (c == 'horse' and 'mounted' in x.name)), None); act_ and units.use(arm, act_)
        root.scale = [cell / 1.9 / R * .95 if fit else 1] * 3; root.location = rt * (i % cols) * cell + fw * -(i // cols) * cell * 1.5
        text(sc, label(n), root.location - fw * cell * .72 + Vector((0, 0, .015)), cell * .062, (0, 0, D(45)))
    rows = math.ceil(len(items) / cols); cols = min(cols, len(items)); ctr = rt * (cols - 1) * cell / 2 - fw * (rows - 1) * cell * .75
    W = int(os.environ.get('W', 1150)); Wm = cols * cell * 1.04; Hm = (rows * 1.5 * math.sin(D(40)) + .45) * cell; setup(sc, W, int(W * Hm / Wm), samples=int(os.environ.get('SPP', 24)))
    low = -2.6 if any(REG[n.split('__')[0]]['cat'] == 'terrain' or n.startswith(('moat', 'ditch', 'fishing_docks')) for n in names) else 0
    b = B(); b.ao = False; b.land(lambda u, v: Vector(((u - .5) * 40 * cell, (v - .5) * 40 * cell, low)), 2, 2, lambda p, u, v: (0, 0, 0)); g = bpy.data.objects.new('g', b.mesh('g')); sc.collection.objects.link(g)
    iso_cam(sc, ctr + Vector((0, 0, cell * .2)), max(Wm, Hm)); sc.frame_set(int(os.environ.get('FRAME', 1))); t1 = time.time()
    sc.render.filepath = out; bpy.ops.render.render(write_still=True); print(f'SHEET {os.path.basename(out)} {len(items)} assets build {t1 - t0:.0f} s render {time.time() - t1:.0f} s', flush=True)


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); args = sys.argv[sys.argv.index('--') + 1:]; cur = []
    for a in args + ['--']:
        if a == '--': cur and sheet(cur[0], cur[1:]); cur = []
        else: cur.append(a)
