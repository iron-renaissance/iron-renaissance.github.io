"""The Iron Ox of story mission 8: riveted plates over a timber body on four great wheels, after the owner's drawing
(art/incoming/story/ox-drawing.webp). It faces -Y like every machine. Three models share the same parts:
iron_ox (rolling), iron_ox_open (plates folded out like a flower, the winding wheels free) and iron_ox_wreck.
Parts called wheel_... are turned by sprites.py. The still ones on the open model are called road_..."""
from kit import *
import kit
MATS.update(oxplate=((.068, .058, .049), .46, .62, 'noise', 1.6), oxlight=((.125, .106, .086), .42, .66, 'noise', 3.0), oxdark=((.020, .017, .015), .60, .3, 'noise', 4), oxbrass=((.42, .235, .075), .36, .85, 'noise', 5), oxhorn=((.27, .175, .088), .42, 0, 'noise', 2.5), oxpit=((.010, .008, .007), .95, 0, None, 1), oxspring=((.36, .27, .16), .30, .9, 'noise', 6))
kit.WEATHER |= {'oxplate', 'oxlight', 'oxbrass'}
WR, WX, WY = 1.62, 2.62, (-3.35, 4.05)          # road wheels: radius, half track, places
BR, BX, BY, BZ = 1.92, .98, 1.55, 9.05           # winding wheels on the back
V3 = Vector


# ------------------------------------------------------------------ the body as one smooth shape; plates are cut from it
PROF = ((-4.45, 5.85, 1.15, 1.25, 1.35), (-3.4, 5.75, 1.90, 2.25, 1.95), (-2.2, 5.60, 2.18, 2.52, 2.10), (-.6, 5.35, 1.92, 1.78, 1.90), (1.2, 5.25, 1.80, 1.45, 1.75), (2.9, 5.30, 2.20, 2.02, 1.75), (4.3, 5.25, 2.10, 1.92, 1.50), (5.3, 5.15, 1.40, 1.35, 1.10), (5.75, 5.1, .45, .55, .5))
def prof(y):
    """Middle height, half width, reach up and reach down at one place along the body."""
    P = PROF; y = max(P[0][0], min(P[-1][0], y))
    for i in range(len(P) - 1):
        if y <= P[i + 1][0]:
            t = (y - P[i][0]) / (P[i + 1][0] - P[i][0]); a, b = P[i], P[i + 1]; c, d = P[max(0, i - 1)], P[min(len(P) - 1, i + 2)]; h = b[0] - a[0]
            m0 = [(b[k] - c[k]) / max(.01, b[0] - c[0]) * h for k in range(1, 5)]; m1 = [(d[k] - a[k]) / max(.01, d[0] - a[0]) * h for k in range(1, 5)]
            return [(2 * t ** 3 - 3 * t * t + 1) * a[k] + (t ** 3 - 2 * t * t + t) * m0[k - 1] + (3 * t * t - 2 * t ** 3) * b[k] + (t ** 3 - t * t) * m1[k - 1] for k in range(1, 5)]
def hide(a, y, o=0.0):
    """A point of the hide: a in degrees from the spine (positive on the left hand side), y along the body, o metres outside it."""
    def p(a, y):
        z, w, t, d = prof(y); s, c = math.sin(D(a)), math.cos(D(a)); q = .86; f = lambda v: math.copysign(abs(v) ** q, v)
        return V3((w * f(s), y, z + (t if c > 0 else d) * f(c)))
    c = p(a, y)
    if not o: return c
    n = (p(a + .5, y) - p(a - .5, y)).cross(p(a, y + .02) - p(a, y - .02)); m = V3((c.x, 0, c.z - prof(y)[0])); n = -n if n.dot(m) < 0 else n
    return c + n.normalized() * o


def rivet(b, p, r=.062, mat='oxlight'): b.ball(p, r, mat, 7, 4)
def shell(b, fn, u0, u1, v0, v1, o=.0, th=.10, nu=9, nv=5, mat='oxplate', edge='oxlight', rv=.42, tone=1.0, inside='oxdark'):
    """One bent plate: thick, with a raised rim and a row of rivets. fn(u, v, offset)."""
    P = lambda i, j, q: fn(lerp(u0, u1, i), lerp(v0, v1, j), q); g = tone * b.r.uniform(.84, 1.14)
    for q, m in ((o + th, mat), (o, inside)):
        vs = [P(i / nu, j / nv, q) for j in range(nv + 1) for i in range(nu + 1)]; fs = [[j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i] for j in range(nv) for i in range(nu)]
        n = (vs[1] - vs[0]).cross(vs[nu + 1] - vs[0]); out = P(.5 / nu, .5 / nv, q + .1) - P(.5 / nu, .5 / nv, q)
        if (n.dot(out) < 0) == (q > o): fs = [f[::-1] for f in fs]
        b.add(vs, fs, m, smooth=True, tint=g)
    ring = [(i / nu, 0) for i in range(nu)] + [(1, j / nv) for j in range(nv)] + [(1 - i / nu, 1) for i in range(nu)] + [(0, 1 - j / nv) for j in range(nv)]
    a, c = [P(i, j, o + th * 1.25) for i, j in ring], [P(i, j, o - .01) for i, j in ring]; k = len(ring); b.add(a + c, [[i, (i + 1) % k, k + (i + 1) % k, k + i] for i in range(k)], 'oxdark', tint=1)
    b.tube(a + a[:1], .042, edge, 5, False)
    L = [(a[(i + 1) % k] - a[i]).length for i in range(k)]; t = rv / 2; mid = P(.5, .5, o + th)
    for i in range(k):
        while t < L[i]: p = a[i].lerp(a[(i + 1) % k], t / L[i]); q = p + (mid - p).normalized() * .15; rivet(b, q, .055); t += rv
        t -= L[i]


def bar(b, p, q, w, mat='wood', h=None, straps=(.12, .88)):
    """A squared beam with iron straps and bolts."""
    p, q = V3(p), V3(q); b.beam(p, q, w, mat, h, ch=w * .10); d = (q - p).normalized()
    for t in straps: c = p.lerp(q, t); b.beam(c - d * .09, c + d * .09, w * 1.12, 'oxdark', (h or w) * 1.12, ch=.01)
def disc(b, p, r, w=.2, mat='oxlight', sg=1):
    """A round iron joint with bolts and a hub, facing sideways."""
    with b.at(p, (0, 90 * sg, 0)):
        b.lathe((0, 0, 0), [(r, 0), (r, w * .7), (r * .86, w), (r * .80, w * .8), (r * .42, w * .8), (r * .40, w * 1.5), (r * .16, w * 1.7), (.01, w * 1.7)], mat, 20, smooth=False)
        for i in range(8): rivet(b, (math.cos(TAU * i / 8) * r * .62, math.sin(TAU * i / 8) * r * .62, w * .85), r * .085, 'oxdark')
def chain(b, p, q, sag=.3, r=.085, mat='oxdark'):
    p, q = V3(p), V3(q); n = max(4, int((q - p).length * (1 + sag * .3) / (r * 2.5))); f = lambda t: p.lerp(q, t) - V3((0, 0, sag * 4 * t * (1 - t)))
    for i in range(n):
        a, c = f(i / n), f((i + 1) / n); d = (c - a).normalized(); m = d.to_track_quat('X', 'Z').to_matrix() @ Euler((D(90 * (i % 2)), 0, 0)).to_matrix()
        with b.at((a + c) / 2, m): b.tube([(math.cos(TAU * k / 8) * r * 1.65, math.sin(TAU * k / 8) * r * .85, 0) for k in range(9)], r * .34, mat, 5, False)
def cog(b, r, w=.16, teeth=20, mat='oxbrass'):
    """An iron gear lying across the body; its number of teeth is a multiple of ten so that one step of a road wheel looks the same."""
    with b.at((0, 0, 0), (0, 90, 0)):
        b.lathe((0, 0, 0), [(r * .70, -w / 2), (r * .93, -w / 2), (r * .93, w / 2), (r * .70, w / 2), (r * .70, -w / 2)], mat, teeth * 2, smooth=False)
        for i in range(teeth):
            with b.at((0, 0, 0), i * 360 / teeth): b.box((0, -r * .99, 0), (TAU * r / teeth * .46, r * .17, w * .94), mat, center=True, ch=.01)
        for i in range(10): a = TAU * i / 10; b.beam((0, 0, 0), (math.cos(a) * r * .75, math.sin(a) * r * .75, 0), r * .10, mat, h=w * .7, jit=0)
        b.cyl((0, 0, -w * .9), r * .22, w * 1.8, 'oxdark', seg=12); [b.cyl((0, 0, q * w * .9 - .03), r * .10, .06, 'oxlight', seg=8) for q in (-1, 1)]


# ------------------------------------------------------------------ wheels
def cartwheel(b, r, w, spokes=10, broken=None, pegs=False):
    """Spokes, rim pieces with iron straps, tyre and a bolted hub, turning about X. broken: (from, to) degrees that are missing."""
    gone = lambda a: broken and broken[0] < math.degrees(a) % 360 < broken[1]
    with b.at((0, 0, 0), (0, 90, 0)):
        N = 40
        for i in range(N):  # rim in short pieces, so a part can be broken out
            a0, a1 = TAU * i / N, TAU * (i + 1) / N
            if gone((a0 + a1) / 2): continue
            for (ri, ro, h, m) in ((r * .80, r * .985, w / 2, 'wood'), (r * .965, r, w * .30, 'oxlight')):
                P = [(math.cos(a) * q, math.sin(a) * q, z) for a in (a0, a1) for q, z in ((ri, -h), (ro, -h), (ro, h), (ri, h))]
                b.add(P, [[k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k] for k in range(4)] + [[3, 2, 1, 0], [4, 5, 6, 7]], m, tint=(.92, 1.0, 1.06, .98)[i % 4] * (1.12 if m == 'wood' else 1.3))
        for i in range(spokes):
            a = TAU * i / spokes; c, e = math.cos(a), math.sin(a)
            if gone(a):
                if i % 2: b.tube([(c * r * f, e * r * f, 0) for f in (.14, .3, .42)], [w * .24, w * .2, w * .07], 'plank', 7)
                continue
            b.tube([(c * r * f, e * r * f, 0) for f in (.14, .28, .5, .70, .83)], [w * q for q in (.24, .27, .20, .19, .25)], 'plank', 8); a += TAU / spokes / 2; c, e = math.cos(a), math.sin(a)
            if gone(a): continue
            with b.at((c * r * .875, e * r * .875, 0), math.degrees(a)): b.box((0, 0, -w * .56), (r * .19, r * .085, w * 1.12), 'oxlight', ch=.01); [rivet(b, (0, 0, q * w * .57), r * .022, 'oxdark') for q in (-1, 1)]
            if pegs: b.rod((c * r * .88, e * r * .88, -w * 1.5), (c * r * .88, e * r * .88, w * 1.5), r * .026, 'plank', seg=6)
        b.lathe((0, 0, 0), [(.04, -w * 1.15), (r * .13, -w * 1.1), (r * .15, -w * .8), (r * .24, -w * .52), (r * .24, w * .52), (r * .15, w * .8), (r * .13, w * 1.1), (.04, w * 1.15)], 'oxlight', 18, smooth=False)
        for i in range(6): [rivet(b, (math.cos(TAU * i / 6) * r * .185, math.sin(TAU * i / 6) * r * .185, q * w * .62), r * .024, 'oxdark') for q in (-1, 1)]


# ------------------------------------------------------------------ the inside: trough, ribs, spring, bellows, gears
def spring(b, x, y, z, r, sg=1):
    """The great spiral spring in its toothed drum, seen from the side."""
    with b.at((x, y, z), (0, 90, 0)):
        b.tube([(math.cos(q * TAU) * lerp(.10, r * .80, q / 6), math.sin(q * TAU) * lerp(.10, r * .80, q / 6), sg * .10) for q in [i / 22 for i in range(6 * 22 + 1)]], r * .042, 'oxspring', 6)
        b.lathe((0, 0, 0), [(r * .84, -.16), (r * .97, -.16), (r * .97, .16), (r * .84, .16), (r * .84, -.16)], 'oxlight', 48, smooth=False); b.cyl((0, 0, -.03), r * .83, .05, 'oxpit', seg=32); b.cyl((0, 0, -.2), r * .12, .5, 'oxbrass', seg=12)
        for i in range(30):
            with b.at((0, 0, 0), i * 12): b.box((0, -r * 1.02, 0), (r * .11, r * .13, .28), 'oxlight', center=True, ch=.01)
def bellows(b, sg, y0=-1.75, y1=.02):
    """A leather lung folded like a fan: narrow at the neck, wide at the ribs."""
    n = 13; z0 = 5.95
    def P(i, o):
        t = i / n; ridge = .13 if i % 2 else -.10; h = lerp(.42, 1.42, t ** .8); return y0 + (y1 - y0) * t, h, sg * (1.50 + .38 * math.sin(t * 2.2) + ridge)
    vs, fs = [], []
    for i in range(n + 1):
        y, h, x = P(i, 0); vs += [(x - sg * .55, y, z0 + h), (x, y, z0 + h * .72), (x + sg * .10, y, z0), (x, y, z0 - h * .72), (x - sg * .55, y, z0 - h)]
    for i in range(n): fs += [[i * 5 + k, i * 5 + k + 1, i * 5 + k + 6, i * 5 + k + 5][::sg] for k in range(4)]
    b.add(vs, fs, 'canvas', tints=[(1.0 if (k // 4) % 2 else .60) for k in range(len(fs))])
    for i in range(1, n + 1, 2): y, h, x = P(i, 0); b.tube([(x - sg * .5, y, z0 + h), (x + sg * .03, y, z0 + h * .72), (x + sg * .13, y, z0), (x + sg * .03, y, z0 - h * .72), (x - sg * .5, y, z0 - h)], .035, 'leather', 5)
    y, h, x = P(n, 0); b.tube([(x - sg * .5, y + .06, z0 + h), (x + sg * .04, y + .06, z0 + h * .75), (x + sg * .16, y + .06, z0), (x + sg * .04, y + .06, z0 - h * .75), (x - sg * .5, y + .06, z0 - h)], .09, 'wood', 6)


def trough(b, wreck=False):
    """The lower half of the body: a dark timber tub plated with iron below, ribs standing up inside."""
    vs, n, m = [], 16, 26
    for q in (-.16, -.30):
        for j in range(m + 1): vs += [hide(lerp(82, 278, i / n), lerp(-4.1, 5.5, j / m), q) for i in range(n + 1)]
    k = (n + 1) * (m + 1); F = [[j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i] for j in range(m) for i in range(n)]
    b.add(vs[:k], F, 'timber'); b.add(vs[k:], [f[::-1] for f in F], 'oxpit')
    for j, y in enumerate((-4.0, -3.1, -2.1, -1.1, -.1, .9, 1.9, 2.9, 3.9, 4.8)): b.tube([hide(a, y, -.24) for a in range(-180 + 60 * (not wreck) * 0, 181, 15)], .11, 'timber' if j % 2 else 'wood', 6) if not wreck or j in (0, 1, 3, 4, 7, 9) else b.tube([hide(a, y, -.24) for a in range(30 + 14 * (j % 3), 331 - 17 * (j % 4), 15)], .11, 'timber', 6)
    for a in (60, 100, 260, 300): b.tube([hide(a, y / 4, -.12) for y in range(-16, 21, 2)], .085, 'wood', 6)
def belly(b, skip=()):
    """Plates under the belly and the chest: they stay on when the back opens."""
    rows = [(-4.2, -2.75), (-2.72, -1.2), (-1.17, .4), (.43, 2.0), (2.03, 3.6), (3.63, 5.1)]
    for j, (y0, y1) in enumerate(rows):
        for sg in (1, -1):
            for i, (a0, a1) in enumerate(((108 if j in (0, 1, 5) else 122, 146), (147, 179))):
                if (j, sg, i) in skip: continue
                shell(b, lambda a, y, o, s=sg: hide(s * a, y, o), a0 - (26 if j in (0, 1) and not i else 0), a1, y0, y1, .02 + .02 * (j % 2), .08, 6, 4, tone=.92)
    for y in (-1.18, .42, 2.0):  # bands of iron round the tub
        for sg in (1, -1): b.tube([hide(sg * a, y, .12) for a in range(96, 181, 7)], .10, 'oxlight', 5, sy=1); [rivet(b, hide(sg * a, y, .22), .06, 'oxdark') for a in range(100, 180, 13)]


def works(b, gears=True):
    """Everything that shows in the open flank: frame, bellows, springs."""
    for sg in (1, -1):
        bellows(b, sg); spring(b, sg * 1.60, .95, 5.62, .98, sg)
        X = 2.02 * sg; bar(b, (X, -1.95, 6.72), (X, 2.75, 6.72), .27, straps=(.05, .5, .95)); bar(b, (X, -2.35, 4.55), (X, 3.0, 4.55), .27, straps=(.04, .48, .96)); bar(b, (X, .06, 4.5), (X, .06, 6.8), .25); bar(b, (X, 1.98, 4.5), (X, 1.98, 6.8), .25)
        [rivet(b, (X + sg * .15, y, z), .075, 'oxlight') for y in (.06, 1.98) for z in (4.55, 6.72)]
    b.rod((-2.1, .95, 5.62), (2.1, .95, 5.62), .13, 'oxlight', seg=10)
    [b.rod((-1.5, y, 5.0), (1.5, y, 5.0), .14, 'wood', seg=8) for y in (-1.6, 2.5)]


# ------------------------------------------------------------------ the plates that open
#  name: from, to (degrees from the spine), from, to (along the body), how far it swings out, lift above its neighbours
PETALS = dict(neck=(0, 82, -4.25, -3.42, 62, .05), withers=(0, 80, -3.40, -2.38, 70, .10), shoulder=(0, 80, -2.42, -1.62, 76, .06), chine=(0, 42, -1.66, -.46, 84, .10), loin=(0, 38, -.50, .74, 88, .05), croup=(0, 40, .70, 1.84, 88, .09), hip=(0, 104, 1.90, 3.42, 74, .10), rump=(0, 104, 3.38, 4.72, 66, .05), dock=(0, 96, 4.68, 5.66, 54, .02))
def petal(b, name, sg, swing=0.0, drop=None):
    a0, a1, y0, y1, far, lift = PETALS[name]; big = name in ('hip', 'rump')
    def draw():
        shell(b, lambda a, y, o: hide(sg * a, y, o), a0 + 1.2, a1, y0, y1, lift, .11, 12 if a1 > 80 else 8, 5, tone=1.06 if name in ('withers', 'hip') else 1.0)
        if a1 > 70: b.tube([hide(sg * lerp(a0 + 6, a1 - 5, i / 9), (y0 + y1) / 2, lift + .13) for i in range(10)], .055, 'oxlight', 5)
        if name == 'shoulder': disc(b, hide(sg * 66, (y0 + y1) / 2, .22), .40, .16, sg=sg)
    if drop: 
        with b.at(*drop): draw()
        return
    if not swing: return draw()
    h = hide(sg * a1, (y0 + y1) / 2, .1)
    with b.at(h, (0, sg * far * swing, 0)):
        with b.at(-h): draw()
    if swing > .5: c = V3(hide(sg * (a1 + 6), (y0 + y1) / 2, .12)); b.rod(c + V3((0, y0 - c.y + .1, 0)), c + V3((0, y1 - c.y - .1, 0)), .085, 'oxlight', seg=8)
def plates(b, swing=0.0):
    for n in PETALS:
        for sg in (1, -1): petal(b, n, sg, swing)
    if not swing:  # a ridge of bolted strips along the spine
        for y in range(-42, 56, 5): c = hide(0, y / 10, .26); b.box((0, c.y, c.z - .1), (.42, .44, .14), 'oxlight', ch=.03, jit=.14); [rivet(b, (q * .13, c.y, c.z + .04), .05, 'oxdark') for q in (-1, 1)]
    for sg in (1, -1): p = hide(sg * 22, 4.75, .12); b.rod(p, p + V3((sg * .22, .16, .78)), .10, 'oxlight', .085, 9) if not swing else None


# ------------------------------------------------------------------ neck and head
def neck(b):
    """A cage of iron hoops and slats between shoulders and head, dark inside."""
    n = 9; C = lambda t: V3((0, lerp(-3.9, -5.55, t), lerp(5.95, 6.75, t) + .22 * math.sin(math.pi * t))); W = lambda t: (lerp(1.42, .92, t), lerp(1.62, 1.12, t))
    P = lambda t, a, o=0: C(t) + V3((math.sin(D(a)) * (W(t)[0] + o), 0, math.cos(D(a)) * (W(t)[1] + o))) + V3((0, .38, .0)) * math.cos(D(a)) * -.6
    vs = [P(j / 5, a, -.16) for j in range(6) for a in range(0, 360, 20)]; b.add(vs, [[j * 18 + i, j * 18 + (i + 1) % 18, (j + 1) * 18 + (i + 1) % 18, (j + 1) * 18 + i] for j in range(5) for i in range(18)], 'oxpit')
    for i in range(5): t = .02 + i * .235; b.tube([P(t, a, .05) for a in range(0, 361, 15)], .115, 'oxlight' if i % 2 == 0 else 'oxplate', 6, False); [rivet(b, P(t, a, .17), .055, 'oxdark') for a in range(15, 361, 30)]
    for a in range(0, 360, 24): b.tube([P(j / 5, a, -.02) for j in range(6)], .062, 'wood' if a % 48 else 'oxplate', 5)


def horn(b, sg, cut=1.0):
    """Sideways out of the skull, forward, then up, as in the drawing."""
    pts = [(.72, .10, .62), (1.15, .04, .66), (1.62, -.10, .82), (2.02, -.34, 1.24), (2.22, -.62, 1.86), (2.18, -.86, 2.58), (1.98, -.98, 3.26), (1.70, -1.0, 3.86)]; n = max(3, round(len(pts) * cut)); R = [.40, .39, .36, .31, .255, .19, .11, .015][:n]
    b.tube([(sg * x, y, z) for x, y, z in pts[:n]], R, 'oxhorn', 14)
    for i, q in ((0, 1.25), (1, 1.18)):
        p, d = V3((sg * pts[i][0], *pts[i][1:])), V3((sg, -.12, .06)).normalized(); b.rod(p - d * .10, p + d * .10, .44 * q * .88, 'oxlight' if i else 'oxplate', seg=16)
    for i in range(2, min(n, 6)):  # growth rings
        p = V3((sg * pts[i][0], *pts[i][1:])); q = V3((sg * pts[i - 1][0], *pts[i - 1][1:])); d = (p - q).normalized(); b.rod(p - d * .03, p + d * .03, R[i] * 1.09, 'oxhorn', seg=14)
def drill(b, p, d, L=4.1, r=.46):
    """A long iron screw, sharp at the tip."""
    p, d = V3(p), V3(d).normalized(); m = d.to_track_quat('Z', 'Y').to_matrix()
    with b.at(p, m):
        b.lathe((0, 0, -.25), [(r * 1.55, 0), (r * 1.55, .28), (r * 1.25, .34), (r * 1.25, .52), (r * .9, .56)], 'oxlight', 18, smooth=False); [rivet(b, (math.cos(TAU * i / 9) * r * 1.4, math.sin(TAU * i / 9) * r * 1.4, .06), .055, 'oxdark') for i in range(9)]
        b.lathe((0, 0, .2), [(r * .74, 0), (r * .40, L * .55), (.03, L)], 'oxdark', 16); T = 9.0; n = int(T * 18); f = lambda t: r * 1.02 * (1 - t) ** .92 + .02
        vs = []
        for i in range(n + 1):
            t = i / n; a = t * T * TAU; z = .25 + t * (L - .1); q = f(t); c, s = math.cos(a), math.sin(a); w = .20 * (1 - t * .72); vs += [(c * q * .62, s * q * .62, z - w * .75), (c * q * 1.05, s * q * 1.05, z - w * .1), (c * q * 1.05, s * q * 1.05, z + w * .15), (c * q * .62, s * q * .62, z + w * .75)]
        b.add(vs, [[i * 4 + k, i * 4 + k + 1, i * 4 + k + 5, i * 4 + k + 4] for i in range(n) for k in range(3)], 'oxlight', smooth=False, tints=[(1.0, 1.55, .72)[k] for i in range(n) for k in range(3)])


# the skull, from poll to nose: place, half width above, half width below, top, bottom
SKULL = ((.55, .70, .85, .60, -.74), (.10, 1.06, 1.18, .98, -1.00), (-.45, 1.12, 1.20, 1.00, -1.00), (-1.00, .95, 1.06, .78, -.74), (-1.60, .74, .88, .50, -.52), (-2.15, .68, .84, .34, -.44), (-2.60, .76, .92, .30, -.42), (-2.95, .70, .84, .20, -.38))
def skull(y):
    S = SKULL; y = max(S[-1][0], min(S[0][0], y))
    for p, q in zip(S, S[1:]):
        if y >= q[0]: t = (y - p[0]) / (q[0] - p[0]); return [lerp(p[k], q[k], t) for k in range(1, 5)]
def face(u, y, o=0.0):
    """u: 0 along the forehead, 1 at the edge of the brow, 2 at the bottom of the cheek."""
    w0, w1, t, d = skull(y); sg = math.copysign(1, u); u = abs(u)
    p = V3((sg * w0 * .80 * u, y, t - .07 * u * u)) if u <= 1 else V3((sg * lerp(w0 * .80, w1, min(1, (u - 1) * 1.7)) * (1 - .10 * max(0, u - 1.6)), y, lerp(t - .07, d, u - 1)))
    n = V3((sg * (.18 if u < .9 else .95), 0, 1 if u < .9 else .28 - .5 * max(0, u - 1.5))).normalized(); return p + n * o
def head(b, horns=(1, 1), jaw=20):
    """b stands at the back of the skull; the nose points along -Y."""
    ys = [lerp(.5, -2.9, j / 12) for j in range(13)]; us = [-2, -1.6, -1.2, -.9, -.5, 0, .5, .9, 1.2, 1.6, 2]; vs = [face(u, y, -.03) for y in ys for u in us]; n = len(us)
    b.add(vs, [[j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1, j * n + i + 1] for j in range(12) for i in range(n - 1)] + [list(range(n)), [12 * n + i for i in range(n)][::-1]] + [[j * n, j * n + n - 1, (j + 1) * n + n - 1, (j + 1) * n] for j in range(12)], 'oxdark')
    f = lambda u, y, o: face(u, y, o)
    for sg in (1, -1):
        g = lambda u, y, o, s=sg: face(s * u, y, o)
        shell(b, g, .06, .98, .45, -.42, .05, .09, 4, 4, tone=1.12); shell(b, g, .05, .96, -.50, -1.45, .02, .08, 4, 4, tone=1.0); shell(b, g, .04, .96, -1.52, -2.22, .0, .08, 4, 4, tone=1.1)
        shell(b, g, 1.04, 1.96, .42, -.30, .02, .09, 5, 4, tone=.95); shell(b, g, 1.42, 1.98, -.34, -1.40, .04, .09, 4, 4, tone=1.06); shell(b, g, 1.04, 1.95, -1.46, -2.22, .02, .08, 5, 4, tone=.98); shell(b, g, 1.02, 1.24, -.38, -1.40, .02, .08, 2, 4, tone=.8)
        e = face(sg * 1.27, -.86, .10)  # an eye of dark glass under a heavy iron brow
        with b.at(e, (0, sg * 78, 0)): b.lathe((0, 0, 0), [(.33, -.05), (.33, .08), (.24, .12), (.23, .04)], 'oxbrass', 16, smooth=False); b.ball((0, 0, .02), .225, 'glass', 14, 8); b.ball((-.07 * 1, -.08, .19), .055, 'white', 6, 4)
        b.tube([face(sg * 1.02, -.28, .20), face(sg * 1.05, -.75, .27), face(sg * 1.10, -1.18, .20), face(sg * 1.24, -1.42, .10)], [.12, .16, .14, .07], 'oxlight', 8)
        with b.at((sg * .92, .30, .42), (18, sg * 104, 0)): b.lathe((0, 0, 0), [(.12, 0), (.27, .34), (.25, .72), (.03, 1.14)], 'leather', 10, sy=.42)
        with b.at((sg * .92, .22, .43), (18, sg * 104, 0)): b.lathe((0, 0, .16), [(.05, 0), (.17, .22), (.15, .50), (.02, .82)], 'oxpit', 8, sy=.42)
        disc(b, (sg * 1.10, -.02, -.52), .36, .16, sg=sg)
        horns[0 if sg > 0 else 1] and horn(b, sg, horns[0 if sg > 0 else 1])
    # muzzle: a broad cast nose with two flared nostrils that look up at the sky a little, so they show from above
    b.ball((0, -2.62, -.03), (.98, .62, .50), 'oxplate', 22, 12); b.ball((0, -2.82, .13), (.66, .46, .34), 'oxlight', 16, 8)
    b.tube([(math.sin(D(a)) * .98, -2.24, -.03 + math.cos(D(a)) * .50) for a in range(-115, 116, 12)], .085, 'oxlight', 6); [rivet(b, (math.sin(D(a)) * 1.0, -2.24, .02 + math.cos(D(a)) * .57), .06, 'oxdark') for a in range(-100, 101, 25)]
    for sg in (1, -1):
        with b.at((sg * .50, -3.02, .27), (44, sg * 26, sg * 30)): b.torus((0, 0, .02), .225, .085, 'oxlight', seg=16, sec=7); b.ball((0, 0, .0), (.21, .21, .07), 'oxpit', 12, 6)
    # lower jaw, hanging open
    with b.at((0, -.15, -.72), (jaw, 0, 0)):
        J = lambda u, y, o: V3((u * (lerp(1.0, .74, -y / 2.5)), y, -.42 + .34 * u * u - o)); shell(b, J, -1, 1, .15, -1.15, 0, .10, 8, 4, tone=.95); shell(b, J, -1, 1, -1.20, -2.45, 0, .10, 8, 4, tone=1.08)
        for sg in (1, -1): b.tube([J(sg, .15, -.02), J(sg, -1.2, -.05), J(sg, -2.4, -.05)], .085, 'oxlight', 6); [b.lathe(J(sg * .92, -1.75 - .27 * i, -.05), [(.075, 0), (.06, .12), (.02, .2)], 'oxhorn', 6) for i in range(3)]
def mouthgun(b, p, tilt=0):
    """The cannon between the jaws."""
    with b.at(p, (90 + tilt, 0, 0)):
        b.lathe((0, 0, 0), [(.40, 0), (.42, .1), (.40, .6), (.46, .62), (.46, .80), (.38, .82), (.35, 1.75), (.41, 1.77), (.41, 1.9), (.34, 1.92), (.33, 2.45), (.44, 2.58), (.47, 2.70), (.47, 2.84), (.40, 2.90), (.25, 2.90), (.24, 2.5), (.01, 2.48)], 'oxdark', 20, smooth=False); b.lathe((0, 0, 2.60), [(.475, 0), (.50, .05), (.50, .16), (.475, .2)], 'oxbrass', 20, smooth=False); b.cyl((0, 0, 2.55), .245, .355, 'oxpit', seg=16); b.lathe((0, 0, .64), [(.465, 0), (.48, .03), (.48, .13), (.465, .16)], 'oxbrass', 20, smooth=False)
HEAD = ((0, -5.35, 7.25), (20, 0, 0), 1.10)


# ------------------------------------------------------------------ legs, axles, winding gear
def legs(b, front=True, rear=True):
    for sg in (1, -1):
        X = 1.92 * sg; y0, y1 = WY
        if front:  # two spread struts from the shoulder joint down to the axle block, a third to the belly
            disc(b, (X + sg * .16, -2.35, 4.28), .58, .22, sg=sg); bar(b, (X, -2.30, 4.4), (X, y0 - .10, WR + .1), .62, 'plank', .50, (.2, .84)); bar(b, (X * .92, -1.55, 4.35), (X * .92, y0 + .55, WR + .1), .48, 'plank', .42, (.2, .8)); bar(b, (X * .92, -3.45, 4.7), (X * .94, y0 - .5, WR + .15), .34, 'wood', .3, (.2, .8)); disc(b, (X + sg * .22, y0 + .06, 2.32), .30, .14, sg=sg)
        if rear:
            bar(b, (X, 3.35, 4.9), (X, 4.62, 3.05), .56, 'plank', .46, (.2, .8)); disc(b, (X + sg * .20, 4.62, 3.02), .50, .2, sg=sg); disc(b, (X + sg * .26, 3.42, 5.05), .56, .2, sg=sg); bar(b, (X, 4.62, 3.05), (X, y1, WR), .48, 'plank', .42, (.25, .8)); bar(b, (X * .9, 2.6, 4.2), (X * .9, y1 - .3, WR + .1), .34, 'wood', .3); b.beam((X + sg * .34, 3.42, 5.05), (X + sg * .36, 4.62, 3.02), .26, 'oxlight', h=.10)
def axles(b, front=True, rear=True):
    for y, on in ((WY[0], front), (WY[1], rear)):
        if not on: continue
        bar(b, (-1.95, y, WR), (1.95, y, WR), .52, 'wood', .46, (.06, .2, .35, .65, .8, .94)); b.rod((-WX - .42, y, WR), (WX + .42, y, WR), .13, 'oxlight', seg=10)
    if front and rear: bar(b, (0, WY[0], WR + .12), (0, WY[1], WR + .12), .34, 'timber', .3, (.1, .5, .9)); [chain(b, (sg * .8, WY[0] + .2, WR + .3), (sg * 1.1, -1.4, 3.6), .25, .10) for sg in (1, -1)]; [chain(b, (sg * 1.3, WY[1] - .2, WR + .3), (sg * 1.35, 2.3, 3.75), .25, .10) for sg in (1, -1)]
def windframe(b):
    """Two leaning trestles that carry the winding wheels, the drum on the shoulders and the chains between them."""
    for sg in (1, -1):
        for x in (.46 * sg, 1.62 * sg):
            z0 = 6.75 if abs(x) > 1 else 6.95; bar(b, (x * 1.04, BY - 1.32, z0), (x, BY - .10, BZ + .15), .26, 'wood', .24, (.1, .86)); bar(b, (x * 1.04, BY + 1.32, z0), (x, BY + .10, BZ + .15), .26, 'wood', .24, (.1, .86)); b.beam((x, BY - .66, 7.85), (x, BY + .66, 7.85), .16, 'wood')
            b.box((x, BY, BZ - .32), (.34, .62, .62), 'oxlight', ch=.05); [rivet(b, (x + math.copysign(.18, x), BY + a, BZ - .04 + c), .05, 'oxdark') for a in (-.2, .2) for c in (-.18, .18)]
        for q in (-1.32, 1.32): bar(b, (sg * .30, BY + q, 6.84), (sg * 1.98, BY + q, 6.76), .24, 'wood', .2)
        # drum bearings on the shoulders
        bar(b, (sg * .62, -2.55, 7.45), (sg * .62, -2.05, 8.42), .26, 'oxlight', .20, ()); bar(b, (sg * .62, -1.55, 7.35), (sg * .62, -2.0, 8.42), .26, 'oxlight', .20, ()); disc(b, (sg * .72, -2.05, 8.38), .30, .16, sg=sg)
        rope_top = [(sg * BX, BY - .55, BZ + BR * .93), (sg * .30, -2.1, 8.76)]; chain(b, rope_top[0], rope_top[1], .10, .10, 'oxdark'); chain(b, (sg * BX, BY - .9, BZ - BR * .84), (sg * .30, -2.0, 8.02), .16, .10, 'oxdark'); chain(b, (sg * BX, BY + BR * .97, BZ - .2), (sg * 1.75, 3.9, 6.85), .18, .11, 'oxlight')
    b.rod((-1.95, BY, BZ), (1.95, BY, BZ), .15, 'oxlight', seg=12)
def drum(b):
    with b.at((0, 0, 0), (0, 90, 0)):
        b.lathe((0, 0, 0), [(.44, -.56), (.44, -.44), (.33, -.42), (.33, .42), (.44, .44), (.44, .56)], 'wood', 20, smooth=False); [b.torus((0, 0, z), .36, .05, 'oxdark', seg=16, sec=5) for z in (-.36, -.24, -.12, 0, .12, .24, .36)]
def tail(b):
    b.ball((0, 5.30, 5.12), (1.22, .62, 1.12), 'oxplate', 20, 12); [rivet(b, (math.sin(TAU * i / 12) * .80, 5.77, 5.12 + math.cos(TAU * i / 12) * .74), .06) for i in range(12)]; b.ball((0, 5.80, 5.70), (.30, .22, .26), 'oxlight', 12, 7)
    b.tube([(0, 5.62, 5.75), (0, 6.05, 5.72), (.05, 6.42, 5.25), (.10, 6.55, 4.5), (.12, 6.62, 3.85), (.16, 6.85, 3.35)], [.17, .15, .12, .10, .085, .07], 'leather', 8)
    for i in range(14): a = TAU * i / 14; b.tube([(.16, 6.85, 3.42), (.16 + math.cos(a) * .20, 6.93 + math.sin(a) * .17, 2.98), (.18 + math.cos(a) * .07, 7.12 + math.sin(a) * .06, 2.38 - .16 * (i % 3))], [.05, .075, .012], 'darkleather', 5)


def moving(A, kind):
    """Every wheel is a part of its own. In the open model only the winding gear may turn."""
    road, wind = ('wheel_', 'gear_') if kind == 'roll' else ('road_', 'wheel_')
    for sg in (1, -1):
        for i, y in enumerate(WY): s = A.part(f'{road}{"L" if sg > 0 else "R"}{i}', (sg * WX, y, WR)); s.ao = False; cartwheel(s, WR, .40)
        s = A.part(f'wheel_wind{sg}', (sg * BX, BY, BZ)); s.ao = False; cartwheel(s, BR, .34, pegs=True)
        s = A.part(f'wheel_cogA{sg}', (sg * 2.26, 2.62, 5.62)); s.ao = False; cog(s, .62, .18, 20)
        s = A.part(f'wheel_cogB{sg}', (sg * 2.22, 2.35, 6.72)); s.ao = False; cog(s, .46, .16, 10, 'oxlight')
        s = A.part(f'wheel_cogC{sg}', (sg * 2.16, -1.9, 5.05)); s.ao = False; cog(s, .44, .16, 10)
    s = A.part('wheel_drum', (0, -2.05, 8.38)); s.ao = False; drum(s)


def standing(A, swing):
    b = A.part(); b.ao = False; trough(b); belly(b); works(b); plates(b, swing); neck(b); legs(b); axles(b); windframe(b); tail(b)
    with b.at(*HEAD): head(b); drill(b, (0, -.50, 1.02), (0, -1, .42))
    mouthgun(b, (0, -6.35, 5.48), 6)
    for sg in (1, -1):  # crank from the flank gears to the winding wheel, reins from the jaw
        b.beam((sg * 2.42, 2.62, 5.62), (sg * 2.38, 1.75, 7.1), .20, 'oxlight', h=.10); disc(b, (sg * 2.40, 1.75, 7.1), .16, .1, sg=sg); chain(b, (sg * .92, -7.15, 5.55), (sg * 1.25, -4.55, 5.25), .55, .11, 'oxlight')
    return b


@asset('iron_ox', 'siege', 'The Iron Ox')
def _(A): standing(A, 0); moving(A, 'roll')


@asset('iron_ox_open', 'siege', 'The Iron Ox, being wound')
def _(A):
    b = standing(A, 1.0); moving(A, 'open')
    spring(b, 0, 3.55, 5.75, 1.42, 1); spring(b, -.36, 3.55, 5.75, 1.42, -1); b.rod((-1.7, 3.55, 5.75), (1.7, 3.55, 5.75), .14, 'oxbrass', seg=10)  # the great spring, bare
    with b.at((.3, -2.9, 6.0)): cog(b, 1.25, .26, 30)
    for sg in (1, -1):  # what the winders need: a gallery beside each wheel and a ladder
        for y in (-.05, 3.1): b.beam((sg * 1.9, y, 6.5), (sg * 3.05, y, 6.5), .16, 'wood'); b.beam((sg * 3.0, y, 6.45), (sg * 2.1, y, 5.6), .12, 'wood')
        for i in range(4): b.beam((sg * (2.15 + .26 * i), -.35, 6.62), (sg * (2.15 + .26 * i), 3.4, 6.62 + .02 * (i % 2)), .24, 'plank', h=.07)
        p, q = V3((sg * 3.05, 2.2, 6.7)), V3((sg * 4.0, 2.2, 0)); [b.rod(p + V3((0, e, .5)), q + V3((0, e, 0)), .055, 'plank', seg=6) for e in (-.27, .27)]
        for i in range(15): c = p.lerp(q, (i + .4) / 15); b.rod(c - V3((0, .27, 0)), c + V3((0, .27, 0)), .035, 'wood', seg=5)


@asset('iron_ox_wreck', 'siege', 'The Iron Ox, broken')
def _(A):
    b = A.part(); b.ao = False; R = b.r
    with b.at((0, .3, -2.42), (5, 13, 0)):  # the body lies on its belly, front wheels gone, plates torn off
        trough(b, True); belly(b, {(1, 1, 0), (2, 1, 0), (4, -1, 0)}); works(b)
        for n in PETALS:
            for sg in (1, -1):
                if (n, sg) in (('shoulder', 1), ('chine', 1), ('loin', 1), ('croup', 1), ('chine', -1), ('withers', 1), ('rump', 1), ('loin', -1)): continue
                petal(b, n, sg, .22 if n in ('hip', 'shoulder') else 0)
        tail(b)
        for x in (-1.62, -.46): bar(b, (x, BY - 1.32, 6.8), (x, BY - .1, BZ + .1), .26, 'char', .24); bar(b, (x, BY + 1.32, 6.8), (x, BY + .1, BZ + .1), .26, 'wood', .24)
        bar(b, (.46, BY + 1.32, 6.8), (.52, BY + .75, 7.9), .26, 'char', .24); bar(b, (1.6, BY - 1.3, 6.7), (1.8, BY - .9, 7.6), .26, 'char', .24)
        with b.at((-BX, BY, BZ - .15), (0, 9, 0)): cartwheel(b, BR, .34, broken=(20, 118), pegs=True)
        b.tube([(math.cos(q * TAU) * lerp(.15, 1.25, q / 5), .9 + math.sin(q * TAU) * lerp(.15, 1.25, q / 5) * .8, 6.4 + q * .42) for q in [i / 20 for i in range(101)]], .055, 'oxspring', 6)  # the great spring has jumped out
    with b.at((3.55, 3.3, .30), (0, 80, 24)): cartwheel(b, BR, .34, broken=(200, 262), pegs=True)
    with b.at((-WX - .1, WY[1], WR - .02), (0, 10, 0)): cartwheel(b, WR, .40)
    with b.at((WX + .35, WY[1] + .3, WR - .22), (0, -24, 8)): cartwheel(b, WR, .40, broken=(230, 300))
    with b.at((3.9, -3.5, .28), (0, 86, 0)): cartwheel(b, WR, .40)
    with b.at((-3.5, -4.0, .75), (0, 62, -20)): cartwheel(b, WR, .40, broken=(60, 170))
    with b.at((.55, -5.15, 1.45), (4, -17, 13)): head(b, (1, .5), 6); drill(b, (0, -.42, .98), (0, -1, .52), 4.1)
    mouthgun(b, (-1.9, -5.4, .46), 0)
    for n, sg, at, rot in (('shoulder', 1, (1.9, -.4, -6.95), (0, 20, 16)), ('chine', 1, (3.0, -1.2, -6.6), (0, 8, 40)), ('withers', 1, (.8, -4.6, -7.1), (8, -6, -20)), ('loin', 1, (3.6, .6, -6.5), (0, 4, -14)), ('chine', -1, (-3.3, .9, -6.6), (0, -6, 24)), ('rump', 1, (.6, 3.4, -6.4), (0, 30, 10))): petal(b, n, sg, drop=(at, rot))
    for _ in range(46):
        a, d = R.uniform(0, TAU), R.uniform(2.6, 5.4); x, y = math.cos(a) * d * .85, math.sin(a) * d * 1.25; L = R.uniform(.5, 1.9); q = R.uniform(0, TAU); b.beam((x, y, .10), (x + math.cos(q) * L, y + math.sin(q) * L, R.uniform(.1, .5)), R.uniform(.10, .22), R.choice(['plank', 'wood', 'char', 'char']), h=.09)
    for _ in range(30):
        a, d = R.uniform(0, TAU), R.uniform(2.8, 5.6); s_ = R.uniform(.2, .6); b.box((math.cos(a) * d * .85, math.sin(a) * d * 1.25, .02), (s_ * 1.3, s_, .06), R.choice(['oxplate', 'oxlight', 'oxdark']), rot=(R.uniform(-14, 14), R.uniform(-14, 14), R.uniform(0, 180)))
    for x, y, r in ((2.6, .3, .5), (-2.9, -1.6, .42)): 
        with b.at((x, y, .12), (0, -84, R.uniform(0, 90))): cog(b, r, .16, 10 if r < .45 else 20)
