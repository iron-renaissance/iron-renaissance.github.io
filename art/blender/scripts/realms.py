"""Houses and town halls of Solmere, Astravale, Norhald, Jinhai and Valmora. Same footprints as the ordinary ones; every kingdom has its own shapes."""
from kit import *
from buildings import pad, clutter


# ------------------------------------------------------------ shared pieces
def wins(b, k, off, xs, z, w=.6, h=.95, arch=True, **q):
    """A row of windows on side k of a room standing at the centre."""
    with b.wall_frame(k, off): [b.window(x, z, w, h, arch, glow=i % 2 == 0, **q) for i, x in enumerate(xs)]


def cross(b, x, y, w, d, h, z, mat, wall, beams=False, over=.25):
    """A roof with its gable to the front."""
    with b.at((x, y, 0), 90): b.gable(d, w, h, z, mat, over, wall, beams=beams)


def ring(b, w, d, h, mat, corner, crest, th=1.2, band='cut', gap=0):
    """A curtain wall: `crest` finishes the top of a stretch, `corner` draws a tower at each corner. `gap` leaves the front open for a gate."""
    for k, (L, o) in enumerate(((w, d), (d, w), (w, d), (d, w))):
        with b.wall_frame(k, o / 2 - th / 2):
            for q, l in (((-1, (L - gap) / 2), (1, (L - gap) / 2)) if gap and not k else ((0, L),)):
                x = q * (gap + l) / 2; b.box((x, 0, 0), (l, th + .2, .8), 'stone2', ch=.05); b.box((x, 0, .6), (l, th, h - .6), mat, ch=.03, taper_y=.95, jit=.05)
                if band: b.box((x, 0, h - .5), (l, th + .12, .14), band)
                with b.at((x, 0, h)): crest(l)
    for qx in (-1, 1):
        for qy in (-1, 1):
            with b.at((qx * (w / 2 - .5), qy * (d / 2 - .5), 0)): corner(qx, qy)


def teeth(b, L, mat='cut', th=1.2):
    """Battlements along the front and back edge."""
    n = max(2, round(L / 1.05))
    for y in (-1, 1): [b.box((-L / 2 + .35 + (L - .7) * i / (n - 1), y * (th / 2 - .15), -.02), (.52, .32, .62), mat, ch=.03) for i in range(n)]


def stairs(b, y, w, h, n=3):
    for i in range(n): b.box((0, y - .4 * (i + .5), 0), (w, .42, h * (n - i) / (n + .5)), 'cut', ch=.02)


# ------------------------------------------------------------ Solmere: oak frames, cream plaster, red tiles, the sun
def sun(b, p, r):
    """A gilded sun on a gable or wall, facing the front."""
    with b.at(p, (90, 0, 0)): b.cyl((0, 0, 0), r * .55, .08, 'brass', None, 20)
    for i in range(12): a = i * TAU / 12; b.beam((p[0] + math.cos(a) * r * .6, p[1] - .04, p[2] + math.sin(a) * r * .6), (p[0] + math.cos(a) * r * (1.1 if i % 2 else .9), p[1] - .04, p[2] + math.sin(a) * r * (1.1 if i % 2 else .9)), r * .14, 'brass', h=.04)


def oak(b, w, d, h1, h2, rise, jut=.3):
    """Stone below, a jutting oak-framed floor above, a red roof."""
    b.box((0, 0, 0), (w + .2, d + .2, .4), 'cut2'); b.box((0, 0, 0), (w, d, h1), 'stone', ch=.03); b.frame_walls(w + jut * 2, d + jut * 2, h2, h1, .12, base_mat='timber')
    for k, L in ((0, w), (2, w)):
        with b.wall_frame(k, d / 2, h1 - .4): [b.beam((-L / 2 + .3 + (L - .6) * i / 4, 0, 0), (-L / 2 + .3 + (L - .6) * i / 4, -jut, .4), .12, 'timber') for i in range(5)]
    b.gable(w + jut * 2, d + jut * 2, rise, h1 + h2, 'tile', .4)


def redtower(b, x, y, r, h, rh=None, wood=False):
    with b.at((x, y, 0)):
        b.tower(r, h, top=not wood, roof=None if wood else 'tile', flag=not wood, rh=rh)
        if wood:  # an oak-framed top room under the hat
            b.lathe((0, 0, h - .1), [(r * 1.05, 0), (r * 1.25, .35), (r * 1.25, 1.9)], 'plaster', 12, smooth=False)
            for i in range(12): a = i * TAU / 12; b.beam((math.cos(a) * r * 1.26, math.sin(a) * r * 1.26, h + .2), (math.cos(a) * r * 1.26, math.sin(a) * r * 1.26, h + 1.85), .13, 'timber')
            [b.torus((0, 0, h + q), r * 1.26, .07, 'timber', None, 12, 5) for q in (.3, 1.05, 1.8)]; b.cone(r * 1.42, rh or r * 2.3, h + 1.8, 'tile', 12)


@asset('s_house', 'buildings', 'Solmere house')
def _(A):
    b = A.part(); pad(b, 7.4, 6.2, 'dirt'); b.frame_walls(4.8, 3.7, 2.4, base=.6); b.gable(4.8, 3.7, 2.3, 2.4, 'tile', .4); cross(b, .95, -1.05, 1.9, 2.1, 1.35, 2.75, 'tile', 'plaster', True); b.box((.95, -1.1, 2.3), (1.9, 1.9, .5), 'plaster', ch=0)
    with b.wall_frame(0, 1.86): b.door(-1.15); b.window(.95, .95, .7, .8, shutters=True, box=True, glow=True)
    with b.wall_frame(0, 2.1): b.window(.95, 2.75, .45, .55, glow=True)
    wins(b, 1, 2.42, (-.7, .8), .95, .55, .75, False, shutters=True); b.chimney(-1.5, .75, 2.6, 2.6); clutter(b, [('barrel', 2.95, -1.5), ('bush', -3.0, -1.6), ('logs', 2.7, 2.0), ('bush', 3.2, 1.0)])


@asset('s_house2', 'buildings', 'Solmere townhouse')
def _(A):
    b = A.part(); pad(b, 8, 6.8, 'dirt'); oak(b, 5.4, 4.1, 2.5, 2.2, 2.4); b.box((-1.35, -2.25, 2.5), (2.2, 1.0, 2.6), 'plaster', ch=0); [b.beam((-1.35 + q, -2.76, 2.5), (-1.35 + q, -2.76, 5.1), .13, 'timber') for q in (-1.05, 0, 1.05)]; [b.beam((-2.4, -2.77, z), (-.3, -2.77, z), .13, 'timber') for z in (2.55, 3.4, 5.05)]; cross(b, -1.35, -1.2, 2.2, 3.1, 1.6, 5.1, 'tile', 'plaster', True)
    with b.wall_frame(0, 2.05): b.door(1.0, 1.0, 2.0, True); b.window(-1.35, .85, .8, 1.0, True, glow=True); b.window(2.1, .95, .5, .8, True)
    with b.wall_frame(0, 2.78, 2.5): b.window(-1.88, .95, .55, .85, glow=True, box=True); b.window(-.82, .95, .55, .85, box=True)
    with b.wall_frame(0, 2.36, 2.5): b.window(1.4, .85, .7, .85, shutters=True, box=True, glow=True)
    wins(b, 1, 2.72, (-.9, .9), .9, .55, .9); wins(b, 1, 3.02, (-.9, .9), 3.35, .6, .8, False, shutters=True); b.chimney(1.6, .8, 5.0, 2.9); clutter(b, [('barrel', 3.4, -1.7), ('crate', 3.5, -.8), ('bush', -3.5, -1.8), ('bush', 3.5, 1.9)])


@asset('s_hall1', 'buildings', 'Solmere hall, hamlet')
def _(A):
    b = A.part(); pad(b, 10, 9, 'dirt'); b.frame_walls(6.6, 4.6, 2.9, base=.9); b.gable(6.6, 4.6, 2.9, 2.9, 'tile', .45); b.box((0, -2.5, 0), (2.6, 1.6, 3.0), 'stone', ch=.04); cross(b, 0, -1.7, 2.7, 3.2, 1.9, 3.0, 'tile', 'plaster', True); sun(b, (0, -3.42, 3.75), .42)
    with b.wall_frame(0, 3.3): b.door(0, 1.25, 2.1, True)
    wins(b, 0, 2.32, (-2.3, 2.3), 1.2, .8, .95, False, shutters=True); wins(b, 1, 3.32, (-1.1, 1.1), 1.2, .7, .9, False, shutters=True); wins(b, 3, 3.32, (-1.1, 1.1), 1.2, .7, .9, False)
    with b.at((1.9, .2, 5.3)): b.box((0, 0, 0), (1.05, 1.05, 1.0), 'plank'); [b.box((x * .42, y * .42, .9), (.13, .13, .75), 'timber') for x in (-1, 1) for y in (-1, 1)]; b.lathe((0, 0, 1.0), [(.27, 0), (.2, .16), (.14, .34), (.03, .4)], 'brass', 12); b.hip(1.1, 1.1, 1.1, 1.6, 'tile', .2)
    [b.banner((q * 1.0, -3.36, 2.8), .45, 1.2) for q in (-1, 1)]; b.chimney(-2.4, .9, 3.8, 2.7); clutter(b, [('barrel', 4.1, -1.8), ('logs', 4.3, 1.0), ('bush', -4.3, -1.7), ('sack', 3.9, -2.5), ('bush', -4.4, 1.8)])


@asset('s_hall2', 'buildings', 'Solmere hall, village')
def _(A):
    b = A.part(); pad(b, 12, 10, 'dirt'); oak(b, 7.4, 4.8, 2.7, 2.3, 2.9); b.box((1.2, -2.4, 0), (3.2, 2.0, 5.1), 'plaster', ch=0); b.box((1.2, -2.42, 0), (3.3, 2.1, 2.6), 'stone', ch=.03)
    [b.beam((1.2 + q, -3.43, 2.6), (1.2 + q, -3.43, 5.1), .14, 'timber') for q in (-1.5, -.5, .5, 1.5)]; [b.beam((-.35, -3.44, z), (2.75, -3.44, z), .15, 'timber') for z in (2.65, 3.9, 5.05)]; cross(b, 1.2, -1.3, 3.2, 4.2, 2.3, 5.1, 'tile', 'plaster', True); sun(b, (1.2, -3.5, 6.0), .5); redtower(b, -3.9, -1.5, 1.1, 5.6, 2.9, True)
    with b.wall_frame(0, 3.47): b.door(1.2, 1.4, 2.2, True); [b.window(x, 2.95, .6, .85, glow=True) for x in (.7, 1.7)]
    with b.wall_frame(0, 2.4): b.window(-1.6, .95, .8, 1.1, True, glow=True)
    with b.wall_frame(0, 2.72, 2.7): b.window(-1.6, .9, .7, .9, shutters=True, box=True, glow=True)
    wins(b, 1, 3.72, (-1.2, 1.2), .9, .65, 1.05); wins(b, 1, 4.02, (-1.3, 0, 1.3), 3.55, .6, .85, False, shutters=True); b.chimney(2.6, 1.2, 5.5, 3.1); [b.banner((q, -3.55, 2.55), .5, 1.3) for q in (0, 2.4)]; clutter(b, [('barrel', 4.7, -1.8), ('crate', 4.9, -.8), ('bush', -5.2, 1.0), ('bush', 4.9, 2.4), ('sack', 4.1, -2.9)])


@asset('s_hall3', 'buildings', 'Solmere hall, town')
def _(A):
    b = A.part(); pad(b, 15, 13, 'cobble', .1); b.box((0, 0, 0), (11, 7.6, .5), 'cut2', ch=.05)
    with b.at((0, .3, .45)):
        oak(b, 9.6, 5.6, 3.2, 2.5, 3.2)
        for q in (-1, 1):  # two wings with gables to the front
            b.box((q * 3.7, -2.0, 0), (3.0, 4.2, 3.2), 'stone', ch=.03)
            with b.at((q * 3.7, -2.0, 0)): b.frame_walls(3.3, 4.5, 2.5, 3.2, .12, base_mat='timber'); wins(b, 0, 2.12, (0,), .95, 1.0, 1.6); wins(b, 0, 2.27, (-.65, .65), 4.05, .65, .95, False, box=True)
            cross(b, q * 3.7, -1.4, 3.3, 5.8, 2.6, 5.7, 'tile', 'plaster', True); b.banner((q * 2.05, -2.92, 3.3), .55, 1.6)
        b.box((0, -1.9, 0), (2.5, 2.5, 9.2), 'stone', ch=.04, taper=.96); [b.box((0, -1.9, z), (2.65, 2.65, .18), 'cut') for z in (3.3, 6.2, 9.0)]; sun(b, (0, -3.2, 7.6), .75)
        with b.at((0, -1.9, 9.15)): b.frame_walls(2.7, 2.7, 1.6, 0, .1, base_mat='timber'); b.hip(2.8, 2.8, 3.4, 1.6, 'tile', .3); b.rod((0, 0, 5.0), (0, 0, 6.1), .04, 'brass'); b.flag((0, 0, 6.05), 1.1, .6); wins(b, 0, 1.37, (0,), .4, .8, .9, True); wins(b, 1, 1.37, (0,), .4, .8, .9, True)
        with b.wall_frame(0, 3.17): b.door(0, 1.55, 2.6, True, double=True); b.window(0, 4.3, .7, 1.3, True, glow=True)
        wins(b, 1, 4.82, (-1.5, .1, 1.7), .95, .7, 1.4); wins(b, 1, 5.12, (-1.6, 0, 1.6), 4.1, .65, .9, False, shutters=True)
    stairs(b, -3.3, 3.0, .5); b.chimney(-1.6, 1.5, 6.5, 3.4, .75); b.chimney(2.0, 1.5, 6.5, 3.4, .75); clutter(b, [('barrel', 6.2, -2.8), ('crate', 6.4, -1.9), ('bush', -6.4, -1.5), ('bush', 6.4, 1.8), ('bush', -2.0, -5.2), ('bush', 2.0, -5.2)])


def solgate(b, y, w, h):
    b.box((0, y, 0), (w, 2.3, h), 'stone', ch=.05); b.box((0, y, h - .1), (w + .2, 2.5, .2), 'cut'); [redtower(b, q * (w / 2 + .3), y - .3, 1.05, h + 1.0) for q in (-1, 1)]
    with b.at((0, y, h)): b.frame_walls(w - .4, 2.4, 1.5, 0, .1, base_mat='timber'); b.gable(w - .4, 2.4, 1.5, 1.5, 'tile', .25)
    with b.wall_frame(0, -y + 1.17): b.door(0, w * .5, h * .7, True, double=True)
    sun(b, (0, y - 1.22, h * .86), .5)


@asset('s_hall4', 'buildings', 'Solmere castle')
def _(A):
    b = A.part(); pad(b, 21, 19, 'cobble', .1); ring(b, 17.6, 15.6, 4.3, 'stone', lambda x, y: redtower(b, 0, 0, 1.5, 6.4), lambda L: teeth(b, L), gap=3); solgate(b, -7.2, 3.8, 4.9)
    with b.at((0, 1.4, 0)):
        with b.at((0, 0, 0), None, 1.0): oak(b, 9.2, 6.6, 4.6, 2.6, 3.7)
        b.box((-2.7, -2.6, 0), (3.4, 3.2, 7.0), 'stone', ch=.04); cross(b, -2.7, -1.9, 3.5, 4.8, 2.9, 7.0, 'tile', 'plaster', True); wins(b, 0, 4.22, (-2.7,), 3.6, 1.1, 2.3); sun(b, (-2.7, -4.33, 7.9), .55); redtower(b, 3.6, -2.7, 1.45, 9.6, 4.0, True); redtower(b, -4.6, 3.0, 1.2, 9.2)
        wins(b, 0, 3.32, (.2, 1.6), 2.4, .75, 1.6); wins(b, 0, 3.64, (.2, 1.6), 5.4, .7, 1.0, False, shutters=True); wins(b, 1, 4.62, (-1.6, .1, 1.8), 2.4, .75, 1.6); wins(b, 1, 4.94, (-1.6, .1, 1.8), 5.4, .7, 1.0, False, shutters=True); b.chimney(1.2, 1.7, 8.2, 3.3, .8)
    [b.banner((q * 3.6, -7.86, 3.7), .8, 2.0) for q in (-1, 1)]; clutter(b, [('bush', -5.4, -9.0), ('bush', 5.4, -9.0), ('crate', 9.6, -2), ('barrel', 9.7, -1), ('bush', 9.6, 4)])


@asset('s_hall5', 'buildings', 'Solmere palace')
def _(A):
    b = A.part(); pad(b, 25, 23, 'cobble', .1); b.box((0, 0, 0), (21.8, 19.8, .7), 'cut2', ch=.07)
    with b.at((0, 0, .65)):
        ring(b, 20.4, 18.2, 4.8, 'stone', lambda x, y: redtower(b, 0, 0, 1.7, 7.4), lambda L: teeth(b, L), gap=3.6); solgate(b, -8.5, 4.6, 5.6)
        with b.at((0, 1.6, 0)):
            oak(b, 12.6, 8.0, 5.4, 3.0, 4.6)
            for q in (-1, 1): b.box((q * 4.2, -3.4, 0), (3.6, 3.6, 8.4), 'stone', ch=.04); cross(b, q * 4.2, -2.4, 3.7, 5.8, 3.2, 8.4, 'tile', 'plaster', True); redtower(b, q * 6.4, 3.8, 1.5, 11.4); wins(b, 0, 5.22, (q * 4.2,), 4.2, 1.2, 2.7); wins(b, 0, 5.22, (q * 4.2 - .8, q * 4.2 + .8), 1.2, .7, 1.4); b.banner((q * 2.0, -4.12, 7.6), .8, 2.2)
            b.box((0, -2.6, 0), (3.4, 3.4, 13.4), 'stone', ch=.05, taper=.95); [b.box((0, -2.6, z), (3.55, 3.55, .2), 'cut') for z in (5.4, 9.4, 13.2)]; sun(b, (0, -4.34, 11.4), 1.05)
            with b.at((0, -2.6, 13.35)): b.frame_walls(3.7, 3.7, 1.9, 0, .1, base_mat='timber'); b.hip(3.8, 3.8, 4.8, 1.9, 'tile', .35); b.rod((0, 0, 6.6), (0, 0, 8.0), .05, 'brass'); b.flag((0, 0, 7.95), 1.5, .8); [wins(b, k, 1.87, (-.7, .7), .5, .8, 1.1) for k in (0, 1)]; [b.at and redhat(b, x * 1.95, y * 1.95) for x in (-1, 1) for y in (-1, 1)]
            with b.wall_frame(0, 4.33): b.door(0, 1.9, 3.2, True, double=True); b.window(0, 6.0, 1.0, 2.3, True, glow=True)
            wins(b, 1, 6.32, (-2.4, -.8, .8, 2.4), 2.6, .85, 1.9); wins(b, 1, 6.64, (-2.6, -.9, .8, 2.5), 6.3, .75, 1.1, False, shutters=True); b.chimney(-2.4, 2.2, 9.8, 3.8, .9); b.chimney(2.6, 2.2, 9.8, 3.8, .9)
    [b.banner((q * 4.2, -9.0, 4.6), .9, 2.2) for q in (-1, 1)]; stairs(b, -9.9, 5.0, .7); clutter(b, [('bush', -6, -10.9), ('bush', 6, -10.9), ('bush', 11.6, 3), ('barrel', 11.6, -3)])


def redhat(b, x, y):
    """A small corner turret hung on a tower."""
    with b.at((x, y, 0)): b.lathe((0, 0, -1.3), [(.05, 0), (.45, .8), (.45, 2.6)], 'stone', 12, smooth=False); b.cone(.52, 1.7, 1.25, 'tile', 10, .1, False)


# ------------------------------------------------------------ Astravale: pale stone, very steep blue slate, spires with stars
def star(b, p, r):
    pts = [(math.cos(math.pi / 2 + i * TAU / 16) * r * (1 if i % 4 == 0 else .62 if i % 2 == 0 else .30), math.sin(math.pi / 2 + i * TAU / 16) * r * (1 if i % 4 == 0 else .62 if i % 2 == 0 else .30)) for i in range(16)]; b.prism(pts, r * .2, 'brass', p)


def ashlar(b, w, d, h, z=0, butt=True):
    """A room of dressed pale stone with a plinth, bands and sloping buttresses at the corners."""
    if not z: b.box((0, 0, 0), (w + .3, d + .3, .55), 'cut2', ch=.05)
    b.box((0, 0, z), (w, d, h), 'pale', ch=.03, jit=.05); b.box((0, 0, z + h - .16), (w + .18, d + .18, .18), 'cut', ch=.03)
    if h > 3: b.box((0, 0, z + h * .5), (w + .1, d + .1, .12), 'cut', ch=.02)
    if butt:
        for qx in (-1, 1):
            for qy in (-1, 1): b.box((qx * w / 2, qy * d / 2, z), (.62, .62, h * .62), 'pale', ch=.03); b.box((qx * w / 2, qy * d / 2, z + h * .62), (.66, .66, .10), 'cut'); b.box((qx * w / 2, qy * d / 2, z + h * .62 + .1), (.52, .52, h * .22), 'pale', ch=.02, taper=.45)


def slateroof(b, w, d, h, z):
    b.gable(w, d, h, z, 'slate', .18, 'pale', beams=False)
    for q in (-1, 1): b.rod((q * (w / 2 + .1), 0, z + h), (q * (w / 2 + .1), 0, z + h + .55), .03, 'brass'); star(b, (q * (w / 2 + .1), 0, z + h + .72), .24)


def spire(b, x, y, r, h, rh, st=.34):
    """An eight-sided tower with lancet lights and a needle roof."""
    with b.at((x, y, 0)):
        b.lathe((0, 0, 0), [(r * 1.2, 0), (r * 1.17, .5), (r, .8), (r * .97, h)], 'pale', 8, smooth=False); [b.lathe((0, 0, h * f), [(r * 1.0, 0), (r * 1.08, .05), (r * 1.08, .16), (r, .2)], 'cut', 8, smooth=False) for f in (.36, .68)]; b.lathe((0, 0, h - .3), [(r, 0), (r * 1.18, .3), (r * 1.18, .5)], 'cut', 8, smooth=False)
        for i in range(8):
            with b.at((0, 0, 0), i * 45 + 22.5): b.window(0, h * .74, r * .34, h * .16, True, glow=i % 2 == 0) if 0 else None
            with b.at((math.sin(D(i * 45 + 22.5)) * r * .915, -math.cos(D(i * 45 + 22.5)) * r * .915, 0), i * 45 + 22.5): b.window(0, h * .73, r * .36, h * .17, True, glow=i % 2 == 0); b.window(0, h * .42, r * .26, h * .12, True) if i % 2 == 0 else None
        b.cone(r * 1.12, rh, h + .2, 'slate', 8, .06, False); b.rod((0, 0, h + rh), (0, 0, h + rh + .8), .03, 'brass'); star(b, (0, 0, h + rh + 1.0), st)


def dormer(b, x, y, z, w=.8):
    b.box((x, y, z), (w, 1.3, .9), 'pale', ch=.02); cross(b, x, y, w, 1.3, w * 1.1, z + .9, 'slate', 'pale', over=.1)
    with b.wall_frame(0, -y + .66): b.window(x, z + .15, w * .5, .8, True, glow=True)


@asset('a_house', 'buildings', 'Astravale house')
def _(A):
    b = A.part(); pad(b, 7.4, 6.2, 'dirt'); ashlar(b, 4.5, 3.5, 2.5, butt=False); slateroof(b, 4.5, 3.5, 3.3, 2.5); dormer(b, .95, -1.15, 2.75)
    with b.wall_frame(0, 1.75): b.door(-1.05, .9, 1.9, True); b.window(.85, .8, .7, 1.1, True, glow=True)
    wins(b, 1, 2.25, (-.75, .75), .85, .5, 1.0); wins(b, 1, 2.25, (0,), 3.0, .4, .8); b.chimney(-1.5, .7, 3.6, 2.9, .55); clutter(b, [('barrel', 2.85, -1.3), ('bush', -2.9, -1.4), ('bush', 3.0, 1.5), ('bush', .85, -2.4)])


@asset('a_house2', 'buildings', 'Astravale townhouse')
def _(A):
    b = A.part(); pad(b, 8, 6.8, 'dirt'); ashlar(b, 5.2, 4.0, 4.6); slateroof(b, 5.2, 4.0, 3.9, 4.6); spire(b, 2.6, -1.8, .82, 5.6, 3.3, .26); dormer(b, -1.1, -1.25, 5.0)
    with b.wall_frame(0, 2.0): b.door(.3, 1.0, 2.1, True); b.window(-1.35, .85, .75, 1.2, True, glow=True); [b.window(x, 2.85, .6, 1.2, True, glow=x < 0) for x in (-1.6, -.5, .6)]
    wins(b, 1, 2.6, (.3, 1.3), .9, .5, 1.05); wins(b, 1, 2.6, (.3, 1.3), 2.85, .5, 1.15); wins(b, 1, 2.6, (0,), 5.2, .5, 1.0); b.chimney(-1.8, .9, 6.0, 3.0, .6); clutter(b, [('bush', -3.3, -1.7), ('crate', 3.6, .3), ('bush', 3.3, 2.0), ('barrel', -3.4, .3)])


@asset('a_hall1', 'buildings', 'Astravale hall, hamlet')
def _(A):
    b = A.part(); pad(b, 10, 9, 'dirt')
    with b.at((0, .5, 0)): ashlar(b, 6.4, 4.2, 3.0); slateroof(b, 6.4, 4.2, 3.9, 3.0); wins(b, 0, 2.1, (-2.2, 2.2), .85, .7, 1.4); wins(b, 1, 3.2, (-1.0, 1.0), .85, .6, 1.4); wins(b, 1, 3.2, (0,), 3.6, .5, 1.1); [dormer(b, x, -1.35, 3.3, .75) for x in (-2.3, 2.3)]
    b.box((0, -1.9, 0), (2.3, 1.8, 4.2), 'pale', ch=.03); cross(b, 0, -1.5, 2.3, 2.6, 2.6, 4.2, 'slate', 'pale', over=.15); star(b, (0, -2.86, 5.05), .42); spire(b, -3.4, -1.6, .72, 4.8, 3.0, .24)
    with b.wall_frame(0, 2.8): b.door(0, 1.2, 2.15, True); b.window(0, 2.75, .5, 1.1, True, glow=True)
    [b.banner((q * .88, -2.88, 3.3), .42, 1.3) for q in (-1, 1)]; clutter(b, [('barrel', 4.1, -1.6), ('crate', 4.2, -.7), ('bush', -4.5, .8), ('bush', 1.9, -3.2), ('bush', 4.2, 2.2)])


@asset('a_hall2', 'buildings', 'Astravale hall, village')
def _(A):
    b = A.part(); pad(b, 12, 10, 'dirt')
    with b.at((0, .6, 0)): ashlar(b, 7.4, 4.8, 4.3); slateroof(b, 7.4, 4.8, 4.6, 4.3); wins(b, 0, 2.4, (-2.9, -1.7, 1.7, 2.9), .9, .65, 1.35); wins(b, 0, 2.4, (-2.9, -1.7, 1.7, 2.9), 2.55, .6, 1.2); wins(b, 1, 3.7, (-1.2, 0, 1.2), .9, .6, 1.3); wins(b, 1, 3.7, (-1.2, 0, 1.2), 2.55, .55, 1.2); wins(b, 1, 3.7, (0,), 5.0, .6, 1.4); [dormer(b, x, -1.55, 4.7, .85) for x in (-2.5, 2.5)]
    b.box((0, -2.2, 0), (2.6, 2.2, 6.0), 'pale', ch=.03); [b.box((0, -2.2, z), (2.75, 2.35, .14), 'cut') for z in (2.9, 5.9)]; cross(b, 0, -1.7, 2.6, 3.2, 3.2, 6.0, 'slate', 'pale', over=.15); star(b, (0, -3.36, 7.0), .5); [spire(b, q * 4.0, -1.7, .85, 6.4, 3.9, .28) for q in (-1, 1)]
    with b.wall_frame(0, 3.3): b.door(0, 1.35, 2.4, True); b.window(0, 3.4, .9, 2.0, True, glow=True)
    [b.banner((q * 1.0, -3.38, 5.5), .45, 1.7) for q in (-1, 1)]; clutter(b, [('barrel', 5.2, .4), ('crate', 5.3, 1.3), ('bush', -5.2, .6), ('bush', 2.2, -3.8), ('bush', -2.2, -3.8), ('bush', 4.8, 2.7)])


@asset('a_hall3', 'buildings', 'Astravale hall, town')
def _(A):
    b = A.part(); pad(b, 15, 13, 'cobble', .1); b.box((0, 0, 0), (11.4, 8.8, .5), 'cut', ch=.06)
    with b.at((0, .3, .45)):
        ashlar(b, 9.4, 5.6, 5.4); slateroof(b, 9.4, 5.6, 5.4, 5.4); [dormer(b, x, -1.85, 5.9, .95) for x in (-3.1, 3.1)]; wins(b, 1, 4.7, (-1.6, 0, 1.6), 1.0, .7, 1.7); wins(b, 1, 4.7, (-1.6, 0, 1.6), 3.3, .65, 1.4); wins(b, 1, 4.7, (0,), 6.4, .8, 1.9)
        wins(b, 0, 2.8, (-3.7, -2.4, 2.4, 3.7), 1.0, .75, 1.7); wins(b, 0, 2.8, (-3.7, -2.4, 2.4, 3.7), 3.3, .7, 1.4)
        b.box((0, -2.4, 0), (3.2, 3.0, 9.2), 'pale', ch=.04); [b.box((0, -2.4, z), (3.4, 3.2, .16), 'cut') for z in (3.6, 6.8, 9.05)]; [b.box((qx * 1.6, -2.4 + qy * 1.5, 0), (.6, .6, 6.6), 'pale', ch=.03, taper=.8) for qx in (-1, 1) for qy in (-1, 1)]
        with b.at((0, -2.4, 9.2)): b.cone(2.15, 6.2, 0, 'slate', 8, .02, False); b.rod((0, 0, 6.1), (0, 0, 7.2), .04, 'brass'); star(b, (0, 0, 7.55), .5); [spirelet(b, x * 1.45, y * 1.35) for x in (-1, 1) for y in (-1, 1)]
        with b.wall_frame(0, 3.92): b.door(0, 1.6, 2.8, True, double=True); b.window(0, 4.0, 1.2, 2.4, True, glow=True); [b.window(x, 7.2, .6, 1.4, True, glow=True) for x in (-.6, .6)]
        with b.at((0, -2.4, 0)): wins(b, 1, 1.62, (-.55, .55), 7.2, .55, 1.4); wins(b, 1, 1.62, (0,), 4.2, .7, 1.7)
        [spire(b, q * 5.0, -2.5, .95, 7.6, 4.6, .3) for q in (-1, 1)]; [b.banner((q * 1.15, -4.12, 6.4), .5, 2.1) for q in (-1, 1)]
    stairs(b, -4.2, 3.2, .5); clutter(b, [('bush', -6.4, 1.8), ('bush', 6.4, 1.6), ('barrel', 6.6, -1.6), ('bush', -2.6, -5.1), ('bush', 2.6, -5.1)])


def spirelet(b, x, y, k=1.0):
    with b.at((x, y, 0), None, k): b.box((0, 0, -.4), (.42, .42, 1.3), 'pale', ch=.02); b.cone(.32, 1.5, .85, 'slate', 6, .05, False)


def stargate(b, y, w, h):
    b.box((0, y, 0), (w, 2.4, h), 'pale', ch=.04); b.box((0, y, h * .62), (w + .16, 2.55, .15), 'cut'); cross(b, 0, y, w, 2.4, w * .95, h, 'slate', 'pale', over=.15); [spire(b, q * (w / 2 + .5), y - .3, .95, h + 1.4, 4.2, .3) for q in (-1, 1)]; star(b, (0, y - 1.3, h + 1.0), .55)
    with b.wall_frame(0, -y + 1.2): b.door(0, w * .5, h * .58, True, double=True); [b.window(x, h * .68, .55, h * .22, True, glow=True) for x in (-.7, .7)]


@asset('a_hall4', 'buildings', 'Astravale castle')
def _(A):
    b = A.part(); pad(b, 21, 19, 'cobble', .1); ring(b, 17.6, 15.6, 4.6, 'pale', lambda x, y: spire(b, 0, 0, 1.45, 7.4, 5.2, .34), lambda L: teeth(b, L), gap=3.2); stargate(b, -7.2, 3.8, 5.6)
    with b.at((0, 1.4, 0)):
        ashlar(b, 9.4, 6.4, 7.4); slateroof(b, 9.4, 6.4, 6.2, 7.4); [dormer(b, x, -2.15, 8.0, 1.0) for x in (-2.9, 2.9)]
        for z, h in ((2.6, 1.7), (5.0, 1.6)): wins(b, 0, 3.2, (-3.6, -2.2, 2.2, 3.6), z, .75, h); wins(b, 1, 4.7, (-1.9, 0, 1.9), z, .75, h)
        wins(b, 1, 4.7, (0,), 8.6, .8, 2.0); b.box((0, -2.8, 0), (3.2, 2.6, 9.4), 'pale', ch=.04); b.box((0, -2.8, 7.0), (3.4, 2.8, .16), 'cut'); cross(b, 0, -2.2, 3.2, 3.8, 4.4, 9.4, 'slate', 'pale', over=.15); star(b, (0, -4.18, 10.6), .62); wins(b, 0, 4.1, (0,), 4.2, 1.3, 3.0); [spire(b, q * 4.7, -3.0, 1.15, 11.2, 6.4, .36) for q in (-1, 1)]; spire(b, -4.4, 3.2, 1.0, 10.2, 5.4, .32)
    [b.banner((q * 3.9, -7.9, 4.0), .8, 2.0) for q in (-1, 1)]; clutter(b, [('bush', -5.4, -9.0), ('bush', 5.4, -9.0), ('crate', 9.6, -2), ('bush', 9.6, 4)])


@asset('a_hall5', 'buildings', 'Astravale palace')
def _(A):
    b = A.part(); pad(b, 25, 23, 'cobble', .1); b.box((0, 0, 0), (21.8, 19.8, .7), 'cut', ch=.07)
    with b.at((0, 0, .65)):
        ring(b, 20.4, 18.2, 5.0, 'pale', lambda x, y: spire(b, 0, 0, 1.6, 8.6, 6.2, .38), lambda L: teeth(b, L), gap=4); stargate(b, -8.5, 4.6, 6.4)
        with b.at((0, 1.8, 0)):
            ashlar(b, 13.0, 7.4, 8.6); slateroof(b, 13.0, 7.4, 7.0, 8.6); [dormer(b, x, -2.5, 9.3, 1.1) for x in (-4.6, -2.6, 2.6, 4.6)]
            for z, h in ((2.6, 2.0), (5.8, 2.0)): wins(b, 0, 3.7, (-5.4, -3.9, -2.4, 2.4, 3.9, 5.4), z, .85, h); wins(b, 1, 6.5, (-2.3, 0, 2.3), z, .85, h)
            wins(b, 1, 6.5, (0,), 10.0, .9, 2.4); b.box((0, -3.0, 0), (4.4, 4.0, 14.2), 'pale', ch=.05); [b.box((0, -3.0, z), (4.65, 4.25, .2), 'cut') for z in (5.0, 9.6, 14.0)]; [b.box((qx * 2.2, -3.0 + qy * 2.0, 0), (.8, .8, 10.4), 'pale', ch=.04, taper=.75) for qx in (-1, 1) for qy in (-1, 1)]
            with b.at((0, -3.0, 14.2)): b.cone(2.95, 9.0, 0, 'slate', 8, .02, False); b.rod((0, 0, 8.9), (0, 0, 10.4), .05, 'brass'); star(b, (0, 0, 10.85), .7); [spirelet(b, x * 2.0, y * 1.8, 1.5) for x in (-1, 1) for y in (-1, 1)]
            with b.wall_frame(0, 5.02): b.door(0, 2.0, 3.4, True, double=True); b.window(0, 5.6, 1.9, 3.6, True, glow=True); [b.window(x, 10.3, .75, 2.6, True, glow=True) for x in (-1.0, 0, 1.0)]
            with b.at((0, -3.0, 0)): wins(b, 1, 2.22, (-.8, .8), 10.3, .75, 2.6)
            [spire(b, q * 6.6, -3.6, 1.3, 12.8, 7.4, .4) for q in (-1, 1)]; [spire(b, q * 6.4, 3.6, 1.15, 11.6, 6.4, .36) for q in (-1, 1)]; [b.banner((q * 1.55, -5.1, 9.2), .75, 3.0) for q in (-1, 1)]
    [b.banner((q * 4.5, -9.05, 4.5), .9, 2.2) for q in (-1, 1)]; stairs(b, -9.9, 5.0, .7); clutter(b, [('bush', -6, -10.9), ('bush', 6, -10.9), ('bush', 11.6, 3), ('crate', 11.6, -3)])


# ------------------------------------------------------------ Norhald: dark logs, turf roofs, carved gables
def logroom(b, w, d, h, z=0):
    """Walls of round logs crossing at the corners, on a dry-stone foot."""
    if not z: b.box((0, 0, 0), (w + .35, d + .35, .45), 'stone2', ch=.08, jit=.2); z0 = .4; h -= .4
    else: z0 = z
    b.box((0, 0, z0), (w - .1, d - .1, h), 'log', ch=0); n = max(3, round(h / .3)); r = h / n / 2
    for i in range(n):
        for q in (-1, 1): e = b.r.uniform(.25, .42); b.rod((-w / 2 - e, q * d / 2, z0 + r + i * 2 * r), (w / 2 + e, q * d / 2, z0 + r + i * 2 * r), r * 1.06, 'log', seg=8); b.rod((q * w / 2, -d / 2 - e, z0 + r * 1.1 + i * 2 * r), (q * w / 2, d / 2 + e, z0 + r * 1.1 + i * 2 * r), r * 1.03, 'log', seg=8)


def turfroof(b, w, d, h, z, over=.55, carved=1.0):
    """Two thick slabs of growing turf on birch bark, a log along each edge, and crossed carved boards at the gables."""
    x, y = w / 2 + over, d / 2 + over; k = h / (d / 2); ze = z - over * k; sd = b.r.uniform(0, 60); nu, nv = max(8, int(x * 2 / .35)), max(5, int(math.hypot(y, h) / .35))
    for t in (-1, 1):
        f = lambda u, v, t=t: Vector((lerp(-x, x, u) * -t, t * y * (1 - v), lerp(ze, z + h, v))); g = lambda u, v, f=f, t=t: f(u, v) + Vector((0, 0, .26 + .08 * noise.noise(Vector((f(u, v).x * 1.3 + sd, f(u, v).y * 1.3, t * 5)))))
        b.surf(g, nu, nv, 'turf', jit=.30, smooth=False, mats=lambda i, j, g=g: 'turf2' if noise.noise(Vector((i * .30 + sd, j * .34, t * 7))) + .55 * noise.noise(Vector((i * .9, j * .9 + sd, 2))) > .20 else 'turf'); b.surf(lambda u, v: f(1 - u, v), nu, 1, 'plank')
        b.surf(lambda u, v: f(u, 0) + Vector((0, 0, .27 * v)), nu, 1, 'turf', jit=.2); [b.surf(lambda u, v, e=e: f(e, u) + Vector((0, 0, .27 * (v if e else 1 - v))), nv, 1, 'turf', jit=.2) for e in (0, 1)]
        b.rod((-x - .1, t * (y + .02), ze + .05), (x + .1, t * (y + .02), ze + .05), .10, 'bark', seg=7)
        for _ in range(int(x * y * 9)): p = g(b.r.random(), b.r.uniform(.03, .97)); b.tuft(p.x, p.y, p.z - .03, b.r.uniform(.10, .24), 7, .14)
    b.tube([(-x, 0, z + h + .24), (0, 0, z + h + .28), (x, 0, z + h + .24)], .14, 'turf', 7)
    for sg in (-1, 1):
        b.prism([(-d / 2, 0), (d / 2, 0), (0, h)], .14, 'plank', (sg * (w / 2 - .07), 0, z), (0, 0, 90)); q = sg * (x + .03); [b.beam((q, t * (y + .12), ze - .05), (q, -t * .10, z + h + .30), .10, 'timber', h=.30) for t in (-1, 1)]
        if carved:  # beasts looking out from the ridge
            for t in (-1, 1): b.tube([(q, -t * .08, z + h + .25), (q, -t * .38 * carved, z + h + .25 + .55 * carved), (q, -t * .40 * carved, z + h + .25 + .95 * carved), (q, -t * .78 * carved, z + h + .25 + 1.02 * carved)], [.12 * carved, .10 * carved, .12 * carved, .04 * carved], 'timber', 6); b.ball((q + sg * .09, -t * .5 * carved, z + h + .27 + 1.0 * carved), .03 * carved, 'brass', 6, 4)


def shield(b, x, y, z, r=.38, mat='team'):
    """A round painted shield on a wall, facing the front."""
    with b.at((x, y, z), (90, 0, 0)): b.cyl((0, 0, 0), r, .06, mat, None, 18); b.torus((0, 0, .05), r, .035, 'iron', None, 18, 5); b.ball((0, 0, .06), r * .26, 'iron', 10, 6)


def porch(b, y, w, d, h, rise, carved=.8):
    """A turf porch on carved posts, its gable to the front."""
    with b.at((0, y, 0), 90): turfroof(b, d, w, rise, h, .3, carved)
    for q in (-1, 1): b.cyl((q * w / 2, y - d / 2 + .1, 0), .17, h, 'timber', .14, 10); [b.torus((q * w / 2, y - d / 2 + .1, h * f), .17, .05, 'plank', None, 12, 5) for f in (.25, .5, .78)]


def hearth(b, x, y, z): b.box((x, y, z), (.8, .8, .7), 'stone2', ch=.08); b.box((x, y, z + .95), (1.0, 1.0, .08), 'plank'); [b.rod((x + i * .35, y + j * .35, z + .65), (x + i * .35, y + j * .35, z + .97), .04, 'timber') for i in (-1, 1) for j in (-1, 1)]


@asset('n_house', 'buildings', 'Norhald house')
def _(A):
    b = A.part(); pad(b, 7.4, 6.2, 'dirt'); logroom(b, 4.7, 3.5, 2.2); turfroof(b, 4.7, 3.5, 2.0, 2.2, .5, .75); hearth(b, .9, .15, 3.95)
    with b.wall_frame(0, 1.95): b.door(-.9, .95, 1.75); b.window(1.1, .95, .6, .6, glow=True, shutters=True)
    wins(b, 1, 2.55, (0,), .95, .6, .6, False); shield(b, .1, -1.97, 1.5, .28); b.logs((2.0, -2.4, .05), 4, 1.7, .14); clutter(b, [('barrel', -2.9, -1.5), ('bush', -3.1, 1.0), ('bush', 3.2, 1.4)])


@asset('n_house2', 'buildings', 'Norhald longhouse')
def _(A):
    b = A.part(); pad(b, 8, 6.8, 'dirt'); logroom(b, 5.8, 3.9, 2.6); turfroof(b, 5.8, 3.9, 2.7, 2.6, .55, 1.0); porch(b, -2.3, 1.9, 1.7, 2.2, 1.3, .6); hearth(b, 1.5, .1, 5.1)
    with b.wall_frame(0, 2.15): b.door(0, 1.05, 1.95); [b.window(x, 1.05, .65, .7, glow=True, shutters=True) for x in (-2.0, 2.0)]
    wins(b, 1, 3.12, (-.8, .8), 1.05, .55, .65, False); wins(b, 1, 2.98, (0,), 3.2, .5, .6, False); b.logs((3.6, .4, .05), 6, 1.9, .15, 90); clutter(b, [('barrel', 3.2, -1.9), ('sack', -3.3, -1.9), ('bush', -3.7, 1.2), ('bush', 3.2, 2.5)])


@asset('n_hall1', 'buildings', 'Norhald hall, hamlet')
def _(A):
    b = A.part(); pad(b, 10, 9, 'dirt')
    with b.at((0, .5, 0)): logroom(b, 7.4, 4.4, 2.9); turfroof(b, 7.4, 4.4, 3.1, 2.9, .6, 1.25); hearth(b, -1.8, 0, 5.7); wins(b, 1, 3.92, (-1.0, 1.0), 1.15, .6, .75, False); wins(b, 1, 3.78, (0,), 3.6, .6, .7, False)
    porch(b, -2.6, 2.4, 2.2, 2.5, 1.7, .85)
    with b.wall_frame(0, 1.95): b.door(0, 1.3, 2.15); [b.window(x, 1.15, .7, .8, glow=True, shutters=True) for x in (-2.6, 2.6)]
    [shield(b, x, -1.98, 1.75, .32, m) for x, m in ((-1.65, 'team'), (1.65, 'team'))]; b.logs((4.5, .6, .05), 6, 2.2, .16, 90); clutter(b, [('barrel', 4.0, -2.0), ('barrel', 3.3, -2.3), ('sack', -3.8, -2.1), ('bush', -4.6, 1.2)])


@asset('n_hall2', 'buildings', 'Norhald hall, village')
def _(A):
    b = A.part(); pad(b, 12, 10, 'dirt')
    with b.at((0, .6, 0)): logroom(b, 8.8, 5.0, 3.1); turfroof(b, 8.8, 5.0, 3.0, 3.1, .6, 1.3); wins(b, 1, 4.62, (-1.2, 1.2), 1.2, .65, .85, False); wins(b, 1, 4.48, (0,), 3.8, .7, .8, False)
    with b.at((0, .6, 0)): logroom(b, 3.2, 2.8, 2.7, 4.4); turfroof(b, 3.2, 2.8, 2.2, 7.1, .45, 1.1); wins(b, 0, 1.55, (-.7, .7), 6.0, .5, .65, False); wins(b, 1, 1.78, (0,), 6.0, .5, .65, False)
    porch(b, -2.8, 2.7, 2.6, 2.8, 2.0, 1.0)
    with b.wall_frame(0, 2.15): b.door(0, 1.5, 2.4); [b.window(x, 1.2, .7, .85, glow=True, shutters=True) for x in (-3.5, -2.3, 2.3, 3.5)]
    [shield(b, x, -2.18, 2.3, .33) for x in (-2.9, 2.9)]; [b.banner((q * 1.72, -4.15, 2.6), .45, 1.4) for q in (-1, 1)]; b.logs((5.3, 1.0, .05), 6, 2.2, .16, 90); clutter(b, [('barrel', 4.8, -2.1), ('barrel', 4.1, -2.5), ('sack', -4.4, -2.4), ('bush', -5.6, 1.4)])


def stave(b, w, d, z, tiers, rise=2.4):
    """Roof upon roof, each smaller, like a stave church: wood shingles above, turf at the foot."""
    for i in range(tiers):
        h = 1.7 if i else 0; logroom(b, w, d, 1.7, z) if i else None; r = rise * (1 if i == tiers - 1 else .62); W, Dd = w, d
        if i == tiers - 1: b.gable(w, d, r * 1.25, z + h, 'thatch' if 0 else 'tile', .4, 'plank', beams=False) if 0 else turfroof(b, w, d, r * 1.25, z + h, .45, 1.2)
        else:
            x0, y0, x1, y1, a, c = w / 2 + .55, d / 2 + .55, w * .36, d * .36, z + h - .3, z + h + r
            for p, q in (((-x0, -y0), (x0, -y0)), ((x0, -y0), (x0, y0)), ((x0, y0), (-x0, y0)), ((-x0, y0), (-x0, -y0))): s_ = lambda t: (t[0] / x0 * x1, t[1] / y0 * y1); b.tiles((*p, a), (*q, a), (*s_(q), c), (*s_(p), c), 'plank', .3, .36)
        z += h + r * .82; w *= .70; d *= .70
    return z


@asset('n_hall3', 'buildings', 'Norhald hall, town')
def _(A):
    b = A.part(); pad(b, 15, 13, 'cobble', .1); b.box((0, 0, 0), (11.6, 9.0, .55), 'stone2', ch=.12, jit=.2)
    with b.at((0, .5, .5)):
        logroom(b, 10.2, 6.0, 3.5); turfroof(b, 10.2, 6.0, 3.4, 3.5, .65, 1.4)
        with b.at((0, 0, 0)): logroom(b, 4.6, 4.2, 3.2, 4.6); stave(b, 4.6, 4.2, 7.8, 3, 2.1); wins(b, 0, 2.25, (-1.2, 0, 1.2), 6.5, .55, .8, False); wins(b, 1, 2.45, (-.9, .9), 6.5, .55, .8, False)
        wins(b, 0, 3.17, (-4.0, -2.7, 2.7, 4.0), 1.3, .75, 1.0, False, shutters=True); wins(b, 1, 5.27, (-1.6, 0, 1.6), 1.3, .7, 1.0, False); wins(b, 1, 5.18, (0,), 4.3, .8, .9, False); [shield(b, x, -3.2, 2.75, .36) for x in (-3.35, 3.35)]
        with b.wall_frame(0, 3.17): b.door(0, 1.8, 2.7, double=True)
    porch(b, -3.7, 3.2, 3.2, 3.4, 2.4, 1.2); stairs(b, -4.9, 3.0, .5); [b.banner((q * 2.05, -5.2, 3.2), .55, 1.7) for q in (-1, 1)]; b.logs((6.6, 1.0, .05), 6, 2.4, .17, 90); clutter(b, [('barrel', 5.9, -3.2), ('barrel', 6.4, -2.5), ('bush', -6.6, 1.6), ('bush', -5.4, -4.2)])


def logtower(b, w, h, rise=2.6, carved=.8):
    b.box((0, 0, 0), (w + .5, w + .5, 1.6), 'stone2', ch=.1, taper=.94, jit=.2); logroom(b, w, w, h - 1.5, 1.5); b.box((0, 0, h), (w + 1.0, w + 1.0, .16), 'plank'); logroom(b, w + .5, w + .5, 1.5, h + .15); turfroof(b, w + .5, w + .5, rise, h + 1.65, .4, carved); wins(b, 0, w / 2 + .45, (0,), h + .55, .55, .7, False); wins(b, 1, w / 2 + .45, (0,), h + .55, .55, .7, False)


def stakes(b, L):
    n = int(L / .42)
    for i in range(n): x = -L / 2 + (i + .5) * L / n; h = b.r.uniform(.95, 1.25); b.cyl((x, -.35, -.1), .20, h, 'log', .19, 7); b.cyl((x, -.35, h - .1), .19, .38, 'plank', .02, 7)


def bearhead(b, x, y, z, k=1.0):
    """A carved bear over a gate."""
    with b.at((x, y, z), None, k): b.ball((0, 0, 0), .5, 'plank', 12, 8); b.ball((0, -.42, -.12), .26, 'plank', 10, 7); b.ball((0, -.65, -.07), .09, 'black', 8, 6); [b.ball((q * .36, .02, .42), .17, 'plank', 8, 6) for q in (-1, 1)]; [b.ball((q * .18, -.42, .14), .05, 'black', 6, 5) for q in (-1, 1)]


@asset('n_hall4', 'buildings', 'Norhald castle')
def _(A):
    b = A.part(); pad(b, 21, 19, 'cobble', .1); ring(b, 17.6, 15.6, 3.2, 'stone2', lambda x, y: logtower(b, 2.6, 5.4), lambda L: stakes(b, L), 1.3, None, 3.4)
    for q in (-1, 1):
        with b.at((q * 2.6, -7.2, 0)): logtower(b, 2.0, 5.0, 2.1, .6)
    b.box((0, -7.2, 3.9), (3.6, 1.8, .9), 'log', ch=.03); bearhead(b, 0, -8.3, 4.6, 1.2)
    with b.wall_frame(0, 7.9): b.door(0, 2.7, 3.6, double=True)
    with b.at((0, 1.5, 0)):
        b.box((0, 0, 0), (11.6, 7.4, 1.4), 'stone2', ch=.12, jit=.2)
        with b.at((0, 0, 1.3)): logroom(b, 10.4, 6.2, 4.2); turfroof(b, 10.4, 6.2, 3.4, 4.2, .65, 1.6); logroom(b, 5.0, 4.4, 3.4, 5.4); stave(b, 5.0, 4.4, 8.8, 3, 2.4); wins(b, 0, 3.27, (-4.1, -2.7, -1.3, 1.3, 2.7, 4.1), 2.0, .75, 1.1, False, shutters=True); wins(b, 1, 5.37, (-1.7, 0, 1.7), 2.0, .75, 1.1, False); wins(b, 0, 2.35, (-1.3, 0, 1.3), 7.4, .6, .9, False); wins(b, 1, 2.65, (-1.0, 1.0), 7.4, .6, .9, False); [shield(b, x, -3.3, 3.75, .4) for x in (-3.4, -2.0, 2.0, 3.4)]
    [b.banner((q * 4.7, -7.95, 3.0), .8, 1.9) for q in (-1, 1)]; b.logs((9.7, 0, .05), 6, 2.4, .17, 90); clutter(b, [('bush', -5.4, -9.0), ('barrel', 5.4, -9.0), ('barrel', 6.0, -9.1), ('bush', 9.6, 4)])


@asset('n_hall5', 'buildings', 'Norhald palace')
def _(A):
    b = A.part(); pad(b, 25, 23, 'cobble', .1); b.box((0, 0, 0), (21.8, 19.8, .8), 'stone2', ch=.12, jit=.2)
    with b.at((0, 0, .7)):
        ring(b, 20.4, 18.2, 3.6, 'stone2', lambda x, y: logtower(b, 3.0, 6.6, 2.9), lambda L: stakes(b, L), 1.4, None, 4)
        for q in (-1, 1):
            with b.at((q * 3.1, -8.5, 0)): logtower(b, 2.3, 6.2, 2.5, .8)
        b.box((0, -8.5, 4.6), (4.2, 2.0, 1.1), 'log', ch=.03); bearhead(b, 0, -9.8, 5.5, 1.6)
        with b.wall_frame(0, 9.3): b.door(0, 3.2, 4.2, double=True)
        with b.at((0, 1.8, 0)):
            b.box((0, 0, 0), (15.0, 9.2, 1.5), 'stone2', ch=.12, jit=.2)
            with b.at((0, 0, 1.4)):
                logroom(b, 13.6, 7.4, 4.8); turfroof(b, 13.6, 7.4, 4.0, 4.8, .7, 1.9); logroom(b, 6.6, 5.8, 4.4, 6.2); stave(b, 6.6, 5.8, 10.6, 4, 2.7)
                for q in (-1, 1):  # side halls with their gables to the front
                    with b.at((q * 5.0, -2.9, 0), 90): logroom(b, 4.6, 3.4, 4.8); turfroof(b, 4.6, 3.4, 2.7, 4.8, .5, 1.3)
                    with b.wall_frame(0, 5.45): b.window(q * 5.0 - .7, 2.0, .7, 1.2, glow=True); b.window(q * 5.0 + .7, 2.0, .7, 1.2, glow=True)
                    shield(b, q * 5.0, -5.4, 4.2, .5)
                wins(b, 0, 3.87, (-2.6, -1.3, 1.3, 2.6), 2.2, .8, 1.3, False, shutters=True); wins(b, 1, 6.97, (-2.2, 0, 2.2), 2.2, .8, 1.3, False); wins(b, 0, 3.05, (-1.9, -.65, .65, 1.9), 8.7, .7, 1.1, False); wins(b, 1, 3.45, (-1.4, 0, 1.4), 8.7, .7, 1.1, False)
    [b.banner((q * 5.6, -9.25, 4.0), .9, 2.1) for q in (-1, 1)]; stairs(b, -9.9, 5.0, .7); b.logs((11.7, -1, .05), 6, 2.6, .18, 90); clutter(b, [('bush', -6, -10.9), ('barrel', 6, -10.9), ('barrel', 6.7, -10.8), ('bush', 11.6, 4)])


# ------------------------------------------------------------ Jinhai: stone terraces, red pillars, sweeping tiled roofs
def sweep(b, w, d, h, z, over=.9, ridge=None, lift=.5, horn=True):
    """A hipped roof whose slopes sag and whose corners curl up, with round tile ribs."""
    X, Y = w / 2 + over, d / 2 + over; R = max(0, (w - d) / 2) if ridge is None else ridge
    def side(k):
        a, c, e = (X, Y, R) if k % 2 == 0 else (Y, X, 0.0); rot = Matrix.Rotation(D(k * 90), 3, 'Z')
        def f(u, v, up=0): s = 2 * u - 1; q = 1 - (1 - v) ** 1.0; half = lerp(a, e, q); return rot @ Vector((s * half, -c * (1 - q), z + h * v ** 1.45 + lift * abs(s) ** 4 * (1 - v) ** 2.2 + up))
        return f, a
    for k in range(4):
        f, a = side(k); n = max(8, int(a * 2 / .36)); b.surf(f, n * 2, 9, 'slate', smooth=False, jit=.16); b.surf(lambda u, v, f=f: f(1 - u, v * .5) + Vector((0, 0, -.10)), 10, 4, 'lacquer')
        for i in range(n + 1): u = i / n; b.tube([f(u, v / 6, .03) for v in range(7)], .062, 'slate', 5, smooth=False, jit=.2)
        b.tube([f(i / 12, 0, -.03) for i in range(13)], .085, 'plank', 5); [b.ball(f((i + .5) / n, 0, .02), .055, 'brass', 5, 4) for i in range(n)] if n < 40 else None
        b.tube([f(0, v / 8, .09) for v in range(9)], .11, 'slate', 6); b.ball(f(0, 0, .16), .13, 'brass', 7, 5)
    if R: b.box((0, 0, z + h - .04), (R * 2 + .3, .26, .32), 'slate', ch=.04)
    if R and horn: [b.tube([(q * (R + .05), 0, z + h + .15), (q * (R + .28), 0, z + h + .45), (q * (R + .12), 0, z + h + .82), (q * (R - .15), 0, z + h + .86)], [.17, .15, .10, .03], 'brass', 6) for q in (-1, 1)]
    elif not R: b.lathe((0, 0, z + h - .1), [(.26, 0), (.16, .18), (.24, .36), (.10, .55), (.13, .7), (.02, 1.0)], 'brass', 10)


def lattice(b, x, z, w, h, glow=True):
    """A paper window behind a wooden grid."""
    b.box((x, -.02, z), (w, .06, h), 'glow' if glow else 'glass', ch=0); [b.box((x + q * w / 2, -.05, z - .05), (.09, .12, h + .1), 'lacquer') for q in (-1, 1)]; [b.box((x, -.05, z + q), (w + .1, .12, .09), 'lacquer') for q in (-.06, h)]
    n = max(2, round(w / .2)); [b.box((x - w / 2 + w * i / n, -.07, z), (.025, .03, h), 'timber', ch=0) for i in range(1, n)]; m = max(2, round(h / .24)); [b.box((x, -.07, z + h * i / m), (w, .03, .025), 'timber', ch=0) for i in range(1, m)]


def pavilion(b, w, d, h, z=0, bays=3, deep=2, walls=True, wide=1.5, door=True, front=0):
    """Red pillars on stone feet with plaster and lattice between, and a painted beam on top."""
    if walls: b.box((0, 0, z), (w - .5, d - .5, h), 'plaster', ch=0, jit=.04)
    for k, (L, o, n) in enumerate(((w, d, bays), (d, w, deep), (w, d, bays), (d, w, deep))):
        with b.wall_frame(k, o / 2 - .12, z):
            for i in range(n + 1):
                x = -L / 2 + .12 + (L - .24) * i / n; b.cyl((x, 0, 0), .15, h, 'lacquer', .135, 10); b.cyl((x, 0, 0), .23, .16, 'cut', .19, 10); b.box((x, 0, h - .30), (.5, .34, .13), 'plank', ch=.02); b.box((x, 0, h - .16), (.75, .40, .13), 'lacquer', ch=.02)
            b.box((0, 0, h - .50), (L, .18, .20), 'plank', ch=.02); b.box((0, -.02, h - .02), (L + .2, .34, .16), 'lacquer', ch=.02)
        if walls:
            with b.wall_frame(k, o / 2 - .25, z):
                for i in range(n):
                    x = -L / 2 + .12 + (L - .24) * (i + .5) / n; bw = (L - .24) / n - .55
                    if door and k == front and i == n // 2 and n % 2: b.door(x, min(1.7, bw + .2), h * .72, double=bw > 1.1, frame='lacquer')
                    else: lattice(b, x, h * .30, bw, h * .42, (i + k) % 2 == 0); b.box((x, -.02, .1), (bw + .1, .08, h * .20), 'lacquer', ch=0)


def terrace(b, w, d, h, stair=0):
    b.box((0, 0, 0), (w, d, h), 'cut2', ch=.05); b.box((0, 0, h - .1), (w + .2, d + .2, .14), 'cut', ch=.03)
    if h > .5:
        for k, (L, o) in enumerate(((w, d), (d, w), (w, d), (d, w))):
            with b.wall_frame(k, o / 2 - .12, h):
                n = max(2, round(L / 1.2))
                for i in range(n + 1):
                    x = -L / 2 + .12 + (L - .24) * i / n
                    if k or abs(x) > stair / 2: b.box((x, 0, 0), (.17, .17, .62), 'cut', ch=.02); b.ball((x, 0, .68), .10, 'cut', 7, 5)
                for x, l in (((0, L),) if k else ((-(L + stair) / 4, (L - stair) / 2), ((L + stair) / 4, (L - stair) / 2))): b.box((x, 0, .38), (l, .09, .10), 'cut', ch=0)


def lamp(b, x, y, z): b.rod((x, y, z), (x, y, z + .35), .015, 'black'); b.lathe((x, y, z - .38), [(.08, 0), (.19, .10), (.21, .19), (.19, .28), (.08, .38)], 'red', 12); b.cyl((x, y, z - .44), .08, .06, 'brass', None, 8)


@asset('j_house', 'buildings', 'Jinhai house')
def _(A):
    b = A.part(); pad(b, 7.4, 6.2, 'dirt'); terrace(b, 5.3, 4.2, .35)
    with b.at((0, 0, .32)): pavilion(b, 4.5, 3.4, 2.4, 0, 3, 2); sweep(b, 4.5, 3.4, 1.75, 2.4, .75, None, .42); [lamp(b, q * .85, -2.0, 1.95) for q in (-1, 1)]
    b.box((0, -2.3, 0), (1.5, .45, .18), 'cut'); clutter(b, [('barrel', 2.95, -1.7), ('bush', -3.1, -1.8), ('sack', 2.9, -.9), ('bush', 3.1, 1.8)])


@asset('j_house2', 'buildings', 'Jinhai townhouse')
def _(A):
    b = A.part(); pad(b, 8, 6.8, 'dirt'); terrace(b, 6.2, 5.0, .4)
    with b.at((0, .1, .36)): pavilion(b, 5.2, 4.0, 2.4, 0, 3, 2); sweep(b, 5.2, 4.0, .95, 2.4, .8, 1.7, .4, False); pavilion(b, 3.7, 2.7, 1.9, 2.95, 3, 2, door=False); sweep(b, 3.7, 2.7, 1.7, 4.85, .75, None, .45); [lamp(b, q * 1.0, -2.45, 1.95) for q in (-1, 1)]
    b.box((0, -2.75, 0), (1.6, .5, .2), 'cut'); clutter(b, [('barrel', 3.5, -1.7), ('crate', 3.6, -.8), ('bush', -3.6, -1.9), ('bush', 3.6, 2.0), ('bush', -3.6, 1.6)])


@asset('j_hall1', 'buildings', 'Jinhai hall, hamlet')
def _(A):
    b = A.part(); pad(b, 10, 9, 'dirt'); terrace(b, 8.0, 6.4, .6, 2.4)
    with b.at((0, .3, .55)): pavilion(b, 6.4, 4.5, 2.8, 0, 5, 3); sweep(b, 6.4, 4.5, 2.5, 2.8, 1.0, None, .55); [lamp(b, x, -2.75, 2.25) for x in (-1.9, 1.9)]
    stairs(b, -3.2, 2.2, .55); [b.banner((q * 2.62, -2.2, 3.0), .42, 1.45) for q in (-1, 1)]; clutter(b, [('barrel', 4.4, -2.0), ('sack', 4.5, -1.2), ('bush', -4.5, 1.8), ('bush', -3.0, -3.8), ('bush', 3.0, -3.8)])


@asset('j_hall2', 'buildings', 'Jinhai hall, village')
def _(A):
    b = A.part(); pad(b, 12, 10, 'dirt'); terrace(b, 9.6, 7.4, .75, 2.6)
    with b.at((0, .4, .7)): pavilion(b, 7.8, 5.2, 2.9, 0, 5, 3); sweep(b, 7.8, 5.2, 1.25, 2.9, 1.0, 2.6, .5, False); pavilion(b, 5.6, 3.5, 1.5, 3.75, 5, 3, door=False); sweep(b, 5.6, 3.5, 2.3, 5.25, .95, None, .6); [lamp(b, x, -3.1, 2.3) for x in (-2.4, 2.4)]
    stairs(b, -3.7, 2.4, .7, 4); [b.banner((q * 3.2, -2.35, 3.2), .5, 1.6) for q in (-1, 1)]
    for q in (-1, 1): b.box((q * 1.9, -4.3, 0), (.6, .6, .55), 'cut'); lion(b, q * 1.9, -4.3, .55)
    clutter(b, [('barrel', 5.3, -1.8), ('crate', 5.4, -.9), ('bush', -5.3, 1.8), ('bush', 5.2, 2.6)])


def lion(b, x, y, z, k=1.0):
    with b.at((x, y, z), None, k): b.blob((0, .08, .3), (.24, .28, .32), 'cut', .15, 2, 10, 7); b.blob((0, -.12, .68), (.24, .22, .23), 'cut', .3, 4, 10, 7); [b.cyl((q * .13, -.2, 0), .07, .35, 'cut', None, 8) for q in (-1, 1)]


@asset('j_hall3', 'buildings', 'Jinhai hall, town')
def _(A):
    b = A.part(); pad(b, 15, 13, 'cobble', .1); terrace(b, 12.6, 10.4, .9, 3.4)
    with b.at((0, .5, .85)):
        pavilion(b, 9.6, 6.8, 3.2, 0, 7, 4); sweep(b, 9.6, 6.8, 1.35, 3.2, 1.15, 3.4, .6, False); pavilion(b, 7.0, 4.8, 1.9, 4.2, 5, 3, door=False); sweep(b, 7.0, 4.8, 1.2, 6.1, 1.0, 2.4, .55, False); pavilion(b, 4.9, 3.2, 1.6, 7.0, 3, 2, door=False); sweep(b, 4.9, 3.2, 2.2, 8.6, .95, None, .65); [lamp(b, x, -4.05, 2.5) for x in (-3.4, -1.9, 1.9, 3.4)]
    stairs(b, -5.2, 3.2, .85, 4); [b.banner((q * 4.15, -3.05, 3.7), .6, 2.0) for q in (-1, 1)]
    for q in (-1, 1): b.box((q * 2.4, -5.8, 0), (.75, .75, .7), 'cut'); lion(b, q * 2.4, -5.8, .7, 1.25)
    clutter(b, [('bush', -6.7, 2), ('bush', 6.7, 2), ('barrel', 6.8, -2.0), ('bush', -5.0, -5.8), ('bush', 5.0, -5.8)])


def pagoda(b, w, n, h=1.9, base=.8, shrink=.86):
    """A square tower of n storeys, every one under its own curling roof."""
    terrace(b, w + 1.2, w + 1.2, base) if base else None; z = base - .04
    for i in range(n):
        pavilion(b, w, w, h, z, 3 if w > 2.2 else 2, 3 if w > 2.2 else 2, door=i == 0); last = i == n - 1; sweep(b, w, w, w * (.62 if last else .24), z + h, .8 if w > 2.2 else .55, 0 if last else w * .3, .45, False); z += h + w * .24 * .72; w *= shrink; h *= .93
    return z


def jinwall(b, L): b.box((0, 0, 0), (L, 1.5, .1), 'cut'); [b.tiles((-L / 2, -.95, .15), (L / 2, -.95, .15), (L / 2, 0, .75), (-L / 2, 0, .75), 'slate', .3, .3), b.tiles((L / 2, .95, .15), (-L / 2, .95, .15), (-L / 2, 0, .75), (L / 2, 0, .75), 'slate', .3, .3)]; b.rod((-L / 2, 0, .78), (L / 2, 0, .78), .13, 'slate', seg=6)


def jingate(b, y, w, h, two=True):
    b.box((0, y, 0), (w, 2.8, h), 'lacquer' if 0 else 'stone2', ch=.06, taper=.94); b.box((0, y, h - .08), (w + .1, 2.9, .2), 'cut')
    with b.wall_frame(0, -y + 1.36): b.door(0, w * .36, h * .72, True, double=True)
    with b.at((0, y, h + .1)): pavilion(b, w - .9, 2.4, 1.9, 0, 5, 2, door=False); sweep(b, w - .9, 2.4, 1.6, 1.9, .9, None, .55)


@asset('j_hall4', 'buildings', 'Jinhai castle')
def _(A):
    b = A.part(); pad(b, 21, 19, 'cobble', .1)
    def corner(x, y): b.box((0, 0, 0), (3.0, 3.0, 4.6), 'stone2', ch=.07, taper=.93); b.box((0, 0, 4.5), (3.1, 3.1, .18), 'cut'); pavilion(b, 2.5, 2.5, 1.8, 4.65, 3, 3, door=False); sweep(b, 2.5, 2.5, 1.6, 6.45, .8, 0, .5)
    ring(b, 17.4, 15.4, 3.6, 'plaster', corner, lambda L: jinwall(b, L), 1.2, 'lacquer', 5); jingate(b, -7.2, 6.0, 4.4)
    with b.at((0, 1.6, 0)):
        terrace(b, 12.0, 8.8, 1.8, 3)
        with b.at((0, 0, 1.75)): pavilion(b, 9.6, 6.6, 3.4, 0, 7, 4); sweep(b, 9.6, 6.6, 1.4, 3.4, 1.15, 3.4, .6, False); pavilion(b, 7.0, 4.7, 2.2, 4.45, 5, 3, door=False); sweep(b, 7.0, 4.7, 1.3, 6.65, 1.05, 2.4, .6, False); pavilion(b, 5.0, 3.2, 1.9, 7.65, 3, 2, door=False); sweep(b, 5.0, 3.2, 2.5, 9.55, 1.0, None, .7)
        with b.at((0, 0, 0)): stairs(b, -4.4, 2.8, 1.7, 4)
    [b.banner((q * 4.7, -7.82, 3.5), .8, 1.9) for q in (-1, 1)]; [lamp(b, q * 1.9, -8.75, 3.6) for q in (-1, 1)]
    for q in (-1, 1): b.box((q * 2.1, -9.3, 0), (.8, .8, .6), 'cut'); lion(b, q * 2.1, -9.3, .6, 1.3)
    clutter(b, [('bush', -5.4, -9.0), ('bush', 5.4, -9.0), ('crate', 9.6, -2), ('bush', 9.6, 4)])


@asset('j_hall5', 'buildings', 'Jinhai palace')
def _(A):
    b = A.part(); pad(b, 25, 23, 'cobble', .1); b.box((0, 0, 0), (21.8, 19.8, .7), 'cut2', ch=.07)
    with b.at((0, 0, .65)):
        def corner(x, y): b.box((0, 0, 0), (3.4, 3.4, 5.0), 'stone2', ch=.07, taper=.93); b.box((0, 0, 4.9), (3.5, 3.5, .2), 'cut'); pavilion(b, 2.9, 2.9, 1.9, 5.05, 3, 3, door=False); sweep(b, 2.9, 2.9, .8, 6.95, .85, .9, .5, False); pavilion(b, 2.1, 2.1, 1.2, 7.5, 2, 2, door=False); sweep(b, 2.1, 2.1, 1.6, 8.7, .75, 0, .5)
        ring(b, 20.2, 18.0, 4.0, 'plaster', corner, lambda L: jinwall(b, L), 1.3, 'lacquer', 6); jingate(b, -8.4, 7.4, 5.2)
        with b.at((0, 1.8, 0)):
            terrace(b, 15.6, 10.6, 1.1, 4); b.box((0, 0, 0), (13.8, 9.2, 2.2), 'cut2', ch=.05); b.box((0, 0, 2.1), (14.0, 9.4, .16), 'cut')
            with b.at((0, 0, 2.2)):
                pavilion(b, 12.0, 7.6, 3.8, 0, 9, 5); sweep(b, 12.0, 7.6, 1.6, 3.8, 1.3, 4.6, .7, False); pavilion(b, 9.2, 5.6, 2.4, 5.0, 7, 4, door=False); sweep(b, 9.2, 5.6, 1.5, 7.4, 1.2, 3.4, .7, False); pavilion(b, 6.8, 4.0, 2.2, 8.5, 5, 3, door=False); sweep(b, 6.8, 4.0, 1.4, 10.7, 1.05, 2.3, .65, False); pavilion(b, 4.6, 2.7, 1.8, 11.75, 3, 2, door=False); sweep(b, 4.6, 2.7, 2.6, 13.55, 1.0, None, .75)
            stairs(b, -4.7, 3.8, 2.1, 5)
        for q in (-1, 1):
            with b.at((q * 7.4, 5.4, 0)): pagoda(b, 3.0, 5, 2.1)
    stairs(b, -9.9, 6.0, .7); [b.banner((q * 5.6, -9.1, 4.2), .9, 2.1) for q in (-1, 1)]
    for q in (-1, 1): b.box((q * 3.7, -10.6, 0), (.95, .95, .7), 'cut'); lion(b, q * 3.7, -10.6, .7, 1.6)
    clutter(b, [('bush', -6, -10.9), ('bush', 6, -10.9), ('bush', 11.6, 3), ('crate', 11.6, -3)])


# ------------------------------------------------------------ Valmora: white walls, purple tiles, round towers, open arcades
def white(b, w, d, h, z=0):
    """A white room with a stone foot, corner stones and a cornice."""
    if not z: b.box((0, 0, 0), (w + .26, d + .26, .5), 'cut', ch=.05)
    b.box((0, 0, z), (w, d, h), 'chalk', ch=.04, jit=.04); b.box((0, 0, z + h - .2), (w + .22, d + .22, .235), 'cut', ch=.05); b.box((0, 0, z + h - .34), (w + .10, d + .10, .12), 'cut', ch=.03)
    for qx in (-1, 1):
        for qy in (-1, 1): [b.box((qx * (w / 2 - (.17 if i % 2 else .11)), qy * (d / 2 - (.11 if i % 2 else .17)), z + .05 + i * .36), (.38 if i % 2 else .26, .26 if i % 2 else .38, .32), 'cut', ch=.02) for i in range(int((h - .4) / .36))]


def round_(b, x, y, r, h, rh=None, open_=False, flag=False):
    """A slim round white tower. `open_` gives it a ring of arches under the roof."""
    with b.at((x, y, 0)):
        b.lathe((0, 0, 0), [(r * 1.14, 0), (r * 1.10, .5), (r * 1.0, .62), (r * .96, h)], 'chalk', 22, jit=.03); [b.lathe((0, 0, h * f), [(r * .98, 0), (r * 1.07, .04), (r * 1.07, .15), (r * .98, .19)], 'cut', 22) for f in (.38, .72)]; b.lathe((0, 0, h - .25), [(r * .97, 0), (r * 1.18, .22), (r * 1.18, .40)], 'cut', 22)
        for i in range(4):
            with b.at((math.sin(D(i * 90 + 25)) * r * .95, -math.cos(D(i * 90 + 25)) * r * .95, 0), i * 90 + 25): b.window(0, h * .48, r * .42, h * .13 + .3, True, glow=i % 2 == 0); b.window(0, h * .80, r * .36, h * .08 + .3, True, glow=i % 2 == 1)
        t = h + .15
        if open_:
            for i in range(8): a = i * TAU / 8; b.cyl((math.cos(a) * r * .88, math.sin(a) * r * .88, t), .10, 1.15, 'chalk', None, 8)
            b.cyl((0, 0, t), r * .5, 1.2, 'darkcloth', None, 12); b.lathe((0, 0, t + 1.1), [(r * .98, 0), (r * 1.12, .14), (r * 1.12, .30)], 'cut', 22); t += 1.4
        b.cone(r * 1.12, rh or r * 2.5, t, 'slate', 16, .10, flag)


def loggia(b, x, y, n, w=1.35, h=2.3, d=1.3, roof=True):
    """Round arches on slim columns with a lean-to roof."""
    L = n * w
    for i in range(n + 1): px = x - L / 2 + i * w; b.cyl((px, y, 0), .13, h * .62, 'cut', .11, 12); b.box((px, y, 0), (.36, .36, .18), 'cut'); b.box((px, y, h * .62), (.36, .36, .13), 'cut')
    for i in range(n):
        for j in range(8): u = (j + .5) / 8; lo = h * .68 + h * .26 * math.sqrt(max(0, 1 - (2 * u - 1) ** 2)); b.box((x - L / 2 + (i + u) * w, y, lo), (w / 8 + .005, .28, h + .1 - lo), 'chalk', ch=0, jit=.02)
    b.box((x, y, h + .05), (L + .4, .42, .16), 'cut')
    if roof: b.tiles((x - L / 2 - .25, y - .3, h + .2), (x + L / 2 + .25, y - .3, h + .2), (x + L / 2 + .25, y + d, h + .95), (x - L / 2 - .25, y + d, h + .95), 'slate')


def phoenix(b, p, k=1.0):
    """A gilded bird with raised wings on a gable or roof."""
    with b.at(p, None, k):
        b.blob((0, 0, .32), (.13, .12, .28), 'brass', .1, 2, 8, 6); b.ball((0, -.05, .70), .09, 'brass', 8, 6); b.cyl((0, -.13, .69), .03, .02, 'brass', None, 5)
        for q in (-1, 1): [b.beam((q * .08, 0, .38), (q * (.25 + .16 * i), 0, .95 - .13 * i), .09, 'brass', h=.03) for i in range(5)]
        [b.beam((0, .02, .18), (x, .04, -.12), .07, 'brass', h=.03) for x in (-.18, 0, .18)]


@asset('v_house', 'buildings', 'Valmora house')
def _(A):
    b = A.part(); pad(b, 7.4, 6.2, 'dirt'); white(b, 4.4, 3.5, 2.6); b.hip(4.4, 3.5, 1.7, 2.6, 'slate', .4); round_(b, 2.15, -1.35, .78, 3.5, 1.9)
    with b.wall_frame(0, 1.75): b.door(-.45, .95, 1.9, True); b.window(-1.6, .85, .55, .95, True, glow=True); b.window(.8, .9, .5, .9, True)
    wins(b, 1, 2.2, (.7,), .85, .55, .95); wins(b, 3, 2.2, (-.7, .7), .85, .55, .95); b.chimney(-1.2, .8, 3.2, 1.7, .5); clutter(b, [('bush', -2.95, -1.4), ('barrel', 3.2, .2), ('bush', 3.1, 1.6), ('bush', -1.1, -2.4)])


@asset('v_house2', 'buildings', 'Valmora townhouse')
def _(A):
    b = A.part(); pad(b, 8, 6.8, 'dirt')
    with b.at((0, .35, 0)): white(b, 5.4, 3.9, 4.7); b.hip(5.4, 3.9, 2.0, 4.7, 'slate', .45); wins(b, 0, 1.95, (-1.9, -.7, .5), 3.0, .6, 1.15); wins(b, 1, 2.7, (-.8, .8), 3.0, .55, 1.1); wins(b, 1, 2.7, (-.8, .8), .85, .55, 1.0)
    loggia(b, -.65, -2.65, 3, 1.25, 2.2, 1.05); round_(b, 2.55, -1.6, .95, 5.7, 2.6, flag=False)
    with b.wall_frame(0, 1.6): b.door(-.65, 1.0, 1.9, True); b.window(-1.9, .8, .6, 1.0, True, glow=True); b.window(.6, .8, .6, 1.0, True, glow=True)
    b.chimney(-1.7, 1.2, 5.6, 1.9, .55); clutter(b, [('bush', -3.5, -1.9), ('crate', 3.7, .2), ('bush', 3.4, 2.1), ('bush', -3.4, 1.8)])


@asset('v_hall1', 'buildings', 'Valmora hall, hamlet')
def _(A):
    b = A.part(); pad(b, 10, 9, 'dirt')
    with b.at((0, .6, 0)): white(b, 6.2, 4.2, 3.0); b.hip(6.2, 4.2, 2.0, 3.0, 'slate', .45); wins(b, 0, 2.1, (-2.2, 2.2), .9, .65, 1.15); wins(b, 1, 3.1, (-1, 1), .9, .6, 1.15)
    loggia(b, 0, -2.6, 3, 1.4, 2.3, 1.1); round_(b, -3.3, -1.3, .95, 4.6, 2.5, True); b.box((0, -1.5, 3.0), (2.0, 1.4, 1.2), 'chalk', ch=.03); cross(b, 0, -.9, 2.0, 2.6, 1.1, 4.2, 'slate', 'chalk'); phoenix(b, (0, -2.25, 5.35), .9)
    with b.wall_frame(0, 1.5): b.door(0, 1.25, 2.1, True)
    with b.wall_frame(0, 2.2): b.window(0, 3.2, .6, .85, True, glow=True)
    [b.banner((x, -1.62, 2.75), .5, 1.4) for x in (2.75,)]; clutter(b, [('barrel', 4.1, -1.9), ('sack', 4.2, -1.1), ('bush', -4.6, .7), ('bush', 4.2, 2.3), ('bush', 2.7, -3.4)])


@asset('v_hall2', 'buildings', 'Valmora hall, village')
def _(A):
    b = A.part(); pad(b, 12, 10, 'dirt')
    with b.at((0, .7, 0)): white(b, 7.4, 4.8, 3.2); white(b, 7.0, 4.4, 1.9, 3.2); b.hip(7.0, 4.4, 2.2, 5.1, 'slate', .5); wins(b, 0, 2.4, (-2.8, 2.8), .9, .7, 1.3); wins(b, 0, 2.2, (-2.7, -1.35, 0, 1.35, 2.7), 3.55, .55, 1.0); wins(b, 1, 3.7, (-1.2, 0, 1.2), .9, .6, 1.25); wins(b, 1, 3.5, (-1.1, 0, 1.1), 3.55, .55, 1.0)
    loggia(b, 0, -2.85, 4, 1.35, 2.5, 1.15); [round_(b, q * 3.95, -1.6, 1.0, 5.9, 2.9, q < 0) for q in (-1, 1)]; phoenix(b, (0, .7, 7.35), 1.1)
    with b.wall_frame(0, 1.7): b.door(0, 1.4, 2.25, True)
    [b.banner((q * 2.85, -3.05, 2.45), .45, 1.4) for q in (-1, 1)]; clutter(b, [('barrel', 5.2, .1), ('crate', 5.3, 1.0), ('bush', -5.3, .9), ('bush', 4.8, 2.8), ('bush', -1.4, -4.2), ('bush', 1.4, -4.2)])


def rotunda(b, r, h, z, rh):
    """A round drum with a ring of columns under a purple roof."""
    b.lathe((0, 0, z), [(r * 1.08, 0), (r * 1.08, .3), (r, .36), (r, h)], 'chalk', 26, jit=.03)
    for i in range(12):
        a = i * 30
        with b.at((math.sin(D(a)) * r * .97, -math.cos(D(a)) * r * .97, z), a): b.window(0, h * .30, r * .24, h * .48, True, glow=i % 2 == 0)
        a += 15; b.cyl((math.sin(D(a)) * r * 1.05, -math.cos(D(a)) * r * 1.05, z + .3), .11, h - .45, 'cut', None, 8)
    b.lathe((0, 0, z + h - .2), [(r, 0), (r * 1.18, .14), (r * 1.18, .34)], 'cut', 26); b.cone(r * 1.14, rh, z + h + .12, 'slate', 20, .06, False); phoenix(b, (0, 0, z + h + rh), r * .42)


@asset('v_hall3', 'buildings', 'Valmora hall, town')
def _(A):
    b = A.part(); pad(b, 15, 13, 'cobble', .1); b.box((0, 0, 0), (11.6, 9.4, .5), 'cut', ch=.06)
    with b.at((0, .4, .45)):
        white(b, 9.4, 6.2, 3.7); white(b, 8.8, 5.6, 2.2, 3.7); b.hip(8.8, 5.6, 1.9, 5.9, 'slate', .5); rotunda(b, 1.9, 2.7, 6.9, 2.8); wins(b, 0, 3.1, (-3.7, 3.7), 1.0, .8, 1.7); wins(b, 0, 2.8, (-3.4, -2.05, -.7, .7, 2.05, 3.4), 4.15, .65, 1.2); wins(b, 1, 4.7, (-1.8, 0, 1.8), 1.0, .75, 1.6); wins(b, 1, 4.4, (-1.6, 0, 1.6), 4.15, .65, 1.2)
        loggia(b, 0, -4.2, 5, 1.4, 2.9, 1.15); [round_(b, q * 4.75, -2.9, 1.15, 7.6, 3.4, True) for q in (-1, 1)]; round_(b, 4.5, 2.9, .95, 7.0, 2.8)
        with b.wall_frame(0, 3.1): b.door(0, 1.7, 2.6, True, double=True)
    stairs(b, -4.4, 3.2, .5); [b.banner((q * 3.6, -4.02, 3.0), .5, 1.8) for q in (-1, 1)]; clutter(b, [('bush', -6.5, 1.8), ('bush', 6.5, 1.0), ('barrel', 6.7, -1.0), ('bush', -2.6, -5.6), ('bush', 2.6, -5.6)])


def valgate(b, y, w, h):
    white_ = lambda: white(b, w, 2.4, h)
    with b.at((0, y, 0)): white_(); b.hip(w, 2.4, 1.5, h, 'slate', .35, .8); phoenix(b, (0, 0, h + 1.5), 1.2)
    [round_(b, q * (w / 2 + .4), y - .35, 1.05, h + 1.2, 2.7, True) for q in (-1, 1)]
    with b.wall_frame(0, -y + 1.2): b.door(0, w * .5, h * .62, True, double=True); [b.window(x, h * .70, .5, h * .17, True, glow=True) for x in (-.8, 0, .8)]


@asset('v_hall4', 'buildings', 'Valmora castle')
def _(A):
    b = A.part(); pad(b, 21, 19, 'cobble', .1); ring(b, 17.6, 15.6, 4.4, 'chalk', lambda x, y: round_(b, 0, 0, 1.6, 6.8, 3.6), lambda L: teeth(b, L), gap=3.2); valgate(b, -7.2, 3.8, 5.4)
    with b.at((0, 1.4, 0)):
        white(b, 9.6, 6.8, 5.0); white(b, 8.8, 6.0, 2.6, 5.0); b.hip(8.8, 6.0, 2.1, 7.6, 'slate', .5); rotunda(b, 2.2, 3.4, 8.6, 3.4)
        wins(b, 0, 3.4, (-3.6, -2.2, 2.2, 3.6), 2.7, .8, 1.6); wins(b, 0, 3.0, (-3.4, -2.05, -.7, .7, 2.05, 3.4), 5.5, .7, 1.4); wins(b, 1, 4.8, (-2.1, 0, 2.1), 2.7, .8, 1.6); wins(b, 1, 4.4, (-1.8, 0, 1.8), 5.5, .7, 1.4); [round_(b, qx * 4.8, qy * 3.4, 1.2, 9.4 if qy < 0 else 10.4, 3.6, qy < 0) for qx in (-1, 1) for qy in (-1, 1)]
    [b.banner((q * 4.1, -7.9, 3.9), .8, 2.0) for q in (-1, 1)]; clutter(b, [('bush', -5.4, -9.0), ('bush', 5.4, -9.0), ('crate', 9.6, -2), ('bush', 9.6, 4)])


@asset('v_hall5', 'buildings', 'Valmora palace')
def _(A):
    b = A.part(); pad(b, 25, 23, 'cobble', .1); b.box((0, 0, 0), (21.8, 19.8, .7), 'cut', ch=.07)
    with b.at((0, 0, .65)):
        ring(b, 20.4, 18.2, 4.8, 'chalk', lambda x, y: round_(b, 0, 0, 1.8, 7.8, 4.2), lambda L: teeth(b, L), gap=4); valgate(b, -8.5, 4.8, 6.2)
        with b.at((0, 1.6, 0)):
            white(b, 13.2, 8.6, 5.6); white(b, 12.0, 7.6, 3.2, 5.6); b.hip(12.0, 7.6, 2.3, 8.8, 'slate', .55); white(b, 6.0, 5.2, 2.0, 9.6); rotunda(b, 2.6, 4.6, 11.6, 4.4)
            wins(b, 0, 4.3, (-5.2, -3.6, 3.6, 5.2), 2.7, .9, 1.9); wins(b, 0, 3.8, (-5.0, -3.6, -2.2, -.75, .75, 2.2, 3.6, 5.0), 6.2, .75, 1.7); wins(b, 1, 6.6, (-2.8, -.95, .95, 2.8), 2.7, .85, 1.9); wins(b, 1, 6.0, (-2.4, -.8, .8, 2.4), 6.2, .75, 1.7); loggia(b, 0, -5.4, 4, 1.6, 4.2, 1.3)
            [round_(b, q * 6.6, -4.2, 1.45, 11.0, 4.6, True) for q in (-1, 1)]; [round_(b, q * 6.4, 4.2, 1.3, 12.4, 4.4) for q in (-1, 1)]
    [b.banner((q * 4.8, -9.05, 4.4), .9, 2.2) for q in (-1, 1)]; stairs(b, -9.9, 5.0, .7); clutter(b, [('bush', -6, -10.9), ('bush', 6, -10.9), ('bush', 11.6, 3), ('crate', 11.6, -3)])
