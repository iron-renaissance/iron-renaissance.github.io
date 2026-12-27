"""Derive construction, damage and ruin versions of any building from its finished mesh."""
from kit import *
from buildings import flame
ROOF = {'tile', 'slate', 'thatch', 'turf', 'turf2'}
STAGES = {'build0': 'staked-out site', 'build1': 'foundation', 'build2': 'framing', 'build3': 'roofing', 'damaged': 'damaged', 'ruin': 'destroyed', 'wreck': 'destroyed while under construction'}
WALL_STAGES = {'worn': 'worn (60-70%)', 'weakened': 'weakened', 'critical': 'critical', 'ruin': 'destroyed'}
ABANDONED = {'abandoned': 'abandoned, repairable'}
LABELS = {**STAGES, **WALL_STAGES, **ABANDONED}


def merged(a):
    """All parts of a finished asset as one bmesh plus its material names."""
    bm = bmesh.new(); names = []
    for ob in a.objs:
        me = ob.data.copy(); me.transform(Matrix.Translation(ob.location) @ ob.rotation_euler.to_matrix().to_4x4()); ix = []
        for m in me.materials:
            if m.name not in names: names.append(m.name)
            ix.append(names.index(m.name))
        me.polygons.foreach_set('material_index', [ix[p.material_index] for p in me.polygons]); bm.from_mesh(me); bpy.data.meshes.remove(me)
    return bm, names


def slice_big(bm, step, axes='xyz', lim=.12, off=0, sel=None):
    lo = [min(v.co[i] for v in bm.verts) for i in range(3)]; hi = [max(v.co[i] for v in bm.verts) for i in range(3)]
    for ax in axes:
        i = 'xyz'.index(ax); no = Vector((0, 0, 0)); no[i] = 1; q = math.ceil(lo[i] / step) * step + off
        while q < hi[i]:
            fs = [f for f in bm.faces if (sel is None or sel(f)) and f.calc_area() > lim and min(v.co[i] for v in f.verts) < q - 1e-3 < q + 1e-3 < max(v.co[i] for v in f.verts)]
            if fs:
                geo = set(fs) | {e for f in fs for e in f.edges} | {v for f in fs for v in f.verts}; co = Vector((0, 0, 0)); co[i] = q; bmesh.ops.bisect_plane(bm, geom=list(geo), plane_co=co, plane_no=no)
            q += step


LINES = {'palisade_wall', 'palisade_gate', 'stone_wall', 'stone_gate', 'stone_wall_tower', 'wooden_spikes'}
def scaffold(b, x0, x1, y0, y1, h):
    lv = [1.7 + 1.75 * i for i in range(max(1, int((h - .6) / 1.75)))]; top = lv[-1] + .95
    for (ax, ay), (bx, by), (ox, oy) in (((x0, y0), (x1, y0), (0, -1)), ((x1, y0), (x1, y1), (1, 0)), ((x1, y1), (x0, y1), (0, 1)), ((x0, y1), (x0, y0), (-1, 0))):
        p, q, o = Vector((ax, ay, 0)), Vector((bx, by, 0)), Vector((ox, oy, 0)); L = (q - p).length; n = max(2, round(L / 2)); d = (q - p) / n
        for i in range(n + 1):
            if n > 3 and i % 5 == 4 and ox == 0: continue
            for w in (.35, 1.15): c = p + d * i + o * w; b.rod(c, c + Vector((0, 0, top + b.r.uniform(-.3, .25))), .055, 'wood', seg=6)
            for z in lv: b.beam(p + d * i + o * .3 + Vector((0, 0, z - .08)), p + d * i + o * 1.22 + Vector((0, 0, z - .08)), .08, 'wood')
        for z in lv:
            for i in range(n):
                if b.r.random() < .16: continue
                for k in range(3): a = p + d * i + o * (.45 + .27 * k) + Vector((0, 0, z)); b.beam(a - d * .03, a + d * 1.03 + Vector((0, 0, b.r.uniform(-.02, .04))), .24, 'plank', h=.05)
            b.beam(p + o * 1.17 + Vector((0, 0, z + .8)), q + o * 1.17 + Vector((0, 0, z + .8)), .06, 'wood')
        for i in range(0, n, 2): b.beam(p + d * i + o * 1.2 + Vector((0, 0, .1)), p + d * (i + 1) + o * 1.2 + Vector((0, 0, lv[0])), .07, 'wood')
        m = p + d * (n // 2 + .3) + o * 1.5
        for s_ in (-.2, .2): b.rod(m + d.normalized() * s_ + o * .4, m + d.normalized() * s_ - o * .25 + Vector((0, 0, lv[0] + .7)), .035, 'plank', seg=5)
        for k in range(int(lv[0] / .32) + 1): t = (k + .5) * .32 / (lv[0] + .7); c = (m + o * .4).lerp(m - o * .25 + Vector((0, 0, lv[0] + .7)), t); b.beam(c - d.normalized() * .2, c + d.normalized() * .2, .045, 'plank')


def site(b, x0, x1, y0, y1):
    """Pegs and string lines, spoil from the footings and the first deliveries."""
    e = .7; C = [(x0 - e, y0 - e), (x1 + e, y0 - e), (x1 + e, y1 + e), (x0 - e, y1 + e)]
    for i, (x, y) in enumerate(C):
        for dx, dy in ((.5, 0), (0, .5)): sx, sy = (1 if x < (x0 + x1) / 2 else -1), (1 if y < (y0 + y1) / 2 else -1); b.rod((x + dx * sx, y + dy * sy, -.1), (x + dx * sx, y + dy * sy, .85), .045, 'wood', seg=6)
        X, Y = C[(i + 1) % 4]; b.rod((x, y, .7), (X, Y, .7), .012, 'rope', seg=4)
    n = int((x1 - x0) * 1.6)
    for i in range(n): x = lerp(x0, x1, (i + b.r.random()) / n); b.blob((x, y1 + 1.2 + b.r.uniform(-.3, .3), .05), b.r.uniform(.16, .36), 'rock', .5, 2.2, 8, 6)
    for _ in range(26): a_, q = b.r.uniform(0, TAU), abs(b.r.gauss(0, .5)); b.blob((x0 - 1.7 + math.cos(a_) * q, y0 + 1 + math.sin(a_) * q, .04 + max(0, .5 - q * .5)), b.r.uniform(.12, .26), 'rock', .5, 2.2, 8, 6)
    for i in range(3): x = lerp(x0, x1, .3 + i * .1); b.beam((x, y0 - 1.1, .02), (x + .1, y0 - .55, 1.1), .035, 'wood')


def stage(a, kind):
    """Replace a finished asset's parts with one derived stage mesh."""
    bm, names = merged(a); ground = {i for i, n in enumerate(names) if n in ('terrain', 'grass')}; roof = {i for i, n in enumerate(names) if n in ROOF}; b = B(a.seed + len(kind)); b.ao = False; sd = b.r.uniform(0, 90)
    body = [v.co for f in bm.faces if f.material_index not in ground for v in f.verts]; zs = sorted(p.z for p in body); h = zs[int(len(zs) * .985)]
    lowq = [p for p in body if .6 < p.z < max(1.6, h * .5)] or body; xs, ys = sorted(p.x for p in lowq), sorted(p.y for p in lowq); k = lambda L, t: L[min(len(L) - 1, int(len(L) * t))]; x0, x1, y0, y1 = k(xs, .03), k(xs, .97), k(ys, .03), k(ys, .97)
    if kind in ('worn', 'weakened', 'critical', 'abandoned'): slice_big(bm, .34 if h < 6 else .55, 'xyz')
    if kind == 'build0': slice_big(bm, .3, 'z', off=.02)
    if kind in ('build1', 'build2', 'build3', 'ruin', 'wreck'): slice_big(bm, .42 if kind == 'ruin' else .6, 'xyz' if kind in ('ruin', 'wreck') else 'z')
    tint = bm.loops.layers.float_color.get('Tint'); drop = []
    if kind in ('build2', 'build3', 'wreck'):  # roof planes become bare rafters
        for off in (0, .17): slice_big(bm, .62, 'x', .0, off, lambda f: f.material_index in roof)
    if kind == 'damaged': slice_big(bm, .5, 'xyz', .3, sel=lambda f: f.material_index in roof)
    if 'fresh' not in names: names.append('fresh')
    if 'char' not in names: names.append('char')
    N3 = lambda c, f: noise.noise(Vector((c.x * f + sd, c.y * f, c.z * f)))
    for f in bm.faces:
        g = f.material_index in ground; c = f.calc_center_median(); r = f.material_index in roof; nm = names[f.material_index]; q = 1.0
        if kind == 'build0':
            if not g and c.z > .30: drop.append(f)
        elif kind == 'build3':
            if r and c.x > lerp(x0, x1, .5) + 1.2 * N3(c, .3):
                if (c.x / .62) % 1 > .17 / .62: drop.append(f)
                else: f.material_index = names.index('fresh'); q = 1.1
            elif nm in ('team', 'glow', 'smokewhite', 'gold'): drop.append(f)
        elif kind == 'wreck':
            lim = h * (.34 + .5 * noise.noise(Vector((c.x * .30 + sd, c.y * .30, 0)))) + .5 * N3(c, 1.3)
            if r or not g and (c.z > max(.4, lim) or nm in ('team', 'glow', 'smokewhite', 'glass', 'gold', 'canvas')): drop.append(f)
            else:
                q = (.8 if g else .72) * (1 + .4 * N3(c, 1.1))
                if nm in ('timber', 'plank', 'log') and not g: f.material_index = names.index('char' if N3(c, .5) > .12 else 'fresh')
        elif kind == 'build1':
            if not g and c.z > max(.9, h * .22) + .45 * math.floor(2.2 * noise.noise(Vector((c.x * .5 + sd, c.y * .5, 0)))) : drop.append(f)
        elif kind == 'build2':
            if r:
                if (c.x / .62) % 1 > .17 / .62: drop.append(f)
                else: f.material_index = names.index('fresh'); q = 1.1
            elif not g and c.z > h * .80 or nm in ('team', 'glow', 'smokewhite', 'glass'): drop.append(f)
            elif nm in ('timber', 'plank', 'log') and not g: f.material_index = names.index('fresh')
        elif kind == 'damaged':
            n = N3(c, .45)
            if r and n > .16: drop.append(f)
            elif nm in ('glow', 'smokewhite'): drop.append(f)
            elif not g: q = max(.30, 1 - 1.5 * max(0, n + .12))
        elif kind == 'ruin':
            lim = h * (.16 + .30 * max(-.4, noise.noise(Vector((c.x * .33 + sd, c.y * .33, 0))) * 1.7) ) + .5 * N3(c, 1.3)
            if not g and (r or c.z > max(.35, lim) or nm in ('team', 'glow', 'glass', 'smokewhite', 'gold', 'canvas')): drop.append(f)
            else: q = (.62 if g else .55) * (1 + .5 * N3(c, 1.1))
        elif kind in ('worn', 'weakened', 'critical', 'abandoned'):
            sev = {'worn': .0, 'weakened': .42, 'critical': .80, 'abandoned': .50}[kind]; n = N3(c, .75) + .5 * N3(c, 2.3); up = max(0, min(1, c.z / max(.1, h))); crack = abs(noise.noise(Vector((c.x * .9 + sd, c.y * .9, c.z * .55 + 9)))) < .030 + .035 * sev
            if not g:
                if sev and n * .8 + up * .75 > 1.12 - sev * .72 and (up > .32 or kind == 'critical' and n > .42): drop.append(f)
                elif nm in ('glow', 'smokewhite') or kind == 'abandoned' and nm in ('team', 'gold', 'canvas', 'glass'): drop.append(f)
                else: q = (.34 if crack else 1) * max(.42, 1 - (.35 + .5 * sev) * max(0, n + .15))
        if q != 1 and tint:
            for l in f.loops: t = l[tint]; l[tint] = (t[0] * q, t[1] * q * .98, t[2] * q * .95, 1)
    bmesh.ops.delete(bm, geom=drop, context='FACES')
    if kind in ('build0', 'build1'):  # several floors lay at the same height, shaded each other and came out black: dug earth, face up, a hair apart
        if 'soil' not in names: names.append('soil')
        low = [f for f in bm.faces if f.material_index not in ground and abs(f.normal.z) > .9 and f.calc_center_median().z < .05 and f.calc_area() > .3]
        for f in low: f.material_index = names.index('soil')
        bmesh.ops.split_edges(bm, edges=list({e for f in low for e in f.edges}))
        for i, f in enumerate(sorted(low, key=lambda f: -f.calc_area())):
            for v in f.verts: v.co.z = .10 + .003 * min(i, 30)
            if f.normal.z < 0: f.normal_flip()
        if tint:
            for f in low:
                for l in f.loops: l[tint] = (.60, .58, .50, 1)
    if kind == 'critical':  # leaning before collapse
        for v in bm.verts:
            if v.co.z > .1: v.co.y -= .085 * v.co.z * (1 + .5 * noise.noise(Vector((v.co.x * .5 + sd, 0, 0)))); v.co.z -= .02 * v.co.z
    rnd = lambda e=0: (b.r.uniform(x0 - e, x1 + e), b.r.uniform(y0 - e, y1 + e)); area = max(4, (x1 - x0) * (y1 - y0))
    if kind.startswith('build') and a.name.split('__')[0] in LINES:
        if kind == 'build0': b.stones((x0 + .4, y0 - .9, 0), 2, .3) if 'stone' in names else b.logs((x0 + .8, y0 - .9, 0), 3, 2, .1)
        else: [b.rod((x, y0 - .55, 0), (x, y0 - .55, h * .75), .05, 'wood', seg=6) for x in (lerp(x0, x1, .15), (x0 + x1) / 2, lerp(x0, x1, .85))]; b.beam((x0, y0 - .4, h * .5), (x1, y0 - .4, h * .5), .3, 'plank', h=.05)
    elif kind == 'build0':
        site(b, x0, x1, y0, y1); b.logs((x1 + .6, y0 - 2, 0), 3, 2, .14); b.stones((x0 + 1, y0 - 2.1, 0), 3, .36); b.planks((x1 + 2.0, (y0 + y1) / 2, 0), 5, 2, 90)
    elif kind == 'wreck':
        for _ in range(int(min(170, 24 + area * 1.3))):  # the scaffold comes down as a tangle of poles and boards
            x, y = rnd(1.5); aa = b.r.uniform(0, TAU); L = b.r.uniform(1.0, 3.2); z = b.r.uniform(.04, .5); up = b.r.uniform(-.05, .5) if b.r.random() < .75 else b.r.uniform(.8, 2.0); q = (x + math.cos(aa) * L, y + math.sin(aa) * L, max(.05, z + up))
            if b.r.random() < .5: b.rod((x, y, z), q, .055, b.r.choice(['wood', 'wood', 'char']), seg=6)
            else: b.beam((x, y, z), q, .22, b.r.choice(['plank', 'plank', 'fresh', 'char']), h=.045)
        for x, y in ((x0 - .4, y0 - .9), (x1 + .8, y0 - .3), (x0 - .8, y1), (x1 + .5, y1 + .6)): b.rod((x, y, 0), (x + b.r.uniform(-.5, .5), y + b.r.uniform(-.4, .4), h * b.r.uniform(.3, .6)), .055, 'wood', seg=6)
        for _ in range(int(min(130, area * 1.2))): x, y = rnd(1.1); s_ = b.r.uniform(.1, .34); b.box((x, y, 0), (s_ * 1.35, s_, s_ * .8), b.r.choice(['cut2', 'cut', 'stone2', 'rock']), rot=[b.r.uniform(-40, 40) for _ in range(3)], ch=.03, jit=.3)
        b.logs((x1 + .2, y0 - 2, 0), 3, 1, .14)
    elif kind.startswith('build'):
        scaffold(b, x0, x1, y0, y1, max(2.4, h * {'build1': .36, 'build2': .72, 'build3': .5}[kind])); X, Y = x1 + 2.2, y0 - 2.0
        b.logs((X - 2, Y, 0), 3, 2, .14); b.stones((x0 + 1, Y - .1, 0), 3, .36); b.planks((x1 + 2.3, (y0 + y1) / 2, 0), 5, 2, 90); b.barrel((X, Y + .4, 0), .24, .6)
        if h > 4.5: b.crane((x0 - 2.4, y1 - .6, 0), max(4.2, h * .55), 2.6, -20)
    elif kind == 'ruin':
        for _ in range(int(min(420, area * 3.6))):
            x, y = rnd(.9); s_ = b.r.uniform(.12, .46); hh = max(0, 1 - max(abs(x - (x0 + x1) / 2) / (x1 - x0), abs(y - (y0 + y1) / 2) / (y1 - y0)) * 1.8) * h * .11; b.box((x, y, b.r.uniform(0, hh)), (s_ * 1.35, s_, s_ * .8), b.r.choice(['cut2', 'cut', 'stone2', 'cut2', 'rock']), rot=[b.r.uniform(-40, 40) for _ in range(3)], ch=.03, jit=.3)
        for _ in range(int(min(40, 5 + area * .3))): x, y = rnd(.3); aa = b.r.uniform(0, TAU); L = b.r.uniform(1, 2.6); b.beam((x, y, .1), (x + math.cos(aa) * L, y + math.sin(aa) * L, b.r.uniform(.2, min(2.6, h * .3))), b.r.uniform(.10, .2), 'char' if b.r.random() < .75 else 'timber')
        x, y = rnd(-.8); b.smoke((x, y, .7), 1.0, 'smoke')
    elif kind in ('worn', 'weakened', 'critical', 'abandoned'):
        k = {'worn': 10, 'weakened': 34, 'critical': 80, 'abandoned': 60}[kind] * max(1, area / 9) ** .6; wood = 'cut2' not in names and 'stone' not in names
        for _ in range(int(k)):
            sg = b.r.choice((-1, 1)); x = b.r.uniform(x0, x1); y = (y0 if sg < 0 else y1) + sg * abs(b.r.gauss(.15, .4)); s_ = b.r.uniform(.05, .13 if kind == 'worn' else .32)
            if wood: a_ = b.r.uniform(0, TAU); b.beam((x, y, .05), (x + math.cos(a_) * s_ * 3, y + math.sin(a_) * s_ * 3, .05 + s_), s_ * .5, 'plank')
            else: b.box((x, y, 0), (s_ * 1.4, s_, s_ * .8), b.r.choice(['cut2', 'cut', 'stone2']), rot=[b.r.uniform(-35, 35) for _ in range(3)], jit=.3)
        if kind in ('weakened', 'critical') and h > 2: [b.beam((x, y0 - 1.0, 0), (x, y0 - .02, h * .55), .15, 'timber') for x in (lerp(x0, x1, .3), lerp(x0, x1, .7))]
        if kind == 'critical': b.smoke(((x0 + x1) / 2, y0 - .3, .3), .8, 'smokewhite')
        if kind == 'abandoned':
            for _ in range(int(area * .35) + 6):
                x, y = rnd(1.2); b.tuft(x, y, .06, b.r.uniform(.25, .6), 18, .22)
                if b.r.random() < .16: b.leaves((x, y, .35), (.5, .45, .45), 'leaf', 60, .13, mats=['leaf', 'leaf2'])
            for sg, yy in ((0, y0), (180, y1)):
                for i in range(3):
                    with b.at((lerp(x0, x1, (i + b.r.random()) / 3), yy, 0), sg): b.ivy(1.6, h * b.r.uniform(.4, .8), .06)
    else:
        hs = sorted((f.calc_center_median() for f in bm.faces if f.material_index in roof and N3(f.calc_center_median(), .45) > .10), key=lambda c: -c.z)
        for c in hs[::max(1, len(hs) // 3)][:3]: flame(b, c.x, c.y, c.z - .15, .8); b.smoke((c.x, c.y, c.z + .9), 1.0, 'smoke')
        for _ in range(26): x, y = rnd(1.0); s_ = b.r.uniform(.1, .3); b.box((x, y, 0), (s_ * 1.3, s_, s_ * .8), b.r.choice(['cut2', 'stone2', 'char']), rot=[b.r.uniform(-30, 30) for _ in range(3)]) if not (x0 < x < x1 and y0 < y < y1) else None
    me = bpy.data.meshes.new(f'{a.name}.{kind}'); bm.to_mesh(me); bm.free(); [me.materials.append(material(n)) for n in names]
    for o in a.objs: m = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m)
    o1 = bpy.data.objects.new(f'{a.name}.{kind}', me); o2 = bpy.data.objects.new(f'{a.name}.{kind}.site', b.mesh(f'{a.name}.{kind}.site')); a.objs = [o1, o2]
    for o in a.objs: a.col.objects.link(o); o.parent = a.root
