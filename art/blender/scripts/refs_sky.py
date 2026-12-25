"""More flying machines and the sappers' tunnel: aerial screw, gun airship, tunnel mouth. Original designs in the period's drawing style."""
from kit import *
from machines import F, wing, pilot, barrel_gun, keys
from roster import lantern


@F('aerial_screw', 'Aerial screw (light transport)')
def _(A):
    b = A.part(); b.ao = False; b.lathe((0, 0, -.1), [(.2, 0), (1.35, 0), (1.42, .1), (1.35, .2), (.2, .2)], 'plank', 24)
    for i in range(8): a = i * TAU / 8; b.rod((math.cos(a) * 1.3, math.sin(a) * 1.3, .1), (math.cos(a) * 1.3, math.sin(a) * 1.3, .85), .035, 'wood', seg=6)
    b.torus((0, 0, .86), 1.3, .045, 'rope', seg=28, sec=5); [b.rod((math.cos(a) * 1.25, math.sin(a) * 1.25, .1), (0, 0, 2.0), .045, 'wood', seg=6) for a in (0.4, 2.5, 4.6)]
    b.gear((0, 0, .45), .5, .08, 16, 'brass'); pilot(b, .75, .1); pilot(b, -.8, .1); [b.tube([(math.cos(a) * 1.2, math.sin(a) * 1.2, -.1), (math.cos(a) * 1.5, math.sin(a) * 1.5, -.6)], .05, 'wood', 6) for a in (0, 1.57, 3.14, 4.71)]
    s = A.part('screw', (0, 0, 1.9)); s.ao = False; s.rod((0, 0, -1.4), (0, 0, 2.5), .06, 'wood', seg=8)
    def helix(u, v): a = u * TAU * 1.75; r = (.10 + v * 2.25) * (1 - .42 * u); return Vector((math.cos(a) * r, math.sin(a) * r, .1 + u * 2.1 - .16 * v * v))
    s.surf(helix, 64, 6, 'canvas', mats=lambda i, j: 'team' if j >= 5 else 'canvas'); [s.rod((0, 0, .1 + u * 2.1), tuple(helix(u, 1)), .022, 'wood', seg=5) for u in [i / 12 for i in range(13)]]
    s.anim = keys('rotation_euler', 2, (1, 0), (7, 180), (13, 360))


@F('war_airship', 'Royal airship (gunship)')
def _(A):
    b = A.part(); b.ao = False; z, L, R = 4.6, 6.4, 2.0
    env = lambda u, v: Vector((math.cos(u * TAU), 0, math.sin(u * TAU))) * (R * max(.02, math.sin(math.pi * min(1, max(0, v)) ** .86)) ** .62 * (1 + .02 * abs(math.sin(u * TAU * 6)))) + Vector((0, -L + v * 2 * L, z))
    b.surf(env, 48, 26, 'canvas', mats=lambda i, j: 'team' if (i // 4) % 3 == 0 else 'canvas'); [b.torus((0, -L + v * 2 * L, z), R * math.sin(math.pi * v ** .86) ** .62 * 1.02, .035, 'rope', (90, 0, 0), 32, 4) for v in (.25, .42, .58, .75)]
    [b.surf(lambda u, v, q=q: Vector((q * (.5 + u * 1.7), L - 2.0 + v * 1.9 + u * .5, z + .05 * v)), 6, 4, 'team') for q in (-1, 1)]; b.surf(lambda u, v: Vector((0, L - 2.0 + v * 1.9 + u * .5, z + .5 + u * 1.6)), 6, 4, 'team')
    b.surf(lambda u, v: Vector((math.cos(math.pi * (1 + u)) * .95 * math.sin(math.pi * (.08 + .84 * v)) ** .5, -2.7 + v * 5.4, 1.15 + math.sin(math.pi * (1 + u)) * .85)), 14, 14, 'plank'); b.box((0, 0, 1.0), (1.55, 4.3, .08), 'plank'); [b.rod((q * .92, -2.2, 1.45), (q * .92, 2.2, 1.45), .035, 'brass', seg=6) for q in (-1, 1)]
    for y in (-2.0, -.7, .7, 2.0):
        for q in (-1, 1): b.rod((q * .9, y, 1.15), (q * 1.45, y * 1.25, z - 1.25), .018, 'rope', seg=4)
    with b.at((0, -1.7, 1.25)): barrel_gun(b, 1.6, .15)
    pilot(b, 1.5, 1.05); pilot(b, -.4, 1.05); pilot(b, .5, 1.05); [b.sack((q * .85, y, .75), .13) for q in (-1, 1) for y in (-1.2, 0, 1.2)]; lantern(b, .0, 2.35, 1.5)
    for q in (-1, 1):
        w = A.part('fan' + str(q), (q * 1.25, 1.5, 1.35)); w.ao = False; w.ball((0, 0, 0), .12, 'brass', 8, 6); b.rod((q * .8, 1.5, 1.2), (q * 1.25, 1.5, 1.35), .05, 'brass', seg=6)
        for i in range(4): a = i * TAU / 4; w.surf(lambda u, v, a=a: Vector((math.cos(a + (v - .5) * .5) * (.1 + u * .85), (v - .5) * .3, math.sin(a + (v - .5) * .5) * (.1 + u * .85))), 4, 3, 'canvas')
        w.anim = keys('rotation_euler', 1, (1, 0), (7, 180 * q), (13, 360 * q))


@asset('tunnel_mouth', 'buildings', 'Sappers\' tunnel mouth')
def _(A):
    b = A.part(); R = b.r
    def mound(x, y): d = math.hypot(x / 2.9, (y - .9) / 2.3); return max(-.35, (1 - d * d) * 2.1 - .05)
    b.surf(lambda u, v: Vector(((u - .5) * 5.8, -.55 + v * 3.6, mound((u - .5) * 5.8, -.55 + v * 3.6) )), 34, 24, 'dirt')
    b.box((0, -.35, 0), (1.9, 1.2, 1.75), 'eye'); [b.beam((q * 1.02, -1.05, 0), (q * .92, -1.05, 2.0), .24, 'wood') for q in (-1, 1)]; b.beam((-1.35, -1.05, 2.05), (1.35, -1.05, 2.05), .28, 'wood'); [b.beam((q * .55, -1.05, 2.0), (q * 1.0, -1.05, 1.45), .13, 'wood') for q in (-1, 1)]
    [b.beam((-1.2, -1.0 + i * .28, 2.24), (1.2, -1.0 + i * .28, 2.3), .15, 'plank') for i in range(4)]; [b.rod((q * .32, -2.8, .05), (q * .32, -.6, .05), .03, 'iron', seg=5) for q in (-1, 1)]; [b.box((0, -2.7 + i * .42, 0), (1.0, .16, .06), 'plank') for i in range(5)]
    with b.at((0, -2.15, .12)): b.box((0, 0, .22), (.8, 1.05, .5), 'plank', ch=.02); [b.lathe((q * .43, y, .14), [(.02, -.04), (.17, -.04), (.17, .04), (.02, .04)], 'iron', 12) for q in (-1, 1) for y in (-.3, .3)]; [b.blob((R.uniform(-.3, .3), R.uniform(-.4, .4), .74), R.uniform(.12, .2), 'rock', .4, 1) for _ in range(9)]
    lantern(b, -1.35, -1.2, 1.5); [b.blob((R.uniform(-2.6, 2.6), R.uniform(-1.9, -.7) if abs(i % 5 - 2) else R.uniform(1, 2.6), .08), R.uniform(.1, .32), 'rock', .45, 1) for i in range(20)]; [b.sack((1.7 + .3 * (i % 2), -1.5 + i * .25, .14), .16) for i in range(4)]; b.rod((-1.9, -1.6, 0), (-1.55, -1.2, 1.1), .03, 'wood', seg=5); b.rod((-1.7, -1.75, 1.0), (-1.3, -1.0, 1.05), .035, 'iron', seg=5); [b.tuft(R.uniform(-2.8, 2.8), R.uniform(.6, 2.8), .2, .25, 10) for _ in range(20)]


@F('troop_glider', 'Troop glider (ten soldiers)')
def _(A):
    b = A.part(); b.ao = False; b.surf(lambda u, v: Vector((math.cos(math.pi * (1 + u)) * .72 * math.sin(math.pi * (.06 + .88 * v)) ** .5, -2.6 + v * 5.2, .15 + math.sin(math.pi * (1 + u)) * .75)), 14, 16, 'plank'); b.box((0, 0, -.38), (.8, 3.9, .06), 'timber')
    [b.torus((0, y, .12), .70, .035, 'brass', (90, 0, 0), 20, 4) for y in (-1.3, 0, 1.3)]; b.tube([(0, 2.3, .2), (0, 4.4, .75)], [.1, .04], 'plank', 7); [pilot(b, y, .0) for y in (-1.7, -.9, -.1, .7, 1.5)]
    for q in (-1, 1): wing(b, q, 5.6, 2.3, 1.15, 'canvas', ribs=9, sweep=.35); wing(b, q, 1.5, .9, 4.4 * 0 + 1.0, 'team', ribs=3) if False else None; [b.rod((q * .6, y, .15), (q * 1.9, y * .6, 1.45), .03, 'wood', seg=5) for y in (-.7, .7)]
    [b.surf(lambda u, v, q=q: Vector((q * u * 1.7, 3.5 + v * (1.0 - .4 * u) + u * .3, .62 + .03 * v)), 5, 4, 'team') for q in (-1, 1)]; b.surf(lambda u, v: Vector((0, 3.4 + v * 1.0 + u * .4, .6 + u * 1.1)), 5, 4, 'team')


@F('bomber_balloon', 'Bomber balloon (fire pots)')
def _(A):
    REG['observation_balloon']['fn'](A); b = A.part('rack'); b.ao = False
    for q in (-1, 1): b.box((q * .95, 0, .62), (.1, 1.9, .1), 'timber'); [b.rod((q * .5, y, 1.1), (q * .95, y, .66), .03, 'wood', seg=5) for y in (-.6, .6)]
    for q in (-1, 1):
        for y in (-.75, -.25, .25, .75): b.rod((q * .95, y, .6), (q * .95, y, .4), .015, 'rope', seg=4); b.ball((q * .95, y, .22), .19, 'iron', 10, 8); b.torus((q * .95, y, .3), .13, .025, 'brass', seg=10, sec=4)
    for i in range(5): a = i * TAU / 5; b.surf(lambda u, v, a=a: Vector((math.cos(a + (u - .5) * .5) * (2.0 - .75 * v), math.sin(a + (u - .5) * .5) * (2.0 - .75 * v), 4.1 - v * 1.0)), 4, 4, 'team')
