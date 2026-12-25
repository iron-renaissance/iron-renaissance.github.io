"""Crops, mines and every remaining building, fortification and landform from Iron-Renaissance-Design.md."""
from kit import *
from buildings import pad, clutter, barrel_gun, flame, cypress
from terrain import tile, sm, n2, T
import units
from units import crew, HAUL, POINT, SIT
G = lambda n, l, c='buildings', **k: asset(n, c, l, **k)
def redo(name):
    """Replace an earlier, simpler model of the same name."""
    def deco(fn): REG[name]['fn'] = fn; return fn
    return deco


# ------------------------------------------------------------------ crops
def ribbon(vs, fs, pts, wid, side):
    """Bent leaf strip appended to raw lists."""
    o = len(vs); n = len(pts)
    for i, p in enumerate(pts): w = wid * math.sin(math.pi * (.12 + .88 * i / (n - 1))) ** .7 if i < n - 1 else .002; vs += [p - side * w, p + Vector((0, 0, -.25 * w)), p + side * w]
    for i in range(n - 1): a = o + i * 3; fs += [[a, a + 1, a + 4, a + 3], [a + 1, a + 2, a + 5, a + 4]]


def wheat(b, pts, h=(.72, .98), ripe=True):
    """Stalks with nodding bearded ears."""
    r = b.r; S, E, A = ([], []), ([], []), ([], [])
    for x, y, z in pts:
        for _ in range(4):
            X, Y = x + r.gauss(0, .07), y + r.gauss(0, .07); H = r.uniform(*h); a = r.uniform(-.9, .9) + .5; d = Vector((math.cos(a), math.sin(a), 0)); lean = r.uniform(.03, .13); p = [Vector((X, Y, z)), Vector((X, Y, z + H * .5)) + d * lean * .3, Vector((X, Y, z + H * .88)) + d * lean]
            s_ = Vector((-d.y, d.x, 0)); ribbon(*S, p, .007, s_)
            if r.random() < .7: q = r.uniform(0, TAU); e = Vector((math.cos(q), math.sin(q), 0)); m = p[0].lerp(p[1], r.uniform(.5, 1.6)); ribbon(*S, [m, m + e * .07 + Vector((0, 0, .06)), m + e * .16 + Vector((0, 0, .0))], .009, Vector((-e.y, e.x, 0)))
            if not ripe: continue
            t = p[2]; u = (d * r.uniform(.5, 1.1) + Vector((0, 0, r.uniform(.2, .9)))).normalized(); L = r.uniform(.09, .13); o = len(E[0]); n_ = u.cross(s_)
            for k, w in ((0, .008), (.25, .019), (.7, .016), (1, .003)): c = t + u * L * k + Vector((0, 0, -.02 * k * k)); E[0].extend([c + s_ * w, c + n_ * w, c - s_ * w, c - n_ * w])
            for k in range(3): E[1].extend([[o + k * 4 + j, o + k * 4 + (j + 1) % 4, o + k * 4 + 4 + (j + 1) % 4, o + k * 4 + 4 + j] for j in range(4)])
            for k in range(4): c = t + u * L * (.4 + .15 * k); w = s_ * (1 if k % 2 else -1) * .5 + n_ * r.uniform(-.4, .4); o = len(A[0]); A[0].extend([c - s_ * .002, c + s_ * .002, c + (u + w * .45) * .10]); A[1].append([o, o + 1, o + 2])
    m = 'straw' if ripe else 'leaf2'; b.add(*S, m, tints=[r.uniform(.6, 1.15) for _ in S[1]]); E[1] and b.add(*E, 'wheat', tints=[r.uniform(.75, 1.25) for _ in E[1]]); A[1] and b.add(*A, 'wheat', tints=[r.uniform(.9, 1.4) for _ in A[1]])


def maize(b, x, y, z=0.0, H=2.0, ripe=True):
    r = b.r; a0 = r.uniform(0, TAU); lean = Vector((r.uniform(-.06, .06), r.uniform(-.06, .06), 0)); st = lambda t: Vector((x, y, z + H * .86 * t)) + lean * t * t
    b.tube([st(i / 6) for i in range(7)], [.024, .023, .021, .019, .016, .012, .008], 'husk', 6); [b.torus(st(t), .023 - .010 * t, .004, 'husk', seg=6, sec=3) for t in (.14, .28, .42, .56)]
    vs, fs = [], []; n = max(5, int(H * 5.2))
    for i in range(n):
        t = .10 + .84 * i / n; a = a0 + math.pi * i + r.uniform(-.35, .35); d = Vector((math.cos(a), math.sin(a), 0)); L = H * r.uniform(.30, .42) * (1 - .45 * abs(t - .5)); p = st(t); up = r.uniform(.22, .36) * L; ribbon(vs, fs, [p, p + d * L * .22 + Vector((0, 0, up)), p + d * L * .50 + Vector((0, 0, up * 1.15)), p + d * L * .78 + Vector((0, 0, up * .45)), p + d * L * .95 + Vector((0, 0, -up * .55)), p + d * L * 1.0 + Vector((0, 0, -up * 1.35))], .042 * min(1.2, H / 1.7), Vector((-d.y, d.x, 0)))
    b.add(vs, fs, 'husk' if r.random() < .75 else 'leaf2', smooth=True, tints=[r.uniform(.75, 1.25) for _ in fs])
    if ripe:
        for k in range(r.choice((1, 2, 2))):
            t = .44 + .13 * k; a = a0 + math.pi * k + .6; d = Vector((math.cos(a), math.sin(a), 0)); p = st(t) + d * .022; u = (d * .55 + Vector((0, 0, 1))).normalized(); L = r.uniform(.21, .27)
            b.tube([p, p + u * L * .3, p + u * L * .7, p + u * L * .95], [.022, .038, .034, .012], 'corn', 9)
            for q in range(3): e = Matrix.Rotation(q * TAU / 3 + .4, 3, u) @ d; vs, fs = [], []; ribbon(vs, fs, [p, p + u * L * .35 + e * .042, p + u * L * .62 + e * .052, p + u * L * .80 + e * (.085 if q else .055)], .036, u.cross(e)); b.add(vs, fs, 'husk', smooth=True, tints=[r.uniform(.9, 1.35) for _ in fs])
            [b.tube([p + u * L * .94, p + u * L * 1.10 + d * r.uniform(-.02, .04), p + u * L * 1.08 + d * r.uniform(.03, .08)], .0035, 'silk', 3) for _ in range(6)]
        top = st(1)
        for q in range(8): a = q * 2.4; d = Vector((math.cos(a), math.sin(a), 0)); k = .10 if q else 0; b.tube([top, top + d * k * .5 + Vector((0, 0, H * .07)), top + d * k * 1.3 + Vector((0, 0, H * (.13 if q else .17)))], [.004, .007, .002], 'silk', 4)


def field(b, w, d, z=.05):
    """Ploughed soil with furrows along Y; returns a height function."""
    H = lambda x, y: z + .055 * math.sin(x * TAU / .62) + .03 * n2(x, y, 1.6, 4)
    f0 = len(b.f)
    b.land(lambda u, v: Vector(((u - .5) * w, (v - .5) * d, H((u - .5) * w, (v - .5) * d) if .015 < u < .985 and .015 < v < .985 else 0)), int(w * 12), int(d * 7), lambda p, u, v: (1, 0, 0)); b.ft = b.ft[:f0] + [q * .68 for q in b.ft[f0:]]; return H


def crop(name, label, kind):
    @G(name, label, 'nature')
    def _(A):
        b = A.part(); b.ao = False; W, D_ = 7.6, 7.6; H = field(b, 8, 8); r = b.r
        rows = [(-W / 2 + .3 + i * .62, -D_ / 2 + .2 + k * s) for s in ((.19,) if 'wheat' in kind else (.44,)) for i in range(int(W / .62)) for k in range(int((D_ - .3) / s))]
        if kind == 'wheat': wheat(b, [(x + o, y + r.uniform(-.05, .05), H(x, y) - .03) for x, y in rows for o in (-.17, 0, .17)])
        elif kind == 'wheat_green': wheat(b, [(x + o, y, H(x, y) - .03) for x, y in rows for o in (-.1, .1)], (.28, .45), False)
        elif kind == 'wheat_cut':
            wheat(b, [(x + r.uniform(-.1, .1), y, H(x, y) - .03) for x, y in rows for _ in (0, 1)], (.07, .14), False); b.fm = ['straw' if m == 'leaf2' else m for m in b.fm]
            for x, y in ((-2.4, -2), (.2, -2.4), (2.5, -1.8), (-1.4, .8), (1.5, 1), (-2.6, 2.6), (.3, 2.8), (2.7, 2.6)): sheaf(b, x, y)
        elif kind == 'corn': [maize(b, x + r.uniform(-.05, .05), y + r.uniform(-.07, .07), H(x, y) - .03, r.uniform(1.75, 2.2)) for x, y in rows]
        elif kind == 'corn_young': [maize(b, x + r.uniform(-.04, .04), y + r.uniform(-.05, .05), H(x, y) - .03, r.uniform(.55, .8), False) for x, y in rows]
        elif kind == 'vegetables':
            for x, y in rows:
                i = round((x + W / 2) / .62) % 4; z = H(x, y)
                if i == 0:  # cabbage
                    b.ball((x, y, z + .09), .10, 'leaf2', 10, 7)
                    for q in range(9): a = q * 2.4; k = .10 + .008 * q; vs, fs = [], []; e = Vector((math.cos(a), math.sin(a), 0)); ribbon(vs, fs, [Vector((x, y, z + .02)) + e * .03, Vector((x, y, z + .08)) + e * k, Vector((x, y, z + .13)) + e * k * 1.45, Vector((x, y, z + .10)) + e * k * 1.8], .075, Vector((-e.y, e.x, 0))); b.add(vs, fs, 'leaf2' if q % 2 else 'husk', smooth=True)
                elif i == 1: b.leaves((x, y, z + .10), (.13, .13, .12), 'leaf', 12, .10, mats=['leaf', 'leaf2'])
                elif i == 2: b.grass((x, y, z), 16, .32, .05, 'leaf2'); b.ball((x, y, z + .015), (.045, .045, .05), 'food', 8, 6)
                else:
                    if r.random() < .55: b.ball((x, y, z + .10), (.16, .16, .115), 'food', 14, 8); [b.torus((x, y, z + .10), .10, .012, 'food', (90, 0, q * 30), 10, 4) for q in range(6)]; b.rod((x, y, z + .2), (x + .03, y, z + .28), .016, 'husk', seg=5)
                    b.leaves((x + .1, y + .1, z + .08), (.22, .2, .06), 'leaf', 9, .16)
        for i in range(70): a = r.uniform(0, 4); s_ = int(a); q = (a - s_ - .5) * 8; x, y = ((q, -3.95), (3.95, q), (q, 3.95), (-3.95, q))[s_]; b.tuft(x, y, 0, r.uniform(.15, .38), 12, .14)


def sheaf(b, x, y, k=1.0):
    for q in range(5): a = q * TAU / 5; b.tube([(x + math.cos(a) * .22 * k, y + math.sin(a) * .22 * k, 0), (x + math.cos(a) * .06 * k, y + math.sin(a) * .06 * k, .55 * k), (x + math.cos(a) * .15 * k, y + math.sin(a) * .15 * k, .95 * k)], [.085 * k, .05 * k, .10 * k], 'straw', 9)
    b.torus((x, y, .56 * k), .11 * k, .02, 'rope', seg=12); wheat(b, [(x + b.r.gauss(0, .06), y + b.r.gauss(0, .06), .66 * k) for _ in range(9)], (.22, .36))
for n, l, k in (('wheat_field', 'Wheat field (ripe)', 'wheat'), ('wheat_field_young', 'Wheat field (growing)', 'wheat_green'), ('wheat_field_harvested', 'Wheat field (harvested)', 'wheat_cut'), ('corn_field', 'Corn field (ripe)', 'corn'), ('corn_field_young', 'Corn field (growing)', 'corn_young'), ('vegetable_plot', 'Vegetable garden', 'vegetables')): crop(n, l, k)


@redo('farm')
def _(A):
    b = A.part(); pad(b, 14.5, 11, 'dirt', .06); r = b.r
    with b.at((2.2, .1, .03)):
        H = field(b, 8.4, 8.4); wheat(b, [(x + r.uniform(-.06, .06), y, H(x, y) - .03) for x in [-3.9 + i * .21 for i in range(20)] for y in [-3.9 + k * .21 for k in range(38)] if not (x > -1.2 and y < -2.2)]); [maize(b, .8 + i * .62, -1.7 + k * .46, H(.8 + i * .62, -1.7 + k * .46) - .03, r.uniform(1.7, 2.1)) for i in range(6) for k in range(12)]
        for x, y in ((-.4, -3.2), (.7, -2.8), (1.8, -3.3), (2.9, -2.8)): sheaf(b, x, y)
        for i in range(9): b.ball((3.6 + r.uniform(-.25, .25), -3.4 + r.uniform(-.25, .25), .10), (.15, .15, .11), 'food', 12, 7)
    b.fence((-2.2, -4.3, 0), (6.6, -4.3, 0)); b.fence((6.6, -4.3, 0), (6.6, 4.5, 0)); b.fence((6.6, 4.5, 0), (-2.2, 4.5, 0))
    with b.at((-4.7, 1.4, 0), 90): b.frame_walls(4.2, 3.2, 2.3); b.gable(4.2, 3.2, 1.9, 2.3, 'thatch')
    with b.at((-4.7, -.7, 0)): b.door(-.5, .9, 1.75); b.window(.75, .9, .55, .6, glow=True, shutters=True)
    with b.at((-6.3, 1.4, 0), 270): b.window(.4, .9, .55, .6)
    b.chimney(-5.3, 2.4, 2.6, 2.1, .5)
    with b.at((-5.6, -3.0, 0)):  # open hay shed
        for x in (-1, 1): [b.box((x, y, 0), (.13, .13, 1.9), 'timber') for y in (-.75, .75)]
        b.gable(2.1, 1.6, .7, 1.9, 'thatch', .28, gables=False); b.ball((0, 0, .30), (.85, .62, .75), 'straw', 16, 9, z0=-.3); wheat(b, [(r.uniform(-.7, .7), r.uniform(-.5, .5), .55) for _ in range(34)], (.25, .42), False); b.fm = ['straw' if m == 'leaf2' and i > len(b.fm) - 800 else m for i, m in enumerate(b.fm)]
    b.barrel((-3.0, -1.6, .05), .26, .7); b.sack((-3.3, -2.6, .05), .25); b.sack((-2.9, -3.0, .05), .24, 50)
    with b.at((2.0, 3.6, .1)):  # scarecrow
        b.rod((0, 0, 0), (0, 0, 2.0), .04, 'wood'); b.rod((-.75, 0, 1.45), (.75, 0, 1.42), .035, 'wood'); b.surf(lambda u, v: (math.cos(u * TAU) * (.16 + .13 * v), math.sin(u * TAU) * (.12 + .1 * v), 1.55 - v * .75 + .05 * math.sin(u * 23) * v), 26, 8, 'brown'); [b.tube([(q * .1, 0, 1.47), (q * .66, 0, 1.43)], [.10, .075], 'brown', 9) for q in (-1, 1)]; b.ball((0, 0, 1.72), .14, 'linen', 12, 9); b.lathe((0, 0, 1.80), [(.30, 0), (.14, .03), (.11, .18), (.01, .22)], 'straw', 16)
    crew(b, 'farmer', (-1.4, -3.4, .1), 60, None)


# ------------------------------------------------------------------ mines and quarry
def hillside(b, R=4.6, H=4.2, front=-.55, seed=3.0, w=11.5, d=10.5, n=120, open_=1.25):
    """Rock hill with a hewn face at y = front and an adit cut into it. Returns its height function."""
    def h(x, y):
        e = math.hypot(x / R, (y - 1.9) / (R * .82)) + .16 * n2(x, y, .5, seed); m = H * (1 - sm(.12, 1.02, e)) * (1 + .20 * n2(x, y, .7, seed + 4)); f = sm(front - .12 + .34 * n2(x, 0, .9, seed), front + .55 + .4 * n2(x, 1, 1.3, seed), y); m *= f; t = m / .62; g = math.floor(t); m = .62 * lerp(t, g + sm(.25, .8, t - g), .62)
        return max(0, m + .16 * n2(x, y, 2.6, seed) * min(1, m)) * (0 if abs(x) < open_ and y < front + 1.5 else 1)
    b.land(lambda u, v: Vector(((u - .5) * w, (v - .42) * d, h((u - .5) * w, (v - .42) * d) + .03)), n, int(n * .9), lambda p, u, v: (max(.0, 1 - max(0, p.z - .25) * .9) * min(1, 6 * min(u, 1 - u, v, 1 - v)), 0, 0)); return h


def vein(b, h, ore, n, box):
    for _ in range(n):
        x, y = b.r.uniform(box[0], box[1]), b.r.uniform(box[2], box[3]); z = h(x, y)
        if z < .35: continue
        with b.at((x, y, z), [b.r.uniform(-50, 50) for _ in range(3)]): k = b.r.uniform(.05, .15); [b.box((b.r.uniform(-k, k), b.r.uniform(-k, k), -k * .5), (k * b.r.uniform(.6, 1.3), k * b.r.uniform(.6, 1.2), k * b.r.uniform(.7, 1.5)), ore, rot=[b.r.uniform(-40, 40) for _ in range(3)], ch=.012, jit=.35) for _ in range(3)]


def lantern(b, x, y, z): b.box((x, y, z), (.12, .12, .19), 'glow', ch=.02); [b.rod((x + i * .06, y + j * .06, z), (x + i * .06, y + j * .06, z + .2), .009, 'iron', seg=4) for i in (-1, 1) for j in (-1, 1)]; b.lathe((x, y, z + .19), [(.10, 0), (.02, .08)], 'iron', 8); b.torus((x, y, z + .31), .035, .007, 'iron', (90, 0, 0), 8, 4)


def orecart(b, x, y, rot, ore, full=True):
    with b.at((x, y, .12), rot):
        [b.box((q * .40, 0, .24), (.05, 1.15, .52), 'plank', rot=(0, q * 9, 0)) for q in (-1, 1)]; [b.box((0, q * .56, .24), (.80, .05, .52), 'plank') for q in (-1, 1)]; b.box((0, 0, .20), (.74, 1.1, .06), 'wood'); [b.box((0, yy, .22), (.96, .055, .56), 'iron', taper=1.12) for yy in (-.38, .38)]
        for xx in (-.36, .36):
            for yy in (-.34, .34): b.lathe((xx, yy, .15), [(.05, -.035), (.15, -.035), (.15, .02), (.17, .022), (.17, .035), (.05, .035)], 'iron', 16, rot=(0, 90, 0)); b.cyl((xx, yy, .15), .03, .01, 'steel')
        if full: [b.blob((b.r.uniform(-.28, .28), b.r.uniform(-.45, .45), .70 + b.r.uniform(-.03, .12)), b.r.uniform(.08, .16), b.r.choice([ore, ore, 'rock']), .5, 2.4, 9, 7) for _ in range(30)]


def rails(b, pts):
    for p, q in zip(pts, pts[1:]):
        p, q = Vector((*p, .10)), Vector((*q, .10)); d = (q - p).normalized(); s = Vector((-d.y, d.x, 0)) * .36; [b.beam(p + s * k, q + s * k, .045, 'iron', h=.07) for k in (-1, 1)]; n = max(1, round((q - p).length / .38)); [b.beam(p.lerp(q, i / n) - s * 1.55 - Vector((0, 0, .06)), p.lerp(q, i / n) + s * 1.55 - Vector((0, 0, .06)), .15, 'wood', h=.08) for i in range(n)]


def mine2(A, ore, seed, sluice):
    b = A.part(); b.ao = False; pad(b, 12.5, 11.5, 'dirt', .05); r = b.r; h = hillside(b, seed=seed)
    b.box((0, .55, 0), (2.5, 1.9, 2.35), 'eye', ch=0)
    for i, y in enumerate((-1.25, -.55, .15)):  # square-set timbering receding into the adit
        for q in (-1, 1): b.beam((q * 1.05, y, 0), (q * .90, y, 2.12), .23, 'timber'); b.beam((q * .92, y, 1.55), (q * .45, y, 2.10), .13, 'timber'); b.box((q * 1.07, y, 0), (.36, .36, .10), 'cut2')
        b.beam((-1.30, y, 2.22), (1.30, y, 2.22), .26, 'timber')
    for i in range(9): b.box((-1.25 + i * .31, -.55, 2.35), (.28, 1.85, .07), 'plank', rot=(r.uniform(-1.5, 1.5), 0, 0))
    for q in (-1, 1): [b.box((q * (1.16 + .02 * i), -.35, .1 + i * .29), (.07, 1.7, .26), 'plank', rot=(0, 0, r.uniform(-2, 2))) for i in range(7)]
    for _ in range(26): x = r.uniform(-1.5, 1.5); b.blob((x, r.uniform(-.9, .3), 2.52 + r.uniform(0, .16)), r.uniform(.09, .22), 'rock', .45, 2)
    lantern(b, -.72, -1.42, 1.62); lantern(b, .98, -1.42, 1.50); vein(b, h, ore, 95, (-3.6, 3.6, -.7, 2.6))
    rails(b, [(0, .4), (0, -2.6), (.9, -4.0), (2.3, -4.7)]); orecart(b, 0, -2.0, 0, ore); orecart(b, 1.75, -4.42, 63, ore)
    for i in range(110): a, q = r.uniform(0, TAU), abs(r.gauss(0, .55)); b.blob((3.6 + math.cos(a) * q, -2.7 + math.sin(a) * q, .05 + max(0, .62 - q * .62)), r.uniform(.07, .20), ore if r.random() < .6 else 'rock', .5, 2.2, 8, 6)  # stockpile
    with b.at((-3.2, -1.6, 0)):  # headframe with winding wheel
        for x in (-.75, .75): b.beam((x, -.75, 0), (x * .55, 0, 4.3), .19, 'timber'); b.beam((x, .75, 0), (x * .55, 0, 4.3), .19, 'timber'); b.beam((x * .86, -.52, 1.4), (x * .86, .52, 1.4), .12, 'wood')
        [b.beam((-.64, y, 1.4), (.64, y, 1.4), .12, 'wood') for y in (-.5, .5)]; b.beam((-.72, -.72, .15), (.55, -.42, 2.1), .10, 'wood'); b.beam((.72, .72, .15), (-.55, .42, 2.1), .10, 'wood'); b.beam((-.6, 0, 4.3), (.6, 0, 4.3), .2, 'timber'); b.wheel((0, 0, 4.0), .55, .10, 8); b.rod((-.5, 0, 4.0), (.5, 0, 4.0), .045, 'iron')
        b.box((0, 0, 0), (1.25, 1.2, .16), 'timber'); b.box((0, 0, .15), (.95, .9, .04), 'eye', ch=0); b.rod((0, .54, 4.0), (0, .30, .5), .018, 'rope', seg=5); b.lathe((0, .28, .22), [(.17, 0), (.24, .38)], 'plank', 14); [b.torus((0, .28, z), .2, .013, 'iron', seg=14, sec=4) for z in (.28, .52)]
        b.lathe((0, -1.25, .75), [(.16, -.6), (.16, .6)], 'wood', 12, rot=(0, 90, 0)); [b.beam((q * .75, -1.25, 0), (q * .75, -1.25, .9), .13, 'timber') for q in (-1, 1)]; [b.torus((-.35 + i * .07, -1.25, .75), .175, .018, 'rope', (0, 90, 0), 14, 4) for i in range(10)]; b.rod((.75, -1.25, .75), (1.0, -1.25, .75), .025, 'iron'); b.rod((1.0, -1.25, .75), (1.0, -1.25, 1.1), .025, 'iron'); b.rod((0, -.54, 4.0), (0, -1.22, .92), .018, 'rope', seg=5)
    if sluice:  # washing trough for gold
        for q in (-1, 1): b.beam((2.6, .1 + q * .26 - .9, 1.35), (5.2, .1 + q * .26 - .9, .55), .05, 'plank', h=.26)
        b.beam((2.6, -.8, 1.24), (5.2, -.8, .44), .5, 'wood', h=.05); w = [Vector((2.62, -.8, 1.33)), Vector((5.2, -.8, .53))]; b.surf(lambda u, v: w[0].lerp(w[1], v) + Vector((0, (u - .5) * .46, .02 * math.sin(v * 40 + u * 5))), 6, 40, 'water'); [b.beam((x, -1.15, 0), (x, -1.15, z), .09, 'timber') or b.beam((x, -.45, 0), (x, -.45, z), .09, 'timber') for x, z in ((2.8, 1.3), (3.9, .95), (4.9, .62))]; b.barrel((5.35, -1.5, .03), .30, .5); [b.ball((5.35 + r.uniform(-.18, .18), -1.5 + r.uniform(-.18, .18), .53), .05, 'gold', 7, 5) for _ in range(20)]
    else: b.stones((4.6, -.9, .03), 2, .4); b.logs((4.4, .5, .03), 3, 2, .13, 80)
    b.barrel((-1.75, -1.9, .03), .26, .7); b.crate((-1.7, -2.7, .03), .55, 14); [b.beam((-1.55 + i * .16, -3.3, .03), (-1.75 + i * .16, -2.98, .85), .032, 'plank') or b.tube([(-1.98 + i * .16, -3.02, .76), (-1.75 + i * .16, -2.98, .87), (-1.52 + i * .16, -2.94, .76)], [.006, .025, .006], 'iron', 5) for i in range(3)]; b.logs((-4.6, -3.6, .03), 3, 2.0, .13, 20)
    b.box((1.9, -1.6, 0), (.10, .10, 2.4), 'timber'); b.banner((1.9, -1.68, 2.3), .55, .95); crew(b, 'miner', (.95, -2.5, .08), 100, None); crew(b, 'miner', (2.9, -3.3, .08), -140, {'spine': (28, 0, 0)})
    [b.tuft(x, y, max(0, h(x, y)), r.uniform(.18, .4), 14, .16) for x, y in [(r.uniform(-4.6, 4.6), r.uniform(1.6, 5.6)) for _ in range(60)]]; [b.leaves((x, y, h(x, y) + .25), (.5, .45, .38), 'leaf', 60, .13, mats=['leaf', 'leaf2']) for x, y in ((-2.4, 3.6), (1.9, 4.0), (3.6, 2.4))]
redo('gold_mine')(lambda A: mine2(A, 'gold', 3.0, True)); redo('iron_mine')(lambda A: mine2(A, 'ironore', 17.0, False))


@redo('quarry')
def _(A):
    b = A.part(); b.ao = False; pad(b, 13, 12, 'sand', .05); r = b.r
    def h(x, y):  # benches hewn into a rock shelf
        e = 1 - sm(3.6, 5.4, math.hypot(x * .92, (y - 2.2) * .9) + .5 * n2(x, y, .5, 8)); q = y + .30 * n2(x, 2, .8, 5) + .22 * abs(x) ** 1.2 * .3; st = sum(1.15 * sm(a, a + .14, q) for a in (-.1, 1.3, 2.7)); return max(0, st * e + .07 * n2(x, y, 2.4, 3) * min(1, st)) + .03
    b.land(lambda u, v: Vector(((u - .5) * 12, (v - .42) * 11, h((u - .5) * 12, (v - .42) * 11))), 130, 120, lambda p, u, v: (.25 * min(1, 5 * min(u, 1 - u, v, 1 - v)), .5 * min(1, 5 * min(u, 1 - u, v, 1 - v)), 0))
    for z, y in ((0, -.05), (1.15, 1.35), (2.3, 2.75)):  # half-cut blocks still in the face
        for i in range(8):
            x = -3.4 + i * .95 + r.uniform(-.1, .1)
            if r.random() < .72: s_ = r.uniform(.7, 1.05); b.box((x, y + r.uniform(-.16, .1), z), (s_ * .95, .8, r.uniform(.55, 1.05)), r.choice(['cut', 'cut2', 'cut']), rot=(0, 0, r.uniform(-3, 3)), ch=.035, jit=.22); [b.rod((x - s_ * .35 + k * s_ * .23, y - .42, z + .9), (x - s_ * .35 + k * s_ * .23, y - .42, z + .55), .016, 'eye', seg=5) for k in range(4)]
    b.crane((-2.6, -2.2, .03), 4.6, 2.7, 25); [b.stones((x, y, .04), n, s_, q) for x, y, n, s_, q in ((3.0, -2.6, 3, .5, 0), (4.4, -1.3, 2, .5, 14), (-4.6, -3.4, 2, .55, 30))]; b.box((.6, -3.3, .03), (1.4, .85, .7), 'cut', rot=(0, 0, 12)); [b.box((.6 + r.uniform(-1.2, 1.2), -3.3 + r.uniform(-1, 1), .03), (r.uniform(.05, .18),) * 3, 'cut', rot=[r.uniform(0, 90) for _ in range(3)]) for _ in range(70)]
    b.beam((2.0, -.9, 0), (2.25, .15, 2.6), .06, 'wood') or b.beam((2.5, -.9, 0), (2.75, .15, 2.6), .06, 'wood'); [b.beam((2.0 + i * .028, -.9 + i * .116, .25 + i * .27), (2.5 + i * .028, -.9 + i * .116, .25 + i * .27), .045, 'plank') for i in range(9)]
    with b.at((4.6, 1.2, 0)):
        for x in (-.9, .9): [b.box((x, y, 0), (.14, .14, 2), 'timber') for y in (-.8, .8)]
        b.gable(1.9, 1.8, .8, 2, 'thatch', .3, gables=False); b.box((0, 0, .03), (1.2, .5, .8), 'plank')
    orecart(b, -.9, -4.2, 70, 'cut'); crew(b, 'miner', (.0, -2.5, .06), 150, None); crew(b, 'builder', (1.7, -3.2, .06), 260, None)


# ------------------------------------------------------------------ missing civic and royal buildings
def block(b, w, d, h, z=0, mat='stone'): b.box((0, 0, z), (w, d, h), mat); b.box((0, 0, z + h - .12), (w + .22, d + .22, .2), 'cut'); b.box((0, 0, z), (w + .2, d + .2, .4), 'cut2')
def row(b, n, L, fn): [fn(lerp(-L / 2, L / 2, (i + .5) / n), i) for i in range(n)]
def buttress(b, x, h, k=1.0): b.box((x, -.28 * k, 0), (.42 * k, .7 * k, h * .55), 'stone2', taper=1); b.box((x, -.18 * k, h * .55), (.38 * k, .5 * k, h * .3), 'cut2', taper_y=.5); b.lathe((x, -.16 * k, h * .85), [(.16 * k, 0), (.02, .55 * k)], 'cut', 4, smooth=False)
def rose(b, x, z, r_):
    b.cyl((0, 0, 0), .001, .001, 'cut')
    with b.at((x, -.06, z), (90, 0, 0)): b.torus((0, 0, 0), r_, .11, 'cut', seg=28); b.cyl((0, 0, -.05), r_, .06, 'glass', seg=28); [b.rod((0, 0, .03), (math.cos(a) * r_, math.sin(a) * r_, .03), .03, 'cut', seg=5) for a in [i * TAU / 12 for i in range(12)]]; b.torus((0, 0, .03), r_ * .5, .04, 'cut', seg=18, sec=5); b.ball((0, 0, .04), r_ * .16, 'gold', 9, 6)
def columns(b, n, L, h, y, r_=.20): row(b, n, L, lambda x, i: (b.lathe((x, y, 0), [(r_ * 1.45, 0), (r_ * 1.45, .14), (r_ * 1.05, .22), (r_, h * .5), (r_ * .86, h - .3), (r_ * 1.3, h - .14), (r_ * 1.4, h)], 'cut', 18)))


@G('house_stone', 'Stone house')
def _(A):
    b = A.part(); pad(b, 8, 7); block(b, 5.2, 4.2, 2.8); b.gable(5.2, 4.2, 2.3, 2.8, 'slate', wall='stone', beams=False)
    with b.wall_frame(0, 2.1): b.door(-1.2, arch=True, h=2); b.window(.5, .9, .6, .8, shutters=True, glow=True, box=True); b.window(1.7, .9, .6, .8, shutters=True)
    with b.wall_frame(1, 2.6): b.window(-.9, .9); b.window(.9, .9, glow=True); b.window(0, 3.3, .5, .6); 
    with b.wall_frame(1, 2.62): 
        with b.at((-1.6, 0, 0)): b.ivy(1.1, 2.6, .05)
    b.chimney(-1.8, .8, 3.4, 2.6); clutter(b, [('barrel', 3.1, -1.4), ('bush', -3, -2.2), ('sack', 2.9, -2.2)]); b.logs((-3.2, .8, .05), 3, 1.6, .12, 90)


@G('residential_block', 'Residential block (Tier IV)')
def _(A):
    b = A.part(); pad(b, 15, 10.5, 'cobble'); r = b.r
    for i, (x, w, m, h2) in enumerate(((-4.3, 4.2, 'tile', 2.4), (0, 4.4, 'slate', 2.9), (4.3, 4.2, 'tile', 2.5))):
        with b.at((x, .6 + .3 * (i % 2), 0)):
            block(b, w, 5, 2.6); b.frame_walls(w + .2, 5.4, h2, 2.6, .1, base_mat='timber'); b.frame_walls(w + .3, 5.6, 2.2, 2.6 + h2, .1, base_mat='timber'); top = 4.8 + h2
            with b.at((0, 0, 0), 90): b.gable(5.6, w + .3, 2.4, top, m, .28)
            with b.wall_frame(0, 2.5): b.door(-1.0, arch=True, h=2.1); b.window(.8, .8, .9, 1.0, arch=True, glow=i == 1)
            for z, o in ((2.6, 2.7), (2.6 + h2, 2.8)):
                with b.wall_frame(0, o, z): [b.window(q, .7, .6, .85, shutters=q != 0, glow=r.random() < .4, box=r.random() < .5) for q in (-1.25, 0, 1.25)]
            with b.wall_frame(0, 2.95, top): b.window(0, .7, .55, .7, glow=i == 0)
            b.chimney(w * .3, 1.4, top + .6, 1.9, .5)
    with b.wall_frame(0, 2.45): b.box((2.2, -.55, 2.4), (.05, 1.1, .05), 'iron'); b.box((2.2, -.75, 1.72), (.05, .7, .62), 'wood'); b.ball((2.2, -.75, 2.0), (.05, .16, .16), 'gold', 10, 7)
    for k, (z, y) in enumerate(((4.4, -2.9),)): b.rod((-2.6, y, z), (2.6, y - .05, z - .1), .012, 'rope', seg=4); [b.surf(lambda u, v, q=q: (q + (u - .5) * .55, y - .03 + .03 * math.sin(u * 9 + v * 3), z - .08 - v * .62), 6, 5, m) for q, m in ((-1.6, 'white'), (-.8, 'red'), (.1, 'linen'), (.9, 'ochre'), (1.7, 'white'))]
    clutter(b, [('barrel', -6.6, -2.7), ('crate', -5.9, -3), ('bush', 6.7, -2.6)]); crew(b, 'villager_f', (2.0, -3.7, .08), 30, None)


@G('military_quarters', 'Military quarters')
def _(A):
    b = A.part(); pad(b, 13, 9); block(b, 9.5, 4.6, 2.5); b.frame_walls(9.7, 4.9, 2.2, 2.5, .1, base_mat='timber'); b.gable(9.7, 4.9, 2.3, 4.7, 'slate', .4)
    with b.wall_frame(0, 2.3): b.door(0, 1.3, 2.1, True); [b.window(x, .9, .5, .8, glow=x in (-2, 3.4)) for x in (-3.6, -2, 2, 3.4)]
    with b.wall_frame(0, 2.45, 2.5): row(b, 7, 9, lambda x, i: b.window(x, .7, .55, .75, shutters=True, glow=i % 3 == 0)); b.banner((-2.0, -.1, 2.0), .6, 1.5); b.banner((2.0, -.1, 2.0), .6, 1.5)
    b.chimney(-3.4, .9, 5.4, 2); b.chimney(3.4, .9, 5.4, 2)
    for x in (-4.4, -3.6): b.box((x, -3.5, .05), (.1, .1, 1.3), 'wood')
    b.box((-4, -3.5, 1.1), (1.2, .1, .1), 'wood'); [b.rod((-4.4 + i * .2, -3.75, .05), (-4.4 + i * .2, -3.45, 2.2), .02, 'plank', seg=5) or b.lathe((-4.4 + i * .2, -3.44, 2.2), [(.03, 0), (.045, .08), (.002, .25)], 'steel', 6) for i in range(5)]
    clutter(b, [('crate', 4.6, -3), ('barrel', 5.2, -2.2)]); crew(b, 'spearman', (1.3, -3.2, .08), 0, None)


@G('royal_guard_hq', 'Royal guard headquarters')
def _(A):
    b = A.part(); pad(b, 13, 12, 'cobble'); block(b, 7.4, 6, 5.4); b.corbels(7.4, 6, 5.0); b.merlons(7.8, 6.4, 5.4)
    with b.at((0, 0, 5.4)): b.hip(6, 4.6, 2.6, .5, 'slate', .1)
    for x, y in ((-3.7, -3), (3.7, -3), (3.7, 3), (-3.7, 3)):
        with b.at((x, y, 0)): b.tower(1.15, 6.6, flag=y < 0)
    with b.wall_frame(0, 3):
        b.door(0, 1.9, 2.9, True, double=True); [b.window(x, 3.4, .6, 1.2, True, glow=True) for x in (-1.6, 0, 1.6)]; [b.banner((q * 1.65, -.12, 3.0), .75, 2.0) for q in (-1, 1)]; b.sigil((0, -.12, 4.85), .7, 'gold')
    with b.wall_frame(1, 3.7): [b.window(x, 1.2, .5, 1.1, True) for x in (-1.2, 1.2)]; [b.window(x, 3.4, .5, 1.1, True, glow=True) for x in (-1.2, 1.2)]
    for i in range(3): b.box((0, -3.5 - i * .32, 0), (3.2 + i * .4, .4, .42 - i * .14), 'cut2')
    crew(b, 'royal_guard', (-1.7, -4.4, .1), 0, None); crew(b, 'royal_guard', (1.7, -4.4, .1), 0, None); [b.lathe((q * 2.5, -4.6, .05), [(.18, 0), (.10, .2), (.07, 1.0), (.26, 1.25), (.30, 1.4)], 'iron', 12) or flame(b, q * 2.5, -4.6, 1.4, .5) for q in (-1, 1)]


@G('cathedral', 'Cathedral')
def _(A):
    b = A.part(); pad(b, 15, 21, 'cobble'); W, L, H = 6.4, 14, 6.4
    with b.at((0, 1, 0)):
        block(b, W, L, H)
        with b.at((0, 0, 0), 90): b.gable(L, W, 3.9, H, 'slate', .22, wall='stone', beams=False)
        for q in (-1, 1):  # aisles, flying buttresses
            with b.at((q * 4.3, .6, 0)): b.box((0, 0, 0), (2.3, 11.6, 3.1), 'stone')
            e0, e1 = (q * 5.65, -5.4, 3.0), (q * 5.65, 6.6, 3.0); t0, t1 = (q * 3.2, -5.4, 4.3), (q * 3.2, 6.6, 4.3); b.tiles(*((e0, e1, t1, t0) if q > 0 else (e1, e0, t0, t1)), 'slate')
            with b.wall_frame(1 if q > 0 else 3, 5.45):
                for i in range(5):
                    x = (-4.9 + i * 2.7) * 1; buttress(b, x - .65, 4.6); i < 4 and b.window(x + .7, .9, .85, 1.7, True, glow=i % 2 == 0)
                    b.tube([(x - .65, .0, 3.9), (x - .65, .9, 4.9), (x - .65, 2.2, 5.6)], .13, 'cut', 6)
            with b.wall_frame(1 if q > 0 else 3, W / 2): [b.window(-4.2 + i * 2.7, 4.5, .8, 1.5, True, glow=True) for i in range(4)]
        for q in (-1, 1):
            with b.at((q * 3.3, -7.2, 0)):
                block(b, 2.9, 2.9, 10.4); [b.box((0, 0, z), (3.1, 3.1, .2), 'cut') for z in (3.4, 6.8)]
                for k in range(4):
                    with b.wall_frame(k, 1.45): b.window(0, 7.6, .9, 2.0, True); b.window(0, 4.3, .55, 1.6, True, glow=k == 0)
                b.corbels(2.9, 2.9, 10.0); [b.lathe((x * 1.3, y * 1.3, 10.4), [(.2, 0), (.2, .5), (.02, 1.5)], 'cut', 6, smooth=False) for x in (-1, 1) for y in (-1, 1)]
                with b.at((0, 0, 10.4)): b.cone(1.45, 5.2, 0, 'slate', 8, .02, False)
        with b.wall_frame(0, L / 2 + .02):
            b.door(0, 1.8, 3.1, True, double=True); rose(b, 0, 5.4, 1.15); b.prism([(-1.75, 0), (1.75, 0), (0, 1.5)], .4, 'cut', (0, -.12, 3.0)); b.sigil((0, -.40, 3.55), .55, 'gold')
        with b.at((0, 3.4, H + 3.2)): b.lathe((0, 0, 0), [(.8, 0), (.8, 1.6)], 'cut2', 8, smooth=False); b.cone(.85, 3.4, 1.6, 'slate', 8, .05, False)
        with b.at((0, 7, 0)): b.lathe((0, 0, 0), [(3.0, 0), (3.0, 4.6)], 'stone', 14, smooth=False); b.cone(3.0, 2.8, 4.6, 'slate', 14, .06, False)
    for i in range(4): b.box((0, -7.1 - i * .34, 0), (4.4 + i * .5, .45, .52 - i * .13), 'cut2')
    crew(b, 'bishop', (0, -8.9, .1), 0, None); clutter(b, [('bush', -6, -7), ('bush', 6, -7)]); [cypress(b, x, y, .9, 3.6) for x, y in ((-6.9, -3.5), (6.9, -3.5), (-6.9, 6), (6.9, 6))]


@G('royal_palace', 'Royal palace')
def _(A):
    b = A.part(); pad(b, 23, 18, 'cobble'); r = b.r
    def wing(x, y, w, d, h, rh, rot=0):
        with b.at((x, y, 0), rot):
            block(b, w, d, h); b.box((0, 0, h / 2 - .1), (w + .16, d + .16, .22), 'cut')
            with b.at((0, 0, h)): b.hip(w, d, rh, .1, 'slate', .32)
            for k in range(4):
                Lk = w if k % 2 == 0 else d
                with b.wall_frame(k, (d if k % 2 == 0 else w) / 2): row(b, max(2, round(Lk / 1.7)), Lk - .8, lambda q, i: (b.window(q, .75, .65, 1.35, True, glow=r.random() < .3), b.window(q, h / 2 + .45, .65, 1.35, True, glow=r.random() < .5)))
    wing(0, 3, 11, 6, 6, 3.4); wing(-7, 0, 4.6, 9, 5.2, 3); wing(7, 0, 4.6, 9, 5.2, 3)
    with b.at((0, 0, 0)):  # portico
        b.box((0, -.9, 0), (6.4, 2.6, .5), 'cut2'); [b.box((0, -2.4 - i * .32, 0), (5.4 + i * .5, .4, .4 - i * .13), 'cut2') for i in range(3)]
        with b.at((0, 0, .5)): columns(b, 6, 5.8, 4.0, -1.8, .24)
        b.box((0, -1.0, 4.5), (6.4, 2.6, .5), 'cut'); b.prism([(-3.3, 0), (3.3, 0), (0, 1.5)], 2.6, 'cut', (0, -1.0, 5.0)); b.sigil((0, -2.36, 5.55), .95, 'gold'); b.tiles((-3.5, -2.4, 4.98), (-3.5, .5, 4.98), (0, .5, 6.62), (0, -2.4, 6.62), 'slate') or b.tiles((3.5, .5, 4.98), (3.5, -2.4, 4.98), (0, -2.4, 6.62), (0, .5, 6.62), 'slate')
    with b.wall_frame(0, 0): b.door(0, 1.9, 3.2, True, z=.5, double=True)
    with b.at((0, 3, 8.0)): b.lathe((0, 0, 0), [(1.7, 0), (1.7, 2.0), (1.85, 2.05), (1.85, 2.25)], 'cut', 16, smooth=False); [b.box((math.cos(a) * 1.68, math.sin(a) * 1.68, .4), (.4, .4, 1.2), 'glow', rot=(0, 0, math.degrees(a)), ch=0) for a in [i * TAU / 8 for i in range(8)]]; b.lathe((0, 0, 2.2), [(1.75, 0), (1.62, .7), (1.15, 1.35), (.4, 1.7), (.3, 1.75)], 'slate', 20); b.lathe((0, 0, 3.9), [(.32, 0), (.32, .6), (.02, 1.1)], 'gold', 10); b.rod((0, 0, 5), (0, 0, 6.6), .04, 'brass'); b.flag((0, 0, 6.6), 1.6, .9)
    for x in (-9, 9):
        for y in (-4.2, 4.2):
            with b.at((x, y, 0)): b.tower(.95, 6.2, flag=y < 0)
    b.lathe((0, -5.6, 0), [(1.7, 0), (1.75, .5), (1.6, .5), (1.55, .3), (.01, .29)], 'cut', 24); b.lathe((0, -5.6, .40), [(1.56, 0), (.01, .01)], 'water', 24); b.lathe((0, -5.6, .3), [(.24, 0), (.16, .8), (.75, 1.05), (.80, 1.15), (.12, 1.1), (.10, 1.6), (.2, 1.7)], 'cut', 18); [b.tube([(math.cos(a) * .1, -5.6 + math.sin(a) * .1, 2.05), (math.cos(a) * .45, -5.6 + math.sin(a) * .45, 2.2), (math.cos(a) * .85, -5.6 + math.sin(a) * .85, 1.5), (math.cos(a) * 1.05, -5.6 + math.sin(a) * 1.05, .45)], .025, 'wake2', 5) for a in [i * TAU / 10 for i in range(10)]]
    for q in (-1, 1): [b.box((q * 3.7, y, 0), (2.6, .5, .55), 'leaf', ch=.1) or b.leaves((q * 3.7, y, .5), (1.35, .3, .2), 'leaf', 70, .10, mats=['leaf', 'leaf2', 'pink']) for y in (-4.2, -7.0)]; cypress(b, q * 5.6, -7.0, .85, 3.4); cypress(b, q * 2.2, -8, .8, 3.0); crew(b, 'royal_guard', (q * 1.5, -3.9, .08), 0, None)


@G('royal_forge', 'Royal forge')
def _(A):
    b = A.part(); pad(b, 13, 10); block(b, 6.4, 5, 3.4); b.gable(6.4, 5, 2.5, 3.4, 'slate', wall='stone', beams=False)
    with b.wall_frame(0, 2.5): b.door(-1.9, 1.2, 2.2, True); b.window(.6, 1.0, .7, 1.1, True, glow=True); b.window(2.0, 1.0, .7, 1.1, True, glow=True); b.sigil((-.3, -.12, 2.5), .6, 'gold')
    with b.at((2.2, 1.4, 0)): b.box((0, 0, 3), (1.7, 1.7, 5.6), 'stone2'); b.box((0, 0, 8.5), (1.95, 1.95, .3), 'cut'); b.smoke((0, 0, 9.0), 1.5, 'smoke')
    with b.at((-4.9, -.2, 0)):  # open forge hall
        for x in (-1.6, 1.4): [b.box((x, y, 0), (.24, .24, 2.7), 'timber') for y in (-2.1, 2.1)]
        b.tiles((-1.9, -2.5, 2.5), (1.7, -2.5, 2.5), (1.7, 0, 3.7), (-1.9, 0, 3.7), 'slate'); b.tiles((1.7, 2.5, 2.5), (-1.9, 2.5, 2.5), (-1.9, 0, 3.7), (1.7, 0, 3.7), 'slate'); b.box((0, 1.0, 0), (1.5, 1.2, .85), 'stone2'); b.box((0, 1.0, .85), (1.1, .85, .06), 'glow', ch=0); flame(b, 0, 1.0, .9, .5); b.box((-.2, -.9, 0), (.4, .4, .5), 'wood'); b.box((-.2, -.9, .5), (.2, .3, .14), 'iron'); b.box((-.2, -.9, .62), (.24, .68, .14), 'steel'); b.lathe((1.0, -1.1, 0), [(.32, 0), (.38, .55)], 'plank', 14); b.lathe((1.0, -1.1, .48), [(.35, 0), (.01, .01)], 'water', 14)
    b.wheel((-6.7, -2.6, .5), .5); [b.tube([(-3.0 + i * .13, -3.5, .07), (-3.0 + i * .13, -3.4, 1.1)], .02, 'steel', 5) for i in range(6)]; b.crate((3.9, -2.9, .05), .7, 12); [b.box((3.4 + i * .22, -1.9, .05), (.18, .8, .12), 'iron') for i in range(5)]
    crew(b, 'smith', (-4.2, -1.5, .06), -60, None); crew(b, 'smith', (-3.9, .7, .06), -90, HAUL)


@G('alchemist', "Alchemist's laboratory")
def _(A):
    b = A.part(); pad(b, 10, 9); r = b.r
    with b.at((-1.7, .4, 0)): b.tower(1.9, 5.6, top=False, roof=None); b.lathe((0, 0, 5.4), [(2.0, 0), (2.2, .3), (2.2, 1.9)], 'plaster', 18, smooth=False); [b.beam((math.cos(a) * 2.2, math.sin(a) * 2.2, 5.6), (math.cos(a) * 2.2, math.sin(a) * 2.2, 7.3), .13, 'timber') for a in [i * TAU / 9 for i in range(9)]]; b.cone(2.25, 3.4, 7.3, 'slate', 16)
    for a in (-40, 20, 80):
        with b.at((-1.7, .4, 0), a): b.window(0, 6.2, .5, .7, glow=True) if False else None; b.box((0, -2.2, 6.1), (.6, .15, .8), 'glow', ch=0); b.box((0, -2.24, 6.02), (.8, .18, .1), 'timber')
    with b.at((1.9, .6, 0)): b.frame_walls(3.6, 3.8, 2.7); b.gable(3.6, 3.8, 2.0, 2.7, 'tile')
    with b.at((1.9, -1.3, 0)): b.door(-.8, .95, 1.9, True); b.window(.8, 1.0, .7, .8, glow=True, shutters=True)
    b.chimney(3.0, 1.4, 3.2, 2.7, .55, True); b.lathe((-3.9, -2.2, 0), [(.5, 0), (.55, .5), (.45, .8)], 'stone2', 14); b.lathe((-3.9, -2.2, .7), [(.2, 0), (.48, .2), (.5, .55), (.2, .9), (.12, 1.05)], 'brass', 18); b.tube([(-3.9, -2.2, 1.7), (-3.75, -2.2, 2.05), (-3.3, -2.2, 1.95), (-2.9, -2.2, 1.1)], [.11, .09, .05, .035], 'brass', 9); b.lathe((-2.9, -2.2, .5), [(.05, 0), (.22, .15), (.2, .35), (.07, .5), (.07, .62)], 'glass', 14); b.box((-2.9, -2.2, 0), (.5, .5, .5), 'wood'); flame(b, -3.9, -2.62, .1, .4)
    b.box((3.4, -2.9, .05), (1.5, .6, .75), 'plank'); [b.lathe((2.9 + i * .24, -2.9, .8), [(.05, 0), (.09, .06), (.08, .14), (.03, .2), (.03, .27)], m, 10) for i, m in enumerate(('glass', 'red', 'green', 'gold', 'glass'))]; crew(b, 'scholar', (1.9, -3.0, .06), 40, None)


@G('observatory', 'Observatory')
def _(A):
    b = A.part(); pad(b, 11, 11, 'cobble'); b.lathe((0, 0, 0), [(3.6, 0), (3.6, .5), (3.3, .55), (3.2, 4.6)], 'stone', 24, smooth=False); b.lathe((0, 0, 4.5), [(3.45, 0), (3.5, .3), (3.3, .32), (3.3, .5)], 'cut', 24, smooth=False)
    for i in range(12):
        with b.at((0, 0, 0), i * 30): i and b.window(0, 1.6, .7, 1.7, True, glow=i % 3 == 0); b.box((.85, -3.28, .5), (.3, .3, 4.0), 'cut')
    with b.at((0, -3.35, 0)): b.door(0, 1.5, 2.6, True); [b.box((0, -.5 - i * .32, 0), (2.4 + i * .3, .4, .36 - i * .12), 'cut2') for i in range(3)]
    b.lathe((0, 0, 5.0), [(3.0, 0), (3.0, .5)], 'cut2', 24, smooth=False); R_ = 2.95
    b.surf(lambda u, v: (lambda a, e: Vector((math.cos(a) * math.cos(e) * R_, math.sin(a) * math.cos(e) * R_, 5.45 + math.sin(e) * R_ * .95)))(-math.pi / 2 + .20 + u * (TAU - .40), v * math.pi / 2), 44, 14, 'copper'); [b.tube([(lambda a, e: Vector((math.cos(a) * math.cos(e) * (R_ + .02), math.sin(a) * math.cos(e) * (R_ + .02), 5.45 + math.sin(e) * R_ * .95)))(-math.pi / 2 + .20 + k * (TAU - .40) / 12, j / 9 * math.pi / 2) for j in range(10)], .045, 'brass', 5) for k in range(13)]
    with b.at((0, -.6, 6.5), (0, 0, 0)): b.tube([(0, .9, -.6), (0, -.4, .25), (0, -2.0, 1.3), (0, -3.6, 2.35)], [.20, .24, .28, .33], 'brass', 16); [b.torus((0, y, z), k, .035, 'gold', (57, 0, 0), 18, 5) for y, z, k in ((-.4, .25, .25), (-2, 1.3, .29), (-3.55, 2.32, .34))]; [b.beam((q * .5, 0, -1.2), (q * .28, -.6, .4), .12, 'wood') for q in (-1, 1)]
    with b.at((3.9, -3.4, 0)): b.lathe((0, 0, 0), [(.4, 0), (.3, .2), (.16, .9), (.3, 1.0)], 'cut', 14); [b.torus((0, 0, 1.7), .62, .028, 'brass', q, 26, 5) for q in ((90, 0, 0), (90, 0, 60), (90, 0, 120), (23, 0, 0))]; b.ball((0, 0, 1.7), .16, 'gold', 12, 8); b.rod((0, 0, .95), (0, 0, 2.45), .02, 'brass')
    crew(b, 'scholar', (2.7, -4.0, .08), 60, POINT); clutter(b, [('bush', -3.9, -3)])


@G('fishing_docks', 'Fishing docks')
def _(A):
    b = A.part(); r = b.r; pad(b, 9, 7, 'sand')
    with b.at((-1, 1.2, .1)): b.box((0, 0, 0), (4.4, 3.4, .3), 'stone2'); b.box((0, 0, .3), (4.2, 3.2, 2.1), 'plank'); b.gable(4.2, 3.2, 1.7, 2.4, 'thatch', wall='plank', beams=False)
    with b.at((-1, -.4, .4)): b.door(-1, .9, 1.7); b.window(.8, .7, .6, .6, glow=True)
    P = lambda x, y, z=-.15: b.rod((x, y, -1.4), (x, y, z + r.uniform(.4, .75)), .13, 'bark', seg=9)
    for i in range(32): b.box((-1.6 + r.uniform(-.05, .05), -2.6 - i * .24, .12), (1.9, .22, .08), 'plank', rot=(0, 0, r.uniform(-1.2, 1.2)), jit=.25)
    for i in range(14): b.box((.0 + i * .24, -9.3 + r.uniform(-.04, .04), .12), (.22, 1.9, .08), 'plank', jit=.25)
    for y in (-3, -5, -7, -9.9): P(-2.6, y, .1); P(-.6, y, .1)
    [P(x, y, .1) for x in (1.6, 3.3) for y in (-10.2, -8.4)]
    for q in range(2):  # drying nets and racks
        x = 2.3 + q * 1.5; [b.rod((x, y, 0), (x, y, 1.9), .05, 'wood') for y in (-1.6, 1.4)]; b.rod((x, -1.7, 1.85), (x, 1.5, 1.85), .04, 'wood')
        if q: [b.tube([(x, -1.5 + i * .2, 1.82), (x + .02 * math.sin(i), -1.48 + i * .2, 1.0), (x + .1, -1.5 + i * .2 + .05, .4)], .007, 'rope', 4) for i in range(15)]; [b.tube([(x + .03 * j, -1.5 + i * .4, 1.7 - j * .18) for i in range(8)], .006, 'rope', 4) for j in range(7)]
        else: [b.tube([(x, -1.4 + i * .22, 1.80), (x, -1.4 + i * .22, 1.62), (x, -1.4 + i * .22, 1.42), (x, -1.4 + i * .22, 1.32)], [.008, .045, .03, .05], 'steel', 7, sx=.35) for i in range(13)]
    [b.lathe((x, y, .20), [(.24, 0), (.3, .32)], 'straw', 12) or [b.ball((x + r.uniform(-.17, .17), y + r.uniform(-.17, .17), .5), (.05, .13, .035), 'steel', 7, 5, rot=(0, 0, r.uniform(0, 180))) for _ in range(9)] for x, y in ((-1.1, -4), (-2.0, -6.1), (2.2, -9.2))]
    b.barrel((-3.8, -1.2, .05), .3, .75); b.barrel((-4.2, -.4, .05), .3, .75); [b.torus((-3.2, -2.1, .08 + i * .05), .24 - i * .01, .03, 'rope', seg=16) for i in range(4)]
    w = A.part('water'); w.ao = False; w.pool(lambda u, v: (-7 + u * 14, -3.2 - v * 8.8, -.5), 90, 60, lambda x, y: 1.1 * (-3.0 - y) * .32, .035); crew(b, 'fisherman', (-1.2, -7.9, .2), 90, None); crew(b, 'fisherman', (1.0, -9.0, .2), 0, SIT)


@G('hamlet_hall', 'Town Center, hamlet (Tier I)')
def _(A):
    b = A.part(); pad(b, 10, 9); [b.beam((-3.3, y, .15 + i * .3), (3.3, y, .15 + i * .3), .3, 'bark') for y in (-2.3, 2.3) for i in range(7)]; [b.beam((x, -2.6, .30 + i * .3), (x, 2.6, .30 + i * .3), .3, 'bark') for x in (-3.1, 3.1) for i in range(7)]; b.box((0, 0, 0), (6, 4.4, 2.3), 'wood', ch=0); b.gable(6.4, 4.8, 2.7, 2.35, 'thatch', wall='plank', beams=False)
    with b.at((0, -2.45, 0)): b.door(0, 1.2, 1.9); b.window(-1.9, .9, .6, .6, glow=True); b.window(1.9, .9, .6, .6, glow=True); [b.banner((q * 1.05, -.12, 2.2), .45, 1.1) for q in (-1, 1)]
    b.logs((4.2, .5, .05), 4, 2, .14, 90); clutter(b, [('barrel', 3.9, -1.7), ('sack', -3.9, -1.9), ('crate', -4.1, -1)]); [b.rod((math.cos(a) * .42 - 2.6, math.sin(a) * .42 - 3.6, .02), (-2.6, -3.6, .32), .05, 'bark') for a in [i * TAU / 6 for i in range(6)]]; flame(b, -2.6, -3.6, .15, .6); b.box((1.8, -3.7, 0), (.1, .1, 3.4), 'wood'); b.flag((1.8, -3.7, 3.4), 1.1, .6)


@G('village_hall', 'Town Center, village (Tier II)')
def _(A):
    b = A.part(); pad(b, 12, 10, 'dirt'); block(b, 7, 5, 2.4); b.frame_walls(7.3, 5.3, 2.3, 2.4, .1, base_mat='timber'); b.gable(7.3, 5.3, 2.7, 4.7, 'tile')
    with b.wall_frame(0, 2.5): b.door(0, 1.5, 2.1, True); [b.window(x, .8, .7, 1, True, glow=x < 0) for x in (-2.3, 2.3)]
    with b.wall_frame(0, 2.65, 2.4): [b.window(x, .7, .65, .85, shutters=True, box=True, glow=abs(x) < 1) for x in (-2.6, -.9, .9, 2.6)]; b.banner((-1.75, -.1, 2.1), .6, 1.4); b.banner((1.75, -.1, 2.1), .6, 1.4)
    with b.wall_frame(1, 3.65, 2.4): [b.window(x, .7) for x in (-1.2, 1.2)]
    with b.at((0, 0, 7.0)): b.box((0, 0, -.6), (1.3, 1.3, 1.5), 'plank'); [b.box((x * .55, y * .55, .9), (.14, .14, .9), 'timber') for x in (-1, 1) for y in (-1, 1)]; b.lathe((0, 0, 1.05), [(.30, 0), (.24, .12), (.18, .38), (.05, .45)], 'brass', 14); b.cone(1.0, 1.6, 1.8, 'tile', 4, .1)
    b.chimney(2.4, .9, 5.2, 2.2); clutter(b, [('bush', -4.4, -3), ('barrel', 4.4, -2.2), ('crate', 4.6, -1.3)]); crew(b, 'villager_m', (2.0, -3.7, .06), 30, None)


# ------------------------------------------------------------------ defenses and infrastructure
def channel(name, label, wet, corner=False, w=1.9):
    dd = (lambda x, y: math.hypot(x - 4, y - 4) - 4) if corner else (lambda x, y: x)
    H = lambda x, y: -1.25 * (1 - sm(w * .52, w * .95, abs(dd(x, y)))) + .30 * math.exp(-((abs(dd(x, y)) - w * 1.18) / .28) ** 2)
    def ex(b, h):
        for _ in range(26 if wet else 40):
            for _t in range(40):
                x, y = b.r.uniform(-3.9, 3.9), b.r.uniform(-3.9, 3.9)
                if abs(abs(dd(x, y)) - w * (.86 if wet else .5)) < .2: break
            z = h(x, y)
            if wet: b.box((x, y, z - .15), (b.r.uniform(.3, .55), b.r.uniform(.25, .4), .3), b.r.choice(['cut2', 'stone2']), rot=(b.r.uniform(-15, 15), b.r.uniform(-15, 15), b.r.uniform(0, 90)))
            else: s_ = 1 if dd(x, y) > 0 else -1; b.lathe((x, y, z - .1), [(.06, 0), (.055, .7), (.004, 1.0)], 'wood', 7, rot=(b.r.uniform(-14, 14), b.r.uniform(-14, 14), 0))
    tile(name, label, H, lambda x, y, z: (1 - sm(w * 1.15, w * 1.55, abs(dd(x, y))), 0, 0), 45, 70, ex, 64, 'walls', -.42 if wet else None)
channel('moat_straight', 'Moat', True); channel('moat_corner', 'Moat corner', True, True); channel('ditch_straight', 'Defensive ditch with stakes', False, w=1.5); channel('ditch_corner', 'Defensive ditch corner', False, True, 1.5)


@G('archer_platform', 'Archer platform', 'walls')
def _(A):
    b = A.part(); H = 2.7
    for x in (-1.3, 1.3):
        for y in (-1, 1): b.beam((x * 1.12, y * 1.12, 0), (x, y, H), .19, 'timber'); b.box((x, y, H), (.13, .13, 1.0), 'timber')
        b.beam((x * 1.1, -1.05, .3), (x, 1, H - .2), .11, 'wood')
    [b.beam((-1.42, y * 1.08, .3 if y < 0 else H - .3), (1.35, y, H - .3 if y < 0 else .3), .11, 'wood') for y in (-1, 1)]; [b.box((-1.42 + i * .26, 0, H), (.24, 2.5, .08), 'plank', jit=.25) for i in range(12)]; [b.box((-1.38 + i * .28, -1.2, H + .05), (.26, .08, .95 + b.r.uniform(-.06, .06)), 'plank') for i in range(11)]; [b.beam((x, -1.1, H + .75), (x, 1.1, H + .75), .09, 'wood') for x in (-1.4, 1.4)]
    for x in (-.3, .3): b.beam((x, 2.1, 0), (x, 1.15, H + .35), .08, 'wood')
    [b.beam((-.3, 2.05 - i * .10, .2 + i * .30), (.3, 2.05 - i * .10, .2 + i * .30), .055, 'plank') for i in range(9)]; crew(b, 'archer', (-.6, -.45, H + .08), 0, None); crew(b, 'archer', (.6, -.45, H + .08), 0, None); b.rod((1.3, 1, H + 1), (1.3, 1, H + 2.4), .03, 'wood'); b.flag((1.3, 1, H + 2.4), .8, .42)


@G('pontoon_bridge', 'Temporary pontoon bridge', 'walls')
def _(A):
    from machines import hull
    b = A.part()
    for y in (-3, -1, 1, 3):
        with b.at((0, y, -.05), 90): hull(b, 4.4, 1.25, .5, .3, sheer=.12, rudder=False)
    [b.beam((x, -4.4, .62), (x, 4.4, .62), .15, 'timber') for x in (-.9, 0, .9)]; [b.box((b.r.uniform(-.06, .06), -4.3 + i * .235, .70), (2.3, .215, .08), 'plank', rot=(0, 0, b.r.uniform(-1, 1)), jit=.28) for i in range(37)]; [b.rod((q * 1.1, y, .7), (q * 1.1, y, 1.6), .045, 'wood') for q in (-1, 1) for y in (-4, -2, 0, 2, 4)]; [b.tube([(q * 1.1, y, 1.5), (q * 1.1, y + 1, 1.32), (q * 1.1, y + 2, 1.5)], .02, 'rope', 5) for q in (-1, 1) for y in (-4, -2, 0, 2)]
@G('oil_cauldron', 'Boiling oil cauldron', 'props')
def _(A): b = A.part(); [b.beam((q * .75, y, 0), (q * .6, 0, 1.45), .10, 'iron') for q in (-1, 1) for y in (-.35, .35)]; b.rod((-.7, 0, 1.4), (.7, 0, 1.4), .045, 'iron'); b.lathe((0, 0, .55), [(.10, 0), (.42, .12), (.52, .42), (.47, .70), (.53, .74), (.53, .80), (.44, .76)], 'black', 22); b.lathe((0, 0, 1.24), [(.46, 0), (.01, .01)], 'darkleather', 20); [b.rod((math.cos(a) * .5, math.sin(a) * .5, .04), (0, 0, .24), .06, 'bark') for a in [i * TAU / 7 for i in range(7)]]; flame(b, 0, 0, .1, .7)


# ------------------------------------------------------------------ landforms
edge = lambda x, y: sm(0, 1.3, T / 2 - max(abs(x), abs(y)))
tile('ground_mud', 'Mud (slows cavalry)', lambda x, y: -.16 * sm(-.1, .5, n2(x, y, .42, 12)) * edge(x, y) - .03 * math.sin(x * 5 + n2(x, y, .8) * 3) * edge(x, y), lambda x, y, z: (min(1, .25 + edge(x, y)), 0, 0), 12, 60, lambda b, H: b.__setattr__('ft', [q * .55 for q in b.ft]), 70, water=-.105, foam=.0001)
tile('ground_fertile', 'Fertile soil (farm bonus)', lambda x, y: .03 * n2(x, y, 1.8, 2) * edge(x, y), lambda x, y, z: (.7 * edge(x, y), 0, 0), 120, 20, lambda b, H: ([b.leaves((x, y, .06), (.18, .18, .06), 'leaf2', 6, .10, mats=['leaf2', 'white', 'leaf']) for x, y in [(b.r.uniform(-3.6, 3.6), b.r.uniform(-3.6, 3.6)) for _ in range(40)]], b.__setattr__('ft', [q * .62 if m == 'terrain' else q for q, m in zip(b.ft, b.fm)])), 40)


def massif(name, label, S, fn, m, n=170, water=None, extra=None):
    @asset(name, 'terrain', label)
    def _(A):
        b = A.part('ground'); b.ao = False; b.land(lambda u, v: Vector(((u - .5) * S, (v - .5) * S, fn((u - .5) * S, (v - .5) * S))), n, n, lambda p, u, v: m(p.x, p.y, p.z)); r = b.r
        for _ in range(int(S * S * .55)):
            x, y = r.uniform(-S / 2, S / 2), r.uniform(-S / 2, S / 2); z = fn(x, y)
            if (water is None or z > water + .1) and abs(fn(x + .15, y) - z) + abs(fn(x, y + .15) - z) < .10 and max(m(x, y, z)) < .4: b.tuft(x, y, z - .01, r.uniform(.14, .38), 12, .17)
        if extra: extra(b, fn)
        if water is not None: w = A.part('water'); w.ao = False; w.pool(lambda u, v: ((u - .5) * S, (v - .5) * S, water), 170, 170, lambda x, y: water - fn(x, y), .045)
E = lambda x, y, S, k=2.0: sm(0, k, S / 2 - max(abs(x), abs(y)))
def lake(x, y): a = math.atan2(y, x); return -1.7 * (1 - sm(.55, 1.12, math.hypot(x, y) / (8.2 + 1.5 * math.sin(a * 3 + 1) + .9 * math.sin(a * 5)))) + .10 * n2(x, y, .3, 5) * E(x, y, 24)
def lakeside(b, h):
    k = 0
    for _ in range(2600):
        x, y = b.r.uniform(-11.5, 11.5), b.r.uniform(-11.5, 11.5); z = h(x, y)
        if -.62 < z < -.36: k += 1; b.grass((x, y, z), 20, b.r.uniform(.5, .9), .17, 'leaf2') if n2(x, y, .4, 2) > -.05 else (b.r.random() < .35 and b.blob((x, y, z + .06), b.r.uniform(.12, .42), 'rock', .45, 2))
        elif -1.0 < z < -.75 and b.r.random() < .5: a = b.r.uniform(0, 6); b.add([(x, y, -.415)] + [(x + math.cos(a + i * .62) * .15, y + math.sin(a + i * .62) * .15, -.41) for i in range(10)], [[0, i, i + 1] for i in range(1, 10)], 'leaf2')
        if k > 170: break
massif('lake', 'Lake (24 m)', 24, lake, lambda x, y, z: (.8 * (1 - sm(-.35, .02, z)), .6 * (1 - sm(-.7, -.25, z)), 0), 170, -.42, lakeside)
def mount(x, y, H=10.5, S=26):
    d = math.hypot(x, y) / (S * .47) + .13 * n2(x, y, .16, 7); rg = 1 - abs(n2(x, y, .13, 3)) * 1.5; m = H * max(0, 1 - d) ** 1.25 * (.62 + .55 * rg) + 1.1 * n2(x, y, .45, 5) * sm(0, .4, 1 - d); t = m / 1.1; g = math.floor(t); m = 1.1 * lerp(t, g + sm(.2, .85, t - g), .5); return max(0, m) * E(x, y, S, 2.5) + .10 * n2(x, y, 1.8, 3) * min(1, max(0, m))
def snow(b, h):
    for _ in range(46):
        x, y = b.r.uniform(-11, 11), b.r.uniform(-11, 11); z = h(x, y); d = math.hypot(x, y)
        if d > 7: r = b.r.uniform(.2, .8); b.blob((x, y, z + r * .15), (r, r * .8, r * .75), 'rock', .45, 1.6)
massif('mountain', 'Mountain (26 m)', 26, mount, lambda x, y, z: (.45 * sm(.3, 2, z), 0, 0), 210, None, snow)


@G('mountain_tunnel', 'Tunnel through the mountain', 'terrain')
def _(A):
    b = A.part(); b.ao = False; h = hillside(b, 6.2, 6.4, -.4, 29.0, 15, 13, 150, 1.6); b.box((0, .9, 0), (3.2, 2.4, 3.1), 'eye', ch=0)
    with b.at((0, -.5, 0)):
        for i in range(13): a = math.pi * (i + .5) / 13; b.box((math.cos(a) * 1.72, 0, 1.55 + math.sin(a) * 1.72), (.46, .9, .40), 'cut' if i != 6 else 'cut2', rot=(0, -math.degrees(a), 0), center=True, ch=.03)
        for q in (-1, 1): [b.box((q * 1.72, 0, i * .39), (.5 + .1 * (i % 2), .9, .38), 'cut', ch=.03) for i in range(4)]
    lantern(b, -1.15, -1.05, 1.7); lantern(b, 1.15, -1.05, 1.7); [b.blob((b.r.uniform(-6, 6), b.r.uniform(-3.4, -1), .1), b.r.uniform(.15, .5), 'rock', .45, 2) for _ in range(18)]; [b.tuft(x, y, h(x, y), .3, 14) for x, y in [(b.r.uniform(-6, 6), b.r.uniform(2, 6.5)) for _ in range(70)]]


@G('fallen_tree', 'Fallen tree (blocks route)', 'nature')
def _(A): b = A.part(); b.tube([(-2.6, 0, .42), (-1.2, .06, .40), (.6, 0, .46), (2.0, .1, .62)], [.36, .27, .22, .14], 'bark', 12); [b.tube([(-2.6, 0, .42), (-2.9, math.cos(a) * .5, .42 + math.sin(a) * .5), (-3.0, math.cos(a) * .9, .42 + math.sin(a) * .8)], [.14, .08, .015], 'bark', 6) for a in [i * TAU / 8 for i in range(8)]]; [b.tube([(x, 0, .5), (x + .5, y * .5, .6 + z * .5), (x + .8, y, .5 + z)], [.10, .07, .03], 'bark', 6) or b.leaves((x + .9, y, max(.45, .5 + z)), (.85, .75, .55), 'leaf', 130, .19, mats=['leaf', 'leaf2']) for x, y, z in ((.8, .9, .5), (1.2, -.9, .3), (1.8, .4, .8), (2.1, -.3, .2), (.5, -.5, .8))]
