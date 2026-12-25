"""Showcase: a walled Azure town under Crimson siege, every element at true relative scale."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from assets import *; from render import *
from terrain import sm, n2
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); out = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; R = random.Random(4); CACHE = {}; FOOT = []
def coast(y): return 27.5 + 1.6 * n2(0, y, .09, 2)
def seg(x, y, pts):
    p = Vector((x, y)); best = 99
    for a, b in zip(pts, pts[1:]): a, b = Vector(a), Vector(b); t = max(0, min(1, (p - a).dot(b - a) / (b - a).length_squared)); best = min(best, (p - a - (b - a) * t).length)
    return best
ROADS = [[(-3, -60), (0, -30), (0, -14), (1, -4), (8, -3), (17, -1), (24, 1)], [(1, -4), (-4, 2), (-6, 8)], [(-4, 2), (-13, -5), (-26, -6)], [(17, -1), (15, 16), (12, 30)], [(-26, -6), (-34, 6)]]
def H(x, y):
    w = sm(-17, -24, y); z = -.05 + .02 * n2(x, y, .5, 1) + w * .28 * n2(x, y, .12, 5); d = x - coast(y)
    z = lerp(z, -1.7, sm(-1.2, 5.0, d)); return z - .05 * (1 - sm(.3, 1.6, min(seg(x, y, r) for r in ROADS)))
def mask(x, y, z):
    d = min(seg(x, y, r) for r in ROADS); w = 1 - sm(.8, 2.4, d + .8 * n2(x, y, .5, 8)); tr = .75 * sm(-.25, .55, n2(x, y, .16, 3)) * (1 if y < -17 else .75); c = x - coast(y)
    return (max(w, tr * (1 - sm(-6, -2, c))), sm(-3.2, -1.4, c + .8 * n2(x, y, .4, 4)), 0)
b = B(9); b.ao = False; W = 150; b.land(lambda u, v: Vector(((u - .5) * W, (v - .5) * W, H((u - .5) * W, (v - .5) * W))), 250, 250, lambda p, u, v: mask(p.x, p.y, p.z)); b.pebbles(1500, lambda: (R.uniform(-50, 27), R.uniform(-48, 45)), H, (.03, .10))
g = bpy.data.objects.new('Ground', b.mesh('Ground')); sc.collection.objects.link(g)
w = B(3); w.ao = False; w.pool(lambda u, v: (23 + u * 56, (v - .5) * 150, -.55), 220, 420, lambda x, y: -.55 - H(x, y), .055, .20); o = bpy.data.objects.new('Sea', w.mesh('Sea')); sc.collection.objects.link(o)


def put(n, x, y, rot=0, z=None, clear=True, k=1):
    key = (kit.FACTION, n)
    if key not in CACHE:
        a = make(n); bpy.context.view_layer.update(); bb = [Vector(c) + ob.location for ob in a.objs for c in ob.bound_box]; CACHE[key] = a.col, max(max(abs(p.x), abs(p.y)) for p in bb)
    col, r = CACHE[key]; e = bpy.data.objects.new(n, None); e.instance_type = 'COLLECTION'; e.instance_collection = col; e.empty_display_size = .2; e.location = (x, y, H(x, y) + .02 if z is None else z); e.rotation_euler[2] = D(rot); e.scale = [k] * 3; sc.collection.objects.link(e)
    if clear: FOOT.append((x, y, r, n))
    return e


for n, x, y, r in (('town_center', 9, 6, 0), ('castle', -10, 18, 0), ('barracks', -20, 1, 0), ('blacksmith', -7, -5, 0), ('market', 9, -8, 0), ('house_tile', 20, 9, 90), ('house_thatch', 21, 17, 90), ('house_tile', 9, 21, 0), ('house_thatch', 3, 29, 0), ('windmill', 14, 38, 0), ('farm', 25, 30, 0), ('house_thatch', -32, 14, 0), ('stables', -34, -4, 0), ('shipyard', 26, -8, 90), ('academy', -26, 25, 0), ('house_thatch', 19, -7, 0), ('well', 2, 1, 0), ('lumber_mill', -40, 26, 0), ('corn_field', -46, 12, 0), ('wheat_field', -46, 3, 0), ('gold_mine', -44, -5, 0), ('cathedral', -12, 40, 0)): put(n, x, y, r)
for i in range(-14, 7):
    x = i * 4 + 2
    if i in (-1, 0): continue
    put('stone_wall_breach' if i == -6 else 'stone_wall', x, -14, 0, 0, False)
put('stone_gate', 0, -14, 0, 0); [put('stone_wall_tower', x, -14, 0, 0) for x in (-34, -14, 13, 25)]
def group(n, x, y, c, r, dx=1.25, dy=1.35, rot=0, j=.12): [put(n, x + (i - (c - 1) / 2) * dx + R.uniform(-j, j), y + (q - (r - 1) / 2) * dy + R.uniform(-j, j), rot + R.uniform(-5, 5), None, False) for i in range(c) for q in range(r)]
group('archer', -8, -11.2, 6, 1); group('swordsman', 3, -9.6, 3, 2); group('royal_guard', -4, 9.5, 4, 1); put('king', -4, 7.6, 0, None, False); put('rook_commander', -2.6, 7.5, 0, None, False); group('spearman', -20, -8.5, 6, 2); group('heavy_knight', -9, 3, 3, 1, 2)
for n, x, y, r in (('villager_f', 5, -2, 40), ('villager_m', 3.4, .4, 100), ('carrier_wood', -28, -6, 90), ('carrier_sack', 14, -2, -90), ('merchant', 12, -3.2, 20), ('farmer', 21, 26, 0), ('smith', -5.4, -9, 30), ('carrier_gold', 16.5, 6, 0), ('builder', 23, -2, 90), ('villager_f', 15, 13, 180), ('horse', -30, -9.5, 60), ('cow', 17, 27, 40), ('sheep', 18, 24, 90), ('sheep', 19.3, 24.6, 60), ('supply_cart', 15.2, 18, 180), ('barrel', 13, 0, 0), ('crate', 22.5, -3, 20)): put(n, x, y, r, None, False)
for m in [m for m in bpy.data.materials if m.name in kit.FACTIONS['azure'] or m.name in kit.MATS and 'team' in m.name]: m.name = 'azure_' + m.name
kit.FACTION = 'crimson'
group('pikeman', -25, -27, 8, 3, rot=180); group('musketeer', -10, -26, 8, 2, rot=180); group('crimson_doppel', -33, -22, 4, 2, rot=180); group('light_cavalry', 9, -29, 4, 2, 2, 3.4, 180); group('standard_bearer', -17.5, -26, 1, 1, rot=180); put('officer', -17, -23.5, 180, None, False)
for n, x, y, r in (('siege_tower', -26, -19.5, 180), ('trebuchet_crewed', -20, -35, 180), ('cannon_crewed', -8, -31, 180), ('cannon_crewed', -4, -31, 180), ('cannon', -1, -31.5, 180), ('ram_crewed', 0, -20.5, 180), ('turtle_engine', 10, -21.5, 180), ('tent', -33, -34, 160), ('supply_cart', -12, -37, 90)): put(n, x, y, r, None, False)
FOOT += [(-22, -28, 9, 'army'), (-8, -29, 8, 'army'), (9, -26, 6, 'army')]
put('ornithopter', -24, -8, 200, 14, False); kit.FACTION = 'azure'
for n, x, y, r in (('galleon', 38, -5, 12), ('cog', 37, 14, 190), ('fishing_boat', 32, 24, 60)): put(n, x, y, r, -.55, False)
free = lambda x, y, m=0: all(max(abs(x - a), abs(y - q)) > r + m for a, q, r, _ in FOOT) and min(seg(x, y, r) for r in ROADS) > 1.8 + m * .5 and x < coast(y) - 3.5 and abs(y + 14) > 2.2 + m
for _ in range(900):
    x, y = R.uniform(-58, 26), R.uniform(-55, 58); wood = n2(x, y, .06, 6) > .12 or x + y < -62 or y - x > 44
    if free(x, y, .6) and (wood or R.random() < .035): n = R.choice(['pine', 'pine', 'pine', 'oak', 'oak_large', 'cypress'] if wood else ['oak', 'pine', 'bush', 'rocks']); put(n, x, y, R.uniform(0, 360), None, True, R.uniform(.8, 1.15)); FOOT[-1] = (x, y, 1.1, n)
TU = []
for i in range(10):
    q = B(40 + i); [q.tuft(q.r.uniform(-.7, .7), q.r.uniform(-.7, .7), 0, q.r.uniform(.12, .36), 16, .15) for _ in range(6)]; c = bpy.data.collections.new(f'tuft{i}'); c.objects.link(bpy.data.objects.new(f'tuft{i}', q.mesh(f'tuft{i}'))); TU.append(c)
for _ in range(6500):
    x, y = R.uniform(-60, 26), R.uniform(-55, 55)
    if max(mask(x, y, 0)) < .45 and all(max(abs(x - a), abs(y - q)) > r for a, q, r, n in FOOT if r > 2.5 and n != 'army'): e = bpy.data.objects.new('tuft', None); e.instance_type = 'COLLECTION'; e.instance_collection = R.choice(TU); e.empty_display_size = .05; e.location = (x, y, H(x, y)); e.rotation_euler[2] = R.uniform(0, 6); e.scale = [R.uniform(.7, 1.2)] * 3; sc.collection.objects.link(e)
w_ = int(os.environ.get('W', 1600)); setup(sc, w_, w_ * 9 // 16, samples=int(os.environ.get('SPP', 16))); iso_cam(sc, (float(os.environ.get('CX', -1)), float(os.environ.get('CY', 0)), 2), float(os.environ.get('VIEW', 84)))
if os.environ.get('SAVE'): bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'library', 'kingdom_scene.blend'), compress=True)
sc.render.filepath = out; t = time.time(); bpy.ops.render.render(write_still=True); print('RENDER', time.time() - t)
