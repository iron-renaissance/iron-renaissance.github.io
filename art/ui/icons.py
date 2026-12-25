"""Renders every interface icon as a small medieval object: real models from the game where they exist, hand-built ones otherwise.
blender -b --factory-startup -noaudio -P art/ui/icons.py -- all            (or a list of names; SPP=48 PX=256)
Objects stand in the XZ plane and face -Y. Then art/ui/icons_pack.py makes the sheet the game loads."""
import sys, os, math, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '../blender/scripts')); sys.dont_write_bytecode = True
import kit
kit.MATS.update({
    'gem':     ((.55, .012, .02), .08, 0, None, 1), 'gemblue': ((.02, .09, .50), .08, 0, None, 1), 'gemgreen': ((.02, .30, .08), .1, 0, None, 1),
    'wax':     ((.42, .018, .014), .32, 0, 'noise', 3), 'waxgreen': ((.05, .26, .05), .32, 0, 'noise', 3), 'potion': ((.62, .02, .03), .06, 0, None, 1),
    'crust':   ((.50, .235, .070), .6, 0, 'noise', 5), 'crumb': ((.80, .58, .30), .9, 0, 'noise', 8), 'cheese': ((.85, .52, .09), .5, 0, 'noise', 4),
    'rind':    ((.62, .28, .05), .5, 0, None, 1), 'roast': ((.30, .095, .028), .35, 0, 'noise', 6), 'bone': ((.78, .70, .54), .55, 0, None, 1),
    'apple':   ((.50, .022, .016), .22, 0, 'noise', 2), 'oakleaf': ((.10, .24, .035), .6, 0, 'noise', 4), 'page': ((.80, .70, .50), .9, 0, 'noise', 3),
    'ink':     ((.012, .012, .018), .25, 0, None, 1), 'scale': ((.24, .36, .46), .25, .35, 'noise', 8), 'fishbelly': ((.62, .66, .62), .3, .2, None, 1),
    'flamein': ((1.0, .62, .10), .5, 0, 'emit', 3.4), 'glassy': ((.42, .58, .60), .06, 0, None, 1), 'sandy': ((.80, .55, .22), .9, 0, 'noise', 9), 'enamel': ((.02, .06, .24), .18, 0, None, 1), 'redteam': ((.34, .022, .018), .75, 0, 'cloth', 1)})
import assets, render
from kit import *
from people import organic, hand
import units, bpy
ICON = {}
def ic(*n, **k):
    def f(fn):
        for q in n: ICON[q] = (fn, k)
        return fn
    return f
def P(b, pts, d, mat, p=(0, 0, 0), rot=None):
    """Plate from an outline, whichever way round it was written."""
    a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))); b.prism(pts if a > 0 else pts[::-1], d, mat, p, rot, jit=.02)
def arcpts(cx, cz, r, a0, a1, n): return [(cx + r * math.cos(D(lerp(a0, a1, i / n))), cz + r * math.sin(D(lerp(a0, a1, i / n)))) for i in range(n + 1)]
def blade(b, z0, z1, w, t=.07, tip=.35, mat='steel'):
    """Double-edged blade with a raised ridge."""
    R = [(z0, 1), (lerp(z0, z1, .5), .93), (z1 - tip, .82), (z1 - tip * .35, .45), (z1, .01)]; vs = [q for z, k in R for q in ((-w * k, 0, z), (0, -t * (.4 + .6 * k), z), (w * k, 0, z), (0, t * (.4 + .6 * k), z))]
    fs = [[i * 4 + k, i * 4 + (k + 1) % 4, (i + 1) * 4 + (k + 1) % 4, (i + 1) * 4 + k] for i in range(len(R) - 1) for k in range(4)]; b.add(vs, fs, mat, jit=.02)
def sword(b, w=.13, L=1.75, grip='leather', gem='gem'):
    blade(b, 0, L, w); b.box((0, 0, L * .02), (.05, .10, L * .55), 'iron', ch=.01)
    b.tube([(-.42, 0, .06), (-.30, 0, -.02), (0, 0, -.045), (.30, 0, -.02), (.42, 0, .06)], [.055, .06, .085, .06, .055], 'gold', 12); [b.ball((q * .44, 0, .075), .085, 'gold', 14, 10) for q in (-1, 1)]
    b.cyl((0, 0, -.52), .065, .46, grip, seg=14); [b.torus((0, 0, -.47 + i * .075), .066, .014, 'brass' if i % 2 else grip, seg=14, sec=6) for i in range(6)]
    b.ball((0, 0, -.60), .13, 'gold', 18, 12); b.ball((0, -.09, -.60), .065, gem, 14, 10)
def arrow(b, L=1.8, fl='redteam', r=.028, k=1.0):
    b.cyl((0, 0, 0), r, L, 'fresh', seg=10); blade(b, L - .04, L + .34 * k, .12 * k, .035, .26 * k); b.cyl((0, 0, L - .1), r * 1.7, .12, 'iron', seg=10)
    for a in (0, 120, 240):
        with b.at((0, 0, .06), a + 90): P(b, [(r, 0), (r + .16 * k, -.05), (r + .17 * k, .30 * k), (r, .48 * k)], .014, fl)
def cogpts(r, d, n, w=.27):
    p = []
    for i in range(n):
        for a, q in ((-w * 1.25, r), (-w * .8, r + d), (w * .8, r + d), (w * 1.25, r)): g = (i + a) / n * TAU; p.append((math.cos(g) * q, math.sin(g) * q))
    return p
def cog(b, r, d, n, t, mat, hub='iron', spokes=5, c=(0, 0, 0)):
    with b.at(c):
        o = cogpts(r, d, n); m = len(o); q = [(math.cos(math.atan2(z, x)) * r * .70, math.sin(math.atan2(z, x)) * r * .70) for x, z in o]
        vs = [(x, y, z) for y in (-t / 2, t / 2) for ring in (o, q) for x, z in ring]; F = []
        for i in range(m):
            j = (i + 1) % m; F += [[i, j, m + j, m + i], [2 * m + j, 2 * m + i, 3 * m + i, 3 * m + j], [j, i, 2 * m + i, 2 * m + j], [m + i, m + j, 3 * m + j, 3 * m + i]]
        b.add(vs, F, mat, jit=.02)
        for i in range(spokes):
            with b.at((0, 0, 0), (0, i * 360 / spokes, 0)): b.box((0, 0, r * .45), (r * .2, t * .7, r * .62), mat, center=True)
        with b.at((0, 0, 0), (90, 0, 0)): b.cyl((0, 0, -t * .75), r * .28, t * 1.5, mat, seg=24); b.cyl((0, 0, -t * .95), r * .15, t * 1.9, hub, seg=6, smooth=False)
def flame(b, p=(0, 0, 0), k=1.0, core=True):
    def tongue(c, h, r, lean, mat):
        pts = [(c[0] + lean * (t ** 1.7) + math.sin(t * 5) * .05 * h, c[1], c[2] + h * t) for t in [i / 12 for i in range(13)]]; b.tube(pts, [r * (math.sin(math.pi * min(1, .16 + t * .84)) ** .8) * (1 - t * .35) + .002 for t in [i / 12 for i in range(13)]], mat, 16)
    with b.at(p, None, k):
        tongue((0, 0, 0), 1.45, .36, .10, 'fire'); tongue((-.24, .04, 0), .95, .22, -.14, 'fire'); tongue((.27, .04, 0), 1.05, .23, .16, 'fire')
        if core: tongue((.0, -.27, .02), .85, .21, .05, 'flamein'); tongue((.2, -.2, 0), .55, .12, .06, 'flamein'); tongue((-.19, -.2, 0), .5, .12, -.05, 'flamein')
def coinp(b, p, r=.3, rot=(0, 0, 0), t=.07, mark=True):
    with b.at(p, rot): b.lathe((0, 0, -t / 2), [(r * .97, 0), (r, .012), (r, t - .012), (r * .97, t), (r * .86, t), (r * .84, t * .8), (.001, t * .8)], 'gold', 28); mark and b.box((0, 0, t * .3), (r * .5, r * .5, t * .5), 'gold', rot=(0, 0, 45), ch=.02)
def stack(b, x, y, n, r=.3): [coinp(b, (x + b.r.uniform(-.02, .02), y + b.r.uniform(-.02, .02), .04 + i * .078), r, (0, 0, b.r.uniform(0, 90))) for i in range(n)]
def crown_(b, k=1.0, cloth='wax'):
    n = 48; pk = lambda u: abs(math.sin(u * TAU * 4)) ** 1.0
    with b.at((0, 0, 0), None, k):
        b.lathe((0, 0, 0), [(.70, 0), (.74, .03), (.74, .07), (.70, .09), (.705, .20), (.74, .22), (.74, .27), (.70, .29)], 'gold', 48)
        for s_ in (0, .035): b.surf(lambda u, v: (math.cos(u * TAU) * (.70 - s_ + v * .10), math.sin(u * TAU) * (.70 - s_ + v * .10), .27 + v * (.10 + .50 * (1 - abs(((u * 8) % 1) * 2 - 1)) ** 1.25)), 96, 6, 'gold')
        for i in range(8):
            a = (i + .5) / 8 * TAU; c, s = math.cos(a), math.sin(a); b.ball((c * .81, s * .81, .93), .075, 'gold', 14, 10); b.ball((c * .735, s * .735, .145), .062, ('gem', 'gemblue')[i % 2], 14, 10); b.ball((c * .75, s * .75, .46), .045, 'bone', 12, 8)
        if cloth: b.ball((0, 0, .27), (.66, .66, .48), cloth, 24, 12, z0=0)
def model(name, **k): ICON_M[name] = k
# ------------------------------------------------------------------ screen and menu
@ic('gear')
def _(b): cog(b, .78, .24, 10, .34, 'brass', 'gem'); b.torus((0, -.17, 0), .66, .03, 'gold', (90, 0, 0), 40)
@ic('pause')
def _(b):
    for q in (-1, 1):
        with b.at((q * .42, 0, 0)):
            b.cyl((0, 0, .2), .20, 1.35, 'cut', .175, 20); [b.rod((math.cos(a) * .185, math.sin(a) * .185, .28), (math.cos(a) * .165, math.sin(a) * .165, 1.48), .022, 'cut2', seg=6) for a in [i * TAU / 10 for i in range(10)]]
            for z, w in ((0, .60), (.12, .50), (1.55, .50), (1.66, .60)): b.box((0, 0, z), (w, w, .12), 'gold' if z in (.12, 1.55) else 'cut', ch=.03)
@ic('play')
def _(b): P(b, [(-.55, -.8), (.85, 0), (-.55, .8)], .22, 'gold'); P(b, [(-.38, -.52), (.54, 0), (-.38, .52)], .30, 'wax')
@ic('back')
def _(b):
    b.tube([(.75, 0, -.75), (.72, 0, -.25), (.45, 0, .12), (0, 0, .25), (-.35, 0, .25)], [.10, .15, .18, .19, .19], 'gold', 16, sy=.7); P(b, [(-.98, .25), (-.28, .82), (-.28, -.32)], .24, 'gold'); b.torus((-.28, 0, .25), .2, .05, 'brass', (0, 90, 0))
def seal(b, mat):
    b.blob((0, 0, 0), (.95, .16, .95), mat, .10, 1.6, 48, 24, False, .02); b.torus((0, -.13, 0), .68, .07, mat, (90, 0, 0), 40, 10)
@ic('close')
def _(b):
    seal(b, 'wax'); [b.box((0, -.17, 0), (.17, .16, 1.0), 'gold', rot=(0, a, 0), center=True, ch=.04) for a in (45, -45)]
@ic('check')
def _(b): seal(b, 'waxgreen'); P(b, [(-.46, -.02), (-.30, .16), (-.09, -.09), (.36, .44), (.52, .28), (-.09, -.42)], .16, 'gold', (0, -.17, 0))
@ic('cancel')
def _(b):
    for a, y in ((42, 0), (-42, -.14)):
        with b.at((0, y, 0), (0, a, 0)): b.box((0, 0, 0), (.36, .13, 2.0), 'redteam' if 0 else 'plank', center=True, ch=.03); [b.ball((x, -.07, z), .045, 'iron', 10, 8) for x in (-.09, .09) for z in (-.86, .86)]
    [b.ball((x, -.22, z), .055, 'iron', 10, 8) for x, z in ((0, .1), (0, -.1), (.1, 0), (-.1, 0))]
@ic('lock')
def _(b):
    b.tube([(-.42, 0, .1), (-.42, 0, .55)] + [(x, 0, z) for x, z in arcpts(0, .55, .42, 180, 0, 14)] + [(.42, 0, .1)], .095, 'steel', 14)
    b.box((0, 0, -.95), (1.36, .46, 1.12), 'iron', ch=.07); [b.box((0, 0, z), (1.42, .52, .15), 'brass', ch=.03) for z in (-.93, .0)]; [b.ball((x, -.27, z), .05, 'gold', 10, 8) for x in (-.58, .58) for z in (-.855, .075)]
    P(b, [(x, z) for x, z in arcpts(0, -.36, .23, 0, 360, 24)][:-1], .06, 'brass', (0, -.24, 0)); b.box((0, -.28, -.56), (.09, .04, .2), 'ink'); b.ball((0, -.27, -.33), (.085, .04, .085), 'ink')
@ic('loop')
def _(b):
    for k in (0, 180):
        with b.at((0, 0, 0), (0, k, 0)): b.tube([(x, 0, z) for x, z in arcpts(0, 0, .72, 20, 150, 16)], .13, 'gold' if k else 'steel', 14); P(b, [(-.32, 0), (.32, 0), (0, .52)], .26, 'gold' if k else 'steel', (.68, 0, .27), (0, 172, 0))
@ic('clock')
def _(b):
    for z in (0, 1.72): b.lathe((0, 0, z), [(.58, 0), (.62, .03), (.62, .11), (.58, .14)], 'wood', 28); b.torus((0, 0, z + .07), .62, .025, 'gold', seg=28)
    for i in range(4): a = D(45 + 90 * i); x, y = math.cos(a) * .52, math.sin(a) * .52; b.lathe((x, y, .13), [(.05, 0), (.075, .1), (.04, .3), (.065, .8), (.04, 1.3), (.075, 1.5), (.05, 1.6)], 'gold', 12)
    b.lathe((0, 0, .14), [(.34, 0), (.42, .16), (.40, .36), (.22, .62), (.055, .79), (.22, .96), (.40, 1.22), (.42, 1.42), (.34, 1.58)], 'glassy', 28)
    b.lathe((0, 0, .15), [(.36, 0), (.435, .14), (.425, .28), (.24, .30)], 'sandy', 28); b.lathe((0, 0, .93), [(.06, 0), (.232, .16), (.40, .40), (.424, .44)], 'sandy', 28)
@ic('idle')
def _(b):  # a tankard: someone is resting
    b.lathe((0, 0, 0), [(.52, 0), (.55, .04), (.47, 1.15), (.49, 1.2)], 'wood', 14, smooth=False); [b.torus((0, 0, z), r, .045, 'brass', seg=28) for z, r in ((.14, .55), (.62, .52), (1.1, .49))]
    b.tube([(.48, 0, .98), (.86, 0, .95), (.93, 0, .6), (.80, 0, .28), (.51, 0, .24)], [.07, .08, .085, .08, .07], 'wood', 12)
    st = len(b.f); b.ball((0, 0, 1.2), (.47, .47, .16), 'foam', 18, 10); [b.ball((x, y, z), r, 'foam', 12, 8) for x, y, z, r in ((-.2, -.2, 1.3, .2), (.15, -.15, 1.36, .22), (.0, .2, 1.36, .24), (-.3, .1, 1.26, .18), (.34, .05, 1.25, .16), (-.44, -.2, 1.08, .11), (-.45, -.21, .92, .08))]; organic(b, st, .016, 4)
@ic('hidden')
def _(b):  # an empty hood
    b.surf(lambda u, v: (math.sin((u - .5) * TAU * .80) * (.50 + .10 * v) * math.sin(math.pi * (.06 + .62 * v)) ** .55, .30 - math.cos((u - .5) * TAU * .80) * -.42 * math.sin(math.pi * (.06 + .62 * v)) ** .55 - .1, 1.75 - 1.25 * v), 40, 24, 'green')
    b.ball((0, .16, 1.15), (.36, .22, .46), 'ink', 20, 14); b.surf(lambda u, v: (math.cos(math.pi * u) * lerp(.42, .98, v ** .7), .22 - math.sin(math.pi * u) * lerp(.36, .5, v) - .02 * math.sin(u * 60) * v, .72 - .85 * v - .08 * math.sin(u * 22) * v), 60, 14, 'green'); b.ball((0, -.17, .66), .10, 'gold', 14, 10)
# ------------------------------------------------------------------ orders
def boot(b):
    st = len(b.f); b.tube([(.18, 0, 1.55), (.18, 0, 1.0), (.17, 0, .5), (.12, 0, .26)], [.36, .32, .27, .30], 'leather', 20, sy=.86); b.tube([(.24, 0, .20), (-.1, 0, .23), (-.45, 0, .19), (-.72, 0, .14)], [.24, .27, .24, .15], 'leather', 18, sx=.95, sy=1.0); b.ball((-.62, 0, .16), (.24, .22, .16), 'leather', 16, 10); organic(b, st, .014, 5)
    P(b, [(.46, 0), (.44, .09), (-.86, .09), (-.90, .02), (-.80, -.04), (.02, -.04), (.05, -.14), (.46, -.14)], .50, 'darkleather'); b.lathe((.18, 0, 1.34), [(.38, 0), (.43, .03), (.44, .26), (.39, .30)], 'wood' if 0 else 'brown', 24, sy=.88); b.torus((.17, 0, .50), .29, .045, 'darkleather', (0, 8, 0), 24); b.box((-.10, -.10, .43), (.16, .2, .17), 'gold', ch=.03)
@ic('move')
def _(b): boot(b)
@ic('speed')
def _(b):
    boot(b)
    for i in range(6):
        t = i / 5; a = D(150 - t * 62); L = .62 + .40 * math.sin(t * 2.6); b.tube([(.36, -.30, .62 + t * .30), (.36 - math.cos(a) * L * .55 + .05, -.36, .62 + t * .30 + math.sin(a) * L * .45), (.36 - math.cos(a) * L, -.33, .62 + t * .3 + math.sin(a) * L)], [.05, .11, .02], 'bone', 10, sx=1, sy=.35)
@ic('attack')
def _(b):
    for q, y in ((1, 0), (-1, .14)):
        with b.at((-q * .55, y, -.55), (0, q * 42, 0)): sword(b, .13, 1.7, 'leather' if q > 0 else 'wax', 'gem' if q > 0 else 'gemblue')
@ic('sword', rot=36)
def _(b): sword(b, .17, 1.8, 'wax')
@ic('stop')
def _(b):  # a steel gauntlet, palm raised
    b.lathe((0, 0, -.95), [(.52, 0), (.55, .03), (.36, .42), (.34, .52)], 'steel', 28, sy=.75); b.torus((0, 0, -.92), .54, .035, 'gold', seg=28); b.box((0, 0, -.42), (.74, .26, .72), 'steel', ch=.09)
    for i in range(3): b.box((0, -.13, -.36 + i * .2), (.70 - i * .02, .07, .17), 'steel', ch=.03)
    for i, x in enumerate((-.29, -.10, .10, .29)):
        L = (.27, .31, .29, .23)[i]; z = .28
        for j in range(3): b.box((x + (i - 1.5) * .028 * j, -.01, z), (.165 - j * .012, .20 - j * .02, L * (1, .85, .75)[j]), 'steel', ch=.045); b.rod((x - .07 + (i - 1.5) * .028 * j, -.10, z), (x + .07 + (i - 1.5) * .028 * j, -.10, z), .026, 'brass', seg=8); z += L * (1, .85, .75)[j] + .012
    for j, (x, z, a) in enumerate(((.45, -.22, 42), (.62, -.01, 26), (.71, .19, 14))): b.box((x, -.05, z), (.18 - j * .015, .2, .25), 'steel', rot=(0, a, 0), ch=.045, center=True)
def heater(b, w, h, mat, rim='steel'):
    def fn(u, v): x = (u - .5) * 2; wd = w * (1 if v < .42 else math.cos((v - .42) / .58 * math.pi / 2) ** .72); return (x * wd, -.05 + .20 * x * x, h - v * 2 * h)
    b.surf(fn, 24, 32, mat); b.surf(lambda u, v: Vector(fn(1 - u, v)) + Vector((0, .05, 0)), 24, 32, 'wood'); e = [Vector(fn(0, i / 32)) for i in range(33)] + [Vector(fn(1, i / 32)) for i in range(31, -1, -1)] + [Vector(fn(i / 10, 0)) for i in range(9, -1, -1)]; b.tube(e, .055, rim, 10); return fn
@ic('shield')
def _(b):
    fn = heater(b, .80, 1.0, 'team', 'gold'); b.surf(lambda u, v: Vector(fn(.44 + .12 * u, v * .985)) + Vector((0, -.03, 0)), 4, 30, 'gold'); b.surf(lambda u, v: Vector(fn(u, .27 + .11 * v)) + Vector((0, -.032, 0)), 24, 4, 'gold'); b.ball((0, -.09, .36), .17, 'gold', 20, 12); b.ball((0, -.24, .36), .08, 'gem', 14, 10)
@ic('hold')
def _(b):  # a tall shield planted in the earth
    b.blob((0, .05, -1.05), (1.0, .5, .20), 'dirt', .3, 2, 30, 14, False); f = lambda u, v: ((u - .5) * 1.35, -.30 + .30 * (2 * u - 1) ** 2, 1.0 - 2.0 * v + .10 * (1 - (2 * u - 1) ** 2) * (1 - v)); b.surf(f, 20, 20, 'plank'); b.surf(lambda u, v: Vector(f(1 - u, v)) + Vector((0, .06, 0)), 20, 20, 'wood')
    for v in (.02, .5, .97): b.tube([Vector(f(i / 14, v)) + Vector((0, -.03, 0)) for i in range(15)], .055, 'iron', 8, sx=1)
    for u in (0, 1, .5): b.tube([Vector(f(u, i / 10)) + Vector((0, -.03, 0)) for i in range(11)], .05, 'iron', 8)
    b.ball((0, -.36, .02), (.25, .20, .25), 'steel', 22, 14); [b.ball(Vector(f(u, v)) + Vector((0, -.07, 0)), .04, 'brass', 10, 8) for u in (.12, .3, .7, .88) for v in (.02, .5, .97)]
@ic('form')
def _(b):  # pawns drawn up in a wedge
    for x, y, m in ((0, -.62, 'gold'), (-.55, .0, 'bone'), (.55, .0, 'bone'), (-1.05, .62, 'bone'), (0, .62, 'bone'), (1.05, .62, 'bone')): b.lathe((x, y, 0), [(.30, 0), (.31, .07), (.25, .13), (.20, .17), (.12, .36), (.10, .58), (.20, .63), (.20, .67), (.10, .70)], m, 24); b.ball((x, y, .83), .18, m, 18, 12)
def handle(b, L, r=.055, mat='wood'): b.tube([(0, 0, 0), (.015, 0, L * .3), (-.01, 0, L * .7), (0, 0, L)], [r * 1.15, r, r * .95, r * 1.05], mat, 12, sx=.8, sy=1.15)
@ic('hammer', rot=-36)
def _(b): handle(b, 1.75, .07); b.box((0, 0, 1.45), (.95, .34, .36), 'iron', ch=.06); b.box((-.56, 0, 1.40), (.18, .42, .46), 'steel', ch=.05); b.box((.52, 0, 1.45), (.22, .30, .34), 'steel', ch=.03, taper=.6); b.box((0, 0, 1.40), (.22, .38, .46), 'brass', ch=.02); b.torus((0, 0, .1), .075, .02, 'brass')
@ic('axe', rot=30)
def _(b):
    handle(b, 1.95, .065); P(b, [(-.16, 1.42), (.10, 1.42), (.34, 1.28), (.66, 1.05), (.80, 1.30), (.84, 1.58), (.80, 1.86), (.66, 2.04), (.34, 1.84), (.10, 1.76), (-.16, 1.76)], .11, 'steel'); b.add([(x, y, z) for x, z in ((.66, 1.05), (.84, 1.30), (.90, 1.58), (.84, 1.86), (.66, 2.04)) for y in (-.05, .05)], [[i * 2, i * 2 + 2, i * 2 + 3, i * 2 + 1] for i in range(4)], 'steel'); b.box((0, 0, 1.40), (.26, .22, .38), 'iron', ch=.03); b.torus((0, 0, .12), .07, .02, 'leather')
@ic('pick', rot=34)
def _(b): handle(b, 1.95, .065); b.tube([(-.98, 0, 1.38), (-.5, 0, 1.70), (0, 0, 1.80), (.5, 0, 1.70), (.98, 0, 1.38)], [.015, .085, .13, .085, .015], 'steel', 8, sx=1, sy=1, smooth=False); b.box((0, 0, 1.62), (.28, .28, .34), 'iron', ch=.04)
@ic('shovel', rot=38)
def _(b): handle(b, 1.7, .06); b.box((0, 0, 1.62), (.42, .12, .12), 'wood', ch=.04); b.surf(lambda u, v: ((u - .5) * .74 * (1 if v < .55 else math.cos((v - .55) / .45 * math.pi / 2) ** .6), .10 - .16 * (2 * u - 1) ** 2, .10 - .95 * v), 16, 16, 'steel'); b.surf(lambda u, v: ((.5 - u) * .74 * (1 if v < .55 else math.cos((v - .55) / .45 * math.pi / 2) ** .6), .13 - .16 * (2 * u - 1) ** 2, .10 - .95 * v), 16, 16, 'steel'); b.cyl((0, .02, -.25), .085, .55, 'iron', .07)
@ic('build')
def _(b):
    for x, z in ((-.55, 0), (.35, 0), (-.1, .40)): b.box((x, 0, z), (.84, .55, .37), 'cut', ch=.045, jit=.2); z < .1 or b.box((x, 0, z - .03), (1.2, .5, .04), 'plaster')
    with b.at((.62, -.30, .72), (0, 32, 0), .62): handle(b, 1.75, .08); b.box((0, 0, 1.40), (1.0, .40, .44), 'iron', ch=.06); b.box((0, 0, 1.36), (.24, .44, .52), 'brass', ch=.02)
@ic('repair')
def _(b):
    b.box((0, .1, -.62), (2.0, .62, .17), 'plank', rot=(0, 0, 0), ch=.03); b.box((.3, .02, -.45), (1.2, .5, .14), 'fresh', rot=(0, 0, 14), ch=.03); [(b.cyl((x, -.12, -.36), .028, h, 'steel', seg=8), b.cyl((x, -.12, -.36 + h), .07, .03, 'steel', seg=12)) for x, h in ((-.10, .16), (.15, .30), (.62, .1))]
    with b.at((-.62, -.05, -.30), (0, 30, 0)): handle(b, 1.35, .075); b.cyl((0, 0, 0), .001, .001, 'wood'); b.box((0, 0, 1.05), (.92, .46, .48), 'wood', ch=.07); [b.box((q * .34, 0, 1.03), (.09, .50, .52), 'iron', ch=.02) for q in (-1, 1)]
@ic('gather')
def _(b):  # a wicker basket of crops
    for i in range(9): r = .56 + .20 * i / 8; b.torus((0, 0, .06 + i * .10), r, .058, 'straw' if i % 2 else 'fresh', seg=36, sec=8)
    [b.rod((math.cos(a) * .55, math.sin(a) * .55, 0), (math.cos(a) * .80, math.sin(a) * .80, .95), .035, 'plank', seg=6) for a in [i * TAU / 18 for i in range(18)]]; b.torus((0, 0, .95), .79, .075, 'fresh', seg=36); b.tube([(x, 0, z) for x, z in arcpts(0, .95, .78, 180, 0, 16)], .05, 'plank', 10)
    [b.ball((x, y, z), .25, m, 18, 12) for x, y, z, m in ((-.38, -.25, 1.0, 'apple'), (.12, -.42, 1.0, 'apple'), (.42, .05, 1.02, 'cheese'), (-.05, .1, 1.15, 'apple'), (-.42, .25, 1.05, 'oakleaf'), (.2, .4, 1.05, 'apple'))]
@ic('unload')
def _(b):
    b.crate((-.25, .1, -.7), 1.25, 0)
    with b.at((.42, -.72, -.05)): P(b, [(-.62, -.17), (.12, -.17), (.12, -.44), (.72, 0), (.12, .44), (.12, .17), (-.62, .17)], .20, 'gold')
@ic('range_')
def _(b):
    with b.at((-1.05, 0, 0), (0, 90, 0)): arrow(b, 1.75, 'redteam', .045, 1.5)
@ic('patrol')
def _(b):  # a lantern on its hook
    b.lathe((0, 0, 0), [(.46, 0), (.50, .04), (.50, .13), (.40, .18)], 'iron', 6, smooth=False); b.lathe((0, 0, 1.0), [(.52, 0), (.50, .06), (.22, .34), (.12, .40)], 'iron', 6, smooth=False); [b.rod((math.cos(a) * .42, math.sin(a) * .42, .12), (math.cos(a) * .42, math.sin(a) * .42, 1.03), .045, 'brass', seg=8) for a in [i * TAU / 6 for i in range(6)]]
    b.cyl((0, 0, .16), .30, .84, 'glow', seg=18); flame(b, (0, -.36, .22), .42, True); b.torus((0, 0, 1.55), .20, .04, 'iron', (90, 0, 0), 20)
# ------------------------------------------------------------------ goods
@ic('coin')
def _(b):
    b.lathe((0, 0, 0), [(.96, -.09), (1.0, -.06), (1.0, .06), (.96, .09), (.84, .09), (.80, .05), (.001, .05)], 'gold', 64, rot=(90, 0, 0)); b.torus((0, -.06, 0), .74, .018, 'gold', (90, 0, 0), 56)
    P(b, [(-.46, -.34), (.46, -.34), (.58, .30), (.27, .02), (0, .46), (-.27, .02), (-.58, .30)], .11, 'gold', (0, -.07, 0)); [b.ball((x, -.10, z), .07, 'gold', 12, 8) for x, z in ((-.58, .34), (0, .5), (.58, .34))]; b.box((0, -.13, -.30), (.80, .05, .09), 'brass')
@ic('coins', 'gold')
def _(b): stack(b, -.42, .15, 9); stack(b, .30, .28, 6); stack(b, .02, -.38, 4); coinp(b, (.66, -.42, .30), .3, (68, 0, 25)); coinp(b, (-.55, -.62, .05), .3); coinp(b, (.42, -.78, .05), .3)
def bar(b, p, rot, mat, k=1.0):
    with b.at(p, rot, k): b.box((0, 0, 0), (1.15, .46, .30), mat, ch=.045, taper=.84, taper_y=.66); b.box((0, 0, .285), (.46, .12, .03), mat, ch=.01)
@ic('ingot', 'iron')
def _(b): [bar(b, (0, y, 0), 0, 'steel') for y in (-.50, 0, .50)]; [bar(b, (.04, y, .31), 4, 'steel') for y in (-.25, .25)]; bar(b, (0, 0, .62), 28, 'iron')
@ic('stone')
def _(b): [b.blob(p, r, 'rock', .30, 1.2, 40, 26, False) for p, r in (((-.45, 0, .32), (.55, .45, .42)), ((.42, -.05, .28), (.52, .45, .36)), ((.0, .05, .78), (.46, .40, .34)), ((.05, -.5, .14), (.26, .22, .18)))]; b.box((.52, -.28, .0), (.5, .42, .36), 'cut', rot=(0, 0, 20), ch=.05)
@ic('wood')
def _(b):
    for x, z in ((-.52, .26), (0, .26), (.52, .26), (-.26, .71), (.26, .71), (0, 1.16)):
        with b.at((x, 0, z), (90, 0, 0)): b.lathe((0, 0, -.75), [(.255, 0), (.262, .3), (.25, .9), (.258, 1.5)], 'bark', 18); b.cyl((0, 0, .74), .225, .03, 'cutwood', seg=22); [b.torus((0, 0, .775), r, .010, 'crust', seg=22) for r in (.07, .13, .19)]
@ic('food')
def _(b):
    st = len(b.f); b.ball((-.1, .1, .36), (.95, .52, .40), 'crust', 32, 18); organic(b, st, .02, 2)
    for x in (-.62, -.22, .18, .56): b.tube([(x - .06, -.28, .52), (x, -.05, .765 - .25 * (x + .1) ** 2), (x + .1, .22, .70 - .2 * (x + .1) ** 2)], [.02, .07, .02], 'crumb', 10, sx=1, sy=.5)
    with b.at((.42, -.62, 0), (0, 0, 24)): b.add([(-.55, -.3, 0), (.50, 0, 0), (-.55, .3, 0), (-.55, -.3, .42), (.50, 0, .42), (-.55, .3, .42)], [[0, 1, 4, 3], [1, 2, 5, 4], [3, 4, 5], [2, 1, 0]], 'cheese'); b.add([(-.56, -.3, 0), (-.56, .3, 0), (-.56, .3, .42), (-.56, -.3, .42)], [[3, 2, 1, 0]], 'rind'); [b.ball(p, r, 'rind', 10, 8) for p, r in (((-.2, -.205, .24), .075), ((.12, -.115, .14), .05), ((-.38, -.255, .12), .05), ((-.1, .02, .42), .06), ((-.35, -.05, .42), .075))]
@ic('meat', rot=48)
def _(b):
    st = len(b.f); b.tube([(0, 0, -.75), (0, 0, -.45), (.02, 0, 0), (0, 0, .35), (0, 0, .62)], [.30, .52, .46, .24, .13], 'roast', 24); organic(b, st, .02, 4); b.cyl((0, 0, .5), .085, .62, 'bone', .075, 14); [b.ball((x, 0, 1.15), .125, 'bone', 14, 10) for x in (-.09, .09)]; b.torus((0, 0, .60), .13, .035, 'roast')
@ic('apple')
def _(b): b.lathe((0, 0, 0), [(.001, .10), (.20, .02), (.45, .06), (.70, .34), (.78, .70), (.70, 1.02), (.45, 1.22), (.22, 1.22), (.06, 1.08), (.001, 1.02)], 'apple', 36); b.tube([(0, 0, 1.02), (.03, 0, 1.3), (.12, 0, 1.52)], [.035, .03, .045], 'bark', 8); leafy(b, (.10, -.02, 1.34), .62, 62)
def leafy(b, p, L, a, mat='oakleaf', w=.24):
    with b.at(p, (0, a, 0)): b.surf(lambda u, v: ((u - .5) * 2 * w * math.sin(math.pi * v ** .8), -.05 * math.cos((u - .5) * 3) * 2 + .1 * v * v, L * v), 8, 14, mat); b.surf(lambda u, v: ((.5 - u) * 2 * w * math.sin(math.pi * v ** .8), .01 - .05 * math.cos((u - .5) * 3) * 2 + .1 * v * v, L * v), 8, 14, mat); b.tube([(0, -.11, .02), (0, -.06, L * .5), (0, .0, L * .96)], [.018, .014, .004], 'leaf2', 6)
def ear(b, p, a, k=1.0):
    with b.at(p, (0, a, 0), k):
        b.tube([(0, 0, -.9), (0, 0, .2)], .02, 'straw', 6)
        for i in range(8):
            for q in (0, 90, 180, 270):
                with b.at((0, 0, .1 + i * .10 + (.05 if q % 180 else 0)), (0, 0, q)): b.ball((.075, 0, 0), (.05, .055, .105), 'wheat', 10, 8, rot=(0, 24, 0)); b.rod((.09, 0, .06), (.18, 0, .38), .006, 'straw', .002, 4)
        b.ball((0, 0, .96), (.05, .05, .11), 'wheat', 8, 6)
@ic('wheat')
def _(b):
    for i in range(9): t = (i - 4) / 4; ear(b, (t * .30, (.10, -.10)[i % 2], .30 - abs(t) * .12), t * 26, .95)
    b.lathe((0, 0, -.62), [(.40, -.35), (.24, 0), (.22, .18), (.30, .5)], 'straw', 20, sy=.7); b.torus((0, 0, -.52), .235, .05, 'redteam', seg=24)
@ic('health')
def _(b): b.lathe((0, 0, 0), [(.30, 0), (.62, .10), (.74, .42), (.62, .76), (.30, .96), (.21, 1.04)], 'potion', 36); b.lathe((0, 0, 1.02), [(.21, 0), (.20, .30), (.29, .33), (.29, .40), (.20, .42)], 'glassy', 28); b.lathe((0, 0, 1.40), [(.17, 0), (.20, .24), (.16, .27)], 'cutwood', 18); b.torus((0, 0, 1.06), .22, .04, 'gold', seg=24); b.torus((0, 0, .02), .34, .05, 'gold', seg=28); b.ball((-.34, -.58, .60), (.10, .03, .16), 'glassy', 12, 8)
@ic('heart')
def _(b):
    f = lambda t: (16 * math.sin(t) ** 3 / 17, (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 17)
    for m, q, sy in (('gem', .84, .42),): b.surf(lambda u, v: (f(u * TAU)[0] * q * math.sin(v * math.pi), -math.cos(v * math.pi) * sy, f(u * TAU)[1] * q * math.sin(v * math.pi)), 60, 24, m)
    b.tube([(f(i / 60 * TAU)[0] * .92, 0, f(i / 60 * TAU)[1] * .92) for i in range(61)], .10, 'gold', 12)
@ic('crown')
def _(b): crown_(b)
@ic('royal')
def _(b):
    st = len(b.f); b.ball((0, 0, -.42), (1.05, .95, .30), 'wax', 32, 16); [b.ball((x, y, -.42), .20, 'wax', 14, 10) for x in (-.85, .85) for y in (-.75, .75)]; organic(b, st, .03, 3); [b.ball((x, y, -.42), .13, 'gold', 12, 8) for x in (-1.0, 1.0) for y in (-.9, .9)]; crown_(b, .88, 'enamel')
# ------------------------------------------------------------------ arms
@ic('defence')
def _(b):
    b.lathe((0, 0, 0), [(1.0, 0), (.80, .10), (.45, .17), (.30, .19)], 'plank', 40, rot=(90, 0, 0)); b.torus((0, 0, 0), 1.0, .07, 'iron', (90, 0, 0), 48); b.lathe((0, -.16, 0), [(.34, 0), (.34, .05), (.24, .10), (.20, .22), (.001, .30)], 'steel', 28, rot=(90, 0, 0))
    for i in range(4):
        with b.at((0, 0, 0), (0, 45 + 90 * i, 0)): b.beam((0, -.20, .30), (0, -.05, .97), .15, 'iron', h=.05); b.ball((0, -.17, .60), .05, 'brass', 10, 8)
        with b.at((0, 0, 0), (0, 90 * i, 0)): b.ball((0, -.05, .99), .07, 'brass', 12, 8)
@ic('military')
def _(b): b.M = b.M @ Matrix.Translation((0, 0, -1.65)); units.helm(b, 'sallet', 'steel', 'gold', None); units.plume(b, 'redteam', 1.84, 1.0)
@ic('blades')
def _(b):
    with b.at((0, .1, .1), (90, 0, 0)): b.cyl((0, 0, -.15), .72, .30, 'cut2', seg=40); b.cyl((0, 0, -.2), .10, .42, 'iron', seg=12)
    for q in (-1, 1): b.beam((q * .75, .1 + 0, -1.0), (q * .12, .1, .12), .14, 'wood')
    b.box((0, .1, -1.05), (1.9, .55, .13), 'wood')
    with b.at((-.95, -.28, .28), (0, 66, 0), .92): sword(b, .14, 1.6)
@ic('bow', rot=-18)
def _(b):
    pts = [(.62 * math.cos(t * 1.25) - .30 + (.10 * max(0, abs(t) - .86) * 6), 0, 1.15 * math.sin(t * 1.25) / math.sin(1.25)) for t in [i / 14 - 1 for i in range(29)]]; b.tube(pts, [lerp(.028, .085, 1 - abs(i / 14 - 1) ** 1.6) for i in range(29)], 'wood', 12); b.rod(pts[0], pts[-1], .012, 'bone', seg=6); b.cyl((.32, 0, -.17), .098, .34, 'wax', seg=14); [b.ball(p, .05, 'gold', 10, 8) for p in (pts[0], pts[-1])]
    with b.at((-.92, -.02, 0), (0, 90, 0)): arrow(b, 1.55, 'redteam', .032, 1.15)
@ic('arrows')
def _(b):
    b.lathe((0, 0, -1.0), [(.27, 0), (.30, .04), (.38, 1.25), (.40, 1.30)], 'leather', 24, sy=.8); [b.torus((0, 0, z), r, .035, 'gold', None, 24) for z, r in ((-.94, .28), (.25, .37), (-.35, .33))]
    for i, (x, y, a) in enumerate(((-.22, 0, -9), (-.08, -.12, -3), (.10, .05, 4), (.22, -.06, 11), (0, .14, 0))):
        with b.at((x, y, .15), (0, a, 0)): b.cyl((0, 0, 0), .025, .95, 'fresh', seg=8); [P(b, [(.02, .42), (.17, .50), (.17, .86), (.02, .95)], .014, ('redteam', 'bone', 'team')[i % 3], (0, 0, 0), (0, 0, q)) for q in (0, 120, 240)]
@ic('fletching', rot=38)
def _(b):
    b.tube([(0, 0, -1.05), (0, 0, -.3), (.03, 0, .5), (.10, 0, 1.1)], [.05, .042, .03, .006], 'bone', 10)
    for q in (-1, 1): b.surf(lambda u, v: (.03 * v + q * u * (.34 * math.sin(math.pi * min(1, .12 + v * .9)) ** .6), -.03 - .07 * math.sin(u * 2.2) + .02 * math.sin(v * 90 + u * 14), -.45 + 1.55 * v - .20 * (1 - u) * .2 + u * .16), 10, 90, 'redteam' if q > 0 else 'bone')
@ic('spear', rot=40)
def _(b): handle(b, 1.7, .055); b.lathe((0, 0, 1.45), [(.085, 0), (.10, .05), (.06, .38)], 'iron', 14); blade(b, 1.80, 2.75, .20, .07, .62); b.torus((0, 0, 1.52), .10, .035, 'gold'); [b.tube([(0, 0, 1.42), (math.cos(a) * .16, math.sin(a) * .16, 1.30), (math.cos(a) * .17, math.sin(a) * .17, .98)], [.03, .05, .02], 'redteam', 8) for a in [i * TAU / 8 for i in range(8)]]
@ic('bolt', rot=42)
def _(b):  # a crossbow
    b.box((0, 0, -1.05), (.20, .24, 1.95), 'wood', ch=.05); b.box((0, .04, -1.10), (.24, .36, .5), 'wood', ch=.07); b.tube([(-.95, 0, .35), (-.55, 0, .68), (0, 0, .80), (.55, 0, .68), (.95, 0, .35)], [.035, .065, .09, .065, .035], 'steel', 10); b.tube([(-.95, 0, .35), (0, -.14, .02), (.95, 0, .35)], .014, 'bone', 6); b.box((0, 0, .68), (.30, .30, .22), 'iron', ch=.03); b.torus((0, 0, 1.08), .17, .035, 'iron', (90, 0, 0), 20)
    b.box((0, -.13, -.18), (.13, .10, .22), 'brass'); b.rod((0, -.15, .0), (0, -.15, .92), .03, 'fresh'); blade(b, .9, 1.16, .08, .05, .2)
@ic('burst', rot=35)
def _(b):  # a flanged mace
    handle(b, 1.35, .065, 'darkleather'); b.lathe((0, 0, 1.2), [(.10, 0), (.13, .06), (.10, .75), (.12, .82), (.05, .95), (.001, 1.02)], 'iron', 18); b.ball((0, 0, 0), .10, 'gold', 14, 10); b.torus((0, 0, 1.18), .11, .04, 'gold')
    for i in range(8):
        with b.at((0, 0, 1.28), i * 45): P(b, [(.08, 0), (.30, .12), (.46, .34), (.30, .58), (.08, .68)], .06, 'steel')
@ic('plate')
def _(b):
    def fn(u, v): a = math.pi * (1 + u); z = 1.0 - 1.75 * v; w = lerp(.62, .70, min(1, v * 3)) if v < .33 else lerp(.70, .47, (v - .33) / .45) if v < .78 else lerp(.47, .60, (v - .78) / .22); return (math.cos(a) * w, math.sin(a) * (w * .62 + .10 * math.exp(-((v - .42) / .22) ** 2)) - .10 * max(0, math.sin(a) * -1) ** 10 * math.sin(math.pi * v), z - .28 * max(0, -math.sin(a)) ** 3 * (1 - min(1, v * 6)))
    b.surf(fn, 44, 40, 'steel'); b.surf(lambda u, v: Vector(fn(1 - u, v)) * .97, 30, 20, 'iron'); [b.tube([fn(i / 30, v) for i in range(31)], .035, 'gold', 8) for v in (0, .79, 1)]; b.tube([Vector(fn(.5, i / 20)) + Vector((0, -.02, 0)) for i in range(16)], .025, 'steel', 8)
    for q in (-1, 1):
        for i in range(4): b.ball((q * (.66 + i * .05), -.02, .92 - i * .16), (.32 - i * .02, .36, .20), 'steel', 22, 12, rot=(0, q * (18 + i * 14), 0), z0=-.1)
        b.ball((q * .62, -.36, .80), .06, 'gold', 12, 8)
@ic('bomb')
def _(b): b.ball((0, 0, 0), .82, 'black', 40, 26); b.lathe((.30, -.10, .66), [(.24, 0), (.24, .20), (.18, .22)], 'iron', 20, rot=(0, 24, 0)); b.tube([(.40, -.1, .85), (.50, -.12, 1.08), (.70, -.12, 1.16), (.86, -.12, 1.32)], .045, 'rope', 8); flame(b, (.88, -.14, 1.26), .30); [b.torus((0, 0, 0), .825, .03, 'iron', r, 48) for r in ((90, 0, 0), (0, 0, 0))]
@ic('barrage')
def _(b):
    for x, z, k in ((-.55, .55, .42), (.35, .85, .34), (.55, -.15, .52), (-.35, -.55, .36)):
        b.ball((x, 0, z), k * .72, 'black', 28, 18)
        for q in (-.35, 0, .35): b.tube([(x + k * .35 + q * k * .4, .06, z + k * .35 - q * k * .4), (x + k * 1.0 + q * k * .3, .1, z + k * .95 - q * k * .3), (x + k * (1.75 - abs(q)), .12, z + k * (1.65 - abs(q)))], [k * .42, k * .28, .01], 'fire' if q else 'flamein', 12)
@ic('flame')
def _(b):  # a torch
    with b.at((.16, 0, -1.25), (0, -10, 0)): b.tube([(0, 0, 0), (0, 0, 1.25)], [.075, .12], 'wood', 12); b.lathe((0, 0, 1.08), [(.13, 0), (.25, .12), (.27, .42), (.20, .46)], 'iron', 18); [b.torus((0, 0, z), .25, .03, 'brass', seg=20) for z in (1.22, 1.46)]
    flame(b, (-.08, 0, .16), .95)
@ic('fire')
def _(b):
    b.lathe((0, 0, -.35), [(.20, 0), (.55, .10), (.80, .38), (.86, .42), (.78, .44), (.50, .22)], 'iron', 32); b.torus((0, 0, .06), .85, .05, 'brass', seg=36); [b.tube([(math.cos(a) * .3, math.sin(a) * .3, -.3), (math.cos(a) * .62, math.sin(a) * .62, -.7), (math.cos(a) * .72, math.sin(a) * .72, -1.05)], [.06, .05, .07], 'iron', 8) for a in (D(-90), D(30), D(150))]
    [b.rod((math.cos(a) * .6, math.sin(a) * .5, .02), (-math.cos(a) * .2, -math.sin(a) * .2, .30), .09, 'char') for a in [i * TAU / 6 for i in range(6)]]; flame(b, (0, 0, .05), .98)
@ic('wildfire')
def _(b):
    b.lathe((0, 0, -.9), [(.32, 0), (.62, .16), (.72, .48), (.60, .82), (.28, 1.02), (.24, 1.16), (.34, 1.20), (.34, 1.28), (.24, 1.30)], 'gemgreen', 36); b.torus((0, 0, .12), .27, .055, 'rope', seg=22); b.tube([(.2, -.3, .1), (.36, -.55, -.1), (.34, -.66, -.35)], [.04, .04, .02], 'rope', 8); P(b, arcpts(0, -.45, .26, 0, 324, 4), .06, 'gold', (0, -.70, 0)); flame(b, (0, 0, .30), .72)
@ic('gunpowder')
def _(b):
    b.barrel((0, 0, 0), .66, 1.45); [b.torus((0, 0, z), .655, .045, 'iron', seg=30) for z in (.30, 1.12)]; b.blob((0, 0, 1.42), (.50, .50, .16), 'char', .2, 4, 24, 12, False); b.tube([(.1, -.1, 1.5), (.35, -.35, 1.78), (.70, -.45, 1.70)], .04, 'rope', 8); flame(b, (.74, -.46, 1.66), .30); P(b, [(-.24, -.24), (.24, -.24), (.24, .24), (-.24, .24)], .05, 'wax', (0, -.66, .72), (0, 45, 0))
@ic('ballistics')
def _(b):  # a gunner's brass quadrant and shot
    P(b, [(0, 0)] + arcpts(0, 0, 1.5, -90, 0, 18), .10, 'brass', (-.75, 0, .75)); P(b, [(.18, -.18)] + arcpts(0, 0, 1.12, -78, -12, 14), .14, 'parchment', (-.75, 0, .75)); [b.box((-.75 + math.cos(D(a)) * 1.3, -.06, .75 + math.sin(D(a)) * 1.3), (.03, .04, .22), 'ink', rot=(0, -a - 90, 0), center=True) for a in range(-84, 0, 12)]; b.rod((-.70, -.10, .70), (.0, -.12, -.75), .02, 'steel'); b.ball((.0, -.12, -.78), .10, 'steel', 14, 10); b.ball((-.72, -.08, .72), .08, 'gold', 14, 10); [b.ball(p, .29, 'black', 24, 16) for p in ((.45, -.35, -.62), (.90, -.1, -.62), (.68, -.25, -.18))]
@ic('target')
def _(b):
    for r, m, y in ((1.0, 'straw', .12), (.94, 'bone', 0), (.72, 'redteam', -.03), (.48, 'bone', -.06), (.24, 'gold', -.09)): b.lathe((0, y, .2), [(r, -.08), (r, .05), (.001, .05)], m, 44, rot=(90, 0, 0))
    [b.beam((q * .45, .2, .3), (q * .85, .25, -1.2), .13, 'wood') for q in (-1, 1)]
    with b.at((.05, -.95, .52), (-112, 0, -14)): b.cyl((0, 0, 0), .03, .95, 'fresh', seg=8); [P(b, [(.03, .02), (.17, -.02), (.17, .30), (.03, .42)], .014, 'team', (0, 0, 0), (0, 0, q)) for q in (30, 150, 270)]
# ------------------------------------------------------------------ craft, trade and learning
@ic('scales')
def _(b):
    b.lathe((0, 0, -1.1), [(.55, 0), (.55, .07), (.40, .14), (.12, .22), (.07, .5), (.085, .9), (.06, 1.9), (.10, 2.0)], 'gold', 28); b.tube([(-1.0, 0, .72), (-.5, 0, .84), (0, 0, .80), (.5, 0, .84), (1.0, 0, .72)], [.03, .05, .07, .05, .03], 'gold', 10); b.ball((0, 0, 1.0), .12, 'gem', 14, 10)
    for q, z in ((-1, -.30), (1, -.30)):
        [b.rod((q, 0, .72), (q + math.cos(a) * .40, math.sin(a) * .40, z), .014, 'brass', seg=5) for a in (D(90), D(210), D(330))]; b.lathe((q, 0, z - .16), [(.06, 0), (.28, .04), (.43, .16), (.40, .16)], 'gold', 28)
    [coinp(b, (-1 + x, y, -.26 + z), .17, (0, 0, 0), .06, False) for x, y, z in ((0, 0, 0), (.1, -.1, .05), (-.1, 0, .06), (0, 0, .12))]; b.sack((1, 0, -.42), .24, 0, 'linen')
@ic('scroll')
def _(b):
    b.surf(lambda u, v: ((u - .5) * 1.35, -.10 * math.sin(v * math.pi) - .02 * math.sin(u * 9), .72 - 1.5 * v), 16, 20, 'page'); b.surf(lambda u, v: ((.5 - u) * 1.35, .02 - .10 * math.sin(v * math.pi), .72 - 1.5 * v), 16, 20, 'page')
    for z in (.80, -.86): b.rod((-.72, 0, z), (.72, 0, z), .17, 'parchment', seg=22); b.rod((-.95, 0, z), (.95, 0, z), .06, 'wood', seg=12); [b.ball((q * .98, 0, z), .12, 'gold', 14, 10) for q in (-1, 1)]
    [b.box((-.08 + (.12 if i == 5 else 0) * -1, -.12, .48 - i * .16), (.92 - (.3 if i == 5 else (i % 3) * .08), .015, .045), 'ink', ch=0) for i in range(6)]; b.blob((.42, -.16, -.50), (.22, .07, .22), 'wax', .15, 2, 24, 14, False); b.ball((.42, -.22, -.50), (.10, .03, .10), 'wax', 12, 8); b.surf(lambda u, v: (.36 + u * .12, -.13, -.62 - v * .34), 2, 4, 'wax')
@ic('leaf')
def _(b):  # oak leaves and an acorn
    for a, p, k in ((-34, (-.10, .05, -.45), 1.0), (30, (.05, .0, -.45), 1.05)):
        with b.at(p, (0, a, 0), k):
            w = lambda v: .16 + .34 * math.sin(math.pi * min(1, .08 + v * .92)) * (1 + .38 * math.sin(v * 24)); [b.surf(lambda u, v: (s * (u - .5) * 2 * w(v), -.04 - .10 * abs(u - .5) + (.02 if s < 0 else 0), 1.45 * v), 10, 48, 'oakleaf') for s in (1, -1)]; b.tube([(0, -.05, -.25), (0, -.06, .6), (0, -.05, 1.35)], [.035, .028, .006], 'leaf2', 8); [b.rod((0, -.06, .25 + i * .26), (q * .32, -.07, .42 + i * .26), .014, 'leaf2', .004, 5) for i in range(4) for q in (-1, 1)]
    for x, a in ((-.16, -14), (.24, 16)):
        with b.at((x, -.25, -.45), (0, a + 180, 0)): b.lathe((0, 0, .1), [(.20, 0), (.21, .2), (.14, .42), (.02, .54)], 'crust', 20); b.ball((0, 0, .10), (.25, .25, .18), 'bark', 18, 10, z1=.5); b.rod((0, 0, -.05), (0, 0, -.22), .03, 'bark')
@ic('anvil')
def _(b):
    b.lathe((0, 0, -1.25), [(.62, 0), (.60, .5)], 'bark', 22); b.cyl((0, 0, -.76), .58, .02, 'cutwood', seg=22); b.box((0, 0, -.74), (1.05, .62, .18), 'iron', ch=.04); b.box((0, 0, -.58), (.62, .42, .40), 'iron', ch=.05, taper=.85); b.box((.08, 0, -.22), (1.35, .58, .40), 'iron', ch=.05); b.tube([(-.55, 0, -.04), (-.95, 0, .0), (-1.35, 0, .08)], [.20, .14, .02], 'iron', 16); b.box((.08, 0, .175), (1.30, .54, .03), 'steel', ch=.01)
    b.box((.0, -.02, .20), (.95, .17, .10), 'fire', rot=(0, 0, 12), ch=.03)
    with b.at((.22, .0, .36), (0, 58, 0), .72): handle(b, 1.5, .07); b.box((0, 0, 0), (.001, .001, .001), 'iron')
    with b.at((.05, 0, .33)): b.box((0, 0, 0), (.36, .40, .52), 'steel', rot=(0, -30, 0), ch=.05)
@ic('furnace')
def _(b):
    b.box((0, 0, -1), (1.7, 1.2, 1.25), 'stone', ch=.04); b.box((0, 0, .25), (1.3, .95, .35), 'cut2', taper=.72, ch=.03); b.box((0, 0, .6), (.72, .56, .85), 'stone2', ch=.03); b.box((0, 0, 1.42), (.86, .70, .14), 'cut', ch=.03); P(b, [(-.45, 0), (.45, 0), (.45, .45)] + arcpts(0, .45, .45, 0, 180, 12) + [(-.45, .45)], .2, 'ink', (0, -.56, -.95)); b.tube([(x, -.68, z - .95) for x, z in [(.52, 0), (.52, .45)] + arcpts(0, .45, .52, 0, 180, 12) + [(-.52, 0)]], .085, 'cut', 8); flame(b, (0, -.74, -.92), .60)
@ic('cross')
def _(b):  # mortar, pestle and herbs
    b.lathe((0, 0, -.8), [(.42, 0), (.46, .06), (.26, .20), (.30, .30), (.68, .62), (.80, 1.08), (.84, 1.14), (.74, 1.15), (.60, .75)], 'bronze', 36); b.torus((0, 0, .02), .74, .04, 'gold', seg=36); b.tube([(.05, 0, .1), (.55, .05, 1.0)], [.17, .09], 'bone', 16); b.ball((.58, .05, 1.06), .14, 'bone', 14, 10); [leafy(b, (x, y, .15), L, a, 'oakleaf', .15) for x, y, L, a in ((-.3, -.2, .9, -28), (-.1, -.3, 1.0, -8), (-.45, .1, .8, -48), (.1, .1, .9, 8))]
    P(b, [(-.08, -.26), (.08, -.26), (.08, -.08), (.26, -.08), (.26, .08), (.08, .08), (.08, .26), (-.08, .26), (-.08, .08), (-.26, .08), (-.26, -.08), (-.08, -.08)], .08, 'wax', (0, -.70, -.12), (12, 0, 0))
@ic('surgery')
def _(b):  # bone saw and knife over linen
    with b.at((-.55, 0, -.75), (0, 40, 0)): b.tube([(0, 0, 0), (0, 0, .55)], [.10, .08], 'wood', 12); b.torus((0, 0, .56), .085, .03, 'gold'); P(b, [(-.10, .58), (.24, .58), (.20, 1.95), (-.10, 1.95)], .05, 'steel'); [P(b, [(.23 - i * .003, .62 + i * .11), (.31 - i * .003, .67 + i * .11), (.23 - i * .003, .72 + i * .11)], .04, 'steel') for i in range(12)]
    with b.at((.55, -.14, -.75), (0, -40, 0)): b.tube([(0, 0, 0), (0, 0, .62)], [.09, .075], 'bone', 12); b.torus((0, 0, .63), .08, .03, 'gold'); P(b, [(-.10, .64), (.12, .64), (.15, 1.35), (.02, 1.85), (-.10, 1.95)], .05, 'steel')
def tome(b, p, rot, w, h, t, mat, clasp=True):
    with b.at(p, rot): b.box((0, 0, 0), (w, h, t), 'page', ch=.01); [b.box((-.02, 0, z), (w + .10, h + .10, .05), mat, ch=.02) for z in (-.04, t)]; b.box((-w / 2 - .04, 0, -.03), (.07, h + .10, t + .1), mat, ch=.03); clasp and [b.box((w / 2 + .03, y, 0), (.05, .10, t), 'gold') for y in (-h * .28, h * .28)]
@ic('book')
def _(b):
    for q in (-1, 1): b.surf(lambda u, v: (q * u * .98, -.08 - .16 * math.sin(math.pi * min(1, u * 1.1)) ** .8 * (1 - u * .5), .66 - 1.32 * v), 18, 8, 'page') if q > 0 else b.surf(lambda u, v: (-(1 - u) * .98, -.08 - .16 * math.sin(math.pi * min(1, (1 - u) * 1.1)) ** .8 * (1 - (1 - u) * .5), .66 - 1.32 * v), 18, 8, 'page'); b.box((q * .50, .04, -.72), (1.04, .10, 1.44), 'wax', ch=.03); b.box((q * .49, -.02, -.66), (.97, .10, 1.32), 'crumb', ch=.02)
    [b.box((q * .52 + (.1 if (i == 6) else 0) * -1, -.225 + (.012 * 0), .46 - i * .145), (.62 - (.2 if i == 6 else 0), .02, .035), 'ink', ch=0, rot=(0, 0, q * 9)) for q in (-1, 1) for i in range(7) if not (q < 0 and i < 2)]; b.box((-.68, -.24, .28), (.22, .02, .26), 'wax', rot=(0, 0, -9)); [b.ball((q * .98, -.03, z), .06, 'gold', 10, 8) for q in (-1, 1) for z in (-.68, .68)]; b.surf(lambda u, v: (-.05 + u * .10, -.10, -.6 - v * .42), 2, 4, 'gold')
@ic('laurel')
def _(b):  # books, ink and quill
    tome(b, (0, 0, -1.0), (0, 0, 8), 1.45, 1.0, .26, 'wax'); tome(b, (.04, 0, -.62), (0, 0, -7), 1.28, .92, .24, 'enamel'); b.lathe((-.28, -.1, -.28), [(.24, 0), (.32, .06), (.32, .24), (.14, .38), (.14, .46), (.19, .48)], 'glassy', 6, smooth=False); b.torus((-.28, -.1, .16), .15, .03, 'gold')
    with b.at((-.26, -.1, .10), (0, 26, 0), .95):
        b.tube([(0, 0, 0), (0, 0, .7), (.06, 0, 1.45)], [.03, .025, .005], 'bone', 8); [b.surf(lambda u, v: (.05 * v + q * u * .26 * math.sin(math.pi * min(1, .1 + v * .9)) ** .6, -.02 - .05 * math.sin(u * 2), .42 + 1.1 * v + u * .14 + .008 * math.sin(v * 80)), 8, 60, 'bone') for q in (-1, 1)]
@ic('telescope')
def _(b):
    [b.beam((0, 0, -.1), (math.cos(a) * .72, math.sin(a) * .72, -1.25), .10, 'wood') for a in (D(-60), D(60), D(180))]; b.ball((0, 0, -.05), .16, 'gold', 16, 10)
    with b.at((0, 0, .10), (0, 62, 0)):
        for z, r, h, m in ((-1.05, .15, .55, 'brass'), (-.52, .20, .75, 'leather'), (.20, .27, .85, 'leather')): b.cyl((0, 0, z), r, h, m, seg=26); [b.torus((0, 0, z + q), r, .04, 'gold', seg=26) for q in (0, h)]
        b.cyl((0, 0, -1.12), .18, .10, 'gold', seg=22); b.cyl((0, 0, 1.055), .23, .02, 'glassy', seg=26)
@ic('eye')
def _(b): b.lathe((0, 0, -1.05), [(.62, 0), (.62, .08), (.42, .18), (.26, .34), (.40, .50), (.46, .56)], 'gold', 30); b.ball((0, 0, .15), .74, 'glassy', 40, 26); b.ball((-.2, -.55, .32), (.24, .10, .2), 'gemblue', 16, 10); [b.tube([(math.cos(a) * .40, math.sin(a) * .40, -.55), (math.cos(a) * .72, math.sin(a) * .72, -.28), (math.cos(a) * .77, math.sin(a) * .77, .02)], [.06, .05, .03], 'gold', 8) for a in [D(30 + i * 60) for i in range(6)]]
@ic('tier')
def _(b): [b.box((0, 0, -1.0 + i * .24), (1.8 - i * .42, 1.2 - i * .28, .24), 'cut', ch=.035) for i in range(3)]; P(b, [(-.22, -.28), (.22, -.28), (.22, .28), (.56, .28), (0, 1.0), (-.56, .28), (-.22, .28)], .26, 'gold')
@ic('masonry')
def _(b):
    [b.box((x, 0, z), (.86, .58, .38), 'cut', ch=.05, jit=.2) for x, z in ((-.62, -.9), (.30, -.9), (-.16, -.50))]
    with b.at((.35, -.35, -.05), (0, 36, 0)): P(b, [(-.36, .02), (.36, .02), (.0, -.85)], .05, 'steel'); b.tube([(0, 0, 0), (0, -.10, .14), (0, 0, .30)], .04, 'iron', 8); b.tube([(0, 0, .30), (0, 0, .85)], [.08, .10], 'wood', 14); b.ball((0, 0, .86), .10, 'brass', 12, 8)
@ic('economy')
def _(b):
    st = len(b.f); b.lathe((0, 0, -.95), [(.45, 0), (.76, .18), (.84, .55), (.66, .95), (.30, 1.22), (.24, 1.32)], 'leather', 36, sy=.88); organic(b, st, .022, 3); b.surf(lambda u, v: (math.cos(u * TAU) * (.24 + v * .28 + .05 * math.sin(u * 50) * v), math.sin(u * TAU) * (.22 + v * .24 + .05 * math.cos(u * 50) * v), .34 + v * .30), 60, 6, 'leather'); b.torus((0, 0, .33), .27, .05, 'gold', seg=26); [b.ball(p, .07, 'gold', 10, 8) for p in ((.12, -.34, .16), (-.10, -.36, .10))]; b.tube([(.05, -.28, .32), (.12, -.33, .16)], .02, 'rope', 6); [coinp(b, p, .27, r) for p, r in (((.78, -.62, -.90), (0, 0, 0)), ((.50, -.86, -.90), (0, 0, 20)), ((.70, -.74, -.80), (14, 8, 0)), ((-.72, -.62, -.72), (72, 0, -28)))]
@ic('invention')
def _(b):  # an armillary sphere
    b.lathe((0, 0, -1.3), [(.52, 0), (.52, .07), (.30, .16), (.10, .26), (.08, .42)], 'wood', 28); b.torus((0, 0, .12), .98, .055, 'gold', (90, 0, 0), 56, 8); b.torus((0, 0, .12), .90, .045, 'brass', (90, 0, 62), 56, 8); b.torus((0, 0, .12), .92, .075, 'gold', (24, 14, 0), 56, 8); b.torus((0, 0, .12), .84, .035, 'brass', (0, 0, 0), 56, 8); b.rod((0, 0, -.9), (0, 0, 1.15), .025, 'steel'); b.ball((0, 0, .12), .33, 'gemblue', 28, 18); b.ball((0, 0, 1.18), .08, 'gold')
@ic('parts')
def _(b): cog(b, .58, .19, 9, .26, 'steel', 'brass', 4, (-.42, .06, .30)); cog(b, .42, .17, 7, .28, 'brass', 'iron', 4, (.62, -.02, -.42)); b.rod((-.85, -.05, -.80), (-.30, -.10, -.62), .10, 'steel', seg=12); b.cyl((0, 0, 0), .001, .001, 'iron')
@ic('works')
def _(b):  # a water-driven trip hammer
    cog(b, .72, .20, 12, .30, 'wood', 'iron', 6, (-.55, .1, -.10)); b.torus((-.55, -.07, -.10), .62, .035, 'iron', (90, 0, 0), 36); b.beam((-.45, -.18, .78), (1.0, -.18, .62), .20, 'plank'); b.box((.92, -.18, .02), (.44, .46, .80), 'iron', ch=.06); b.box((.92, -.18, -.06), (.50, .52, .16), 'steel', ch=.04); b.box((.92, -.18, -.62), (.70, .60, .30), 'iron', ch=.05); b.box((.92, -.18, -1.0), (.55, .5, .4), 'cutwood'); b.box((.92, -.3, -.32), (.36, .2, .10), 'fire')
@ic('banking')
def _(b):  # an iron-bound chest
    b.box((0, 0, -.9), (1.75, 1.0, .85), 'wood', ch=.03); [b.box((x, 0, -.92), (.16, 1.06, .90), 'iron', ch=.02) for x in (-.72, 0, .72)]
    with b.at((0, .50, -.05), (-62, 0, 0)):
        b.tube([(-.87, -.5, .02), (.87, -.5, .02)], .5, 'wood', 24, sx=1, sy=1); [b.torus((x, -.5, .02), .505, .045, 'iron', (0, 90, 0), 28) for x in (-.72, 0, .72)]
    [coinp(b, (b.r.uniform(-.72, .72), b.r.uniform(-.38, .34), -.02 + b.r.uniform(0, .18)), .19, (b.r.uniform(-30, 30), b.r.uniform(-30, 30), 0), .06, False) for _ in range(46)]; b.ball((-.3, -.2, .17), .12, 'gem'); b.ball((.35, -.15, .17), .11, 'gemblue'); b.box((0, -.53, -.40), (.34, .08, .36), 'gold', ch=.03); b.box((0, -.58, -.30), (.07, .03, .15), 'ink')
@ic('trade')
def _(b): b.sack((-.45, 0, -.8), .55, 0, 'linen'); b.torus((-.45, 0, .13), .20, .04, 'rope'); stack(b, .55, -.05, 9, .30); [setattr(b, 'M', b.M) for _ in (0,)]; coinp(b, (.25, -.62, -.0), .28, (70, 0, 10))
@ic('logistics')
def _(b):  # a horseshoe with nails
    b.tube([(x, 0, z) for x, z in [(-.52, -.92)] + [(math.cos(D(a)) * .72, math.sin(D(a)) * .86 + .12) for a in range(214, -35, -9)] + [(.52, -.92)]], [.15] * 2 + [.19] * 26 + [.15] * 2 if 0 else .18, 'steel', 12, sx=1.0, sy=.5); [b.box((math.cos(D(a)) * .72, -.09, math.sin(D(a)) * .86 + .12), (.09, .06, .09), 'ink', center=True) for a in (200, 172, 144, 36, 8, -20)]; b.torus((0, 0, 0), .001, .001, 'iron')
@ic('agronomy')
def _(b):  # sickle and sheaf
    [ear(b, (t * .24 - .15, .15, .25 - abs(t) * .1), t * 22 - 6, .95) for t in (-1, -.5, 0, .5, 1)]; b.lathe((-.15, .15, -.62), [(.32, -.35), (.18, 0), (.17, .16), (.24, .45)], 'straw', 18, sy=.7); b.torus((-.15, .15, -.52), .19, .045, 'redteam')
    b.tube([(math.cos(D(a)) * .78 + .15, -.28, math.sin(D(a)) * .78 + .10) for a in range(-75, 125, 10)], [lerp(.13, .012, i / 19) for i in range(20)], 'steel', 8, sx=1, sy=.28); b.rod((.33, -.28, -.62), (.10, -.28, -1.2), .10, 'wood', .085, 12); b.torus((.32, -.28, -.66), .10, .035, 'gold', (0, 20, 0))
@ic('fish', rot=0)
def _(b):
    st = len(b.f); b.tube([(-1.0, 0, 0), (-.8, 0, .02), (-.35, 0, .05), (.2, 0, .04), (.65, 0, .0), (.85, 0, 0)], [.06, .24, .40, .34, .14, .10], 'scale', 28, sx=1, sy=1); organic(b, st, .02, 2, lambda p: Vector((p.x, p.y * .55, p.z)), lambda c: ('fishbelly', 1) if c.z < -.14 else None)
    P(b, [(.78, 0), (1.25, .48), (1.12, 0), (1.25, -.48)], .05, 'scale'); P(b, [(-.35, .36), (.0, .66), (.35, .56), (.45, .26)], .04, 'scale'); P(b, [(-.1, -.30), (.15, -.55), (.3, -.26)], .04, 'scale'); b.ball((-.74, -.13, .09), (.07, .04, .07), 'gold', 14, 8); b.ball((-.745, -.165, .09), (.035, .02, .035), 'ink', 10, 6); b.tube([(-.50, -.21, .28), (-.42, -.225, .05), (-.50, -.21, -.18)], .02, 'iron', 6)
@ic('barding')
def _(b):  # a horse's steel face guard
    f = lambda u, v: ((u - .5) * 2 * lerp(.50, .27, v ** .8) * (1 + .10 * math.sin(v * 9)), -.34 * math.cos((u - .5) * 2.4) + .1 - .06 * (1 - abs(u - .5) * 2) ** 3, 1.05 - 2.05 * v); b.surf(f, 28, 36, 'steel'); b.surf(lambda u, v: Vector(f(1 - u, v)) + Vector((0, .05, 0)), 20, 20, 'iron')
    b.tube([f(0, i / 24) for i in range(25)] + [f(i / 14, 1) for i in range(15)] + [f(1, 1 - i / 24) for i in range(25)] + [f(1 - i / 14, 0) for i in range(15)], .045, 'gold', 8)
    for q in (0, 1): p = Vector(f(.5 + (q - .5) * .78, .30)); b.torus(p + Vector((0, -.03, 0)), .15, .05, 'gold', (90, 0, (q - .5) * 80), 24); b.ball(p, (.12, .05, .12), 'ink', 14, 8); b.lathe((-.36 + q * .72, 0, .98), [(.17, 0), (.15, .20), (.02, .46)], 'steel', 16, rot=(0, (q - .5) * 26, 0))
    b.tube([(0, -.32, .62), (0, -.62, .80), (0, -.95, 1.10)], [.10, .06, .004], 'gold', 12); b.torus((0, -.34, .60), .13, .04, 'gold', (70, 0, 0)); [b.box((0, -.30, .1 - i * .28), (.05, .05, .20), 'gold', center=True) for i in range(4)]
@ic('flag')
def _(b):
    b.rod((-.75, 0, -1.3), (-.75, 0, 1.25), .06, 'wood', seg=12); b.lathe((-.75, 0, 1.2), [(.09, 0), (.12, .08), (.05, .14), (.12, .28), (.001, .50)], 'gold', 16); f = lambda u, v: (-.70 + 1.65 * u - (.32 * (1 - abs(2 * v - 1)) if u > .999 else 0), .13 * math.sin(u * 7.5 + v) * u, 1.08 - 1.15 * v - .10 * u); b.surf(f, 40, 20, 'team'); b.surf(lambda u, v: Vector(f(1 - u, v)) + Vector((0, .015, 0)), 40, 20, 'team')
    [b.tube([Vector(f(i / 30 * .99, v)) + Vector((0, -.01, 0)) for i in range(31)], .035, 'gold', 6) for v in (0, 1)]; b.surf(lambda u, v: Vector(f(.42 + .24 * u, .24 + .5 * v)) + Vector((0, -.03, 0)), 8, 8, 'gold')
# ------------------------------------------------------------------ real models from the game: (model, camera, crop)
MODEL = dict(crate='crate', house='house_tile', castle='hill_castle', keep='keep', tower='watchtower', mill='windmill', ship='cog', barge='transport_barge', wagon='war_wagon', balloon='observation_balloon', balloonbomb='bomber_balloon', screw='aerial_screw', kite='war_kite',
    airship='war_airship', wing='glider', ornithopter='ornithopter', glide='troop_glider', cannon='cannon', tunnel='tunnel_mouth', dome='domed_cathedral', beacon='lighthouse', shelter='tent', fence='palisade_wall', gate='stone_gate', timbergate='palisade_gate', spikes='wooden_spikes', wall='stone_wall', trash='rubble', rally='rally_flag', horse='horse', people='villager_m')
MODEL['keep'] = 'stone_wall_tower'
CROP = dict(horse=(.55, 0), people=(.62, 0))       # keep only the top part: head and shoulders

def bounds(cam, obs, zmin=None):
    inv = cam.matrix_world.inverted(); lo, hi = [1e9] * 2, [-1e9] * 2; dg = bpy.context.evaluated_depsgraph_get()
    for ob in obs:
        ev = ob.evaluated_get(dg); me = ev.to_mesh()
        if not me: continue
        for v in me.vertices:
            w = ev.matrix_world @ v.co
            if zmin is not None and w.z < zmin: continue
            p = inv @ w; lo = [min(lo[0], p.x), min(lo[1], p.y)]; hi = [max(hi[0], p.x), max(hi[1], p.y)]
        ev.to_mesh_clear()
    return lo, hi

def main():
    names = sys.argv[sys.argv.index('--') + 1:]; out = os.environ.get('OUT', os.path.join(H, 'icons')); px = int(os.environ.get('PX', 256)); allv = list(ICON) + list(MODEL); names = allv if names == ['all'] else names
    if os.environ.get('RESUME'): names = [n for n in names if not os.path.exists(f'{out}/{n}.png')]
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; render.setup(sc, px, px, True, int(os.environ.get('SPP', 48))); sc.view_settings.exposure = 1.05; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    s = sc.objects['Sun']; s.rotation_euler = (D(46), 0, D(-38)); s.data.energy = 4.6; f = sc.objects['Fill']; f.rotation_euler = (D(62), 0, D(118)); f.data.energy = 2.2; f.data.color = (1, .80, .55); f.data.angle = D(20)
    for n in names:
        t = time.time(); kit.LOD = getattr(kit, 'LOD', None)
        try:
            if n in ICON:
                fn, k = ICON[n]; a = A('icon_' + n); a.k = 1.0; b = a.part('body'); b.plain = True; fn(b); a.finish(); a.root.rotation_euler = (0, D(k.get('rot', 0)), 0); az, el = k.get('cam', (22, 20))
                for o in a.objs: m = o.modifiers.new('bv', 'BEVEL'); m.width = .018; m.segments = 2; m.limit_method = 'ANGLE'; m.angle_limit = D(42)
            else: a = assets.make(MODEL[n]); az, el = 45, 30 if n not in ('people', 'horse') else 8
            sc.collection.children.link(a.col); bpy.context.view_layer.update(); cam = render.iso_cam(sc, (0, 0, 0), 4, el, az if n in MODEL else az); bpy.context.view_layer.update(); obs = [o for o in a.col.all_objects if o.type == 'MESH']
            zmin = None
            if n in CROP: zs = [(o.matrix_world @ Vector(c)).z for o in obs for c in o.bound_box]; zmin = lerp(min(zs), max(zs), CROP[n][0])
            lo, hi = bounds(cam, obs, zmin); w = max(hi[0] - lo[0], hi[1] - lo[1]) * 1.06; m = cam.matrix_world; cam.location = cam.location + m.to_3x3() @ Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, 0)); cam.data.ortho_scale = w; cam.data.clip_start = .1
            sc.render.filepath = f'{out}/{n}.png'; bpy.ops.render.render(write_still=True); print('ICON', n, round(time.time() - t, 1), 's', flush=True)
            for o in list(a.col.all_objects): bpy.data.objects.remove(o)
            bpy.data.collections.remove(a.col); bpy.data.orphans_purge(do_recursive=False)
        except Exception as ex:
            import traceback; print('ICONFAIL', n, repr(ex), traceback.format_exc().splitlines()[-3:], flush=True)
main()
