"""Fire, smoke, explosions, muzzle flashes and dust as animated sprites: small 3D smoke volumes, lit and drawn with numpy.
Run: Blender -b --factory-startup -P fx.py -- <out dir>     (writes fx.rgba + fx.json; packed by fx.sh)"""
import sys, os, json, math
import numpy as np
from concurrent.futures import ThreadPoolExecutor

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '.'

def noise(shape, beta, seed, lo=0.0, stretch=(1, 1, 1)):
    """Tiling fractal noise, unit deviation."""
    r = np.random.default_rng(seed); f = np.fft.rfftn(r.standard_normal(shape).astype('f4')); k = [np.fft.fftfreq(n) * n * s for n, s in zip(shape[:2], stretch)] + [np.fft.rfftfreq(shape[2]) * shape[2] * stretch[2]]
    q = np.sqrt(k[0][:, None, None] ** 2 + k[1][None, :, None] ** 2 + k[2][None, None, :] ** 2); q[0, 0, 0] = 1; m = q ** -beta * (q >= lo); m[0, 0, 0] = 0; n = np.fft.irfftn(f * m, s=shape, axes=(0, 1, 2)).astype('f4'); return n / n.std()

def blobs(shape, bl):
    """bl: x, y, z, radius, heat in units of the frame height; y up. Returns body and heat fields."""
    H, W, D = shape; F = np.full(shape, -1.2, 'f4'); T = np.zeros(shape, 'f4')
    for x, y, z, r, h in bl:
        c = (y * H, x * H + W / 2, z * H + D / 2); R = r * H * 1.9; sl = tuple(slice(max(0, int(a - R)), min(n, int(a + R) + 1)) for a, n in zip(c, shape))
        if any(s.stop <= s.start for s in sl): continue
        g = np.ogrid[sl]; d = 1 - np.sqrt((g[0] - c[0]) ** 2 + (g[1] - c[1]) ** 2 + (g[2] - c[2]) ** 2).astype('f4') / (r * H); F[sl] = np.maximum(F[sl], d); T[sl] = np.maximum(T[sl], h * np.clip(d + .55, 0, 1))
    return F, T

FIRE = (np.array([0, .16, .34, .56, .85, 1.2, 1.6]), np.array([(0, 0, 0), (.14, .008, .001), (.75, .085, .007), (1.7, .40, .035), (2.6, 1.1, .17), (3.4, 2.3, .85), (4, 3.6, 2.6)]))
def heat(t): return np.stack([np.interp(t, FIRE[0], FIRE[1][:, i]) for i in range(3)], -1).astype('f4')

def draw(D, T, col, k=.20, amb=.30, glow=1.0, sun=1.05, soak=.10):
    """D density 0..1, T heat; the light comes from the upper left front, the viewer looks along the last axis."""
    H, W, Z = D.shape; S = np.zeros_like(D); s = np.zeros((W, Z), 'f4')
    for y in range(H - 2, -1, -1):
        s = s + D[y + 1]
        if y % 2: s = np.roll(s, 1, 0); s[0] = 0
        if y % 2: s = np.roll(s, 1, 1); s[:, 0] = 0
        S[y] = s
    li = amb + sun * np.exp(-S * soak); tr = np.exp(-np.cumsum(D, 2) * k); a = np.concatenate([np.ones((H, W, 1), 'f4'), tr[..., :-1]], 2) - tr
    al = a.sum(2); c = np.stack([(a * (li * q + (1.05 - li).clip(0) * .035 * w)).sum(2) for q, w in zip(col, (.7, .9, 1.25))], -1)
    if T is not None: e = heat(T); c += (a[..., None] * e).sum(2) * glow; al = np.maximum(al, np.clip((a * T).sum(2) * 1.5, 0, 1))
    c /= np.maximum(al, .02)[..., None]; c = c / (1 + c * .26) * 1.12; c = np.where(c < .0031308, c * 12.92, 1.055 * np.clip(c, 1e-6, None) ** (1 / 2.4) - .055)
    f = np.dstack([np.clip(c, 0, 1), np.clip(al * 1.02 - .01, 0, 1)]); g = lambda n, m: np.clip(np.minimum(np.arange(n), n - 1 - np.arange(n)) / m, 0, 1); f[..., 3] *= g(H, 5)[:, None] * g(W, 6)[None]; return f[::-1]

def run(n, fn):
    with ThreadPoolExecutor(4) as ex: return list(ex.map(fn, range(n)))
ease = lambda t, k: 1 - math.exp(-k * t)

def blast(seed, n=24):
    sh = (184, 184, 120); r = np.random.default_rng(seed); N1 = np.abs(noise(sh, 2.35, seed, 3)); N2 = noise(sh, 2.6, seed + 1, 2); v = r.standard_normal((46, 3)); v /= np.linalg.norm(v, axis=1)[:, None]; v[:, 1] = np.abs(v[:, 1]) * 1.05 - .12; sp = r.uniform(.35, 1, 46); rr = r.uniform(.7, 1.2, 46); hh = r.uniform(.75, 1.15, 46)
    def fr(i):
        t = (i + .6) / n; R = .33 * ease(t, 7); up = .20 * t ** .8; q = [(v[j, 0] * R * sp[j] * 1.12, .24 + v[j, 1] * R * sp[j] + up * (.5 + .7 * sp[j]), v[j, 2] * R * sp[j] * .8, rr[j] * (.05 + .085 * ease(t, 5) + .03 * t), hh[j]) for j in range(46)]
        F, T = blobs(sh, q); body = F + .95 - .62 * N1 + .10 * N2 - 1.5 * max(0, t - .42) ** 1.25; D = np.clip(body * 2.6 - .55, 0, 1); T = T * np.clip(1.75 * math.exp(-t * 3.4) + .30 * N2 * (t > .04) - .55 * t - .05, 0, 1.6); return draw(D, T, (.115, .100, .088), .16, .30, 1.15, 1.0, .10)
    return run(n, fr)

def puff(seed, n=18):
    sh = (112, 112, 80); r = np.random.default_rng(seed); N1 = np.abs(noise(sh, 2.3, seed, 2)); N2 = noise(sh, 2.5, seed + 1, 2); v = r.uniform(-1, 1, (11, 3)); rr = r.uniform(.75, 1.25, 11)
    def fr(i):
        t = (i + .5) / n; R = .10 + .16 * ease(t, 3); q = [(v[j, 0] * R, .40 + v[j, 1] * R * .75 + .12 * t, v[j, 2] * R * .8, rr[j] * (.115 + .085 * ease(t, 3)), 0) for j in range(11)]; F, _ = blobs(sh, q)
        return draw(np.clip((F + .85 - .62 * N1 + .12 * N2 - 1.55 * max(0, t - .18) ** 1.1) * 1.9 - .4, 0, 1) * (1 - .45 * t), None, (.62, .60, .575), .15, .36, 1, .95, .075)
    return run(n, fr)

def plume(seed, n=24):  # each cloud climbs through the whole column once a loop, so the end meets the start
    sh = (208, 136, 88); r = np.random.default_rng(seed); N1 = np.abs(noise(sh, 2.35, seed, 3)); m = 30; ph = (np.arange(m) + r.uniform(-.3, .3, m)) / m; ox, oz, rr = r.uniform(-1, 1, m), r.uniform(-1, 1, m), r.uniform(.8, 1.25, m)
    def fr(i):
        q = []
        for j in range(m): f = (ph[j] + i / n) % 1; w = .012 + .075 * f; q.append((-.17 + .27 * f ** 1.5 + ox[j] * w, .05 + .80 * f, oz[j] * w, rr[j] * (.036 + .085 * f ** .8), 0))
        F, _ = blobs(sh, q); y = (np.arange(sh[0]) / sh[0])[:, None, None].astype('f4'); N = np.roll(N1, round(sh[0] * i / n), 0)
        return draw(np.clip((F + .80 - .60 * N - .95 * np.clip(y - .42, 0, 1) ** 1.2) * 2.0 - .4, 0, 1) * (1 - .55 * y), None, (.105, .096, .088), .17, .20, 1, 1.9, .14)
    return run(n, fr)

def cubic(a, k):
    """Smoothly enlarge a grid k times along its first two axes."""
    for ax in (0, 1):
        n = a.shape[ax]; m = int(round(n * k)); x = (np.arange(m) + .5) / k - .5; i = np.floor(x).astype(int); t = (x - i).astype('f4'); w = (-.5 * t ** 3 + t ** 2 - .5 * t, 1.5 * t ** 3 - 2.5 * t ** 2 + 1, -1.5 * t ** 3 + 2 * t ** 2 + .5 * t, .5 * t ** 3 - .5 * t ** 2); sh = [1, 1, 1]; sh[ax] = m
        a = sum(np.take(a, np.clip(i + o - 1, 0, n - 1), ax) * w[o].reshape(sh) for o in range(4))
    return a.clip(0).astype('f4')

GRID = sys.argv[sys.argv.index('--') + 2] if '--' in sys.argv and len(sys.argv) > sys.argv.index('--') + 2 else OUT
# flame colour by heat: dull red edges, orange body, yellow core; linear light
EMBER = (np.array([0, .08, .22, .42, .68, 1.0, 1.4]), np.array([(.05, .004, 0), (.55, .030, .0), (1.7, .13, .006), (3.2, .38, .018), (4.6, .78, .050), (5.6, 1.35, .16), (6, 2.4, .6)]))
def sim(name, px, smoke=1.0, fire=1.0, fade=0, soot=(.055, .049, .045), n=None):
    """Frames of a fluid simulation from fire.py, lit by the low sun and by its own flames. The end melts into the start, so it loops."""
    z = np.load(os.path.join(GRID, name + '.npz')); D0, F0 = z['D'].astype('f4'), z['F'].astype('f4'); N = len(D0) - fade; cut = 0 if name == 'blast' else int(D0.shape[1] * .055); D0, F0 = D0[:, cut:], F0[:, cut:]; k = px / D0.shape[1]; dz = 1 / D0.shape[1] * 60; rng = np.random.default_rng(5); grain = noise((px, int(round(D0.shape[2] * k)), D0.shape[3]), 1.9, 7, 5)
    def one(i):
        D, F = cubic(D0[i], k), cubic(F0[i], k); g = np.roll(grain, round(i * px / N), 0); D = D * np.clip(1 + .38 * g, .15, 2); F = F * np.clip(1 + .20 * g, .3, 1.7); W = D.shape[1]; soak = D * smoke * dz; S = np.zeros_like(D); s = np.zeros(D.shape[1:], 'f4')
        for y in range(px - 2, -1, -1):
            s = s + soak[y + 1]
            if y % 3 == 0: s = np.roll(s, 1, 0); s[0] = 0
            S[y] = s
        hot = np.clip(F, 0, 1.6); body = soak * .55 + hot * fire * dz * .30; tr = np.exp(-np.cumsum(body, 2)); a = np.concatenate([np.ones(D.shape[:2] + (1,), 'f4'), tr[..., :-1]], 2) - tr; al = a.sum(2); li = .20 + 1.15 * np.exp(-S * .22 * k ** -1)
        H = np.clip(hot * .98, 0, 1.4); e = np.stack([np.interp(H, EMBER[0], EMBER[1][:, c]) for c in range(3)], -1).astype('f4'); mix = np.clip(hot * 6, 0, 1); near = hot.max(2); r = max(4, px // 14); near = box(near, r); c = np.stack([(a * ((1 - mix) * (li * soot[q] * 2.0 + near[..., None] * (.55, .16, .025)[q]) + mix * e[..., q] * 1.0)).sum(2) for q in range(3)], -1)
        return c, al  # light already multiplied by cover
    with ThreadPoolExecutor(3) as ex: fr = list(ex.map(one, range(len(D0))))
    out = []
    for i in range(N):
        c, al = fr[i]
        if fade and i < fade: t = (i + 1) / (fade + 1); c2, a2 = fr[N + i]; c, al = c * t + c2 * (1 - t), al * t + a2 * (1 - t)
        c = c / np.maximum(al, .02)[..., None]; c = c / (1 + c * .24) * 1.1; c = np.where(c < .0031308, c * 12.92, 1.055 * np.clip(c, 1e-6, None) ** (1 / 2.4) - .055); g = lambda n, m: np.clip(np.minimum(np.arange(n), n - 1 - np.arange(n)) / m, 0, 1); al = np.clip(al * 1.04 - .02, 0, 1); al = al * np.clip((al.shape[0] - np.arange(al.shape[0])) / (px * .16), 0, 1)[:, None] * g(al.shape[1], 5)[None] * (np.clip((np.arange(al.shape[0]) + 1) / (px * .13), 0, 1) ** .8)[:, None]
        f = np.dstack([np.clip(c, 0, 1), al]); f[f[..., 3] < .012] = 0; out.append(f[::-1])
    return out[:n] if n else out
def box(a, r):
    for ax in (0, 1):
        for _ in range(2): c = np.cumsum(np.pad(a, [(r + 1, r) if q == ax else (0, 0) for q in (0, 1)], mode='edge'), ax); n = a.shape[ax]; a = (np.take(c, np.arange(n) + 2 * r + 1, ax) - np.take(c, np.arange(n), ax)) / (2 * r + 1)
    return a

def muzzle(seed, n=8):  # points right
    sh = (96, 192, 64); r = np.random.default_rng(seed); N1 = np.abs(noise(sh, 2.1, seed, 3)); N2 = noise(sh, 2.3, seed + 1, 2); m = 26; u = np.sort(r.uniform(0, 1, m)); ox, oz = r.normal(0, 1, m), r.normal(0, 1, m); rr = r.uniform(.7, 1.3, m)
    def fr(i):
        t = (i + .8) / n; L = 1.45 * ease(t, 6); q = [(-.88 + u[j] * L, .5 + ox[j] * (.02 + .10 * u[j] * ease(t, 5)) + .06 * t, oz[j] * (.02 + .09 * u[j]), rr[j] * (.05 + .15 * u[j] * (1.15 - .5 * u[j]) * ease(t, 5) + .06 * t), 1.15 - .45 * u[j]) for j in range(m)]
        F, T = blobs(sh, q); D = np.clip((F + .85 - .62 * N1 - 1.2 * max(0, t - .45)) * 2.4 - .5, 0, 1); g = min(1, .12 + t * 1.3); return draw(D, T * np.clip(1.5 - 3.2 * t + .32 * N2, 0, 1.5), (.52 * g, .49 * g, .46 * g), .20, .36, 1.1, 1, .09)
    return run(n, fr)

def dust(seed, n=18):
    sh = (112, 192, 96); r = np.random.default_rng(seed); N1 = np.abs(noise(sh, 2.3, seed, 3)); m = 34; a = r.uniform(0, 2 * math.pi, m); sp = r.uniform(.2, 1, m); up = r.uniform(0, 1, m) ** 1.6 * (1.25 - sp); rr = r.uniform(.7, 1.25, m)
    def fr(i):
        t = (i + .5) / n; R = .62 * ease(t, 4.5); q = [(math.cos(a[j]) * R * sp[j], .13 + .55 * up[j] * ease(t, 4) + .05 * t, math.sin(a[j]) * R * sp[j] * .5, rr[j] * (.065 + .105 * ease(t, 3.5)), 0) for j in range(m)]; F, _ = blobs(sh, q)
        return draw(np.clip((F + .85 - .62 * N1 - 1.6 * max(0, t - .25) ** 1.15) * 2.0 - .4, 0, 1) * (1 - .4 * t), None, (.40, .305, .205), .15, .34, 1, 1.0, .085)
    return run(n, fr)

SETS = dict(flame=(lambda j: sim(('blaze0', 'blaze1')[j - 1], (208, 176)[j - 1], fade=6), (1, 2)), inferno=(lambda j: sim('inferno', 288, fade=6), (1,)), plume=(plume, (3,)), puff=(puff, (4, 5)), blast=(blast, (6,)), muzzle=(muzzle, (8,)), dust=(dust, (9,)))
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); W = 2048; cells = []; x = y = rh = 0
    for k, (fn, seeds) in SETS.items():
        for j, sd in enumerate(seeds):
            fr = fn(sd); print('FX', k, j, len(fr), fr[0].shape, flush=True)
            for i, f in enumerate(fr):
                h, w = f.shape[:2]
                if x + w > W: x = 0; y += rh; rh = 0
                cells.append((k + str(j), x, y, f)); x += w; rh = max(rh, h)
    H = y + rh; A = np.zeros((H, W, 4)); J = {}
    for k, x, y, f in cells: A[y:y + f.shape[0], x:x + f.shape[1]] = f; J.setdefault(k, []).append([x, y, f.shape[1], f.shape[0]])
    (A * 255 + .5).astype('u1').tofile(os.path.join(OUT, 'fx.rgba')); json.dump(dict(w=W, h=H, sets=J), open(os.path.join(OUT, 'fx.json'), 'w')); print('FXDONE', W, H)
