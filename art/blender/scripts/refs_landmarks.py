"""Landmarks seen in the concept paintings: hill castle, domed cathedral, town hall, works, bridges and banners."""
from kit import *
from buildings import pad, clutter, bow_engine, flame, cypress, fountain, waterwheel
from terrain import sm, n2
import units
from units import crew, HAUL, POINT, SIT, horse
from machines import hull, sail, wake, wheels, axle, coil
from roster import row, buttress, rose, columns, lantern
G = lambda n, l, c='buildings', **k: asset(n, c, l, **k)
MATS.setdefault('ember', ((1.0, .17, .012), .5, 0, 'emit', 1.15)); MATS.setdefault('navy', ((.012, .020, .062), .85, 0, 'cloth', 1))


# ------------------------------------------------------------------ shared pieces
class Into:
    """Lets a finished single-part model be drawn inside another part."""
    def __init__(s, b): s.b = b
    def part(s, *a, **k): return s.b


def steps(b, x, y0, z0, y1, z1, w, mat='cut'):
    """Solid flight rising from (y0, z0) to (y1, z1)."""
    n = max(2, round((z1 - z0) / .19)); d = (y1 - y0) / n
    for i in range(n): b.box((x, y0 + d * (i + .5), z0 - .3), (w, abs(d) + .05, .3 + (z1 - z0) * (i + 1) / n), mat if i % 3 else 'cut2', ch=.02, jit=.16)


def keep_tower(b, r, h, rh, k=1.95, **q):
    """Round tower in larger blocks, so a many-towered castle stays light."""
    with b.at((0, 0, 0), None, k): b.tower(r / k, h / k, rh=rh / k, **q)


def big_box(b, p, size, mat='stone', k=1.95):
    """Masonry box laid in larger blocks."""
    with b.at(p, None, k): b.box((0, 0, 0), [q / k for q in size], mat)


def arcade(b, n, L, h, t=.6, mat='stone', cap=True):
    """Open round arches along X, wall centred on y = 0."""
    bay = L / n; r = bay / 2 - .26; sp = h - r - .42; b_ = getattr(b, 'plain', False); b.plain = True
    for i in range(n + 1):
        x = -L / 2 + i * bay; b.box((x, 0, 0), (.62, t + .16, .3), 'cut2'); b.box((x, 0, .3), (.46, t, sp - .3), 'cut'); b.box((x, 0, sp - .12), (.66, t + .16, .16), 'cut')
    for i in range(n):
        c = -L / 2 + (i + .5) * bay
        for k in range(12):
            x0, x1 = -bay / 2 + bay * k / 12, -bay / 2 + bay * (k + 1) / 12; f = lambda x: sp + math.sqrt(max(0, r * r - x * x))
            b.prism([(c + x0, f(x0)), (c + x1, f(x1)), (c + x1, h), (c + x0, h)], t * .92, mat, jit=.02)
        for k in range(11): a = math.pi * (k + .5) / 11; b.box((c + math.cos(a) * (r + .11), 0, sp + math.sin(a) * (r + .11)), (.24, t + .1, math.pi * r / 11 * 1.02), 'cut', rot=(0, -math.degrees(a), 0), center=True, jit=.2)
    if cap: b.box((0, 0, h), (L + .7, t + .24, .18), 'cut')
    b.plain = b_


def gothic(b, x, z, w, h, glow=False):
    """Large traceried pointed window in the wall plane y = 0."""
    def ap(W, H, lift=0): s = H - W * .87; return [(-W / 2, lift), (W / 2, lift), (W / 2, s)] + [(-W / 2 + W * math.cos(a), s + W * math.sin(a)) for a in [math.pi / 3 * i / 7 for i in range(1, 8)]] + [(W / 2 - W * math.cos(a), s + W * math.sin(a)) for a in [math.pi / 3 * i / 7 for i in range(6, 0, -1)]] + [(-W / 2, s)]
    b.prism(ap(w + .5, h + .42, -.18), .26, 'cut', (x, 0, z)); b.prism(ap(w + .16, h + .14), .34, 'cut2', (x, 0, z)); b.prism(ap(w, h), .38, 'glow' if glow else 'glass', (x, 0, z)); s = h - w * .87; n = 4 if w > 1.8 else 2
    for i in range(1, n): X = x - w / 2 + w * i / n; b.box((X, -.21, z), (.09, .09, s + (.1 if i != n / 2 else .25)), 'cut', ch=0)
    for i in range(n): c = x - w / 2 + w * (i + .5) / n; b.tube([(c + math.cos(a) * w / n / 2, -.21, z + s + math.sin(a) * w / n * .62) for a in [math.pi * k / 8 for k in range(9)]], .045, 'cut', 5)
    b.torus((x, -.21, z + s + w * .44), w * .19, .05, 'cut', (90, 0, 0), 20, 5); [b.rod((x, -.21, z + s + w * .44), (x + math.cos(a) * w * .19, -.21, z + s + w * .44 + math.sin(a) * w * .19), .025, 'cut', seg=5) for a in [TAU * i / 6 for i in range(6)]]
    for k in range(1, int(s / .55)): b.box((x, -.20, z + k * .55), (w, .03, .03), 'iron', ch=0)
    b.box((x, -.16, z - .24), (w + .7, .34, .14), 'cut2')


def treadcrane(b, p, h, reach, rot, load='cut', drop=None):
    """Timber crane worked by walking inside a treadwheel. The jib points along local +X."""
    with b.at(p, rot):
        for y in (-1.0, 1.0): b.beam((-1.7, y, .12), (1.5, y, .12), .22, 'timber')
        for x in (-1.6, 0, 1.4): b.beam((x, -1.1, .2), (x, 1.1, .2), .18, 'timber')
        b.box((.9, 0, .2), (.36, .36, h), 'plank'); [b.beam((.9 + dx, dy, .25), (.9, 0, h * .5), .15, 'timber') for dx, dy in ((.55, 0), (0, .95), (0, -.95), (-1.0, 0))]
        tip = Vector((.9 + reach, 0, h + 1.5)); b.beam((-.5, 0, h - .55), tip, .24, 'plank'); b.beam((.9, 0, h * .56), Vector((.9, 0, h + .1)).lerp(tip, .55), .17, 'plank'); b.beam((.9, 0, h + .1), (.9, 0, h + 1.2), .2, 'plank'); b.rod((.9, 0, h + 1.2), tip, .02, 'rope', seg=5)
        for y in (-.62, .62):  # the walking wheel
            with b.at((-.75, y, 1.62), (90, 0, 0)):
                b.lathe((0, 0, 0), [(1.16, -.05), (1.36, -.05), (1.36, .05), (1.16, .05), (1.16, -.05)], 'wood', 28, smooth=False); [b.beam((math.cos(a) * -1.2, math.sin(a) * -1.2, 0), (math.cos(a) * 1.2, math.sin(a) * 1.2, 0), .09, 'plank', ch=0) for a in (.4, .4 + math.pi / 3, .4 + math.pi * 2 / 3)]
            b.beam((-1.5, y * 1.45, .2), (-.75, y * 1.45, 1.7), .15, 'timber'); b.beam((0, y * 1.45, .2), (-.75, y * 1.45, 1.7), .15, 'timber')
        for i in range(24): a = TAU * i / 24; b.box((-.75 + math.cos(a) * 1.27, 0, 1.62 + math.sin(a) * 1.27), (.05, 1.24, .25), 'plank', rot=(0, -math.degrees(a), 0), center=True, ch=0, jit=.25)
        b.rod((-.75, -1.05, 1.62), (-.75, 1.05, 1.62), .11, 'iron'); b.rod((-.75, -.3, 1.62), (-.75, .3, 1.62), .19, 'rope', seg=12); b.rod((-.75, 0, 1.8), (-.35, 0, h - .3), .022, 'rope', seg=5); b.rod((-.35, 0, h - .3), tip, .022, 'rope', seg=5)
        with b.at(tip, (90, 0, 0)): b.torus((0, 0, 0), .17, .05, 'brass', seg=16, sec=5); b.cyl((0, 0, -.13), .05, .26, 'iron')
        d = drop if drop is not None else 2.2; X = tip.x; b.rod(tip, (X, 0, d + 1.0), .024, 'rope', seg=5); b.ball((X, 0, d + 1.0), .09, 'iron', 8, 6)
        if load == 'cut': b.box((X, 0, d), (.95, .7, .55), 'cut', ch=.04); [b.rod((X + q * .36, 0, d + .55), (X, 0, d + 1), .02, 'rope', seg=4) for q in (-1, 1)]
        else: b.beam((X - 1.3, 0, d + .25), (X + 1.3, 0, d + .25), .24, 'fresh'); [b.rod((X + q * .7, 0, d + .38), (X, 0, d + 1), .02, 'rope', seg=4) for q in (-1, 1)]


def planboard(b, x, y, z, rot=0, k=1.0):
    """Easel with an engineer's drawing."""
    with b.at((x, y, z), rot, k):
        [b.beam((q * .62, -.12, 0), (q * .3, .12, 2.1), .08, 'wood') for q in (-1, 1)]; b.beam((0, .75, 0), (0, .12, 2.0), .08, 'wood')
        with b.at((0, -.1, .78), (-7, 0, 0)):
            b.box((0, 0, 0), (1.5, .05, 1.1), 'plank'); b.box((0, -.035, .06), (1.36, .012, .98), 'parchment', ch=0); L = lambda p, q, r=.011: b.rod((p[0], -.047, p[1]), (q[0], -.047, q[1]), r, 'eye', seg=4)
            b.torus((-.32, -.047, .56), .24, .011, 'eye', (90, 0, 0), 22, 4); b.torus((-.32, -.047, .56), .07, .011, 'eye', (90, 0, 0), 12, 4); b.torus((.08, -.047, .70), .13, .011, 'eye', (90, 0, 0), 16, 4)
            [L((-.32, .56), (-.32 + .24 * math.cos(a), .56 + .24 * math.sin(a)), .007) for a in [i * TAU / 6 for i in range(6)]]; L((.22, .2), (.58, .2)); L((.22, .2), (.22, .5)); L((.58, .2), (.58, .5)); L((.22, .5), (.40, .72)); L((.58, .5), (.40, .72)); [L((-.55, .14 + i * .06), (.05, .14 + i * .06), .006) for i in range(3)]


def scaffold(b, L, H, y=-1.0, lifts=2.0, d=.95, bays=None):
    """Pole scaffold against the wall plane y = 0; the outer row stands at y."""
    n = bays or max(2, round(L / 2.1)); xs = [-L / 2 + L * i / n for i in range(n + 1)]; k = int(H / lifts)
    for x in xs:
        for yy in (y, y + d * .82): b.rod((x, yy, 0), (x + b.r.uniform(-.05, .05), yy, H + b.r.uniform(.3, 1.0)), .062, 'plank', .05, 7)
    for j in range(1, k + 1):
        z = j * lifts; [b.rod((-L / 2 - .3, yy, z), (L / 2 + .3, yy, z), .05, 'plank', seg=6) for yy in (y - .06, y + d * .82)]; b.rod((-L / 2 - .2, y - .06, z + .95), (L / 2 + .2, y - .06, z + .95), .035, 'plank', seg=6); [b.rod((x, y - .15, z + .06), (x, .05, z + .06), .045, 'plank', seg=6) for x in xs]
        for i in range(4): b.box((b.r.uniform(-.1, .1), y + .1 + i * .22, z + .1), (L + .3, .2, .05), 'fresh' if (i + j) % 3 == 0 else 'plank', ch=0, jit=.25)
        for x in xs: b.torus((x, y - .03, z), .085, .022, 'rope', (0, 0, 0), 10, 4)
    for i in range(n): a, c = (xs[i], xs[i + 1]) if i % 2 else (xs[i + 1], xs[i]); b.rod((a, y - .1, .1), (c, y - .1, min(H, lifts * 2)), .04, 'plank', seg=6)


def ladder(b, p, q, w=.42):
    p, q = Vector(p), Vector(q); d = q - p; s = Vector((0, 0, 1)).cross(d).normalized() * w / 2; [b.rod(p + s * k, q + s * k, .032, 'wood', seg=6) for k in (-1, 1)]; n = int(d.length / .32); [b.rod(p.lerp(q, (i + .5) / n) - s, p.lerp(q, (i + .5) / n) + s, .02, 'plank', seg=5) for i in range(n)]


def curtainfall(b, fn, nu, nv, seed=0):
    """Falling sheet: clear water with pale broken streaks laid over it. fn(u, v, out)."""
    sd = b.r.uniform(0, 40); nu *= 2
    b.surf(lambda u, v: fn(u, v, 0), nu, nv, 'wake2', mats=lambda i, j: 'wake2' if noise.noise(Vector((i / nu * 15 + sd, j / nv * 2.2, 0))) + .35 * noise.noise(Vector((i / nu * 40, j / nv * 7, sd))) + .30 * (j / nv) > .06 else 'water')
    r = b.r; nu //= 2
    for i in range(int(nu * 1.5)):
        u = r.random(); v0 = r.uniform(0, .55); v1 = min(1, v0 + r.uniform(.25, .7)); w = r.uniform(.006, .022); b.tube([fn(min(1, max(0, u + .012 * math.sin(5 * t + i))), lerp(v0, v1, t), .035) for t in (0, .25, .5, .75, 1)], [w * .4, w, w * 1.3, w * 1.5, w * .5], 'foam', 5)


def froth(b, spots, k=1.0):
    for x, y, z, R, n in spots:
        for _ in range(int(n * 2.2)): a, q = b.r.uniform(0, TAU), R * b.r.random() ** .8; s = b.r.uniform(.025, .085) * k * (1.25 - q / R * .6); b.ball((x + math.cos(a) * q, y + math.sin(a) * q * .7, z), (s * 1.3, s, s * .35), 'foam', 7, 5, z0=-.3)


# ------------------------------------------------------------------ castle on its hill
@G('hill_castle', 'Hill Castle (terraced royal seat)', 'defenses')
def _(A):
    b = A.part(); pad(b, 27, 25, 'grass', .06); r = b.r; Z1, Z2 = 1.7, 3.7
    def rr(x, y, cx, cy, w, d): dx, dy = abs(x - cx) / w, abs(y - cy) / d; return (dx ** 5 + dy ** 5) ** .2
    def h(x, y):
        k = .035 * n2(x, y, .55, 3); a = 1 - sm(.955, 1.0, rr(x, y, 0, -.2, 11.7, 10.4) + k); c = 1 - sm(.94, 1.0, rr(x, y, 0, 2.6, 9.7, 7.6) + k); m = Z1 * a + (Z2 - Z1) * c + .5 * n2(x, y, 1.1, 9) * (a * (1 - a) + c * (1 - c)) * 4 * .6
        if abs(x) < 2.0 and y < -3.6: m = min(m, max(0, (y + 10.9) / 6.4 * Z2 - .35))
        return m + .02
    def mask(p, u, v): x, y = p.x, p.y; path = max(0, 1 - abs(abs(x) - 4.2) / .55) * (1 if -9.4 < y < -5.2 else 0) + max(0, 1 - abs(y + 5.75) / .5) * (1 if 2 < abs(x) < 9 else 0); return (min(1, path) * .5, min(1, path) * .8, 0)
    b.land(lambda u, v: Vector(((u - .5) * 26, (v - .5) * 24, h((u - .5) * 26, (v - .5) * 24))), 104, 94, mask)
    for i in range(14):  # living rock breaking through both banks
        a = TAU * i / 14 + r.uniform(-.05, .05); q = i % 2; w, d, cy = ((11.5, 10.2, -.2), (9.6, 7.5, 2.6))[q]; e = (abs(math.cos(a)) ** 5 + abs(math.sin(a)) ** 5) ** -.2; x, y = math.cos(a) * w * e, cy + math.sin(a) * d * e
        if y < -4 and abs(x) < 3.4: continue
        b.blob((x, y, (Z1 if q else 0) + r.uniform(.2, .8)), r.uniform(.55, 1.15), 'rock', .42, 1.8, 10, 7)
    for q in (-1, 1):  # terrace walls beside the stair
        big_box(b, (q * 6.4, -10.15, 0), (7.4, .55, Z1 + .15)); b.box((q * 6.4, -10.15, Z1 + .15), (7.6, .7, .16), 'cut'); big_box(b, (q * 5.7, -4.85, Z1 - .1), (6.6, .55, Z2 - Z1 + .2)); b.box((q * 5.7, -4.85, Z2 + .1), (6.8, .7, .16), 'cut')
        for x in (3.2, 5.4, 7.6): b.box((q * x, -4.85, Z2 + .2), (.42, .5, .5), 'cut'); b.box((q * (x + .2), -10.15, Z1 + .3), (.42, .5, .5), 'cut')
    steps(b, 0, -10.9, .02, -4.5, Z2, 3.5)
    for q in (-1, 1):  # balustrade climbing with the stair
        for i in range(7): t = i / 6; y, z = lerp(-10.8, -4.6, t), lerp(.05, Z2, t); b.box((q * 1.95, y, max(0, z - 1.2)), (.5, 1.1, 1.75 if z > 1.2 else z + .55), 'stone2'); b.box((q * 1.95, y, z + .5), (.6, 1.12, .14), 'cut')
        b.lathe((q * 1.95, -11.1, 0), [(.42, 0), (.42, .9), (.5, 1.0), (.3, 1.1), (.36, 1.4), (.02, 1.75)], 'cut', 12)
    with b.at((6.4, -7.6, Z1)): fountain(b, 0, 0, .72)
    for x, y in ((3.3, -9.2), (9.3, -9.2), (9.5, -6.3), (3.3, -6.3), (-3.3, -9.2), (-3.3, -6.3), (-9.3, -9.0), (-9.4, -6.2)):
        with b.at((x, y, Z1)): cypress(b, 0, 0, .78, 2.7)
    for x, y in ((10.6, -2.6), (10.7, 2.6)):
        with b.at((x, y, Z1)): cypress(b, 0, 0, .7, 2.3)
    for q in (-1, 1):
        for x0, y0, w, d in ((5.0, -8.9, 1.9, .4), (7.8, -8.9, 1.9, .4), (7.9, -5.6, 1.9, .4)): b.leaves((q * x0, y0, Z1 + .32), (w / 2, d / 2, .3), 'leaf', 90, .12, mats=['leaf', 'leaf', 'leaf2'])
    for x, y in ((-5.0, -7.6), (-7.8, -7.6)): b.box((x, y, Z1), (2.0, 1.7, .16), 'cut2'); b.leaves((x, y, Z1 + .28), (.85, .7, .2), 'leaf', 120, .11, mats=['leaf2', 'pink', 'white', 'leaf'])
    W, Dp, cy = 14.4, 10.4, 2.9
    with b.at((0, cy, Z2 - .1)):
        b.box((0, 0, 0), (W, Dp, .16), 'cobble', ch=0)
        for k in range(4):
            L, o = (W, Dp / 2) if k % 2 == 0 else (Dp, W / 2)
            with b.wall_frame(k, o): big_box(b, (0, .5, -.4), (L, 1, 4.4)); [b.box((x, -.02, 1.9), (.17, .1, .95), 'eye', ch=0) for x in ((-L * .22, 0, L * .22) if k else ())]; k and [b.box((x, -.14, -.6), (.75, .6, 3.4), 'stone2', taper_y=.25) for x in (-L * .12, L * .12)]
        b.corbels(W, Dp, 3.7); b.merlons(W + .3, Dp + .3, 4.0)
        for x, y, hh, R in ((-W / 2, -Dp / 2, 6.4, 1.65), (W / 2, -Dp / 2, 6.4, 1.65), (W / 2, Dp / 2, 7.6, 1.75), (-W / 2, Dp / 2, 7.6, 1.75)):
            with b.at((x, y, -.5)): keep_tower(b, R, hh, 4.6, flag=y < 0)
        with b.at((0, -Dp / 2, 0)):  # gatehouse
            big_box(b, (0, .3, -.1), (3.6, 2.4, 6.0))
            for q in (-1, 1):
                with b.at((q * 2.05, -.35, -.2)): keep_tower(b, 1.05, 6.6, 3.1, seg=14)
            with b.at((0, .3, 5.9)): b.merlons(3.0, 2.5, 0)
            with b.at((0, -.92, .1)):
                b.door(0, 2.0, 3.3, True); [b.box((-.84 + i * .28, -.2, 1.15), (.06, .06, 1.95 - abs(i - 3) * .12), 'iron', ch=0) for i in range(7)]; [b.box((0, -.2, z), (1.8, .055, .06), 'iron', ch=0) for z in (1.35, 1.85, 2.35, 2.8)]; [b.lathe((-.84 + i * .28, -.2, 1.0), [(.005, 0), (.035, .16)], 'iron', 5) for i in range(7)]
                b.sigil((0, -.18, 4.5), 1.1, 'gold', depth=.12)
        for q in (-1, 1): b.banner((q * 4.55, -Dp / 2 - .22, 3.75), 1.35, 3.3)
        with b.at((.4, 1.3, 0)):  # palace keep
            big_box(b, (0, 0, 0), (8, 5.4, 7.4)); b.corbels(8, 5.4, 7.0); b.merlons(8.3, 5.7, 7.4); b.hip(6.8, 4.2, 3.4, 8.1, 'slate'); big_box(b, (0, 0, 7.3), (6.8, 4.2, .85))
            with b.at((0, -2.7, 0)): [b.window(x, 4.6, .75, 1.8, True, glow=True) for x in (-2.7, -.9, .9, 2.7)]; b.door(0, 1.4, 2.5, True)
            with b.wall_frame(1, 4.0): [b.window(x, 4.4, .75, 1.8, True, glow=True) for x in (-1.5, 0, 1.5)]
            for x, y in ((-4, -2.7), (4, -2.7), (4, 2.7)):
                with b.at((x, y, 0)): keep_tower(b, .95, 8.6, 3.2, flag=False, seg=12)
            with b.at((-2.6, 2.0, 0)): keep_tower(b, 1.7, 12.6, 5.4)
            with b.at((1.6, 1.4, 7.2)): big_box(b, (0, 0, 0), (1.9, 1.9, 4.2)); b.corbels(1.9, 1.9, 3.8); b.hip(1.9, 1.9, 3.0, 4.2, 'slate', .28, 0); b.rod((0, 0, 7.1), (0, 0, 8.8), .05, 'brass'); b.flag((0, 0, 8.8), 1.6, .9)
            with b.at((1.6, .45, 7.2)): b.window(0, 2.3, .6, 1.1, True, glow=True)
    for q in (-1, 1): crew(b, 'royal_guard', (q * 1.35, -3.75, Z2 + .1), 0)
    clutter(b, [('bush', 12.0, -8.5), ('bush', -11.9, -9.5), ('bush', 12.1, 3), ('bush', 12.0, -2), ('grass', 3.0, -11.4), ('grass', -3.2, -11.3)])


# ------------------------------------------------------------------ cathedral with a ribbed dome
def octa(b, R, z, h, mat, t=.9):
    ap = R * math.cos(math.pi / 8); side = 2 * R * math.sin(math.pi / 8)
    for i in range(8):
        with b.at((0, 0, 0), i * 45): b.box((0, -ap + t / 2, z), (side, t, h), mat)
def ocorn(R, i): a = math.pi / 8 + i * math.pi / 4; return Vector((math.cos(a) * R, math.sin(a) * R, 0))


def ribdome(b, R, z, k=1.25, eye=.9, mat='tile', rib='cut', n=8, rw=.20):
    """Pointed eight-sided dome in tile with raised stone ribs. Returns its top height."""
    rho = R * k; off = rho - R; e1 = math.acos((eye + off) / rho); P = [(rho * math.cos(e1 * j / n) - off, z + rho * math.sin(e1 * j / n)) for j in range(n + 1)]
    for i in range(8):
        for (r0, z0), (r1, z1) in zip(P, P[1:]):
            p, q, s, t = ocorn(r0, i), ocorn(r0, i + 1), ocorn(r1, i + 1), ocorn(r1, i); p.z = q.z = z0; s.z = t.z = z1; b.tiles(p, q, s, t, mat, .34, .36, .045)
        ps = [ocorn(r_ + .06, i) + Vector((0, 0, zz)) for r_, zz in P]; b.tube(ps, [lerp(rw, rw * .7, j / n) for j in range(n + 1)], rib, 7)
    return P[-1][1]


@G('domed_cathedral', 'Domed Cathedral')
def _(A):
    b = A.part(); pad(b, 23, 25, 'cobble', .07); X, Y, R = 1.2, 4.2, 5.3
    b.box((X, 0, 0), (0.01, .01, .01), 'cut'); ap = R * math.cos(math.pi / 8)
    with b.at((X, Y, 0)):
        octa(b, R + .5, 0, 5.6, 'stone'); octa(b, R + .75, 0, .6, 'cut2'); octa(b, R + .72, 5.5, .26, 'cut'); octa(b, R, 5.6, 4.1, 'plaster'); octa(b, R + .28, 9.5, .3, 'cut'); octa(b, R + .12, 9.2, .3, 'cut2')
        for i in range(8):
            c = ocorn(R - .02, i); b.box((c.x, c.y, 5.7), (.62, .62, 3.6), 'cut', rot=(0, 0, 22.5 + i * 45)); c = ocorn(R + .5, i); b.box((c.x, c.y, .5), (.7, .7, 5.0), 'cut', rot=(0, 0, 22.5 + i * 45))
            with b.at((0, 0, 0), i * 45):
                with b.at((0, -ap, 0)): rose(b, 0, 7.6, .82); b.box((0, -.03, 5.95), (3.1, .08, .12), 'cut2', ch=0); b.box((0, -.03, 9.0), (3.1, .08, .12), 'cut2', ch=0)
        top = ribdome(b, R + .18, 9.75, eye=1.0); b.lathe((0, 0, top - .15), [(1.35, 0), (1.35, .3), (1.05, .34), (1.05, .5)], 'cut', 16, smooth=False)
        with b.at((0, 0, top + .3)):  # lantern
            b.lathe((0, 0, 0), [(.62, 0), (.62, 1.9)], 'glass', 12)
            for i in range(8): c = ocorn(.86, i); b.lathe((c.x, c.y, 0), [(.14, 0), (.10, .15), (.09, 1.7), (.15, 1.9)], 'cut', 8); d = ocorn(1.22, i); b.beam((d.x, d.y, 0), (c.x, c.y, 1.2), .13, 'cut')
            b.lathe((0, 0, 1.9), [(1.12, 0), (1.12, .2), (.95, .24)], 'cut', 16, smooth=False); b.cone(.9, 1.7, 2.1, 'cut', 10, flag=False); b.ball((0, 0, 4.0), .27, 'gold', 14, 9); b.rod((0, 0, 4.2), (0, 0, 5.1), .045, 'gold'); b.rod((-.28, 0, 4.8), (.28, 0, 4.8), .04, 'gold')
        for a in (90, -90, 180):  # apses with half domes
            with b.at((0, 0, 0), a):
                with b.at((0, -ap - .5, 0)):
                    b.lathe((0, 0, 0), [(2.55, 0), (2.55, .5), (2.4, .55), (2.4, 4.0)], 'stone', 20, smooth=False); b.lathe((0, 0, 3.9), [(2.62, 0), (2.66, .28), (2.4, .3)], 'cut', 20, smooth=False)
                    P = [(2.55 * math.cos(e), 4.15 + 1.9 * math.sin(e)) for e in [math.pi / 2 * j / 4 * .94 for j in range(5)]]
                    for i in range(12):
                        g = lambda q, k: Vector((math.cos(TAU * k / 12) * q[0], math.sin(TAU * k / 12) * q[0], q[1])); [b.tiles(g(p, i), g(p, i + 1), g(q, i + 1), g(q, i), 'tile', .34, .36, .045) for p, q in zip(P, P[1:])]
                    for t in (-52, 0, 52):
                        with b.at((0, 0, 0), t):
                            with b.at((0, -2.4, 0)): b.window(0, 1.3, .6, 1.8, True, glow=t == 0)
    N0, N1 = -9.0, Y - ap + .3; Ln = N1 - N0; cy = (N0 + N1) / 2
    with b.at((X, cy, 0)):  # nave and aisles
        b.box((0, 0, 0), (8.6, Ln, 4.0), 'stone'); b.box((0, 0, 3.6), (5.2, Ln, 4.0), 'plaster', ch=0); b.box((0, 0, 7.4), (5.5, Ln + .1, .26), 'cut')
        with b.at((0, 0, 0), 90): b.gable(Ln, 5.2, 2.2, 7.6, 'tile', .28, wall='plaster', beams=False)
        for q in (-1, 1): e, f = (Vector((q * 4.6, -q * (Ln / 2 + .15), 3.95)), Vector((q * 4.6, q * (Ln / 2 + .15), 3.95))); g, k = Vector((q * 2.6, q * (Ln / 2 + .15), 5.5)), Vector((q * 2.6, -q * (Ln / 2 + .15), 5.5)); b.tiles(e, f, g, k, 'tile'); [b.prism([(q * 4.3, 3.9), (q * 2.6, 3.9), (q * 2.6, 5.35)][::1 if q < 0 else -1], .4, 'stone', (0, s * (Ln / 2 - .2), 0)) for s in (-1, 1)]
        for s in (1, 3):
            with b.wall_frame(s, 4.3): row(b, 4, Ln - .6, lambda x, i: b.window(x, 1.2, .7, 1.9, True, glow=i % 2 == 0)); [buttress(b, x, 4.0) for x in (-Ln / 2 + .3, -Ln * .23, 0.0, Ln * .23)]
            with b.wall_frame(s, 2.6): row(b, 4, Ln - .6, lambda x, i: b.window(x, 5.85, .55, 1.15, True))
    with b.at((X, N0, 0)):  # striped west front
        b.box((0, 0, 0), (9.0, .8, 4.4), 'plaster', ch=0); b.box((0, 0, 4.3), (5.9, .8, 3.9), 'plaster', ch=0); b.prism([(-3.1, 8.1), (3.1, 8.1), (0, 10.7)], .8, 'plaster'); [b.beam((q * 3.35, -.08, 8.0), (0, -.08, 10.85), .3, 'cut', h=.24) for q in (-1, 1)]; [b.prism([(q * 4.5, 4.4), (q * 2.9, 4.4), (q * 2.9, 6.2)][::1 if q < 0 else -1], .8, 'plaster') for q in (-1, 1)]; [b.beam((q * 4.75, -.08, 4.35), (q * 2.9, -.08, 6.4), .3, 'cut', h=.22) for q in (-1, 1)]
        [b.box((0, -.43, z), (w, .05, .13), 'cut2', ch=0) for z, w in ((.9, 8.9), (1.7, 8.9), (2.5, 8.9), (3.3, 8.9), (5.0, 5.8), (5.8, 5.8), (6.6, 5.8), (7.4, 5.8))]; b.box((0, -.05, 4.15), (9.3, 1.0, .3), 'cut'); b.box((0, -.05, 7.95), (6.3, 1.0, .26), 'cut'); [b.box((x, -.35, 0), (.5, .5, 8.0 if abs(x) < 4 else 4.2), 'cut') for x in (-4.3, -2.85, 2.85, 4.3)]
        with b.at((0, -.42, 0)):
            b.door(0, 1.9, 3.3, True, double=True); [b.door(x, 1.0, 2.3, True) for x in (-3.55, 3.55)]; rose(b, 0, 6.25, 1.25); b.cyl((0, 0, 0), .001, .001, 'cut')
            with b.at((0, -.06, 9.2), (90, 0, 0)): b.torus((0, 0, 0), .42, .07, 'gold', seg=22, sec=5); b.cyl((0, 0, -.04), .4, .05, 'team', seg=22)
        [b.box((0, -.7 - i * .36, 0), (9.6 + i * .5, .42, .48 - i * .14), 'cut') for i in range(3)]; b.rod((0, 0, 10.7), (0, 0, 11.8), .05, 'gold'); b.rod((-.3, 0, 11.4), (.3, 0, 11.4), .045, 'gold')
        for q in (-1, 1): b.banner((q * 2.0, -.62, 7.5), .62, 2.2)
    with b.at((-6.6, -6.6, 0)):  # free-standing bell tower
        w = 3.3; b.box((0, 0, 0), (w + .5, w + .5, .7), 'cut2'); z = .7
        for i, hh in enumerate((4.6, 4.2, 3.8)): b.box((0, 0, z), (w, w, hh), 'stone' if i == 0 else 'plaster', ch=.03); b.box((0, 0, z + hh - .1), (w + .4, w + .4, .28), 'cut'); z += hh + .1
        for q in (-1, 1): [b.box((q * w / 2, s * w / 2, .6), (.55, .55, z - .7 + 4.4), 'cut') for s in (-1, 1)]
        for k in range(4):
            with b.wall_frame(k, w / 2): b.window(0, 2.2, .5, 1.5, True); [b.window(x, 6.6, .55, 1.9, True) for x in (-.55, .55)]; [b.window(x, 10.7, .55, 2.0, True) for x in (-.55, .55)]; [b.box((0, -.02, zz), (w - .5, .06, .1), 'cut2', ch=0) for zz in (6.0, 8.9, 10.2, 13.0)]
        b.box((0, 0, z), (1.2, 1.2, 4.2), 'eye', ch=0)
        for k in range(4):
            with b.wall_frame(k, w / 2 - .25, z): arcade(b, 2, w - .5, 4.0, .4, 'plaster', cap=False)
        b.lathe((1.0, -1.0, z + 1.3), [(.42, 0), (.36, .15), (.26, .5), (.2, .7), (.02, .8)], 'bronze', 14); b.box((0, 0, z + 3.9), (w + .5, w + .5, .32), 'cut')
        with b.at((0, 0, z + 4.2)): b.corbels(w + .3, w + .3, -.45); b.hip(w + .1, w + .1, 2.7, .05, 'tile', .3, 0); b.ball((0, 0, 2.85), .2, 'gold', 10, 7); b.rod((0, 0, 2.9), (0, 0, 3.9), .04, 'gold')
        with b.at((0, -w / 2, 0)): b.door(0, .95, 2.0, True)
    crew(b, 'bishop', (X + .9, -11.6, .06), -10); crew(b, 'villager_f', (4.7, -11.3, .06), 40); crew(b, 'villager_m', (-2.7, -11.2, .06), -30)
    for x, y in ((9.2, -6.0), (9.4, -2.2)): cypress(b, x, y, .85, 3.4)
    clutter(b, [('bush', 7.6, -8.6), ('bush', -4.0, -10.4), ('bush', 10.4, 2.0)])


# ------------------------------------------------------------------ town hall
@G('town_hall', 'Town Hall')
def _(A):
    b = A.part(); pad(b, 19, 13.5, 'cobble', .07)
    b.box((0, 0, 0), (9.6, 6.4, .7), 'cut2'); b.box((0, 0, .5), (9.2, 6, 5.6), 'stone'); b.box((0, 0, 3.15), (9.4, 6.2, .2), 'cut'); b.box((0, 0, 5.95), (9.6, 6.4, .26), 'cut'); b.gable(9.2, 6, 3.7, 6.15, 'slate', .3, wall='stone', beams=False)
    with b.at((1.0, -3.0, 0)):
        b.door(0, 1.7, 2.9, True, z=.35, double=True); [b.box((0, -.45 - i * .34, 0), (3.0 + i * .5, .4, .42 - i * .13), 'cut') for i in range(3)]; [b.window(x, 1.05, .85, 1.55, True, glow=x > 0) for x in (-1.85, 1.85, 3.1)]; [b.window(x, 3.75, .8, 1.7, True, glow=x in (-1.7, .1)) for x in (-1.7, .0, 1.7, 3.1)]
        b.box((0, -.75, 3.2), (2.6, 1.3, .16), 'cut'); [b.box((q * 1.1, -.55, 2.75), (.2, .9, .5), 'cut', taper_y=1.5) for q in (-1, 1)]; [b.lathe((-1.2 + i * .2, -1.32, 3.36), [(.05, 0), (.03, .1), (.06, .3), (.04, .6)], 'cut', 7) for i in range(13)]; b.box((0, -1.32, 3.95), (2.6, .16, .1), 'cut')
        b.banner((0, -1.45, 3.75), .9, 1.0)
    for x in (.0, 2.8):
        with b.at((x, -1.75, 6.9), 90): b.box((0, 0, -.3), (1.6, 1.2, 1.2), 'stone2'); b.gable(1.6, 1.2, .9, .9, 'slate', .16)
        with b.at((x, -2.55, 6.9)): b.window(0, -.02, .5, .7, glow=True)
    b.chimney(3.5, 1.2, 7.0, 3.6); b.chimney(-1.5, 1.4, 7.4, 3.0)
    with b.at((-5.3, -1.7, 0)):  # clock and bell tower
        w = 3.5; b.box((0, 0, 0), (w + .5, w + .5, .8), 'cut2'); b.box((0, 0, .7), (w, w, 11.6), 'stone'); [b.box((0, 0, z), (w + .24, w + .24, .2), 'cut') for z in (4.2, 7.6)]; [b.box((sx * w / 2, sy * w / 2, .7), (.5, .5, 11.4), 'cut') for sx in (-1, 1) for sy in (-1, 1)]
        for k in range(4):
            with b.wall_frame(k, w / 2):
                b.window(0, 5.1, .7, 1.6, True, glow=k == 0); k != 0 and b.window(0, 1.8, .6, 1.4, True)
                with b.at((0, -.05, 9.7), (90, 0, 0)):
                    b.cyl((0, 0, -.05), 1.18, .1, 'cut2', seg=32); b.cyl((0, 0, 0), 1.04, .1, 'white', seg=32); b.torus((0, 0, .1), 1.08, .08, 'gold', seg=32, sec=6); b.torus((0, 0, .11), .66, .018, 'gold', seg=28, sec=4)
                    for i in range(12): a = TAU * i / 12; b.beam((math.cos(a) * .74, math.sin(a) * .74, .115), (math.cos(a) * .95, math.sin(a) * .95, .115), .075 if i % 3 == 0 else .04, 'eye', h=.02, ch=0)
                    b.beam((0, 0, .15), (.42, .30, .15), .09, 'eye', h=.025, ch=0); b.beam((0, 0, .17), (-.30, .74, .17), .06, 'eye', h=.025, ch=0); b.cyl((0, 0, .1), .08, .1, 'gold', seg=12)
        with b.at((0, -w / 2, 0)): b.door(0, 1.1, 2.3, True, z=.1); b.banner((0, -.2, 4.05), .01, .01)
        b.corbels(w, w, 11.9); b.box((0, 0, 12.2), (w + .5, w + .5, .28), 'cut')
        with b.at((0, 0, 12.45)):  # belfry and spire
            b.box((0, 0, 0), (1.1, 1.1, 2.8), 'eye', ch=0)
            for k in range(4):
                with b.wall_frame(k, w / 2 - .3): arcade(b, 2, w - .7, 2.9, .4, 'stone', cap=False)
            b.lathe((.95, -.95, .75), [(.40, 0), (.34, .14), (.25, .48), (.18, .66), (.02, .75)], 'bronze', 14); b.box((0, 0, 2.85), (w + .3, w + .3, .26), 'cut'); [b.lathe((sx * w * .5, sy * w * .5, 3.1), [(.2, 0), (.2, .3), (.02, 1.0)], 'cut', 6) for sx in (-1, 1) for sy in (-1, 1)]
            b.hip(w - .3, w - .3, 5.6, 3.1, 'slate', .18, 0); b.ball((0, 0, 8.8), .17, 'gold', 10, 7); b.rod((0, 0, 8.8), (0, 0, 10.4), .05, 'brass'); b.flag((0, 0, 10.4), 1.6, .8)
    with b.at((6.7, -.7, 0)):  # half-timbered records wing
        b.box((0, 0, 0), (4.6, 5.6, 2.7), 'stone'); b.frame_walls(4.9, 5.9, 2.4, 2.7, .15, base_mat='timber')
        with b.at((0, 0, 0), 90): b.gable(5.9, 4.9, 2.7, 5.1, 'slate', .35)
        with b.at((0, -2.8, 0)): b.door(-1.0, 1.05, 2.1, True); b.window(.95, 1.0, .9, 1.1, glow=True)
        with b.at((0, -2.95, 0)): [b.window(x, 3.35, .75, 1.0, box=True, glow=x < 0) for x in (-1.2, 1.2)]; b.window(0, 5.5, .65, .8, glow=True)
        with b.wall_frame(1, 2.3): [b.window(x, 1.0, .75, 1.1) for x in (-1.5, .1, 1.6)]
        with b.wall_frame(1, 2.45): [b.window(x, 3.35, .75, 1.0, box=x == 0, glow=x > 1) for x in (-1.8, 0, 1.8)]
    crew(b, 'merchant', (1.9, -5.3, .06), 30); crew(b, 'scholar', (.7, -5.5, .06), -40, POINT); clutter(b, [('bush', -2.4, -3.9), ('bush', 4.0, -4.1), ('bush', 9.6, -3.0), ('barrel', 9.6, 1.0), ('crate', 9.7, .1)])
    lantern(b, -2.6, -4.7, 2.0); b.rod((-2.6, -4.7, 0), (-2.6, -4.7, 2.0), .05, 'iron')


# ------------------------------------------------------------------ glider platform
@G('glider_platform', 'Glider Platform (launch deck)')
def _(A):
    b = A.part(); pad(b, 13, 12.5, 'dirt', .05); r = b.r; H = 5.6
    def h(x, y): e = math.hypot(x / 5.2, (y - .8) / 4.5) + .14 * n2(x, y, .5, 6); m = 2.5 * (1 - sm(.55, 1.0, e)); t = m / .7; g = math.floor(t); return .7 * lerp(t, g + sm(.3, .8, t - g), .6) + .10 * n2(x, y, 2.2, 2) * min(1, m) + .03
    b.land(lambda u, v: Vector(((u - .5) * 12.4, (v - .5) * 11.6, h((u - .5) * 12.4, (v - .5) * 11.6))), 90, 84, lambda p, u, v: (.5 * min(1, 6 * min(u, 1 - u, v, 1 - v)), 0, 0))
    for i in range(20): a = r.uniform(0, TAU); q = r.uniform(.72, 1.0); x, y = math.cos(a) * 4.9 * q, .8 + math.sin(a) * 4.2 * q; b.blob((x, y, h(x, y) + .1), r.uniform(.35, .85), 'rock', .42, 2, 9, 6)
    xs, ys = (-3.5, 0, 3.5), (-3.0, 0, 3.2)
    for y in ys:
        for x in xs: s = 1.10; z0 = h(x * s, y * s) - .3; b.beam((x * s, y * s, z0), (x, y, H), .30, 'timber'); b.box((x * s, y * s, z0 + .1), (.7, .7, .35), 'cut2')
        b.beam((-4.0, y, H - .12), (4.0, y, H - .12), .3, 'timber')
        for x0, x1 in ((-3.5, 0), (0, 3.5)): b.beam((x0 * 1.05, y, 2.9), (x1 * 1.0, y, H - .4), .16, 'wood'); b.beam((x1 * 1.05, y, 2.9), (x0, y, H - .4), .16, 'wood')
        b.beam((-3.7, y, 2.9), (3.7, y, 2.9), .2, 'timber')
    for x in xs:
        b.beam((x, -4.2, H - .3), (x, 4.0, H - .3), .24, 'timber')
        for y0, y1 in ((-3.0, 0), (0, 3.2)): b.beam((x * 1.05, y0 * 1.04, 2.9), (x, y1, H - .5), .16, 'wood'); b.beam((x * 1.05, y1 * 1.04, 2.9), (x, y0, H - .5), .16, 'wood')
    for i in range(30): b.box((-4.35 + i * .3, -.05, H), (.28, 8.4 + r.uniform(-.12, .12), .12), 'plank', ch=.01, jit=.25)
    for i in range(9): b.box((0, -4.35 - i * .27, H + .02 + i * .035), (2.7, .25, .1), 'plank', jit=.25)  # launching ramp
    [b.beam((x, -3.0, H - 1.6), (x, -6.3, H + .22), .2, 'timber') for x in (-1.1, 1.1)]; [b.beam((x, -4.1, H - .05), (x, -6.7, H + .28), .16, 'timber') for x in (-1.25, 1.25)]
    F_ = [((-4.4, 4.05), (4.4, 4.05)), ((-4.4, -4.1), (-4.4, 4.05)), ((4.4, -4.1), (4.4, 1.6)), ((-4.4, -4.15), (-1.6, -4.15)), ((1.6, -4.15), (4.4, -4.15))]
    for p, q in F_:
        p, q = Vector((*p, H + .1)), Vector((*q, H + .1)); n = max(2, round((q - p).length / 1.3)); up = Vector((0, 0, 1)); [b.box(p.lerp(q, i / n), (.13, .13, 1.05), 'timber') for i in range(n + 1)]; b.beam(p + up * 1.02, q + up * 1.02, .13, 'wood', h=.09); b.beam(p + up * .55, q + up * .55, .07, 'plank')
        for i in range(n): b.beam(p.lerp(q, i / n) + up * .1, p.lerp(q, (i + 1) / n) + up * .95, .05, 'plank')
    n = 21  # stair down the open east side
    for i in range(n): t = i / (n - 1); b.box((5.0, 2.9 - i * .30, lerp(H, .22, t)), (1.0, .32, .08), 'plank', jit=.2)
    [b.beam((x, 3.0, H), (x, -3.2, .1), .14, 'timber', h=.26) for x in (4.5, 5.5)]; b.beam((5.5, 3.0, H + 1), (5.5, -3.2, 1.1), .08, 'wood'); [b.beam((5.5, lerp(3, -3.2, t), lerp(H, .1, t)), (5.5, lerp(3, -3.2, t), lerp(H + 1, 1.1, t)), .07, 'wood') for t in (0, .25, .5, .75, 1)]; [b.beam((x, .6, h(x, .6) - .1), (x, .6, 3.5), .16, 'timber') for x in (4.5, 5.5)]; b.box((5.0, 3.35, H), (1.1, .9, .12), 'plank')
    with b.at((0, -.6, H + .12)):  # cradle on greased rails
        [b.beam((x, -3.5, .1), (x, 2.6, .1), .14, 'wood') for x in (-.55, .55)]; [b.beam((-.7, y, .24), (.7, y, .24), .13, 'timber') for y in (-.9, .9)]
        for y in (-.9, .9): [b.beam((q * .6, y, .26), (q * .16, y, 1.2), .1, 'timber') for q in (-1, 1)]
        b.beam((0, -1.1, .34), (0, 1.3, .34), .12, 'timber')
        with b.at((0, .1, 1.28), (4, 0, 0), .98): REG['glider']['fn'](Into(b)); b.ao = True
    b.rod((-4.4, 4.05, H), (-4.4, 4.05, H + 4.2), .07, 'wood'); b.flag((-4.4, 4.05, H + 4.2), 1.8, .95); b.banner((-2.9, -4.35, H - .15), 1.0, 2.1); b.banner((2.9, -4.35, H - .15), 1.0, 2.1)
    b.gear((-3.4, 2.7, H + .85), .5, .12, 12, 'wood', (0, 90, 0)); b.box((-3.4, 2.7, H + .1), (.5, .9, .5), 'wood'); b.rod((-3.9, 2.7, H + .85), (-2.7, 2.7, H + .85), .12, 'rope')
    crew(b, 'builder', (1.7, 2.2, H + .12), 40, HAUL); crew(b, 'scholar', (2.9, -2.9, H + .12), 60, POINT); b.crate((3.6, 3.2, H + .12), .6, 10); b.barrel((2.7, 3.4, H + .12))
    clutter(b, [('planks', -4.6, -4.9), ('barrel', 3.4, -5.2), ('crate', 4.2, -5.0), ('bush', -5.4, 3)])


# ------------------------------------------------------------------ watermill workshop
@G('workshop_mill', 'Watermill Workshop')
def _(A):
    b = A.part(); pad(b, 18, 14, 'dirt', .06); q0 = .85
    b.box((-1.9, .3, 0), (10.6, 7.8, q0), 'stone'); b.box((-1.9, .3, q0 - .04), (10.8, 8.0, .14), 'cut2'); [b.box((-1.0, -3.75 - i * .34, 0), (2.8, .4, .62 - i * .24), 'cut') for i in range(3)]
    for x in (3.55, 7.15): b.box((x, 0, 0), (.6, 12.6, .75), 'stone2'); b.box((x, 0, .72), (.76, 12.7, .12), 'cut')
    w = A.part('water'); w.ao = False; w.pool(lambda u, v: (3.8 + u * 3.1, -6.6 + v * 13.0, .32), 24, 80, lambda x, y: .9 * min(1, 1.1 * min(x - 3.75, 6.95 - x) + .12), .05)
    with b.at((-1.3, .7, q0 + .08)):  # open post-and-truss hall
        W, Dp, H = 8.2, 5.8, 4.3
        b.box((0, 0, 0), (W, Dp, .06), 'plank', ch=0)
        for x in (-4, -1.35, 1.35, 4):
            for y in (-2.8, 2.8): b.box((x, y, 0), (.42, .42, .4), 'cut2'); b.box((x, y, .3), (.3, .3, H - .3), 'timber'); [b.beam((x, y, H - 1.1), (x + s * .95, y, H - .1), .16, 'timber') for s in (-1, 1) if abs(x + s * .95) < 4.1]
            b.beam((x, -2.8, H + .05), (x, 2.8, H + .05), .26, 'timber'); b.beam((x, 0, H), (x, 0, H + 2.3), .2, 'timber')
        for y in (-2.8, 2.8): b.beam((-4.25, y, H), (4.25, y, H), .3, 'timber')
        b.gable(W, Dp, 2.7, H + .1, 'tile', .45, gables=False)
        for q in (-1, 1): b.prism([(-2.75, 0), (2.75, 0), (0, 2.45)], .1, 'plank', (q * 3.95, 0, H + .15), (0, 0, 90)); [b.beam((q * 4.02, y, H + .2), (q * 4.02, y, H + 2.55 - abs(y) * .9), .08, 'timber') for y in (-1.8, -.9, 0, .9, 1.8)]
        b.box((0, 2.7, 0), (W, .16, H), 'plank', ch=0); b.box((-3.95, .8, 0), (.16, 3.6, H), 'plank', ch=0)
        # drive: wheel shaft, face gear, lantern, then a brass train at the front
        zs = 2.0; b.rod((-.2, -.2, zs), (5.0, -.2, zs), .14, 'iron'); [b.box((x, -.2, 0), (.34, .5, zs - .1), 'timber') for x in (3.55, -.1)]
        b.gear((2.5, -.2, zs), 1.45, .24, 26, 'wood', (0, 90, 0)); b.gear((1.55, -.2, zs + 1.25), .55, .5, 11, 'brass'); b.rod((1.55, -.2, .1), (1.55, -.2, H), .1, 'wood'); b.gear((1.55, -.2, .75), 1.05, .16, 22, 'wood')
        b.gear((-.5, -2.35, 2.05), 1.12, .2, 24, 'brass', (90, 0, 0)); b.gear((-2.08, -2.38, 2.5), .56, .18, 13, 'wood', (90, 0, 0)); b.gear((.78, -2.38, 3.0), .5, .18, 12, 'brass', (90, 0, 0)); [b.rod((x, -2.75, z), (x, -.2, z), .08, 'iron') for x, z in ((-.5, 2.05), (-2.08, 2.5), (.78, 3.0))]; b.beam((-2.9, -2.1, 3.0), (-2.9, -2.1, 0), .22, 'timber'); b.beam((-3.0, -2.1, 2.5), (1.4, -2.1, 2.5), .2, 'timber'); b.box((-.5, -2.1, .06), (.4, .4, 1.9), 'timber')
        b.box((-2.6, -.6, .06), (1.7, .9, .85), 'plank'); b.box((-2.6, -.6, .9), (.8, .5, .3), 'iron'); b.gear((-3.0, 1.5, .95), .45, .12, 11, 'brass', (70, 0, 20)); [b.box((-2.2 + i * .5, 2.55, 1.3), (.10, .06, .9), 'steel' if i % 2 else 'wood', ch=.01) for i in range(6)]
        crew(b, 'smith', (-1.55, -1.1, .06), -70, HAUL); crew(b, 'builder', (3.05, -1.75, .06), 150, HAUL)
        b.banner((-2.7, -3.05, H - .25), .85, 1.75)
    wx, wy, wz, R = 5.35, -.0 + .5, 2.93, 2.55
    waterwheel(A, wx, wy, wz, R, 1.35); b.box((3.62, wy, .8), (.5, .7, wz - .95), 'cut'); b.box((7.1, wy, .8), (.5, .7, wz - .95), 'cut'); b.rod((6.2, wy, wz), (7.3, wy, wz), .13, 'iron')
    fz = wz + R + .18  # flume over the wheel
    for x in (4.72, 5.98): b.box((x, 3.55, fz - .02), (.1, 5.7, .5), 'plank')
    b.box((wx, 3.55, fz - .08), (1.3, 5.7, .1), 'wood'); [b.beam((wx - .75, y, fz - .16), (wx + .75, y, fz - .16), .16, 'timber') for y in (1.2, 3.4, 6.0)]
    for y in (3.5, 6.0): [b.beam((x + s * .28, y, .2), (x, y, fz - .1), .2, 'timber') for x, s in ((4.65, -1), (6.05, 1))]; b.beam((4.45, y, 2.4), (6.25, y, 2.4), .14, 'timber'); b.beam((4.45, y, 2.4), (6.05, y, fz - .4), .12, 'wood')
    w.pool(lambda u, v: (4.78 + u * 1.14, .72 + v * 5.6, fz + .26), 10, 40, lambda x, y: .75, .035)
    def fall(u, v, o): a = .20 + v * 1.55; k = R + .24 + .16 * v + o + .03 * math.sin(u * 23 + v * 6); return Vector((wx + (u - .5) * 1.12 * (1 + .12 * v), wy - math.sin(a) * k, wz + math.cos(a) * k)) if v < .8 else Vector((wx + (u - .5) * 1.25, wy - math.sin(1.44) * (R + .37) - o - .05 * (v - .8), lerp(wz + math.cos(1.44) * (R + .37), .34, (v - .8) / .2)))
    curtainfall(w, fall, 26, 24); w.surf(lambda u, v: (4.8 + u * 1.1, .74 - v * .78, fz + .27 - .06 * v * v), 8, 4, 'wake2'); froth(w, [(wx, wy - R - .45, .34, 1.15, 90), (wx + .3, wy - R - 1.6, .33, 1.0, 34)])
    treadcrane(b, (-5.0, -5.0, .06), 4.7, 2.8, -12, drop=2.3); planboard(b, 1.7, -5.0, .06, 22, 1.05); crew(b, 'scholar', (.65, -5.5, .06), 150, POINT); crew(b, 'builder', (2.9, -5.5, .06), 215); crew(b, 'builder', (-2.9, -5.9, .06), 170, HAUL)
    clutter(b, [('stones', -7.4, -2.6), ('stones', -7.6, -1.4), ('planks', -7.5, 1.4), ('barrel', 8.0, -2.4), ('crate', 8.0, -1.4), ('bush', 8.2, 3.0)]); b.box((-1.5, -6.3, .05), (.9, .65, .5), 'cut', rot=(0, 0, 14)); b.crate((2.7, -2.9, q0 + .1), .6, 12)


# ------------------------------------------------------------------ guildhall being raised
@G('guildhall_site', 'Guildhall Under Construction')
def _(A):
    b = A.part(); pad(b, 20, 16, 'dirt', .06); W, Dp, h1, h2 = 12.4, 7.2, 3.7, 7.9; F = -Dp / 2; r = b.r
    b.box((0, 0, 0), (W + .5, Dp + .5, .3), 'cut2'); b.box((0, .8, .2), (W, Dp - 1.6, h1), 'stone'); b.box((0, .0, h1), (W + .2, Dp + .2, .24), 'cut')
    with b.at((0, F + .3, .25)): arcade(b, 5, W - .5, h1 - .3, .6)
    with b.at((0, F + 1.6, .2)): b.door(0, 1.5, 2.7, True, double=True); [b.window(x, .8, .8, 1.5, True, glow=x > 0) for x in (-4.8, -2.4, 2.4, 4.8)]
    b.box((0, 0, h1 + .2), (W, Dp, h2 - h1 - .2), 'stone'); [b.box((x, y, h1 + .2), (.6, .6, h2 - h1 + .1), 'cut') for x in (-W / 2, W / 2) for y in (F, -F)]
    for i in range(22):  # toothed, unfinished wall head on the right
        x = 1.6 + i * .22; b.box((x, F + .3, h2), (.36, .55, .24 * r.randrange(0, 4) + .02), r.choice(['cut', 'cut2']), jit=.2)
    with b.at((0, F, 0)): gothic(b, 0, h1 + .75, 2.5, 3.2); [b.window(x, h1 + 1.0, .95, 2.2, True) for x in (-4.6, -2.7, 2.7, 4.6)]
    with b.wall_frame(1, W / 2): gothic(b, 0, h1 + .9, 1.7, 2.6); [b.window(x, h1 + 1.0, .8, 2.0, True) for x in (-2.3, 2.3)]; [b.window(x, 1.0, .8, 1.6, True) for x in (-1.2, .8, 2.6)]
    b.box((0, 0, h2), (W + .3, Dp + .3, .2), 'cut'); rh = 4.0; z0 = h2 + .2; X = lambda i: -5.9 + i * 1.18
    for y in (F + .2, -F - .2): b.beam((-W / 2 - .2, y, z0 + .12), (W / 2 + .2, y, z0 + .12), .28, 'fresh')
    for i in range(11):  # king-post trusses
        x = X(i); m = 'fresh' if i > 3 else 'plank'; [b.beam((x, s * (Dp / 2 + .35), z0 - .08), (x, 0, z0 + rh), .2, m, h=.24) for s in (-1, 1)]
        if i % 2 == 0: b.beam((x, F + .1, z0 + .3), (x, -F - .1, z0 + .3), .24, m); b.beam((x, 0, z0 + .3), (x, 0, z0 + rh), .2, m); [b.beam((x, 0, z0 + .7), (x, s * 1.9, z0 + rh * .48), .16, m) for s in (-1, 1)]; b.beam((x, -1.25, z0 + rh * .65), (x, 1.25, z0 + rh * .65), .16, m)
    b.beam((-6.2, 0, z0 + rh + .06), (6.2, 0, z0 + rh + .06), .22, 'fresh')
    for t in (.33, .66): [b.beam((-6.1, s * lerp(Dp / 2, 0, t), z0 + rh * t + .17), (6.1, s * lerp(Dp / 2, 0, t), z0 + rh * t + .17), .14, 'fresh') for s in (-1, 1)]
    for i in range(9): t = .05 + i * .1; b.beam((-6.2, lerp(F - .3, 0, t), z0 + rh * t + .16), (.6 - i * .22, lerp(F - .3, 0, t), z0 + rh * t + .16), .07, 'plank', ch=0)
    e = Dp / 2 + .5; ze = z0 - .12; b.tiles((-6.4, -e, ze + .2), (-1.6, -e, ze + .2), (-2.6, 0, z0 + rh + .22), (-6.4, 0, z0 + rh + .22), 'tile'); b.tiles((-1.6, e, ze + .2), (-6.4, e, ze + .2), (-6.4, 0, z0 + rh + .22), (-2.6, 0, z0 + rh + .22), 'tile')
    b.prism([(-3.4, 0), (3.4, 0), (0, rh - .2)], .16, 'plaster', (-5.95, 0, z0 + .05), (0, 0, 90))
    with b.at((4.0, F - .1, 0)): scaffold(b, 4.4, 8.4, -1.25, 2.1, 1.1)
    with b.at((-4.6, F - .1, 0)): scaffold(b, 3.2, 6.4, -1.25, 2.1, 1.1)
    with b.wall_frame(1, W / 2 + .15): scaffold(b, 6.6, 8.4, -1.25, 2.1, 1.1)
    ladder(b, (2.3, F - 2.1, .05), (2.5, F - 1.3, 2.7)); ladder(b, (5.0, F - 1.15, 2.2), (5.3, F - .75, 4.9)); ladder(b, (3.0, F - 1.15, 4.3), (3.3, F - .75, 7.0)); ladder(b, (W / 2 + 2.3, 1.0, .05), (W / 2 + 1.5, 1.0, 2.8))
    treadcrane(b, (-6.6, -6.2, .06), 6.4, 3.4, 20, 'beam', 5.4)
    crew(b, 'builder', (3.2, F - .75, 4.38), 175, HAUL); crew(b, 'builder', (5.4, F - .8, 6.48), 20); crew(b, 'builder', (W / 2 + .85, -1.8, 4.38), -90, HAUL); crew(b, 'builder', (-4.4, F - .8, 4.38), 160, HAUL); crew(b, 'builder', (-.9, -6.9, .06), -40, HAUL); planboard(b, 1.5, -6.7, .06, 14, 1.1); crew(b, 'scholar', (2.8, -7.0, .06), 200, POINT)
    b.stones((4.6, -6.7, .05), 3, .5, 8); b.stones((6.3, -6.3, .05), 2, .5, -10); b.logs((8.6, -4.0, .05), 4, 3.4, .16, 84); b.planks((-2.6, -6.3, .05), 5, 2.6, 10); [b.beam((-2.7 + i * .3, -7.3, .16), (-2.3 + i * .3, -5.4, .16), .2, 'fresh') for i in range(3)]; b.box((7.4, -6.9, .05), (1.2, .8, .3), 'wood'); b.box((7.4, -6.9, .28), (1.0, .6, .1), 'plaster'); clutter(b, [('barrel', 8.7, -6.6), ('sack', 8.3, -5.9), ('sack', 7.9, -5.7), ('barrel', -8.7, -2.0), ('stones', -8.6, .2)])
    b.stones((4.3, F - .75, 6.42), 2, .24); b.crate((W / 2 + .85, 1.8, 4.4), .5, 5); b.banner((-1.95, F - .35, h1 + 3.7), .62, 2.2); b.banner((1.95, F - .35, h1 + 3.7), .62, 2.2)


# ------------------------------------------------------------------ siege and transport
@G('repeating_ballista', 'Repeating Ballista', 'siege')
def _(A):
    b = A.part(); w, l = 1.25, 3.0
    for q in (-1, 1): b.beam((q * w / 2, -1.35, .82), (q * w / 2, 1.75, .82), .16, 'timber', h=.24); b.beam((q * w / 2, 1.0, .85), (q * .3, 3.0, .24), .14, 'timber')
    [b.beam((-w / 2, y, .82), (w / 2, y, .82), .15, 'wood') for y in (-1.25, -.3, .7, 1.65)]; axle(b, 1.75, -.55, .74); b.box((0, .2, .92), (1.1, 2.6, .06), 'plank'); b.beam((-.3, 2.95, .25), (.3, 2.95, .25), .12, 'wood'); wheels(A, [-.92, .92], [-.55], .74, .15, 48, 12)
    b.lathe((0, -.25, .95), [(.44, 0), (.44, .1), (.3, .14), (.26, .42), (.36, .5)], 'wood', 16); b.torus((0, -.25, 1.02), .44, .03, 'iron', seg=20, sec=5)
    with b.at((0, -.25, 1.36), (-9, 0, 0)):
        bow_engine(b, 1.2)
        with b.at((0, 0, .76)):  # stepped magazine: three tiers of five bolts
            [b.box((q * .47, -.15, 0), (.07, 1.9, .74), 'plank') for q in (-1, 1)]; [b.box((q * .47, y, -.06), (.10, .08, .86), 'iron', ch=0) for q in (-1, 1) for y in (-.95, .6)]
            for j in range(3):
                z = .06 + j * .25; b.box((0, -.15, z - .05), (.9, 1.9, .035), 'wood')
                for i in range(5): x = -.34 + i * .17; y0 = -1.28 + j * .10; b.rod((x, .55, z + .045), (x, y0, z + .045), .026, 'fresh', seg=6); b.lathe((x, y0 + .02, z + .045), [(.045, 0), (.03, .1), (.002, .26)], 'steel', 6, rot=(90, 0, 0)); [b.box((x, .48, z + .045 + s * .04), (.012, .2, .05), 'red', ch=0, center=True) for s in (-1, 1)]
            b.box((0, .1, .74), (1.02, .8, .06), 'plank'); b.beam((0, .2, .78), (0, .2, 1.0), .05, 'iron')
        for q in (-1, 1): b.wheel((q * .55, 1.18, .46), .34, .07, 6, 'wood'); b.rod((q * .60, 1.18, .74), (q * .78, 1.18, .74), .026, 'plank')
        b.rod((-.6, 1.18, .46), (.6, 1.18, .46), .05, 'iron'); [b.gear((q * .30, 1.18, .46), .17, .06, 9, 'brass', (0, 90, 0)) for q in (-1, 1)]
    for q in (-1, 1): b.box((q * .70, .35, .78), (.05, 1.3, .52), 'team', ch=.01); b.sigil((q * .735, .35, 1.04), .4, 'white', (0, 0, q * 90), .02)
    crew(b, 'builder', (1.15, .95, 0), 75, HAUL); crew(b, 'smith', (-1.2, 1.35, 0), -60, HAUL)
    b.crate((1.75, -.6 + 2.9, 0), .62, 14); [b.rod((1.55 + i * .1, 2.0, .62), (1.62 + i * .1, 2.0 + .75, .70), .024, 'fresh', seg=5) for i in range(5)]


@G('royal_wagon', 'Royal Wagon', 'siege')
def _(A):
    b = A.part(); W, L, z = 1.5, 3.9, .98
    [b.beam((q * .5, -L / 2, z - .14), (q * .5, L / 2, z - .14), .13, 'timber', h=.18) for q in (-1, 1)]; [axle(b, 2.0, y, y_) for y, y_ in ((-1.35, .56), (1.3, .68))]; [b.box((0, y, h), (1.15, .2, z - h - .08), 'timber') for y, h in ((-1.35, .56), (1.3, .68))]; b.box((0, 0, z), (W, L, .08), 'plank')
    for q in (-1, 1): [b.beam((q * W / 2, -L / 2, z + .14 + i * .19), (q * (W / 2 + .1), L / 2, z + .14 + i * .19), .05, 'plank', h=.17) for i in range(3)]; [b.beam((q * W / 2, y, z), (q * (W / 2 + .06), y, z + .74), .08, 'timber') for y in (-1.9, -.65, .65, 1.9)]; b.beam((q * (W / 2 + .03), -L / 2, z + .68), (q * (W / 2 + .1), L / 2, z + .68), .07, 'gold', h=.05)
    b.box((0, L / 2, z), (W, .07, .72), 'plank'); b.box((0, -L / 2, z), (W, .07, .62), 'plank'); b.box((0, -L / 2 - .32, z + .52), (1.3, .5, .08), 'wood'); b.box((0, -L / 2 - .5, z - .1), (1.2, .5, .06), 'plank', rot=(16, 0, 0)); [b.beam((q * .55, -L / 2, z + .1), (q * .55, -L / 2 - .5, z + .52), .07, 'wood') for q in (-1, 1)]
    def cov(u, v, o=0): a = math.pi * u; f = .035 * abs(math.sin(v * math.pi * 5)) + .02 * math.sin(u * 17 + v * 5) * math.sin(math.pi * u); return Vector((math.cos(a) * (.88 - f + o), (v - .5) * (L + .25) * (1 + .05 * math.sin(a)), z + .66 + max(0, math.sin(a)) ** .85 * (1.42 - f + o)))
    b.surf(cov, 30, 40, 'canvas'); [b.tube([cov(i / 14, v, .02) for i in range(15)], .028, 'wood', 6) for v in (0, 1)]; b.surf(lambda u, v: cov(.04 + .92 * u, .015 + v * .02 - .0, -.06), 14, 1, 'darkcloth')
    b.surf(lambda u, v: cov(u, .22 + v * .56, .035), 30, 20, 'team'); [b.tube([cov(i / 20, v, .05) for i in range(21)], .024, 'gold', 5) for v in (.22, .78)]
    for q in (-1, 1): u = .20 if q > 0 else .80; p = cov(u, .5, .10); b.sigil(p, .92, 'white', (Matrix.Rotation(D(q * 90), 4, 'Z') @ Matrix.Rotation(D(-26), 4, 'X')), .03); [b.lathe(cov(0 if q > 0 else 1, .24 + i * .065, .05) + Vector((0, 0, -.13)), [(.028, 0), (.018, .13)], 'gold', 6) for i in range(9)]
    for q in (-1, 1): b.rod((q * .8, L / 2 + .02, z + .6), (q * .8, L / 2 + .02, z + 2.5), .03, 'wood'); b.flag((q * .8, L / 2 + .02, z + 2.5), .55, .32)
    wheels(A, [-1.0, 1.0], [-1.35], .56, .13, 48, 10)
    for x in (-1.0, 1.0): s = A.part('rear_' + ('L' if x > 0 else 'R'), (x, 1.3, .68)); s.ao = False; s.wheel((0, 0, 0), .68, .13, 12); s.anim = spin('X', 58)
    b.beam((0, -1.6, .72), (0, -5.0, .92), .10, 'wood'); b.beam((-.85, -2.45, .80), (.85, -2.45, .80), .09, 'wood'); b.beam((-.6, -4.95, .95), (.6, -4.95, .95), .06, 'wood')
    for q in (-1, 1):
        with b.at((q * .58, -3.75, 0)): horse(b, 'horse2' if q > 0 else 'horse', 'team')
        with b.at((q * .58, -4.42, 1.18), (68, 0, 0)): b.torus((0, 0, 0), .30, .055, 'leather', seg=18, sec=6)
        for s in (-1, 1): b.tube([(q * .58 + s * .29, -4.40, 1.08), (q * .58 + s * .32, -3.6, .98), (q * .58 + s * .24, -2.45, .82)], .018, 'darkleather', 5)
        b.tube([(q * .58, -4.75, 1.62), (q * .42, -3.5, 1.72), (q * .16, -2.62, 1.62)], .010, 'darkleather', 4)
    crew(b, 'caravan_driver', (0, -L / 2 - .30, z + .14), 0, SIT); b.ao = True


# ------------------------------------------------------------------ props
@G('brazier', 'Iron Basket Brazier', 'props')
def _(A):
    b = A.part(); [b.tube([(math.cos(a) * .36, math.sin(a) * .36, 0), (math.cos(a) * .10, math.sin(a) * .10, .5), (math.cos(a) * .05, math.sin(a) * .05, 1.2)], .024, 'iron', 6) for a in [TAU * i / 3 + .5 for i in range(3)]]; b.torus((0, 0, .3), .20, .014, 'iron', seg=16, sec=4); b.rod((0, 0, .45), (0, 0, 1.3), .034, 'iron')
    P = [(.10, 1.26), (.24, 1.36), (.31, 1.58), (.34, 1.86)]; [b.tube([(math.cos(a) * q, math.sin(a) * q, z) for q, z in P] + [(math.cos(a) * .40, math.sin(a) * .40, 1.94)], .016, 'iron', 5) for a in [TAU * i / 10 for i in range(10)]]; [b.torus((0, 0, z), q, .018, 'iron', seg=20, sec=5) for q, z in P[1:]]; b.lathe((0, 0, 1.26), [(.02, 0), (.12, .02), (.22, .1)], 'iron', 12)
    for i in range(34): a, q = b.r.uniform(0, TAU), .24 * math.sqrt(b.r.random()); b.blob((math.cos(a) * q, math.sin(a) * q, 1.46 + b.r.uniform(0, .24)), b.r.uniform(.045, .085), b.r.choice(['char', 'char', 'ember']), .4, 4, 6, 4)
    [b.rod((math.cos(a) * .2, math.sin(a) * .2, 1.5), (math.cos(a + 2.6) * .12, math.sin(a + 2.6) * .12, 1.95), .032, 'char', seg=6) for a in (0, 2, 4)]; 
    for i in range(15): a, q = b.r.uniform(0, TAU), .17 * math.sqrt(b.r.random()); k = b.r.uniform(.35, .78) * (1.15 - q * 3); x, y, t = math.cos(a) * q, math.sin(a) * q, b.r.uniform(-.06, .06); b.tube([(x, y, 1.6), (x + t, y, 1.6 + k * .3), (x - t * .5, y + t, 1.6 + k * .66), (x + t * .4, y, 1.6 + k)], [.035, .058, .032, .003], 'ember' if i % 4 else 'glow', 6)


def standard(b, H, w, L, mat='navy', trim='gold'):
    """Tall banner on a pole; returns the cloth front plane mapping."""
    b.lathe((0, .06, 0), [(.24, 0), (.24, .08), (.11, .16), (.09, .3)], 'cut2', 10, smooth=False); b.rod((0, .06, 0), (0, .06, H), .05, 'wood', .04, 9); b.rod((-w * .58, 0, H - .28), (w * .58, 0, H - .28), .032, 'brass', seg=8); [b.ball((q * w * .60, 0, H - .28), .055, 'gold', 9, 7) for q in (-1, 1)]; b.lathe((0, .06, H), [(.05, 0), (.08, .05), (.03, .10), (.075, .20), (.002, .48)], 'gold', 8)
    top = H - .30
    def fn(u, v, o=0): tail = .16 * L * abs(u - .5) * 2; return Vector(((u - .5) * w * (1 - .03 * math.sin(v * 5)), -.05 - o - .035 * math.sin(v * 7 + u * 2) * v - .025 * math.sin(u * 11) * v, top - v * (L - .16 * L + tail)))
    b.surf(fn, 18, 26, mat); b.surf(lambda u, v: fn(u, v, -.012), 18, 26, mat)
    for u in (.035, .965): b.tube([fn(u, i / 20, .008) for i in range(21)], .02, trim, 5, sy=.6)
    b.tube([fn(i / 12, .992, .008) for i in range(13)], .022, trim, 5); b.tube([fn(i / 12, .045, .008) for i in range(13)], .016, trim, 5); [b.lathe(fn(u, 1) + Vector((0, 0, -.13)), [(.03, 0), (.016, .13)], trim, 6) for u in (0, .25, .5, .75, 1)]; [b.torus((x * w, 0, H - .29), .045, .012, 'brass', (0, 90, 0), 10, 4) for x in (-.4, -.2, 0, .2, .4)]
    return top


@G('sun_banner', 'Sunrise Banner', 'props')
def _(A):
    b = A.part(); H, w, L = 5.4, 1.25, 3.5; top = standard(b, H, w, L); y, z = -.115, top - L * .56
    b.prism([(math.cos(a) * .27, math.sin(a) * .27) for a in [math.pi * i / 16 for i in range(17)]], .03, 'gold', (0, y, z), jit=0)
    for i in range(9):
        a = math.pi * (i + .5) / 9; r0, r1, hw = .33, .60 if i % 2 == 0 else .48, .075; c, s = math.cos(a), math.sin(a); b.prism([(c * r0 + s * hw * .6, s * r0 - c * hw * .6), (c * r1, s * r1), (c * r0 - s * hw * .6, s * r0 + c * hw * .6)], .03, 'gold', (0, y, z), jit=0)
    [b.box((0, y, z - .09 - i * .12), (.98 - i * .22, .03, .045), 'gold', ch=0) for i in range(3)]


@G('compass_banner', 'Architects\' Banner', 'props')
def _(A):
    b = A.part(); H, w, L = 4.6, 1.15, 2.9; top = standard(b, H, w, L, 'darkcloth'); y, z = -.115, top - L * .20
    with b.at((0, y, z)):
        for q in (-1, 1): b.prism([(q * .02, -.02), (q * .09, -.05), (q * .345, -.93), (q * .37, -1.08), (q * .305, -.95)][::1 if q > 0 else -1][::-1], .03, 'gold', jit=0)
        b.torus((0, 0, .02), .085, .028, 'gold', (90, 0, 0), 18, 6); b.box((0, 0, .11), (.045, .03, .16), 'gold', ch=0); b.tube([(math.cos(a) * .47, 0, -.10 + math.sin(a) * .47) for a in [math.pi * (1.27 + .46 * i / 12) for i in range(13)]], .02, 'gold', 5); [b.ball((x, 0, -1.28), .03, 'gold', 7, 5) for x in (-.14, 0, .14)]


# ------------------------------------------------------------------ river barge
@G('cargo_barge', 'Cargo Barge', 'naval')
def _(A):
    b = A.part(); L, W = 9.6, 3.3; wd, ra, dz = hull(b, L, W, .62, .42, sheer=.20, stern=.86, band='timber')
    for j, n in enumerate((5, 4, 3)):
        for i in range(n): x = (i - (n - 1) / 2) * .42; z = .52 + j * .36; b.rod((x, -3.2 + b.r.uniform(-.2, .2), z), (x, -.2 + b.r.uniform(-.2, .2), z), .20, 'bark', .18, 11); [b.cyl((x, 0, 0), .001, .001, 'bark')]; b.lathe((x, -3.42, z), [(.155, 0), (.150, .012)], 'cutwood', 11, rot=(90, 0, 0))
    [b.tube([(q * 1.15, y, .5), (q * .98, y, .95), (q * .60, y, 1.44), (0, y, 1.52)], .025, 'rope', 5) for q in (-1, 1) for y in (-2.5, -.9)]; [b.beam((q * 1.2, y, .4), (q * 1.2, y, 1.05), .1, 'timber') for q in (-1, 1) for y in (-2.9, -1.7, -.5)]
    b.rod((0, .75, .3), (0, .75, 6.4), .12, 'wood', .07, 10); b.ball((0, .75, 6.45), .1, 'gold', 8, 6); b.flag((0, .75, 6.4), 1.1, .5); sail(b, .72, 6.0, 3.7, 3.4); b.rod((-1.75, .68, 6.0), (1.75, .68, 6.0), .065, 'wood'); [b.rod((q * 1.45, 1.6, .7), (0, .75, 5.8), .017, 'rope', seg=4) for q in (-1, 1)]; [b.rod((q * 1.7, .5, 2.7), (q * 1.35, 2.6, .8), .014, 'rope', seg=4) for q in (-1, 1)]
    b.crate((-.75, 1.7, .45), .72, 6); b.crate((-.05, 1.85, .45), .62, 24); b.barrel((.85, 1.6, .45)); b.barrel((.95, 2.3, .45)); b.sack((-.8, 2.5, .45), .3, 20); b.sack((-.35, 2.6, .45), .28, 70); coil(b, .5, 2.9, .45, .22)
    b.tube([(.25, 3.7, 1.55), (.1, 4.8, 1.0), (-.1, 6.0, -.1)], [.045, .055, .05], 'wood', 7); b.box((-.12, 6.1, -.25), (.08, .7, .45), 'plank', center=True)
    crew(b, 'sailor', (.1, 3.35, .46), 180 + 20, HAUL); crew(b, 'fisherman', (1.12, -3.35 + .1, .46), 70, HAUL); b.rod((1.55, -3.9, 2.4), (2.1, -1.4, -.5), .034, 'plank', seg=6)
    wake(A, L, W)


# ------------------------------------------------------------------ bridge
@G('arched_bridge', 'Arched Stone Bridge', 'walls')
def _(A):
    b = A.part(); L, w = 13.6, 3.3; b.plain = True; spans = ((0, 2.45, 1.45), (-4.35, 1.3, .92), (4.35, 1.3, .92))
    deck = lambda x: 2.0 - (abs(x) / (L / 2)) ** 2.5 * 1.84
    def lo(x):
        for c, R, H in spans:
            if abs(x - c) < R: return H * math.sqrt(max(0, 1 - ((x - c) / R) ** 2))
        return -.3
    n = 68
    for sy in (-1, 1):
        y = sy * w / 2
        for i in range(n): x0, x1 = -L / 2 + L * i / n, -L / 2 + L * (i + 1) / n; m = (x0 + x1) / 2; lo0, lo1 = (lo(x0 + 1e-4), lo(x1 - 1e-4)) if lo(m) > -.2 else (-.3, -.3); b.prism([(x0, min(lo0, deck(x0) - .1)), (x1, min(lo1, deck(x1) - .1)), (x1, deck(x1)), (x0, deck(x0))], .36, 'stone', (0, y, 0), jit=.03)
        k = 17
        for i in range(k):  # parapet courses and coping follow the curve
            x0, x1 = -L / 2 + L * i / k, -L / 2 + L * (i + 1) / k; f = lambda x, o: (x, y, deck(x) + o); b.beam(f(x0, .04), f(x1, .04), .5, 'cut2', h=.13); b.beam(f(x0 + .01, .24), f(x1 - .01, .24), .34, 'cut', h=.27, jit=.22); b.beam(f(x0 + .01, .50), f(x1 - .01, .50), .32, 'cut2' if i % 3 == 0 else 'cut', h=.25, jit=.22); b.beam(f(x0, .68), f(x1, .68), .48, 'cut', h=.12)
        for c, R, H in spans:
            q = 15 if R > 2 else 9
            for i in range(q): a = math.pi * (i + .5) / q; b.box((c + math.cos(a) * (R + .15), y + sy * .07, math.sin(a) * (H + .15)), (.34, .40, math.pi * (R + H) / 2 / q * 1.02), 'cut', rot=(0, -math.degrees(a), 0), center=True, jit=.22)
        for x in (-2.75, 2.75): b.prism([(-.42, 0), (.42, 0), (0, .62)], 1.75, 'stone2', (x, y + sy * .12, .55), (90 if sy < 0 else -90, 0, 0)); b.lathe((x, y + sy * .22, 1.42), [(.5, 0), (.4, .12), (.05, .42)], 'cut', 4, smooth=False, rot=(0, 0, 0))
        for x in (-L / 2 + .2, L / 2 - .2): b.box((x, y, -.1), (.72, .72, 1.35), 'cut'); b.lathe((x, y, 1.25), [(.46, 0), (.48, .1), (.24, .2), (.28, .42), (.02, .72)], 'cut', 10)
    b.surf(lambda u, v: ((u - .5) * L, (v - .5) * w, deck((u - .5) * L) + .02), 34, 4, 'cobble')
    for c, R, H in spans: b.surf(lambda u, v, c=c, R=R, H=H: (c + math.cos(math.pi * (1 - u)) * R, (v - .5) * w, math.sin(math.pi * u) * H), 18, 1, 'stone2')
    for x, R in ((-2.75, .3), (2.75, .3), (-6.2, .55), (6.2, .55)): b.box((x, 0, -.2), (R * 2, w - .3, .6), 'stone2')
    b.banner((0, -w / 2 - .34, 2.58), .82, 1.15)
    for x in (-L / 2 + .2, L / 2 - .2): lantern(b, x, -w / 2, 2.0)
    for x, y in ((-6.7, -2.3), (6.6, -2.4), (-6.4, 2.4), (6.9, 2.3)): b.blob((x, y, .1), .45, 'rock', .4, 2, 9, 6); b.tuft(x + .4, y - .2, .02, .35, 14, .2)
    with b.at((-3.6, -w / 2 - .2, .55)): b.ivy(1.0, 1.1, .02)


# ------------------------------------------------------------------ waterfall
@G('waterfall', 'Waterfall', 'nature')
def _(A):
    b = A.part(); b.ao = False; r = b.r; H, S = 4.6, 13.0; Zp = .30
    cx = lambda y: .35 * math.sin(y * .7)
    def h(x, y):
        e = math.hypot(x / 6.1, (y - 2.6) / 4.4) + .10 * n2(x, y, .45, 5); top = H * (1 - sm(.74, 1.04, e)) * (1 + .10 * n2(x, y, .5, 2)); lip = .45 + .55 * n2(x, 1, .8, 7) - .10 * x * x * .25; f = sm(lip - .28, lip + .10, y) * .62 + sm(lip + .45, lip + .8, y) * .38 if abs(x) > 1.5 else sm(.42, .72, y); m = top * f
        t = m / .85; g = math.floor(t); m = .85 * lerp(t, g + sm(.35, .75, t - g), .45 if abs(x) > 1.4 else .1) + .12 * n2(x, y, 2.4, 4) * min(1, m)
        c = abs(x - cx(y)); y > .4 and (m := m - .42 * (1 - sm(.7, 1.25, c)) * min(1, m))
        p = math.hypot(x / 2.9, (y + 1.9) / 2.1) + .10 * n2(x, y, .8, 11); o = max(0, 1 - sm(.55, 1.2, abs(x - .4 * math.sin(y)))) * (1 - sm(-2.6, -2.0, y)); bank = .52 + .14 * n2(x, y, .7, 13); bank *= 1 - sm(.86, 1.0, math.hypot(x, y) / (S / 2)); wet = max(1 - sm(.72, 1.02, p), o); return max(m, lerp(bank, .04, wet)) if y < 1.0 else max(m, bank)
    def disc(u, v): a = u * TAU; c, q = math.cos(a), math.sin(a); e = S / 2 * (1 + .07 * noise.noise(Vector((c * 1.7, q * 1.7, 5)))) * v; return Vector((c * e, q * e, h(c * e, q * e) + .01))
    b.land(disc, 230, 100, lambda p, u, v: (.7 * max(0, 1 - abs(p.z - Zp) / .22) * (1 - sm(.70, .84, v)), .35 * max(0, 1 - abs(p.z - Zp) / .14) * (1 - sm(.70, .84, v)), 0))
    w = A.part('water'); w.ao = False; w.pool(lambda u, v: (lambda y: ((u - .5) * 2 * lerp(1.45, 4.0, sm(-4.9, -3.7, y)), y, Zp))(-6.2 + v * 7.1), 90, 84, lambda x, y: (Zp - h(x, y)) * 3.2, .05); zt = H * .98 - .16
    lipz = h(cx(.9), .9) + .22; w.pool(lambda u, v: (cx(.7 + v * 2.9) + (u - .5) * lerp(1.9, 1.0, v), .62 + v * 2.9, lipz + .10 * v), 14, 40, lambda x, y: .8, .05)
    def fall(u, v, o): x = cx(.6) + (u - .5) * lerp(1.7, 2.35, v ** 1.4) + .05 * math.sin(v * 9 + u * 14); d = .02 + 1.0 * math.sqrt(v) * .8 + .07 * math.sin(u * 19 + v * 4) + .10 * noise.noise(Vector((u * 5, v * 2, 1))); return Vector((x, .66 - d - o, lipz - (lipz - Zp) * v ** 1.35))
    curtainfall(w, fall, 44, 34); froth(w, [(cx(.6), -.40, Zp + .02, 1.55, 170), (.2, -1.5, Zp, 1.5, 46)], 1.15)
    for q, s in ((-1, 1.25), (1, 1.2)): b.blob((q * 1.65, .15, 1.0), s, 'rock', .5, 1.6, 14, 10); b.blob((q * 1.5, .55, 3.5), .85, 'rock', .5, 1.8, 12, 8); b.blob((q * 2.6, -.5, .5), .8, 'rock', .45, 2, 12, 8)
    [b.blob((cx(3.6) + x, y, h(x, y) + .15), k, 'rock', .45, 2, 10, 7) for x, y, k in ((-.55, 3.5, .5), (.1, 3.85, .62), (.75, 3.5, .5), (-1.1, 2.4, .32), (1.15, 1.9, .3))]
    for i in range(26): a = r.uniform(math.pi * .95, TAU * 1.02); q = r.uniform(.95, 1.18); x, y = math.cos(a) * 2.9 * q, -1.9 + math.sin(a) * 2.1 * q; (abs(x) > .9 or y > -2) and b.blob((x, y, .28), r.uniform(.14, .46), 'rock', .4, 2.4, 9, 6)
    [b.blob((x, y, .22), k, 'rock', .4, 2, 10, 7) for x, y, k in ((.95, -1.9, .42), (-1.2, -2.5, .34), (.3, -3.4, .25))]
    for x, y in ((-3.6, 2.6), (3.9, 3.0), (-2.4, 3.8), (2.6, 4.4)): z = h(x, y); b.rod((x, y, z - .1), (x + .1, y, z + 1.0), .11, 'bark', .07, 7); [b.leaves((x + r.uniform(-.35, .35), y + r.uniform(-.35, .35), z + 1.35 + k * .4), (.85 - k * .18, .85 - k * .18, .45), 'leaf', 130, .17, mats=['leaf', 'leaf', 'leaf2']) for k in range(3)]
    for _ in range(70): x, y = r.uniform(-5.6, 5.6), r.uniform(-5.6, 5.4); z = h(x, y); (z > Zp + .08) and b.tuft(x, y, z - .02, r.uniform(.2, .42), 14, .16)
    for x, y in ((-3.5, -1.2), (3.5, -2.2), (-3.0, -3.8), (4.6, 1.0)): b.leaves((x, y, h(x, y) + .28), (.55, .5, .4), 'leaf', 110, .13, mats=['leaf', 'leaf2'])
