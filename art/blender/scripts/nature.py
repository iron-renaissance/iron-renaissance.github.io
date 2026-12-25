"""Trees that grow: trunk, boughs, branches and twigs, with leaf sprays only at the twig ends, so light and sky show through the crown."""
from kit import *
import random
MATS.update({
    'gold1': ((.42, .235, .030), .9, 0, None, 1), 'gold2': ((.30, .115, .018), .9, 0, None, 1), 'rust': ((.25, .050, .016), .9, 0, None, 1),
    'olive': ((.135, .150, .085), .85, 0, None, 1), 'olive2': ((.215, .225, .150), .85, 0, None, 1), 'birchleaf': ((.150, .180, .040), .9, 0, None, 1), 'birchbark': ((.52, .50, .45), .85, 0, 'noise', 9),
    'leaf3': ((.040, .072, .020), .9, 0, None, 1), 'palm': ((.085, .125, .030), .75, 0, None, 1), 'palm2': ((.150, .165, .050), .75, 0, None, 1), 'snow': ((.80, .84, .90), .7, 0, None, 1), 'deadwood': ((.20, .165, .125), .95, 0, 'noise', 7)})
V = Vector


def spray(r, out, p, d, size, leaf, n, mats, shade):
    """One twig's worth of leaves: small folded cards fanned along the twig, lying roughly level the way real leaves catch light."""
    side = d.cross(V((0, 0, 1))); side = side.normalized() if side.length > .05 else V((1, 0, 0)); up = side.cross(d).normalized()
    for i in range(n):
        t = r.uniform(-.55, 1); w = (1 - abs(t) ** 2 * .75) * size; q = p + d * (t * size) + side * (r.uniform(-1, 1) * w * .85) + up * (r.uniform(-1, 1) * w * .42)
        nn = (V((0, 0, 1)) * .8 + (q - p).normalized() * .55 + V((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))) * .75).normalized(); u = nn.orthogonal().normalized(); u.rotate(Matrix.Rotation(r.uniform(0, TAU), 3, nn)); v = nn.cross(u); k = leaf * r.uniform(.65, 1.3)
        g = out.setdefault(r.choice(mats), ([], [], [])); o = len(g[0]); g[0].extend([q - u * k, q - v * k * .52 + nn * k * .16, q + u * k, q + v * k * .52 + nn * k * .16]); g[1].append([o, o + 1, o + 2, o + 3]); g[2].append(shade * r.uniform(.68, 1.34))


def grow(b, seed, h=5.2, trunk=.24, fork=.32, spread=1.9, boughs=7, kids=5, twigs=5, leaf=.085, n=17, size=.36, mats=('leaf', 'leaf', 'leaf2', 'leaf3'), bark='bark', lift=.75, lean=.12, droop=0.0, bare=False, round_=1.0):
    r = random.Random(seed); out = {}; top = V((r.uniform(-1, 1) * lean * h, r.uniform(-1, 1) * lean * h, h * .80)); c0 = top * .5 + V((0, 0, h * .24))
    ax = lambda t: V((top.x * t * t + .05 * math.sin(t * 5 + seed), top.y * t * t + .05 * math.sin(t * 4 + seed * 2), h * .80 * t))
    b.tube([ax(i / 7) for i in range(8)], [trunk * (1 - .80 * i / 7) + (trunk * .42 if i == 0 else 0) for i in range(8)], bark, 10, jit=.2)
    for i in range(6): a = i * TAU / 6 + r.uniform(-.3, .3); L = trunk * r.uniform(2.2, 3.6); b.tube([V((math.cos(a) * trunk * .5, math.sin(a) * trunk * .5, trunk * 1.5)), V((math.cos(a) * L * .55, math.sin(a) * L * .55, trunk * .42)), V((math.cos(a) * L, math.sin(a) * L, -.04))], [trunk * .55, trunk * .36, trunk * .10], bark, 6, jit=.2)
    tips = []
    def arc(p, d, L, bend, w): m = p + d * L * .5 + V((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-.4, .6))) * L * w; e = p + d * L + V((0, 0, bend * L)); return [p, m, e]
    for i in range(boughs):
        t = fork + (1 - fork) * (i + r.uniform(0, .7)) / boughs; a = i * 2.4 + seed + r.uniform(-.35, .35); prof = math.sin(math.pi * min(1, .22 + .80 * (t - fork) / (1 - fork))) ** .7; L = spread * (.42 + .62 * prof * round_) * r.uniform(.78, 1.16); d = V((math.cos(a), math.sin(a), lift * (.35 + 1.1 * t))).normalized(); P = arc(ax(min(t, .98)), d, L, -.04 - droop, .10); w0 = trunk * (.52 - .30 * t); b.tube(P, [w0, w0 * .66, w0 * .30], bark, 7, jit=.2)
        for j in range(kids):
            s = .34 + .66 * (j + r.uniform(.1, .9)) / kids; p = P[0].lerp(P[1], s * 2) if s < .5 else P[1].lerp(P[2], s * 2 - 1); d2 = (d + V((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-.25, .75) - droop)) * .95).normalized(); L2 = L * r.uniform(.28, .50); Q_ = arc(p, d2, L2, -.05 - droop, .12); b.tube(Q_, [w0 * .30, w0 * .19, w0 * .08], bark, 5, jit=.2)
            for k in range(twigs):
                s2 = .3 + .7 * (k + 1) / twigs; q = Q_[0].lerp(Q_[1], s2 * 2) if s2 < .5 else Q_[1].lerp(Q_[2], s2 * 2 - 1); d3 = (d2 + V((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-.3, .7) - droop * 1.6)) * 1.0).normalized(); e = q + d3 * L2 * r.uniform(.35, .62); b.tube([q, e], [w0 * .085 + .006, .006], bark, 4, jit=.2); tips.append((e, d3))
    if not bare:
        far = max((p - c0).length for p, _ in tips)
        for p, d in tips: o = min(1, (p - c0).length / far); lum = (.46 + .62 * o ** 1.4) * (.80 + .30 * max(0, min(1, (p.z - h * .30) / (h * .65)))) * r.uniform(.84, 1.14); spray(r, out, p, d, size * r.uniform(.78, 1.25), leaf, n, mats, lum)
        for m, (vs, fs, ti) in out.items(): b.add(vs, fs, m, tints=ti)


def litter(b, r, R_, mats, n=70):
    """Fallen leaves, saplings and grass that tie the tree to its ground."""
    vs, fs, ti = {}, {}, {}
    for _ in range(n): a, q = r.uniform(0, TAU), R_ * r.random() ** .6; b.r.random(); m = r.choice(mats); g = vs.setdefault(m, []); o = len(g); k = r.uniform(.03, .06); x, y = math.cos(a) * q, math.sin(a) * q; t = r.uniform(0, TAU); c, s = math.cos(t) * k, math.sin(t) * k; g += [V((x - c, y - s, .02)), V((x + s * .5, y - c * .5, .03)), V((x + c, y + s, .02)), V((x - s * .5, y + c * .5, .03))]; fs.setdefault(m, []).append([o, o + 1, o + 2, o + 3]); ti.setdefault(m, []).append(r.uniform(.5, 1.1))
    for m in vs: b.add(vs[m], fs[m], m, tints=ti[m])
    for _ in range(5): a, q = r.uniform(0, TAU), r.uniform(.3, R_); b.grass((math.cos(a) * q, math.sin(a) * q, 0), 9, r.uniform(.14, .30), .16, r.choice(['leaf', 'leaf2']))


def reg(name, label, fall=('leaf2', 'gold2'), **kw):
    for i in range(4):
        def _(A, i=i): b = A.part(); b.ao = False; k = dict(kw); s = 11 + i * 7.3 + len(name); r = random.Random(s); [k.__setitem__(q, k[q] * r.uniform(*z)) for q, z in (('h', (.88, 1.14)), ('spread', (.86, 1.16))) if q in k]; grow(b, s, **k); litter(b, r, k.get('spread', 1.9) * .8, list(fall))
        asset(f'{name}{i}', 'nature', f'{label} {i + 1}')(_)
reg('t_oak', 'Oak', h=5.3, spread=2.0); reg('t_oak_large', 'Great oak', h=8.0, trunk=.42, spread=3.3, boughs=10, kids=6, twigs=6, size=.46, n=19, leaf=.10, fork=.26)
reg('t_beech', 'Beech', h=6.6, trunk=.20, spread=1.6, boughs=10, fork=.24, lift=1.2, mats=('birchleaf', 'leaf2', 'leaf'))
reg('t_birch', 'Birch', h=6.2, trunk=.13, spread=1.25, boughs=10, fork=.30, lift=1.3, droop=.22, leaf=.065, mats=('birchleaf', 'leaf2'), bark='birchbark')
reg('t_autumn', 'Autumn oak', h=5.5, spread=2.0, mats=('gold1', 'gold2', 'gold1', 'rust'), fall=('gold1', 'gold2', 'rust')); reg('t_maple', 'Maple', h=5.9, spread=1.8, mats=('rust', 'gold2', 'rust'), fall=('rust', 'gold2'))
reg('t_olive', 'Olive tree', h=3.7, trunk=.27, spread=1.7, boughs=7, fork=.22, leaf=.055, n=20, mats=('olive', 'olive2', 'olive'), lean=.22, fall=('olive', 'gold2')); reg('t_dead', 'Dead tree', h=4.6, spread=1.7, twigs=4, bare=True, bark='deadwood', fall=('gold2', 'rust'))
reg('t_pink', 'Pink blossom tree', h=4.0, trunk=.16, spread=1.5, mats=('pink', 'blossom', 'pink', 'leaf2'), leaf=.06, n=20, fall=('pink', 'blossom')); reg('t_white', 'White blossom tree', h=4.0, trunk=.16, spread=1.5, mats=('blossom', 'blossom', 'leaf2'), leaf=.06, n=20, fall=('blossom', 'leaf2'))


def conifer(b, seed, h=6.6, R0=1.65, snow=0, mats=('pine', 'pine', 'leaf3')):
    """Spruce: whorls of drooping boughs, each a flat fan of needled twigs, with gaps between the layers."""
    r = random.Random(seed); b.tube([V((0, 0, -.05)), V((.03, .02, h * .5)), V((0, 0, h))], [.17, .11, .015], 'bark', 8, jit=.2); out = {}; z = h * .13
    while z < h * .975:
        t = z / h; R_ = R0 * (1 - t) ** .82 * r.uniform(.80, 1.14) + .10; m = max(4, int(5 + 4 * (1 - t))); a0 = r.uniform(0, TAU)
        for i in range(m):
            if r.random() < .07: continue
            a = a0 + TAU * i / m + r.uniform(-.24, .24); L = R_ * r.uniform(.72, 1.14); d = V((math.cos(a), math.sin(a), 0)); s = V((-d.y, d.x, 0)); q = lambda u: V((0, 0, z)) + d * L * u + V((0, 0, L * (.10 * u - .55 * u * u + .24 * u ** 3))); b.tube([q(0), q(.5), q(1)], [.028, .018, .005], 'bark', 4); k = max(5, int(L * 11)); sh = r.uniform(.72, 1.22)
            for j in range(k):
                u = (j + 1) / k
                for e in (-1, 1, 0) if j == k - 1 else (-1, 1):
                    p = q(u * .96); w = (L * .42 * (1.05 - u) + .10) * r.uniform(.75, 1.2); dr = (s * e + d * (.75 if e else 1.3)).normalized(); tip = p + dr * w + V((0, 0, -w * r.uniform(.18, .45))); x = dr.cross(V((0, 0, 1))).normalized() * (.045 + .03 * (1 - t)); mt = 'snow' if snow and r.random() < snow * (.45 + .55 * u) else r.choice(mats); g = out.setdefault(mt, ([], [], [])); o = len(g[0]); g[0].extend([p, p.lerp(tip, .45) + x + V((0, 0, -.03)), tip, p.lerp(tip, .45) - x + V((0, 0, -.03))]); g[1].append([o, o + 1, o + 2, o + 3]); g[2].append((1 if mt == 'snow' else sh * (.48 + .70 * u)) * r.uniform(.82, 1.2))
        z += h * (.043 + .018 * (1 - t)) * r.uniform(.8, 1.2)
    for mt, (vs, fs, ti) in out.items(): b.add(vs, fs, mt, tints=ti)


def palm(b, seed, h=5.6):
    r = random.Random(seed); lx, ly = r.uniform(-1.1, 1.1), r.uniform(-1.1, 1.1); ax = lambda t: V((lx * t * t, ly * t * t, h * t)); b.tube([ax(i / 14) for i in range(15)], [(.21 if i == 0 else .145 - .03 * i / 14) * (1.10 if i % 2 else .94) for i in range(15)], 'deadwood', 9, jit=.2); c = ax(1); out = {}
    for i in range(6): a = i * 1.1; b.ball(c + V((math.cos(a) * .15, math.sin(a) * .15, -.16)), .075, 'brown', 7, 5)
    for i in range(19):
        a = i * 2.4; e = .95 - 1.25 * (i / 18); L = r.uniform(1.9, 2.5); d = V((math.cos(a), math.sin(a), 0)); s = V((-d.y, d.x, 0)); q = lambda u: c + d * L * (u * math.cos(e * .6)) + V((0, 0, L * (e * u - (.95 + .25 * e) * u * u * .9))); b.tube([q(0), q(.35), q(.7), q(1)], [.030, .022, .013, .004], 'palm2', 4); sh = .62 + .5 * (1 - i / 18)
        for j in range(26):
            u = .10 + .88 * j / 25; p = q(u); f = (q(min(1, u + .03)) - p).normalized()
            for k in (-1, 1): w = .58 * math.sin(math.pi * min(1, .18 + u * .80)) * r.uniform(.8, 1.1); tip = p + s * k * w + f * w * .55 + V((0, 0, -w * .38)); x = f * .030; g = out.setdefault(r.choice(['palm', 'palm', 'palm2']), ([], [], [])); o = len(g[0]); g[0].extend([p - x, p.lerp(tip, .5) + x + V((0, 0, .02)), tip, p.lerp(tip, .5) - x]); g[1].append([o, o + 1, o + 2, o + 3]); g[2].append(sh * r.uniform(.75, 1.2))
    for m, (vs, fs, ti) in out.items(): b.add(vs, fs, m, tints=ti)


for i in range(4):
    asset(f't_pine{i}', 'nature', f'Spruce {i + 1}')(lambda A, i=i: conifer(A.part(), 5 + i * 3.7, (6.6, 7.6, 5.6, 8.2)[i], (1.65, 1.75, 1.6, 1.7)[i]))
    asset(f't_snowpine{i}', 'nature', f'Snowy spruce {i + 1}')(lambda A, i=i: conifer(A.part(), 5 + i * 3.7, (6.6, 7.6, 5.6, 8.2)[i], (1.65, 1.75, 1.6, 1.7)[i], .55))
    asset(f't_cypress{i}', 'nature', f'Cypress {i + 1}')(lambda A, i=i: grow(A.part(), 40 + i, h=(5.4, 6.2, 4.9, 5.8)[i], trunk=.12, fork=.08, spread=.62, boughs=26, kids=4, twigs=3, leaf=.045, n=22, size=.24, mats=('pine', 'leaf3', 'leaf'), lift=2.6, lean=.01))
    asset(f't_palm{i}', 'nature', f'Palm {i + 1}')(lambda A, i=i: palm(A.part(), 60 + i * 5, (5.6, 6.6, 4.8, 6.1)[i]))
