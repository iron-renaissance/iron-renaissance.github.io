"""Things lying beside an old fortress: a wrecked wagon, a caravan on its side, a chest of coins."""
from kit import *


def coins(b, x, y, z, r, n, up=.0):
    """A spill of gold coins, heaped in the middle."""
    if up: b.lathe((x, y, z), [(r * .62, 0), (r * .50, up * .45), (r * .28, up * .82), (.01, up)], 'gold', 16)
    for _ in range(n):
        q = b.r.random() ** .7 * r; a = b.r.uniform(0, TAU); h = up * max(0, 1 - q / (r * .62)) ** .8; b.lathe((x + math.cos(a) * q, y + math.sin(a) * q, z + h + .015), [(.075, 0), (.075, .022)], 'gold', 9, rot=(b.r.uniform(-28, 28), b.r.uniform(-28, 28), 0))


def bed(b, cover):
    """The body of a wagon, 3 long, standing on z=0 where its axles are."""
    b.box((0, 0, .10), (1.45, 3.0, .10), 'plank')
    for q in (-1, 1): [b.beam((q * .70, y, .1), (q * .84, y, .78), .08, 'timber') for y in (-1.35, -.45, .45, 1.35)]; [b.beam((q * x, -1.48, z), (q * x, 1.48, z), .05, 'plank', h=.18) for x, z in ((.74, .30), (.79, .52), (.83, .74))]; b.beam((q * .5, -1.5, .02), (q * .48, -3.2, .10), .10, 'wood')
    [b.box((0, y, .14), (1.5, .06, .62), 'plank') for y in (-1.47, 1.47)]; [b.rod((-.95, y, 0), (.95, y, 0), .06, 'iron') for y in (-.95, .95)]
    if cover:
        b.surf(lambda u, v: Vector((math.cos(math.pi * u) * .90, (v - .5) * 3.1, .72 + math.sin(math.pi * u) * 1.12 + .04 * math.cos(v * TAU * 4))), 16, 18, cover)
        for y in (-1.45, -.5, .5, 1.45): b.tube([(math.cos(math.pi * i / 12) * .92, y, .72 + math.sin(math.pi * i / 12) * 1.15) for i in range(13)], .035, 'wood', 6)


@asset('lootcart', 'props', 'Wrecked wagon')
def _(A):
    b = A.part()
    with b.at((0, .2, .42), (0, 17, 24)):  # one wheel gone: it sags on that side
        bed(b, None); [b.wheel((-.98, y, 0), .60) for y in (-.95, .95)]; b.wheel((.98, -.95, .05), .60); [b.sack((x, y, .2), .28, i * 50) for i, (x, y) in enumerate(((-.3, -.8), (.2, -.2), (-.2, .6)))]; b.crate((.25, .9, .2), .6, 15)
    with b.at((1.75, -.9, .07), (88, 0, 30)): b.wheel((0, 0, 0), .60)
    b.logs((-1.9, -1.2, .02), 4, 1.7, .13, 35); b.crate((1.7, .9, .02), .55, 25); b.sack((1.2, -1.7, .02), .28, 70); coins(b, .5, -2.0, 0, .62, 46, .16); b.planks((-1.4, 1.5, .02), 3, 1.5, 70); [b.tuft(x, y, 0, .3, 12, .14) for x, y in ((-1.2, .3), (2.2, .2), (.4, 2.0))]


@asset('caravan', 'props', 'Tipped caravan')
def _(A):
    b = A.part()
    with b.at((-.35, .3, .98), (0, 97, 18)):  # over on its side, wheels in the air
        bed(b, 'linen'); [b.wheel((q * .98, y, 0), .62) for q in (-1, 1) for y in (-.95, .95)]
        for y in (-1.0, 0, 1.0): b.surf(lambda u, v, y=y: Vector((math.cos(math.pi * u) * .925, y + (v - .5) * .34, .74 + math.sin(math.pi * u) * 1.15 + .04 * math.cos((y / 3.1 + .5) * TAU * 4))), 14, 2, 'red')
    for x, y, r, m in ((2.1, -.7, 20, 'red'), (2.5, -.1, 65, 'ochre'), (1.9, -1.4, -15, 'purple')): b.rod((x - math.cos(D(r)) * .6, y - math.sin(D(r)) * .6, .17), (x + math.cos(D(r)) * .6, y + math.sin(D(r)) * .6, .17), .16, m, seg=12); [b.rod((x + q * math.cos(D(r)) * .32, y + q * math.sin(D(r)) * .32, .17), (x + q * math.cos(D(r)) * .37, y + q * math.sin(D(r)) * .37, .17), .17, 'brass', seg=12) for q in (-1, 1)]
    with b.at((.9, -1.9, .24), (0, 82, 40)): b.lathe((0, 0, 0), [(.13, 0), (.27, .2), (.29, .38), (.15, .6), (.12, .66), (.18, .73)], 'tile', 14)
    b.lathe((-.1, -2.1, .02), [(.13, 0), (.27, .2), (.29, .38), (.15, .6), (.12, .66), (.18, .73)], 'tile', 14); b.crate((2.3, 1.0, .02), .62, 35); b.sack((-1.6, -1.7, .02), .3, 20); b.sack((-1.1, -2.0, .02), .25, 90); coins(b, 1.5, -2.3, 0, .8, 70, .2)


@asset('chest', 'props', 'Chest of coins')
def _(A):
    b = A.part()
    with b.at((0, 0, 0), 14):
        b.box((0, 0, 0), (1.5, .95, .72), 'wood', ch=.03); [b.box((x, 0, -.01), (.12, 1.0, .75), 'brass', ch=.01) for x in (-.66, 0, .66)]; b.box((0, 0, .68), (1.56, 1.01, .07), 'brass', ch=.01); b.box((0, -.50, .40), (.26, .06, .3), 'brass'); b.box((0, 0, .70), (1.36, .80, .06), 'gold', ch=0)
        coins(b, 0, 0, .72, .56, 90, .34); coins(b, .32, .05, .74, .34, 26, .2)
        with b.at((0, .50, .74), (-68, 0, 0)):  # the lid, thrown back
            b.surf(lambda u, v: Vector(((v - .5) * 1.5, .48 - math.cos(math.pi * u) * .48, math.sin(math.pi * u) * .34)), 10, 2, 'wood'); [b.surf(lambda u, v, x=x: Vector((x + (v - .5) * .13, .48 - math.cos(math.pi * u) * .50, math.sin(math.pi * u) * .37)), 10, 1, 'brass') for x in (-.66, 0, .66)]; [b.prism([(-math.cos(math.pi * i / 10) * .48, math.sin(math.pi * i / 10) * .34) for i in range(11)], .05, 'wood', (x, .48, 0), (90, 0, 90)) for x in (-.73, .73)]
    coins(b, .3, -1.05, 0, .75, 70, .16); coins(b, -1.15, -.4, 0, .4, 22); b.sack((-1.2, .35, .02), .3, 30); b.lathe((1.25, -.2, .02), [(.16, 0), (.05, .06), (.05, .22), (.17, .30), (.2, .5), (.18, .5), (.15, .32), (.01, .3)], 'gold', 14)


@asset('supplies', 'props', 'Lost supplies')
def _(A):
    b = A.part(); b.crate((0, .25, .02), 1.0, 12); b.crate((1.05, .0, .02), .72, -20); b.crate((.05, .2, 1.03), .62, 38); b.barrel((-.95, -.05, .02), .34, .9)
    b.sack((.45, -.85, .02), .3, 25); b.sack((-.2, -.95, .02), .27, 80); b.sack((1.35, -.75, .02), .24, 140); b.planks((-1.0, 1.05, .02), 2, 1.3, 65); [b.tuft(x, y, 0, .28, 12, .14) for x, y in ((-1.5, .3), (1.8, .3), (.4, 1.3))]
