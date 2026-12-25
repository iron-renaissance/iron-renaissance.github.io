"""Buildings, fortifications, terrain and props."""
from kit import *


BARE = [False]  # True for game sprites: the game paints one shared ground under the whole town, so models bring none of their own
def pad(b, w, d, mat='dirt', h=.08, r=None):
    """Worn ground under a building, blending into the surrounding grass at its rim."""
    k = {'dirt': 0, 'sand': 1, 'cobble': 2, 'grass': 3}[mat]; sd = b.r.uniform(0, 50); w, d = w * 1.12, d * 1.12
    def fn(u, v):
        a = u * TAU; c, q = math.cos(a), math.sin(a); e = (abs(c) ** 4 + abs(q) ** 4) ** -.25 * (1 + .10 * noise.noise(Vector((c * 1.6 + sd, q * 1.6, 0))))
        x, y = c * w / 2 * e * v, q * d / 2 * e * v
        return Vector((x, y, h * (1 - v ** 6) + .035 * noise.noise(Vector((x * .9 + sd, y * .9, 3))) * (1 - v ** 6) + .004))
    def mask(p, u, v):
        t = max(0, min(1, (1.0 - v) / .34)); m = [0, 0, 0]
        if k < 3: m[k] = t * 1.0
        if k == 2: m[0] = min(1, t * 1.7)
        return m
    if not BARE[0]: b.land(fn, 48, 12, mask)
    def ring(lo, hi):
        def f(): p = fn(b.r.random(), b.r.uniform(lo, hi)); return p.x, p.y
        return f
    b.pebbles(int(w * d * (.15 if BARE[0] else .55)), ring(.35, .8 if BARE[0] else .95), .02 if BARE[0] else .05, (.02, .07))
    if BARE[0]: return
    for _ in range(int((w + d) * 2.4)): x, y = ring(.72, 1.0)(); b.tuft(x, y, .01, b.r.uniform(.14, .32), 12, .14)


def clutter(b, spots):
    for kind, x, y in spots:
        if kind == 'barrel': b.barrel((x, y, .05))
        elif kind == 'crate': b.crate((x, y, .05), .65, b.r.uniform(0, 40))
        elif kind == 'sack': b.sack((x, y, .05), .27, b.r.uniform(0, 90))
        elif kind == 'logs': b.logs((x, y, .05), 3, 1.8, .14)
        elif kind == 'logsy': b.logs((x, y, .05), 3, 1.8, .14, 90)
        elif kind == 'planks': b.planks((x, y, .05), 4, 1.8)
        elif kind == 'stones': b.stones((x, y, .05), 3, .36)
        elif kind == 'bush': b.leaves((x, y, .35), (.5, .5, .42), 'leaf', 90, .11, mats=['leaf', 'leaf', 'leaf2', b.r.choice(['pink', 'white', 'leaf2'])])
        elif kind == 'grass': b.grass((x, y, .02), 12, .35, .3)


def cottage(A, mat, w, d, h, rh, wing=False, seedspots=()):
    b = A.part(); pad(b, w + 2.4, d + 2.4, 'dirt')
    b.frame_walls(w, d, h); b.gable(w, d, rh, h, mat)
    with b.wall_frame(0, d / 2):
        b.door(-w * .2); b.window(w * .22, 1.05, .65, .75, shutters=True, box=True, glow=True)
        b.box((-w * .2, -.35, 0), (1.3, .6, .14), 'cut2')
    with b.wall_frame(1, w / 2): b.window(0, 1.1, .6, .75, box=True); b.window(0, h + .35, .45, .55)
    with b.wall_frame(2, d / 2): b.window(-w * .2, 1.1, shutters=True)
    with b.wall_frame(3, w / 2): b.window(0, 1.1); b.window(0, h + .35, .45, .55)
    b.chimney(-w * .28, d * .2, h, rh + .7, smoke=False)
    if wing:
        with b.at((w * .32, -d * .55, 0), 90): b.frame_walls(d * .7, w * .42, h * .92); b.gable(d * .7, w * .42, rh * .72, h * .92, mat)
        with b.at((w * .32, -d * .55 - d * .35, 0)): b.window(0, 1, .7, .8, box=True, glow=True)
    clutter(b, seedspots)


@asset('house_thatch', 'buildings', 'Cottage (Tier I)')
def _(A): cottage(A, 'thatch', 5.2, 4, 2.3, 2.2, False, [('barrel', 3.1, -1.6), ('bush', -3, -2.2), ('sack', 3.0, -2.4), ('bush', 3.1, 1.6)])


@asset('house_tile', 'buildings', 'Townhouse (Tier III)')
def _(A):
    b = A.part(); w, d = 5.6, 4.4; pad(b, 8, 6.8)
    b.box((0, 0, 0), (w - .2, d - .2, 2.5), 'stone'); b.frame_walls(w + .3, d + .3, 2.3, 2.5, base=.12, base_mat='timber')
    b.gable(w + .3, d + .3, 2.5, 4.8, 'tile')
    with b.wall_frame(0, d / 2 - .1): b.door(-1.4, arch=True, h=2); b.window(.5, .9, .6, .9, arch=True, glow=True); b.window(1.8, .9, .6, .9, arch=True)
    with b.wall_frame(0, d / 2 + .15, 2.5):
        for x in (-1.7, 0, 1.7): b.window(x, .8, .65, .85, shutters=True, box=True, glow=x == 0)
    with b.wall_frame(1, w / 2 + .15, 2.5): b.window(-1, .8); b.window(1, .8); b.window(0, 2.7, .5, .7)
    with b.wall_frame(1, w / 2 - .1): b.window(0, .9, arch=True)
    b.chimney(1.7, .9, 4.6, 2.9)
    with b.at((-.9, -1.55, 5.3), 90): b.box((0, 0, -.2), (1.2, 1.1, 1.0), 'plaster'); b.gable(1.2, 1.1, .75, .8, 'tile', .15)
    with b.at((-.9, -2.15, 5.3)): b.window(0, .05, .5, .55, glow=True)
    clutter(b, [('bush', 3.4, -2.2), ('barrel', -3.3, -1.9), ('crate', -3.4, -1), ('bush', -3.3, 1.7)])


@asset('town_center', 'buildings', 'Town Center (command hub)')
def _(A):
    b = A.part(); pad(b, 15, 13, 'cobble', .1)
    b.box((0, 0, 0), (9.4, 7.4, .6), 'cut2'); b.box((0, 0, .5), (9, 7, 3.6), 'stone'); b.frame_walls(9.4, 7.4, 2.6, 4.1, .15, base_mat='timber'); b.gable(9.4, 7.4, 3.6, 6.7, 'slate')
    with b.wall_frame(0, 3.5, .5):
        b.door(0, 1.7, 2.7, arch=True)
        for x in (-3.3, -1.9, 1.9, 3.3): b.window(x, .9, .7, 1.5, arch=True, glow=True)
    for i in range(3): b.box((0, -4.0 - i * .35, 0), (3.2, .4, .5 - i * .16), 'cut')
    with b.wall_frame(0, 3.7, 4.1):
        for x in (-3.4, -1.7, 1.7, 3.4): b.window(x, .9, .75, 1.0, shutters=True, box=True)
    b.banner((-2.6, -3.85, 6.4), .9, 2.4); b.banner((2.6, -3.85, 6.4), .9, 2.4)
    with b.at((0, -3.6, 4.1), 90): b.box((-.1, 0, 0), (1.6, 2.6, 2.6), 'plaster'); b.gable(1.6, 2.6, 1.9, 2.6, 'slate', .3)
    with b.at((0, -4.32, 4.1)): b.window(0, .7, 1, 1.5, arch=True, glow=True)
    for k in (1, 3):
        with b.wall_frame(k, 4.5, .5): b.window(-1.7, .9, .7, 1.5, True); b.window(1.7, .9, .7, 1.5, True)
        with b.wall_frame(k, 4.7, 4.1): b.window(-1.7, .9); b.window(1.7, .9); b.window(0, 3.1, .8, 1.1, glow=True)
    with b.at((-4.4, 2.6, 0)):  # clock tower
        b.box((0, 0, 0), (3, 3, 10), 'stone', ch=.06); b.corbels(3, 3, 9.6); b.box((0, 0, 9.95), (3.5, 3.5, 2), 'stone'); b.hip(3.5, 3.5, 3.6, 11.9, 'slate', .3, 0)
        for k in range(4):
            with b.wall_frame(k, 1.75, 9.95): b.window(-.8, .5, .5, 1.1, True, glow=True); b.window(.8, .5, .5, 1.1, True, glow=True)
            with b.wall_frame(k, 1.5, 7.2):
                b.lathe((0, 0, 1), [(.85, -.08), (.85, .1)], 'cut', 20, rot=(90, 0, 0)); b.lathe((0, -.1, 1), [(.68, -.06), (.68, .06)], 'white', 20, rot=(90, 0, 0)); b.box((0, -.2, 1), (.06, .04, .5), 'black', ch=0); b.box((.16, -.2, .97), (.34, .04, .06), 'black', ch=0)
        b.rod((0, 0, 15.3), (0, 0, 17.2), .05, 'brass'); b.flag((0, 0, 17.1), 1.5, .85)
    b.chimney(3, 1.8, 7, 3.3); clutter(b, [('barrel', 5.4, -2.6), ('crate', 5.5, -1.7), ('sack', 5.2, -3.4), ('bush', -5.6, -3.4), ('bush', 6, 2), ('bush', -2.4, -5), ('bush', 2.4, -5)])


@asset('farm', 'buildings', 'Farm and wheat field')
def _(A):
    b = A.part(); pad(b, 11.5, 9, 'dirt', .06)
    b.box((1.2, 0, 0), (7.6, 7, .14), 'soil')
    for i in range(15):
        for k in range(17):
            x, y = -2.2 + i * .49, -3.1 + k * .385
            if x > 2.9 and y < -1.2: continue
            for q in range(3):
                X, Y = x + b.r.uniform(-.16, .16), y + b.r.uniform(-.14, .14); H = b.r.uniform(.62, .9); lx, ly = b.r.uniform(-.1, .1), b.r.uniform(-.1, .1)
                b.tube([(X, Y, .1), (X + lx * .5, Y + ly * .5, H * .6), (X + lx, Y + ly, H)], [.02, .02, .02], 'straw', 3, False); b.ball((X + lx * 1.2, Y + ly * 1.2, H + .06), (.055, .055, .14), 'wheat', 5, 4)
    for x, y in ((3.6, -2.4), (4.3, -1.7), (3.3, -1.8)): b.lathe((x, y, .1), [(.4, 0), (.34, .4), (.16, .62), (.3, .95)], 'straw', 10)
    b.fence((-2.9, -3.9, 0), (5.3, -3.9, 0)); b.fence((5.3, -3.9, 0), (5.3, 3.9, 0)); b.fence((5.3, 3.9, 0), (-2.9, 3.9, 0))
    with b.at((-4.2, .8, 0), 90): b.frame_walls(3.4, 2.6, 1.9, studs=False); b.gable(3.4, 2.6, 1.6, 1.9, 'thatch')
    with b.at((-4.2, -.9, 0)): b.door(0, .9, 1.65)
    b.lathe((-4.3, -2.7, 0), [(.85, 0), (.95, .5), (.5, 1.3), (.08, 1.75)], 'straw', 12); clutter(b, [('barrel', -3.1, -1.5), ('sack', -5.4, -1.7)])
    b.box((1.5, 3.1, .1), (.08, .08, 1.9), 'wood'); b.beam((.9, 3.1, 1.45), (2.1, 3.1, 1.45), .08, 'wood'); b.lathe((1.5, 3.1, .8), [(.28, 0), (.2, .7)], 'brown', 8); b.ball((1.5, 3.1, 1.75), .17, 'linen'); b.lathe((1.5, 3.1, 1.83), [(.36, 0), (.17, .05), (.13, .25)], 'straw', 10)


@asset('windmill', 'buildings', 'Windmill')
def _(A):
    b = A.part(); pad(b, 7.6, 7.6)
    b.lathe((0, 0, 0), [(2.35, 0), (2.25, .9), (2.05, 1.9)], 'stone', 16, smooth=False)
    b.lathe((0, 0, 1.9), [(2.02, 0), (1.42, 5)], 'plaster', 16, smooth=False)
    for i in range(8): a = TAU * i / 8; b.beam((math.cos(a) * 2.04, math.sin(a) * 2.04, 1.9), (math.cos(a) * 1.44, math.sin(a) * 1.44, 6.9), .15, 'timber')
    for z, r in ((1.95, 2.08), (4.3, 1.8), (6.85, 1.52)): b.torus((0, 0, z), r, .09, 'timber', seg=16, sec=4)
    b.lathe((0, 0, 2.6), [(2.0, 0), (2.7, .05), (2.7, .17), (1.9, .17)], 'plank', 16, smooth=False)
    for i in range(16): a = TAU * i / 16; b.box((math.cos(a) * 2.62, math.sin(a) * 2.62, 2.75), (.08, .08, .7), 'wood')
    b.torus((0, 0, 3.45), 2.62, .05, 'wood', seg=16, sec=4)
    for i in range(8): a = TAU * i / 8; b.beam((math.cos(a) * 2.1, math.sin(a) * 2.1, 1.5), (math.cos(a) * 2.6, math.sin(a) * 2.6, 2.6), .1, 'timber')
    b.cone(1.7, 2.3, 6.9, 'tile', 14, .1)
    with b.at((0, -2.15, 0)): b.door(0, 1, 1.85)
    with b.at((0, -1.75, 4.6)): b.window(0, 0, .55, .7, glow=True)
    b.banner((1.15, -1.62, 6.1), .55, 1.3, 35)
    b.rod((0, -1.0, 6.5), (0, -2.25, 6.5), .17, 'wood', seg=10); clutter(b, [('sack', 2.4, -2), ('sack', 2.9, -1.7), ('sack', 2.6, -1.5), ('barrel', -2.4, -2), ('crate', -3, -1.4)])
    s = A.part('sails', (0, -2.35, 6.5)); s.ao = False; s.ball((0, 0, 0), .27, 'wood')
    for k in range(4):
        with s.at((0, 0, 0), (0, k * 90 + 20, 0)):
            s.beam((0, 0, 0), (0, 0, 4.4), .15, 'wood')
            for i in range(9): s.beam((-.1, -.02, .9 + i * .42), (.95, -.1, .9 + i * .42), .045, 'plank')
            for x, y in ((.95, -.1), (.45, -.05)): s.beam((x, y, .85), (x, y, 4.3), .05, 'plank')
            s.surf(lambda u, v: (.04 + u * .88, -.09 - .1 * u - .05 * math.sin(v * 9), .95 + v * 3.2), 3, 9, 'canvas')
    s.anim = spin('Y', 120)


def mill_house(b, w, d, h, mat='tile', rh=2.2):
    b.box((0, 0, 0), (w, d, .7), 'stone')
    for x in (-1, 0, 1):
        for y in (-1, 1): b.box((x * (w / 2 - .15), y * (d / 2 - .15), .6), (.3, .3, h - .6), 'timber')
    for y in (-1, 1):
        b.beam((-w / 2, y * (d / 2 - .15), h - .15), (w / 2, y * (d / 2 - .15), h - .15), .28, 'timber')
        for x in (-1, 1):
            for q in (0, 1): b.beam((x * (w / 2 - .15) * q, y * (d / 2 - .15), h - 1.1), (x * (w / 2 - .15) * q + (-x if q else x) * .9, y * (d / 2 - .15), h - .2), .16, 'timber')
    b.gable(w, d, rh, h, mat)


def waterwheel(A, x, y, z, r, w=1.1):
    s = A.part('wheel', (x, y, z)); s.ao = False; n = 14
    for q in (-w / 2, w / 2):
        with s.at((q, 0, 0), (0, 90, 0)): s.lathe((0, 0, 0), [(r * .82, -.06), (r, -.06), (r, .06), (r * .82, .06), (r * .82, -.06)], 'wood', 28, smooth=False)
        for i in range(8): a = TAU * i / 8; s.beam((q, 0, 0), (q, math.cos(a) * r * .9, math.sin(a) * r * .9), .13, 'plank')
    for i in range(n * 2):
        a = TAU * i / (n * 2)
        with s.at((0, 0, 0), (math.degrees(a), 0, 0)): s.box((0, 0, r * .8), (w, .07, r * .24), 'plank', rot=(18, 0, 0))
    s.rod((-w * 1.2, 0, 0), (w * .9, 0, 0), .16, 'iron'); s.anim = spin('X', 144); return s


@asset('lumber_mill', 'buildings', 'Lumber Mill')
def _(A):
    b = A.part(); pad(b, 11, 8.6); mill_house(b, 6, 4, 3); b.box((-1.6, .3, .7), (2.4, 2.8, 2.2), 'plank', ch=0)
    b.box((1.2, 0, .7), (3, 1, .75), 'wood'); b.rod((-.1, 0, 1.75), (3.8, 0, 1.75), .3, 'bark', seg=10)
    b.logs((-3.2, -3.1, 0), 4, 2.8, .2); b.planks((1.4, -3.1, 0), 6, 2.6, 5); b.logs((4.2, 1.2, 0), 3, 3, .2, 90); clutter(b, [('barrel', -4, .5), ('grass', 4.8, -3)])
    b.box((3.6, -2.2, 0), (.7, .7, .45), 'cutwood'); b.beam((3.6, -2.2, .45), (4.1, -2.2, 1.15), .06, 'wood'); b.box((3.6, -2.2, .4), (.28, .06, .2), 'steel')
    s = A.part('saw', (1.0, -.0, 1.85)); s.ao = False; s.lathe((0, 0, 0), [(.05, -.02), (.72, -.02), (.72, .02), (.05, .02)], 'steel', 24, smooth=False, rot=(90, 0, 0))
    for i in range(24):
        with s.at((0, 0, 0), (0, i * 15, 0)): s.prism([(-.06, .7), (.06, .7), (.04, .84)], .03, 'steel')
    s.anim = spin('Y', 32)


def mine(A, ore, label):
    b = A.part(); pad(b, 9.5, 8.5)
    for x, y, r in ((0, 2, 2.6), (-2.4, 1.6, 1.9), (2.5, 1.7, 2.0), (1.1, 3, 1.9), (-1.3, 3.1, 1.9)): b.blob((x, y, r * .45), (r, r * .85, r * 1.05), 'rock', .42, 1.8, 14, 9)
    for i in range(16):
        a = b.r.uniform(math.pi * 1.0, TAU); r = b.r.uniform(2.2, 3.5); x = math.cos(a) * r; 
        if abs(x) < 1.1: continue
        b.blob((x, 1.7 + math.sin(a) * r * .55, b.r.uniform(.3, 1.9)), b.r.uniform(.16, .34), ore, .5, 2.5, 7, 5)
    b.box((0, -.45, 0), (1.9, 1.2, 2.2), 'eye', ch=0)
    for y in (-1.15, -.6):
        for x in (-1, 1): b.beam((x * 1.1, y, 0), (x * .95, y, 2.35), .27, 'timber')
        b.beam((-1.35, y, 2.42), (1.35, y, 2.42), .3, 'timber')
    b.box((0, -.9, 2.55), (2.7, 1.2, .1), 'plank')
    for x in (-.34, .34): b.beam((x, -4.1, .12), (x, 0, .12), .07, 'iron')
    for i in range(9): b.box((0, -4 + i * .45, .03), (1.05, .17, .08), 'wood')
    with b.at((0, -2.9, .15)):
        b.box((0, 0, .22), (.85, 1.2, .55), 'plank', taper=1.15); [b.box((0, y, .2), (.95, .08, .62), 'iron', taper=1.12) for y in (-.45, .45)]
        for x in (-.4, .4):
            for y in (-.35, .35): b.rod((x - .05, y, .13), (x + .05, y, .13), .17, 'iron', seg=10)
        for i in range(12): b.blob((b.r.uniform(-.3, .3), b.r.uniform(-.45, .45), .82), .17, ore, .5, 2, 6, 5)
    b.crane((-3, -1.6, 0), 3.4, 1.7, -50); clutter(b, [('crate', 2.4, -2), ('barrel', 3.1, -1.5), ('barrel', 3.2, -2.3)])
    for i in range(9): b.blob((2.1 + b.r.uniform(-.6, .6), -3.2 + b.r.uniform(-.4, .4), .15), .24, ore, .5, 2, 7, 5)
    b.banner((0, -1.35, 2.4), .5, .8)


asset('gold_mine', 'buildings', 'Gold Mine')(lambda A: mine(A, 'gold', ''))
asset('iron_mine', 'buildings', 'Iron Mine')(lambda A: mine(A, 'bronze', ''))


@asset('quarry', 'buildings', 'Quarry')
def _(A):
    b = A.part(); pad(b, 10, 9, 'sand')
    for i in range(5):
        for k in range(3 - i // 2):
            for x in range(-3, 4):
                if b.r.random() < .12 * i: continue
                b.box((x * 1.15 + b.r.uniform(-.06, .06), 3.4 - k * .95, i * .72), (1.12, .95, .72), b.r.choice(['cut', 'cut', 'cut2']), rot=(0, 0, b.r.uniform(-3, 3)), ch=.07)
    b.crane((-1.9, -1, 0), 4.2, 2.4, 20); b.stones((2.6, -2, 0), 4, .5); b.stones((3, .1, 0), 3, .5, 10); b.stones((-3.5, -2.5, 0), 2, .55, 30)
    b.box((.6, -2.9, 0), (1.5, .9, .7), 'cut', rot=(0, 0, 12)); b.beam((.2, -2.9, .75), (.9, -2.75, .8), .05, 'wood')
    with b.at((3.9, 2.4, 0)): 
        for x in (-.9, .9): [b.box((x, y, 0), (.14, .14, 2), 'timber') for y in (-.8, .8)]
        b.gable(1.9, 1.8, .8, 2, 'thatch', .3, gables=False)
    clutter(b, [('barrel', -4, -1), ('grass', 4, -3.4)])


@asset('warehouse', 'buildings', 'Warehouse')
def _(A):
    b = A.part(); pad(b, 11, 8.6); b.box((0, 0, 0), (7.4, 5, 1.1), 'stone'); b.box((0, 0, 1), (7.2, 4.8, 2.6), 'plank', ch=0)
    for k, L, o in ((0, 7.2, 2.4), (1, 4.8, 3.6), (2, 7.2, 2.4), (3, 4.8, 3.6)):
        with b.wall_frame(k, o, 1):
            n = round(L / 1.2)
            for i in range(n + 1): b.box((-L / 2 + L * i / n, 0, 0), (.2, .2, 2.6), 'timber')
            b.box((0, 0, 2.4), (L + .2, .24, .22), 'timber')
            for i in range(0, n, 2): b.beam((-L / 2 + L * i / n, -.03, .1), (-L / 2 + L * (i + 1) / n, -.03, 2.4), .13, 'timber')
    b.gable(7.2, 4.8, 2.6, 3.6, 'tile', .5, wall='plank')
    with b.wall_frame(0, 2.5): b.door(0, 2.3, 2.7, z=.0)
    with b.wall_frame(1, 3.65): b.door(0, 1.4, 1.5, z=3.8); 
    b.beam((3.4, 0, 6.0), (5.1, 0, 6.0), .2, 'timber'); b.rod((4.9, 0, 5.9), (4.9, 0, 2.4), .025, 'rope', seg=5); b.sack((4.9, 0, 1.6), .34)
    b.box((0, -3, 0), (2.8, 1.1, .45), 'plank'); b.banner((-2.2, -2.7, 3.3), .7, 1.7)
    clutter(b, [('crate', 2.2, -3.2), ('crate', 3, -3.3), ('barrel', 3.8, -3), ('barrel', -2.3, -3.2), ('sack', -3, -3.2), ('sack', -3.5, -2.9), ('sack', -3.3, -3.5), ('barrel', 4.5, -2.2)]); b.crate((2.6, -3.2, .7), .6, 15); b.logs((-4.6, .3, 0), 3, 2.6, .17, 90)


def stall(b, x, y, rot, goods, mat='team', w=2.8, d=1.8):
    with b.at((x, y, .08), rot):
        for q in (-1, 1):
            b.box((q * w / 2, -d / 2, 0), (.1, .1, 1.95), 'plank'); b.box((q * w / 2, d / 2, 0), (.1, .1, 2.5), 'plank')
        b.surf(lambda u, v: ((u - .5) * (w + .5), -d / 2 - .35 + v * (d + .6), 1.88 + v * .68 - .09 * math.sin(v * math.pi) + .03 * math.sin(u * 19)), 10, 5, mat, mats=lambda i, j: mat if i % 2 else 'white')
        for i in range(10): 
            u = -w / 2 - .25 + (w + .5) * (i + .5) / 10; b.prism([(-.16, 0), (.16, 0), (0, -.2)][::-1], .02, mat if i % 2 else 'white', (u, -d / 2 - .36, 1.9))
        b.box((0, -.35, 0), (w - .1, .95, .8), 'plank'); 
        for k in range(3):
            cx = (k - 1) * w * .3; b.box((cx, -.35, .78), (w * .27, .8, .13), 'wood')
            for i in range(16): b.ball((cx + b.r.uniform(-.1, .1) * w, -.35 + b.r.uniform(-.32, .32), .95), .085, goods[k % len(goods)], 6, 4)


@asset('market', 'buildings', 'Market')
def _(A):
    b = A.part(); pad(b, 12, 11, 'cobble', .08)
    stall(b, -3.2, 2.2, 0, ['food', 'leaf2', 'wheat']); stall(b, 1, 3.1, 0, ['team', 'purple', 'ochre'], 'ochre'); stall(b, -3.8, -1.8, 35, ['wheat', 'food', 'leaf']); stall(b, 3.8, -.6, -55, ['horn', 'brass', 'food'], 'red')
    fountain(b, 0, -.7, .85); b.sack((-1.4, -3.4, .08), .3); b.sack((-.8, -3.6, .08), .28); b.crate((3.2, -3.3, .08), .6, 20); b.barrel((2.4, -3.6, .08)); b.barrel((4.6, 2.2, .08)); b.crate((5, 1.5, .08), .6, 5)
    b.box((4.6, 3.8, 0), (.12, .12, 4), 'wood'); b.banner((4.6, 3.7, 3.9), .8, 1.9)


def fountain(b, x, y, k=1.0):
    with b.at((x, y, .05), None, k):
        b.lathe((0, 0, 0), [(1.65, 0), (1.65, .55), (1.4, .55), (1.4, .2), (.1, .2)], 'cut', 16, smooth=False); b.lathe((0, 0, .42), [(1.4, 0), (.02, .01)], 'water', 16)
        b.lathe((0, 0, .2), [(.28, 0), (.16, .5), (.2, 1), (.8, 1.2), (.85, 1.35), (.7, 1.3), (.14, 1.28), (.1, 1.9), (.3, 2.05), (.05, 2.1)], 'cut', 14)
        b.lathe((0, 0, 1.48), [(.72, 0), (.1, .02)], 'water', 12)
        for i in range(8): a = TAU * i / 8; b.tube([(math.cos(a) * r, math.sin(a) * r, z) for r, z in ((.82, 1.5), (.95, 1.35), (1.05, .45))], [.025, .03, .05], 'foam', 5)


@asset('blacksmith', 'buildings', 'Blacksmith')
def _(A):
    b = A.part(); pad(b, 9.5, 8); b.box((-1.3, .5, 0), (4.4, 4.2, 2.7), 'stone')
    with b.at((-1.3, .5, 0)): b.gable(4.4, 4.2, 2.3, 2.7, 'tile')
    with b.at((-1.3, -1.6, 0)): b.door(-.9, 1, 1.9); b.window(.9, 1, .7, .8, glow=True); b.box((.0, -.4, 2.1), (.06, .8, .06), 'iron'); b.box((0, -.7, 1.4), (.06, .6, .6), 'iron')
    for y in (-1.5, 2.4): b.box((3.3, y, 0), (.24, .24, 2.3), 'timber')
    b.tiles((3.8, -2, 2.1), (3.8, 2.9, 2.1), (.8, 2.9, 3.1), (.8, -2, 3.1), 'tile')
    b.box((1.7, 1.5, 0), (1.5, 1.5, 1.0), 'stone2'); b.box((1.7, 1.5, .95), (1.0, 1.0, .12), 'fire'); b.box((1.7, 2.0, 1), (1.5, .6, 3.4), 'stone2', taper=.7); b.chimney(1.7, 2, 4.3, .5, .8)
    for i in range(14): b.blob((1.7 + b.r.uniform(-.45, .45), 1.4 + b.r.uniform(-.4, .4), 1.08), .1, b.r.choice(['char', 'fire', 'glow']), .4, 2, 6, 4)
    with b.at((2.2, -.6, 0)): b.cyl((0, 0, 0), .32, .55, 'bark', seg=9); b.box((0, 0, .55), (.5, .28, .14), 'iron'); b.box((0, 0, .68), (.3, .18, .14), 'iron'); b.box((0, 0, .8), (.8, .3, .2), 'steel'); b.rod((.38, 0, .9), (.72, 0, .93), .1, 'steel', .01)
    b.barrel((3.5, -2.3, 0)); b.box((-3, -2.4, 0), (1.5, .5, .1), 'wood'); b.beam((-3.7, -2.4, 1.1), (-2.3, -2.4, 1.1), .08, 'wood'); [b.box((x, -2.4, 0), (.1, .1, 1.2), 'wood') for x in (-3.7, -2.3)]
    for i in range(5): b.box((-3.55 + i * .27, -2.45, .15), (.06, .03, .95), 'steel'); b.box((-3.55 + i * .27, -2.45, .9), (.2, .05, .05), 'brass')
    b.blob((-4.1, .8, .2), (.7, .7, .5), 'char', .4); clutter(b, [('logsy', -4.2, -1)])


@asset('academy', 'buildings', 'Academy (research)')
def _(A):
    b = A.part(); pad(b, 11.5, 9.5, 'cobble', .08); b.box((0, 0, 0), (8, 6, .5), 'cut2'); b.box((0, 0, .4), (7.4, 5.4, 4.4), 'stone'); b.gable(7.4, 5.4, 2.5, 4.8, 'slate', .35, wall='stone', beams=False)
    with b.wall_frame(0, 2.7, .5):
        b.door(0, 1.3, 2.4, True)
        for x in (-2.8, -1.6, 1.6, 2.8): b.window(x, 1, .7, 2.3, True, glow=True)
        for x in (-3.6, -2.2, 2.2, 3.6): b.box((x, -.2, -.1), (.32, .5, 3.9), 'cut', taper_y=.5)
    for k in (1, 3):
        with b.wall_frame(k, 3.7, .5): b.window(-1.4, 1, .7, 2.3, True); b.window(1.4, 1, .7, 2.3, True); b.window(0, 4.5, .9, 1.3, True, glow=True)
    with b.at((2.2, .9, 0)):  # observatory
        b.lathe((0, 0, 0), [(1.75, 0), (1.7, 7.4), (1.95, 7.5), (1.95, 7.9)], 'stone', 16, smooth=False); b.ball((0, 0, 7.9), (1.75, 1.75, 1.6), 'bronze', 16, 7, z0=0); b.torus((0, 0, 7.95), 1.78, .08, 'brass', seg=20)
        b.box((0, -1.0, 8.2), (.55, 1.4, 1.3), 'eye', ch=0); b.rod((0, -.7, 8.7), (0, -2.9, 9.7), .2, 'brass', .28, 12); b.torus((0, -2.9, 9.7), .28, .04, 'gold', (65, 0, 0))
        for i in range(6):
            with b.at((0, 0, 5.4), i * 60): b.window(0, 0, 0.5, 1.1, True) if False else b.box((0, -1.71, 0), (.45, .1, 1.1), 'glow', ch=0)
    with b.at((-3.2, -3.6, .05)):  # armillary
        b.lathe((0, 0, 0), [(.4, 0), (.2, .3), (.2, .9), (.35, 1)], 'cut', 10); [b.torus((0, 0, 1.6), .55, .03, 'brass', r, 24) for r in ((90, 0, 0), (0, 25, 0), (90, 0, 60), (60, 30, 0))]; b.ball((0, 0, 1.6), .16, 'gold')
    b.banner((0, -2.9, 4.8), .8, 1.5); clutter(b, [('bush', 4.4, -3), ('bush', -4.5, -2), ('bush', 4.7, 1)])


@asset('guildhall', 'buildings', 'Guildhall (housing and upgrades)')
def _(A):
    b = A.part(); pad(b, 14, 10.5, 'cobble', .08); b.box((0, 0, 0), (10.4, 6.8, 3.2), 'stone'); b.frame_walls(10.8, 7.2, 2.6, 3.2, .15, base_mat='timber'); b.gable(10.8, 7.2, 4, 5.8, 'tile', .5)
    with b.wall_frame(0, 3.4):
        for i in range(5):
            x = -4 + i * 2
            b.door(x, 1.3, 2.6, True) if i == 2 else b.window(x, .7, 1.1, 1.9, True, glow=True)
    with b.wall_frame(0, 3.6, 3.2):
        for i in range(6): b.window(-4.4 + i * 1.76, .8, .75, 1.1, box=i % 2 == 0, glow=i in (1, 4))
    for x in (-3, 0, 3):
        with b.at((x, -2.4, 6.6), 90): b.box((0, 0, -.3), (1.8, 1.4, 1.3), 'plaster'); b.gable(1.8, 1.4, 1, 1, 'tile', .2)
        with b.at((x, -3.3, 6.6)): b.window(0, .1, .6, .7, glow=True)
    for k in (1, 3):
        with b.wall_frame(k, 5.4, 3.2): b.window(-1.8, .8); b.window(0, .8, glow=True); b.window(1.8, .8); b.window(0, 3.2, 1, 1.3, glow=True)
    with b.at((0, .4, 0)): b.box((0, 0, 9.2), (1.5, 1.5, 1.8), 'timber', ch=.05); [b.box((0, 0, 9.5), s, 'glow', ch=0) for s in ((1.0, 1.55, 1), (1.55, 1, 1))]; b.hip(1.5, 1.5, 2.4, 11, 'slate', .25, 0); b.rod((0, 0, 13.3), (0, 0, 14.6), .04, 'brass'); b.flag((0, 0, 14.6), 1.1, .6)
    b.chimney(4, 1.6, 6.5, 3.2); b.chimney(-4, 1.6, 6.5, 3.2); b.banner((-2, -3.75, 5.3), .7, 2); b.banner((2, -3.75, 5.3), .7, 2); clutter(b, [('crate', 5.9, -2.8), ('barrel', 6, -1.9), ('stones', -5.6, -3.7), ('bush', -6, 1)])


@asset('barracks', 'buildings', 'Barracks')
def _(A):
    b = A.part(); pad(b, 13, 11); b.box((0, 2, 0), (10, 4.4, 3.4), 'stone')
    with b.at((0, 2, 0)): b.gable(10, 4.4, 2.5, 3.4, 'slate', .4, wall='stone', beams=False)
    with b.at((0, -.2, 0)):
        b.door(0, 1.6, 2.5, True)
        for x in (-3.8, -2.2, 2.2, 3.8): b.window(x, 1.1, .5, 1.2, True, glow=x in (-2.2, 3.8))
    for x in (-5, 5):
        with b.at((x, 1.2, 0)): b.box((0, 0, 0), (2.4, 2.4, 5.2), 'stone', ch=.05); b.corbels(2.4, 2.4, 4.9); b.box((0, 0, 5.2), (2.8, 2.8, .3), 'cut'); b.merlons(2.8, 2.8, 5.4)
        with b.at((x, 0, 0)): b.window(0, 2.8, .4, 1, True, glow=True)
    b.banner((-1.7, -.35, 2.85), .8, 1.75); b.banner((1.7, -.35, 2.85), .8, 1.75); b.rod((0, 2, 5.9), (0, 2, 8), .06, 'wood'); b.flag((0, 2, 8), 1.5, .9)
    for x in (-3.6, -2.3): dummy(b, x, -2.8)
    rack(b, 2.8, -2.6); b.fence((-6, -4.6, 0), (-1.3, -4.6, 0)); b.fence((1.3, -4.6, 0), (6, -4.6, 0)); clutter(b, [('barrel', 5.2, -2.2), ('crate', 5.3, -3.1)])


def dummy(b, x, y):
    b.box((x, y, 0), (.12, .12, 1.7), 'wood'); b.beam((x - .55, y, 1.25), (x + .55, y, 1.25), .1, 'wood'); b.lathe((x, y, .7), [(.18, 0), (.27, .35), (.2, .7)], 'straw', 9); b.ball((x, y, 1.62), .17, 'linen'); b.torus((x, y, 1.05), .27, .03, 'rope', seg=10, sec=4); b.lathe((x - .5, y - .12, 1.15), [(.3, -.03), (.3, .03)], 'team', 12, rot=(90, 0, 0))


def rack(b, x, y, rot=0):
    with b.at((x, y, 0), rot):
        for q in (-.9, .9): b.box((q, 0, 0), (.1, .1, 1.3), 'wood'); b.box((q, 0, 0), (.1, .7, .1), 'wood')
        for z in (.35, 1.15): b.beam((-.95, 0, z), (.95, 0, z), .08, 'wood')
        for i in range(6): q = -.7 + i * .28; b.rod((q, -.2, .05), (q, .06, 2.1), .025, 'plank', seg=5); b.prism([(-.06, 0), (.06, 0), (0, .3)], .03, 'steel', (q, .07, 2.05))


def target(b, x, y, rot=0):
    with b.at((x, y, 0), rot):
        for q in (-.4, .4): b.beam((q, .1, 0), (q * .5, .1, 1.7), .08, 'wood')
        b.beam((0, .8, 0), (0, .1, 1.6), .08, 'wood')
        for i, m in enumerate(('straw', 'white', 'team', 'white', 'red')): r = .62 - i * .125; b.lathe((0, -.05 - i * .025, 1.05), [(r, -.05), (r, .06)], m, 18, rot=(96, 0, 0), smooth=False)
        for i in range(3): X, Z = b.r.uniform(-.3, .3), 1.05 + b.r.uniform(-.3, .3); b.rod((X, -.1, Z), (X, -.65, Z + .1), .014, 'plank', seg=4); b.box((X, -.62, Z + .06), (.09, .14, .02), 'white', ch=0)


@asset('archery_range', 'buildings', 'Archery Range')
def _(A):
    b = A.part(); pad(b, 12, 10, 'grass'); 
    with b.at((-3.6, 1.6, 0), 90): b.frame_walls(5, 3.4, 2.4); b.gable(5, 3.4, 2, 2.4, 'thatch')
    with b.at((-3.6, -.9, 0)): b.door(0); b.banner((1.2, -.1, 2.7), .6, 1.4)
    with b.at((-1.9, 1.6, 0), 90): b.window(-1.3, 1, box=True, glow=True); b.window(1.3, 1, box=True)
    for y in (-.3, 1.7, 3.6): target(b, 4.4, y, -90 + 0)
    for y in (-1.3, .7, 2.7, 4.4): b.fence((-1, y, 0), (4.8, y, 0), .55) if y in (-1.3, 4.4) else None
    b.box((-.9, 1.6, 0), (.18, 4.6, .9), 'plank')
    for y in (0, 1.6, 3.2): b.cyl((-.5, y, 0), .17, .6, 'leather', seg=8); [b.rod((-.5 + b.r.uniform(-.1, .1), y + b.r.uniform(-.1, .1), .2), (-.5 + b.r.uniform(-.18, .18), y + b.r.uniform(-.18, .18), .98), .014, 'white', seg=4) for _ in range(7)]
    b.lathe((1.6, -3, 0), [(.95, 0), (1, .4), (.5, 1.2), (.06, 1.6)], 'straw', 12); rack(b, -.6, -3.2); clutter(b, [('barrel', -5.1, -1.6), ('bush', 4.8, -3), ('grass', 3, -2.7), ('grass', 2, 1)])


@asset('stables', 'buildings', 'Stables')
def _(A):
    b = A.part(); pad(b, 12, 10); 
    with b.at((0, 2, 0)):
        b.box((0, 1.6, 0), (9, .3, 2.8), 'plank'); 
        for i in range(5):
            x = -4.4 + i * 2.2; b.box((x, 0, 0), (.2, 3.4, 1.5), 'plank'); [b.box((x, y, 0), (.27, .27, 2.8), 'timber') for y in (-1.65, 1.65)]
            if i < 4:
                b.box((x + 1.1, -1.6, 0), (1.9, .14, 1.15), 'wood'); b.beam((x + .2, -1.7, .1), (x + 2, -1.7, 1.05), .1, 'timber'); b.box((x + 1.1, .4, 0), (1.9, 2.2, .3), 'straw')
        b.beam((-4.6, -1.65, 2.75), (4.6, -1.65, 2.75), .28, 'timber'); b.gable(9, 3.7, 2.1, 2.8, 'tile', .5, wall='plank')
        for x, m in ((-3.3, 'horse'), (1.1, 'horse2')):
            b.tube([(x, -.6, 1.2), (x, -1.4, 1.75), (x, -1.75, 2.0)], [.33, .24, .19], m, 8); b.tube([(x, -1.65, 2.1), (x, -2.2, 1.75)], [.17, .1], m, 8); [b.rod((x + q, -1.65, 2.2), (x + q * 1.2, -1.65, 2.4), .05, m, .01, 5) for q in (-.09, .09)]
    b.box((3.6, -2.4, 0), (1.9, .8, .6), 'wood'); b.box((3.6, -2.4, .5), (1.7, .6, .12), 'water', ch=0); b.lathe((-3.7, -2.4, 0), [(.95, 0), (1.05, .4), (.6, 1.1), (.08, 1.5)], 'straw', 12)
    b.fence((-5.4, -4.2, 0), (-1, -4.2, 0)); b.fence((1.4, -4.2, 0), (5.4, -4.2, 0)); b.fence((-5.4, -4.2, 0), (-5.4, 0, 0)); b.fence((5.4, -4.2, 0), (5.4, 0, 0)); b.box((0, .1, 3.4), (1.2, .1, .8), 'plank'); b.sigil((0, 0, 3.8), .65); clutter(b, [('sack', 2, -1), ('barrel', -1, -.6)])


@asset('siege_workshop', 'buildings', 'Siege Workshop')
def _(A):
    b = A.part(); pad(b, 13, 11)
    with b.at((-1, 1.4, 0)): mill_house(b, 8, 5, 3.8, 'tile', 2.8); b.box((-2.4, 1, .7), (3, 2.8, 3), 'stone')
    b.crane((4.8, -1.4, 0), 5, 2.6, 200); b.wheel((-4.6, -2.4, .75), .75, axis='Y'); b.wheel((-3.4, -2.6, .75), .75, axis='Y')
    with b.at((.6, 1, .75)): b.box((0, 0, 0), (2.8, 1.4, .3), 'plank'); b.beam((-1.2, 0, .3), (1.2, 0, 1.5), .22, 'plank'); b.gear((.2, -.6, .8), .6, .14, 12, rot=(90, 0, 0))
    b.gear((-1.9, -1.25, 2.4), .85, .16, 16, rot=(90, 0, 0)); b.gear((-.55, -1.25, 1.9), .52, .16, 10, rot=(90, 0, 0)); b.planks((1.7, -3.6, 0), 5, 2.6, 5); b.logs((-.9, -3.7, 0), 3, 2.4, .18); b.banner((2.6, -1.3, 3.6), .7, 1.8)
    for i in range(3): [b.ball((3.7 + k * .36 + i * .18, -3.6, .18 + i * .3), .18, 'black', 8, 6) for k in range(3 - i)]
    clutter(b, [('barrel', 5.2, 1.4), ('crate', 5.3, 2.4), ('stones', -5, .5)])


@asset('training_grounds', 'buildings', 'Training Grounds')
def _(A):
    b = A.part(); pad(b, 12, 11, 'sand'); 
    for a, c in (((-5.4, -4.8), (-1.2, -4.8)), ((1.2, -4.8), (5.4, -4.8)), ((5.4, -4.8), (5.4, 4.8)), ((5.4, 4.8), (-5.4, 4.8)), ((-5.4, 4.8), (-5.4, -4.8))): b.fence((*a, 0), (*c, 0), 1)
    [dummy(b, x, -1.5) for x in (-3.8, -2.2)]; [target(b, x, 3.9) for x in (2, 3.8)]; rack(b, 3.6, -3.4); rack(b, -3.4, -3.6)
    with b.at((-2.6, 2.8, 0)):
        for x in (-1.6, 1.6): [b.box((x, y, 0), (.16, .16, 2.2), 'timber') for y in (-1, 1)]
        b.surf(lambda u, v: ((u - .5) * 3.9, (v - .5) * 2.8, 2.2 + .7 * (1 - abs(v - .5) * 2) - .06 * math.sin(u * 12)), 10, 6, 'team', mats=lambda i, j: 'team' if i % 4 < 2 else 'white'); b.box((0, 0, 0), (2.2, .9, .8), 'plank'); b.surf(lambda u, v: ((u - .5) * 1.4, (v - .5) * .7, .83), 2, 2, 'parchment')
    b.box((2.4, .3, 0), (.2, .2, 2.3), 'wood'); b.beam((1.4, .3, 2.2), (3.4, .3, 2.2), .14, 'wood'); b.lathe((1.5, .15, 1.8), [(.36, -.03), (.36, .04)], 'team', 12, rot=(90, 0, 0)); b.rod((3.3, .3, 2.1), (3.3, .3, 1.4), .02, 'rope', seg=4); b.sack((3.3, .3, .85), .22)
    for x in (-1.3, 1.3): b.box((x, -4.8, 0), (.25, .25, 3), 'timber')
    b.beam((-1.6, -4.8, 3), (1.6, -4.8, 3), .25, 'timber'); b.banner((0, -4.95, 2.95), .9, 1.1)


@asset('hospital', 'buildings', 'Hospital')
def _(A):
    b = A.part(); pad(b, 11, 9); b.box((0, 0, 0), (7, 5, 3), 'stone'); b.gable(7, 5, 2.7, 3, 'tile', .4, wall='plaster')
    with b.at((0, -2.5, 0)):
        b.door(0, 1.3, 2.2, True); [b.window(x, 1, .7, 1.2, True, glow=True) for x in (-2.5, -1.3, 1.3, 2.5)]
    with b.at((0, -2.9, 2.7), 90): b.box((0, 0, 0), (1.3, 2, 1.1), 'plaster'); b.gable(1.3, 2, 1.1, 1.1, 'tile', .25)
    with b.at((0, -3.62, 3.55)): b.box((0, 0, -.3), (.2, .1, .8), 'red', ch=0); b.box((0, 0, 0), (.7, .1, .2), 'red', ch=0)
    b.hip(1.2, 1.2, 1.5, 7, 'slate', .2, 0); b.box((0, 0, 5.3), (1.2, 1.2, 1.7), 'plaster'); [b.box((0, 0, 5.9), s, 'eye', ch=0) for s in ((.7, 1.25, .9), (1.25, .7, .9))]
    for x in range(4): b.box((-3.8 + x * .9, -3.7, 0), (.7, .9, .18), 'soil'); [b.leaves((-3.8 + x * .9, -4 + k * .3, .25), .16, b.r.choice(['leaf', 'leaf2']), 18, .06, mats=['leaf2', 'leaf', ['pink', 'white', 'purple', 'ochre'][x]]) for k in range(3)]
    for y in (-3.9,): b.surf(lambda u, v: (1.6 + u * 2.6, -4.3 + v * .9, 1.6 + .1 * math.sin(u * 6)), 6, 2, 'white'); [b.box((x, y0, 0), (.08, .08, 1.6), 'wood') for x in (1.6, 4.2) for y0 in (-4.3, -3.4)]
    b.box((2.9, -3.85, .3), (1.9, .6, .12), 'white'); [b.box((x, -3.85, 0), (.08, .5, .32), 'wood') for x in (2.1, 3.7)]; clutter(b, [('barrel', 4.1, -1.3), ('bush', -4.3, .4)])


@asset('royal_academy', 'buildings', 'Royal Academy (elite training)')
def _(A):
    b = A.part(); pad(b, 14, 12, 'cobble', .08); b.box((0, .6, 0), (10.5, 7.5, .6), 'cut2'); b.box((0, .8, .5), (9.6, 6.6, 4), 'stone'); b.box((0, .8, 4.4), (10, 7, .35), 'cut')
    with b.at((0, .8, 4.7)): b.hip(9.8, 6.8, 2.4, 0, 'slate', .3)
    for i in range(6): x = -3.75 + i * 1.5; b.lathe((x, -3.1, .55), [(.34, 0), (.34, .15), (.25, .25), (.21, 3.2), (.34, 3.4), (.36, 3.6)], 'cut', 12)
    b.box((0, -2.9, 4.15), (8.8, 1.5, .5), 'cut'); b.prism([(-4.5, 0), (4.5, 0), (0, 1.7)], 1.4, 'cut', (0, -2.9, 4.65)); b.sigil((0, -3.66, 5.3), 1.05, 'gold', depth=.1)
    for i in range(4): b.box((0, -3.6 - i * .33, 0), (9 - i * .1, .5, .55 - i * .14), 'cut')
    with b.at((0, -2.5, .5)): b.door(0, 1.5, 2.6, True); [b.window(x, .7, .8, 1.9, True, glow=True) for x in (-3.3, -1.7, 1.7, 3.3)]
    b.lathe((0, 1, 6.3), [(1.9, 0), (1.9, 1.7), (2.1, 1.8), (2.1, 2)], 'stone', 16, smooth=False); b.ball((0, 1, 8.3), (1.95, 1.95, 2), 'slate', 16, 8, z0=0); b.lathe((0, 1, 10.2), [(.4, 0), (.35, .7), (.05, 1.3)], 'gold', 10); b.rod((0, 1, 11.3), (0, 1, 12.8), .05, 'brass'); b.flag((0, 1, 12.8), 1.3, .75)
    for i in range(8):
        with b.at((0, 1, 6.7), i * 45): b.box((0, -1.9, 0), (.5, .1, 1), 'glow', ch=0)
    for x in (-5.6, 5.6): b.box((x, -3.7, 0), (1, 1, 1.1), 'cut'); lion(b, x, -3.7, 1.1)
    for k in (1, 3):
        with b.wall_frame(k, 4.8, .5): [b.window(x - (.8 if k == 1 else -.8) * 0, .8, .8, 1.9, True) for x in (-1.6, 1, 2.6)]
    b.banner((-2.5, -3.75, 4.1), .65, 1.9); b.banner((2.5, -3.75, 4.1), .65, 1.9); clutter(b, [('bush', -6, 0), ('bush', 6, 0), ('bush', 6, 2)])


def lion(b, x, y, z):
    with b.at((x, y, z)):
        b.tube([(0, .4, .25), (0, 0, .4), (0, -.2, .75)], [.24, .26, .24], 'cut', 9); b.ball((0, -.3, 1.0), .27, 'cut', 10, 7); b.ball((0, -.5, .95), .14, 'cut', 8, 6); [b.rod((q, -.3, 0), (q, -.22, .6), .09, 'cut', seg=7) for q in (-.16, .16)]; [b.ball((q, .3, .18), (.13, .25, .18), 'cut', 7, 5) for q in (-.22, .22)]


@asset('waterwheel_workshop', 'buildings', 'Waterwheel Workshop (power)')
def _(A):
    b = A.part(); pad(b, 11, 9); b.box((-1, 0, 0), (7.4, 5.6, .9), 'stone')
    with b.at((-1, 0, .3)): mill_house(b, 6.6, 4.8, 3.9, 'tile', 2.6); b.box((-1.7, .6, .6), (2.8, 3.2, 3.2), 'plaster'); b.box((0, 0, 2.6), (6.4, 4.6, .18), 'plank')
    b.gear((-.4, -2.2, 2.2), .95, .18, 18, rot=(90, 0, 0)); b.gear((1.1, -2.2, 3.0), .6, .18, 12, rot=(90, 0, 0)); b.gear((-2, -2.25, 1.8), .55, .16, 11, rot=(90, 0, 0)); b.rod((1.1, -2.2, 3), (3.6, -2.2, 3), .1, 'iron')
    b.box((3.9, 0, .02), (2.2, 9.4, .12), 'water', ch=0); [b.box((x, 0, 0), (.4, 9.2, .55), 'stone2') for x in (2.75, 5.15)]
    b.box((3.95, 3, 4.1), (1.2, 4.2, .12), 'plank'); [b.box((x, 3, 4.1), (.1, 4.2, .4), 'plank') for x in (3.35, 4.55)]; b.box((3.95, 3, 4.2), (1.0, 4.1, .16), 'water', ch=0); [b.box((x, y, 0), (.2, .2, 4.1), 'timber') for x in (3.4, 4.5) for y in (2.9, 4.8)]
    b.surf(lambda u, v: (3.5 + u * .9, .95 - .35 * math.sin(v * 1.5) - .55 * v, 4.3 - 4.1 * v * v), 5, 8, 'foam'); b.crane((-3.9, -3.2, 0), 3.8, 2, -20)
    b.box((1.6, -3.4, 0), (1.8, .8, .8), 'plank'); b.surf(lambda u, v: (1 + u * 1.2, -3.7 + v * .6, .83), 2, 2, 'parchment'); b.banner((-4.4, -2.55, 4), .7, 1.7); clutter(b, [('barrel', -4.9, -.6), ('crate', -4.9, .4)])
    waterwheel(A, 3.95, 0, 2.35, 2.05)


@asset('smelter', 'buildings', 'Smelter and Mint (refinery)')
def _(A):
    b = A.part(); pad(b, 12, 9.6); b.box((-1.6, .6, 0), (6, 4.6, 3.1), 'stone')
    with b.at((-1.6, .6, 0)): b.gable(6, 4.6, 2.3, 3.1, 'tile', .4, wall='stone', beams=False)
    with b.at((-1.6, -1.7, 0)): b.door(-1.6, 1.2, 2.1, True); b.window(.4, 1, .6, 1, True, glow=True); b.window(1.8, 1, .6, 1, True, glow=True)
    b.lathe((3.2, .8, 0), [(2, 0), (1.9, .8), (1.35, 3.4), (.95, 5.4), (1.05, 5.5), (1.05, 6.2), (.75, 6.2), (.7, 5.5)], 'stone2', 16, smooth=False); [b.torus((3.2, .8, z), r, .07, 'iron', seg=18, sec=4) for z, r in ((1.5, 1.76), (3.2, 1.41), (4.8, 1.1))]
    with b.at((3.2, -.95, 0)): b.door(0, .9, 1.2, True); b.box((0, -.13, .05), (.75, .1, .85), 'fire', ch=0)
    b.box((3.2, -1.8, .02), (.5, 1.4, .1), 'glow', ch=0); b.box((3.2, -3, 0), (1.6, 1.1, .35), 'cut2'); [b.box((2.8 + i * .4, -3, .32), (.3, .7, .08), 'glow', ch=0) for i in range(3)]
    b.lathe((3.2, .8, 6.1), [(.72, 0), (.01, .05)], 'fire', 12); b.smoke((3.2, .8, 6.6), 1.4, 'smoke')
    for i in range(3): [b.box((-4 + k * .5 + i * .25, -3.3, .05 + i * .17), (.42, .8, .16), 'gold', taper=.8) for k in range(4 - i)]
    for i in range(12): b.blob((.4 + b.r.uniform(-.7, .7), -3.4 + b.r.uniform(-.4, .4), .16), .24, b.r.choice(['bronze', 'gold', 'rock']), .5, 2, 7, 5)
    b.chimney(-3.4, 1.4, 4, 2.3); b.banner((-1.6, -1.85, 3), .6, 1.0); clutter(b, [('barrel', -5.1, -1.3), ('crate', 1.4, -2.2)]); b.beam((1.3, .8, 4.4), (2.2, .8, 3.6), .5, 'plank')


@asset('shipyard', 'buildings', 'Harbour and Shipyard')
def _(A):
    b = A.part(); b.box((0, 3, 0), (13, 7, 1), 'stone2'); b.box((0, 3, .98), (12.8, 6.8, .1), 'cobble', ch=0)
    with b.at((-3, 3.6, 1.05)): b.frame_walls(6, 4.4, 2.8); b.gable(6, 4.4, 2.4, 2.8, 'tile')
    with b.at((-3, 1.4, 1.05)): b.door(-1.5, 1.2, 2); b.window(.4, 1, .7, .8, glow=True); b.window(1.8, 1, .7, .8, shutters=True); b.banner((-.45, -.12, 2.7), .6, 1.4)
    for i in range(24): b.box((-3 + b.r.uniform(-.05, .05), -.7 - i * .3, .82), (2.4, .27, .12), 'plank')
    for y in (-1, -3.2, -5.4, -7.4): [b.rod((x, y, -.8), (x, y, 1.35), .16, 'bark', seg=8) for x in (-4.2, -1.8)]
    [b.torus((-1.8, y, 1.15), .2, .05, 'rope', seg=10) for y in (-3.2, -7.4)]
    for i in range(20): b.beam((1, .4 - i * .4, .85 - i * .075), (6, .4 - i * .4, .85 - i * .075), .3, 'plank', h=.12)
    with b.at((3.5, -2.9, 1.1), (10.5, 0, 0)):  # hull in frame
        b.beam((0, -3.3, .1), (0, 3.1, .1), .24, 'timber'); b.beam((0, -3.3, .1), (0, -4.1, 1.7), .22, 'timber'); b.beam((0, 3.1, .1), (0, 3.4, 1.7), .22, 'timber')
        for i in range(11):
            y = -2.9 + i * .58; w = 1.35 * math.sqrt(max(.1, 1 - ((y - .3) / 4) ** 2)); b.tube([(-w, y, 1.55), (-w * .95, y, .9), (-w * .5, y, .3), (0, y, .12), (w * .5, y, .3), (w * .95, y, .9), (w, y, 1.55)], .075, 'fresh', 5)
        for z, k in ((.4, .6), (.75, .88), (1.1, .97)): [b.tube([(sg * k * 1.38 * math.sqrt(max(.02, 1 - ((-3.2 + j * .8 - .3) / 4) ** 2)), -3.2 + j * .8, z) for j in range(8 if sg > 0 else 5)], .06, 'plank', 4) for sg in (-1, 1)]
    b.crane((5.2, 1.8, 1.05), 5, 2.8, 215); b.logs((2.1, 4.8, 1.05), 4, 3, .2); b.planks((5, 4.8, 1.05), 5, 2.2, 80)
    for x, y in ((-.0, 1), (.7, 1.4)): b.barrel((x, y, 1.05))
    b.crate((-5.7, .6, 1.05), .7, 10); b.crate((-5.6, 1.5, 1.05), .6, 30); b.surf(lambda u, v: (-3.6 + u * 1.2, -4 + v * 1.4, .98 + .05 * math.sin(u * 20) * math.sin(v * 17)), 8, 8, 'rope')


@asset('glider_tower', 'buildings', 'Glider Tower (airfield)')
def _(A):
    b = A.part(); pad(b, 9, 9)
    H = 6.2
    for x in (-1, 1):
        for y in (-1, 1): b.beam((x * 2.7, y * 2.7, 0), (x * 2, y * 2, H), .32, 'timber')
    for z, r in ((.15, 2.68), (2.2, 2.45), (4.2, 2.23)):
        for k in range(4):
            with b.at((0, 0, z), k * 90): b.beam((-r, -r, 0), (r, -r, 0), .2, 'timber'); b.beam((-r, -r, 0), (r * .92, -r * .92, 2), .14, 'timber'); b.beam((r, -r, 0), (-r * .92, -r * .92, 2), .14, 'timber')
    for i in range(20): b.box((-2.85 + i * .3, 0, H), (.28, 5.6, .14), 'plank')
    for i in range(12): b.box((0, -2.9 - i * .28, H + .02 + i * .05), (2.6, .26, .1), 'plank')
    [b.beam((x, -2, H - 1.6), (x, -5.8, H + .4), .2, 'timber') for x in (-1, 1)]; b.fence((-2.8, 2.7, H + .1), (2.8, 2.7, H + .1), .9); [b.fence((x, -2.6, H + .1), (x, 2.7, H + .1), .9) for x in (-2.8, 2.8)]
    for i in range(18): b.box((3.0 + .0, 2.2 - i * .3, .1 + (17 - i) * .345), (.9, .3, .09), 'plank')
    [b.beam((x, 2.4, H), (x, -3.1, 0), .14, 'timber') for x in (2.62, 3.4)]; b.gear((-1.8, 1.2, H + .8), .6, .14, 12, rot=(0, 90, 0)); b.box((-1.8, 1.2, H + .1), (.6, .8, .5), 'wood')
    b.rod((2.4, 2.4, H), (2.4, 2.4, H + 3), .06, 'wood'); b.flag((2.4, 2.4, H + 3), 1.3, .7); b.banner((-1.9, -2.95, H), .8, 1.9)
    with b.at((-.2, .9, 0)): b.box((0, 0, 0), (2.8, 2.6, 2), 'plank', ch=0); b.gable(2.8, 2.6, .5, 2, 'plank', .2, wall='plank')
    clutter(b, [('barrel', -3.4, -2.6), ('crate', -3.7, -1.6), ('planks', .5, -3.6)])


@asset('lighthouse', 'buildings', 'Lighthouse (naval detection)')
def _(A):
    b = A.part()
    for i in range(11): a = TAU * i / 11; b.blob((math.cos(a) * 2.6, math.sin(a) * 2.6, .2), b.r.uniform(.7, 1.2), 'rock', .4, 2, 9, 6)
    b.lathe((0, 0, 0), [(2.6, 0), (2.5, 1)], 'stone2', 18, smooth=False)
    for i in range(5): z = 1 + i * 1.7; b.lathe((0, 0, z), [(1.9 - i * .17, 0), (1.9 - (i + 1) * .17, 1.7)], 'team' if i % 2 else 'plaster', 18, smooth=False)
    b.lathe((0, 0, 9.4), [(1.1, 0), (1.7, .25), (1.7, .45), (1, .45)], 'cut', 18, smooth=False); [b.box((math.cos(TAU * i / 14) * 1.62, math.sin(TAU * i / 14) * 1.62, 9.8), (.05, .05, .6), 'iron') for i in range(14)]; b.torus((0, 0, 10.4), 1.62, .035, 'iron', seg=20, sec=4)
    b.cyl((0, 0, 9.8), .75, 1.6, 'glow', seg=10, smooth=False); [b.box((math.cos(TAU * i / 8) * .82, math.sin(TAU * i / 8) * .82, 9.8), (.1, .1, 1.65), 'iron') for i in range(8)]; b.cone(1.05, 1.4, 11.4, 'slate')
    with b.at((0, -1.9, 1)): b.door(0, .9, 1.7, True)
    for i in range(3): b.box((0, -2.5 - i * .3, 0), (1.5, .35, 1 - i * .3), 'cut')
    for z in (4.2, 7.4): b.box((0, -1.62 + (z - 4.2) * .1, z), (.4, .2, .7), 'eye')


@asset('command_wagon_deployed', 'buildings', 'Field Headquarters (deployed command wagon)')
def _(A):
    b = A.part(); pad(b, 10, 9)
    def tent(x, y, w, d, h, rot, m='team'):
        with b.at((x, y, 0), rot):
            b.surf(lambda u, v: ((u - .5) * w * (1.12 - .12 * math.sin(v * math.pi)), (abs(v - .5) * 2) ** 1.25 * d / 2 * (1 if v > .5 else -1), h * (1 - (abs(v - .5) * 2) ** .9)), 12, 14, m, mats=lambda i, j: m if i // 2 % 2 == 0 else 'white')
            for q in (-w / 2, w / 2): b.rod((q, 0, 0), (q, 0, h + .5), .06, 'wood'); b.ball((q, 0, h + .5), .09, 'brass')
            for sx in (-1, 1): [b.rod((sx * w / 2, sy * d * .35, h * .4), (sx * (w / 2 + .9), sy * d * .8, 0), .018, 'rope', seg=4) for sy in (-1, 1)]
    tent(0, 1.5, 5, 4.4, 3.4, 0); tent(-3.3, -1.7, 2.4, 2.4, 1.9, 60)
    b.box((1.4, -1.9, 0), (2, 1.1, .8), 'plank'); b.surf(lambda u, v: (.7 + u * 1.4, -2.3 + v * .8, .84 + .02 * math.sin(u * 9)), 4, 2, 'parchment'); [b.box((1.1 + i * .3, -1.9 + .1 * i, .84), (.1, .1, .15), m) for i, m in enumerate(('team', 'red', 'team'))]
    for a in range(5): b.beam((-.6, -3, .1), (-.6 + math.cos(a * 1.25) * .45, -3 + math.sin(a * 1.25) * .45, .1), .1, 'bark')
    [b.ball((-.6, -3, .3), (.2, .2, .35), m, 6, 5) for m in ('fire', 'glow')]; [b.blob((-.6 + math.cos(i) * .6, -3 + math.sin(i) * .6, .08), .15, 'rock') for i in range(7)]
    with b.at((3.6, .8, 0), 80): [b.wheel((q * .9, y, .6), .6) for q in (-1, 1) for y in (-1, 1)]; b.box((0, 0, .7), (1.5, 3.2, .8), 'plank')
    b.rod((0, -.8, 0), (0, -.8, 5.6), .07, 'wood'); b.flag((0, -.8, 5.6), 1.9, 1.1); rack(b, 3.3, -2.9); clutter(b, [('crate', -4.2, .7), ('barrel', 4.4, -1.6), ('sack', -2, -3.4)])


# ------------------------------------------------------------------ defenses
@asset('watchtower', 'defenses', 'Watchtower (Tier I)')
def _(A):
    b = A.part(); pad(b, 4.8, 4.8); H = 5.2
    for x in (-1, 1):
        for y in (-1, 1): b.beam((x * 1.45, y * 1.45, 0), (x * 1, y * 1, H), .26, 'timber'); b.box((x * 1.1, y * 1.1, H), (.16, .16, 2), 'timber')
    for k in range(4):
        with b.at((0, 0, 0), k * 90):
            b.beam((-1.4, -1.4, .3), (1.2, -1.2, 2.6), .13, 'timber'); b.beam((1.4, -1.4, .3), (-1.2, -1.2, 2.6), .13, 'timber'); b.beam((-1.23, -1.23, 2.6), (1.23, -1.23, 2.6), .18, 'timber'); b.beam((-1.2, -1.2, 2.7), (1.02, -1.02, H), .13, 'timber')
            b.box((0, -1.25, H + .1), (2.6, .1, .75), 'plank'); b.beam((-1.35, -1.27, H + .9), (1.35, -1.27, H + .9), .12, 'timber')
    b.box((0, 0, H - .05), (2.8, 2.8, .18), 'plank'); b.hip(2.4, 2.4, 1.6, H + 2, 'thatch' if False else 'tile', .35, 0); b.rod((0, 0, H + 3.5), (0, 0, H + 4.6), .04, 'wood'); b.flag((0, 0, H + 4.6), .95, .5)
    [b.rod((x, -1.85, 0), (x, -1.1, H), .05, 'plank', seg=5) for x in (-.28, .28)]; [b.beam((-.28, -1.82 + i * .068, .3 + i * .45), (.28, -1.82 + i * .068, .3 + i * .45), .05, 'plank') for i in range(11)]


@asset('outpost', 'defenses', 'Outpost')
def _(A):
    b = A.part(); pad(b, 7.5, 7.5); b.box((0, .8, 0), (3, 3, 2.2), 'stone'); b.box((0, .8, 2.2), (3.6, 3.6, .2), 'plank')
    with b.at((0, .8, 2.4)): b.box((0, 0, 0), (3.1, 3.1, 1.9), 'plank', ch=0); b.hip(3.1, 3.1, 1.6, 1.9, 'tile', .4, 0)
    with b.at((0, .8, 0)):
        for k in range(4):
            with b.wall_frame(k, 1.55, 2.4): b.window(0, .7, 1, .6); [b.box((q * 1.5, 0, 0), (.2, .2, 1.9), 'timber') for q in (-1, 1)]
    with b.at((0, -.7, 0)): b.door(0, .9, 1.7)
    for i in range(22):
        a = TAU * i / 22 - math.pi / 2
        if i in (0, 1, 21): continue
        b.box((math.cos(a) * 3.3, math.sin(a) * 3.3, 0), (.26, .26, 1.2), 'bark'); b.lathe((math.cos(a) * 3.3, math.sin(a) * 3.3, 1.2), [(.16, 0), (.02, .3)], 'cutwood', 6)
    b.rod((0, .8, 5.7), (0, .8, 7.2), .05, 'wood'); b.flag((0, .8, 7.2), 1.2, .7); clutter(b, [('barrel', 2, -1), ('crate', -2, -1.1)])


def stone_tower(A, top, h=6.5, r=1.75):
    b = A.part(); pad(b, 5.6, 5.6); b.tower(r, h, roof=None, slits=True); b.lathe((0, 0, h + .02), [(r * 1.1, 0), (.01, .02)], 'cut2', 18)
    with b.at((0, -r * 1.12, 0)): b.door(0, .9, 1.8, True)
    b.banner((0, -r * 1.02, h - .4), .75, 1.9)
    return b, h


@asset('archer_tower', 'defenses', 'Archer Tower')
def _(A):
    b, h = stone_tower(A, None)
    for i in range(4): a = TAU * i / 4 + .78; b.box((math.cos(a) * 1.4, math.sin(a) * 1.4, h), (.18, .18, 2.3), 'timber')
    b.cone(1.95, 2.8, h + 2.2, 'slate'); [b.cyl((x, y, h), .14, .6, 'leather', seg=7) for x, y in ((.6, .4), (-.6, .5))]


@asset('ballista_tower', 'defenses', 'Ballista Tower')
def _(A):
    b, h = stone_tower(A, None, 6, 1.9); b.cyl((0, 0, h), .6, .5, 'wood'); s = A.part('ballista', (0, 0, h + .55)); s.ao = False; bow_engine(s, 1.0); s.anim = keys('rotation_euler', 2, (1, 0), (48, 40), (96, -40), (120, 0))


@asset('cannon_tower', 'defenses', 'Cannon Tower')
def _(A):
    b, h = stone_tower(A, None, 5.4, 2.1); s = A.part('cannon', (0, 0, h + .1)); s.ao = False
    s.box((0, 0, 0), (.9, 1.7, .4), 'wood'); [s.wheel((x, y, .28), .28, .1, 0) for x in (-.5, .5) for y in (-.5, .5)]
    with s.at((0, -.2, .75), (-3, 0, 0)): barrel_gun(s, 1.9, .24)
    for i in range(3): b.ball((.9 + i * .1, .6 - i * .3, h + .18), .15, 'black', 8, 6)


def barrel_gun(b, L, r, mat='bronze'):
    """Muzzle toward -Y."""
    b.lathe((0, 0, 0), [(r * .2, -L * .42), (r * .5, -L * .37), (r * .3, -L * .34), (r * 1.15, -L * .32), (r * 1.15, -L * .26), (r, -L * .25), (r * .9, L * .05), (r * 1.0, L * .06), (r * 1.0, L * .10), (r * .8, L * .11), (r * .68, L * .52), (r * .95, L * .55), (r * .95, L * .61), (r * .52, L * .61), (r * .5, L * .5)], mat, 14, rot=(90, 0, 0)); b.rod((-r * 1.7, 0, 0), (r * 1.7, 0, 0), r * .28, mat, seg=8)
    b.lathe((0, 0, 0), [(r * .5, L * .54), (.002, L * .545)], 'eye', 10, rot=(90, 0, 0))


def bow_engine(b, k=1.0):
    with b.at((0, 0, 0), None, k):
        b.box((0, 0, .3), (.3, 2.6, .22), 'plank'); b.box((0, 0, 0), (.4, .5, .35), 'wood'); b.box((0, -1, .22), (1.1, .3, .5), 'wood'); [b.cyl((x, -1, .12), .13, .75, 'rope', seg=8) for x in (-.42, .42)]
        for q in (-1, 1): b.tube([(q * .42, -1.0, .5), (q * 1.0, -1.05, .5), (q * 1.45, -.75, .5)], [.085, .075, .05], 'fresh', 6); b.rod((q * 1.45, -.75, .5), (0, .55, .5), .018, 'rope', seg=4)
        b.rod((0, .6, .53), (0, -1.6, .53), .035, 'plank', seg=6); b.prism([(-.09, 0), (.09, 0), (0, .32)], .05, 'steel', (0, -1.6, .53), (90, 0, 0)); b.rod((-.35, 1.1, .4), (.35, 1.1, .4), .07, 'iron')


@asset('fortress', 'defenses', 'Fortress')
def _(A):
    b = A.part(); pad(b, 15, 15, 'dirt'); W = 9.5
    b.box((0, 0, 0), (W, W, .5), 'stone2')
    for k in range(4):
        with b.wall_frame(k, W / 2):
            b.box((0, .5, 0), (W, 1, 4.6), 'stone')
            if k: [b.window(x, 2, .3, 1, True) for x in (-1.5, 1.5)]
        c = [(-1, -1), (1, -1), (1, 1), (-1, 1)][k]
        with b.at((c[0] * W / 2, c[1] * W / 2, 0)): b.tower(1.5, 6.4, roof='slate', flag=k in (0, 1))
    b.corbels(W, W, 4.2); b.merlons(W + .3, W + .3, 4.6); b.box((0, 0, 0), (W - 2.6, W - 2.6, 7.6), 'stone'); b.corbels(W - 2.6, W - 2.6, 7.2); b.merlons(W - 2.2, W - 2.2, 7.6)
    with b.at((0, 0, 7.6)): b.hip(4.6, 4.6, 2.8, .9, 'slate', .2, 0); b.box((0, 0, 0), (4.4, 4.4, 1), 'stone'); b.rod((0, 0, 3.6), (0, 0, 5.6), .06, 'brass'); b.flag((0, 0, 5.6), 1.7, 1)
    with b.at((0, -W / 2, 0)):
        b.box((0, -.4, 0), (4, 1.4, 5.4), 'stone'); b.corbels(0.01, .01, -5)
        with b.at((0, -.4, 0)): b.merlons(4.1, 1.5, 5.4)
        with b.at((0, -1.1, 0)): b.door(0, 2, 3, True); [b.banner((x, -.14, 4.9), .7, 2.4) for x in (-1.5, 1.5)]
    with b.wall_frame(0, (W - 2.6) / 2, 4.6): [b.window(x, 1, .5, 1.2, True, glow=True) for x in (-2, 2)]
    with b.wall_frame(1, (W - 2.6) / 2, 4.6): [b.window(x, 1, .5, 1.2, True, glow=True) for x in (-2, 0, 2)]


@asset('castle', 'defenses', 'Castle (Tier IV royal seat)')
def _(A):
    b = A.part(); pad(b, 25, 23, 'grass', .1); W, Dp = 17, 15
    for i in range(26):
        a = TAU * i / 26
        if abs(a - math.pi * 1.5) < .3: continue
        b.blob((math.cos(a) * W * .62, math.sin(a) * Dp * .64, .3), b.r.uniform(.8, 1.5), 'rock', .4, 2, 9, 6)
    b.box((0, 0, 0), (W + .8, Dp + .8, .9), 'stone2', taper=.97); b.box((0, 0, .85), (W, Dp, .1), 'cobble', ch=0)
    for k in range(4):
        L, o = (W, Dp / 2) if k % 2 == 0 else (Dp, W / 2)
        with b.wall_frame(k, o, .8):
            b.box((0, .55, 0), (L, 1.1, 4.8), 'stone')
            for i in range(5):
                x = -L * .36 + L * .18 * i
                if k or abs(x) > 2.4: b.box((x, -.02, 2.2), (.18, .1, 1), 'eye', ch=0); b.box((x, -.12, -.2), (.7, .6, 3.4), 'stone', taper_y=.2) if i % 2 else None
    with b.at((0, 0, .8)): b.corbels(W, Dp, 4.4); b.merlons(W + .3, Dp + .3, 4.8)
    for x, y, h, r, f in ((-W / 2, -Dp / 2, 8, 2, 1), (W / 2, -Dp / 2, 8, 2, 1), (W / 2, Dp / 2, 9.5, 2.1, 0), (-W / 2, Dp / 2, 9.5, 2.1, 0)):
        with b.at((x, y, .6)): b.tower(r, h, flag=bool(f), rh=4.6)
    for x in (-2.7, 2.7):
        with b.at((x, -Dp / 2 - .3, .3)): b.tower(1.35, 7.4, rh=3.4)
    with b.at((0, -Dp / 2, 0)):
        b.box((0, .2, .5), (4.2, 2.2, 6.6), 'stone')
        with b.at((0, .2, 7.1)): b.merlons(4, 2.3, 0)
        with b.at((0, -.9, .85)):
            b.door(0, 2.5, 3.9, True)
            for i in range(7): b.box((-1.05 + i * .35, -.2, 1.5), (.07, .07, 2.0), 'iron', ch=0)
            for z in (1.9, 2.5, 3.1): b.box((0, -.2, z), (2.2, .06, .07), 'iron', ch=0)
            b.sigil((0, -.2, 5), 1.3, 'gold', depth=.12)
    for i in range(7): b.box((0, -Dp / 2 - 1.3 - i * .42, 0), (3.6, .46, .92 - i * .13), 'cut')
    for x in (-5.4, 5.4): b.banner((x, -Dp / 2 - .2, 5.1), 1.2, 3.2)
    with b.at((0, 2, .8)):  # keep
        b.box((0, 0, 0), (9, 6.6, 8.2), 'stone', ch=.06); b.corbels(9, 6.6, 7.8); b.merlons(9.4, 7, 8.2); b.box((0, 0, 8.2), (7.6, 5.2, 1), 'stone'); b.hip(7.6, 5.2, 3.8, 9.2, 'slate')
        for x in (-4.5, 4.5):
            for y in (-3.3, 3.3):
                with b.at((x, y, 0)): b.tower(1.1, 11 if y > 0 else 9.6, rh=3.2, flag=y < 0, seg=14)
        with b.at((0, -3.3, 0)):
            b.door(0, 1.6, 2.8, True); [b.window(x, 4.2, .8, 2.2, True, glow=True) for x in (-2.6, -1.0, 1.0, 2.6)]; b.banner((-2.3, -.2, 4), .8, 2); b.banner((2.3, -.2, 4), .8, 2)
        with b.wall_frame(1, 4.5): [b.window(x, 4.2, .8, 2, True, glow=True) for x in (-1.6, 0, 1.6)]
        with b.at((-1.4, 1.2, 0)): b.box((0, 0, 0), (3.4, 3.4, 14), 'stone', ch=.06); b.corbels(3.4, 3.4, 13.6); b.merlons(3.8, 3.8, 14); b.hip(3, 3, 3.6, 14.6, 'slate', .1, 0); b.rod((0, 0, 18), (0, 0, 20.4), .07, 'brass'); b.flag((0, 0, 20.4), 2.2, 1.25)
        with b.at((-1.4, -.5, 0)): b.window(0, 11, .7, 1.7, True, glow=True)
    for x, y in ((-6, -4.4), (6, -4.4), (-6.2, 1), (6.2, 1)): cypress(b, x, y, .9, 2.8)
    fountain(b, -3.6, -4.2, .7); b.leaves((3.6, -4.2, 1.3), (.9, .7, .5), 'leaf', 120, .12, mats=['leaf', 'leaf2', 'pink', 'white'])


# ---- wall kit: 4 m modules along X
def palisade_logs(b, L, h=2.6, ruin=False, x0=None):
    n = round(L / .3)
    for i in range(n):
        x = -L / 2 + .15 + i * L / n; H = h * b.r.uniform(.94, 1.06); t = b.r.uniform(-2, 2)
        if ruin and abs(x) < 1.1: H = b.r.uniform(.2, .8)
        with b.at((x, b.r.uniform(-.03, .03), 0), (t, t, 0)):
            b.rod((0, 0, 0), (0, 0, H), .165, 'bark', seg=7); b.lathe((0, 0, H), [(.16, 0), (.015, .34)], 'cutwood', 7, smooth=False)
    if not ruin:
        for z in (.8, 1.9): b.beam((-L / 2, .2, z), (L / 2, .2, z), .13, 'plank')
        for x in (-L * .3, L * .3): b.beam((x, 1.0, 0), (x, .15, 1.9), .14, 'timber')


@asset('palisade_wall', 'walls', 'Palisade segment')
def _(A): b = A.part(); palisade_logs(b, 4); b.grass((1, -.4, 0)); b.grass((-1.5, -.4, 0))


@asset('palisade_corner', 'walls', 'Palisade corner')
def _(A):
    b = A.part()
    with b.at((1, 0, 0)): palisade_logs(b, 2)
    with b.at((0, 1, 0), 90): palisade_logs(b, 2)
    b.rod((0, 0, 0), (0, 0, 3.2), .26, 'bark'); b.lathe((0, 0, 3.2), [(.25, 0), (.02, .4)], 'cutwood', 8)


@asset('palisade_gate', 'walls', 'Palisade gate')
def _(A):
    b = A.part(); [b.rod((x, 0, 0), (x, 0, 3.9), .25, 'bark') for x in (-1.75, 1.75)]; b.beam((-2.2, 0, 3.5), (2.2, 0, 3.5), .32, 'timber'); b.box((0, 0, 3.7), (4, 1.1, .12), 'plank'); b.fence((-1.9, -.5, 3.8), (1.9, -.5, 3.8), .7); b.banner((0, -.6, 3.8), .7, .9)
    for q in (-1, 1):
        g = A.part('gate_L' if q < 0 else 'gate_R', (q * 1.5, 0, 0)); g.ao = False
        for i in range(5): g.box((-q * (.16 + i * .3), 0, .1), (.28, .12, 2.9), 'plank')
        for z in (.6, 2.3): g.box((-q * .75, -.1, z), (1.45, .06, .14), 'iron')
        g.beam((-q * .1, -.09, .7), (-q * 1.4, -.09, 2.3), .14, 'wood'); g.anim = keys('rotation_euler', 2, (1, 0), (30, 95 * q), (70, 95 * q), (100, 0))


@asset('palisade_breach', 'walls', 'Palisade breached')
def _(A):
    b = A.part(); palisade_logs(b, 4, ruin=True)
    for i in range(7): x, y, a = b.r.uniform(-1.2, 1.2), b.r.uniform(-1, 1), b.r.uniform(0, 3.1); b.rod((x, y, .15), (x + math.cos(a) * 1.3, y + math.sin(a) * 1.3, .17 + b.r.uniform(0, .4)), .14, b.r.choice(['bark', 'char']), seg=7)


def wall_seg(b, L, h=3.6, t=1.3, mat='stone', bands=False):
    b.box((0, 0, 0), (L, t + .3, .7), 'stone2', taper_y=.92); b.box((0, 0, .6), (L, t, h - .6), mat, ch=0); b.box((0, 0, h - .05), (L, t + .25, .16), 'cut')
    n = round(L / 1.0)
    for sy in (-1, 1):
        y = sy * (t / 2 + .0)
        b.box((0, y, h + .05), (L, .3, .3), mat, ch=0)
        for i in range(n): x = -L / 2 + L * (i + .5) / n; b.box((x, y, h + .3), (.55, .32, .6), 'cut'); b.box((x, y, h + .9), (.62, .4, .09), 'cut')
        for i in range(round(L / .7)): b.box((-L / 2 + .35 + i * .7, sy * (t / 2 + .06), h - .32), (.2, .24, .28), 'cut')
    for i in range(int(L * 5)):
        sy = b.r.choice((-1, 1)); b.box((b.r.uniform(-L / 2 + .35, L / 2 - .35), sy * t / 2, b.r.uniform(.8, h - .7)), (b.r.uniform(.35, .6), .09, .27), 'cut' if mat == 'stone' else 'cut2', ch=.03, jit=.2)
    if bands:
        for x in (-L / 2 + .2, 0, L / 2 - .2): b.box((x, 0, .3), (.16, t + .16, h - .3), 'iron')
        for z in (1.1, 2.6):
            b.box((0, 0, z), (L, t + .13, .16), 'iron')
            for i in range(round(L / .5)): [b.ball((-L / 2 + .25 + i * .5, sy * (t / 2 + .08), z + .08), .05, 'steel', 6, 4) for sy in (-1, 1)]


@asset('stone_wall', 'walls', 'Stone wall segment')
def _(A): b = A.part(); wall_seg(b, 4); b.box((0, -.68, 1.4), (.18, .1, .9), 'eye', ch=0); b.grass((1.4, -1, 0)); b.grass((-1.2, -1, 0))


@asset('reinforced_wall', 'walls', 'Reinforced wall segment')
def _(A): b = A.part(); wall_seg(b, 4, 4.1, 1.6, 'stone2', True); b.banner((0, -.95, 3.7), .8, 1.7)


@asset('stone_wall_tower', 'walls', 'Wall corner tower')
def _(A):
    b = A.part(); b.tower(1.55, 5.2, rh=3.2)
    with b.at((2.2, 0, 0)): wall_seg(b, 1.6)
    with b.at((0, 2.2, 0), 90): wall_seg(b, 1.6)


@asset('stone_wall_stairs', 'walls', 'Wall stair segment')
def _(A):
    b = A.part(); wall_seg(b, 4)
    for i in range(12): b.box((-1.8 + i * .3, 1.25, 0), (.31, 1.0, .3 + i * .29), 'cut')


@asset('stone_gate', 'walls', 'Stone gatehouse with portcullis')
def _(A):
    b = A.part()
    for x in (-2.3, 2.3):
        with b.at((x, 0, 0)): b.tower(1.25, 5.8, rh=3)
    b.box((0, 0, 3.4), (3.4, 1.9, 1.7), 'stone')
    with b.at((0, 0, 5.1)): b.merlons(3, 2, 0, sides=(0, 2))
    for sy in (-1, 1):
        for i in range(9): a = math.pi * (i + .5) / 9; b.box((math.cos(a) * 1.35, sy * .95, 2.4 + math.sin(a) * 1.05), (.34, .35, .42), 'cut', rot=(0, -math.degrees(a), 0), center=True)
    b.banner((0, -1.1, 5), 1, 1.5)
    g = A.part('portcullis', (0, -.2, 0)); g.ao = False
    for i in range(8): g.box((-1.05 + i * .3, 0, 0), (.09, .09, 3.3), 'iron'); g.lathe((-1.05 + i * .3, 0, -.12), [(.005, 0), (.06, .13)], 'iron', 5)
    for z in (.4, 1.1, 1.8, 2.5, 3.1): g.box((0, 0, z), (2.3, .07, .1), 'iron')
    g.anim = keys('location', 2, (1, 0), (40, 2.6), (80, 2.6), (100, 0))


@asset('stone_wall_breach', 'walls', 'Stone wall breached')
def _(A):
    b = A.part()
    for sx in (-1, 1):
        for i in range(12):
            z = i * .3; w = .95 - i * .045 + b.r.uniform(-.14, .14); b.box((sx * (2 - w / 2), 0, z), (w, 1.35, .31), 'stone', ch=.02)
        with b.at((sx * 1.72, 0, 3.6)): b.box((0, -.6, 0), (.5, .3, .8), 'cut')
    for i in range(60): x = b.r.gauss(0, .8); y = b.r.gauss(0, .8); q = b.r.uniform(.2, .55); b.box((x, y, max(0, .75 - math.hypot(x, y) * .5) * b.r.random()), (q * 1.3, q, q * .8), b.r.choice(['cut', 'cut2', 'cut']), rot=[b.r.uniform(-35, 35) for _ in range(3)], ch=.05)


@asset('barricade', 'walls', 'Barricade')
def _(A):
    b = A.part()
    for x in (-1.2, 0, 1.2): b.beam((x - .1, -.7, 0), (x + .1, .5, 1.5), .14, 'bark'); b.beam((x + .1, .7, 0), (x - .1, -.5, 1.5), .14, 'bark')
    b.beam((-1.9, 0, .95), (1.9, 0, .95), .18, 'bark'); b.crate((-.7, .7, 0), .7, 12); b.barrel((.6, .75, 0)); b.sack((1.3, .7, 0), .3); b.beam((-1.6, -.45, .5), (1.6, -.4, .75), .22, 'plank', h=.06)


@asset('wooden_spikes', 'walls', 'Wooden spikes')
def _(A):
    b = A.part(); b.beam((-1.9, .3, .35), (1.9, .3, .35), .16, 'bark')
    for i in range(9): x = -1.8 + i * .45; j = b.r.uniform(-.1, .1); b.tube([(x, .7, 0), (x + j, -.7, 1.15), (x + j * 1.3, -1.0, 1.4)], [.09, .085, .005], 'cutwood', 6)


@asset('stake_trap', 'walls', 'Pit trap')
def _(A):
    b = A.part(); b.torus((0, 0, 0), 1.15, .22, 'soil', seg=16); b.lathe((0, 0, .01), [(1.05, 0), (.01, .005)], 'eye', 16)
    for i in range(11): a = i * 2.4; r = .27 * math.sqrt(i); b.lathe((math.cos(a) * r, math.sin(a) * r, 0), [(.07, 0), (.005, .8)], 'cutwood', 6)
    [b.rod((-1.2, -.6 + i * .3, .2), (.1, -.5 + i * .3, .22), .03, 'bark', seg=5) for i in range(5)]


@asset('drawbridge', 'walls', 'Counterweighted drawbridge')
def _(A):
    b = A.part(); b.box((0, 1.6, 0), (5.4, 1.4, .5), 'stone2')
    for x in (-1.9, 1.9): b.box((x, 1.6, 0), (1, 1.3, 4.6), 'stone'); b.box((x, 1.6, 4.6), (1.2, 1.5, .2), 'cut'); b.beam((x * .72, -.9, 5.3), (x * .72, 3.4, 5.6), .24, 'timber'); b.box((x * .72, 3.2, 4.8), (.8, .7, .8), 'iron')
    b.beam((-1.4, 1.6, 5.2), (1.4, 1.6, 5.2), .3, 'timber'); b.box((0, -4.6, 0), (4.4, .9, .5), 'stone2')
    g = A.part('deck', (0, .9, .5)); g.ao = False
    for i in range(16): g.box((0, -.17 - i * .32, 0), (2.7, .3, .13), 'plank')
    for x in (-1.1, 1.1): g.beam((x, 0, -.06), (x, -5.1, -.06), .16, 'timber'); g.rod((x, -4.9, .1), (x, -1.9, 4.7), .035, 'iron', seg=5)
    g.anim = keys('rotation_euler', 0, (1, 0), (50, -72), (90, -72), (140, 0))


@asset('stone_bridge', 'walls', 'Stone bridge')
def _(A):
    b = A.part(); L, w = 11, 3.4
    def deck(x): return 1.9 - (x / (L / 2)) ** 2 * 1.45
    for sy in (-1, 1):
        n = 20; pts = [(-L / 2, 0)]; R = 2.2
        arch = [(math.cos(a) * R, max(0, math.sin(a) * 1.45)) for a in [math.pi - math.pi * i / 12 for i in range(13)]]
        for i in range(n):
            x0, x1 = -L / 2 + L * i / n, -L / 2 + L * (i + 1) / n
            lo = lambda x: 1.45 * math.sqrt(max(0, 1 - (x / R) ** 2)) if abs(x) < R else -.3
            b.prism([(x0, lo(x0)), (x1, lo(x1)), (x1, deck(x1)), (x0, deck(x0))], .35, 'stone', (0, sy * w / 2, 0), jit=.02); b.beam((x0, sy * w / 2, deck(x0) + .32), (x1, sy * w / 2, deck(x1) + .32), .4, 'stone', h=.65, ch=0); b.beam((x0, sy * w / 2, deck(x0) + .7), (x1, sy * w / 2, deck(x1) + .7), .52, 'cut', h=.13)
        for i in range(13): a = math.pi * (i + .5) / 13; b.box((math.cos(a) * 2.35, sy * (w / 2 + .1), math.sin(a) * 1.58), (.36, .3, .46), 'cut', rot=(0, -math.degrees(a), 0), center=True)
        for x in (-L / 2 + .3, L / 2 - .3): b.box((x, sy * w / 2, -.1), (.7, .7, 1.7), 'cut'); b.lathe((x, sy * w / 2, 1.6), [(.3, 0), (.36, .1), (.2, .3), (.02, .5)], 'cut', 8)
    b.surf(lambda u, v: ((u - .5) * L, (v - .5) * w, deck((u - .5) * L)), 20, 1, 'cobble'); b.surf(lambda u, v: (math.cos(math.pi * (1 - u)) * 2.2, (v - .5) * w, math.sin(math.pi * u) * 1.45), 14, 1, 'stone2')
    b.banner((0, -w / 2 - .25, 2.3), .5, .9)


@asset('timber_bridge', 'walls', 'Timber bridge')
def _(A):
    b = A.part(); L = 9
    for i in range(30): b.box((-L / 2 + .15 + i * .3, b.r.uniform(-.06, .06), 1.05), (.27, 2.8, .11), 'plank')
    for sy in (-1, 1):
        b.beam((-L / 2, sy * 1.15, .95), (L / 2, sy * 1.15, .95), .22, 'timber'); b.fence((-L / 2, sy * 1.35, 1.1), (L / 2, sy * 1.35, 1.1), .85)
        for x in (-2.4, 2.4): b.rod((x, sy * 1.2, -.8), (x, sy * 1.2, 1), .16, 'bark', seg=8); b.beam((x, sy * 1.2, .1), (x + 1, sy * 1.2, .9), .12, 'timber'); b.beam((x, sy * 1.2, .1), (x - 1, sy * 1.2, .9), .12, 'timber')


@asset('timber_bridge_broken', 'walls', 'Timber bridge destroyed')
def _(A):
    b = A.part(); L = 9
    for i in range(30):
        x = -L / 2 + .15 + i * .3
        if abs(x) < 1.7: continue
        b.box((x, b.r.uniform(-.1, .1), 1.05), (.27, 2.8 * b.r.uniform(.6, 1), .11), 'plank', rot=(0, b.r.uniform(-6, 6), b.r.uniform(-9, 9)))
    for sy in (-1, 1):
        for sx in (-1, 1): b.beam((sx * L / 2, sy * 1.15, .95), (sx * 1.8, sy * 1.15, .8), .22, 'timber'); b.rod((sx * 2.4, sy * 1.2, -.8), (sx * 2.5, sy * 1.2, 1), .16, 'bark', seg=8); b.fence((sx * L / 2, sy * 1.35, 1.1), (sx * 2.6, sy * 1.35, 1.1), .8)
    for i in range(9): b.box((b.r.uniform(-1.6, 1.6), b.r.uniform(-1.4, 1.4), .02), (.26, 1.7, .1), b.r.choice(['plank', 'char']), rot=(b.r.uniform(-15, 15), 0, b.r.uniform(0, 180)))


@asset('siege_ramp', 'walls', 'Siege ramp')
def _(A):
    b = A.part(); [b.box((0, 2.6 - i * .3, 2.85 - i * .165), (2.4, .32, .12), 'plank', rot=(28, 0, 0)) for i in range(18)]
    for x in (-1, 1): b.beam((x, 2.8, 2.9), (x, -2.7, -.05), .2, 'timber'); [b.beam((x, y, 0), (x, y, z), .2, 'timber') for y, z in ((2.5, 2.7), (.8, 1.8), (-.9, .9))]; b.beam((x, 2.5, 0), (x, .8, 1.7), .13, 'timber')


# ------------------------------------------------------------------ terrain and props
def cypress(b, x, y, r, h):
    b.rod((x, y, 0), (x, y, h * .25), .09, 'bark', seg=6)
    for i in range(6): t = i / 5; b.leaves((x, y, .5 + t * h * .85), (r * (.52 - .36 * t), r * (.52 - .36 * t), h * .16), 'pine', 70, .12, mats=['pine', 'pine', 'leaf'])


def tree(name, label, mats, core, h=2.1, crown=1.7, clumps=9, leaf=.2, n=170):
    @asset(name, 'nature', label)
    def _(A):
        b = A.part(); b.tube([(0, 0, 0), (.05, .03, h * .4), (-.05, .05, h), (.05, 0, h * 1.35)], [.3, .19, .16, .1], 'bark', 8)
        for i in range(5): a = i * 1.26; b.tube([(0, 0, .3), (math.cos(a) * .3, math.sin(a) * .3, .08), (math.cos(a) * .55, math.sin(a) * .55, -.02)], [.12, .09, .03], 'bark', 5)
        cs = [(0, 0, h + crown * .85, crown * .72)] + [(math.cos(i * 2.4) * crown * .68, math.sin(i * 2.4) * crown * .68, h + crown * (.12 + .5 * ((i * .37) % 1)), crown * b.r.uniform(.42, .58)) for i in range(clumps - 1)]
        for x, y, z, r in cs: b.tube([(0, 0, h * .75), (x * .6, y * .6, z - r * .4)], [.09, .04], 'bark', 5); b.leaves((x, y, z), (r, r, r * .8), core, n, leaf, mats=mats)


tree('oak', 'Oak', ['leaf', 'leaf', 'leaf2'], 'leaf'); tree('oak_large', 'Great oak', ['leaf', 'leaf', 'leaf2'], 'leaf', 3, 2.7, 13, .25, 220); tree('blossom_pink', 'Pink blossom tree', ['pink', 'pink', 'blossom'], 'pink', 1.5, 1.4, 8, .15); tree('blossom_white', 'White blossom tree', ['blossom', 'blossom', 'leaf2'], 'blossom', 1.5, 1.4, 8, .15); tree('orchard', 'Fruit tree', ['leaf', 'leaf2', 'leaf', 'leaf2', 'food'], 'leaf', 1.3, 1.25, 8, .14)


@asset('cypress', 'nature', 'Cypress')
def _(A): cypress(A.part(), 0, 0, 1.4, 4.6)


@asset('pine', 'nature', 'Pine')
def _(A):
    b = A.part(); b.rod((0, 0, 0), (0, 0, 6.1), .19, 'bark', .03); H = 6.3
    for i in range(17):
        t = i / 16; z = 1.0 + t * 4.95; R = 1.75 * (1 - t) ** .85 + .14; n = int(7 + 7 * (1 - t))
        for k in range(n):
            a = TAU * k / n + i * 1.3 + b.r.uniform(-.2, .2); d = Vector((math.cos(a), math.sin(a), 0)); s_ = Vector((-d.y, d.x, 0)); L = R * b.r.uniform(.72, 1.1); q = lambda u: Vector((0, 0, z)) + d * L * u + Vector((0, 0, .10 * u - .52 * L * u * u + .16 * L * u ** 4))
            m = max(4, int(L * 8)); shade = b.r.uniform(.75, 1.2)
            for j in range(m):
                u = (j + .8) / m; c, e = q(u - .8 / m), q(min(1.05, u + .5 / m)); w = .20 * L ** .5 * (1.12 - u) + .05; dr = Vector((0, 0, -.10 - .05 * b.r.random())); o = len(b.ft); b.add([c, c + s_ * w + (e - c) * .7 + dr, e, c - s_ * w + (e - c) * .7 + dr], [[0, 1, 2], [0, 2, 3]], 'pine', jit=.3)
                for f_ in range(o, len(b.ft)): b.ft[f_] *= shade * (.55 + .65 * u)


@asset('bush', 'nature', 'Flowering bush')
def _(A): b = A.part(); b.leaves((0, 0, .45), (.75, .7, .55), 'leaf', 200, .13, mats=['leaf', 'leaf2', 'leaf', 'pink']); b.leaves((.6, .2, .35), (.45, .45, .4), 'leaf', 90, .12, mats=['leaf', 'leaf2', 'pink'])


@asset('stump', 'nature', 'Tree stump')
def _(A): b = A.part(); b.lathe((0, 0, 0), [(.45, 0), (.3, .2), (.28, .5)], 'bark', 9); b.lathe((0, 0, .5), [(.27, 0), (.01, .02)], 'cutwood', 9); b.grass((.4, 0, 0))


@asset('fallen_log', 'nature', 'Fallen log')
def _(A): b = A.part(); b.rod((-1.4, 0, .3), (1.4, .2, .28), .3, 'bark', .24, 10); b.leaves((-.4, 0, .58), (.5, .25, .08), 'leaf2', 60, .07); b.grass((.8, -.4, 0))


@asset('rocks', 'nature', 'Boulders')
def _(A): b = A.part(); [b.blob((x, y, r * .35), (r, r * .9, r * .8), 'rock', .45, 2, 11, 8) for x, y, r in ((0, 0, .9), (1, .3, .55), (-.8, .5, .5), (.4, -.8, .35), (-.6, -.6, .28))]; b.grass((.9, -.6, 0)); b.grass((-1.1, 0, 0))


def deposit(name, label, ore, base='rock'):
    @asset(name, 'nature', label)
    def _(A):
        b = A.part(); [b.blob((x, y, r * .35), r, base, .45, 2, 11, 8) for x, y, r in ((0, .1, .95), (.95, .2, .6), (-.85, .1, .65), (.2, -.8, .4))]
        for i in range(22):
            a, z = b.r.uniform(0, TAU), b.r.uniform(.15, .95); r = 1.05 * math.sqrt(1 - (z * .75) ** 2)
            b.blob((math.cos(a) * r * 1.15, math.sin(a) * r * .85, z), b.r.uniform(.12, .25), ore, .6, 3, 6, 5)


deposit('gold_deposit', 'Gold deposit', 'gold'); deposit('iron_deposit', 'Iron deposit', 'bronze'); deposit('stone_deposit', 'Stone deposit', 'cut')


@asset('reeds', 'nature', 'Reeds and lilies')
def _(A):
    b = A.part(); b.grass((0, 0, 0), 60, 1.1, .6, 'leaf2'); [b.rod((x, y, .7), (x, y, 1.0), .035, 'brown', seg=6) for x, y in [(b.r.uniform(-.5, .5), b.r.uniform(-.5, .5)) for _ in range(8)]]
    for i in range(6): a = i * 1.1; x, y = math.cos(a) * 1.1, math.sin(a) * .9; b.lathe((x, y, .02), [(.2, 0), (.01, .01)], 'leaf', 9); i % 2 or b.ball((x, y, .07), .07, 'pink', 6, 4)


@asset('flowers', 'nature', 'Wildflowers')
def _(A):
    b = A.part(); b.grass((0, 0, 0), 50, .4, .7, 'leaf2')
    for i in range(34): x, y, z = b.r.uniform(-.7, .7), b.r.uniform(-.7, .7), b.r.uniform(.25, .5); b.rod((x, y, 0), (x, y, z), .01, 'leaf', seg=3); b.ball((x, y, z), (.06, .06, .035), b.r.choice(['pink', 'white', 'purple', 'ochre']), 6, 4)


P = lambda name, label: asset(name, 'props', label)


@P('well', 'Well')
def _(A):
    b = A.part(); b.lathe((0, 0, 0), [(.85, 0), (.85, .8), (.62, .8), (.62, .3)], 'stone', 14, smooth=False); b.lathe((0, 0, .45), [(.62, 0), (.01, .01)], 'water', 14); [b.box((x, 0, 0), (.14, .14, 2.1), 'timber') for x in (-.85, .85)]; b.rod((-.9, 0, 1.7), (.9, 0, 1.7), .07, 'wood'); b.rod((0, 0, 1.7), (0, 0, 1.1), .02, 'rope', seg=4); b.lathe((0, 0, .85), [(.11, 0), (.15, .25)], 'plank', 8); b.gable(1.7, 1.3, .7, 2.1, 'tile', .2, gables=False)


@P('fountain', 'Fountain')
def _(A): fountain(A.part(), 0, 0)
@P('barrel', 'Barrel')
def _(A): A.part().barrel((0, 0, 0))
@P('crate', 'Crate')
def _(A): A.part().crate((0, 0, 0))
@P('sacks', 'Grain sacks')
def _(A): b = A.part(); [b.sack(p, .3, r) for p, r in (((0, 0, 0), 0), ((.55, .1, 0), 40), ((.25, -.45, 0), 80))]
@P('log_pile', 'Log pile')
def _(A): A.part().logs((0, 0, 0), 4, 2.4, .17)
@P('plank_pile', 'Plank pile')
def _(A): A.part().planks((0, 0, 0), 6, 2.4)
@P('stone_pile', 'Cut stone pile')
def _(A): A.part().stones((0, 0, 0), 4, .42)
@P('haystack', 'Haystack')
def _(A): b = A.part(); b.lathe((0, 0, 0), [(.9, 0), (1, .5), (.6, 1.25), (.06, 1.8)], 'straw', 14); b.rod((0, 0, 1.6), (0, 0, 2.1), .04, 'wood', seg=5)
@P('explosive_barrel', 'Explosive barrel')
def _(A): b = A.part(); b.barrel((0, 0, 0), .34, .9); b.box((0, -.34, .3), (.34, .04, .34), 'red'); b.tube([(0, 0, .9), (.05, 0, 1.05), (.16, 0, 1.12)], .025, 'rope', 5); b.ball((.18, 0, 1.13), .06, 'glow', 6, 5)
@P('cannonballs', 'Cannonball stack')
def _(A): b = A.part(); [b.ball(((x - (2 - z) / 2) * .34, (y - (2 - z) / 2) * .34, .17 + z * .25), .17, 'black', 10, 7) for z in range(3) for x in range(3 - z) for y in range(3 - z)]
@P('fence', 'Fence')
def _(A): A.part().fence((-1.9, 0, 0), (1.9, 0, 0))
@P('lamp_post', 'Lamp post')
def _(A): b = A.part(); b.lathe((0, 0, 0), [(.2, 0), (.09, .3), (.06, 2.6)], 'iron', 8); b.box((0, 0, 2.6), (.26, .26, .4), 'glow', taper=1.3); b.lathe((0, 0, 3.0), [(.28, 0), (.03, .25)], 'iron', 4); [b.beam((x * .14, y * .14, 2.6), (x * .18, y * .18, 3), .035, 'iron') for x in (-1, 1) for y in (-1, 1)]
@P('banner_post', 'Team banner')
def _(A): b = A.part(); b.box((0, .06, 0), (.12, .12, 3.6), 'wood'); b.ball((0, .06, 3.65), .1, 'brass'); b.banner((0, -.03, 3.4), .85, 2)
@P('signpost', 'Signpost')
def _(A): b = A.part(); b.box((0, 0, 0), (.14, .14, 2), 'wood'); [b.box((q * .35, -.1, z), (.95, .06, .25), 'plank', rot=(0, q * 4, q * 12)) for q, z in ((1, 1.55), (-1, 1.2))]
@P('campfire', 'Campfire')
def _(A):
    b = A.part(); [b.blob((math.cos(i * .8) * .55, math.sin(i * .8) * .55, .08), .15, 'rock') for i in range(8)]; [b.beam((math.cos(i * 1.3) * .4, math.sin(i * 1.3) * .4, .06), (0, 0, .3), .09, 'bark') for i in range(5)]; flame(b, 0, 0, .15, .55)
def flame(b, x, y, z, k):
    for i in range(16):
        a, r = b.r.uniform(0, TAU), .26 * k * math.sqrt(b.r.random()); h = k * b.r.uniform(.5, 1.5) * (1.2 - r / (.4 * k)); w = b.r.uniform(-.14, .14) * k; px, py = x + math.cos(a) * r, y + math.sin(a) * r
        b.tube([(px, py, z), (px + w, py, z + h * .3), (px - w * .6, py + w, z + h * .65), (px + w * .3, py, z + h)], [.07 * k, .11 * k, .06 * k, .004], 'fire' if i % 4 else 'glow', 6)
@P('tent', 'Field tent')
def _(A): b = A.part(); b.surf(lambda u, v: ((u - .5) * 2.8, (abs(v - .5) * 2) ** 1.2 * 1.3 * (1 if v > .5 else -1), 1.8 * (1 - (abs(v - .5) * 2) ** .95)), 10, 12, 'team', mats=lambda i, j: 'team' if i // 2 % 2 else 'canvas'); [b.rod((x, 0, 0), (x, 0, 2.1), .05, 'wood') for x in (-1.4, 1.4)]
@P('torch', 'Standing torch')
def _(A): b = A.part(); b.rod((0, 0, 0), (0, 0, 1.6), .045, 'wood'); b.lathe((0, 0, 1.55), [(.05, 0), (.16, .2)], 'iron', 8); flame(b, 0, 0, 1.7, .45)
@P('training_dummy', 'Training dummy')
def _(A): dummy(A.part(), 0, 0)
@P('archery_target', 'Archery target')
def _(A): target(A.part(), 0, 0)
@P('weapon_rack', 'Weapon rack')
def _(A): rack(A.part(), 0, 0)
@P('timber_crane', 'Timber crane')
def _(A): A.part().crane((0, 0, 0))
@P('rubble', 'Rubble')
def _(A): b = A.part(); [b.box((b.r.gauss(0, .7), b.r.gauss(0, .6), b.r.uniform(0, .25)), (b.r.uniform(.2, .6), b.r.uniform(.2, .4), .28), b.r.choice(['cut', 'cut2', 'stone2']), rot=[b.r.uniform(-30, 30) for _ in range(3)], ch=.04) for _ in range(40)]; [b.beam((b.r.uniform(-1, 1), b.r.uniform(-.8, .8), .1), (b.r.uniform(-1, 1), b.r.uniform(-.8, .8), b.r.uniform(.3, .9)), .13, 'char') for _ in range(5)]
@P('rally_flag', 'Rally flag')
def _(A): b = A.part(); b.rod((0, 0, 0), (0, 0, 2.4), .04, 'wood'); b.ball((0, 0, 2.42), .08, 'gold'); b.flag((0, 0, 2.35), 1.1, .65); b.torus((0, 0, .03), .45, .04, 'gold', seg=24)
@P('resource_food', 'Resource: food')
def _(A): b = A.part(); b.lathe((0, 0, 0), [(.4, 0), (.6, .4), (.63, .45), (.5, .42), (.1, .38)], 'plank', 14); [b.ball((b.r.uniform(-.35, .35), b.r.uniform(-.35, .35), .5 + b.r.uniform(0, .12)), .15, b.r.choice(['food', 'leaf2', 'wheat']), 8, 6) for _ in range(16)]; b.lathe((.1, .1, .5), [(.14, 0), (.2, .12), (.12, .22)], 'plank', 9)
@P('resource_wood', 'Resource: wood')
def _(A): A.part().logs((0, 0, 0), 3, 1.3, .17)
@P('resource_stone', 'Resource: stone')
def _(A): A.part().stones((0, 0, 0), 3, .4)
@P('resource_iron', 'Resource: iron')
def _(A): b = A.part(); [b.box(((k - (2 - i) / 2) * .42, 0, i * .22), (.38, .95, .21), 'steel', taper=.75, taper_y=.92, ch=.02) for i in range(3) for k in range(3 - i)]
@P('resource_gold', 'Resource: gold')
def _(A): b = A.part(); [[b.cyl((x, y, i * .06), .17, .05, 'gold', seg=14, smooth=False) for i in range(n)] for x, y, n in ((0, 0, 11), (.36, .06, 7), (-.35, .1, 8), (.12, -.35, 4), (-.2, -.33, 6), (.1, .36, 9))]
@P('fx_arrow', 'Projectile: arrow')
def _(A): b = A.part(); b.rod((0, .45, 0), (0, -.45, 0), .016, 'plank', seg=5); b.lathe((0, -.45, 0), [(.04, 0), (.002, .14)], 'steel', 5, rot=(90, 0, 0)); [b.box((0, .37, 0), (.1, .17, .012), 'white', rot=(0, r, 0), center=True, ch=0) for r in (0, 90)]
@P('fx_cannonball', 'Projectile: cannonball')
def _(A): A.part().ball((0, 0, .17), .17, 'black')
@P('fx_boulder', 'Projectile: boulder')
def _(A): A.part().blob((0, 0, .3), .32, 'rock', .4)
@P('fx_firepot', 'Projectile: fire pot')
def _(A): b = A.part(); b.lathe((0, 0, 0), [(.12, 0), (.24, .2), (.12, .38), (.15, .43)], 'tile', 10); flame(b, 0, 0, .4, .35)
@P('fx_smoke', 'Effect: smoke')
def _(A): b = A.part(); [b.blob((b.r.uniform(-.5, .5), b.r.uniform(-.5, .5), .4 + i * .13), b.r.uniform(.28, .5), 'smokewhite', .35, 1.6, 10, 7, False) for i in range(11)]
@P('fx_fire', 'Effect: fire')
def _(A): b = A.part(); [flame(b, x, y, 0, k) for x, y, k in ((0, 0, 1.1), (.45, .2, .7), (-.4, .15, .8), (.1, -.4, .6))]
@P('fx_explosion', 'Effect: explosion')
def _(A):
    b = A.part(); b.blob((0, 0, .7), .75, 'glow', .5, 2.5); [b.blob((math.cos(i * 2.4) * .8, math.sin(i * 2.4) * .8, .3 + (i * .37) % 1.2), .42, 'fire' if i % 3 else 'smoke', .4) for i in range(12)]; [b.box((math.cos(i * 1.7) * 1.5, math.sin(i * 1.7) * 1.5, .3 + (i * .53) % 1.6), (.13, .13, .13), 'char', rot=(i * 40, i * 70, 0)) for i in range(12)]
@P('fx_splash', 'Effect: water splash')
def _(A): b = A.part(); b.torus((0, 0, .03), .8, .09, 'foam', seg=20); [b.tube([(math.cos(i * .7) * .25, math.sin(i * .7) * .25, 0), (math.cos(i * .7) * .45, math.sin(i * .7) * .45, .9 + (i % 3) * .3), (math.cos(i * .7) * .75, math.sin(i * .7) * .75, .7)], [.12, .08, .02], 'foam', 6) for i in range(9)]
