"""Break any finished model in three stages by cutting its real geometry: d1 battered, d2 holed and burning, d3 half collapsed.
The same impact points grow from stage to stage. a.hits holds the places where fire stands."""
from kit import *
import bmesh, random
from mathutils.bvhtree import BVHTree
ROOFS = {'tile', 'slate', 'thatch', 'turf', 'turf2'}; SKIP = {'terrain', 'grass', 'water', 'leaf', 'leaf2', 'foam', 'smoke', 'smokewhite', 'fire'}
THICK = {'stone', 'stone2', 'cut', 'cut2', 'plaster', 'cobble', 'brick'}
VIEW = Vector((math.sin(D(45)) * .87, -math.cos(D(45)) * .87, .5)).normalized()
CLOTH = {'team', 'team2', 'linen', 'white', 'canvas', 'ochre', 'red'} | {n for n, v in MATS.items() if v[3] == 'cloth'}  # on machines only the skin tears, the frame stays
def nz(p, f, s): return noise.noise(Vector((p.x * f + s, p.y * f - s, p.z * f + s * .6)))


def impacts(a, R, want, machine):
    """Places on the outer skin that the player can see, spread over the whole model."""
    V, F, mats = [], [], []; bpy.context.view_layer.update()
    for o in a.objs:
        M = o.matrix_world; n = len(V); V += [M @ v.co for v in o.data.vertices]; nm = [m.name for m in o.data.materials]
        for p in o.data.polygons: F.append([n + i for i in p.vertices]); mats.append(nm[p.material_index] if nm else '')
    use = [i for i, m in enumerate(mats) if m not in SKIP]; zs = sorted(V[F[i][0]].z for i in use); h = zs[int(len(zs) * .985)]; low = zs[0]
    tree = BVHTree.FromPolygons(V, F); tall = use if machine else [i for i in use if V[F[i][0]].z > h * .36]; xs, ys = sorted(V[F[i][0]].x for i in tall), sorted(V[F[i][0]].y for i in tall); k = lambda L, t: L[int((len(L) - 1) * t)]; box = (k(xs, .03), k(xs, .97), k(ys, .03), k(ys, .97)); size = max(box[1] - box[0], box[3] - box[2], (h - low) * .8)
    C, A = [], []
    for i in use:
        q = [V[j] for j in F[i]]; n = (q[1] - q[0]).cross(q[2] - q[0]); c = sum(q, Vector()) / len(q)
        for j in range(1, len(q) - 1): A.append((q[j] - q[0]).cross(q[j + 1] - q[0]).length); C.append((q[0], q[j], q[j + 1], n.normalized() if n.length else Vector((0, 0, 1)), mats[i]))
    out = []; r0 = max(.45, min(2.3, size * (.13 if not machine else .11)))
    for t in range(2600):
        if len(out) >= want: break
        p0, p1, p2, n, m = R.choices(C, A)[0]; u, v = R.random(), R.random()
        if u + v > 1: u, v = 1 - u, 1 - v
        p = p0 + (p1 - p0) * u + (p2 - p0) * v; n = n if n.dot(VIEW) > 0 else -n
        if n.dot(VIEW) < .22 or not machine and p.z < h * .30 or tree.ray_cast(p + VIEW * .06, VIEW)[0] is not None: continue
        if any((p - q[0]).length < r0 * (2.0 if t < 1400 else 1.35) for q in out): continue
        out.append((p, n, m, r0 * R.uniform(.75, 1.25)))
    return out, h, low, box, r0


def breaking(a, lv, machine=False):
    R = random.Random('break' + a.name.split('__')[0]); sd = R.uniform(0, 90); H, h, low, (x0, x1, y0, y1), r0 = impacts(a, R, 7, machine); H = H[:(0, 3, 5, 7)[lv]]; grow = (0, .84, 1.02, 1.24)[lv]; H = [(p, n, m, r * grow) for p, n, m, r in H]
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; side = R.choice((-1, 1)); dirn = (Vector((1, .15, 0)) if side > 0 else Vector((-.15, -1, 0))).normalized(); half = max(.5, abs(dirn.x) * (x1 - x0) / 2 + abs(dirn.y) * (y1 - y0) / 2); names = set()
    def fall(p):
        """Height above which the building has come down."""
        if lv < 2 or machine: return 1e9
        s = ((p.x - cx) * dirn.x + (p.y - cy) * dirn.y) / half; t = max(0, min(1, (s - (.40 if lv == 2 else -.30)) / (.55 if lv == 2 else .95))); t = t * t * (3 - 2 * t)
        return low + (h - low) * lerp(1.7, .62 if lv == 2 else .24, t) + r0 * (.55 * nz(p, .55 / r0, sd) + .30 * nz(p, 1.9 / r0, sd))
    def hole(p):
        """Below 1 the spot is gone; above, the distance to the edge in radii."""
        best = 9
        for q, n, m, r in H:
            d = p - q; k = d.length / r
            if k > 4: continue
            best = min(best, k * (1 + .55 * nz(p, 1.15 / r, sd) + .28 * nz(p, 3.1 / r, sd)))
        return best
    lip = []; step = max(.13, r0 * .26) if not machine else max(.05, r0 * .12); bones = []; done = {}
    for o in a.objs:
        if o.data.users > 1: o.data = o.data.copy()
        me = o.data; M = o.matrix_world.copy(); nm = [m.name for m in me.materials]; names |= set(nm)
        if not nm or all(n in SKIP for n in nm): continue
        bm = bmesh.new(); bm.from_mesh(me); Mi = M.inverted()
        near = lambda c, L: any((c - q).length < r * 2.1 + L for q, n, m, r in H) or c.z + L > fall(c) - r0
        for i in range(3):
            no = Vector([float(i == j) for j in range(3)]); vs = [M @ v.co for v in bm.verts]
            if not vs: break
            lo, hi = min(v[i] for v in vs), max(v[i] for v in vs); q = math.ceil(lo / step) * step + .013; work = [f for f in bm.faces if nm[f.material_index] not in SKIP and f.calc_area() > step * step * .7 and near(M @ f.calc_center_median(), math.sqrt(f.calc_area()) * .7)]
            while q < hi and work:
                fs = [f for f in work if f.is_valid]; geo = []
                for f in fs:
                    z = [(M @ v.co)[i] for v in f.verts]
                    if min(z) < q - 1e-3 and max(z) > q + 1e-3: geo.append(f)
                if geo:
                    co = Vector((0, 0, 0)); co[i] = q; g = set(geo) | {e for f in geo for e in f.edges} | {v for f in geo for v in f.verts}; r_ = bmesh.ops.bisect_plane(bm, geom=list(g), plane_co=Mi @ co, plane_no=(Mi.to_3x3() @ no).normalized()); ks = set(work); work += [f for f in r_['geom'] if isinstance(f, bmesh.types.BMFace) and f not in ks]
                q += step
        tint = bm.loops.layers.float_color.get('Tint'); drop = set(); bm.normal_update()
        for f in bm.faces:
            m = nm[f.material_index]
            if m in SKIP: continue
            c = M @ f.calc_center_median(); k = hole(c); top = fall(c); gone = (k < 1 or c.z > top) and (not machine or m in CLOTH)
            if gone:
                rafter = m in ROOFS and c.z < top + r0 * .35 and (c.x / (r0 * .42) + sd) % 1 < .26 and nz(c, .9, sd + 5) < (.35 if lv < 3 else .12)
                if not rafter: drop.add(f); continue
                bones.append(1); q = (.10, .075, .06); f.normal_flip() if False else None
            else:
                up = max(0, min(1, 1.55 - k * .62)); g = max(0, 1 - max(0, top - c.z) / (r0 * 1.3)) if top < 1e8 else 0; so = max(up, g * .9) * (.75 + .5 * nz(c, 1.4 / r0, sd + 3)); al = (.03, .06, .15, .30)[lv] * (.7 + nz(c, .5, sd + 9)); q = max(.07, 1 - .93 * min(1, max(0, so)) - al); q = (q, q * .97, q * .93)
            if tint:
                for l in f.loops: t = l[tint]; l[tint] = (t[0] * q[0], t[1] * q[1], t[2] * q[2], 1)
        if not machine:
            for f in drop:
                m = nm[f.material_index]
                if m not in THICK: continue
                for e in f.edges:
                    if any(g not in drop for g in e.link_faces) and e.calc_length() > .03: p, q = (M @ v.co for v in e.verts); lip.append((p, q, (M.to_3x3() @ f.normal).normalized(), m))
        bmesh.ops.delete(bm, geom=list(drop), context='FACES'); bm.to_mesh(me); bm.free()
    a.hits = [tuple(p) for p, n, m, r in H] if lv < 3 or machine else [tuple(p) for p, n, m, r in H if p.z < fall(p)] + [(cx + dirn.x * half * t + dirn.y * half * u, cy + dirn.y * half * t + dirn.x * half * u, low + (h - low) * z) for t, u, z in ((.35, -.3, .30), (.65, .25, .16), (.05, .1, .46))]
    if machine: return
    b = B(a.seed + lv); b.ao = False; J = b.r.uniform
    for p, q, n, m in lip:  # the broken thickness of walls
        w = r0 * .20; p2, q2 = p - n * w * J(.8, 1.2), q - n * w * J(.8, 1.2); b.add([p, q, q2, p2], [[0, 1, 2, 3]], 'cut2' if m in ('stone', 'stone2', 'cut2', 'cobble') else 'cut', jit=.35); b.ft[-1] = b.ft[-1] * .55 if not isinstance(b.ft[-1], tuple) else b.ft[-1]
    walls = [n for n in names if n in THICK] or ['plank']; roofs = [n for n in names if n in ROOFS]; timber = 'timber' in names or 'plank' in names or not walls
    def chunk(x, y, z, s):
        k = b.r.random()
        if roofs and k < .34: b.box((x, y, z), (s * 1.3, s * 1.1, s * .16), b.r.choice(roofs), rot=[J(-40, 40), J(-40, 40), J(0, 180)], jit=.4)
        elif walls == ['plank']: aa = J(0, TAU); b.beam((x, y, z + .03), (x + math.cos(aa) * s * 4, y + math.sin(aa) * s * 4, z + .04 + s * J(0, 1.2)), s * .5, b.r.choice(['plank', 'char']))
        else: b.box((x, y, z), (s * J(1, 1.6), s, s * J(.6, 1)), b.r.choice(['cut2', 'cut', 'stone2', 'cut2']), rot=[J(-45, 45), J(-45, 45), J(0, 180)], ch=.02, jit=.4)
    unit = max(.10, min(.40, r0 * .20))
    for p, n, m, r in H:  # what fell out of each hole lies below it
        o = Vector((n.x, n.y, 0)); o = o.normalized() if o.length > .2 else Vector((VIEW.x, VIEW.y, 0)).normalized(); e = p.copy(); t = 0
        while x0 < e.x < x1 and y0 < e.y < y1 and t < 60: e += o * .3; t += 1
        for _ in range(int((14, 14, 26, 34)[lv] * min(2, r))):
            q = abs(b.r.gauss(0, .55)) * r * 1.2; g = b.r.gauss(0, .8) * r; s = unit * J(.35, 1.25) * max(.5, 1 - q * .2); chunk(e.x + o.x * q - o.y * g, e.y + o.y * q + o.x * g, max(0, .30 * r - q * .35) * b.r.random(), s)
        if m in ROOFS or lv > 1:  # charred beams stick out of the hole
            for _ in range(1 + lv): t1 = Vector((J(-1, 1), J(-1, 1), J(-.25, .5))).normalized() * r; c = p - n * r * J(.25, .5) + Vector((J(-.4, .4), J(-.4, .4), 0)) * r; c.z < fall(c) - r0 * .3 and b.beam(c - t1 * J(.4, .7), c + t1 * J(.35, .65), max(.07, r0 * .075), 'char')
        if lv > 1:
            for _ in range(3): c = p - n * r * J(.25, .6) + Vector((J(-.7, .7), J(-.7, .7), J(-.7, .1))) * r; c.z < fall(c) - r0 * .3 and b.ball(c, r0 * J(.02, .05), 'glow', 6, 4)
    if lv > 1:  # the fallen side is a heap of masonry, roof and burnt timber
        area = (x1 - x0) * (y1 - y0)
        for _ in range(int(min(620, 60 + area * (2.2 if lv == 2 else 5.5)))):
            s = J(.15, 1.18) if lv == 3 else J(.7, 1.3); u = J(-1, 1); x, y = cx + dirn.x * half * s + dirn.y * half * u * .95, cy + dirn.y * half * s + dirn.x * half * u * .95; top = fall(Vector((x, y, low))); hh = (h - low) * (.20 if lv == 3 else .07) * max(0, 1 - abs(s - .72) * 1.5) * (1 - abs(u) * .5); chunk(x, y, low * 0 + hh * b.r.random() ** .5, unit * J(.5, 1.7))
        for _ in range(int(min(44, 6 + area * (.10 if lv == 2 else .26)))): s, u = J(.1, 1.1), J(-1, 1); x, y = cx + dirn.x * half * s + dirn.y * half * u * .9, cy + dirn.y * half * s + dirn.x * half * u * .9; aa = J(0, TAU); L = r0 * J(.6, 1.6); b.beam((x, y, J(.05, .4) * r0), (x + math.cos(aa) * L, y + math.sin(aa) * L, J(.1, 1.4) * r0), max(.08, r0 * J(.06, .11)), 'char' if b.r.random() < .8 else 'timber')
        for _ in range(26): s, u = J(.2, 1), J(-.9, .9); b.ball((cx + dirn.x * half * s + dirn.y * half * u, cy + dirn.y * half * s + dirn.x * half * u, J(.1, .5) * r0), r0 * J(.03, .07), 'glow', 6, 4)
    o = bpy.data.objects.new(a.name + '.rubble', b.mesh(a.name + '.rubble')); a.objs.append(o); a.col.objects.link(o); o.parent = a.root
