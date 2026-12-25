"""Sculpted anatomy and tailored clothing. Organic parts are fused with a voxel remesh, cloth gets modelled folds."""
from kit import *
from mathutils.kdtree import KDTree
SH, EL, WR = 1.45, 1.17, .92
HIP, KN, AN = .93, .50, .09
LOD = [1.0]  # lowered for crews standing on ships and siege engines


def blend(parts):
    def f(p):
        for i in range(len(parts) - 1):
            z, w = parts[i + 1][0], .05
            if p.z > z + w: return parts[i][1]
            if p.z > z - w: t = (p.z - z + w) / (2 * w); return {parts[i][1]: t, parts[i + 1][1]: 1 - t}
        return parts[-1][1]
    return f


def organic(b, start, voxel, smooth=4, sculpt=None, paint=None, inflate=0):
    """Fuse every face added since `start` into one smooth skin, keeping bone weights from the nearest source vertex."""
    mat = b.fm[start]; fs = b.f[start:]; ids = sorted({i for f in fs for i in f}); lo = ids[0]; mp = {i: k for k, i in enumerate(ids)}; vs = [b.v[i] for i in ids]; ws = [b.w[i] for i in ids]; sc = b.M.to_scale().x
    me = bpy.data.meshes.new('_f'); me.from_pydata(vs, [], [[mp[i] for i in f] for f in fs]); ob = bpy.data.objects.new('_f', me); bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel * sc / LOD[0]; m.use_smooth_shade = True; s_ = ob.modifiers.new('s', 'SMOOTH'); s_.factor = .5; s_.iterations = max(1, int(smooth * LOD[0])); dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg); m2 = ev.to_mesh()
    V = [v.co.copy() for v in m2.vertices]; F = [list(p.vertices) for p in m2.polygons]; ev.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    if not V: return
    for k in (b.f, b.fm, b.ft, b.fu, b.fs): del k[start:]
    if ids[-1] == len(b.v) - 1 and len(ids) == len(b.v) - lo: del b.v[lo:]; del b.w[lo:]
    kd = KDTree(len(vs)); [kd.insert(p, i) for i, p in enumerate(vs)]; kd.balance(); W = [ws[kd.find(p)[1]] for p in V]
    inv = b.M.inverted(); L = [inv @ p for p in V]
    if sculpt: L = [sculpt(p) for p in L]
    n0 = len(b.f); o = len(b.v); b.add(L, F, mat, smooth=True, jit=0); b.w[o:] = W
    if paint:
        for k in range(n0, len(b.f)):
            c = sum((L[i - o] for i in b.f[k]), Vector()) / len(b.f[k]); r = paint(c)
            if isinstance(r, tuple): b.fm[k], b.ft[k] = r
            elif r is not None: b.ft[k] = r


def ridge(p, f=(1, 1, 1), s=0): return 1 - 2 * abs(noise.noise(Vector((p.x * f[0] + s, p.y * f[1] - s, p.z * f[2] + s * .7))))


def limb(b, prof, mat, wf, amp=.006, joints=(), seg=26, rows=34, sy=1.0, cap=True):
    """Cloth sleeve or trouser leg. prof: [(z, x, y, r)] from top to bottom; folds gather at joints."""
    sd = b.r.uniform(0, 80); z0, z1 = prof[0][0], prof[-1][0]; seg, rows = max(10, int(seg * LOD[0])), max(10, int(rows * LOD[0]))
    def at(z):
        for i in range(len(prof) - 1):
            if z >= prof[i + 1][0] - 1e-6: t = max(0, min(1, (z - prof[i][0]) / (prof[i + 1][0] - prof[i][0]))); t = t * t * (3 - 2 * t) * .5 + t * .5; return [lerp(prof[i][k], prof[i + 1][k], t) for k in (1, 2, 3)]
        return prof[-1][1:]
    def fn(u, v):
        z = lerp(z0, z1, v); x, y, r = at(z); a = -u * TAU; d = Vector((math.cos(a), math.sin(a) * sy, 0)); p = Vector((d.x * .06, d.y * .06, z)); k = amp * (.55 * ridge(p, (13, 13, 9), sd) + .35 * ridge(p, (24, 24, 30), sd))
        for jz, w, m in joints: k += amp * m * math.exp(-((z - jz) / w) ** 2) * math.sin(z * 175 + 4 * noise.noise(p * 16 + Vector((sd, 0, 0))) + a * 1.0)
        return Vector((x, y, z)) + d * (r + k)
    b.surf(fn, seg, rows, mat, wf=wf)
    if cap: b.surf(lambda u, v: Vector(fn(u, 1)).lerp(Vector((*at(z1)[:2], z1 + .012)), v), seg, 1, mat, wf=wf)


def hand(b, S, q, mat):
    st = len(b.f)
    with b.bone(f'hand.{S}'):
        b.tube([(q * .25, 0, WR + .045), (q * .252, 0, WR + .0), (q * .262, 0, WR - .03), (q * .270, 0, WR - .050)], [.026, .026, .030, .026], mat, 10, sx=.62, sy=1.28)
        for i, y in enumerate((-.036, -.013, .010, .032)):
            k = (.94, 1.05, 1.0, .82)[i]; r = .0098; X = lambda x: q * x
            b.tube([(X(.268), y * .9, WR - .040), (X(.279), y, WR - .066 * k), (X(.268), y, WR - .092 * k), (X(.244), y, WR - .098 * k), (X(.227), y, WR - .084 * k), (X(.224), y, WR - .068 * k)], [r * 1.05, r * 1.12, r, r * .98, r * .9, r * .7], mat, 8)
        b.tube([(q * .258, -.028, WR - .008), (q * .243, -.050, WR - .028), (q * .226, -.050, WR - .052), (q * .220, -.034, WR - .068)], [.013, .012, .0108, .008], mat, 8)
    organic(b, st, .0046, 3)


HANDS, HEAD, STURDY = 1.16, 1.0, 1.10  # a little larger than life: seen from the battlefield's height, true proportions read as thin


def foot(b, S, q, mat):
    x = q * .113
    with b.bone(f'foot.{S}'):
        st = len(b.f); b.ball((x, .040, .050), (.036, .042, .046), mat, 10, 8); b.tube([(x, .03, .075), (x * 1.0, -.03, .064), (x + q * .004, -.09, .046), (x + q * .004, -.145, .034), (x, -.178, .028)], [.043, .043, .042, .036, .014], mat, 12, sx=1.05, sy=.82); b.rod((x, .008, .06), (x, .006, .135), .045, mat, .046, 12)
        organic(b, st, .0085, 3, lambda p: Vector((p.x, p.y, max(p.z, .013))))
        out = [(.0, -.186), (.032, -.165), (.046, -.12), (.040, -.05), (.036, .03), (.028, .072), (0, .086), (-.028, .072), (-.034, .03), (-.032, -.05), (-.040, -.12), (-.030, -.165)]
        with b.at((x + q * .003, 0, 0), None, (q, 1, 1)): b.add([(a, c, z) for z in (0, .015) for a, c in out], [list(range(12))[::-1], list(range(12, 24))] + [[i, (i + 1) % 12, 12 + (i + 1) % 12, 12 + i] for i in range(12)], 'darkleather')
        b.box((x, .048, 0), (.062, .066, .022), 'darkleather', ch=.004); b.torus((x, .008, .10), .049, .0065, 'darkleather', (14, 0, 0), 16, 4); b.box((x + q * .05, -.004, .092), (.008, .022, .022), 'brass', ch=.002)


def limbs(b, sleeve, fore, glove, leg, shin, boot, bulk=1.0, skin='skin', plate=False, cuff=None, tight=False):
    bare = lambda m: m in ('skin', 'skin2'); lod = LOD[0]
    for S, q in (('L', 1), ('R', -1)):
        wf = blend([(9, f'uarm.{S}'), (EL, f'farm.{S}')]); k = bulk
        shoulder = lambda p, S=S: {f'uarm.{S}': .6, 'spine': .4} if p.z > SH else f'uarm.{S}'
        if bare(fore) or bare(sleeve):  # muscled forearm in one skin
            st = len(b.f); b.tube([(q * .243, 0, EL + .06), (q * .245, .004, EL), (q * .25, 0, EL - .06), (q * .25, -.002, EL - .12), (q * .25, 0, WR + .06), (q * .25, 0, WR)], [.040 * k, .038 * k, .045 * k, .040 * k, .029 * k, .026], fore if bare(fore) else sleeve, 12, wf=wf); b.ball((q * .262, -.008, EL - .065), (.026 * k, .030 * k, .055), fore if bare(fore) else sleeve, 9, 7, wf=wf); organic(b, st, .008, 3)
        b.ball((q * .190, .002, SH - .012), (.069 * k, .072 * k, .062), sleeve, int(16 * lod) + 4, int(10 * lod) + 3, wf=shoulder)
        if bare(fore) and not bare(sleeve):  # rolled sleeve
            limb(b, [(SH + .005, q * .212, 0, .052 * k), (SH - .03, q * .224, 0, .070 * k), (SH - .09, q * .237, 0, .0735 * k), (EL + .07, q * .243, 0, .058 * k), (EL + .015, q * .245, 0, .056 * k)], sleeve, wf, .008, ((EL + .08, .07, .8),), rows=22)
            for i in range(3): b.torus((q * .245, 0, EL + .012 + i * .014), .052 * k, .0105, sleeve, (b.r.uniform(-9, 9), b.r.uniform(-9, 9), 0), 18, 6)
        else:
            limb(b, [(SH + .005, q * .212, 0, .052 * k), (SH - .03, q * .224, 0, .070 * k), (SH - .09, q * .237, 0, .0735 * k), (EL + .07, q * .243, 0, .058 * k), (EL, q * .245, 0, .055 * k)], sleeve, wf, .003 if sleeve == 'mail' else .008, ((EL + .02, .06, .9), (SH - .10, .05, .4)), rows=24, cap=False)
            limb(b, [(EL + .012, q * .245, 0, .0555 * k), (EL - .07, q * .247, 0, .056 * k), (WR + .10, q * .25, 0, .044 * k), (WR + .025, q * .25, 0, .040 * k)], fore, wf, .002 if fore in ('mail', 'leather', 'iron') else .006, ((EL - .02, .05, .8), (WR + .05, .035, .7)), rows=22)
            with b.bone(f'farm.{S}'):
                b.torus((q * .25, 0, WR + .030), .041 * k, .007, cuff or fore, seg=18, sec=6)
                if fore == 'leather': [b.torus((q * .249, 0, WR + z), .050 * k + z * .02, .0045, 'darkleather', seg=16, sec=4) for z in (.07, .12, .17)]
        with b.at((q * .25 * (1 - HANDS), 0, (WR + .01) * (1 - HANDS)), None, HANDS): hand(b, S, q, glove)
        if not bare(glove):
            with b.bone(f'farm.{S}'): b.lathe((q * .25, 0, WR + .0), [(.034, 0), (.042 * k, .035), (.056 * k, .095), (.053 * k, .096)], glove, 16)
        wf = blend([(9, f'thigh.{S}'), (KN, f'shin.{S}')]); am = .0025 if tight or leg == 'mail' else .009
        limb(b, [(HIP + .04, q * .083, .004, .098 * k), (HIP - .10, q * .100, .002, .094 * k), (KN + .12, q * .108, 0, .068 * k), (KN, q * .11, -.004, .060 * k)], leg, wf, am, ((KN + .06, .07, .8), (HIP - .10, .06, .5)), rows=30, cap=False)
        limb(b, [(KN + .01, q * .11, -.004, .060 * k), (KN - .11, q * .11, .014, .064 * k), (.24, q * .11, .010, .048 * k), (.10, q * .11, .006, .040)], shin, wf, am * .8, ((KN - .04, .05, .8), (.36, .05, .9)), rows=26)
        with b.bone(f'shin.{S}'):
            if not plate: limb(b, [(.37, q * .11, .013, .073 * k), (.30, q * .11, .013, .070 * k), (.20, q * .11, .009, .054 * k), (.10, q * .11, .006, .049)], boot, None, .0035, ((.15, .05, 1.6),), rows=18, cap=False); b.lathe((q * .11, .013, .325), [(.072 * k, 0), (.077 * k, .012), (.078 * k, .045), (.071 * k, .050), (.064 * k, .036)], boot, 20); b.torus((q * .11, .013, .322), .072 * k, .004, 'darkleather', seg=18, sec=4)
        foot(b, S, q, plate or boot)
        if plate:
            with b.bone(f'uarm.{S}'):
                for i in range(4): b.ball((q * (.228 + .008 * i), 0, SH + .012 - i * .042), (.110 - .009 * i, .114 - .009 * i, .064), plate, 20, 9, rot=(0, q * 18, 0), z0=-.32); b.torus((q * (.234 + .008 * i), 0, SH - .010 - i * .042), .103 - .009 * i, .0042, plate, (0, q * 18, 0), 20, 4)
                b.lathe((q * .243, 0, EL + .045), [(.058, 0), (.064, .012), (.070, .10), (.076, .13), (.072, .131)], plate, 18)
            with b.bone(f'farm.{S}'): b.ball((q * .25, .015, EL), (.066, .074, .060), plate, 14, 9); b.surf(lambda u, v: (q * (.25 + .060 + .040 * math.sin(v * math.pi)), (u - .5) * .15, EL + (v - .5) * .13 + 0), 6, 6, plate); b.lathe((q * .25, 0, WR + .01), [(.068, 0), (.070, .008), (.050, .05), (.060, .15), (.065, .20), (.069, .207)], plate, 18, 1, 1.04); [b.torus((q * .25, 0, WR + z), .056, .004, 'brass', seg=16, sec=4) for z in (.075,)]
            with b.bone(f'hand.{S}'): [b.ball((q * (.276 + .003 * i), 0, WR - .012 - i * .021), (.020, .050 - .003 * i, .016), plate, 10, 6) for i in range(4)]
            with b.bone(f'shin.{S}'): b.ball((q * .11, -.030, KN), (.066, .062, .066), plate, 16, 9); b.prism([(-.05, -.045), (.02, -.03), (.02, .03), (-.05, .045)], .008, plate, (q * .178, .01, KN), (0, 0, 90)); b.lathe((q * .11, .006, .10), [(.062, 0), (.056, .012), (.054, .06), (.076, .23), (.070, .34), (.074, .352)], plate, 18, 1, 1.06); b.beam((q * .11, -.066, .13), (q * .11, -.076, .44), .010, plate)
            with b.bone(f'thigh.{S}'): b.lathe((q * .106, -.004, KN + .07), [(.074, 0), (.080, .10), (.099, .26), (.104, .268)], plate, 18); b.beam((q * .107, -.086, KN + .09), (q * .105, -.106, KN + .32), .010, plate); [b.torus((q * .106, -.004, KN + z), .084 + z * .035 - .01, .005, 'leather', seg=18, sec=4) for z in (.15, .26)]


def skirt(b, z0, z1, r0, r1, mat, sy=.82, folds=True, trim=None):
    sd = b.r.uniform(0, 50); L = z0 - z1; long_ = L > .6; nu, nv = max(28, int((92 if long_ else 68) * LOD[0])), max(8, int((38 if long_ else 16) * LOD[0]))
    def wf(p):
        t = max(0, min(1, (z0 - p.z) / max(.01, z0 - KN + .1))) * .62; s = max(0, min(1, p.x / .12 * .5 + .5))
        return {'hips': 1 - t, 'thigh.L': t * s, 'thigh.R': t * (1 - s)}
    def fn(u, v, o=0):
        a = -u * TAU; w = v ** .7; c = Vector((math.cos(a), math.sin(a), 0)); n = noise.noise(c * 2.2 + Vector((sd, 0, v * .8))); pl = math.sin(a * (11 if long_ else 13) + 3.5 * n + 1.2 * v); pl = math.copysign(abs(pl) ** .75, pl)
        r = lerp(r0, r1, v ** .8) * (1 + w * (.050 * pl + .055 * n + .018 * math.sin(a * 29 + sd)) if folds else 1) + .005 * ridge(Vector((c.x, c.y, v * L)), (7, 7, 9), sd) * (1 - v * .5) + o
        return Vector((c.x * r, c.y * r * sy, lerp(z0, z1, v) + .012 * math.sin(a * 5 + sd) * v - .008 * pl * v))
    b.surf(fn, nu, nv, mat, wf=wf); b.surf(lambda u, v: fn(1 - u, 1, -.012 * v) + Vector((0, 0, v * .03)), nu, 1, mat, wf=wf)
    if trim: b.surf(lambda u, v: fn(u, 1 - (1 - v) * min(.5, .035 / L), .005), nu, 2, trim, wf=wf)
    else: b.surf(lambda u, v: fn(u, 1 - (1 - v) * min(.4, .016 / L), .003), nu, 1, mat, wf=wf, jit=0)


def torso(b, mat, waist=.150, chest=.195, belt='leather', sy=.70, z0=.93, female=False, collar=True):
    sd = b.r.uniform(0, 60); nu, nv = max(22, int(52 * LOD[0])), max(16, int(40 * LOD[0])); w, c = waist * (.93 if female else 1), chest * (.93 if female else 1)
    prof = [(z0, w * 1.10), (1.03, w * 1.02), (1.10, w * 1.06), (1.22, c * .97), (1.34, c * 1.03), (1.42, c * .98), (1.465, c * .80), (1.50, .088), (1.525, .066)]
    amp = .002 if mat in ('mail', 'steel', 'iron') else .0065
    def fn(u, v):
        z = lerp(z0, 1.525, v); i = next((k for k in range(len(prof) - 1) if z <= prof[k + 1][0] + 1e-6), len(prof) - 2); t = (z - prof[i][0]) / (prof[i + 1][0] - prof[i][0]); r = lerp(prof[i][1], prof[i + 1][1], t * t * (3 - 2 * t)); a = u * TAU; ca, sa = math.cos(a), math.sin(a); e = (abs(ca) ** 2.5 + abs(sa) ** 2.5) ** -.4
        x, y = ca * r * e, sa * r * e * sy; front = max(0, -sa); p = Vector((x, y, z))
        if female: y -= .032 * math.exp(-((z - 1.30) / .055) ** 2) * (math.exp(-((x - .068) / .045) ** 2) + math.exp(-((x + .068) / .045) ** 2)) * (1 if sa < 0 else 0)
        else: y -= .010 * front * math.exp(-((z - 1.34) / .07) ** 2) * (1 - .6 * math.exp(-(x / .018) ** 2))
        k = amp * (.7 * ridge(p + Vector((0, 0, abs(x) * .7)), (8, 8, 13), sd) + .4 * ridge(p, (17, 17, 22), sd)) + amp * 1.5 * math.exp(-((z - 1.095) / .03) ** 2) * (1 + .7 * math.sin(a * 15 + sd))
        return Vector((x + ca * k, y + sa * k, z))
    with b.bone('spine'):
        b.surf(fn, nu, nv, mat)
        if collar and amp > .003: b.lathe((0, -.004, 1.488), [(.082, 0), (.076, .018), (.073, .040), (.066, .038)], mat, 20, 1, .92); b.beam((0, -.075, 1.50), (0, -.133, 1.385), .010, 'darkleather', h=.004); [b.beam((-.013, -.082 - i * .013, 1.485 - i * .026), (.013, -.088 - i * .013, 1.472 - i * .026), .0045, 'linen') for i in range(4)]
    if belt:
        with b.bone('hips'):
            b.lathe((0, 0, 0), [(w * 1.13, 1.005), (w * 1.155, 1.010), (w * 1.155, 1.046), (w * 1.13, 1.051)], belt, 30, 1, sy + .05); y = -w * .885; b.torus((0, y, 1.028), .024, .0052, 'brass', (90, 0, 0), 16, 5); b.beam((0, y - .005, 1.028), (.024, y - .006, 1.028), .005, 'brass'); b.tube([(.03, y - .002, 1.026), (.058, y - .010, 1.012), (.066, y - .010, .93), (.067, y - .008, .885)], [.013, .013, .013, .009], belt, 6, sy=.22)
            [b.box((q * w * 1.0, -w * .52, 1.002), (.012, .012, .056), 'darkleather', ch=.002) for q in (-1, 1)]


def strands(b, mat, n, path, r=.0065):
    for _ in range(int(n * max(.45, LOD[0]))):
        pts = path()
        if pts: k = r * b.r.uniform(.7, 1.3); b.tube(pts, [k * .7] + [k] * (len(pts) - 2) + [k * .18], mat, 4, jit=.28, wf=None)


WHO = ['']
# age 0-1, width, length, jaw, chin, nose length / width / hook, brow weight, hollow cheeks, eye opening, eye tilt, lip, skin colour, redness, stubble, eyes, scar
FACES = {
    'king': dict(age=.95, w=1.02, jaw=1.02, nose=1.10, nw=1.12, hook=.5, brow=1.3, hollow=.6, open=.80, red=.5, eyes='eyeblue'),
    'villager_m': dict(age=.35, w=1.0, jaw=.98, nose=1.0, nw=1.15, brow=1.0, red=.8, tan=.25, stubble=.6), 'villager_f': dict(age=.25, w=.93, jaw=.86, nose=.88, nw=.90, brow=.5, open=1.05, red=.7, eyes='eyegreen'),
    'farmer': dict(age=.65, w=1.05, jaw=1.06, nose=1.05, nw=1.25, hook=-.2, brow=1.1, hollow=.3, open=.78, red=1.0, tan=.7, stubble=.7), 'woodcutter': dict(age=.45, w=1.08, jaw=1.12, nose=1.02, nw=1.2, brow=1.4, red=.6, tan=.4),
    'archer': dict(cut='goatee', stubble=.2, age=.3), 'longbowman': dict(stubble=.9, cut='full', age=.5), 'swordsman': dict(stubble=.9, cut='short', age=.4), 'pikeman': dict(stubble=.9, cut='goatee', age=.5), 'militia': dict(stubble=.5, age=.25), 'musketeer': dict(cut='goatee', age=.4), 'spearman': dict(stubble=.5, age=.35), 'crossbowman': dict(stubble=.9, cut='short', age=.6), 'grenadier': dict(stubble=.3, age=.45), 'champion': dict(cut='long', age=.5), 'berserker': dict(cut='full', age=.45), 'scout_foot': dict(stubble=.4, age=.2), 'assassin': dict(stubble=.8, cut='short', age=.4, scar=True), 'royal_guard': dict(stubble=.1, age=.35), 'standard_bearer': dict(stubble=.6, age=.3), 'light_cavalry': dict(stubble=.9, cut='goatee', age=.35), 'forester': dict(stubble=.95, cut='full', age=.55),
    'miner': dict(age=.55, w=.96, jaw=.95, nose=1.08, nw=1.05, hook=.4, brow=1.2, hollow=.9, open=.80, red=.3, tan=.6, stubble=1, dirt=1), 'builder': dict(age=.30, w=1.05, jaw=1.10, nose=.92, nw=1.2, hook=-.3, brow=1.1, red=.7, tan=.5, stubble=.5, eyes='eyegreen'),
}
def traits(name):
    """Every character keeps one face: hand-set where listed, otherwise drawn from the name."""
    R = random.Random('face' + name); u = R.uniform; d = dict(age=u(.12, .8), w=u(.94, 1.07), len=u(.96, 1.05), jaw=u(.90, 1.14), chin=u(-.6, 1), nose=u(.88, 1.14), nw=u(.88, 1.25), hook=u(-.5, 1), brow=u(.7, 1.6), hollow=u(0, 1), open=u(.72, 1.0), tilt=u(-1, 1), lip=u(.7, 1.25), tan=u(0, .8), red=u(.2, 1), stubble=u(0, 1), eyes=R.choice(['iris', 'iris', 'eyeblue', 'eyegreen']), scar=R.random() < .3, bend=u(-1, 1), dirt=0, hue=R.choice([(.42, .45, .55), (.75, .72, .70), (1.0, .95, .9), (1.5, 1.35, 1.2), (2.0, 2.2, 2.4), (1.25, .95, .8)]), cut=R.choice(['full', 'short', 'goatee', 'long', 'short'])); d.update(next((v for k, v in FACES.items() if name == k), {})); return d


def face(b, skin='skin', hair='hair', beard=None, style='short', female=False, covered=False):
    R = b.r; j = R.uniform; t_ = traits(WHO[0]); G = lambda k: t_[k]; fine = LOD[0] >= .9
    if female: t_.update(age=min(G('age'), .4), jaw=min(G('jaw'), .92), brow=.5, nw=min(G('nw'), 1.0), hook=min(G('hook'), .2), stubble=0, hollow=G('hollow') * .4, scar=False, open=max(.95, G('open')))
    age, ol, nl = G('age'), G('open'), G('nose')
    if hair == 'hair' and not female: hair = 'greyhair' if age > .70 else 'hair'; beard = beard and (hair if beard == 'hair' else beard)
    if not beard and not female and hair and G('stubble') > .74 and age > .3: beard = hair
    f00 = len(b.f); cut = G('cut')
    with b.bone('head'):
        st = len(b.f); fw = (.94 if female else 1) * G('w'); jw = G('jaw') * fw; L_ = G('len'); zc = 1.5905 - .012 * (L_ - 1) * 8; hk, nw, br = G('hook'), G('nw'), G('brow')
        b.ball((0, .022, 1.722), (.0835 * fw, .106, .094), skin, 20, 16); b.ball((0, -.030, 1.672), (.0705 * fw, .078, .100), skin, 18, 14)  # skull, middle face
        b.ball((0, -.030, 1.612), (.0585 * jw, .060, .044), skin, 16, 12); b.ball((0, -.082 - .005 * G('chin'), zc), (.0225 * jw, .0185, .0175), skin, 12, 9)  # jaw, chin
        for q in (-1, 1):
            b.tube([(q * .068 * jw, .018, 1.655), (q * .061 * jw, .000, 1.620), (q * .040 * jw, -.050, 1.596), (q * .014, -.082, zc)], [.014, .0155, .014, .012], skin, 9)  # jaw line
            b.ball((q * .0455 * fw, -.066, 1.6625), (.0260, .0265, .0205 + .002 * age), skin, 12, 9)  # cheek bone
            b.tube([(q * .083 * fw, .010, 1.648), (q * .092 * fw, .020, 1.664), (q * .093 * fw, .020, 1.690), (q * .086 * fw, .004, 1.700), (q * .082 * fw, .000, 1.682)], [.0070, .0085, .0100, .0080, .0050], skin, 8)
            b.ball((q * .0118 * nw, -.1115, 1.6515), (.0080 * nw, .0105, .0072), skin, 10, 7); b.tube([(q * .062, .014, 1.625), (q * .044, -.018, 1.56), (q * .014, -.040, 1.485)], [.012, .013, .0105] if not female else [.009, .008, .006], skin, 8)
            b.tube([(q * .009, -.0975, 1.7125 - .001 * br), (q * .030, -.0985 - .0020 * br, 1.7165 + .001 * G('tilt')), (q * .052 * fw, -.0800, 1.7105 + .003 * G('tilt'))], [.0060, .0062 + .0024 * br, .0060], skin, 9)
        bx = .0035 * G('bend') if G('scar') else 0
        b.tube([(0, -.0945, 1.7120), (bx * .6, -.1035 - .004 * max(0, hk), 1.692), (bx, -.1140 - .0065 * hk, 1.6755), (0, -.1265 * (.5 + .5 * nl), 1.6590), (0, -.1220 * (.5 + .5 * nl), 1.6500 - .0035 * max(0, hk))], [.0075, .0072, .0084 * (.6 + .4 * nw), .0112 * (.55 + .45 * nw), .0072], skin, 10)
        lp = G('lip') * (1.15 if female else 1); b.ball((0, -.0790, 1.6265), (.0330, .0190, .0205), skin, 12, 9)
        b.tube([(-.0225, -.0890, 1.6235), (-.0095, -.0975, 1.6272), (0, -.0982, 1.6258), (.0095, -.0975, 1.6272), (.0225, -.0890, 1.6235)], [.0026, .0045 * lp, .0043 * lp, .0045 * lp, .0026], skin, 8); b.tube([(-.0200, -.0885, 1.6190), (0, -.0975, 1.6158), (.0200, -.0885, 1.6190)], [.0026, .0056 * lp, .0026], skin, 8)
        b.tube([(0, .020, 1.44), (0, .016, 1.52), (0, .010, 1.63)], [.068, .0600 if not female else .049, .0600 if not female else .050], skin, 16)
        if not female: b.ball((0, -.040, 1.535), (.011, .012, .014), skin, 9, 7)
        ex, ey, ez = .0322, -.0835, 1.6905; ox, oh = .0176, .0066 * ol
        def sculpt(p):
            p = p.copy(); ax = abs(p.x); q = 1 if p.x > 0 else -1
            if p.y < -.03 and 1.56 < p.z < 1.80:
                d = math.hypot((ax - ex) / .0215, (p.z - ez) / .0125); p.y += .0105 * math.exp(-d * d * 1.3)
                p.y += .0022 * (.3 + age) * math.exp(-((math.hypot((ax - ex) / 1.35, p.z - ez + .002) - .0165) / .0022) ** 2) * (p.z < ez - .004)  # bags under the eyes
                p.x -= q * .0085 * G('hollow') * math.exp(-((ax - .055) / .020) ** 2 - ((p.z - 1.634) / .020) ** 2); p.y += .0060 * G('hollow') * math.exp(-((ax - .046) / .015) ** 2 - ((p.z - 1.634) / .018) ** 2)
                f = max(0, min(1, (1.651 - p.z) / .036)); p.y += .0026 * (.25 + age) * math.exp(-((ax - .0175 - .0165 * f) / .0028) ** 2) * (1.612 < p.z < 1.653)  # folds from nose to mouth
                if p.y < -.075 and ax < .024: p.y += .0040 * math.exp(-((p.z - 1.6215 + .06 * ax) / .0017) ** 2)
                if ax < .005 and p.y < -.08: p.y += .0014 * math.exp(-((p.z - 1.637) / .006) ** 2)
                p.y += .0030 * math.exp(-(ax / .018) ** 2 - ((p.z - 1.6060) / .0045) ** 2)  # below the lip
                if p.z > 1.722 and ax < .058: p.y += .0013 * age * max(0, math.sin((p.z - 1.724 + .06 * ax * ax * 20) * 560 + noise.noise(p * 30) * 1.5)) * (1 - ax / .058)  # brow lines
                if 1.704 < p.z < 1.728: p.y += .0022 * age * math.exp(-((ax - .0055) / .0016) ** 2)
                if ax > .050 and abs(p.z - ez) < .012: p.y += .0012 * age * max(0, math.sin((p.z - ez) * 900 + ax * 200))
                p += Vector((0, .0010, .0010)) * noise.noise(p * 55) * (.5 + age)
            if p.z < 1.70: p.z = 1.70 + (p.z - 1.70) * (1 + (L_ - 1) * max(0, min(1, (p.z - 1.54) / .06)))
            return p
        tan, red = G('tan'), G('red')
        def tone(k, r=0): return (k * (1 - .10 * tan + .10 * r), k * (1 - .22 * tan - .17 * r), k * (1 - .30 * tan - .15 * r))
        def paint(c):
            k = .96 + .09 * noise.noise(c * 38) + .06 * noise.noise(c * 110); r = .25 * red * (.5 + noise.noise(c * 22)); ax = abs(c.x)
            if c.y < -.080 and ax < .0225 and 1.6115 < c.z < 1.6305 - .10 * ax: return 'lip' if female else 'lip2', .92
            if c.y < -.05: r += red * (1.0 * math.exp(-((ax - .046) / .017) ** 2 - ((c.z - 1.655) / .016) ** 2) + 1.1 * math.exp(-(ax / .016) ** 2 - ((c.z - 1.657) / .012) ** 2)); e = math.hypot((ax - ex) / .021, (c.z - ez + .003) / .0135); k *= 1 - (.10 + .16 * age) * math.exp(-e ** 4); r += .25 * math.exp(-e ** 4)
            if not female and c.y < .03 and 1.560 < c.z < 1.640 - .010 * (ax < .03) and not (ax < .03 and c.z > 1.6115 and c.z < 1.632): s_ = G('stubble') * (1 if not beard else .4) * min(1, (1.645 - c.z) / .018); return skin, tuple(q * (1 - m * s_) for q, m in zip(tone(k, r), (.36, .30, .20)))
            if G('scar') and not female and abs(c.x - .040 - (c.z - 1.66) * .35) < .0026 and 1.625 < c.z < 1.735: return skin, tone(k * 1.22, .9)
            if G('dirt') and noise.noise(c * 26 + Vector((4, 0, 0))) > .12: k *= .60
            if c.z < 1.575: k *= .84
            return skin, tone(k, r)
        organic(b, st, .0036 if fine else .0050, 2, sculpt, paint)
        for q in (-1, 1):
            x0 = q * ex; b.ball((x0, ey, ez), .0126, 'eyeball', 18, 14); b.ball((x0, ey - .0077, ez + .0003), (.0060, .0054, .0060), G('eyes') if skin != 'eye' else 'iris', 16, 10); b.ball((x0, ey - .0104, ez + .0003), (.0028, .0030, .0028), 'eye', 12, 8); b.ball((x0 + .0022, ey - .0133, ez + .0025), .0008, 'white', 6, 5)
            def lid(up, o=0):  # a skin fold that follows the eyeball and leaves an almond opening
                def f(u, v):
                    x = (u - .5) * 2; edge = (oh * (1 - abs(x) ** 2.1) * (1.0 if up else -.72) + .0012 * G('tilt') * x * q); z = lerp(edge, .0145 if up else -.0135, v); X = x * ox; r = .0134 + o; y = -math.sqrt(max(1e-6, r * r - min(r * r * .93, X * X * .62 + z * z * .72))); return Vector((x0 + X, ey + y - .0006 * (1 - v), ez + z))
                return f
            for up in (True, False): fn = lid(up); n0 = len(b.ft); b.surf((lambda u, v, fn=fn: fn(1 - u, v)) if up else fn, 14, 7, skin, jit=0); b.ft[n0:] = [tone(.90, .35)] * (len(b.ft) - n0)
            fn = lid(True, .0005); b.tube([fn(i / 8, .01) + Vector((0, -.0004, 0)) for i in range(9)], [.0005] + [.0012 if female else .0008] * 7 + [.0005], 'eye', 4)
            fn = lid(True, .0012); n0 = len(b.ft); b.tube([fn(i / 8, .52) + Vector((0, .0004, 0)) for i in range(9)], [.0008] + [.0015 + .0010 * age] * 7 + [.0008], skin, 5); b.ft[n0:] = [tone(.84, .3)] * (len(b.ft) - n0)
            for i in range(15 if fine else 8):
                t = i / (14 if fine else 7); x = lerp(.0105, .0530 * fw, t); y0 = -.1035 - .0018 * br + .36 * max(0, x - .022) ** 1.22; z0 = 1.7125 + .0050 * math.sin(t * 2.5) + .003 * G('tilt') * t - .0012 * br
                for m in range(2 if br > .9 else 1): b.tube([(q * x, y0, z0 + m * .0026), (q * (x + .0050), y0 + .0002, z0 + .0036 + m * .002 - .002 * t), (q * (x + .0105), y0 + .0028, z0 + .0040 + m * .001 - .0045 * t)], [.0012, .0014 * (.7 + .4 * br), .0004], hair or 'hair', 4)
        cz = 1.712; sk = lambda pol, a, g=1.0: Vector((math.sin(pol) * math.sin(a) * .100 * g, .017 + math.sin(pol) * math.cos(a) * .117 * g, cz + math.cos(pol) * .113 * g))  # a = 0 is the back of the head
        if hair and style != 'none':
            lim = lambda a: lerp(D(118), D(58), max(0, min(1, (abs(a) / math.pi - .50) / .22)))  # hairline: low at the nape, high at the brow
            if not covered: b.surf(lambda u, v: sk(v * lim((u - .5) * TAU) * .97, (u - .5) * TAU, .985), 28, 12, hair)
            def short():
                a = j(-math.pi, math.pi); e = lim(a) * j(.75, 1.06); s0 = e * j(.05, .7) if not covered else D(72); sw = j(-.25, .25)
                if e - s0 < .15: return None
                g = j(1.0, 1.05); return [sk(lerp(s0, e, t), a + sw * t, g + .02 * math.sin(t * 3)) for t in (0, .33, .66, 1)]
            if style in ('short', 'bun', 'long'): strands(b, hair, 620 if fine else 330, short, .0044 if fine else .0065)
            if style == 'long':
                def long_():
                    a = j(-2.05, 2.05); p = sk(D(88), a, 1.03); L = j(.17, .27); o = Vector((math.sin(a), math.cos(a), 0)); w = j(-.012, .012); return [sk(D(50), a, 1.02), p, p + o * .010 + Vector((w, 0, -L * .33)), p + o * .024 + Vector((-w, .004, -L * .66)), p + o * .022 + Vector((w, .008, -L))]
                strands(b, hair, 560 if fine else 230, long_, .0052 if fine else .0085)
            if style == 'bun': b.ball((0, .135, 1.742), .044, hair, 12, 8); strands(b, hair, 60, lambda: (lambda a, c: [Vector((0, .135, 1.742)) + Vector((math.cos(a + t) * math.cos(c + t * .6), math.sin(c + t * .6), math.sin(a + t) * math.cos(c + t * .6))) * .047 for t in (0, .5, 1, 1.5)])(j(0, TAU), j(-1.2, 1.2)))
        if beard:
            big = beard == 'greyhair'
            def whisk():
                a = j(-1.45, 1.45) if cut != 'goatee' else j(-.52, .52); v = j(0, 1); x = math.sin(a) * .066; y = -.034 - math.cos(a) * .066 - (.018 if abs(a) < .5 else 0); z = lerp(1.572, 1.625 + .035 * min(1, abs(a) / 1.2), v)
                if abs(x) < .028 and z > 1.607: return None
                L = (.050 if big else .020) * (1.35 - abs(a) * .4) * j(.7, 1.2) * {'short': .5, 'long': 1.9 if not big else 1.25, 'goatee': 1.25}.get(cut, 1); o = Vector((math.sin(a) * .5, -math.cos(a) * .6, 0)); p = Vector((x, y, z)); return [p, p + o * .010 + Vector((0, 0, -L * .4)), p + o * .009 + Vector((j(-.006, .006), 0, -L))]
            strands(b, beard, 760 if fine else 330, whisk, .0031 if fine else .0050)
            def tache(): q = R.choice((-1, 1)); t = j(0, 1); return [Vector((q * (.002 + t * .016), -.121 + t * .006, 1.641 + j(-.002, .003))), Vector((q * (.016 + t * .014), -.116 + t * .008, 1.633)), Vector((q * (.030 + t * .012), -.100 + t * .006, 1.620 + j(-.004, .004)))]
            strands(b, beard, 150 if fine else 64, tache, .0023 if fine else .0036)
    for k in range(f00, len(b.f)):
        if b.fm[k] == 'hair' and not isinstance(b.ft[k], tuple): b.ft[k] = tuple(b.ft[k] * q for q in G('hue'))


def armour(b, mat='steel', trim='brass', tabard=None):
    nu, nv = max(24, int(56 * LOD[0])), max(12, int(30 * LOD[0]))
    def fn(u, v, o=0):
        z = lerp(1.03, 1.475, v); pr = [(0, .176), (.10, .170), (.38, .206), (.68, .221), (.90, .195), (1, .128)]; i = next(k for k in range(5) if v <= pr[k + 1][0] + 1e-6); t = (v - pr[i][0]) / (pr[i + 1][0] - pr[i][0]); r = lerp(pr[i][1], pr[i + 1][1], t * t * (3 - 2 * t)) + o; a = u * TAU; ca, sa = math.cos(a), math.sin(a); keel = .022 * math.exp(-(ca / .16) ** 2) * (1 if sa < 0 else -.4) * math.sin(math.pi * min(1, v * 1.05)) ** .6
        return Vector((ca * r, sa * (r * .77 + keel), z))
    with b.bone('spine'):
        b.surf(fn, nu, nv, mat); [b.tube([fn(i / 40, v, .003) for i in range(41)], .0052, trim, 6, False) for v in (.02, .985)]; b.tube([fn(.5 + i / 40, .93 - .10 * math.sin(math.pi * i / 20), .003) for i in range(21)], .0042, trim, 5)
        for q in (-1, 1): b.tube([fn(.75 + q * .13, .96, .008), Vector((q * .115, -.03, 1.505)), Vector((q * .115, .05, 1.500)), fn(.25 - q * .13, .96, .008)], .013, 'leather', 6, sy=.35); b.ball(fn(.75 + q * .13, .93, .008), .010, 'brass', 8, 5); [b.beam(fn(.75 + q * .235, v, .006), fn(.25 - q * .235, v, .006), .022, 'leather', h=.006) for v in (.18, .34)]
        b.lathe((0, 0, 1.455), [(.140, 0), (.108, .035), (.090, .062), (.096, .092), (.100, .094)], mat, 22, 1, .95)
        if tabard: b.surf(lambda u, v: (lambda p: p + Vector((0, -.012 - .006 * math.sin(v * 5 + u * 4), 0)))(fn(.75 + (u - .5) * .20, .86 - v * .80)), 12, 14, tabard); b.sigil((0, -.215, 1.26), .20, 'white', depth=.02)
    with b.bone('hips'):
        for i in range(4): b.lathe((0, 0, 1.012 - i * .043), [(.190 + i * .011, -.020), (.193 + i * .011, -.016), (.176 + i * .010, .038)], mat, 28, 1, .82)
    for S, q in (('L', 1), ('R', -1)):
        def tas(u, v, o=0): a = -math.pi / 2 + q * D(33) + (u - .5) * D(46) * (1 - .22 * v * v); r = .226 + .012 * v + .010 * math.cos((u - .5) * 3) + o; return Vector((math.cos(a) * r, math.sin(a) * r * .80, .885 - v * .16))
        with b.bone(f'thigh.{S}'): b.surf(tas, 10, 8, mat); b.tube([tas(u / 8, 1, .002) for u in range(9)], .0048, trim, 5)


# ------------------------------------------------------------------ posed figures baked into another model (crews, statues)
def figure(b, bones, build, pose, at=(0, 0, 0), rot=0, lod=.42, k=1.0):
    """Build a person into a scratch builder, bend it with forward kinematics and merge it into b."""
    t = B(b.r.randrange(9999)); t.ao = False; old = LOD[0]; LOD[0] = lod
    try: build(t)
    finally: LOD[0] = old
    Q = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))).to_4x4(); Mx = {}
    for n, par, h in bones:
        h = Vector(h) * k; e = pose.get(n, (0, 0, 0)); R = Q @ Euler([D(a) for a in e]).to_matrix().to_4x4() @ Q.inverted(); loc = pose.get('@' + n); L = Matrix.Translation(Q @ Vector(loc)) if loc else Matrix.Identity(4); Mx[n] = (Mx[par] if par else Matrix.Identity(4)) @ Matrix.Translation(h) @ L @ R @ Matrix.Translation(-h)
    o = len(b.v); G = b.M @ Matrix.Translation(at) @ Matrix.Rotation(D(rot), 4, 'Z')
    for v, w in zip(t.v, t.w):
        w = w or 'hips'; p = (Mx[w] @ v) if not isinstance(w, dict) else sum(((Mx[n] @ v) * q for n, q in w.items()), Vector()); b.v.append(G @ p); b.w.append(b._bone)
    b.f += [[i + o for i in f] for f in t.f]; b.fm += t.fm; b.ft += t.ft; b.fu += t.fu; b.fs += t.fs
