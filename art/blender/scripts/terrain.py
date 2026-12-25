"""Realistic blended terrain modules. Tiles are 8 m squares whose edges meet at height 0."""
from kit import *
from buildings import flame
T = 8.0


def n2(x, y, f=1.0, s=0.0): return noise.fractal(Vector((x * f + s, y * f - s, s * 1.7)), 1.0, 2.0, 5)
def sm(a, b, x): t = max(0, min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t)


def tile(name, label, h, m, tufts=60, stones=40, extra=None, n=48, cat='terrain', water=None, foam=None):
    """h(x, y) height, m(x, y, z) -> (dirt, sand, cobble)."""
    @asset(name, cat, label)
    def _(A):
        b = A.part('ground'); b.ao = False
        rim = lambda x, y: sm(0, 1.1, T / 2 - max(abs(x), abs(y)))
        H = lambda x, y: h(x, y) + .07 * n2(x, y, .55, 3) * rim(x, y)
        b.land(lambda u, v: Vector(((u - .5) * T, (v - .5) * T, H((u - .5) * T, (v - .5) * T))), n, n, lambda p, u, v: m(p.x, p.y, p.z))
        rnd = lambda: (b.r.uniform(-T / 2, T / 2), b.r.uniform(-T / 2, T / 2))
        b.pebbles(stones, rnd, H, (.02, .08))
        k = 0
        for _ in range(tufts * 6):
            x, y = rnd(); z = H(x, y); q = m(x, y, z); s = abs(H(x + .1, y) - z) + abs(H(x, y + .1) - z)
            if max(q) > .35 or s > .09 or (water is not None and z < water + .03): continue
            b.tuft(x, y, z - .01, b.r.uniform(.12, .34), 14, .16); k += 1
            if k >= tufts: break
        if extra: extra(b, H)
        if water is not None:
            w = A.part('water'); w.ao = False; w.pool(lambda u, v: ((u - .5) * T, (v - .5) * T, water), 110, 110, lambda x, y: water - H(x, y), .035 if foam is None else .004, *(() if foam is None else (foam,)))


none = lambda x, y, z: (0, 0, 0)
flat = lambda x, y: 0
tile('ground_grass', 'Meadow', flat, none, 90)
tile('ground_grass_worn', 'Worn meadow', flat, lambda x, y, z: (.55 * sm(-.05, .5, n2(x, y, .35, 5)) * sm(0, 1.5, T / 2 - max(abs(x), abs(y))), 0, 0), 60, 90)
tile('ground_dirt', 'Packed earth', flat, lambda x, y, z: (1, 0, 0), 0, 160)
tile('ground_cobble', 'Town cobbles', flat, lambda x, y, z: (1, 0, 1), 0, 40)
tile('ground_sand', 'Beach sand', lambda x, y: 0, lambda x, y, z: (0, 1, 0), 0, 60)
tile('ground_soil', 'Ploughed field', lambda x, y: .07 * math.sin(x * TAU / .8) * sm(0, .5, T / 2 - max(abs(x), abs(y))), lambda x, y, z: (1, 0, 0), 0, 50)


def ruts(d): return -.07 * (math.exp(-((d - .55) / .16) ** 2) + math.exp(-((d + .55) / .16) ** 2)) - .03 * math.exp(-(d / 1.5) ** 4)
def road(name, label, dist, cob=False):
    def m(x, y, z): w = 1 - sm(.95, 1.75, abs(dist(x, y))); return (w, 0, w if cob else 0)
    tile(name, label, (lambda x, y: ruts(dist(x, y))) if not cob else (lambda x, y: .05 * (1 - sm(1.0, 1.4, abs(dist(x, y))))), m, 60, 90)
bend = lambda x, y: math.hypot(x - T / 2, y - T / 2) - T / 2
cross = lambda x, y: min(abs(x), abs(y))
tee = lambda x, y: min(abs(x), abs(y) if x > 0 else 9)
for c, nm in ((False, 'Dirt road'), (True, 'Paved road')):
    p = 'road_paved' if c else 'road_dirt'
    road(p + '_straight', nm + ' straight', lambda x, y: x, c); road(p + '_bend', nm + ' bend', bend, c); road(p + '_cross', nm + ' crossroads', cross, c); road(p + '_tee', nm + ' junction', tee, c)

W0 = -.42
def bed(d, w=2.0): return -1.0 * (1 - sm(w * .45, w * 1.22, abs(d)))
def bank(x, y, z): return (.8 * (1 - sm(-.30, .02, z)), .55 * (1 - sm(-.55, -.2, z)), 0)
def reedy(dist, w=2.0):
    def f(b, H):
        for _ in range(26):
            x, y = b.r.uniform(-3.8, 3.8), b.r.uniform(-3.8, 3.8)
            for _t in range(60):
                if -.50 < H(x, y) < -.34: break
                x, y = b.r.uniform(-3.8, 3.8), b.r.uniform(-3.8, 3.8)
            else: continue
            if b.r.random() < .45: b.blob((x, y, H(x, y) + .05), b.r.uniform(.12, .34), 'rock', .45, 2)
            else: b.grass((x, y, H(x, y)), 22, b.r.uniform(.5, .85), .16, 'leaf2')
    return f
wig = lambda x, y: x + .35 * math.sin(y * TAU / T) * 1.0
tile('river_straight', 'River straight', lambda x, y: bed(wig(x, y)), bank, 55, 50, reedy(wig), 64, water=W0)
tile('river_bend', 'River bend', lambda x, y: bed(bend(x, y)), bank, 55, 50, reedy(bend), 64, water=W0)
tile('river_ford', 'River ford', lambda x, y: bed(x) * (1 - .52 * (1 - sm(.9, 2.2, abs(y)))), lambda x, y, z: tuple(max(p, q) for p, q in zip(bank(x, y, z), ((1 - sm(.7, 1.6, abs(y))), 0, 0))), 45, 170, None, 64, water=W0)
coast = lambda y: y + .5 * math.sin(0) 
def shore(x, y): d = y + .35 * n2(x, 3.3, .5, 2) * sm(0, 1, T / 2 - abs(x)); return -1.1 * (1 - sm(-2.8, 1.2, d)) - .0
tile('shore_straight', 'Beach shoreline', shore, lambda x, y, z: (.3 * (1 - sm(-.16, 0, z)), 1 - sm(-.12, -.01, z), 0), 45, 110, None, 64, water=W0)
def shorec(x, y): d = 4.2 - math.hypot(x - 4, y - 4); return -1.1 * (1 - sm(-2.8, 1.2, d))
tile('shore_corner', 'Beach corner', shorec, lambda x, y, z: (.3 * (1 - sm(-.16, 0, z)), 1 - sm(-.12, -.01, z), 0), 25, 90, None, 64, water=W0)


@asset('water_deep', 'terrain', 'Open water')
def _(A):
    w = A.part('water'); w.ao = False; w.pool(lambda u, v: ((u - .5) * T, (v - .5) * T, W0), 110, 110, lambda x, y: 9, .07)


# ---- relief: cliffs step up 3 m (about 1.7 soldiers)
CH = 3.0
def crag(d, x, y):
    """Fractured rock face; d is distance past the cliff line."""
    j = .55 * n2(x, y, .8, 11) + .22 * n2(x, y, 2.4, 4); t = max(0, min(1, (d + j + .75) / 1.5)); st = t * 5; f = st - math.floor(st)
    return CH * min(1, (math.floor(st) + sm(.25, .8, f)) / 5)
def talus(line):
    def f(b, H):
        for _ in range(26):
            x, y = b.r.uniform(-3.8, 3.8), b.r.uniform(-3.8, 3.8); d = line(x, y)
            if -2.4 < d < -.5: r = b.r.uniform(.12, .5) * (1 if d > -1.5 else .55); b.blob((x, y, H(x, y) + r * .25), (r, r * .85, r * .8), 'rock', .45, 2)
            elif .5 < d < 1.4 and b.r.random() < .5: b.leaves((x, y, H(x, y) + .25), (.45, .4, .32), 'leaf', 50, .13, mats=['leaf', 'leaf2'])
    return f
def cliff(name, label, line): tile(name, label, lambda x, y: crag(line(x, y), x, y), lambda x, y, z: (.45 * (1 - sm(.6, 2.2, abs(line(x, y)))), 0, 0), 60, 70, talus(line), 110)
cliff('cliff_straight', 'Cliff straight', lambda x, y: y)
cliff('cliff_outer', 'Cliff outer corner', lambda x, y: 4 - math.hypot(x - 4, y - 4))
cliff('cliff_inner', 'Cliff inner corner', lambda x, y: math.hypot(x - 4, y - 4) - 4)
tile('cliff_ramp', 'Cliff road ramp', lambda x, y: max(0, min(1, (y + 4) / 8)) * CH if abs(x) < 1.5 else lerp(crag(y, x, y), max(0, min(1, (y + 4) / 8)) * CH, 1 - sm(1.5, 2.5, abs(x))), lambda x, y, z: (1 - sm(1.0, 1.9, abs(x)), 0, 0), 45, 100, None, 110)
tile('hill', 'Rolling hill', lambda x, y: 1.7 * (1 - sm(.2, 3.7, math.hypot(x, y) + .5 * n2(x, y, .5, 9) * (1 - sm(2.8, 3.8, math.hypot(x, y))))), lambda x, y, z: (.35 * sm(.1, .5, n2(x, y, .5, 2)), 0, 0), 110, 60, lambda b, H: [b.blob((x, y, H(x, y) + .08), r, 'rock', .45, 2) for x, y, r in ((1.2, -.8, .45), (1.7, -.4, .3), (-1.4, .9, .38))], 64)
tile('rocky_ground', 'Rocky ground', lambda x, y: .55 * max(0, n2(x, y, .7, 6)) * sm(0, 1.2, T / 2 - max(abs(x), abs(y))), lambda x, y, z: (.7 * sm(-.2, .4, n2(x, y, .5, 1)) * sm(0, 1.2, T / 2 - max(abs(x), abs(y))), 0, 0), 40, 160, lambda b, H: [b.blob((x, y, H(x, y) + r * .2), (r, r * .8, r * .75), 'rock', .5, 2) for x, y, r in [(b.r.uniform(-3, 3), b.r.uniform(-3, 3), b.r.uniform(.15, .7)) for _ in range(16)]], 72)


@asset('crater', 'terrain', 'Artillery crater')
def _(A):
    b = A.part(); b.ao = False
    H = lambda r, a: -.42 * (1 - sm(0, .95, r)) + .26 * math.exp(-((r - 1.12) / .26) ** 2) * (1 + .4 * n2(math.cos(a) * 2, math.sin(a) * 2, 1, 2))
    b.land(lambda u, v: Vector((math.cos(u * TAU) * v * 2.1, math.sin(u * TAU) * v * 2.1, .03 * (1 - v ** 6) + H(v * 2.1, u * TAU) * (1 - v ** 8))), 48, 22, lambda p, u, v: (1 - sm(.68, .98, v), 0, 0)); b.pebbles(60, lambda: (b.r.gauss(0, .8), b.r.gauss(0, .8)), .06, (.03, .10))
    b.ft = [t * .8 for t in b.ft]


@asset('trench', 'walls', 'Trench (4 m)')
def _(A):
    b = A.part(); b.ao = False
    pr = lambda y: .42 * math.exp(-((abs(y) - 1.25) / .34) ** 2) - .62 * (1 - sm(.45, .80, abs(y)))
    b.land(lambda u, v: Vector(((u - .5) * 4, (v - .5) * 4.4, pr((v - .5) * 4.4) * (1 + .25 * n2(u * 4, v * 4)))), 40, 60, lambda p, u, v: (1 - sm(1.5, 2.1, abs(p.y)), 0, 0)); b.pebbles(70, lambda: (b.r.uniform(-1.9, 1.9), b.r.choice((-1, 1)) * b.r.uniform(.9, 1.8)), lambda x, y: pr(y))
    for sy in (-1, 1): [b.box((-1.85 + i * .27, sy * .66, -.62), (.24, .05, .72 + b.r.uniform(-.05, .08)), 'plank', rot=(b.r.uniform(-4, 4), 0, 0)) for i in range(15)]; [b.sack((-1.6 + i * .53, sy * 1.18, .33), .17, b.r.uniform(60, 120)) for i in range(7) if sy < 0]
