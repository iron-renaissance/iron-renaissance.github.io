"""Forest and village models seen in the painted references (economy.png, construction.png): foresters, treehouses, market square and plants."""
from kit import *
from people import strands
from buildings import pad, clutter, flame, stall, fountain
from roster import ribbon
from units import U, crew, ox, sheep, legs4, HAUL, POINT, SIT, REG as _R
R = lambda n, l, c, **k: asset(n, c, l, **k)
N3 = lambda p, f=1.0, s=0.0: noise.noise(Vector((p[0] * f + s, p[1] * f - s, p[2] * f + s * .7)))
DRAW = {'uarm.L': (-62, 0, -4), 'farm.L': (30, 0, 0), 'uarm.R': (-60, 0, -40), 'farm.R': (-84, 0, 36), 'spine': (0, -20, 0)}
KNEEL = {**SIT, 'thigh.R': (-20, 0, 0), 'shin.R': (96, 0, 0), '@root': (0, -.40, 0)}


# ------------------------------------------------------------------ people
def quiver(b):
    with b.bone('spine'):
        b.lathe((-.11, .185, 1.02), [(.045, 0), (.062, .40), (.068, .44)], 'leather', 12); b.torus((-.11, .185, 1.40), .064, .006, 'darkleather', seg=14, sec=4)
        for i in range(9): x, y = -.11 + math.cos(i * 2.4) * .035, .185 + math.sin(i * 2.4) * .035; b.rod((x, y, 1.3), (x * 1.04, y * 1.03, 1.56), .005, 'plank', seg=4); b.box((x * 1.04, y * 1.03, 1.55), (.030, .004, .085), 'white', ch=0); b.box((x * 1.04, y * 1.03, 1.55), (.004, .030, .085), 'white', ch=0)
U('forester', 'Forester', 'bow', body='gambeson', coat='green', fore='leather', leg='brown', helm=('hood', 'green'), weapon='longbow', cape='green', capelen=.55, ctrim=None, extra=quiver)
U('forester_captain', 'Forester captain', 'bow', body='gambeson', coat='green', vest='leather', fore='leather', leg='brown', helm=('hood', 'green'), weapon='longbow', cape='red', capelen=.95, ctrim=None, beard='hair', scale=1.05, extra=quiver)
def bighead(b):
    """Child proportions: enlarge the finished head about the neck."""
    c = b.M @ Vector((0, 0, 1.50))
    for i, w in enumerate(b.w):
        q = w.get('head', 0) if isinstance(w, dict) else float(w == 'head')
        if q: b.v[i] = c + (b.v[i] - c) * (1 + .30 * q)
U('child', 'Village child', 'none', coat='ochre', vest='brown', leg='grey', helm=('cap', 'brown', 'brown'), hair='hair2', scale=.62, extra=bighead)


# ------------------------------------------------------------------ the ancient oak
def oak(b, x=0, y=0, k=1.0, h=6.4, crown=None, leaf=1.0, seed=3.0, boughs=9, clear=None):
    """Gnarled trunk with buttress roots, twisting boughs and layered foliage. crown: centre offset. clear(p) drops foliage."""
    r = b.r; cx, cy = crown or (0, 0); axis = lambda t: Vector((x + k * (.35 * math.sin(t * 3 + seed) + cx * .35 * t * t), y + k * (.28 * math.sin(t * 2.3 + seed * 2) + cy * .35 * t * t), k * h * t))
    def bark(u, t):
        a = u * TAU; rad = 1.02 - .42 * t + 1.0 * math.exp(-t * 11) * (.55 + .45 * math.sin(a * 7 + seed)) + .16 * math.exp(-((t - 1) / .16) ** 2); q = .11 * math.sin(a * 9 + 5 * t + 3 * N3((math.cos(a), math.sin(a), t * 3), 1.2, seed)) + .26 * N3((math.cos(a) * 1.3, math.sin(a) * 1.3, t * 3.5), 1.3, seed)
        for ka, kt in ((.8, .34), (3.9, .58), (2.4, .20)): q += .20 * math.exp(-((math.sin((a - ka) / 2) / .16) ** 2) - ((t - kt) / .05) ** 2)
        c = axis(t); rad = max(.3, rad + q) * k; return Vector((c.x + math.cos(a) * rad, c.y + math.sin(a) * rad, c.z - (.12 * k if t == 0 else 0)))
    mossy = lambda i, j: 'grass' if N3((math.cos(i / 48 * TAU) * 1.7, math.sin(i / 48 * TAU) * 1.7, j * .13), 1.4, seed + 5) > .10 + .55 * (j / 40) else 'bark'
    b.surf(bark, 48, 40, 'bark', mats=mossy, jit=.22)
    for i in range(9):  # roots
        a = i * TAU / 9 + r.uniform(-.2, .2); L = r.uniform(2.1, 3.6) * k; w = r.uniform(-.5, .5); P = [Vector((x + math.cos(a + w * t) * (.7 * k + L * t), y + math.sin(a + w * t) * (.7 * k + L * t), k * (.62 * (1 - t) ** 2 + .07 * math.sin(t * 9) * (1 - t)) - .05 * t)) for t in (0, .25, .5, .75, 1)]; b.tube(P, [.36 * k, .27 * k, .18 * k, .11 * k, .03 * k], 'grass' if i % 4 == 1 else 'bark', 9, jit=.2)
    tips = []; top = axis(.96)
    for i in range(boughs):
        a = i * 2.4 + seed; up = .35 + .65 * ((i * .37) % 1); L = (4.9 - 2.0 * up) * k; d = Vector((math.cos(a) + cx * .28, math.sin(a) + cy * .28, 0)); s_ = Vector((-d.y, d.x, 0)); z = k * (.45 + 3.7 * up); st = axis(.80 + .18 * up)
        P = [st, st + d * L * .28 + s_ * r.uniform(-.3, .3) * k + Vector((0, 0, z * .22)), st + d * L * .58 + s_ * r.uniform(-.5, .5) * k + Vector((0, 0, z * .55)), st + d * L * .84 + s_ * r.uniform(-.5, .5) * k + Vector((0, 0, z * .82)), st + d * L * 1.06 + Vector((0, 0, z))]
        if clear and clear(P[-1]): continue
        b.tube(P, [.52 * k, .40 * k, .29 * k, .18 * k, .06 * k], 'bark', 10, jit=.2); tips += [(P[-1], 1.0), (P[3] + s_ * k * r.uniform(-1.2, 1.2) + Vector((0, 0, .4 * k)), .78)]
        for q in (-1, 1): e = P[2] + s_ * q * k * r.uniform(.9, 1.5) + d * .5 * k + Vector((0, 0, k * r.uniform(.4, 1.0))); b.tube([P[1].lerp(P[2], .6), P[2].lerp(e, .5) + Vector((0, 0, .15 * k)), e], [.17 * k, .11 * k, .04 * k], 'bark', 7); tips.append((e, .72))
    c = top + Vector((cx * k * .8, cy * k * .8, 3.1 * k)); tips += [(c, 1.25), (c + Vector((.9 * k, .7 * k, .9 * k)), .9), (c + Vector((-1.1 * k, .3 * k, .8 * k)), .95)]
    for p, q in tips:
        if clear and clear(p): continue
        R_ = 1.42 * q * k * r.uniform(.88, 1.12); b.leaves(p, (R_, R_, R_ * .60), 'leaf', int(118 * q * leaf), .30 * k ** .5, mats=['leaf', 'leaf', 'leaf2'])
    return axis


def undergrowth(b, n, r0, r1):
    for i in range(n):
        a, q = b.r.uniform(0, TAU), b.r.uniform(r0, r1); x, y = math.cos(a) * q, math.sin(a) * q; k = i % 5
        if k == 0: fern_(b, x, y, 0, b.r.uniform(.45, .8), 9)
        elif k == 1: b.blob((x, y, .08), b.r.uniform(.12, .34), 'rock', .45, 2)
        else: b.tuft(x, y, 0, b.r.uniform(.2, .45), 16, .2)


@R('ancient_oak', 'Ancient oak', 'nature')
def _(A): b = A.part(); b.ao = False; oak(b, k=1.2, h=6.2, boughs=11, leaf=1.15); undergrowth(b, 28, 2.6, 5.0)


# ------------------------------------------------------------------ treehouses
def leaf_banner(b, p, w=.75, h=1.7):
    with b.at(p):
        b.rod((-w * .62, 0, 0), (w * .62, 0, 0), .035, 'wood', seg=7); b.surf(lambda u, v: ((u - .5) * w, -.03 - .03 * math.sin(v * 6 + u * 2), -v * h - (.20 * h * (1 - abs(u - .5) * 2) if v > .99 else 0)), 8, 10, 'green')
        b.rod((0, -.075, -h * .82), (0, -.075, -h * .20), .014, 'linen', seg=5)
        for i in range(5):
            z = -h * (.72 - .12 * i); s = w * (.30 - .028 * i)
            for q in (-1, 1): b.prism([(0, 0), (q * s * .55, s * .10), (q * s, s * .72), (q * s * .40, s * .62)][::q], .012, 'linen', (0, -.075, z))


def lookout(b, x, y, z, w=2.5, ladder=True, men=(), banner=True, gap=None, roofed=True):
    """Railed platform with a green pyramid roof. gap: side left open ('E' or 'W') for a bridge."""
    H = w / 2; r = b.r
    with b.at((x, y, z)):
        for q in (-1, 1): b.beam((-H * 1.05, q * H * .7, -.20), (H * 1.05, q * H * .7, -.20), .17, 'timber'); b.beam((q * H * .7, -H, -.36), (q * H * .7, H, -.36), .17, 'timber')
        n = round(w / .25); [b.box((-H + (i + .5) * w / n, r.uniform(-.04, .04), -.11), (w / n - .02, w + .1, .09), 'plank', jit=.26) for i in range(n)]
        for sx in (-1, 1):
            for sy in (-1, 1): b.tube([(sx * H * .93, sy * H * .93, -.1), (sx * H * .95, sy * H * .92, .95), (sx * H * .91, sy * H * .92, 2.45)], [.085, .078, .07], 'bark', 8)
        sides = [((-H, -H), (H, -H), 'S'), ((H, -H), (H, H), 'E'), ((H, H), (-H, H), 'N'), ((-H, H), (-H, -H), 'W')]
        for a, c, nm in sides:
            if nm == gap: continue
            a, c = Vector((*a, 0)) * .94, Vector((*c, 0)) * .94
            for hz in (.42, .86): b.tube([a + Vector((0, 0, hz)), a.lerp(c, .5) + Vector((0, 0, hz + r.uniform(-.04, .03))), c + Vector((0, 0, hz))], .042, 'wood', 7)
            for t in (.2, .4, .6, .8): b.rod(a.lerp(c, t), a.lerp(c, t + r.uniform(-.03, .03)) + Vector((0, 0, .88)), .028, 'bark', seg=6)
        if roofed:
            b.hip(w * .90, w * .90, w * .46, 2.42, 'green', .16, .04); b.lathe((0, 0, 2.42 + w * .46), [(.09, 0), (.05, .18), (.01, .42)], 'wood', 8)
        if banner: leaf_banner(b, (0, -H - .10, -.12))
        for nm, px, py, rot, pose in men: crew(b, nm, (px, py, -.02), rot, pose)
    if ladder:
        a, c = Vector((x + H * .55, y - H - .95, 0)), Vector((x + H * .55, y - H - .02, z + .1)); [b.beam(a + Vector((q * .24, 0, 0)), c + Vector((q * .24, 0, .55)), .07, 'wood') for q in (-1, 1)]; m = int(z / .34); [b.beam(a.lerp(c, (i + .6) / m) + Vector((-.27, 0, 0)), a.lerp(c, (i + .6) / m) + Vector((.27, 0, 0)), .05, 'plank') for i in range(m)]


@R('treehouse', 'Forester treehouse lookout', 'defenses')
def _(A):
    b = A.part(); b.ao = False; pad(b, 8.5, 8, 'dirt', .05); px, py, pz = 1.55, -1.75, 4.7
    near = lambda p: (p.x - p.y) / math.sqrt(2) > 1.7 and p.z < 11.5
    oak(b, -.5, .6, 1.0, 6.6, (-1.0, 1.0), 1.0, 3.0, 11, near)
    for q in ((px - .9, py + .9), (px + .9, py + .9), (px - .9, py - .9)): b.tube([(-.2 + (q[0] - px) * .3, .1, pz - 2.4), (q[0] * .7, q[1] * .75, pz - 1.0), (q[0], q[1], pz - .3)], [.17, .14, .12], 'bark', 8)
    lookout(b, px, py, pz, 2.6, True, (('forester', .15, -.80, 10, DRAW), ('forester', .85, -.05, 75, None)))
    undergrowth(b, 20, 3.0, 4.6); b.barrel((3.3, -2.3, .05), .27, .7); b.logs((-3.1, -2.6, .05), 3, 1.7, .14, 25)


@R('treehouse_bridge', 'Treehouses with rope bridge', 'defenses')
def _(A):
    b = A.part(); b.ao = False; pad(b, 14, 7.5, 'dirt', .05); z = 4.3; X = 4.2; near = lambda p: (p.x - (X if p.x > 0 else -X) - p.y) / math.sqrt(2) > 1.1 and p.z < 9.5
    for s in (-1, 1):
        oak(b, s * X - .4, .9, .74, 7.6, (-.9, 1.3), .95, 3.0 + s, 8, near)
        for q in (-1, 1): b.tube([(s * X + q * .25, .5, z - 1.9), (s * X + q * .7, -.5, z - .9), (s * X + q * .85, -1.5, z - .3)], [.14, .12, .10], 'bark', 8)
        lookout(b, s * X, -1.1, z, 2.3, s > 0, (('forester', .15, -.68, 10, DRAW if s < 0 else None),), True, 'E' if s < 0 else 'W')
    x0, x1 = -X + 1.15, X - 1.15; sag = lambda t: -.85 * 4 * t * (1 - t); at = lambda t, q, h: Vector((lerp(x0, x1, t), -1.1 + q * .48, z - .03 + sag(t) + h))
    n = 26
    for i in range(n): t = (i + .5) / n; p, q = at(t, -1, 0), at(t, 1, 0); b.beam(p + Vector((b.r.uniform(-.02, .02), -.06, 0)), q + Vector((b.r.uniform(-.02, .02), .06, 0)), .20, 'plank', h=.05, jit=.3)
    for q in (-1, 1):
        for h, rr in ((-.04, .030), (.92, .032), (.48, .018)): b.tube([at(i / 20, q, h - .12 * (h > .5) * math.sin(math.pi * i / 20)) for i in range(21)], rr, 'rope', 6)
        for i in range(1, 14): t = i / 14; b.tube([at(t, q, -.03), at(t, q, .90 - .12 * math.sin(math.pi * t))], .013, 'rope', 5)
    undergrowth(b, 26, 3.0, 5.2)


# ------------------------------------------------------------------ forester camp
def map_table(b, x, y, rot=0):
    with b.at((x, y, 0), rot):
        [b.beam((sx * .62, sy * .34, 0), (sx * .52, sy * .28, .74), .08, 'wood') for sx in (-1, 1) for sy in (-1, 1)]; [b.box((0, -.30 + i * .15, .74), (1.5, .14, .05), 'plank', jit=.25) for i in range(5)]
        b.surf(lambda u, v: ((u - .5) * 1.05, (v - .5) * .60, .800 + .025 * (2 * abs(u - .5)) ** 5), 14, 4, 'linen'); b.tube([(-.3, -.2, .806), (-.05, -.05, .808), (.10, .10, .808), (.36, .18, .81)], .010, 'team', 4); [b.ball((px, py, .81), (.05, .04, .008), 'green', 7, 4) for px, py in ((-.32, .12), (-.2, .17), (.2, -.14), (.3, -.08))]; b.rod((.52, -.2, .82), (.52, .22, .82), .035, 'linen', seg=8); b.lathe((-.58, .12, .79), [(.04, 0), (.035, .12), (.04, .13)], 'brass', 10)


@R('forester_camp', 'Forester camp', 'buildings')
def _(A):
    b = A.part(); b.ao = False; pad(b, 10, 8.5, 'dirt', .05); r = b.r
    xs = (-3.4, -.6, 2.2); top = lambda x: 3.15 + .12 * math.sin(x * 2)
    for x in xs: b.tube([(x, 1.0, 0), (x + .04, 1.0, 1.7), (x, 1.0, top(x) + .28)], [.085, .075, .06], 'bark', 8); b.tube([(x, -1.7, 0), (x - .03, -1.72, 2.25)], [.07, .06], 'bark', 8); b.rod((x, -1.7, 2.12), (x - .1, -3.1, .05), .014, 'rope', seg=5); b.rod((x, 3.05, .55), (x, 3.7, .03), .014, 'rope', seg=5); b.tube([(x, 3.0, 0), (x, 3.0, .72)], .06, 'bark', 7)
    b.tube([(-3.7, 1.0, top(-3.4) + .02), (-.6, 1.0, top(-.6)), (2.5, 1.0, top(2.2) + .02)], .06, 'bark', 8)
    def canvas(u, v):  # ridge at v=.55, scalloped between the poles
        x = lerp(-3.8, 2.6, u); s = abs(math.sin(math.pi * (x + 3.4) / 2.8)); f = .020 * math.sin(u * 60 + v * 5)
        y, z = (lerp(-1.95, 1.0, v / .55), lerp(2.13, 3.24, v / .55)) if v < .55 else (lerp(1.0, 3.15, (v - .55) / .45), lerp(3.24, .62, (v - .55) / .45)); e = (1 - v / .55) if v < .55 else (v - .55) / .45
        return Vector((x, y, z - s * (.13 + .20 * e) - .16 * math.sin(math.pi * min(1, v / .55)) * (v < .55) + f))
    b.surf(canvas, 56, 26, 'green'); b.surf(lambda u, v: canvas(u, v) - Vector((0, 0, .02)), 56, 26, 'green')
    for i in range(6): u = i / 5 * .98 + .01; b.tube([canvas(u, j / 12) + Vector((0, 0, .012)) for j in range(13)], .012, 'rope', 4)
    for v in (.004, .996): b.tube([canvas(i / 56, v) for i in range(57)], .022, 'canvas', 5)  # bolt-rope hem
    for u0, v0, m in ((.16, .20, 'brown'), (.63, .33, 'canvas'), (.80, .10, 'brown')): b.surf(lambda u, v: canvas(u0 + u * .07, v0 + v * .09) + Vector((0, -.006, .014)), 6, 5, m)
    leaf_banner(b, (-3.55, -1.86, 2.25), .6, 1.3)
    b.box((3.9, .2, 0), (.11, .11, 3.6), 'wood'); leaf_banner(b, (3.9, .08, 3.5), .7, 1.6)
    # fire with a kettle on a tripod
    fx, fy = .9, -2.7; [b.blob((fx + math.cos(a) * .52, fy + math.sin(a) * .52, .07), .13, 'rock', .4, 2) for a in [i * TAU / 10 for i in range(10)]]; [b.rod((fx + math.cos(a) * .40, fy + math.sin(a) * .40, .04), (fx, fy, .28), .05, 'bark', seg=7) for a in [i * TAU / 6 for i in range(6)]]; flame(b, fx, fy, .10, .55); [b.rod((fx + math.cos(a) * .72, fy + math.sin(a) * .72, 0), (fx, fy, 1.55), .03, 'bark', seg=6) for a in (.4, 2.5, 4.6)]; b.rod((fx, fy, 1.5), (fx, fy, 1.05), .010, 'iron', seg=5); b.lathe((fx, fy, .72), [(.06, 0), (.18, .08), (.19, .22), (.15, .32), (.17, .34)], 'black', 16)
    map_table(b, -1.5, -1.0, 6); [b.rod((x - .55, y, .22), (x + .55, y + dy, .22), .17, 'bark', .16, 10) for x, y, dy in ((2.2, -3.5, .3), (-.5, -3.5, -.2))]
    for x, y in ((-3.2, .2), (-2.9, 1.0), (-3.4, -3.0), (1.9, .3)): b.barrel((x, y, .05), .27, .7)
    b.crate((2.9, -.9, .05), .62, 14); b.crate((3.5, -1.5, .05), .55, 40); b.crate((2.95, -.9, .68), .5, 30); b.sack((-2.3, 1.6, .05), .28); b.sack((-1.8, 1.8, .05), .26, 50); [b.box((x, 1.5, .05), (.75, 1.8, .10), 'brown', ch=.04) for x in (.1, 1.1)]; [b.ball((x, 2.2, .20), (.30, .16, .09), 'linen', 12, 7) for x in (.1, 1.1)]
    for i in range(3): y = -.5 + i * .18; b.tube([(3.55, y, .06), (3.72, y + .02, .9), (3.55, y, 1.75)], [.012, .022, .012], 'plank', 6); b.rod((3.55, y, .06), (3.55, y, 1.75), .004, 'linen', seg=3)
    crew(b, 'forester_captain', (-1.5, -2.0, .06), 180, {'spine': (18, 0, 0), 'uarm.R': (-40, 0, 0)}); crew(b, 'forester', (-.35, -.7, .06), -80, {'spine': (14, 0, 0)}); crew(b, 'forester', (2.2, -3.45, .02), -70, SIT, 'none'); crew(b, 'hunter', (-.5, -3.5, .02), 80, SIT, 'none')


# ------------------------------------------------------------------ village pieces
@R('log_breastwork', 'Log breastwork', 'walls')
def _(A):
    b = A.part(); b.ao = False; r = b.r
    for i, (y, z) in enumerate(((-.36, .20), (0, .20), (.36, .20), (-.18, .52), (.18, .52), (0, .83))):
        q, j = r.uniform(.175, .215), r.uniform(-.18, .18); a, c = (-2.0 + j, y + r.uniform(-.03, .03), z), (2.0 + j, y + r.uniform(-.03, .03), z); b.tube([a, ((a[0] + c[0]) / 2, y, z + .02), c], [q, q * .97, q * .92], 'bark', 14, cap=False)
        for e, s, qq in ((a, -1, q), (c, 1, q * .92)): b.lathe(e, [(qq, 0), (qq * .97, .012), (qq * .55, .016), (.001, .012)], 'cutwood', 14, rot=(0, s * 90, 0)); b.torus((e[0] + s * .014, e[1], e[2]), qq * .5, .007, 'bark', (0, 90, 0), 14, 4)
    for x in (-1.45, 0, 1.45):
        for s in (-1, 1): b.tube([(x + r.uniform(-.06, .06), s * .66, -.1), (x, s * .56, .7), (x, s * .50, 1.35)], [.10, .095, .085], 'bark', 10, cap=False); b.lathe((x, s * .50, 1.35), [(.085, 0), (.02, .20), (.002, .23)], 'cutwood', 10)
        b.tube([(x + .04, -.60, 1.10), (x + .04, 0, 1.13), (x + .04, .60, 1.10)], .024, 'rope', 6)
    for _ in range(16): b.tuft(r.uniform(-2.1, 2.1), r.choice((-1, 1)) * r.uniform(.6, .95), 0, r.uniform(.15, .35), 14, .14)
    [b.ball((r.uniform(-1.8, 1.8), r.uniform(-.2, .2), r.uniform(.9, 1.0)), (.22, .10, .05), 'grass', 9, 5) for _ in range(5)]


def paddock(b, w, d, gate=True):
    x, y = w / 2, d / 2
    if gate: b.fence((-x, -y, 0), (-.7, -y, 0)); b.fence((.7, -y, 0), (x, -y, 0)); [b.beam((-.62, -y - .02, z), (.62, -y - .02, z), .07, 'wood') for z in (.3, .55, .8)]; b.beam((-.6, -y - .04, .28), (.6, -y - .04, .82), .06, 'wood')
    else: b.fence((-x, -y, 0), (x, -y, 0))
    b.fence((x, -y, 0), (x, y, 0)); b.fence((x, y, 0), (-x, y, 0)); b.fence((-x, y, 0), (-x, -y, 0))


@R('sheep_pen', 'Sheep pen', 'buildings')
def _(A):
    b = A.part(); pad(b, 8, 6.6, 'dirt', .04); r = b.r; paddock(b, 7, 5.6)
    for x, y, rot, k in ((-1.7, -.6, 40, .62), (.3, .5, -70, .66), (1.7, -1.2, 120, .60), (-.4, -1.6, 200, .45), (-2.3, 1.3, -20, .64)):
        with b.at((x, y, .04), rot, k): sheep(b)
    with b.at((2.2, 1.6, 0)):  # thatched shelter with hay
        [b.box((x, y, 0), (.13, .13, 1.5), 'timber') for x in (-1, 1) for y in (-.7, .7)]; b.gable(2.2, 1.6, .7, 1.5, 'thatch', .28, gables=False); b.box((0, .72, .1), (2.0, .06, 1.3), 'plank'); b.ball((0, .1, .2), (.8, .5, .5), 'straw', 14, 8, z0=-.3)
    b.box((-1.9, 2.2, .05), (1.5, .45, .10), 'plank'); [b.box((-1.9, 2.2 + q * .22, .1), (1.5, .06, .32), 'plank') for q in (-1, 1)]; [b.box((-1.9 + q * .74, 2.2, .1), (.06, .45, .32), 'plank') for q in (-1, 1)]; b.box((-1.9, 2.2, .30), (1.40, .38, .02), 'water', ch=0)
    [b.tuft(r.uniform(-3.2, 3.2), r.uniform(-2.5, 2.5), .04, r.uniform(.15, .3), 12, .14) for _ in range(26)]; crew(b, 'child', (0, -3.5, .02), 180, {'uarm.R': (-70, 0, 0)})


@R('ox_team', 'Ox team hauling timber', 'siege')
def _(A):
    b = A.part(); b.ao = False
    for q in (-1, 1):
        with b.at((q * .56, -1.6, 0), None, .86): ox('ox')(b)
    b.beam((-1.05, -2.24, 1.43), (1.05, -2.24, 1.43), .14, 'wood')
    for q in (-1, 1): b.tube([(q * .56 - .24, -2.36, 1.40), (q * .56 - .20, -2.38, .98), (q * .56, -2.40, .88), (q * .56 + .20, -2.38, .98), (q * .56 + .24, -2.36, 1.40)], .025, 'wood', 6)
    b.tube([(0, -2.24, 1.36), (0, -1.0, .95), (0, .35, .42)], .022, 'rope', 6); b.torus((0, .55, .34), .36, .028, 'rope', (90, 0, 0), 20, 5)
    b.tube([(0, .3, .33), (.03, 1.8, .31), (0, 3.6, .29)], [.31, .29, .26], 'bark', 16, cap=False); b.lathe((0, .3, .33), [(.31, 0), (.30, .02), (.15, .03), (.001, .025)], 'cutwood', 16, rot=(90, 0, 0)); b.lathe((0, 3.6, .29), [(.26, 0), (.25, .02), (.001, .025)], 'cutwood', 16, rot=(-90, 0, 0)); [b.tube([(0, y, .45), (s * .25, y + .1, .62), (s * .34, y + .15, .72)], [.09, .07, .055], 'bark', 7) for y, s in ((1.3, 1), (2.4, -1))]
    crew(b, 'caravan_driver', (1.55, -1.1, 0), 8, {'uarm.L': (-40, 0, 14)}, 'polearm')


@R('orchard_plot', 'Fenced orchard', 'buildings')
def _(A):
    b = A.part(); b.ao = False; pad(b, 10, 8.4, 'dirt', .04); r = b.r; paddock(b, 9.2, 7.6)
    for i in range(3):
        for j in range(2):
            x, y = -3 + i * 3 + r.uniform(-.2, .2), -1.7 + j * 3.4 + r.uniform(-.2, .2); pk = (i + j) % 3 != 2; m = ['pink', 'pink', 'blossom'] if pk else ['blossom', 'blossom', 'leaf2']; h = 1.45
            b.tube([(x, y, 0), (x + .06, y, .6), (x - .05, y + .04, h)], [.20, .13, .10], 'bark', 9)
            for q in range(6): a = q * TAU / 6 + i; k = .78 if q else 0; c = (x + math.cos(a) * k, y + math.sin(a) * k, h + .62 + .35 * (q % 2) + (.5 if not q else 0)); b.tube([(x - .04, y, h * .85), (x + math.cos(a) * k * .5, y + math.sin(a) * k * .5, h + .15), c], [.08, .05, .02], 'bark', 6); b.leaves(c, (.72, .72, .55), 'pink' if pk else 'blossom', 62, .15, mats=m)
            for _ in range(26): a, q = r.uniform(0, TAU), r.uniform(.2, 1.4); b.ball((x + math.cos(a) * q, y + math.sin(a) * q, .06), (.035, .025, .006), m[0], 5, 3)
    [b.tuft(r.uniform(-4.3, 4.3), r.uniform(-3.5, 3.5), .03, r.uniform(.15, .34), 13, .15) for _ in range(60)]; b.beam((1.2, -.2, 0), (.6, .95, 2.0), .05, 'wood'); b.beam((1.6, -.2, 0), (1.0, .95, 2.0), .05, 'wood'); [b.beam((1.2 - .6 * t, -.2 + 1.15 * t, 2 * t), (1.6 - .6 * t, -.2 + 1.15 * t, 2 * t), .04, 'plank') for t in [i / 7 for i in range(1, 7)]]
    b.lathe((-.9, -.2, .04), [(.24, 0), (.32, .30), (.34, .32)], 'straw', 14); [b.ball((-.9 + r.uniform(-.18, .18), -.2 + r.uniform(-.18, .18), .36), .075, 'food', 8, 6) for _ in range(14)]; crew(b, 'villager_f', (.1, -.5, .05), -80, None)


def planter(b, x, y, w=1.6, d=.7, rot=0):
    with b.at((x, y, 0), rot):
        r = b.r; b.box((0, 0, 0), (w, d, .42), 'plank'); [b.box((q * (w / 2 - .04), 0, 0), (.10, d + .06, .48), 'timber') for q in (-1, 1)]; b.box((0, 0, .40), (w - .14, d - .12, .05), 'soil', ch=0)
        for i in range(max(2, round(w / .42))): cx = -w / 2 + .25 + i * (w - .5) / max(1, round(w / .42) - 1); b.leaves((cx, 0, .60), (.27, d * .42, .20), 'leaf', 75, .10, mats=['leaf', 'leaf2', 'leaf2'])
        for i in range(int(w * 30)): p = (r.uniform(-w / 2 + .1, w / 2 - .1), r.uniform(-d / 2, d / 2), r.uniform(.60, .76)); b.ball(p, (.042, .042, .030), r.choice(['red', 'pink', 'white', 'ochre', 'purple']), 6, 4)
@R('flower_planter', 'Flower planter', 'props')
def _(A): planter(A.part(), 0, 0)


@R('market_square', 'Market square', 'buildings')
def _(A):
    b = A.part(); pad(b, 17, 15, 'cobble', .07); fountain(b, 0, 0, 1.1)
    stall(b, -4.6, 3.9, 0, ['food', 'leaf2', 'wheat']); stall(b, 4.4, 4.2, 0, ['ochre', 'purple', 'red']); stall(b, -5.2, -2.9, 25, ['leaf', 'food', 'horn']); stall(b, 5.0, -2.6, -30, ['wheat', 'brass', 'food'])
    for x, y, w, rot in ((-1.0, -3.4, 1.7, 0), (1.2, -3.4, 1.7, 0), (0, 5.4, 2.0, 0), (-7.2, .6, 1.6, 90), (7.2, .8, 1.6, 90)): planter(b, x, y, w, .7, rot)
    clutter(b, [('barrel', -2.4, 4.9), ('crate', -7.0, 3.8), ('sack', -6.9, -4.2), ('sack', -6.4, -4.7), ('barrel', 2.0, 5.2), ('crate', 7.2, -3.8), ('crate', 6.9, -4.7), ('barrel', 3.0, -4.6)])
    for x, y in ((-7.2, -5.9), (7.2, -5.9), (0, 7.2)): b.box((x, y, .05), (.34, .34, .22), 'cut2'); b.box((x, y, .2), (.12, .12, 3.5), 'wood'); b.banner((x, y - .10, 3.6), .75, 1.7)
    for n, x, y, rot, p in (('villager_f', -2.5, -1.7, 60, None), ('merchant', -4.1, -4.6, -150, POINT), ('villager_m', 2.7, 1.9, -30, None), ('villager_f', 4.0, 2.3, 180, None), ('child', -1.7, -2.1, 80, None), ('carrier_sack', 2.4, -2.2, 20, None)): crew(b, n, (x, y, .09), rot, p, None, .34)


# ------------------------------------------------------------------ plans and drafting
def sketch(b, w, h):
    """Ink drawing of a gabled guildhall on a sheet in the XZ plane facing -Y."""
    ink = lambda *p: b.tube([(x * w, -.006, z * h) for x, z in p], .0055, 'darkleather', 4, False)
    ink((-.32, .14), (.32, .14)); ink((-.32, .14), (-.32, .46)); ink((.32, .14), (.32, .46)); ink((-.36, .44), (0, .84), (.36, .44)); ink((-.32, .46), (.32, .46)); ink((-.18, .46), (0, .70), (.18, .46)); ink((0, .46), (0, .84))
    for x in (-.24, -.12, .12, .24): ink((x - .04, .14), (x - .04, .28), (x, .35), (x + .04, .28), (x + .04, .14))
    ink((-.06, .14), (-.06, .32), (0, .40), (.06, .32), (.06, .14)); [ink((x, .46), (x * .55, .62)) for x in (-.28, .28)]; ink((-.40, .08), (.40, .08)); [ink((x, .06), (x, .10)) for x in (-.40, 0, .40)]
def easel(b, k=1.0):
    [b.beam((q * .62, -.10, 0), (q * .40, .10, 1.95), .075, 'wood') for q in (-1, 1)]; b.beam((0, .95, 0), (0, .12, 1.85), .075, 'wood'); b.beam((-.66, -.06, .62), (.66, -.06, .62), .10, 'plank'); b.beam((-.44, .08, 1.80), (.44, .08, 1.80), .07, 'wood')
    with b.at((0, -.08, .68), (-6, 0, 0)):
        b.box((0, .03, 0), (1.42, .04, 1.02), 'plank'); b.surf(lambda u, v: ((u - .5) * 1.30, .004 - .012 * abs(2 * u - 1) ** 6 * v, .05 + v * .92), 10, 6, 'linen')
        with b.at((0, -.004, .03)): sketch(b, 1.3, .96)
@R('plan_board', 'Architect plan board', 'props')
def _(A): easel(A.part())


@R('drafting_table', 'Drafting table', 'props')
def _(A):
    b = A.part()
    for q in (-1, 1): b.beam((q * .75, -.42, 0), (q * .75, .42, .78), .08, 'wood'); b.beam((q * .75, .42, 0), (q * .75, -.42, .78), .08, 'wood')
    b.beam((-.75, 0, .38), (.75, 0, .38), .07, 'wood'); [b.box((0, -.44 + i * .175, .78), (1.95, .165, .05), 'plank', jit=.25) for i in range(6)]
    with b.at((-.12, -.32, .838), (-90, 0, 0)):  # sheet lies flat, drawing readable from the front
        b.surf(lambda u, v: ((u - .5) * 1.1, .001, v * .70), 8, 5, 'linen'); sketch(b, 1.05, .72)
    b.rod((.70, -.35, .87), (.78, .32, .87), .042, 'linen', seg=10); b.rod((.82, -.3, .87), (.88, .25, .87), .036, 'linen', seg=10); b.beam((-.78, -.36, .845), (-.70, .30, .845), .05, 'fresh', h=.014); b.lathe((-.86, .34, .83), [(.05, 0), (.055, .05), (.025, .08), (.03, .10)], 'black', 12); b.tube([(-.86, .34, .90), (-.80, .36, 1.10), (-.70, .38, 1.22)], [.005, .022, .004], 'white', 5, sy=.3)
    [b.rod((.30, .22, .845), (.30 + q * .10, .02, .845), .009, 'brass', seg=5) for q in (-1, 1)]; b.lathe((.95, .75, 0), [(.17, 0), (.21, .45), (.19, .46)], 'straw', 12); [b.rod((.95 + r_ * .06, .75, .1), (.95 + r_ * .11, .72 + .06 * r_, .85), .028, 'linen', seg=8) for r_ in (-1, 0, 1)]


# ------------------------------------------------------------------ plants
def fern_(b, x, y, z=0.0, L=1.0, n=13):
    r = b.r; vs, fs, ti = [], [], []
    for i in range(n):
        a = i * TAU / n + r.uniform(-.2, .2); d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y, d.x, 0)); l = L * r.uniform(.72, 1.1); up = r.uniform(.42, .72); P = lambda t: Vector((x, y, z)) + d * l * (t * .95) + Vector((0, 0, l * (up * 1.7 * t - up * 1.45 * t * t))); m = 11; tone = r.uniform(.7, 1.25)
        for j in range(m):
            t0, t1 = j / m, (j + .8) / m; c, e = P(t0), P(t1); w = l * .23 * math.sin(math.pi * min(1, t0 * .86 + .16)) ** .8; fw = (P(min(1.1, t0 + .16)) - c) * .75
            for q in (-1, 1): o = len(vs); tip = c + s * q * w + fw + Vector((0, 0, -.12 * w)); vs += [c, tip, e]; fs.append([o, o + 1, o + 2][::q]); ti.append(tone * r.uniform(.8, 1.2) * (.55 + .5 * t0 + .15))
    b.add(vs, fs, 'leaf2', tints=ti)
@R('fern', 'Fern', 'nature')
def _(A): b = A.part(); b.ao = False; fern_(b, 0, 0, 0, 1.0, 15); fern_(b, .75, .35, 0, .7, 11); fern_(b, -.55, .55, 0, .6, 10)


@R('bluebells', 'Bluebells', 'nature')
def _(A):
    b = A.part(); b.ao = False; r = b.r; vs, fs = [], []
    for _ in range(90): x, y, a = r.gauss(0, .45), r.gauss(0, .45), r.uniform(0, TAU); d = Vector((math.cos(a), math.sin(a), 0)); h = r.uniform(.16, .30); p = Vector((x, y, 0)); ribbon(vs, fs, [p, p + d * .06 + Vector((0, 0, h * .8)), p + d * .20 + Vector((0, 0, h * .75))], .014, Vector((-d.y, d.x, 0)))
    b.add(vs, fs, 'leaf', smooth=True, tints=[r.uniform(.8, 1.3) for _ in fs])
    for _ in range(60):
        x, y, a = r.gauss(0, .42), r.gauss(0, .42), r.uniform(0, TAU); d = Vector((math.cos(a), math.sin(a), 0)); H = r.uniform(.30, .46); st = [Vector((x, y, 0)), Vector((x, y, H * .75)) + d * .02, Vector((x, y, H)) + d * .09, Vector((x, y, H * .95)) + d * .16]; b.tube(st, .006, 'leaf', 4)
        o = len(b.ft)
        for i in range(6): t = i / 5; c = st[1].lerp(st[3], t) + Vector((0, 0, .015 * math.sin(t * 3))) + Vector((-d.y, d.x, 0)) * (.02 if i % 2 else -.02); b.lathe(c + Vector((0, 0, -.055)), [(.032, 0), (.021, .014), (.019, .042), (.004, .056)], 'purple', 6)
        for q in range(o, len(b.ft)): b.ft[q] *= 2.6


@R('lily_pads', 'Lily pads', 'nature')
def _(A):
    b = A.part(); b.ao = False; r = b.r; done = []
    for _ in range(400):
        x, y, q = r.gauss(0, .75), r.gauss(0, .6), r.uniform(.15, .32)
        if any(math.hypot(x - a, y - c) < (q + s) * .92 for a, c, s in done): continue
        done.append((x, y, q)); a0 = r.uniform(0, TAU); n = 18; z = .015; vs = [(x, y, z)] + [(x + math.cos(a0 + .22 + i * (TAU - .44) / n) * q * (1 + .04 * math.sin(i * 1.7)), y + math.sin(a0 + .22 + i * (TAU - .44) / n) * q, z + .018 * (i % 3 == 0) + .01) for i in range(n + 1)]; b.add(vs, [[0, i, i + 1] for i in range(1, n + 1)], r.choice(['leaf', 'leaf2']), smooth=True, tint=r.uniform(.8, 1.25))
        if len(done) % 4 == 0:
            for ring, k, tl in ((8, .13, .5), (6, .085, 1.1)):
                for i in range(ring): a = i * TAU / ring + tl; d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y, d.x, 0)); c = Vector((x, y, .045)); b.add([c, c + d * k * .55 + s * k * .26 + Vector((0, 0, k * tl * .5)), c + d * k + Vector((0, 0, k * tl)), c + d * k * .55 - s * k * .26 + Vector((0, 0, k * tl * .5))], [[0, 1, 2, 3]], 'pink' if len(done) % 8 else 'white')
            b.ball((x, y, .075), (.03, .03, .022), 'ochre', 7, 5)
        if len(done) >= 15: break
