"""Zahran's own houses and town halls: sun-baked walls, flat roofs, domes, pointed arches, shade cloth. Same footprints as the ordinary ones."""
from kit import *
from buildings import pad, clutter


def block(b, x, y, w, d, h, z=0, top=.42, beams=True):
    """A room with leaning walls, a stone foot, roof beams poking out and a parapet round a flat roof."""
    with b.at((x, y, z)):
        if not z: b.box((0, 0, 0), (w + .24, d + .24, .42), 'cut', ch=.05)
        b.box((0, 0, 0), (w, d, h), 'adobe', ch=.10, taper=.965, jit=.05); W, Dd = w * .965, d * .965
        b.box((0, 0, h - .02), (W + .16, Dd + .16, .13), 'cut', ch=.03)
        for k, (L, o) in enumerate(((W, Dd), (Dd, W), (W, Dd), (Dd, W))):
            with b.wall_frame(k, o / 2, h + .1):
                b.box((0, .13, 0), (L - .54 * (k % 2), .26, top), 'adobe', ch=.03, jit=.05); n = max(2, int(L / .95))
                for i in range(n + 1): b.box((-L / 2 + .16 + i * (L - .32) / n, .13, top - .03), (.30, .27, .24), 'adobe', ch=.02, taper=.62) if k % 2 == 0 or 0 < i < n else None
            if beams:
                with b.wall_frame(k, o / 2 + .02, h - .42):
                    n = max(2, int(L / .8)); [b.rod((-L / 2 + .4 + i * (L - .8) / (n - 1), .1, 0), (-L / 2 + .4 + i * (L - .8) / (n - 1), -.26, -.02), .065, 'timber') for i in range(n)]
        b.box((0, 0, h + .10), (W - .5, Dd - .5, .05), 'cut', ch=0)


def dome(b, x, y, z, r, mat='slate', drum=.5, k=1.12):
    """A pointed dome on a drum with little arched lights."""
    b.lathe((x, y, z), [(r * 1.06, 0), (r * 1.06, .10), (r * .97, .14), (r * .97, drum), (r * 1.08, drum + .04), (r * 1.08, drum + .14)], 'adobe', 24, smooth=False)
    if drum > .45:
        for i in range(8):
            with b.at((x + math.cos(i * TAU / 8) * r * .98, y + math.sin(i * TAU / 8) * r * .98, z), math.degrees(i * TAU / 8) + 90): b.window(0, .17, r * .24, drum * .72, True, glow=i % 2 == 0)
    p = [(r * 1.0, 0), (r * 1.05, .14 * r), (r * 1.03, .34 * r), (r * .93, .56 * r), (r * .74, .78 * r), (r * .49, .97 * r), (r * .24, 1.10 * r), (r * .07, 1.22 * r), (.02, 1.30 * r)]
    b.lathe((x, y, z + drum + .12), [(a, c * k) for a, c in p], mat, 28); t = z + drum + .12 + 1.27 * r * k
    for i in range(14 if mat != 'adobe' else 0):  # ribs
        a = i * TAU / 14; b.tube([(x + math.cos(a) * q * 1.005, y + math.sin(a) * q * 1.005, z + drum + .12 + c * k) for q, c in p[:-1]], .022 + r * .010, mat, 5)
    b.rod((x, y, t - .1), (x, y, t + .30 + r * .28), .028, 'brass'); b.ball((x, y, t + .06), .075 + r * .03, 'brass', 10, 7); b.ball((x, y, t + .24 + r * .1), .05 + r * .02, 'brass', 10, 7); b.torus((x, y, t + .42 + r * .28), .09 + r * .03, .022, 'brass', (90, 0, 0), 14, 5, .78)


def awning(b, x, y, z, w, d=1.3, mat='team', posts=True):
    """Shade cloth on two poles, sagging in the middle."""
    b.surf(lambda u, v: Vector((x + (u - .5) * w, y - v * d, z - v * .42 - .16 * math.sin(math.pi * u) * v - .05 * math.sin(u * TAU * 4) * v)), 18, 6, mat)
    for i in range(int(w / .3)): u = (i + .5) / int(w / .3); b.box((x + (u - .5) * w, y - d - .01, z - .62 - .16 * math.sin(math.pi * u)), (.22, .02, .2), 'white' if i % 2 else mat, ch=0)
    if posts: [b.rod((x + q * (w / 2 - .06), y - d, 0), (x + q * (w / 2 - .06), y - d, z - .4), .05, 'wood') for q in (-1, 1)]


def jar(b, x, y, z=.04, k=1.0): b.lathe((x, y, z), [(.13 * k, 0), (.26 * k, .20 * k), (.28 * k, .36 * k), (.15 * k, .58 * k), (.12 * k, .64 * k), (.17 * k, .70 * k)], 'tile', 14)


def steps(b, x, y, w, h, n, sx=1):
    """Outside stairs climbing along a wall."""
    for i in range(n): b.box((x + sx * i * w / n, y, 0), (w / n + .02, .85, h * (i + 1) / n), 'adobe', ch=.03, jit=.05); b.box((x + sx * i * w / n, y, h * (i + 1) / n - .03), (w / n + .03, .88, .07), 'cut', ch=.02)


def arcade(b, x, y, n, w=1.35, h=2.2, d=1.3, z=0):
    """A row of pointed arches carrying a flat roof."""
    L = n * w; pts = lambda i: x - L / 2 + (i + .5) * w
    for i in range(n + 1): px = x - L / 2 + i * w; b.cyl((px, y, z), .13, h * .62, 'cut', .11, 10); b.box((px, y, z), (.38, .38, .16), 'cut'); b.box((px, y, z + h * .62), (.36, .36, .14), 'cut')
    for i in range(n):  # pieces of wall above each arch
        for j in range(8):
            u0, u1 = j / 8, (j + 1) / 8; m = abs((u0 + u1) - 1); lo = h * .68 + h * .26 * (1 - m ** 2.1); b.box((pts(i) + ((u0 + u1) / 2 - .5) * w, y, z + lo), (w / 8 + .005, .30, h + .1 - lo), 'adobe', ch=0, jit=.02)
    b.box((x, y + d / 2, z + h + .06), (L + .5, d + .5, .16), 'cut'); b.box((x, y - .12, z + h + .2), (L + .4, .22, .26), 'adobe', ch=.05)


@asset('z_house', 'buildings', 'Zahran house')
def _(A):
    b = A.part(); pad(b, 7.4, 6.2, 'dirt'); block(b, -.5, .2, 4.0, 3.5, 2.45); block(b, 1.9, .7, 1.7, 2.3, 1.75, beams=False); dome(b, -1.15, .75, 2.55, .82, 'slate', .34)
    with b.at((-.5, .2, 0)):
        with b.wall_frame(0, 1.75): b.door(.75, .95, 1.8, True); b.window(-.95, .95, .55, .85, True, glow=True)
        with b.wall_frame(3, 2.0): b.window(0, 1.0, .5, .8, True)
    with b.at((1.9, .7, 0)):
        with b.wall_frame(1, .85): b.window(0, .8, .5, .7, True, glow=True)
    awning(b, .3, -1.62, 2.42, 2.0, 1.2); jar(b, -2.0, -1.95); jar(b, -1.55, -2.15, k=.75); jar(b, .35, .1, 2.65, .8); b.box((.55, .95, 2.62), (.9, .6, .05), 'red', ch=0); b.box((.55, .95, 2.68), (.9, .16, .02), 'ochre', ch=0); clutter(b, [('sack', 2.5, -1.2), ('crate', 3.05, -.7), ('bush', -3.1, 1.4), ('bush', 2.9, 2.0)])


@asset('z_house2', 'buildings', 'Zahran townhouse')
def _(A):
    b = A.part(); pad(b, 8, 6.8, 'dirt'); block(b, 0, .25, 5.4, 4.2, 2.6); block(b, -.85, .55, 3.5, 3.2, 2.35, 2.7); dome(b, -.85, .55, 5.15, 1.22, 'slate', .55); steps(b, 1.05, -2.3, 1.9, 2.6, 8)
    with b.at((0, .25, 0)):
        with b.wall_frame(0, 2.1): b.door(-1.5, 1.1, 2.0, True); b.window(-.1, .95, .6, .95, True, glow=True)
        with b.wall_frame(1, 2.7): b.window(-.9, .95, .55, .9, True); b.window(.9, .95, .55, .9, True, glow=True)
    with b.at((-.85, .55, 2.7)):
        with b.wall_frame(0, 1.6): [b.window(x, .6, .5, 1.0, True, glow=x < 0) for x in (-1.05, 0, 1.05)]
        with b.wall_frame(1, 1.75): b.door(-.6, .8, 1.6, True); b.window(.7, .6, .5, .95, True, glow=True)
    awning(b, -1.5, -1.92, 2.62, 1.9, 1.2); awning(b, 1.85, .2, 4.75, 1.45, 1.5, 'ochre', False); [b.rod((1.85 + q * .68, -1.3, 2.7), (1.85 + q * .68, -1.3, 4.35), .04, 'wood') for q in (-1, 1)]
    jar(b, 2.2, 1.7, 2.8, .9); jar(b, 1.7, 1.85, 2.8, .7); jar(b, -3.1, -2.2); jar(b, -.1, -2.35, k=.8); clutter(b, [('bush', -3.5, 1.7), ('sack', -3.2, -1.5), ('crate', 3.4, .8), ('bush', 3.5, 2.0)])


@asset('z_hall1', 'buildings', 'Zahran hall, hamlet')
def _(A):
    b = A.part(); pad(b, 10, 9, 'dirt'); block(b, 0, .5, 6.0, 4.4, 2.7); dome(b, 0, .5, 2.8, 1.45, 'slate', .6); [block(b, q * 3.05, -1.5, 1.35, 1.35, 3.3, beams=False) for q in (-1, 1)]; [dome(b, q * 3.05, -1.5, 3.4, .42, 'slate', .3) for q in (-1, 1)]; arcade(b, 0, -2.75, 3, 1.45, 2.15, 1.1)
    with b.at((0, .5, 0)):
        with b.wall_frame(0, 2.2): b.door(0, 1.25, 2.05, True); b.window(-1.6, .9, .6, .95, True, glow=True); b.window(1.6, .9, .6, .95, True, glow=True)
        for k in (1, 3):
            with b.wall_frame(k, 3.0): b.window(-.7, .95, .55, .95, True, glow=True); b.window(.9, .95, .55, .95, True)
    [b.banner((q * 3.05, -2.22, 3.0), .55, 1.35) for q in (-1, 1)]; jar(b, -2.1, -3.6); jar(b, 2.2, -3.5, k=.85); clutter(b, [('sack', 4.2, -2.3), ('crate', 4.3, -1.3), ('bush', -4.4, 1.6), ('bush', 4.4, 2.2)])


@asset('z_hall2', 'buildings', 'Zahran hall, village')
def _(A):
    b = A.part(); pad(b, 12, 10, 'dirt'); block(b, 0, .5, 7.4, 5.2, 2.9); block(b, 0, .9, 4.6, 3.7, 1.7, 3.0); dome(b, 0, .9, 4.8, 1.65, 'slate', .75); arcade(b, 0, -3.15, 4, 1.4, 2.35, 1.2)
    minaret(b, -4.1, -1.7, 6.6, .82); [block(b, 3.9, -1.7, 1.6, 1.6, 3.8, beams=False), dome(b, 3.9, -1.7, 3.9, .55, 'slate', .34)]
    with b.at((0, .5, 0)):
        with b.wall_frame(0, 2.6): b.door(0, 1.4, 2.2, True); [b.window(x, .9, .65, 1.05, True, glow=True) for x in (-2.2, 2.2)]
        for k in (1, 3):
            with b.wall_frame(k, 3.7): [b.window(x, 1, .6, 1.05, True, glow=x > 0) for x in (-1.1, .2, 1.5)]
    with b.at((0, .9, 3.0)):
        for k, o, xs in ((0, 1.85, (-1.5, -.5, .5, 1.5)), (1, 2.3, (-1, 0, 1)), (3, 2.3, (-1, 0, 1))):
            with b.wall_frame(k, o): [b.window(x, .4, .5, .9, True, glow=i % 2 == 0) for i, x in enumerate(xs)]
    b.banner((3.9, -2.55, 3.5), .65, 1.6); awning(b, 4.9, 1.0, 2.3, 1.7, 1.5, 'ochre'); jar(b, -2.6, -4.2); jar(b, -2.1, -4.4, k=.75); clutter(b, [('sack', 4.6, -.3), ('crate', 5.1, .4), ('bush', -4.9, 1.9), ('bush', 2.6, -4.5)])


def minaret(b, x, y, h, r):
    """A slim round tower with a balcony and a small dome."""
    b.box((x, y, 0), (r * 2.3, r * 2.3, h * .34), 'adobe', ch=.08, taper=.96, jit=.05); b.lathe((x, y, h * .33), [(r * 1.02, 0), (r * .84, h * .42), (r * .82, h * .46), (r * 1.25, h * .50), (r * 1.25, h * .53)], 'adobe', 20)
    [b.lathe((x, y, h * f), [(r * k, 0), (r * k, .12)], 'cut', 20) for f, k in ((.33, 1.12), (.56, .99), (.70, .95))]; z = h * .86
    for i in range(14): a = i * TAU / 14; b.box((x + math.cos(a) * r * 1.16, y + math.sin(a) * r * 1.16, z), (.13, .13, .34), 'cut', ch=.02)
    b.torus((x, y, z + .36), r * 1.16, .05, 'cut', None, 20, 6); b.cyl((x, y, z - .05), r * .60, h * .15, 'adobe', None, 16)
    for i in range(6):
        with b.at((x + math.cos(i * TAU / 6) * r * .6, y + math.sin(i * TAU / 6) * r * .6, z), math.degrees(i * TAU / 6) + 90): b.window(0, .1, r * .34, h * .11, True, glow=True)
    dome(b, x, y, z + h * .14, r * .68, 'slate', .16)
    with b.at((x, y - r * .93, 0)): b.window(0, h * .46, .34, .8, True, glow=True)


@asset('z_hall3', 'buildings', 'Zahran hall, town')
def _(A):
    b = A.part(); pad(b, 15, 13, 'cobble', .1); b.box((0, 0, 0), (10.4, 8.6, .5), 'cut', ch=.06)
    with b.at((0, 0, .45)):
        block(b, 0, .4, 9.2, 6.8, 3.5, 0); block(b, 0, .9, 6.0, 4.9, 2.2, 3.6); dome(b, 0, .9, 5.9, 2.25, 'slate', 1.0); [dome(b, qx * 3.75, qy * 2.6 + .4, 3.6, .72, 'slate', .4) for qx in (-1, 1) for qy in (-1, 1)]; arcade(b, 0, -4.0, 5, 1.5, 2.9, 1.1)
        with b.at((0, .4, 0)):
            with b.wall_frame(0, 3.4): b.door(0, 1.7, 2.7, True, double=True); [b.window(x, .9, .7, 1.5, True, glow=True) for x in (-3.3, -1.9, 1.9, 3.3)]
            for k in (1, 3):
                with b.wall_frame(k, 4.6): [b.window(x, .9, .7, 1.5, True, glow=i % 2 == 0) for i, x in enumerate((-2.2, -.75, .75, 2.2))]
        with b.at((0, .9, 3.6)):
            for k, o, xs in ((0, 2.45, (-2.2, -1.1, 0, 1.1, 2.2)), (1, 3.0, (-1.5, 0, 1.5)), (3, 3.0, (-1.5, 0, 1.5))):
                with b.wall_frame(k, o): [b.window(x, .55, .6, 1.15, True, glow=i % 2 == 0) for i, x in enumerate(xs)]
    [minaret(b, q * 5.3, -2.9, 10.2, .95) for q in (-1, 1)]
    for i in range(3): b.box((0, -4.75 - i * .35, 0), (3.6, .4, .5 - i * .16), 'cut')
    [b.banner((q * 3.0, -4.28, 3.6), .8, 2.0) for q in (-1, 1)]; [jar(b, q * 2.3, -5.2) for q in (-1, 1)]; clutter(b, [('sack', 6.4, -1.0), ('crate', 6.4, 0), ('bush', -6.2, 1.8), ('bush', 6.2, 2.6), ('bush', -3.4, -5.6), ('bush', 3.4, -5.6)])


def gatehouse(b, x, y, w, h, z=0):
    """A tall pointed gateway standing proud of the wall, with a striped arch."""
    block(b, x, y, w, 2.0, h, z, beams=False)
    with b.at((x, y - 1.0, z)):
        b.door(0, w * .42, h * .56, True, double=True); n = 15; R = w * .33
        for i in range(n): a = math.pi * (i + .5) / n; b.box((math.cos(a) * R, -.10, h * .38 + math.sin(a) * R * 1.25), (.42, .16, math.pi * R / n * 1.12), 'slate' if i % 2 else 'cut', rot=(0, -math.degrees(a), 0), center=True, ch=.01)
        [b.banner((q * w * .43, -.16, h * .92), .6, 1.7) for q in (-1, 1)]


def court(b, w, d, h, r):
    """A curtain wall with round corner towers under small domes."""
    for k, (L, o) in enumerate(((w, d), (d, w), (w, d), (d, w))):
        with b.wall_frame(k, o / 2 - .6): b.box((0, 0, 0), (L, 1.2, h), 'adobe', ch=.06, taper_y=.92, jit=.05); b.box((0, 0, h - .5), (L, 1.3, .14), 'cut'); [b.box((-L / 2 + .8 + i * (L - 1.6) / int(L / 1.05), -.42, h - .03), (.55, .3, .6), 'adobe', ch=.02, taper=.7) for i in range(int(L / 1.05) + 1)]; [b.window(x, h * .45, .4, .95, True, glow=True) for x in (-L * .3, -L * .16, L * .16, L * .3)] if k else None
    for qx in (-1, 1):
        for qy in (-1, 1):
            x, y = qx * (w / 2 - .5), qy * (d / 2 - .5); b.lathe((x, y, 0), [(r * 1.16, 0), (r * 1.06, .5), (r * .94, h * 1.25), (r * 1.14, h * 1.33), (r * 1.14, h * 1.42)], 'adobe', 22); b.lathe((x, y, h * .7), [(r * 1.03, 0), (r * 1.03, .13)], 'cut', 22); dome(b, x, y, h * 1.42, r * .92, 'slate', .45)


@asset('z_hall4', 'buildings', 'Zahran castle')
def _(A):
    b = A.part(); pad(b, 21, 19, 'cobble', .1); court(b, 17.4, 15.4, 4.4, 1.45); gatehouse(b, 0, -7.3, 4.6, 6.6)
    with b.at((0, 1.2, 0)):
        block(b, 0, 0, 10.6, 8.4, 5.6); block(b, 0, .3, 7.2, 5.8, 2.6, 5.7); dome(b, 0, .3, 8.4, 2.7, 'slate', 1.15); [dome(b, qx * 4.4, qy * 3.3, 5.7, .8, 'slate', .42) for qx in (-1, 1) for qy in (-1, 1)]
        with b.wall_frame(0, 4.2): [b.window(x, 2.6, .8, 1.9, True, glow=True) for x in (-3.9, -2.3, 2.3, 3.9)]
        for k in (1, 3):
            with b.wall_frame(k, 5.3): [b.window(x, 2.5, .8, 1.9, True, glow=i % 2 == 0) for i, x in enumerate((-2.7, -.9, .9, 2.7))]
        with b.at((0, .3, 5.7)):
            for k, o, xs in ((0, 2.9, (-2.6, -1.3, 0, 1.3, 2.6)), (1, 3.6, (-1.8, 0, 1.8)), (3, 3.6, (-1.8, 0, 1.8))):
                with b.wall_frame(k, o): [b.window(x, .6, .65, 1.35, True, glow=i % 2 == 0) for i, x in enumerate(xs)]
    [minaret(b, q * 6.2, 4.9, 13.2, 1.0) for q in (-1, 1)]; [jar(b, q * 3.1, -9.0) for q in (-1, 1)]; clutter(b, [('bush', -5.4, -9.0), ('bush', 5.4, -9.0), ('crate', 9.6, -2), ('sack', 9.7, -1), ('bush', 9.6, 4)])


@asset('z_hall5', 'buildings', 'Zahran palace')
def _(A):
    b = A.part(); pad(b, 25, 23, 'cobble', .1); b.box((0, 0, 0), (21.6, 19.6, .7), 'cut', ch=.07)
    with b.at((0, 0, .65)):
        court(b, 20.2, 18.0, 4.8, 1.6); gatehouse(b, 0, -8.6, 5.4, 7.8)
        with b.at((0, 1.5, 0)):
            block(b, 0, 0, 13.4, 10.4, 6.2); block(b, 0, .4, 9.4, 7.6, 3.0, 6.3); dome(b, 0, .4, 9.4, 3.5, 'slate', 1.4); [dome(b, qx * 5.5, qy * 4.1, 6.3, 1.05, 'slate', .5) for qx in (-1, 1) for qy in (-1, 1)]; [dome(b, qx * 3.9, -2.75, 9.4, .62, 'slate', .3) for qx in (-1, 1)]; arcade(b, 0, -6.1, 5, 1.7, 3.3, 1.4)
            with b.wall_frame(0, 5.2): [b.window(x, 3.7, .85, 1.7, True, glow=True) for x in (-5.0, -3.0, -1.0, 1.0, 3.0, 5.0)]
            for k in (1, 3):
                with b.wall_frame(k, 6.7): [b.window(x, 2.8, .9, 2.1, True, glow=i % 2 == 0) for i, x in enumerate((-3.6, -1.8, 0, 1.8, 3.6))]
            with b.at((0, .4, 6.3)):
                for k, o, xs in ((0, 3.8, (-3.4, -1.7, 0, 1.7, 3.4)), (1, 4.7, (-2.4, -.8, .8, 2.4)), (3, 4.7, (-2.4, -.8, .8, 2.4))):
                    with b.wall_frame(k, o): [b.window(x, .7, .75, 1.6, True, glow=i % 2 == 0) for i, x in enumerate(xs)]
        [minaret(b, qx * 7.6, 6.2, 16.5, 1.15) for qx in (-1, 1)]; [minaret(b, qx * 7.4, -5.6, 11.5, .9) for qx in (-1, 1)]
    for i in range(3): b.box((0, -9.95 - i * .4, 0), (5.2, .45, .7 - i * .22), 'cut')
    [jar(b, q * 3.3, -10.6) for q in (-1, 1)]; clutter(b, [('bush', -6, -10.9), ('bush', 6, -10.9), ('bush', 11.6, 3), ('crate', 11.6, -3)])


def bale(b, x, y, z=.04, k=1.0, mat='linen'):
    """A roped bundle of cloth."""
    with b.at((x, y, z), b.r.uniform(-12, 12), k): b.box((0, 0, 0), (.95, .62, .52), mat, ch=.14); [b.box((q * .24, 0, -.01), (.05, .65, .55), 'rope', ch=.1) for q in (-1, 1)]


def rug(b, x, y, z, w, d, mat='brown', rot=0):
    with b.at((x, y, z), rot): b.box((0, 0, 0), (w, d, .03), mat, ch=0); b.box((0, 0, .01), (w * .72, d * .66, .03), 'ochre', ch=0); b.box((0, 0, .02), (w * .5, d * .4, .03), mat, ch=0)


@asset('z_market', 'buildings', 'Zahran caravan court')
def _(A):
    """An inn for caravans: low arcades round an open yard, a gateway, goods in the shade and camels at rest. Same ground as the market."""
    from desert import camel
    b = A.part(); pad(b, 12, 11, 'cobble', .08)
    block(b, 0, 3.55, 10.4, 2.5, 2.35, beams=False); [block(b, q * 4.25, .15, 1.9, 4.5, 2.35, beams=False) for q in (-1, 1)]; block(b, 0, 3.55, 3.2, 2.5, 1.5, 2.45, beams=False); dome(b, 0, 3.55, 3.95, 1.12, 'slate', .45)
    [dome(b, q * 4.25, 3.6, 2.45, .72, 'slate', .3) for q in (-1, 1)]; arcade(b, 0, 1.55, 4, 1.42, 1.95, .75)
    for q in (-1, 1):  # low front walls, and round posts under small domes beside an open gateway
        b.box((q * 3.4, -3.2, 0), (3.5, .7, 1.35), 'adobe', ch=.08, taper_y=.9, jit=.05); b.box((q * 3.4, -3.2, 1.33), (3.6, .8, .12), 'cut', ch=.03); block(b, q * 1.55, -3.2, 1.05, 1.15, 2.75, beams=False, top=.2); dome(b, q * 1.55, -3.2, 2.85, .48, 'slate', .2); b.banner((q * 1.55, -3.83, 2.6), .5, 1.25)
        with b.at((q * 4.25, .15, 0)):
            with b.wall_frame(1 if q > 0 else 3, .95): b.window(-1.1, .9, .5, .85, True, glow=True); b.window(1.1, .9, .5, .85, True)
        with b.at((q * 4.25, .15, 0)):
            with b.wall_frame(3 if q > 0 else 1, .92): awning(b, 0, 0, 1.95, 3.4, 1.15, 'ochre' if q > 0 else 'linen')
    with b.at((0, 3.55, 2.45)):
        with b.wall_frame(0, 1.25): [b.window(x, .35, .45, .85, True, glow=x == 0) for x in (-.95, 0, .95)]
    # the well in the middle, goods in the shade, and the money table that makes the trade gold
    b.lathe((-.3, -.35, .05), [(.75, 0), (.75, .55), (.58, .55), (.58, .15), (.05, .15)], 'cut', 14, smooth=False); b.lathe((-.3, -.35, .36), [(.57, 0), (.02, .01)], 'water', 14); [b.rod((-.3 + q * .68, -.35, .5), (-.3 + q * .68, -.35, 1.7), .05, 'wood') for q in (-1, 1)]; b.rod((-1.08, -.35, 1.68), (.48, -.35, 1.68), .06, 'wood'); b.rod((-.3, -.35, 1.65), (-.3, -.35, .95), .015, 'rope'); b.cyl((-.3, -.35, .75), .13, .22, 'plank', .15, 10)
    b.box((2.85, .55, .05), (.75, 1.5, .62), 'wood', ch=.03); rug(b, 2.85, .55, .67, .8, 1.3, 'red'); [b.cyl((2.7 + (i % 3) * .14, .2 + (i // 3) * .17, .71), .055, .05 + .05 * (i % 2), 'gold', None, 10) for i in range(9)]; b.rod((2.85, 1.05, .7), (2.85, 1.05, 1.2), .02, 'brass'); b.rod((2.85, .85, 1.18), (2.85, 1.25, 1.18), .015, 'brass'); [b.lathe((2.85, y, .92), [(.02, 0), (.10, .03)], 'brass', 10) for y in (.85, 1.25)]
    bale(b, -2.95, 1.05); bale(b, -2.9, .35, k=.9, mat='brown'); bale(b, -2.95, .7, .56, .85, 'ochre'); jar(b, -2.7, -.6); jar(b, -3.05, -1.0, k=.8); bale(b, 2.95, -1.2, k=.9); jar(b, 2.6, -1.75, k=.85); rug(b, 1.2, -5.0, .03, 1.5, .95, 'brown', 8); rug(b, -4.6, 2.2, 2.62, 1.2, .8, 'brown'); [b.sack((x, y, .05), .27, 20) for x, y in ((3.6, -4.4), (4.1, -4.2))]; bale(b, 4.9, -4.3, k=.8, mat='brown')
    bale(b, 1.15, -1.75, k=.85, mat='ochre'); bale(b, 1.25, -1.15, k=.8, mat='brown'); bale(b, 1.2, -1.45, .5, .75, 'red'); jar(b, .45, -2.1, k=.8); jar(b, 1.9, -2.0, k=.95); bale(b, -4.9, -4.55, k=.8, mat='ochre')
    with b.at((-3.3, -4.75, .02), 78, .86): camel(b)
    b._bone = None; clutter(b, [('bush', 5.7, 2.6), ('bush', -5.7, 3.4)])
