"""Your own machine (Survival): bodies, weapons and extras, drawn apart and stacked by the game. Original designs. Everything faces -Y.
Weapons and extras stand on z = 0; the game lifts them onto the deck of the body (DECK in src/game/render.ts)."""
from kit import *
from machines import chassis, axle, wheels, floorboards
O = lambda n, l: asset(n, 'siege', l)


@O('own_runner', 'Own machine: runner')
def _(A):
    b = A.part(); chassis(b, 1.5, 4.2, .95, .16); [axle(b, 2.3, y, z) for y, z in ((-1.25, .62), (1.15, .85))]; floorboards(b, 1.8, 3.9, 1.12)
    for q in (-1, 1):
        b.box((q * .92, 0, 1.12), (.09, 3.9, .34), 'team'); b.box((q * .95, 0, 1.44), (.12, 4.0, .08), 'brass'); [b.ball((q * .985, -1.7 + i * .56, 1.29), .05, 'brass', 8, 6) for i in range(7)]
        b.tube([(q * .7, -1.9, 1.1), (q * .62, -2.45, 1.2), (q * .4, -2.85, 1.55), (q * .18, -2.95, 1.95)], [.1, .09, .07, .04], 'timber', 8)
    b.box((0, -1.98, 1.1), (1.75, .1, .5), 'plank'); b.lathe((0, -2.04, 1.36), [(.3, 0), (.24, .05), (.06, .12)], 'brass', 16, rot=(90, 0, 0)); b.gear((0, 1.98, 1.35), .36, .09, 14, 'bronze', (0, 0, 90))
    wheels(A, [-1.12, 1.12], [-1.25], .62); wheels(A, [-1.16, 1.16], [1.15], .85, .14, 48, 12)


@O('own_fortress', 'Own machine: fortress')
def _(A):
    b = A.part(); W, L, z = 2.3, 4.6, .85; chassis(b, 1.9, 4.5, .8, .2); [axle(b, 2.9, y, .62) for y in (-1.5, 0, 1.5)]
    for a, l, o in ((0, W, L / 2), (1, L, W / 2), (2, W, L / 2), (3, L, W / 2)):
        with b.wall_frame(a, o, z):
            n = round(l / .24); [b.box((-l / 2 + (i + .5) * l / n, 0, 0), (l / n * .95, .13, 1.1), b.r.choice(['plank', 'wood']), jit=.22) for i in range(n)]
            for zz in (.06, .92): b.box((0, -.08, zz), (l + .12, .05, .13), 'iron'); [b.ball((-l / 2 + (i + .5) * l / n, -.115, zz + .065), .026, 'steel', 7, 5) for i in range(n)]
            for x in ([-1.4, 0, 1.4] if a % 2 else [-.5, .5]): b.box((x, -.05, .45), (.34, .12, .2), 'eye', ch=0); b.lathe((x, -.03, .55), [(.07, 0), (.06, .34), (.08, .36), (.08, .42), (.04, .42)], 'bronze', 12, rot=(90, 0, 0))
            for q in (-1, 1): b.box((q * l / 2, -.04, -.05), (.17, .17, 1.5), 'timber'); b.lathe((q * l / 2, -.04, 1.45), [(.11, 0), (.08, .1), (.0, .2)], 'brass', 10)
    floorboards(b, W + .1, L + .1, z + 1.1); [b.box((q * (W / 2 + .02), y, z + 1.12), (.12, .5, .34), 'timber') for q in (-1, 1) for y in (-1.8, -.6, .6, 1.8)]; [b.banner((q * (W / 2 + .12), .75, 1.85), .5, .8, 90 * q) for q in (-1, 1)]
    wheels(A, [-1.4, 1.4], [-1.5, 0, 1.5], .62, .17)


@O('own_beetle', 'Own machine: beetle')
def _(A):
    b = A.part(); n = 18; chassis(b, 1.7, 3.6, .55, .18)
    b.lathe((0, 0, .5), [(1.62, 0), (1.7, .16), (1.62, .3)], 'plank', n, sy=1.28, smooth=False); b.lathe((0, 0, .8), [(1.68, 0), (1.7, .09), (1.6, .1)], 'brass', n, sy=1.28, smooth=False)
    b.lathe((0, 0, .88), [(1.6, 0), (1.48, .42), (1.2, .78), (.86, 1.0), (.0, 1.02)], 'steel', n, sy=1.28, smooth=False)
    for i in range(n):
        a = TAU * i / n; c, s = math.cos(a), math.sin(a) * 1.28; P = [(1.62, .88), (1.5, 1.3), (1.22, 1.66), (.87, 1.88)]; [b.beam((c * r0, s * r0, z0 + .02), (c * r1, s * r1, z1 + .02), .06, 'iron', h=.05) for (r0, z0), (r1, z1) in zip(P, P[1:])]; [b.ball((c * r * 1.015, s * r * 1.015, z + .03), .045, 'brass', 7, 5) for r, z in P[1:3]]
    for q in (-1, 1): b.tube([(q * .35, -1.95, .95), (q * .6, -2.5, 1.1), (q * .45, -2.95, 1.0), (q * .15, -3.1, .9)], [.1, .085, .06, .03], 'iron', 8); b.ball((q * .5, -1.78, 1.28), .13, 'glow', 10, 8); b.torus((q * .5, -1.86, 1.28), .15, .035, 'brass', (90, 0, 0), 14, 5)
    b.lathe((0, 0, 1.88), [(.95, 0), (.95, .09), (.0, .09)], 'team', n, sy=1.2, smooth=False); wheels(A, [-1.22, 1.22], [-1.25, 1.25], .42, .2)


def turn(b, r=.5): b.lathe((0, 0, 0), [(r, 0), (r, .1), (r * .8, .14), (r * .8, .2), (0, .2)], 'iron', 18, smooth=False)
@O('own_cannon', 'Own weapon: great cannon')
def _(A):
    b = A.part(); turn(b, .62); [b.box((q * .4, .1, .18), (.14, 1.25, .5), 'timber', ch=.04) for q in (-1, 1)]; [b.box((q * .48, .1, .45), (.03, 1.15, .08), 'brass') for q in (-1, 1)]
    g = A.part('barrel', (0, .1, .78), (-5, 0, 0)); g.ao = False; g.lathe((0, 0, 0), [(.02, -1.05), (.13, -1.0), (.09, -.9), (.3, -.8), (.33, -.6), (.31, .2), (.36, .24), (.36, .34), (.27, .38), (.24, 1.6), (.31, 1.68), (.33, 1.82), (.27, 1.92), (.16, 1.92), (.15, 1.5)], 'bronze', 20, rot=(90, 0, 0)); g.rod((-.52, 0, 0), (.52, 0, 0), .1, 'iron'); [g.torus((0, -y, 0), r, .035, 'brass', (90, 0, 0), 18, 5) for y, r in ((-.3, .33), (.75, .27), (1.2, .26))]; g.lathe((0, 0, 0), [(.16, 1.86), (.01, 1.865)], 'eye', 14, rot=(90, 0, 0))
    g.anim = keys('location', 1, (1, 0), (6, 0), (8, .42), (28, 0))


@O('own_pipes', 'Own weapon: organ pipes')
def _(A):
    b = A.part(); turn(b, .55); [b.beam((q * .75, .1, .1), (q * .75, .1, .85), .12, 'timber') for q in (-1, 1)]; b.beam((-.8, .1, .15), (.8, .1, .15), .14, 'timber')
    g = A.part('pipes', (0, .1, .8), (-9, 0, 0)); g.ao = False
    for k in range(3):
        for i in range(7): x = -.6 + i * .2; L = 1.15 + (3 - abs(i - 3)) * .1; g.tube([(x, .55, k * .19), (x, -L, k * .19), (x, -L - .08, k * .19)], [.08, .065, .085], 'brass' if k == 2 else 'steel', 10); g.ball((x, -L - .085, k * .19), (.05, .008, .05), 'eye', 8, 4)
    [g.box((0, y, -.12), (1.55, .12, .64), 'plank') for y in (.42, -.5)]; g.box((0, .62, -.1), (1.55, .1, .6), 'team'); g.anim = keys('location', 1, (1, 0), (4, .1), (10, .04), (18, .12), (30, 0))


@O('own_bow', 'Own weapon: giant crossbow')
def _(A):
    b = A.part(); turn(b, .5); b.beam((0, .1, .15), (0, .1, .75), .26, 'timber')
    g = A.part('stock', (0, .1, .85), (-5, 0, 0)); g.ao = False; g.beam((0, 1.35, 0), (0, -1.7, 0), .24, 'plank', h=.2); g.box((0, -1.35, -.12), (.42, .3, .4), 'iron'); g.box((0, 1.1, .1), (.34, .4, .2), 'brass'); g.rod((-.4, 1.15, .2), (.4, 1.15, .2), .06, 'iron')
    for q in (-1, 1): g.tube([(q * .15, -1.38, .08), (q * .8, -1.46, .1), (q * 1.4, -1.2, .1), (q * 1.8, -.72, .1), (q * 1.92, -.75, .1)], [.12, .11, .085, .05, .035], 'steel', 8); g.rod((q * 1.8, -.72, .1), (0, .55, .17), .025, 'rope', seg=5)
    d = A.part('dart', (0, .1, 1.03), (-5, 0, 0)); d.ao = False; d.rod((0, .55, 0), (0, -1.95, 0), .055, 'wood'); d.lathe((0, -1.9, 0), [(.12, 0), (.0, .42)], 'iron', 8, rot=(90, 0, 0)); [d.box((x, .35, z), (w, .4, h), 'red') for x, z, w, h in ((0, 0, .3, .02), (0, -.13, .02, .3))]
    d.anim = keys('location', 1, (1, 0), (6, 0), (8, -1.3), (20, -.2), (28, 0))


@O('own_dragon', 'Own weapon: dragon mouth')
def _(A):
    b = A.part(); turn(b, .55); b.lathe((0, .75, .18), [(.42, 0), (.46, .1), (.46, .8), (.3, 1.02), (.1, 1.08), (.1, 1.2)], 'bronze', 18); [b.torus((0, .75, z), .47, .035, 'iron', seg=18, sec=5) for z in (.4, .85)]
    b.tube([(0, .5, .7), (0, .0, .75), (0, -.45, 1.0), (0, -.8, 1.15)], [.17, .2, .22, .24], 'iron', 12); [b.box((0, .3 - i * .28, .97 + i * .09), (.05, .2, .2), 'red', taper=.2) for i in range(4)]
    h = A.part('head', (0, -.85, 1.15), (-4, 0, 0)); h.ao = False; h.box((0, -.05, -.06), (.5, .6, .36), 'bronze', ch=.09); h.box((0, -.6, .04), (.4, .75, .17), 'bronze', ch=.05, taper=.85); h.box((0, -.52, -.24), (.36, .65, .1), 'bronze', ch=.03, rot=(14, 0, 0)); h.box((0, -.5, -.06), (.3, .6, .08), 'glow', ch=0)
    for q in (-1, 1): h.ball((q * .25, -.2, .23), .075, 'glow', 10, 8); h.tube([(q * .18, .15, .26), (q * .3, .5, .46), (q * .26, .85, .72)], [.085, .06, .02], 'brass', 8); [h.lathe((q * .16, -.42 - i * .16, .06), [(.035, 0), (0, -.13)], 'white', 6) for i in range(4)]
    h.anim = keys('rotation_euler', 0, (1, 0), (6, 10), (10, -8), (28, 0))


@O('own_plates', 'Own extra: iron plates')
def _(A):
    b = A.part()
    for a, x, y in ((0, 0, .12), (32, .82, -.12), (-32, -.82, -.12)):
        with b.at((x, y, 0), -a): b.box((0, 0, .02), (.88, .1, 1.35), 'steel', ch=.05); b.box((0, -.07, .55), (.9, .05, .12), 'brass'); b.sigil((0, -.09, .95), .34, 'brass'); [b.ball((q * .36, -.07, z), .04, 'brass', 7, 5) for q in (-1, 1) for z in (.15, .4, .8, 1.22)]; b.lathe((0, 0, 1.36), [(.09, 0), (0, .36)], 'iron', 6)


@O('own_sails', 'Own extra: sails')
def _(A):
    b = A.part(); b.rod((0, 0, 0), (0, 0, 3.5), .075, 'wood'); b.ball((0, 0, 3.55), .1, 'brass')
    for z, w, h in ((2.95, 1.25, 1.05), (1.75, 1.6, 1.0)):
        b.rod((-w, -.08, z), (w, -.08, z), .05, 'timber'); b.surf(lambda u, v: Vector(((u - .5) * w * 1.85, -.12 - math.sin(math.pi * u) * math.sin(math.pi * (.15 + v * .8)) * .42, z - .04 - v * h)), 14, 8, 'team' if w < 1.4 else 'linen')
    [b.rod((q * 1.2, -.08, 2.95), (q * .85, .5, .1), .018, 'rope', seg=5) for q in (-1, 1)]


@O('own_drum', 'Own extra: healing drum')
def _(A):
    b = A.part(); [b.beam((q * .75, 0, 0), (q * .6, 0, 1.75), .12, 'timber') for q in (-1, 1)]; b.beam((-.85, 0, 1.75), (.85, 0, 1.75), .13, 'timber')
    b.lathe((0, .32, .95), [(.55, 0), (.62, .12), (.62, .52), (.55, .64)], 'red', 20, rot=(90, 0, 0)); [b.lathe((0, y, .95), [(.55, 0), (0, .01)], 'linen', 20, rot=(r, 0, 0)) for y, r in ((-.33, 90), (.33, -90))]; [b.torus((0, y, .95), .59, .045, 'brass', (90, 0, 0), 20, 5) for y in (-.3, .3)]
    for y in (-.36, .36): b.box((0, y, .78), (.12, .03, .34), 'leaf2', ch=0); b.box((0, y, .89), (.34, .03, .12), 'leaf2', ch=0)
    [b.lathe((q * .62, 0, 1.82), [(.09, 0), (.0, .22)], 'brass', 8) for q in (-1, 1)]


@O('own_horn', 'Own extra: war horn')
def _(A):
    b = A.part(); b.beam((0, .1, 0), (0, .1, 1.1), .16, 'timber'); b.beam((-.35, .1, .05), (.35, .1, .05), .14, 'timber')
    P = [(0, .85, 1.0), (0, .4, 1.12), (0, 0, 1.35), (0, -.3, 1.75), (0, -.55, 2.2), (0, -.85, 2.5), (0, -1.15, 2.6)]; b.tube(P, [.04, .07, .11, .16, .23, .34, .5], 'brass', 16); b.ball((0, -1.16, 2.6), (.42, .03, .42), 'eye', 16, 8); [b.torus(P[i], r, .03, 'red', (90 - i * 9, 0, 0), 14, 5) for i, r in ((1, .09), (3, .18))]; b.flag((0, .1, 1.7), .7, .45)
