"""Siege engines, vehicles, ships and flying machines. Everything faces -Y."""
from kit import *
from buildings import barrel_gun, bow_engine, flame
from units import crew, HAUL, POINT, SIT


def wheels(A, xs, ys, r, w=.13, n=48, spokes=10):
    for x in xs:
        for y in ys: s = A.part(f'wheel_{"L" if x > 0 else "R"}{ys.index(y)}', (x, y, r)); s.ao = False; s.wheel((0, 0, 0), r, w, spokes); s.anim = spin('X', n)


def chassis(b, w, l, z, t=.18):
    for x in (-w / 2, w / 2): b.beam((x, -l / 2, z), (x, l / 2, z), t, 'timber', h=t * 1.2)
    for y in (-l * .42, -l * .1, l * .2, l * .42): b.beam((-w / 2, y, z), (w / 2, y, z), t * .85, 'wood')


def axle(b, w, y, z): b.rod((-w / 2, y, z), (w / 2, y, z), .06, 'iron', seg=8)
M = lambda n, l: asset(n, 'siege', l)


@M('battering_ram', 'Battering ram')
def _(A):
    b = A.part(); chassis(b, 1.7, 4, .75); [axle(b, 2.1, y, .5) for y in (-1.3, 1.3)]
    for x in (-.85, .85): [b.beam((x, y, .8), (x * .9, y, 2.1), .16, 'timber') for y in (-1.6, 0, 1.6)]
    with b.at((0, 0, 0), 90): b.tiles((-2.1, -1.15, 1.75), (2.1, -1.15, 1.75), (2.1, 0, 2.75), (-2.1, 0, 2.75), 'plank', .3, .3); b.tiles((2.1, 1.15, 1.75), (-2.1, 1.15, 1.75), (-2.1, 0, 2.75), (2.1, 0, 2.75), 'plank', .3, .3); b.beam((-2.2, 0, 2.78), (2.2, 0, 2.78), .16, 'timber')
    [b.surf(lambda u, v: (q * (1.0 + .04 * math.sin(u * 19)), -1.9 + u * 3.8, 1.78 - v * .75), 14, 3, 'leather') for q in (-1, 1)]
    r = A.part('ram', (0, 0, 1.25)); r.ao = False; r.rod((0, 1.9, 0), (0, -2.1, 0), .24, 'bark', seg=12); r.lathe((0, -2.0, 0), [(.27, 0), (.29, .18), (.22, .42), (.06, .52)], 'iron', 12, rot=(90, 0, 0)); [r.torus((0, y, 0), .25, .035, 'iron', (90, 0, 0), 14, 4) for y in (-1.6, -.6, .6, 1.5)]; [r.rod((q * .05, y, .2), (q * .4, y, 1.25), .02, 'rope', seg=5) for q in (-1, 1) for y in (-1, 1)]
    r.anim = keys('location', 1, (1, 0), (18, .8), (24, -.75), (40, 0)); wheels(A, [-1, 1], [-1.3, 1.3], .5)


@M('catapult', 'Catapult')
def _(A):
    b = A.part(); chassis(b, 1.5, 3.6, .6); [axle(b, 1.9, y, .45) for y in (-1.2, 1.2)]
    for x in (-.72, .72): b.beam((x, -.5, .6), (x, -.5, 2.05), .2, 'timber'); b.beam((x, -1.6, .7), (x, -.5, 1.8), .14, 'wood'); b.beam((x, .7, .7), (x, -.45, 1.8), .14, 'wood')
    b.beam((-.85, -.5, 2.05), (.85, -.5, 2.05), .24, 'timber'); b.rod((-.55, -.5, 2.05), (.55, -.5, 2.05), .19, 'leather'); b.rod((-.85, .35, .75), (.85, .35, .75), .15, 'rope', seg=12); [b.rod((x, 1.5, .8), (x, 1.5, .81), .1, 'iron') for x in (-.9, .9)]; b.rod((-.95, 1.45, .8), (.95, 1.45, .8), .09, 'wood')
    [b.blob((x, y, .85), .17, 'rock') for x, y in ((-.4, -1.35), (.0, -1.45), (.38, -1.3))]
    a = A.part('arm', (0, .35, .75), (52, 0, 0)); a.ao = False; a.beam((0, 0, 0), (0, 0, 2.35), .17, 'plank'); a.lathe((0, .06, 2.45), [(.05, 0), (.24, .08), (.30, .2), (.26, .19), (.05, .06)], 'iron', 12, rot=(-90, 0, 0)); a.blob((0, -.12, 2.45), .19, 'rock'); [a.torus((0, 0, z), .12, .025, 'rope', seg=8, sec=4) for z in (.5, .6, 1.4, 1.5)]
    a.anim = keys('rotation_euler', 0, (1, 0), (20, 0), (24, -62), (30, -50), (70, 0)); wheels(A, [-.92, .92], [-1.2, 1.2], .45)


@M('trebuchet', 'Trebuchet')
def _(A):
    b = A.part(); chassis(b, 2.2, 5.4, .22, .24); b.box((0, .4, .3), (.8, 4.6, .08), 'plank')
    for x in (-1.0, 1.0): b.beam((x, -1.9, .3), (x * .75, 0, 3.9), .22, 'timber'); b.beam((x, 1.9, .3), (x * .75, 0, 3.9), .22, 'timber'); b.beam((x, 0, .3), (x * .75, 0, 3.9), .2, 'timber'); b.beam((x * .92, -1.1, 1.8), (x * .92, 1.1, 1.8), .14, 'wood'); b.beam((x * 1.6, 0, .25), (x * .85, 0, 2.5), .14, 'wood')
    b.rod((-1.0, 0, 3.9), (1.0, 0, 3.9), .1, 'iron'); b.gear((1.35, 1.7, .95), .55, .1, 12, rot=(0, 90, 0)); b.rod((-1.1, 1.7, .95), (1.3, 1.7, .95), .11, 'wood'); [b.blob((-1.9 + i * .33, -1.5 + (i % 2) * .3, .2), .22, 'rock') for i in range(4)]
    a = A.part('arm', (0, 0, 3.9), (38, 0, 0)); a.ao = False; a.beam((0, -1.5, 0), (0, 4.0, 0), .24, 'plank'); [a.torus((0, y, 0), .17, .03, 'rope', (90, 0, 0), 8, 4) for y in (-1, .5, 1.5, 2.6)]
    with a.at((0, -1.5, 0), (-38, 0, 0)): a.box((0, 0, -1.35), (1.15, 1.0, 1.1), 'wood'); [a.box((q, 0, -1.4), (.08, 1.08, 1.2), 'iron') for q in (-.55, .55)]; [a.blob((q, w, -.22), .22, 'rock') for q in (-.3, .25) for w in (-.25, .22)]; [a.beam((q, 0, -.3), (0, 0, .05), .07, 'iron') for q in (-.5, .5)]
    with a.at((0, 4.0, 0), (-38, 0, 0)): a.tube([(0, 0, 0), (0, -.9, .32), (0, -2.0, .35)], .025, 'rope', 5); a.blob((0, -2.1, .4), .24, 'rock')
    a.anim = keys('rotation_euler', 0, (1, 0), (30, 0), (42, -118), (52, -98), (62, -106), (130, 0))


@M('ballista', 'Field ballista')
def _(A):
    b = A.part(); [b.beam((q * .75, .9, .1), (0, -.2, .75), .13, 'timber') for q in (-1, 1)]; axle(b, 1.5, -.25, .55); b.beam((0, 1.9, .1), (0, -.3, .75), .16, 'timber')
    with b.at((0, 0, .72), (-6, 0, 0)): bow_engine(b, .95)
    b.crate((1.1, 1.2, 0), .45, 12); [b.rod((1.0 + i * .07, .95, .5), (1.05 + i * .07, 1.5, .55), .02, 'plank', seg=5) for i in range(4)]; wheels(A, [-.78, .78], [-.25], .55)


@M('siege_tower', 'Siege tower')
def _(A):
    b = A.part(); chassis(b, 2.6, 2.9, .55, .24); H = 6.0; [axle(b, 3, y, .5) for y in (-1, 1)]
    for x in (-1, 1):
        for y in (-1, 1): b.beam((x * 1.25, y * 1.3, .5), (x * 1.0, y * 1.05, H), .2, 'timber')
    for z0, z1 in ((.7, 2.4), (2.5, 4.1), (4.2, 5.75)):
        k0, k1 = 1 - z0 * .035, 1 - z1 * .035
        for a in range(4):
            with b.at((0, 0, 0), a * 90):
                if a == 0 and z0 > 4: continue
                n = 9
                for i in range(n): x = -1.15 + 2.3 * i / (n - 1); b.beam((x * k0, -1.36 * k0, z0), (x * k1, -1.36 * k1, z1 + b.r.uniform(-.05, .05)), .24, b.r.choice(['plank', 'plank', 'wood']), h=.06)
                a in (1, 3) and b.surf(lambda u, v: ((u - .5) * 1.7 * k0, -1.46 * lerp(k1, k0, v) - .02 * math.sin(u * 9), lerp(z1, z0 + .3, v)), 6, 4, 'leather')
        b.box((0, 0, z1), (2.4 * k1, 2.5 * k1, .1), 'plank')
    b.box((0, 0, H - .15), (2.2, 2.3, .14), 'plank'); b.merlons(2.2, 2.3, H, 'plank', .4, .55, .1); d = A.part('bridge', (0, -1.15, 4.25)); d.ao = False; [d.box((-.8 + i * .27, -.02, 0), (.25, .1, 1.75), 'plank') for i in range(7)]; [d.box((0, -.08, z), (1.9, .06, .13), 'iron') for z in (.35, 1.4)]
    d.anim = keys('rotation_euler', 0, (1, 0), (40, 88), (90, 88), (130, 0)); b.banner((0, -1.35, 3.9), .7, 1.3); b.rod((.9, .9, H), (.9, .9, H + 1.6), .04, 'wood'); b.flag((.9, .9, H + 1.6), 1.0, .55); wheels(A, [-1.45, 1.45], [-1, 1], .5, .2, 72)


@M('cannon', 'Field cannon')
def _(A):
    b = A.part(); [b.tube([(q * .22, -.35, .82), (q * .22, .6, .66), (q * .16, 2.0, .14)], .085, 'wood', 6, sy=1.6) for q in (-1, 1)]; [b.beam((-.22, y, z), (.22, y, z), .1, 'wood') for y, z in ((.3, .72), (1.1, .46), (1.85, .18))]; axle(b, 1.5, -.1, .62)
    g = A.part('barrel', (0, -.15, .92), (-5, 0, 0)); g.ao = False; barrel_gun(g, 2.1, .19); g.anim = keys('location', 1, (1, 0), (6, 0), (8, .42), (30, 0), (60, 0))
    [b.ball((.95 + (i % 3) * .2, 1.1 + (i // 3) * .19, .1), .10, 'black', 8, 6) for i in range(6)]; b.barrel((-1.05, 1.2, 0), .2, .5); b.rod((.62, .4, .08), (.75, 2.0, .1), .025, 'plank', seg=5); b.rod((.61, .32, .08), (.62, .55, .08), .07, 'fur'); wheels(A, [-.72, .72], [-.1], .62, .11, 48, 12)


@M('mortar', 'Siege mortar')
def _(A):
    b = A.part(); [b.box((q * .36, 0, 0), (.2, 1.7, .5), 'wood', ch=.05) for q in (-1, 1)]; [b.box((0, y, .08), (.7, .22, .22), 'timber') for y in (-.6, .6)]; [b.box((q * .36, y, .02), (.24, .07, .52), 'iron') for q in (-1, 1) for y in (-.6, .6)]
    g = A.part('barrel', (0, 0, .5), (-52, 0, 0)); g.ao = False; g.lathe((0, 0, 0), [(.1, -.45), (.27, -.38), (.31, -.1), (.31, .1), (.40, .12), (.40, .55), (.45, .58), (.45, .72), (.31, .72), (.29, .3)], 'bronze', 16, rot=(90, 0, 0)); g.rod((-.5, 0, 0), (.5, 0, 0), .1, 'bronze'); g.lathe((0, 0, 0), [(.30, .5), (.01, .505)], 'eye', 14, rot=(90, 0, 0)); g.anim = keys('location', 2, (1, 0), (6, 0), (8, -.10), (20, 0)); [b.ball((.95, -.4 + i * .5, .24), .24, 'black', 10, 8) for i in range(3)]


@M('organ_gun', 'Organ gun (repeating battery)')
def _(A):
    b = A.part(); chassis(b, 1.3, 2.2, .72, .12); axle(b, 1.7, -.2, .6); b.beam((0, 1.0, .7), (0, 2.3, .1), .13, 'wood'); [b.beam((q * .6, .7, .75), (q * .6, -.5, 1.05), .1, 'timber') for q in (-1, 1)]
    g = A.part('barrels', (0, -.1, 1.0), (-7, 0, 0)); g.ao = False
    for k in range(2):
        for i in range(9): x = -.6 + i * .15; g.tube([(x, .65, k * .15), (x, -1.25, k * .15), (x, -1.32, k * .15)], [.055, .045, .06], 'steel', 9); g.ball((x, -1.322, k * .15), (.03, .006, .03), 'eye', 6, 4)
    [g.box((0, y, -.1), (1.45, .13, .36), 'wood') for y in (.45, -.55)]; g.box((0, .67, .0), (1.4, .07, .3), 'brass'); g.anim = keys('location', 1, (1, 0), (4, .08), (7, .02), (10, .1), (14, .03), (18, .1), (30, 0)); wheels(A, [-.85, .85], [-.2], .6)


@M('turtle_engine', 'Turtle engine (heavy armor)')
def _(A):
    b = A.part(); n = 16
    b.lathe((0, 0, 0), [(1.95, .28), (2.05, .42), (1.98, .95)], 'plank', n, smooth=False); b.lathe((0, 0, .9), [(2.1, 0), (2.12, .1), (1.95, .12)], 'iron', n, smooth=False)
    b.lathe((0, 0, 1.0), [(1.95, 0), (1.35, .7), (.72, 1.35)], 'wood', n, smooth=False)
    for i in range(n):
        a = TAU * i / n; c, s = math.cos(a), math.sin(a); b.beam((c * 1.97, s * 1.97, 1.02), (c * 1.37, s * 1.37, 1.73), .10, 'iron', h=.05); b.beam((c * 1.37, s * 1.37, 1.73), (c * .74, s * .74, 2.37), .09, 'iron', h=.05); [b.ball((c * lerp(1.95, .75, t) * 1.02, s * lerp(1.95, .75, t) * 1.02, lerp(1.06, 2.40, t)), .035, 'steel', 6, 4) for t in (.1, .3, .5, .7, .9)]
        with b.at((0, 0, .62), math.degrees(a) + 90 + 180 / n):
            if i % 2 == 0: b.box((0, -1.92, -.09), (.34, .2, .3), 'eye', ch=0); b.lathe((0, -1.75, .05), [(.075, 0), (.065, .5), (.085, .56), (.085, .62), (.045, .62)], 'bronze', 10, rot=(90, 0, 0))
    b.lathe((0, 0, 2.3), [(.78, 0), (.74, .45), (.85, .47), (.85, .55)], 'plank', 12, smooth=False); [b.box((math.sin(TAU * i / 6) * .73, -math.cos(TAU * i / 6) * .73, 2.45), (.26, .12, .14), 'eye', rot=(0, 0, i * 60), ch=0) for i in range(6)]; b.lathe((0, 0, 2.84), [(.9, 0), (.5, .3), (.03, .48)], 'team', 12, smooth=False); b.rod((0, 0, 3.25), (0, 0, 4.1), .03, 'brass'); b.flag((0, 0, 4.1), .8, .42); wheels(A, [-1.0, 1.0], [-1.0, 1.0], .42, .2)


def cargo(b, k):
    if k == 'food': [b.sack((x, y, 1.0), .26, i * 40) for i, (x, y) in enumerate(((-.3, -.7), (.3, -.6), (-.25, 0), (.3, .1), (0, .7)))]
    if k == 'wood': b.logs((0, 0, .98), 4, 2.4, .14, 90)
    if k == 'ore': [b.blob((b.r.uniform(-.45, .45), b.r.uniform(-1, 1), 1.05 + b.r.uniform(0, .2)), b.r.uniform(.12, .24), b.r.choice(['rock', 'gold', 'bronze']), .5) for _ in range(30)]


def cart(A, load, cover=False):
    b = A.part(); chassis(b, 1.1, 2.8, .72, .12); axle(b, 1.7, .1, .6); b.box((0, 0, .8), (1.25, 2.7, .08), 'plank'); [b.beam((q * .45, -1.4, .72), (q * .42, -3.1, .85), .09, 'wood') for q in (-1, 1)]
    for q in (-1, 1): [b.beam((q * .62, y, .8), (q * .74, y, 1.42), .07, 'timber') for y in (-1.2, -.4, .4, 1.2)]; [b.beam((q * x, -1.35, z), (q * x, 1.35, z), .05, 'plank', h=.16) for x, z in ((.66, .98), (.70, 1.18), (.74, 1.38))]
    [b.box((0, y, .84), (1.3, .05, .5), 'plank') for y in (-1.33, 1.33)]; cargo(b, load)
    if cover:
        b.surf(lambda u, v: (math.cos(math.pi * u) * .82, (v - .5) * 2.9, 1.3 + math.sin(math.pi * u) * 1.05 + .035 * math.cos(v * TAU * 4)), 14, 16, 'canvas'); [b.tube([(math.cos(math.pi * i / 10) * .84, y, 1.3 + math.sin(math.pi * i / 10) * 1.09) for i in range(11)], .03, 'wood', 5) for y in (-1.4, 0, 1.4)]; [b.sigil((q * .83, 0, 1.68), .62, 'team', (0, q * -14, q * 90)) for q in (-1, 1)]
    wheels(A, [-.86, .86], [.1], .62)


M('supply_cart', 'Supply cart')(lambda A: cart(A, 'food', True)); M('collector_cart', 'Ore collector cart')(lambda A: cart(A, 'ore')); M('timber_cart', 'Timber cart')(lambda A: cart(A, 'wood'))


@M('command_wagon', 'Command wagon (mobile headquarters)')
def _(A):
    b = A.part(); chassis(b, 2.1, 5.4, .9, .22); [axle(b, 2.8, y, .7) for y in (-1.8, 1.8)]; b.frame_walls(2.3, 4.6, 1.95, 1.0, .12, True, 'plank', 'timber')
    with b.at((0, 0, 0), 90): b.gable(4.6, 2.3, .95, 2.95, 'slate', .22, 'plank')
    with b.at((0, -2.3, 1.05)): b.door(0, .75, 1.6)
    for q in (1, 3):
        with b.wall_frame(q, 1.15, 1.0): [b.window(x, .8, .5, .6, glow=x > 0, shutters=True) for x in (-1.3, 1.3)]; b.banner((0, -.08, 1.8), .65, 1.35)
    b.box((0, -2.75, 1.0), (2.1, .9, .1), 'plank'); b.beam((0, -3, .85), (0, -4.7, .7), .16, 'timber'); b.chimney(.5, 1.3, 3.2, 1.0, .4); b.rod((0, 2.0, 3.8), (0, 2.0, 5.6), .05, 'wood'); b.flag((0, 2.0, 5.6), 1.3, .75); b.barrel((1.4, .2, 1.0), .2, .5); b.logs((-1.42, .2, 1.0), 2, 1.5, .1, 90); wheels(A, [-1.4, 1.4], [-1.8, 1.8], .7, .16)


# ------------------------------------------------------------------ ships: waterline at z = 0
def hull(b, L, W, F, D=.7, mat='plank', sheer=.5, stern=.72, band='wood', deck=True, stripe=None, rudder=True):
    """Clinker hull with a fine bow at -Y. F freeboard, D draft."""
    def wd(u): return W / 2 * (max(.0, math.sin(math.pi / 2 * min(1, (.004 + u) * 1.9))) ** .82) * (1 if u < .70 else lerp(1, stern, ((u - .70) / .30) ** 1.7)) + .035
    def rail(u): return F + sheer * ((1 - u) ** 3 * 1.05 + max(0, u - .5) ** 2 * 3.0)
    def pt(u, v, q, o=0):
        z = lerp(rail(u), -D * (1 - (1 - u) ** 6 * .9), v); k = (1 - v ** 3.0) ** .60; rake = (1 - u) ** 6 * (1 - v) ** 1.2 * L * .10; return Vector((q * (wd(u) * k + o), (u - .5) * L - rake + max(0, u - .93) * -v * 1.2, z))
    nv = max(9, round((F + D) / .17)); nu = 44
    for q in (-1, 1):
        for j in range(nv):
            v0, v1 = j / nv, (j + 1.12) / nv; mm = band if j in (0, 3) else (stripe if stripe and j in (1, 2) else mat); seams = [b.r.randrange(4, nu - 4) for _ in range(2)]; tn = 1 + b.r.uniform(-.22, .18)
            vs = [pt(i / nu, min(1, v), q, o) for v, o in ((v0, .004), (lerp(v0, v1, .55), .026), (v1, .038), (v1, .0)) for i in range(nu + 1)]; fs, ti = [], []
            for r in range(3):
                for i in range(nu): f = [r * (nu + 1) + i, r * (nu + 1) + i + 1, (r + 1) * (nu + 1) + i + 1, (r + 1) * (nu + 1) + i]; fs.append(f if q < 0 else f[::-1]); ti.append((tn + .10 * sum(i > s for s in seams)) * (.42 if r == 2 else 1) * (.58 if i in seams else 1) * (.66 if lerp(rail(i / nu), -D, (v0 + v1) / 2) < .16 else 1))
            b.add(vs, fs, mm, smooth=False, tints=ti)
        b.tube([pt(i / 28, 0, q) + Vector((0, 0, .05)) for i in range(29)], .062, 'timber', 7, sy=.8); b.tube([pt(i / 28, .30, q, .045) for i in range(29)], .040, 'timber', 6)
        for i in range(2, 27, 2): p = pt(i / 28, .02, q, .02); b.beam(p, pt(i / 28, .34, q, .05), .055, 'timber', h=.05); b.ball(pt(i / 28, .30, q, .085), .014, 'iron', 5, 4)
        vs = [pt(1, j / 10, q) for j in range(11)] + [Vector((0, L / 2, p.z)) for p in [pt(1, j / 10, q) for j in range(11)]]; b.add(vs, [[j, j + 1, 12 + j, 11 + j][::1 if q < 0 else -1] for j in range(10)], band); [b.beam(pt(1, t, q) + Vector((0, .02, 0)), Vector((0, L / 2 + .03, pt(1, t, q).z)), .05, 'wood', h=.10) for t in (.02, .25, .48)]
    stem = [pt(0, v, 0) + Vector((0, -.07, 0)) for v in (0, .15, .3, .5, .75, 1)]; b.tube([stem[0] + Vector((0, -.05, .30))] + stem, [.07, .09, .095, .095, .09, .09, .08], 'timber', 8, sx=.7)
    if rudder:
        b.box((0, L / 2 + .16, -D * .8), (.09, .34, F * .8 + D * .7), 'wood', ch=.02); [b.box((0, L / 2 + .13, z), (.12, .36, .05), 'iron', ch=0) for z in (-D * .3, F * .35)]
    dz = lambda u: rail(u) - .34
    if deck:
        n = max(6, round(W / .21))
        for i in range(n):
            a, c = lerp(-1, 1, (i + .04) / n), lerp(-1, 1, (i + .96) / n); cut = [0.012] + sorted(b.r.uniform(.15, .9) for _ in range(2)) + [.985]
            for s0, s1 in zip(cut, cut[1:]): b.surf(lambda u, v: (lerp(a, c, u) * wd(lerp(s0, s1, v)) * .96, (lerp(s0, s1 - .003, v) - .5) * L, dz(lerp(s0, s1, v)) + .015), 1, 10, 'plank', smooth=False, jit=.22)
        b.surf(lambda u, v: (lerp(-1, 1, u) * wd(v) * .97, (v - .5) * L * .985, dz(v)), 2, 24, 'darkleather')
    return wd, rail, dz


def coil(b, x, y, z, r=.2): [b.torus((x, y, z + .02 + i * .035), r - (i % 2) * .02, .022, 'rope', (b.r.uniform(-3, 3), 0, 0), 18, 5) for i in range(4)]
def anchor(b, p, k=1.0, rot=0):
    with b.at(p, rot, k): b.rod((0, 0, -.55), (0, 0, .25), .035, 'iron', seg=7); b.tube([(-.34, 0, -.26), (-.24, 0, -.46), (0, 0, -.56), (.24, 0, -.46), (.34, 0, -.26)], [.008, .036, .042, .036, .008], 'iron', 7); b.rod((0, -.30, .18), (0, .30, .18), .034, 'wood', seg=7); b.torus((0, 0, .30), .06, .013, 'iron', (90, 0, 0), 12, 4)
def grating(b, x, y, z, w, d):
    b.box((x, y, z), (w, d, .10), 'timber'); b.box((x, y, z + .10), (w * .84, d * .84, .012), 'eye', ch=0); [b.box((x - w * .4 + w * .8 * i / 7, y, z + .11), (.035, d * .84, .025), 'plank', ch=0) for i in range(8)]; [b.box((x, y - d * .4 + d * .8 * i / 7, z + .115), (w * .84, .035, .025), 'plank', ch=0) for i in range(8)]
def deckgun(b, x, y, z, q, k=.8):
    with b.at((x, y, z), q * 90, k):
        for w in (-.16, .16): b.box((w, .1, .08), (.07, .85, .26), 'wood', ch=.02); [b.rod((w - .05, t, .09), (w + .05, t, .09), .09, 'wood', seg=10) for t in (-.18, .38)]
        with b.at((0, 0, .42), (-2, 0, 0)): barrel_gun(b, 1.25, .13)
def shipwheel(b, x, y, z, r=.34):
    b.beam((x, y + .06, z), (x, y + .06, z + .78), .12, 'timber')
    with b.at((x, y - .03, z + .80), (90, 0, 0)): b.torus((0, 0, 0), r, .026, 'wood', seg=24, sec=6); b.torus((0, 0, 0), r * .5, .016, 'brass', seg=18, sec=5); [b.rod((0, 0, 0), (math.cos(a) * r * 1.32, math.sin(a) * r * 1.32, 0), .017, 'wood', seg=6) for a in [i * TAU / 8 for i in range(8)]]; b.cyl((0, 0, -.05), .06, .10, 'brass', seg=10)
def railing(b, pts, z, h=.42):
    for p, q in zip(pts, pts[1:]):
        p, q = Vector((*p, z)), Vector((*q, z)); n = max(1, round((q - p).length / .26)); [b.lathe(p.lerp(q, i / n), [(.022, 0), (.034, h * .22), (.018, h * .5), (.03, h * .78), (.022, h)], 'plank', 7) for i in range(n + 1)]; b.beam(p + Vector((0, 0, h + .02)), q + Vector((0, 0, h + .02)), .09, 'timber', h=.06)
def fit_out(b, L, W, wd, rail, dz, big=False):
    for q in (-1, 1):
        u = .16; p = Vector((q * (wd(u) + .10), (u - .5) * L, rail(u) - .25)); anchor(b, p, .85 if big else .6, 90); b.tube([p + Vector((0, 0, .2)), p + Vector((-q * .08, .05, .42)), p + Vector((-q * .4, .3, .28))], .018, 'rope', 5)
        for u in (.35, .6, .82): coil(b, q * wd(u) * .74, (u - .5) * L, dz(u), .15)
        for i in range(6): u = .44 + i * .018; b.rod((q * wd(u) * .95, (u - .5) * L, rail(u) - .16), (q * wd(u) * .95, (u - .5) * L, rail(u) + .10), .014, 'plank', seg=5)


def sail(b, y, z, w, h, mat='canvas', belly=.55, sig=True, tw=.85):
    sd = b.r.uniform(0, 40)
    def fn(u, v, o=0):
        e = math.sin(math.pi * u) ** .75 * math.sin(math.pi * min(1, v * .80)) ** .8; n = .045 * noise.noise(Vector((u * 7 + sd, v * 2.2, 0))) + .030 * math.sin(u * 40 + 3 * v) * math.exp(-v * 7) + .02 * math.sin((u + v) * 22) * v
        return Vector(((u - .5) * w * lerp(tw, 1, v), y - belly * 1.5 * e - .06 - n * min(1, v * 6) - o, z - v * h + .12 * h * v * v * math.sin(math.pi * u)))
    b.surf(fn, 42, 26, mat, mats=(lambda i, j: 'team' if mat == 'stripe' and i // 6 % 2 else 'canvas'), jit=.07)
    for i in range(1, 7): b.tube([fn(i / 7, k / 12, .007) for k in range(13)], .007, 'rope', 4, False)
    for v in (.24, .42):
        b.tube([fn(k / 14, v, .009) for k in range(15)], .010, 'canvas', 4, False)
        for i in range(1, 12): p = fn(i / 12, v, .014); b.tube([p, p + Vector((.01, -.015, -.10)), p + Vector((-.01, -.01, -.20))], .006, 'rope', 4)
    for e in ([(0, k / 12) for k in range(13)], [(1, k / 12) for k in range(13)], [(k / 14, 1) for k in range(15)]): b.tube([fn(*p) for p in e], .017, 'rope', 5)
    b.tube([(-w * .5 * tw - .25, y, z + .05), (0, y, z + .05), (w * .5 * tw + .25, y, z + .05)], [.035, .07, .035], 'wood', 9)
    for i in range(12): x = lerp(-.47, .47, i / 11) * w * tw; b.torus((x, y, z + .03), .075, .010, 'rope', (0, 90, 0), 10, 4)
    if sig: b.sigil((0, y - belly * 1.5 - .20, z - h * .50), h * .42, 'team', (8, 0, 0), .012)
    for q in (-1, 1): b.rod(fn(0 if q < 0 else 1, 1), (q * w * .42, y + 1.1, z - h * 1.35), .012, 'rope', seg=4); b.rod((q * (w * .5 * tw + .2), y, z + .06), (0, y + .03, z + h * .38), .010, 'rope', seg=4)


def mast(b, y, z, h, w, shrouds=True, nest=False, r=.12):
    b.rod((0, y, z), (0, y, z + h), r, 'wood', r * .5, 9); b.ball((0, y, z + h), .09, 'brass', 7, 5)
    if shrouds:
        for q in (-1, 1):
            ps = [(q * w, y + d, z + .3) for d in (-.35, .15, .65)]; top = (0, y, z + h * .78); [b.rod(p, top, .016, 'rope', seg=4) for p in ps]; [b.rod(Vector(ps[0]).lerp(top, t), Vector(ps[2]).lerp(top, t), .011, 'rope', seg=4) for t in [i / 10 for i in range(1, 9)]]
    if nest: b.lathe((0, y, z + h * .78), [(.22, 0), (.38, .08), (.42, .42), (.36, .42), (.3, .1)], 'plank', 12)
    b.flag((0, y, z + h - .02), .9, .32)


def gunports(b, wd, L, z, ys, r=.085):
    for y in ys:
        u = y / L + .5
        for q in (-1, 1): x = q * wd(u) * .97; b.box((x, y, z), (.12, .38, .34), 'eye', ch=0); b.box((x + q * .13, y, z + .32), (.3, .40, .04), 'team', rot=(0, q * -18, 0)); b.lathe((x - q * .1, y, z + .16), [(r, 0), (r * .8, .4), (r * 1.1, .45), (r * 1.1, .5), (r * .5, .5)], 'black', 9, rot=(0, q * 90, 0))


def wake(A, L, W):
    f = A.part('wake'); f.ao = False; f.wake(L, W)
S = lambda n, l: asset(n, 'naval', l)


@S('galleon', 'Galleon (capital ship)')
def _(A):
    b = A.part(); L, W = 13, 3.9; wd, ra, dz = hull(b, L, W, 2.0, 1.0, sheer=.9, stern=.66, stripe='ochre')
    b.box((0, 4.6, 2.2), (2.7, 3.4, 1.25), 'plank', taper=.92); b.box((0, 4.6, 3.45), (2.7, 3.6, .1), 'wood'); b.box((0, 5.4, 3.5), (2.2, 1.8, .95), 'plank', taper=.92); b.box((0, 5.4, 4.45), (2.3, 1.95, .1), 'wood'); b.box((0, -4.7, 2.2), (2.0, 1.7, .75), 'plank', taper=.9); b.box((0, -4.7, 2.95), (2.0, 1.8, .1), 'wood')
    with b.at((0, 6.42, 0), 180): [b.window(x, 3.55, .42, .55, glow=True, frame='gold') for x in (-.65, 0, .65)]; [b.window(x, 2.35, .42, .55, glow=True, frame='gold') for x in (-.8, 0, .8)]; b.box((0, -.02, 3.2), (2.3, .1, .12), 'gold'); b.sigil((0, -.1, 4.35), .5, 'gold')
    [b.box((q * 1.28, 4.6, 2.75), (.06, 3.3, .1), 'gold') for q in (-1, 1)]; gunports(b, wd, L, 1.05, [-3.4 + i * 1.05 for i in range(8)]); gunports(b, wd, L, 1.72, [-2.4 + i * 1.05 for i in range(5)], .07)
    b.rod((0, -5.6, 2.9), (0, -8.8, 4.2), .11, 'wood', .06); [b.rod((0, -8.5, 4.05), (0, -3.6, z), .015, 'rope', seg=4) for z in (6, 7.4)]; b.surf(lambda u, v: (.1 * math.sin(math.pi * u), lerp(-8.2, -4.3, u) + v * u * .4, lerp(4.0, 3.5, u) + v * (1 - abs(u * .4 - .4)) * 2.6 * u), 8, 6, 'canvas')
    for y, h, w, s in ((-3.6, 6.6, 1.2, .85), (0, 8.2, 1.75, 1), (3.4, 6.2, 1.2, .72)): z = 1.7 if y < 3 else 3.4; mast(b, y, z, h - (z - 1.7), w, nest=y == 0); sail(b, y - .1, z + h * .62, 4.6 * s, h * .42, sig=y == 0); sail(b, y - .1, z + h * .90 - (.5 if y > 3 else 0), 3.4 * s, h * .24, belly=.35, sig=False)
    [b.box((q * 1.0, 6.35, 4.6), (.22, .22, .32), 'glow') for q in (-1, 1)]; fit_out(b, L, W, wd, ra, dz, True); grating(b, 0, 1.4, dz(.61), 1.2, 1.2); grating(b, 0, -1.9, dz(.36), 1.1, 1.0); [deckgun(b, q * 1.15, y, dz(y / L + .5), q) for q in (-1, 1) for y in (-1.3, .9, 2.0)]; shipwheel(b, 0, 3.15, 3.55); railing(b, [(-1.25, 4.4), (-1.25, 2.9), (1.25, 2.9), (1.25, 4.4)], 3.55); railing(b, [(-1.05, 6.25), (-1.05, 4.55), (1.05, 4.55), (1.05, 6.25)], 4.52); railing(b, [(-.95, -3.86), (.95, -3.86)], 3.05); [b.box((q * .95, 3.05 - i * .16, dz(.7) + i * .22), (.6, .18, .06), 'plank') for q in (-1, 1) for i in range(6)]; b.tube([(0, -6.7, 1.6), (0, -7.05, 1.9), (0, -7.25, 2.3), (0, -7.1, 2.65)], [.16, .20, .15, .11], 'gold', 10); b.ball((0, -7.2, 2.78), .13, 'gold', 10, 8); crew(b, 'sailor', (0, 3.65, 3.55), 0, HAUL); crew(b, 'officer', (.6, 5.1, 4.55), 0, POINT); [crew(b, 'sailor', (x, y, dz(y / L + .5) + .02), r, HAUL) for x, y, r in ((-.7, .3, 70), (.6, -2.7, 200), (.5, 2.3, 90))]; crew(b, 'marine', (-.5, -4.6, 3.06), 0); crew(b, 'marine', (.5, -4.3, 3.06), -20); b.tube([(-1.0, 1.9, dz(.65) + .62), (0, 1.9, dz(.65) + .55), (1.0, 1.9, dz(.65) + .62)], [.02, .02, .02], 'rope', 4); wake(A, L, W)


# ------------------------------------------------------------------ flying machines
F = lambda n, l: asset(n, 'air', l)
def wing(b, q, span, chord, z=0, mat='canvas', camber=.18, ribs=7, sweep=.6, droop=.25):
    def fn(u, v):  # u root to tip, v leading to trailing
        scal = .16 * abs(math.sin(u * ribs * math.pi)) * (1 if v > .99 else 0); c = chord * (1 - .62 * u ** 1.7) * (1 - scal); return Vector((q * u * span, -chord * .45 + sweep * u ** 2 * chord + v * c, z + math.sin(math.pi * u * .62) * span * .16 - droop * u ** 3 * span * .3 + camber * math.sin(math.pi * v) * (1 - u * .6) - .05 * abs(math.sin(u * ribs * math.pi)) * v))
    b.surf(fn, ribs * 5, 6, mat)
    b.tube([fn(i / 12, 0) for i in range(13)], [lerp(.05, .015, i / 12) for i in range(13)], 'plank', 6)
    for r in range(1, ribs + 1): b.tube([fn(r / ribs * .999, j / 6 * .985) + Vector((0, 0, .015)) for j in range(7)], .018, 'plank', 5)
    return fn


def pilot(b, y=0, z=0, prone=False):
    with b.at((0, y, z), (78 if prone else 0, 0, 0)):
        b.lathe((0, 0, 0), [(.15, -.1), (.17, .2), (.2, .42), (.08, .54)], 'team', 12, 1, .7); b.ball((0, -.02, .68), (.10, .12, .13), 'skin', 10, 8); b.ball((0, .02, .73), (.12, .13, .10), 'leather', 10, 6, z0=-.1); [b.torus((q * .045, -.13, .71), .035, .01, 'brass', (90, 0, 0), 8, 4) for q in (-1, 1)]; [b.tube([(q * .2, 0, .42), (q * .3, -.2, .3), (q * .22, -.42, .42)], [.06, .05, .04], 'team', 7) for q in (-1, 1)]
        for q in (-1, 1): b.tube([(q * .09, 0, -.08), (q * .11, -.04 if prone else -.4, -.45 if prone else -.1), (q * .11, .03 if prone else -.45, -.9 if prone else -.5)], [.085, .07, .05], 'brown', 7)


@F('glider', 'Canvas glider (scout)')
def _(A):
    b = A.part(); b.ao = False; b.tube([(0, -1.4, 0), (0, 0, .05), (0, 2.4, .1)], [.03, .06, .025], 'plank', 7); [b.tube([(q * .3, -.6, .1), (q * .28, .1, -.55), (q * .25, 1, .1)], .025, 'plank', 5) for q in (-1, 1)]; pilot(b, .55, -.42, True); [wing(b, q, 3.7, 1.7, .2) for q in (-1, 1)]; b.surf(lambda u, v: ((u - .5) * 1.7 * (.3 + v * .7), 1.7 + v * 1.0, .12 + .1 * abs(u - .5)), 8, 4, 'canvas'); b.surf(lambda u, v: (0, 1.9 + u * .8, .12 + v * .6 * (.3 + u * .7)), 4, 3, 'team'); [b.sigil((q * 1.7, .0, .84), .6, 'team', (-90, 0, 0), .012) for q in (-1, 1)]; [b.rod((0, -.2, .75), (q * 2.4, -.3, .8), .01, 'rope', seg=4) for q in (-1, 1)]; b.rod((0, -.2, .1), (0, -.2, .78), .025, 'plank', seg=5)


@F('ornithopter', 'Ornithopter (bomber)')
def _(A):
    b = A.part(); b.ao = False; b.tube([(0, -1.9, .05), (0, -1.3, 0), (0, 0, -.05), (0, 1.3, .05), (0, 2.8, .3)], [.06, .32, .44, .3, .05], 'plank', 12, sy=.85); [b.torus((0, y, z), r, .025, 'brass', (90, 0, 0), 16, 4) for y, r, z in ((-1.3, .33, 0), (-.4, .42, -.03), (.6, .40, 0), (1.4, .29, .05))]; pilot(b, .1, .32); b.gear((.3, .55, .5), .24, .06, 10, 'brass', (0, 90, 0)); b.gear((-.3, .55, .5), .24, .06, 10, 'brass', (0, 90, 0)); b.surf(lambda u, v: ((u - .5) * 2.2 * (.25 + v * .75), 2.0 + v * 1.4, .25 + .15 * abs(u - .5)), 8, 4, 'canvas'); b.surf(lambda u, v: (0, 2.2 + u * 1.1, .3 + v * .8 * (.3 + u * .7)), 4, 3, 'team'); [b.ball((q * .22, y, -.55), .14, 'black', 9, 7) for q in (-1, 1) for y in (-.5, 0, .5)]; [b.tube([(q * .3, y, -.3), (q * .5, y, -.85)], .03, 'wood', 5) for q in (-1, 1) for y in (-.8, .9)]; [b.beam((q * .5, -1.2, -.88), (q * .5, 1.4, -.88), .06, 'plank') for q in (-1, 1)]
    for q, n in ((1, 'L'), (-1, 'R')): w = A.part('wing_' + n, (q * .3, -.2, .35)); w.ao = False; wing(w, q, 3.9, 1.9, 0, ribs=8); w.sigil((q * 1.8, .0, .68), .65, 'team', (-90, 0, 0), .012); w.anim = keys('rotation_euler', 1, (1, -16 * q), (8, 20 * q), (16, -16 * q))


@F('war_kite', 'Fire kite (interceptor)')
def _(A):
    b = A.part(); b.ao = False; b.tube([(0, -1.5, 0), (0, 0, .02), (0, 1.7, .06)], [.025, .05, .02], 'plank', 6); [wing(b, q, 2.7, 1.3, .15, 'team', ribs=5, sweep=1.1) for q in (-1, 1)]; pilot(b, .4, -.38, True); [b.tube([(q * .24, .2, -.05), (q * .24, -1.0, -.05)], .055, 'brass', 8) for q in (-1, 1)]; [b.ball((q * .24, -1.02, -.05), .05, 'eye', 6, 4) for q in (-1, 1)]; [b.tube([(q * .3, 1.4, .1), (q * .45, 2.2, .0 + .1 * i), (q * .4, 3.0, .15)], [.05, .035, .005], 'red', 5, sy=.3) for q in (-1, 1) for i in (0, 1)]; b.surf(lambda u, v: ((u - .5) * 1.2 * (.3 + v * .7), 1.2 + v * .7, .1), 6, 3, 'canvas')


@F('observation_balloon', 'Observation balloon (detection)')
def _(A):
    b = A.part(); b.ao = False; z = 5.2
    b.surf(lambda u, v: Vector((math.cos(u * TAU), math.sin(u * TAU), 0)) * (2.05 * math.sin(math.pi * v ** .82) ** .82 * (1 + .025 * abs(math.sin(u * TAU * 8))) + .32 * (1 - v) ** 4) + Vector((0, 0, z - 2.6 + 5.0 * v)), 48, 18, 'canvas', mats=lambda i, j: 'team' if i // 3 % 2 else 'canvas'); [b.torus((0, 0, z + q), r, .035, 'rope', seg=28, sec=4) for q, r in ((-.4, 2.06), (.7, 2.08))]
    [b.rod((math.cos(a) * 1.6, math.sin(a) * 1.6, z - 1.2), (math.cos(a) * .5, math.sin(a) * .5, 1.55), .014, 'rope', seg=4) for a in [i * TAU / 8 for i in range(8)]]; b.lathe((0, 0, .7), [(.48, 0), (.6, .85), (.64, .88), (.54, .9), (.44, .1)], 'straw', 14); b.torus((0, 0, 1.57), .6, .05, 'leather', seg=16); pilot(b, 0, 1.0); [b.sack((math.cos(a) * .66, math.sin(a) * .66, .75), .10) for a in (0, 1.6, 3.1, 4.7)]; b.lathe((0, 0, 2.3), [(.1, 0), (.18, .14)], 'brass', 10); flame(b, 0, 0, 2.4, .3); b.rod((0, 0, .7), (.9, .6, 0), .02, 'rope', seg=5); b.box((.9, .6, -.05), (.4, .4, .25), 'cut')


def crewed(name, base, label, men):
    @asset(name, 'siege', label)
    def _(A):
        REG[base]['fn'](A); c = A.part('crew'); c.ao = False
        for n, p, r, q in men: crew(c, n, p, r, q)
crewed('cannon_crewed', 'cannon', 'Field cannon with crew', [('gunner', (1.15, -.7, 0), 90, None), ('siege_crew', (-1.2, .3, 0), -70, HAUL), ('captain', (1.3, 2.3, 0), 15, POINT)])
crewed('catapult_crewed', 'catapult', 'Catapult with crew', [('siege_crew', (-1.55, 1.2, 0), -90, HAUL), ('siege_crew', (1.55, 1.3, 0), 90, HAUL), ('engineer', (1.6, -.9, 0), 60, None)])
crewed('trebuchet_crewed', 'trebuchet', 'Trebuchet with crew', [('siege_crew', (1.75, 1.4, 0), 70, HAUL), ('siege_crew', (-1.9, 2.0, 0), -80, HAUL), ('engineer', (2.4, -.8, 0), 30, POINT)])
crewed('ram_crewed', 'battering_ram', 'Battering ram with operators', [('siege_crew', (q * .55, y, 0), 0, HAUL) for q in (-1, 1) for y in (-.6, .6)])


# ================================================================== transport, drawn twice as sharp: beasts, wagons, ships and flying machines
import units, breaking
from units import HB, horse, horse_pose, organic, fur, beast_legs, hoofs, strands
from people import figure
# clean sailcloth and dyed silk without the heavy stains of clothes, and timber that stays light where no mud can splash it
MATS.update(sailcloth=((.50, .425, .29), .9, 0, 'noise', 1.5), silk=((.026, .055, .165), .75, 0, 'noise', 1.8), oak=((.30, .20, .115), .75, 0, 'grain', 1), oak2=((.19, .115, .062), .75, 0, 'grain', 1), oak3=((.115, .068, .038), .75, 0, 'grain', 1), wicker=((.46, .31, .145), .9, 0, 'noise', 9),
            blaze=((1.0, .20, .008), .6, 0, 'emit', 1.5), blaze2=((1.0, .48, .05), .6, 0, 'emit', 2.2), tarred=((.055, .042, .032), .6, 0, 'grain', 1), cord=((.27, .19, .10), 1, 0, None, 1))
for q_ in FACTIONS.values(): q_['silk'] = q_['team']
breaking.CLOTH |= {'sailcloth', 'silk'}
SHIP = dict(plank='oak', wood='oak2', timber='oak3', canvas='sailcloth', team='silk', rope='cord'); CLOTHS = dict(canvas='sailcloth', team='silk', rope='cord')
def remat(b, mp, n0=0): b.fm[n0:] = [mp.get(m, m) for m in b.fm[n0:]]
def tint(b, n0, fn):
    """Paint the faces added since n0; fn takes the middle of a face in the part's own space."""
    k = 1 / b.M.to_scale().x
    for i in range(n0, len(b.f)):
        f = b.f[i]; t = fn(sum((b.v[j] for j in f), Vector()) / len(f) * k); b.ft[i] = tuple(q * t for q in b.ft[i]) if isinstance(b.ft[i], tuple) else b.ft[i] * t
def man(b, name, at, rot=0, pose=None, lod=.62): crew(b, name, at, rot, pose, None, lod)
def onto(fn, u, v, o):
    e = .004; p = fn(u, v); n = (fn(u + e, v) - fn(u - e, v)).cross(fn(u, v + e) - fn(u, v - e)); return p + n.normalized() * o if n.length > 1e-12 else p
def emblem(b, fn, cu, cv, su, sv, mat='silk', off=.03, c=None):
    """The kingdom's badge sewn onto a curved sheet, following its shape. c is a point on the inner side."""
    if c is not None and (onto(fn, cu, cv, .1) - Vector(c)).length < (fn(cu, cv) - Vector(c)).length: off = -off
    t = B(1); t.sigil((0, 0, 0), 1, mat, None, .02); vs = [onto(fn, cu + p.x * su, cv - p.z * sv, off if p.y < 0 else off * .3) for p in t.v]; b.add(vs, t.f, mat, jit=0)
def line(b, fn, pts, r, mat='cord', off=0, seg=5): b.tube([onto(fn, u, v, off) for u, v in pts], r, mat, seg)
def rope(b, a, c, sag=.0, r=.014, mat='cord', n=8): a, c = Vector(a), Vector(c); b.tube([a.lerp(c, i / n) - Vector((0, 0, sag * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)] if sag else [a, c], r, mat, 5)
def wheel2(A, name, x, y, r, w=.13, n=48):
    """Ten turned spokes, joined rim pieces, a worn iron tyre with nails and a banded hub."""
    s = A.part(name, (x, y, r)); s.ao = False
    with s.at((0, 0, 0), (0, 90, 0)):
        s.lathe((0, 0, 0), [(r * .80, -w * .42), (r * .83, -w * .5), (r * .95, -w * .5), (r * .95, w * .5), (r * .83, w * .5), (r * .80, w * .42), (r * .80, -w * .42)], 'wood', 40, smooth=False); k = len(s.ft); s.lathe((0, 0, 0), [(r * .95, -w * .52), (r * 1.0, -w * .52), (r * 1.0, w * .52), (r * .95, w * .52)], 'black', 40, smooth=False); s.ft[k:] = [1.5 * s.r.uniform(.75, 1.25) for _ in s.ft[k:]]
        for i in range(10):
            a = TAU * i / 10; c, e = math.cos(a), math.sin(a); s.tube([(c * r * f, e * r * f, 0) for f in (.14, .26, .45, .66, .83)], [w * q for q in (.30, .36, .27, .22, .28)], 'plank', 8); a += TAU / 20; c, e = math.cos(a), math.sin(a)
            with s.at((c * r * .885, e * r * .885, 0), math.degrees(a)): s.box((0, 0, -w * .53), (r * .16, .016, w * 1.06), 'timber', ch=0); [s.ball((0, 0, q * w * .52), .017, 'iron', 6, 4) for q in (-1, 1)]
        s.lathe((0, 0, 0), [(.04, -w * 1.5), (r * .12, -w * 1.45), (r * .155, -w * 1.0), (r * .20, -w * .4), (r * .20, w * .4), (r * .155, w * 1.0), (r * .12, w * 1.45), (.04, w * 1.5)], 'wood', 14); [s.torus((0, 0, z * w), r * k, .014, 'iron', seg=16, sec=5) for z, k in ((-1.25, .145), (-.55, .20), (.55, .20), (1.25, .145))]
    s.anim = spin('X', n)


# ---------------------------------------------------------------- draught beasts
def ox2(dun):
    """A heavy working ox: hump, dewlap, hip bones, real short hair."""
    def f(b):
        b.ao = False; st = len(b.f); m = 'hound'; nw = lambda p: (lambda t: {'hbody': 1 - t, 'hneck': t})(max(0, min(1, (-p.y - .58) / .3)))
        with b.bone('hbody'):
            b.tube([(0, 1.0, 1.27), (0, .90, 1.23), (0, .62, 1.14), (0, .2, 1.07), (0, -.25, 1.10), (0, -.58, 1.18), (0, -.84, 1.14)], [.10, .31, .42, .455, .47, .44, .25], m, 22, sx=.80)
            for q in (-1, 1): b.ball((q * .19, .66, 1.31), (.12, .17, .13), m, 10, 8); b.ball((q * .21, .70, 1.02), (.19, .29, .38), m, 14, 10); b.ball((q * .23, -.50, 1.08), (.18, .27, .40), m, 14, 10)
            b.ball((0, -.48, 1.56), (.15, .26, .13), m, 12, 9); b.ball((0, -.78, .96), (.05, .17, .24), m, 10, 8); b.tube([(0, .7, 1.52), (0, .1, 1.49), (0, -.4, 1.56)], [.05, .06, .07], m, 8)
        b.tube([(0, -.55, 1.30), (0, -.82, 1.36), (0, -1.02, 1.42), (0, -1.14, 1.45)], [.40, .33, .26, .19], m, 16, sx=.68, wf=nw)
        with b.bone('hhead'):
            b.tube([(0, -1.08, 1.54), (0, -1.18, 1.50), (0, -1.33, 1.35), (0, -1.46, 1.18), (0, -1.53, 1.08)], [.10, .168, .140, .108, .094], m, 16, sx=.90); b.ball((0, -1.53, 1.09), (.112, .070, .076), m, 12, 9); b.ball((0, -1.11, 1.60), (.13, .07, .06), m, 10, 7)
            for q in (-1, 1): b.ball((q * .09, -1.24, 1.47), (.045, .06, .045), m, 9, 7); b.tube([(q * .12, -1.08, 1.50), (q * .22, -1.06, 1.48), (q * .32, -1.07, 1.43), (q * .37, -1.09, 1.38)], [.024, .055, .050, .010], m, 9, sy=.5)
        beast_legs(b, m, .20, .080); base = 1.0 if dun else .40
        def coat(c):
            j = base * (.88 + .30 * noise.noise(c * 3.1) + .16 * noise.noise(c * 11)) * lerp(.62, 1.12, min(1, max(0, (c.z - .75) / .55))) * (.60 if abs(c.x) < .045 and c.z > 1.45 and c.y > -.9 else 1) * (.70 if c.y < -.35 and c.y > -1.05 else 1)
            if c.y < -1.50 and c.z < 1.17: return ('eye', 2.2)
            if c.y < -1.38 and c.z < 1.27: return ('white', .60)
            if c.z < .52: return j * (.55 if c.z < .30 else .80)
            if c.y < -1.0 and abs(c.x) < .05 + .02 * noise.noise(c * 9) and c.z > 1.36 and not dun: return ('white', .9)
            if .52 < c.z < .80 and abs(c.x) < .16: return j * 1.35
            return j * (.62 if c.y < -.62 and c.z < 1.1 else 1)
        organic(b, st, .0135, 8, None, coat); fur(b, st, .046, 15000, .26, (0, 1, -.55), .5); hoofs(b, .20, .072)
        with b.bone('hhead'):
            for q in (-1, 1): b.tube([(q * .10, -1.10, 1.61), (q * .22, -1.11, 1.63), (q * .35, -1.17, 1.67), (q * .43, -1.27, 1.77), (q * .43, -1.33, 1.90)], [.047, .044, .036, .023, .005], 'horn', 10); b.ball((q * .43, -1.33, 1.90), .016, 'brass', 7, 5); b.ball((q * .122, -1.265, 1.455), .021, 'eye', 9, 7); b.ball((q * .045, -1.598, 1.10), (.018, .008, .014), 'eye', 7, 5)
            strands(b, 'hair', 60, lambda: (lambda x: [Vector((x, -1.12, 1.655)), Vector((x * 1.2, -1.20, 1.63)), Vector((x * 1.3 + b.r.uniform(-.02, .02), -1.275, 1.54))])(b.r.uniform(-.07, .07)), .008); b.torus((0, -1.36, 1.33), .150, .012, 'leather', (48, 0, 0), 18, 5); b.tube([(-.13, -1.17, 1.60), (0, -1.21, 1.63), (.13, -1.17, 1.60)], .013, 'leather', 5)
        with b.bone('htail'): b.tube([(0, .97, 1.40), (0, 1.05, 1.30), (0, 1.09, 1.0), (0, 1.08, .74)], [.040, .030, .020, .018], m, 8); strands(b, 'hair', 50, lambda: (lambda a: [Vector((0, 1.08, .78)), Vector((math.cos(a) * .035, 1.08 + math.sin(a) * .035, .66)), Vector((math.cos(a) * .02, 1.08 + math.sin(a) * .02, .50))])(b.r.uniform(0, TAU)), .009)
    return f
def beast_at(b, build, at, k=1.0, ph=0.0, lod=.74):
    """A beast in harness. It walks while the rolling frames are drawn."""
    st = units.STEP[0]; pose = {**horse_pose(st + ph, 21), 'hneck': (3 * math.sin((st + ph) * TAU), 0, 0)} if st is not None else {'hFup.L': (5, 0, 0), 'hBup.R': (-5, 0, 0), 'hneck': (2 if ph else -2, 0, 5 if ph else -3)}
    with b.at(at, None, k): figure(b, HB, build, pose, (0, 0, 0), 0, lod)


# ---------------------------------------------------------------- wagons
def tilt(b, W, L, z, H, hoops, band=None, y0=0, flare=.0):
    """Cloth cover stretched over hoops: it sags between them, is seamed, laced and stained low down. Returns its shape."""
    sd = b.r.uniform(0, 50)
    def fn(u, v):
        a = math.pi * u; h = abs(math.sin(math.pi * v * hoops)) ** .8; e = math.sin(a); sag = .055 * h * (.35 + e) + .018 * noise.noise(Vector((u * 9 + sd, v * 13, 0))) + .012 * math.sin(u * 34 + 3 * math.sin(v * 9)) * h
        return Vector((-math.cos(a) * (W / 2 - sag) * (1 + .05 * e), y0 + (v - .5) * L * (1 + flare * e), z + max(0, e) ** .72 * (H - sag) - .05 * (1 - e) ** 6 * h))
    n0 = len(b.f); b.surf(fn, 44, 60, 'sailcloth', mats=(lambda i, j: 'silk' if band and band(i / 44, j / 60) else 'sailcloth'), jit=0)
    tint(b, n0, lambda p: (.50 + .50 * min(1, (p.z - z) / (H * .55) + .25 * noise.noise(p * 3.1))) * (.92 + .22 * noise.noise(p * 1.3) + .10 * noise.noise(p * 5)) * (1 - .20 * math.exp(-((abs((((p.y - y0) / L + .5) * hoops + .5) % 1 - .5)) / .05) ** 2)))
    for i in range(hoops + 1): line(b, fn, [(k / 22, min(.996, max(.004, i / hoops))) for k in range(23)], .026 if i in (0, hoops) else .012, 'plank' if i in (0, hoops) else 'cord', .012)
    for u in (.18, .82): line(b, fn, [(u, k / 40) for k in range(41)], .008, 'cord', .010)
    for q in (0, 1):
        for i in range(hoops * 3): v = (i + .5) / (hoops * 3); p = onto(fn, .03 if q == 0 else .97, v, .015); b.ball(p, .018, 'brass', 7, 5); b.tube([p, (p.x * 1.03, p.y + .03, z - .12), (p.x * .99, p.y + .06, z - .22)], .009, 'cord', 4)
    b.surf(lambda u, v: fn(.03 + .94 * u, .008 + v * .984) + Vector((math.cos(math.pi * u) * .05, 0, -.05)), 20, 16, 'brown')
    return fn
def sideboards(b, W, L, z, n=3, y0=0, h=.17, lean=.10, rail='wood'):
    for q in (-1, 1):
        for i in range(n): b.beam((q * (W / 2 + i * lean / n), y0 - L / 2, z + .10 + i * (h + .02)), (q * (W / 2 + i * lean / n), y0 + L / 2 + b.r.uniform(-.03, .03), z + .10 + i * (h + .02)), .045, 'plank', h=h, jit=.22)
        for k in range(5): y = y0 + L * (k / 4 - .5) * .96; b.beam((q * (W / 2 + .035), y, z - .08), (q * (W / 2 + .06 + lean), y, z + n * (h + .02) + .10), .07, 'timber'); [b.ball((q * (W / 2 + .075 + lean * t), y, z + .1 + t * n * (h + .02)), .016, 'iron', 6, 4) for t in (.1, .5, .85)]
        b.beam((q * (W / 2 + lean + .01), y0 - L / 2 - .05, z + n * (h + .02) + .06), (q * (W / 2 + lean + .01), y0 + L / 2 + .05, z + n * (h + .02) + .06), .075, rail, h=.055)
def floorboards(b, W, L, z, y0=0, mat='plank'): n = max(4, round(L / .2)); [b.box((b.r.uniform(-.01, .01), y0 - L / 2 + (i + .5) * L / n, z), (W, L / n * .94, .06), mat, jit=.24) for i in range(n)]
def chest(b, p, w=.7, d=.42, h=.36, rot=0, mat='plank'):
    with b.at(p, rot): b.box((0, 0, 0), (w, d, h * .62), mat); b.surf(lambda u, v: Vector(((v - .5) * w, -math.cos(math.pi * u) * d / 2, h * .62 + math.sin(math.pi * u) * h * .42)), 10, 1, mat); [b.box((x * w, 0, -.005), (.05, d + .025, h * .64), 'iron', ch=0) for x in (-.36, .36)]; [b.tube([(x * w, -math.cos(math.pi * i / 8) * (d / 2 + .01), h * .62 + math.sin(math.pi * i / 8) * (h * .42 + .012)) for i in range(9)], .02, 'iron', 4) for x in (-.36, .36)]; b.box((0, -d / 2 - .02, h * .45), (.09, .03, .12), 'brass')
def bedroll(b, p, L=.8, r=.13, mat='red', rot=0):
    with b.at(p, rot): b.rod((-L / 2, 0, r), (L / 2, 0, r), r, mat, seg=14); [b.torus((x * L, 0, r), r * 1.02, .014, 'leather', (0, 90, 0), 14, 4) for x in (-.3, .3)]; [b.torus((q * L * .5, 0, r), r * k, .008, 'brown', (0, 90, 0), 12, 4) for q in (-1, 1) for k in (.35, .7)]


@M('ox_cart', 'Ox caravan')
def _(A):
    b = A.part(); W, L, z = 1.30, 3.0, .92; y0 = .15
    [b.beam((q * .42, y0 - L / 2, z - .10), (q * .42, y0 + L / 2 + .1, z - .10), .11, 'timber', h=.15) for q in (-1, 1)]; [b.beam((-.62, y, z - .06), (.62, y, z - .06), .10, 'wood') for y in (y0 - 1.3, y0 - .5, y0 + .5, y0 + 1.3)]; floorboards(b, W, L, z, y0); sideboards(b, W, L, z, 3, y0)
    b.box((0, .15, .60), (1.0, .2, .28), 'timber'); axle(b, 1.86, .15, .72); b.box((0, y0 + L / 2, z), (W + .1, .06, .58), 'plank'); [b.beam((q * .4, y0 + L / 2 + .04, z), (q * .4, y0 + L / 2 + .04, z + .6), .06, 'iron', h=.03) for q in (-1, 1)]
    fn = tilt(b, 1.62, 2.9, z + .62, 1.12, 4, lambda u, v: .40 < u < .60 or v < .035 or v > .965, y0 + .05, .03)
    for q in (-1, 1): g = (lambda u, v, q=q: fn(.80 + (v - .5) * .36 if q > 0 else .20 - (v - .5) * .36, .5 + (u - .5) * .55 * q)); emblem(b, g, .5, .5, .50, .72, 'silk', .035, (0, y0, z + .9))
    # the load, seen at both open ends, and the things a trader hangs outside
    [b.sack((x, y, z + .06), .25, i * 50, 'linen') for i, (x, y) in enumerate(((-.34, -.75), (.32, -.8), (-.3, -.25), (.35, 1.2), (-.32, 1.25)))]; chest(b, (.0, -.30, z + .5), .8, .45, .4); bedroll(b, (0, 1.72, z + .60), 1.15, .14, 'red'); bedroll(b, (0, 1.70, z + .32), 1.05, .13, 'ochre'); b.barrel((.98, .95, .62), .17, .46); [b.torus((.98, .95, zz), .185, .012, 'cord', seg=14, sec=4) for zz in (.74, .98)]
    [b.lathe((-.90 - .02 * i, -.75 + i * .24, .80 + .05 * i), [(.05, 0), (.10, .02), (.115, .14), (.10, .16)], 'copper' if i % 2 else 'brass', 12) for i in range(3)]; b.rod((-.90, -.95, 1.02), (-.90, .1, 1.02), .015, 'wood', seg=5); b.box((.86, -1.42, 1.52), (.11, .11, .17), 'glow'); b.lathe((.86, -1.42, 1.69), [(.09, 0), (.02, .08)], 'iron', 8)
    b.rod((-.72, y0 + L / 2 + .08, z), (-.72, y0 + L / 2 + .08, z + 2.35), .026, 'wood'); b.flag((-.72, y0 + L / 2 + .08, z + 2.33), .75, .34, 'silk'); b.box((0, -1.62, z + .22), (1.15, .42, .07), 'wood'); [b.beam((q * .5, -1.45, z), (q * .5, -1.7, z + .22), .07, 'wood') for q in (-1, 1)]; b.box((0, -1.86, z - .22), (1.1, .34, .05), 'plank', rot=(14, 0, 0)); man(b, 'caravan_driver', (0, -1.50, z - .22), 0, SIT, .8)
    t = A.part('team'); t.ao = False; Y = -2.98; t.tube([(0, -1.2, .82), (0, -2.4, .90), (0, -3.85, 1.42)], [.06, .055, .045], 'wood', 9); yk = [(-1.02, Y - .72, 1.50), (-.82, Y - .74, 1.60), (-.56, Y - .74, 1.63), (-.28, Y - .74, 1.57), (0, Y - .74, 1.52), (.28, Y - .74, 1.57), (.56, Y - .74, 1.63), (.82, Y - .74, 1.60), (1.02, Y - .72, 1.50)]
    t.tube(yk, [.045, .065, .085, .07, .085, .07, .085, .065, .045], 'plank', 10); t.torus((0, Y - .80, 1.42), .08, .016, 'iron', (90, 0, 0), 14, 5); [t.torus((x, Y - .74, 1.6), .088, .012, 'iron', (0, 90, 0), 14, 4) for x in (-.9, -.14, .14, .9)]
    for q in (-1, 1):
        beast_at(t, ox2(q > 0), (q * .56, Y, 0), .95, .5 if q > 0 else 0); t.tube([(q * .56 + math.cos(a) * .27, Y - .76 + .05 * math.sin(a), 1.44 + math.sin(a) * .36) for a in [math.pi * (1 + i / 12) for i in range(13)]], .024, 'wood', 7)
        t.tube([(q * .50, Y - 1.32, 1.36), (q * .40, Y - .4, 1.72), (q * .28, -2.1, 1.70), (q * .16, -1.86, 1.46)], .010, 'darkleather', 4)
    [wheel2(A, f'wheel_{"L" if x > 0 else "R"}0', x, .15, .74, .13) for x in (-.93, .93)]


@M('royal_coach', 'Royal wagon')
def _(A):
    b = A.part(); W, L, z = 1.5, 3.9, .98
    [b.beam((q * .5, -L / 2, z - .14), (q * .5, L / 2, z - .14), .13, 'timber', h=.18) for q in (-1, 1)]; [axle(b, 2.0, y, y_) for y, y_ in ((-1.35, .56), (1.3, .68))]; [b.box((0, y, h), (1.15, .2, z - h - .08), 'timber') for y, h in ((-1.35, .56), (1.3, .68))]; floorboards(b, W, L, z); sideboards(b, W, L, z, 3, 0, .18, .12, 'gold')
    [b.box((0, q * L / 2, z), (W + .1, .07, .70), 'plank') for q in (-1, 1)]; b.box((0, -L / 2 - .32, z + .50), (1.35, .5, .08), 'wood'); b.box((0, -L / 2 - .30, z + .58), (1.25, .42, .08), 'silk', ch=.03); b.box((0, -L / 2 - .5, z - .1), (1.2, .5, .06), 'plank', rot=(16, 0, 0)); [b.beam((q * .55, -L / 2, z + .1), (q * .55, -L / 2 - .5, z + .52), .07, 'wood') for q in (-1, 1)]
    fn = tilt(b, 1.86, L + .2, z + .70, 1.36, 5, lambda u, v: .2 < v < .8, 0, .04)
    for v in (.2, .8): line(b, fn, [(i / 26, v) for i in range(27)], .024, 'gold', -.02); line(b, fn, [(i / 26, v) for i in range(27)], .024, 'gold', .02)
    for v in (0, 1): line(b, fn, [(i / 26, abs(v - .012)) for i in range(27)], .034, 'gold', .02)
    for q in (-1, 1): g = (lambda u, v, q=q: fn(.78 + (v - .5) * .42 if q > 0 else .22 - (v - .5) * .42, .5 + (u - .5) * .55 * q)); emblem(b, g, .5, .5, .56, .80, 'white', .035, (0, 0, z + .9)); [b.lathe(fn(.988 if q > 0 else .012, .06 + i * .0463) + Vector((q * .03, 0, -.17)), [(.030, 0), (.018, .13), (.024, .16)], 'gold', 7) for i in range(20)]
    line(b, fn, [(.5, i / 30) for i in range(31)], .030, 'gold', .015); line(b, fn, [(.5, i / 30) for i in range(31)], .030, 'gold', -.015); [b.lathe(fn(.5, v) + Vector((0, 0, .02)), [(.05, 0), (.07, .06), (.03, .11), (.05, .16), (.002, .24)], 'gold', 10) for v in (.02, .98)]
    for q in (-1, 1): b.rod((q * .84, L / 2 + .04, z + .5), (q * .84, L / 2 + .04, z + 2.55), .028, 'wood'); b.ball((q * .84, L / 2 + .04, z + 2.58), .045, 'gold', 9, 7); b.flag((q * .84, L / 2 + .04, z + 2.52), .62, .36, 'silk'); b.box((q * .86, -L / 2 - .1, z + .85), (.13, .13, .2), 'glow'); b.lathe((q * .86, -L / 2 - .1, z + 1.05), [(.11, 0), (.09, .03), (.02, .11)], 'gold', 8)
    chest(b, (0, L / 2 + .34, z - .02), 1.15, .5, .5); b.box((0, L / 2 + .34, z - .1), (1.3, .6, .06), 'wood'); [b.sack((x, -1.35, z + .06), .24, 20, 'linen') for x in (-.45, .45)]; chest(b, (0, -1.25, z + .06), .55, .4, .4)
    [wheel2(A, f'wheel_{"L" if x > 0 else "R"}0', x, -1.35, .56, .13) for x in (-1.0, 1.0)]; [wheel2(A, f'rear_{"L" if x > 0 else "R"}', x, 1.3, .68, .13, 58) for x in (-1.0, 1.0)]
    man(b, 'caravan_driver', (0, -L / 2 - .30, z + .16), 0, SIT, .8); harness(b, -2.0, .58, ('horse', 'horse2'), 'team'); b.ao = True
def harness(b, y, x, mats, cloth, k=1.0):
    """Two horses side by side in collars, with traces, reins and a pole."""
    b.beam((0, y + .4, .72), (0, y - 3.0, .92), .10, 'wood'); b.beam((-.85, y - .45, .80), (.85, y - .45, .80), .09, 'wood'); b.beam((-.6, y - 2.95, .95), (.6, y - 2.95, .95), .06, 'wood'); Y = y - 1.75
    for q, m in zip((-1, 1), mats):
        beast_at(b, lambda t: horse(t, m, cloth), (q * x, Y, 0), k, .5 if q > 0 else 0, .8)
        with b.at((q * x, Y - .67, 1.18), (68, 0, 0)): b.torus((0, 0, 0), .30, .055, 'leather', seg=22, sec=7); b.torus((0, 0, -.045), .30, .018, 'brass', seg=22, sec=5)
        for s in (-1, 1): b.tube([(q * x + s * .29, Y - .65, 1.08), (q * x + s * .32, Y + .15, .98), (q * x + s * .24, y - .45, .82)], .018, 'darkleather', 5)
        b.tube([(q * x, Y - 1.0, 1.62), (q * x * .72, Y + .25, 1.72), (q * x * .28, y - .62, 1.62)], .010, 'darkleather', 4)


@M('war_wagon', 'Armored war wagon (armor role)')
def _(A):
    b = A.part(); W, L, z = 2.0, 4.3, .95; chassis(b, 1.7, 4.2, .85, .2); [axle(b, 2.5, y, .64) for y in (-1.35, 1.35)]; floorboards(b, 1.95, 4.2, z)
    for a, l, o in ((0, 2.0, 2.15), (1, 4.3, 1.0), (2, 2.0, 2.15), (3, 4.3, 1.0)):  # thick upright planks, iron straps, gun slits with lifted shutters
        with b.wall_frame(a, o, z):
            n = round(l / .22); slits = [-1.45, 0, 1.45] if a % 2 else [0]
            for i in range(n): x = -l / 2 + (i + .5) * l / n; b.box((x, b.r.uniform(-.012, .012), 0), (l / n * .95, .11, 1.42 + b.r.uniform(-.035, .035)), b.r.choice(['plank', 'plank', 'wood']), jit=.26)
            for zz in (.10, .66, 1.24): b.box((0, -.066, zz), (l + .10, .045, .11), 'iron'); [b.ball((-l / 2 + (i + .5) * l / n, -.095, zz + .055), .022, 'steel', 7, 5) for i in range(n)]
            for x in slits: b.box((x, -.035, .84), (.40, .12, .22), 'eye', ch=0); b.box((x, -.20, 1.10), (.52, .045, .30), 'plank', rot=(-48, 0, 0)); [b.box((x + e * .16, -.215, 1.10), (.05, .055, .31), 'iron', rot=(-48, 0, 0), ch=0) for e in (-1, 1)]; b.lathe((x, -.02, .93), [(.05, 0), (.045, .30), (.062, .32), (.062, .38), (.035, .38)], 'bronze', 12, rot=(90, 0, 0))
            for q in (-1, 1): b.box((q * l / 2, -.05, -.05), (.14, .14, 1.56), 'timber')
            if a % 2:
                for x in (-.72, .72): n0 = len(b.f); b.surf(lambda u, v: Vector((x + (u - .5) * .74, -.13 - .025 * math.sin(u * 9 + x) * v, 1.32 - v * 1.02 - .13 * (1 - abs(u * 2 - 1)) * (v > .99))), 12, 12, 'silk', jit=0); b.rod((x - .42, -.13, 1.33), (x + .42, -.13, 1.33), .022, 'brass', seg=7); b.sigil((x, -.19, .84), .52, 'white', None, .02)
    # fighting deck: planked, with thick loopholed shields instead of a hollow battlement
    H = z + 1.42; floorboards(b, 1.98, 4.3, H, 0, 'wood'); [b.beam((q * 1.03, -2.2, H + .05), (q * 1.03, 2.2, H + .05), .11, 'timber') for q in (-1, 1)]
    for q in (-1, 1):
        for i in range(5): y = -1.8 + i * .9; [b.box((q * (1.04 + .02), y - .24 + k * .16, H + .06), (.07, .15, .62 - .07 * abs(k - 1.5)), 'plank', rot=(0, q * 7, 0), jit=.25) for k in range(4)]; b.box((q * 1.11, y, H + .32), (.03, .66, .07), 'iron', rot=(0, q * 7, 0), ch=0)
    for q in (-1, 1): [b.box((-.72 + i * .48, q * 2.18, H + .06), (.42, .07, .55), 'plank', rot=(-q * 6, 0, 0), jit=.25) for i in range(4)]
    b.barrel((.68, 1.65, H + .05), .16, .42); [b.rod((-.75 + i * .05, 1.45, H + .08), (-.70 + i * .05, 2.0, H + .34), .013, 'plank', seg=5) for i in range(8)]; b.rod((-.85, 2.05, H), (-.85, 2.05, H + 2.0), .034, 'wood'); b.ball((-.85, 2.05, H + 2.02), .05, 'gold', 8, 6); b.flag((-.85, 2.05, H + 1.98), .95, .48, 'silk')
    man(b, 'crossbowman', (.62, .72, H + .06), 25); man(b, 'crossbowman', (-.62, .30, H + .06), -35); man(b, 'gunner', (.1, 1.45, H + .06), 0, HAUL)
    t = A.part('ballista', (0, -.85, H + .06)); t.ao = False; t.cyl((0, 0, 0), .34, .10, 'timber', seg=20); t.cyl((0, 0, .1), .16, .24, 'wood', .12); t.torus((0, 0, .1), .33, .02, 'iron', seg=20, sec=5)
    with t.at((0, .1, .26), None, .72): bow_engine(t)
    t.anim = keys('rotation_euler', 2, (1, 0), (40, 35), (80, -35), (120, 0)); [wheel2(A, f'wheel_{"L" if x > 0 else "R"}{i}', x, y, .64, .16) for x in (-1.24, 1.24) for i, y in enumerate((-1.35, 1.35))]
    h = A.part('horses'); h.ao = False; harness(h, -2.25, .58, ('horse3', 'horse'), 'team')


# ---------------------------------------------------------------- ships
def foam(A, L, W, y=0):
    """A soft collar of foam where the hull meets the sea and a short trail behind."""
    f = A.part('wake'); f.ao = False; H = L * 1.42; X = W * 1.0 + 1.5; g = lambda u, v: Vector(((u - .5) * X, y - L * .55 + v * H, .02)); n = (44, 84); r = f.surf(g, *n, 'wake', jit=0)
    for k, i in enumerate(r):
        p = g((k % 45) / 44, (k // 45) / 84); t = (p.y - y) / L + .5; e = W * .5 * min(1, max(0, t + .02) / .30) ** .6 if t < 1 else W * .30; d = abs(p.x) - e; edge = min(1, (X / 2 - abs(p.x)) / .25)
        q = .95 * math.exp(-(max(0, d) / .20) ** 2) * (1 if t < 1 else 0) + .5 * math.exp(-((d - .42 - .35 * max(0, t)) / .13) ** 2) * max(0, 1 - t * 1.1) + (1.0 * math.exp(-(p.x / (W * .30)) ** 2) * max(0, 1 - (t - .98) / .34) if t > .98 else 0); f.mask[i] = (0, max(0, min(1, q * edge * min(1, max(0, t + .06) * 14))), 0)


def canvas(b, y, z, w, h, stripe=0, belly=.5, badge=True, tw=.86, yaw=0, reef=(.22, .40), tone=1.0, mat='sailcloth'):
    """Square sail: sewn from cloths, bellied by the wind, roped along its edges and laced to a tapered yard."""
    sd = b.r.uniform(0, 40)
    def fn(u, v):
        e = math.sin(math.pi * min(1, max(0, u))) ** .8 * math.sin(math.pi * min(1, max(0, v) * .84 + .02)) ** .9; n = .030 * noise.noise(Vector((u * 5 + sd, v * 2.4, 0))) + .022 * math.sin(u * 44) * math.exp(-v * 8)
        return Vector(((u - .5) * w * lerp(tw, 1, v) * (1 - .05 * math.sin(math.pi * v)), y - belly * 1.5 * e - .08 - n * min(1, v * 6), z - v * h + .16 * h * v * v * math.sin(math.pi * u)))
    with b.at((0, 0, 0), yaw):
        n0 = len(b.f); k = stripe * 6 if stripe else 42; b.surf(fn, k, 30, mat, mats=(lambda i, j: 'silk' if stripe and i // 6 % 2 else mat), jit=0); b.ft[n0:] = [tone * (.86 + .20 * noise.noise(Vector((c.x * .8, c.z * .8, sd)))) * (1 - .30 * max(0, noise.noise(Vector((c.x * 3 + 9, c.z * .5, sd))))) for c in [sum((b.v[j] for j in f), Vector()) / 4 for f in b.f[n0:]]]
        m = stripe or 7
        for i in range(1, m): line(b, fn, [(i / m, j / 16) for j in range(17)], .007, 'cord', .006, 4)
        for v in reef:
            line(b, fn, [(j / 18, v) for j in range(19)], .013, 'cord', .012, 4)
            for i in range(1, 14): p = onto(fn, i / 14, v, .016); b.tube([p, p + Vector((.012, -.018, -.12)), p + Vector((-.012, -.010, -.24))], .008, 'cord', 4)
        for e in ([(0, j / 14) for j in range(15)], [(1, j / 14) for j in range(15)], [(j / 18, 1) for j in range(19)]): line(b, fn, e, .021, 'cord', 0, 6)
        W2 = w * .5 * tw + .28; b.tube([(-W2, y, z + .05), (-W2 * .5, y, z + .06), (0, y, z + .06), (W2 * .5, y, z + .06), (W2, y, z + .05)], [.030, .060, .076, .060, .030], 'oak2', 10); [b.torus((lerp(-.48, .48, i / 15) * w * tw, y, z + .03), .080, .011, 'cord', (0, 90, 0), 12, 4) for i in range(16)]; [b.torus((q * .12, y, z + .06), .09, .018, 'iron', (0, 90, 0), 12, 5) for q in (-1, 1)]
        if badge: emblem(b, fn, .5, .56, .46 * h / w, .46, 'white' if stripe else 'silk', .035, (0, y + 3, z - h / 2))
        for q in (-1, 1): c = fn(0 if q < 0 else 1, 1); rope(b, c, (q * w * .40, y + 1.3, z - h * 1.36), .05, .014); rope(b, (q * W2 * .9, y, z + .06), (0, y + .03, z + h * .30), 0, .012)
    return fn


def spar(b, y, z, h, w, r=.12, nest=False, flag=True, stays=()):
    """Mast in hoops with proper shrouds, ratlines and deadeyes."""
    b.tube([(0, y, z), (0, y, z + h * .5), (0, y, z + h)], [r, r * .86, r * .45], 'oak2', 12); [b.torus((0, y, z + h * t), r * 1.02, .016, 'iron', seg=14, sec=5) for t in (.12, .3, .5, .66)]; b.ball((0, y, z + h + .03), .075, 'brass', 10, 7)
    for q in (-1, 1):
        ps = [Vector((q * w, y + d, z + .30)) for d in (-.42, .0, .42, .84)]; top = Vector((0, y, z + h * .80))
        for p in ps: b.rod(p + (top - p) * .05, top, .015, 'cord', seg=5); b.ball(p, (.045, .03, .055), 'oak3', 8, 6); b.ball(p + (top - p).normalized() * .16, (.045, .03, .055), 'oak3', 8, 6); b.rod(p, p + (top - p).normalized() * .2, .010, 'cord', seg=4)
        for i in range(1, 13): t = .04 + i * .068; b.tube([p.lerp(top, t) for p in ps], .009, 'cord', 4)
    if nest: b.lathe((0, y, z + h * .80), [(.20, 0), (.40, .10), (.46, .46), (.41, .46), (.36, .12), (.1, .10)], 'oak', 16, smooth=False); [b.torus((0, y, z + h * .80 + zz), rr, .018, 'iron', seg=18, sec=4) for zz, rr in ((.13, .415), (.42, .462))]
    for e in stays: rope(b, (0, y, z + h * .82), e, .02, .017)
    if flag: b.flag((0, y, z + h - .02), 1.0, .34, 'silk')


def deckhouse(b, L, W, wd, rail, dz):
    """Belaying pins, coils, anchors, bollards and scuppers along both sides."""
    fit_out(b, L, W, wd, rail, dz)
    for q in (-1, 1):
        for u in (.24, .72): x = q * wd(u) * .80; b.cyl((x, (u - .5) * L, dz(u)), .055, .28, 'oak3', seg=10); b.cyl((x, (u - .5) * L, dz(u) + .28), .075, .05, 'oak3', seg=10); [b.torus((x, (u - .5) * L, dz(u) + .1 + k * .035), .066, .016, 'cord', seg=12, sec=4) for k in range(3)]
        for i in range(9): u = .16 + i * .085; b.beam((q * wd(u) * .955, (u - .5) * L, dz(u)), (q * wd(u) * .975, (u - .5) * L, rail(u) - .02), .06, 'oak3', h=.07)
def netting(b, x, y, z, r=.4, mat='cord'):
    """A heap of brown net with cork floats."""
    for i in range(46): a = b.r.uniform(0, TAU); q = r * math.sqrt(b.r.random()); c = Vector((x + math.cos(a) * q, y + math.sin(a) * q, z + .16 * (1 - (q / r) ** 2) * b.r.uniform(.6, 1.3) + .01)); d = b.r.uniform(0, TAU); e = Vector((math.cos(d), math.sin(d), 0)) * r * .4; b.tube([c - e - Vector((0, 0, .03)), c, c + e.lerp(Vector((e.y, -e.x, 0)), .5) - Vector((0, 0, .03))], .010, mat, 4)
    for i in range(9): a = i * TAU / 9; b.ball((x + math.cos(a) * r * .9, y + math.sin(a) * r * .8, z + .05), (.05, .035, .035), 'fresh', 8, 6)
def fire2(b, x, y, z, k):
    """Tongues of flame, hot yellow at the root and orange at the tips."""
    for i in range(26):
        a, r = b.r.uniform(0, TAU), .30 * k * math.sqrt(b.r.random()); h = k * b.r.uniform(.55, 1.45) * (1.25 - r / (.42 * k)); w = b.r.uniform(-.16, .16) * k; px, py = x + math.cos(a) * r, y + math.sin(a) * r; hot = i % 3 == 0; h *= .6 if hot else 1
        b.tube([(px, py, z), (px + w * .7, py, z + h * .25), (px - w * .5, py + w, z + h * .55), (px + w * .5, py, z + h * .82), (px + w * .2, py, z + h)], [.05 * k, .10 * k, .070 * k, .032 * k, .003], 'blaze2' if hot else 'blaze', 7)


@S('fishing_boat', 'Fishing boat')
def _(A):
    b = A.part(); L, W = 4.8, 1.75; wd, ra, dz = hull(b, L, W, .58, .35, sheer=.42, deck=False)
    n = 9
    for i in range(n): a, c = lerp(-1, 1, (i + .05) / n), lerp(-1, 1, (i + .95) / n); b.surf(lambda u, v: (lerp(a, c, u) * wd(v) * .84, (v - .5) * L * .95, .14 + .10 * abs(lerp(a, c, u)) ** 2), 1, 14, 'plank', smooth=False, jit=.2)
    for i in range(10): u = .10 + i * .088; b.tube([(math.cos(a) * -wd(u) * .93, (u - .5) * L, max(.16, lerp(ra(u) - .06, .13, math.sin(a) ** .55))) for a in [math.pi * k / 14 for k in range(15)]], .030, 'timber', 6)
    for u, w in ((.30, .24), (.56, .26), (.80, .30)): b.box((0, (u - .5) * L, .42), (wd(u) * 1.84, w, .055), 'plank'); b.box((0, (u - .5) * L, .20), (.07, .07, .22), 'timber')
    b.tube([(0, -.55, .15), (0, -.55, 2.0), (0, -.55, 3.5)], [.062, .055, .03], 'wood', 10); b.tube([(.05, -.62, .9), (.10, .6, 2.4), (.12, 1.6, 3.45)], [.022, .028, .016], 'wood', 7)
    sf = lambda u, v: Vector((.10 + .30 * math.sin(math.pi * u) * math.sin(math.pi * min(1, .1 + v * .85)), lerp(-.50, lerp(1.62, 1.15, v), u), lerp(lerp(3.2, 3.42, u), lerp(.95, .85, u), v) + .10 * math.sin(math.pi * u) * v)); n0 = len(b.f); b.surf(sf, 22, 26, 'sailcloth', jit=0); tint(b, n0, lambda p: .80 + .16 * noise.noise(p * 1.7)); [line(b, sf, [(i / 5, k / 14) for k in range(15)], .008, 'cord', .008, 4) for i in range(1, 5)]; [line(b, sf, e, .018, 'cord') for e in ([(k / 12, 0) for k in range(13)], [(k / 12, 1) for k in range(13)], [(1, k / 12) for k in range(13)])]; emblem(b, sf, .5, .48, .45, .36, 'silk', .03, (0, .5, 2)); emblem(b, sf, .5, .48, .45, .36, 'silk', .03, (1, .5, 2)); rope(b, (.1, 1.2, .86), (0, 2.0, .62), .03); rope(b, (0, -.55, 3.4), (0, -2.35, 1.0), .02); b.flag((0, -.55, 3.5), .55, .22, 'silk')
    for x, y in ((.36, .72), (-.34, .78), (.30, 1.22)):  # baskets of fish
        b.lathe((x, y, .18), [(.17, 0), (.23, .15), (.25, .27), (.22, .27), (.18, .10)], 'wicker', 18); [b.torus((x, y, .18 + zz), rr, .015, 'wicker', seg=18, sec=5) for zz, rr in ((.05, .19), (.12, .222), (.19, .24), (.27, .245))]; [b.ball((x + b.r.uniform(-.13, .13), y + b.r.uniform(-.13, .13), .43 + b.r.uniform(-.02, .03)), (.035, .11, .024), 'steel', 9, 6, rot=(b.r.uniform(-20, 20), 0, b.r.uniform(0, 180))) for _ in range(13)]
    netting(b, -.05, -1.15, .24, .46); coil(b, .30, -.35, .22, .13); [b.tube([(q * .72, .02, .66), (q * 1.25, .42, .38), (q * 1.85, .85, .04)], .024, 'plank', 7) for q in (-1, 1)]; [b.box((q * 1.80, .82, .02), (.40, .15, .028), 'plank', rot=(0, q * 24, q * 36), center=True) for q in (-1, 1)]; [b.rod((q * .83, .06, .60), (q * .83, .06, .74), .022, 'iron', seg=6) for q in (-1, 1)]
    remat(b, SHIP); man(b, 'fisherman', (.02, 1.60, .02), 0, SIT, .8); man(b, 'sailor', (.02, .30, .02), 180, {**SIT, **{k: HAUL[k] for k in ('uarm.R', 'uarm.L')}}, .8); foam(A, L, W)


@S('transport_barge', 'Transport barge (landing craft)')
def _(A):
    """A flat-bottomed scow. The bow is one strong ramp, held up by chains until it drops on the beach."""
    b = A.part(); L, W, F_ = 8.2, 3.3, .88; hw = lambda t: W / 2 * (1 - .10 * max(0, .22 - t) / .22 - .16 * max(0, t - .74) / .26); rl = lambda t: F_ + .22 * max(0, .25 - t) * 4 * .5 + .55 * max(0, t - .7) ** 2 * 4; Y = lambda t: (t - .5) * L
    for q in (-1, 1):
        for j in range(7):
            v0, v1 = j / 7, (j + 1.15) / 7; n0 = len(b.f); mm = 'timber' if j == 0 else 'silk' if j == 1 else 'plank'; pt = lambda t, v, o: Vector((q * (hw(t) - .10 * v * v + o), Y(t), lerp(rl(t), -.45, min(1, v))))
            vs = [pt(i / 36, v, o) for v, o in ((v0, .0), (lerp(v0, v1, .6), .022), (v1, .034), (v1, 0)) for i in range(37)]; seams = [b.r.randrange(3, 34) for _ in range(3)]; tn = b.r.uniform(.8, 1.15)
            b.add(vs, [[r * 37 + i, r * 37 + i + 1, r * 37 + i + 38, r * 37 + i + 37][::1 if q < 0 else -1] for r in range(3) for i in range(36)], mm, tints=[(tn + .1 * sum(i > s for s in seams)) * (.42 if r == 2 else 1) * (.5 if i in seams else 1) for r in range(3) for i in range(36)]); tint(b, n0, lambda p: .62 if p.z < .12 else 1)
        b.surf(lambda u, v: (q * (hw(u) - .13), Y(u), lerp(rl(u) + .02, .38, v)), 24, 3, 'wood', smooth=False, jit=.1); b.tube([(q * (hw(i / 20) - .06), Y(i / 20), rl(i / 20) + .04) for i in range(21)], .085, 'timber', 8, sy=.7)
        for i in range(12): t = .07 + i * .078; b.beam((q * (hw(t) - .16), Y(t), .40), (q * (hw(t) - .13), Y(t), rl(t)), .10, 'timber', h=.09); b.beam((q * (hw(t) + .02), Y(t), -.1), (q * (hw(t) + .05), Y(t), rl(t) + .02), .09, 'timber', h=.07); b.ball((q * (hw(t) + .10), Y(t), rl(t) - .10), .020, 'iron', 6, 5)
        for i in range(4): t = .3 + i * .13; b.torus((q * (hw(t) + .13), Y(t), .42), .15, .040, 'cord', (0, 90, 0), 18, 6); b.rod((q * (hw(t) + .10), Y(t), .56), (q * (hw(t) + .02), Y(t), rl(t) + .05), .014, 'cord', seg=4)
    for i in range(38): t = (i + .5) / 38; b.box((b.r.uniform(-.015, .015), Y(t), .40), (hw(t) * 2 - .26, L / 38 * .93, .05), 'plank', jit=.22)
    for i in range(9): b.box((lerp(-1, 1, (i + .5) / 9) * hw(1) * .94, L / 2 - .02, -.4), (hw(1) * 2 / 9 * .94, .11, rl(1) + .42), 'plank', jit=.2)
    b.box((0, L / 2 - .02, rl(1)), (hw(1) * 2.1, .2, .09), 'timber'); b.sigil((0, L / 2 + .06, .75), .62, 'white', (0, 0, 180))
    with b.at((0, -L / 2 + .02, .30), (30, 0, 0)):  # the ramp, leaning forward
        n = 9; [b.box((lerp(-1, 1, (i + .5) / n) * hw(0) * .93, 0, 0), (hw(0) * 2 / n * .92, .09, 1.55 + b.r.uniform(-.02, .02)), 'plank', jit=.25) for i in range(n)]; [b.box((0, .07, zz), (hw(0) * 1.9, .05, .10), 'wood') for zz in (.2, .5, .8, 1.1, 1.38)]; [b.box((0, -.065, zz), (hw(0) * 1.95, .035, .10), 'iron') for zz in (.25, 1.25)]; [b.ball((lerp(-1, 1, (i + .5) / n) * hw(0) * .93, -.09, zz + .05), .022, 'steel', 6, 4) for i in range(n) for zz in (.25, 1.25)]
    for q in (-1, 1):
        p0, p1 = Vector((q * hw(0) * .93, -L / 2 - .66, 1.45)), Vector((q * hw(.12) * .95, Y(.12), rl(.12) + .25)); b.cyl((q * hw(.12) * .94, Y(.12), .4), .09, rl(.12), 'timber', seg=10); [b.torus(p0.lerp(p1, i / 11) - Vector((0, 0, .22 * math.sin(math.pi * i / 11))), .055, .015, 'iron', (90 * (i % 2), 0, 70), 10, 5) for i in range(12)]
    spar(b, 1.0, .45, 4.5, W * .44, .11, stays=((0, -L / 2 + .5, 1.1), (0, L / 2 - .1, 1.5))); canvas(b, .92, 4.35, 3.1, 2.3, 0, .42)
    b.lathe((.95, 1.9, .45), [(.02, 0), (.22, .01), (.12, .12), (.10, .45), (.2, .55), (.2, .62), (.02, .63)], 'wood', 14); [b.rod((.95, 1.9, .98), (.95 + math.cos(a) * .55, 1.9 + math.sin(a) * .55, 1.0), .022, 'plank', seg=6) for a in [i * TAU / 6 for i in range(6)]]
    [b.crate((x, y, .45), .58, r) for x, y, r in ((-.95, 2.55, 6), (-.28, 2.75, -8))]; b.crate((-.6, 2.62, 1.03), .46, 24); [b.barrel((-1.05, y, .45), .23, .58) for y in (.35, .88)]; b.barrel((-1.0, 1.42, .45), .23, .58); [b.sack((x, y, .45), .23, r) for x, y, r in ((1.05, .45, 0), (.98, .85, 40), (.72, .6, 90))]; coil(b, .55, 3.0, .45, .22); coil(b, -1.12, -2.0, .45, .16); b.tube([(0, 3.75, 1.75), (0, 4.45, .6), (0, 4.85, -.3)], [.05, .06, .05], 'wood', 8); b.box((0, 4.72, -.42), (.07, .5, .7), 'plank', rot=(-28, 0, 0))
    remat(b, SHIP); [man(b, n, p, r, None, .7) for n, p, r in (('swordsman', (-.80, -2.55, .45), 6), ('shield_bearer', (.0, -2.75, .45), 0), ('swordsman', (.80, -2.5, .45), -8), ('spearman', (-.95, -1.45, .45), 4), ('spearman', (-.10, -1.62, .45), -5), ('archer', (.85, -1.4, .45), 10), ('archer', (.35, -.45, .45), 0))]; man(b, 'sailor', (.0, 3.35, .45), 0, HAUL, .7); foam(A, L, W)


@S('cog', 'Trade cog')
def _(A):
    b = A.part(); L, W = 7.8, 2.9; wd, ra, dz = hull(b, L, W, 1.15, .7, sheer=.6, stripe='silk'); z = 1.62
    def castle(y0, y1, w0, w1, z, h):  # planked fighting platform with pierced sides, as on a real cog
        n = round(abs(y1 - y0) / .16); [b.box((0, lerp(y0, y1, (i + .5) / n), z), (lerp(w0, w1, (i + .5) / n), abs(y1 - y0) / n * .93, .07), 'plank', jit=.22) for i in range(n)]; P = [(-w0 / 2, y0), (w0 / 2, y0), (w1 / 2, y1), (-w1 / 2, y1)]
        for i in range(4):
            a, c = Vector((*P[i], z)), Vector((*P[(i + 1) % 4], z)); d = c - a; m = max(3, round(d.length / .36))
            for k in range(m + 1): p = a.lerp(c, k / m); b.beam(p - Vector((0, 0, .15)), p + Vector((0, 0, h + .1)), .075, 'timber')
            [b.beam(a + Vector((0, 0, zz)), c + Vector((0, 0, zz)), .06, 'timber', h=hh) for zz, hh in ((.06, .12), (h, .09))]
            for k in range(m): p, r = a.lerp(c, (k + .5) / m), math.degrees(math.atan2(d.y, d.x)); b.box((p.x, p.y, z + .12), (d.length / m * .80, .035, h * .62), 'silk' if k % 2 else 'white', rot=(0, 0, r), ch=.005)
    castle(3.85, 2.15, 1.75, 2.35, z, .48); castle(-2.35, -3.35, 1.55, .85, 1.72, .40)
    spar(b, 0, .8, 5.4, 1.32, .13, nest=True, stays=((0, -4.1, 1.95), (0, 3.7, 2.2))); canvas(b, -.1, 5.15, 3.7, 3.0, 7, .52, tw=.88); deckhouse(b, L, W, wd, ra, dz); d = dz(.6)
    b.box((0, 1.15, d - .02), (1.15, 1.0, .16), 'timber'); b.box((0, 1.15, d + .10), (.95, .8, .05), 'eye', ch=0); [b.sack((x, y, d + .02), .20, r) for x, y, r in ((-.24, .95, 0), (.2, 1.0, 50), (.0, 1.35, 100))]; b.box((.88, 1.0, d + .02), (.18, .9, .05), 'plank', rot=(0, 50, 0)); [b.barrel((x, y, dz(y / L + .5)), .24, .6) for x, y in ((-.95, .5), (-.95, 1.05), (.55, -1.5))]; b.barrel((.05, -1.72, dz(.28) + .24), .23, .56, (90, 0, 90)); b.crate((-.55, -1.45, dz(.3)), .52, 10); bedroll(b, (-.95, 1.65, d), .7, .12, 'red', 90); chest(b, (.9, 1.75, d), .6, .4, .36, 90); shipwheel(b, 0, 2.62, z + .07, .30); b.box((0, 3.95, z + .6), (.14, .14, .22), 'glow'); b.lathe((0, 3.95, z + .82), [(.12, 0), (.02, .12)], 'brass', 8)
    b.rod((0, -3.6, 2.0), (0, -5.0, 2.65), .075, 'wood', .045); rope(b, (0, -4.95, 2.62), (0, 0, 5.4), .02, .015); remat(b, SHIP)
    man(b, 'sailor', (0, 3.15, z + .07), 0, HAUL, .7); man(b, 'merchant', (.55, .35, d), 40, None, .7); man(b, 'sailor', (-.55, -.75, dz(.42)), 180, HAUL, .7); man(b, 'scout_foot', (0, -2.8, 1.80), 0, POINT, .7); foam(A, L, W)


@S('war_galley', 'War galley')
def _(A):
    b = A.part(); L, W = 11, 2.3; wd, ra, dz = hull(b, L, W, .95, .55, sheer=.42, stern=.55, stripe='red'); N = 12; ys = [-2.85 + i * .52 for i in range(N)]
    b.tube([(0, -5.5, .35), (0, -6.1, .30), (0, -6.9, .22), (0, -7.45, .18)], [.16, .20, .14, .035], 'bronze', 12); [b.torus((0, y, .29), r, .028, 'iron', (90, 0, 0), 16, 5) for y, r in ((-5.75, .19), (-6.35, .185), (-6.8, .155))]; [b.beam((q * .30, -4.9, .62), (q * .08, -6.4, .30), .07, 'timber') for q in (-1, 1)]
    for q in (-1, 1):  # the outrigger that carries the oars, with painted shields between the thole pins
        b.beam((q * 1.52, -3.25, .98), (q * 1.52, 3.25, .98), .10, 'timber', h=.11); [b.beam((q * .95, y, .86), (q * 1.55, y, .96), .07, 'timber') for y in (-3.2, -2.1, -1.0, .1, 1.2, 2.3, 3.2)]; [b.rod((q * 1.52, y + .12, 1.0), (q * 1.52, y + .12, 1.16), .018, 'iron', seg=5) for y in ys]
        for i, y in enumerate(ys):
            if i % 2 == 0: b.lathe((q * 1.60, y + .26, 1.12), [(.235, 0), (.225, .025), (.19, .045), (.07, .06), (.055, .10), (.004, .12)], 'silk' if i % 4 else 'white', 22, rot=(0, q * 78, 0)); b.torus((q * 1.61, y + .26, 1.12), .235, .016, 'iron', (0, q * 78, 0), 22, 5)
        for i in range(10): b.box((q * .62, ys[i + 1] + .16, .74), (.72, .17, .055), 'plank', jit=.2)
    n = 26; [b.box((0, -3.4 + i * 6.9 / n, .84), (.50, 6.9 / n * .92, .06), 'plank', jit=.22) for i in range(n)]; [b.beam((q * .25, -3.4, .80), (q * .25, 3.4, .80), .06, 'timber', h=.14) for q in (-1, 1)]
    n = 9; [b.box((0, -4.75 + i * .16, 1.12), (.55 + i * .11, .15, .06), 'plank', jit=.2) for i in range(n)]; [b.beam((q * .30, -4.8, 1.18), (q * .74, -3.45, 1.18), .08, 'timber', h=.30) for q in (-1, 1)]
    with b.at((0, -4.15, 1.42)): barrel_gun(b, 1.75, .16); [b.box((q * .17, .15, -.24), (.09, .95, .28), 'wood') for q in (-1, 1)]; [b.torus((0, y, 0), .185, .016, 'brass', (90, 0, 0), 16, 5) for y in (.25, -.12)]
    # one tall slanting sail, the mark of a galley: it leaves the deck in view
    b.tube([(0, -.75, .6), (0, -.78, 2.8), (0, -.82, 5.1)], [.13, .11, .07], 'wood', 12); [b.torus((0, -.78, zz), .125, .016, 'iron', seg=14, sec=5) for zz in (1.4, 2.4, 3.4)]; a0, a1 = Vector((.34, -4.1, 2.05)), Vector((-.05, 3.0, 7.0)); yard = [a0.lerp(a1, i / 10) + Vector((0, 0, -.35 * math.sin(math.pi * i / 10))) for i in range(11)]; b.tube([p + Vector((.12, 0, 0)) for p in yard], [.03, .05, .065, .075, .08, .08, .075, .065, .055, .045, .025], 'wood', 9)
    def lat(u, v): p = a0.lerp(a1, u) + Vector((.12, 0, -.35 * math.sin(math.pi * u))); f = Vector((.25, lerp(-3.95, 2.45, max(0, u) ** .85), lerp(1.95, 1.75, u))); e = max(0, math.sin(math.pi * u)) ** .7 * max(0, math.sin(math.pi * v * .92)) ** .9; return p.lerp(f, v) + Vector((.95 * e, 0, 0))
    k = 54; n0 = len(b.f); b.surf(lat, k, 26, 'sailcloth', mats=lambda i, j: 'silk' if i // 6 % 2 else 'sailcloth', jit=0); tint(b, n0, lambda p: .90 + .22 * noise.noise(p * .9)); [line(b, lat, [(i / 9, j / 12) for j in range(13)], .008, 'cord', .008, 4) for i in range(1, 9)]; [line(b, lat, e, .022, 'cord') for e in ([(j / 24, 1) for j in range(25)], [(1, j / 14) for j in range(15)])]; [b.torus(yard[i // 2].lerp(yard[min(10, i // 2 + 1)], .5 * (i % 2)) + Vector((.12, 0, 0)), .085, .011, 'cord', (90, 0, 0), 12, 4) for i in range(1, 20)]
    for s in (3, -3): emblem(b, (lambda u, v: lat(.60 + (u - .5) * (1 if s < 0 else -1) * .34, .50 + (v - .5) * .5)), .5, .5, .62, .62, 'white', .035, (s, 0, 3))
    rope(b, lat(1, 1), (.3, 3.6, 1.3), .05, .016); [rope(b, (0, -.82, 4.7), (q * 1.1, y, 1.0), 0, .014) for q in (-1, 1) for y in (-.5, -.05, .4)]; rope(b, (0, -.82, 5.0), (0, -5.1, 1.35), .02, .014); b.flag((0, -.82, 5.1), 1.25, .36, 'silk')
    aw = lambda u, v: Vector((-math.cos(math.pi * u) * (1.0 - .02 * abs(math.sin(v * math.pi * 4))), 3.35 + v * 2.0, 1.45 + math.sin(math.pi * u) ** .8 * (.98 - .05 * abs(math.sin(v * math.pi * 4))))); n0 = len(b.f); b.surf(aw, 28, 40, 'silk', mats=lambda i, j: 'silk' if j // 5 % 2 else 'ochre', jit=0); tint(b, n0, lambda p: .8 + .3 * min(1, (p.z - 1.4) / .8)); [line(b, aw, [(i / 20, v) for i in range(21)], .024, 'gold', .01) for v in (0, 1)]; [b.lathe(aw(u, (i + .5) / 14) + Vector((0, 0, -.13)), [(.028, 0), (.014, .13)], 'gold', 6) for u in (0, 1) for i in range(14)]; [b.rod((q * .98, y, .8), (q * .98, y, 1.5), .03, 'gold', seg=7) for q in (-1, 1) for y in (3.4, 4.35, 5.3)]
    b.tube([(0, 5.35, 1.4), (0, 5.95, 1.8), (0, 6.15, 2.4), (0, 5.85, 2.85)], [.10, .09, .07, .05], 'gold', 10); b.box((0, 5.9, 2.05), (.16, .16, .24), 'glow')
    for q, S_ in ((1, 'L'), (-1, 'R')):
        o = A.part('oars_' + S_, (q * 1.52, 0, .98)); o.ao = False
        for i, y in enumerate(ys): o.tube([(-q * .78, y, .16), (0, y + .05, .05), (q * 1.95, y + .18, -.88)], [.030, .032, .024], 'oak', 7); o.box((q * 1.82, y + .17, -.83), (.62, .15, .028), 'oak', rot=(0, q * 25, q * 4), center=True); o.box((q * 2.05, y + .185, -.94), (.18, .155, .032), 'white', rot=(0, q * 25, q * 4), center=True)
        o.anim = lambda ob, q=q: (keys('rotation_euler', 2, (1, -9 * q), (12, 9 * q), (24, -9 * q))(ob), keys('rotation_euler', 1, (1, 0), (6, -9 * q), (12, 0), (18, 5 * q), (24, 0))(ob))
    fit_out(b, L, W, wd, ra, dz); remat(b, SHIP); PULL = {**SIT, 'uarm.R': (-74, 0, 0), 'uarm.L': (-74, 0, 0), 'farm.R': (-14, 0, 0), 'farm.L': (-14, 0, 0), 'spine': (12, 0, 0)}
    for i in range(1, N - 1): [man(b, ('siege_crew', 'sailor')[i % 2], (q * .64, ys[i] + .40, .36), 180, PULL, .34) for q in (-1, 1)]
    man(b, 'marine', (.46, -3.3, .9), 0, None, .6); man(b, 'marine', (-.46, -3.2, .9), 8, None, .6); man(b, 'gunner', (0, -2.75, .9), 0, HAUL, .6); man(b, 'captain', (0, 2.95, .9), 0, POINT, .7); foam(A, L, W)


@S('fire_ship', 'Fire ship')
def _(A):
    b = A.part(); L, W = 6.2, 2.15; wd, ra, dz = hull(b, L, W, .8, .5, 'wood', .42, band='char'); d = dz(.5); spar(b, 0, .5, 4.1, .95, .11, flag=False)
    def rag(u, v): return Vector(((u - .5) * 2.7 * lerp(.9, 1, v), -.12 - .45 * math.sin(math.pi * u) * math.sin(math.pi * min(1, v + .1)), 4.0 - v * (1.9 + .30 * math.sin(u * 17) + .22 * math.sin(u * 41 + 1))))
    n0 = len(b.f); b.surf(rag, 44, 26, 'sailcloth', jit=0); burn = lambda p: noise.noise(p * 1.9 + Vector((3, 1, 7))) + (3.1 - p.z) * .42; dead = [k for k in range(n0, len(b.f)) if burn(sum((b.v[j] for j in b.f[k]), Vector()) / 4) > .62]
    for k in reversed(dead): [q.pop(k) for q in (b.f, b.fm, b.ft, b.fu, b.fs)]
    for k in range(n0, len(b.f)):
        t = burn(sum((b.v[j] for j in b.f[k]), Vector()) / 4)
        if t > .54: b.fm[k] = 'blaze'
        elif t > .30: b.fm[k] = 'char'; b.ft[k] = 1.5
        else: b.ft[k] = .92 - max(0, t) * 1.6
    b.tube([(-1.5, 0, 4.05), (0, 0, 4.06), (1.5, 0, 4.05)], [.03, .07, .03], 'char', 9); [b.torus((x * .22, 0, 4.03), .08, .011, 'cord', (0, 90, 0), 10, 4) for x in range(-5, 6)]; b.flag((0, 0, 4.6), .8, .3, 'silk')
    for x, y in ((-.52, -1.25), (.48, -1.15), (0, -1.65), (-.55, 1.35), (.55, 1.4), (-.02, 1.85), (.62, .35), (-.62, .4)): b.barrel((x, y, dz(y / L + .5)), .24, .56); b.lathe((x, y, dz(y / L + .5) + .55), [(.18, 0), (.15, .02), (.004, .03)], 'black', 14)
    for i in range(70): x, y = b.r.uniform(-.75, .75), b.r.uniform(-1.9, 2.1); a = b.r.uniform(0, TAU); q = .32; z = dz(y / L + .5) + b.r.uniform(.03, .16); b.rod((x - math.cos(a) * q, y - math.sin(a) * q, z), (x + math.cos(a) * q, y + math.sin(a) * q, z + b.r.uniform(-.04, .08)), b.r.uniform(.012, .03), b.r.choice(['straw', 'bark', 'char', 'straw']), seg=5)
    [b.tube([(q * wd(u) * 1.0, (u - .5) * L, ra(u) + .1), (q * (wd(u) + .1), (u - .5) * L, ra(u) - .1), (q * (wd(u) + .08), (u - .5) * L + .03, ra(u) - .38)], [.05, .04, .008], 'tarred', 6) for q in (-1, 1) for u in [.2 + i * .06 for i in range(11)]]; b.tube([(0, -3.3, 1.35), (0, -4.3, 1.75)], [.06, .04], 'char', 8); [b.tube([(q * .02, -4.3, 1.75), (q * .16, -4.5, 1.8), (q * .20, -4.35, 1.86)], [.025, .02, .004], 'iron', 6) for q in (-1, 1)]
    remat(b, {**SHIP, 'wood': 'oak3'}); [fire2(b, x, y, z, k) for x, y, z, k in ((0, -1.35, .95, .85), (-.4, .75, .75, 1.15), (.42, .15, .7, .9), (.15, 1.95, .95, 1.0), (.0, -2.3, .85, .45), (.75, 3.0 - 1.6, .95, .5))]; b.smoke((0, 1.0, 2.0), .95, 'smoke'); foam(A, L, W)


@S('bomb_ketch', 'Bomb ketch (shore bombardment)')
def _(A):
    b = A.part(); L, W = 8, 3; wd, ra, dz = hull(b, L, W, 1.0, .6, sheer=.4, stripe='silk'); d = dz(.3)
    spar(b, 1.3, .7, 5.6, 1.38, .13, stays=((0, -4.2, 1.5),)); canvas(b, 1.2, 5.5, 3.6, 2.7, 0, .46); spar(b, 3.25, .8, 3.7, .95, .09, flag=False); canvas(b, 3.15, 4.05, 2.1, 1.5, 0, .28, False, reef=(.3,)); b.rod((0, -3.6, 1.5), (0, -5.2, 2.05), .08, 'wood', .045); rope(b, (0, -5.1, 2.0), (0, 1.3, 5.2), .02, .015)
    b.lathe((0, -1.55, d), [(1.05, 0), (1.05, .13), (.98, .13)], 'timber', 28, smooth=False); [b.box((lerp(-.9, .9, i / 8), -1.55, d + .10), (.205, 2 * math.sqrt(max(.05, 1 - lerp(-.9, .9, i / 8) ** 2)), .05), 'plank', jit=.25) for i in range(9)]; b.torus((0, -1.55, d + .10), 1.03, .035, 'iron', seg=36, sec=6); [b.ball((math.cos(a) * 1.03, -1.55 + math.sin(a) * 1.03, d + .14), .030, 'steel', 7, 5) for a in [i * TAU / 16 for i in range(16)]]
    [b.box((q * .47, -1.5, d + .15), (.17, 1.05, .30), 'wood', ch=.03) for q in (-1, 1)]; [b.box((q * .47, -1.55, d + .42), (.19, .45, .20), 'wood', ch=.04, taper_y=.6) for q in (-1, 1)]; [b.box((q * .47, y, d + .14), (.20, .06, .33), 'iron', ch=0) for q in (-1, 1) for y in (-1.92, -1.1)]
    with b.at((0, -1.55, d + .52), (-56, 0, 0)):
        n0 = len(b.f); b.lathe((0, 0, 0), [(.06, -.52), (.10, -.48), (.07, -.42), (.24, -.38), (.30, -.28), (.30, -.10), (.34, -.08), (.34, -.02), (.30, 0), (.32, .22), (.37, .24), (.37, .30), (.33, .32), (.35, .56), (.42, .60), (.43, .72), (.40, .76), (.29, .76), (.27, .5)], 'bronze', 30, rot=(90, 0, 0)); b.ft[n0:] = [q * b.r.uniform(.72, 1.0) for q in b.ft[n0:]]; b.rod((-.58, 0, 0), (.58, 0, 0), .10, 'iron'); b.lathe((0, 0, 0), [(.285, .60), (.01, .605)], 'eye', 22, rot=(90, 0, 0)); [b.tube([(q * .12, -.10, .32), (q * .12, -.18, .42), (q * .12, -.28, .34)], .03, 'bronze', 7) for q in (-1, 1)]
    for i, (x, y) in enumerate(((-.95, .25), (-.60, .30), (-.78, .02), (.62, .28), (.95, .22), (.80, -.02))): b.ball((x, y, dz(y / L + .5) + .17), .165, 'black', 16, 12); b.cyl((x, y, dz(y / L + .5) + .32), .035, .05, 'wood', seg=8); b.rod((x, y, dz(y / L + .5) + .36), (x + .04, y, dz(y / L + .5) + .46), .010, 'cord', seg=4)
    [b.box((x, .15, dz(.52)), (.90, .75, .07), 'timber') for x in (-.78, .78)]; [b.barrel((x, y, dz(y / L + .5)), .19, .46) for x, y in ((1.12, .95), (-1.12, .95), (1.10, 1.45))]; gunports(b, wd, L, .35, [.3, 1.4, 2.5], .06); deckhouse(b, L, W, wd, ra, dz); grating(b, 0, .72, dz(.59), .8, .7); shipwheel(b, 0, 2.55, dz(.82), .30); b.tube([(.72, -.75, d + .1), (.72, -.75, d + .95)], .014, 'wood', 5); remat(b, SHIP)
    man(b, 'gunner', (.98, -.85, dz(.38)), 60, None, .7); man(b, 'gunner', (-.92, -.75, dz(.38)), -70, HAUL, .7); man(b, 'captain', (.55, 2.1, dz(.77)), 0, POINT, .7); man(b, 'sailor', (0, 2.95, dz(.87)), 0, HAUL, .7); foam(A, L, W)


@S('diving_boat', 'Diving boat (submersible)')
def _(A):
    b = A.part(); b.ao = False; L = 2.75; R = lambda y: .95 * max(.0, 1 - abs(y / L) ** 2.5) ** .62; n = 28; z0 = .08
    for i in range(n):  # oak staves, tarred at the seams
        a, c = TAU * (i + .03) / n, TAU * (i + .97) / n; cut = b.r.uniform(-1.2, 1.2); tn = b.r.uniform(.78, 1.16)
        for s0, s1, k in ((-.985 * L, cut - .012, 1), (cut + .012, .985 * L, 1.12)): n0 = len(b.f); b.surf(lambda u, v: Vector((math.cos(lerp(a, c, u)) * R(lerp(s0, s1, v)), lerp(s0, s1, v), z0 + math.sin(lerp(a, c, u)) * R(lerp(s0, s1, v)))), 2, 22, 'silk' if abs(math.cos((a + c) / 2)) < .20 and math.sin(a) > 0 else 'oak', jit=0); tint(b, n0, lambda p: tn * k * (.45 if p.z < .14 else .75 if p.z < .30 else 1))
    b.tube([(0, y, z0) for y in [L * (i / 12 - 1) for i in range(25)]], [max(.004, R(L * (i / 12 - 1)) - .02) for i in range(25)], 'tarred', 28)
    for y in (-2.25, -1.5, -.72, .72, 1.5, 2.25): b.torus((0, y, z0), R(y) + .012, .032, 'brass', (90, 0, 0), 48, 6); [b.ball((math.cos(t) * (R(y) + .045), y, z0 + math.sin(t) * (R(y) + .045)), .018, 'brass', 6, 5) for t in [j * TAU / 24 for j in range(24)]]
    b.lathe((0, -.05, .92), [(.50, -.06), (.52, .04), (.44, .07), (.42, .40), (.47, .44), (.47, .50), (.40, .54), (.30, .66), (.12, .73), (.004, .74)], 'bronze', 28); [b.ball((math.cos(t) * .49, -.05 + math.sin(t) * .49, .985), .020, 'brass', 6, 5) for t in [j * TAU / 18 for j in range(18)]]; b.torus((0, -.05, 1.74), .17, .020, 'iron', seg=20, sec=6); [b.rod((0, -.05, 1.74), (math.cos(t) * .17, -.05 + math.sin(t) * .17, 1.74), .014, 'iron', seg=5) for t in (0, 1.57, 3.14, 4.71)]; b.cyl((0, -.05, 1.62), .03, .13, 'iron', seg=8)
    for i in range(6):
        t = i * TAU / 6 - TAU / 4
        with b.at((math.cos(t) * .42, -.05 + math.sin(t) * .42, 1.16), (90, 0, math.degrees(t) + 90)): b.lathe((0, 0, -.02), [(.13, 0), (.13, .06), (.095, .07), (.09, .03)], 'brass', 16); b.lathe((0, 0, .02), [(.095, 0), (.05, .03), (.003, .04)], 'glass', 14)
    [b.ball((q * R(-1.85) * .72, -1.95, z0 + R(-1.85) * .66), .13, 'glass', 14, 10) or b.torus((q * R(-1.85) * .74, -1.95, z0 + R(-1.85) * .68), .125, .028, 'brass', (0, q * 45, 0), 20, 6) for q in (-1, 1)]
    b.tube([(.0, .85, .95), (0, .85, 1.95), (0, .80, 2.10), (0, .62, 2.12)], .052, 'brass', 10); b.torus((0, .60, 2.12), .058, .015, 'brass', (90, 0, 0), 12, 5); b.tube([(.22, 1.15, .8), (.22, 1.15, 1.45), (.30, 1.15, 1.55)], .035, 'iron', 8); n0 = len(b.f); b.lathe((0, -2.62, z0), [(.17, 0), (.12, .10), (.10, .42)], 'iron', 12, rot=(90, 0, 0)); [b.tube([(math.cos(t + k * .5) * .13 * (1 - k / 14), -2.95 - k * .055, z0 + math.sin(t + k * .5) * .13 * (1 - k / 14)) for k in range(13)], [.03 * (1 - k / 15) for k in range(13)], 'steel', 5) for t in (0, math.pi)]
    for q in (-1, 1):  # ribbed steering fins, and lifting rings on the back
        fin = lambda u, v, q=q: Vector((q * (.82 + u * .85), -1.35 + v * (.75 - .25 * u) + u * .22, .16 + .02 * math.sin(v * 3))); b.surf(fin, 8, 6, 'silk', jit=0); [line(b, fin, [(j / 6, v) for j in range(7)], .022, 'oak2') for v in (0, .5, 1)]; line(b, fin, [(1, j / 6) for j in range(7)], .022, 'oak2')
    [b.torus((0, y, 1.06), .09, .020, 'iron', (90, 0, 0), 14, 5) for y in (-1.3, 1.75)]; b.rod((0, 1.75, .9), (0, 1.75, 2.5), .022, 'oak2', seg=7); b.flag((0, 1.75, 2.5), .62, .30, 'silk'); rope(b, (0, 1.75, 2.4), (0, .02, 1.6), .06, .012); b.surf(lambda u, v: Vector((0, 2.35 + v * .6, z0 - .5 + u * 1.15)), 3, 3, 'oak2'); emblem(b, (lambda u, v: Vector((lerp(-.6, .6, u), -1.62 + v * .8, z0 + math.sqrt(max(.01, .90 ** 2 - lerp(-.6, .6, u) ** 2)) - .02))), .5, .5, .52, .72, 'white', .05, (0, -1.2, 0))
    p = A.part('screw', (0, 2.92, z0)); p.ao = False; p.ball((0, 0, 0), (.11, .16, .11), 'brass', 12, 8); [p.surf(lambda u, v, t=t: Vector((math.cos(t + (v - .5) * .75 * (.4 + u)) * (.08 + u * .44), (v - .5) * .24, math.sin(t + (v - .5) * .75 * (.4 + u)) * (.08 + u * .44))), 6, 5, 'brass') for t in (0, TAU / 3, 2 * TAU / 3)]; p.anim = spin('Y', 24); foam(A, 5.2, 1.7)
