"""Casts the battle and menu frames: each is a height map (brass beads, plates, rivets, leather) lit like a real object.
/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 art/ui/forge.py      no rendering, a few seconds"""
import os, math, numpy as np, OpenImageIO as oiio
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../game/public/frames'); SS = 2; R = np.random.default_rng(4)
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def blur(a, s):
    r = int(s * 3) + 1; k = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); k /= k.sum(); p = np.pad(a, ((r, r), (r, r)), mode='wrap'); p = np.apply_along_axis(lambda v: np.convolve(v, k, 'valid'), 0, p); return np.apply_along_axis(lambda v: np.convolve(v, k, 'valid'), 1, p)
def noise(h, w, sx, sy): n = R.standard_normal((h, w)); rx, ry = max(sx, .3), max(sy, .3); f = np.fft.fft2(n); u, v = np.fft.fftfreq(w)[None], np.fft.fftfreq(h)[:, None]; n = np.fft.ifft2(f * np.exp(-2 * math.pi ** 2 * ((u * rx) ** 2 + (v * ry) ** 2))).real; return n / n.std()
def grid(w, h): W, H = w * SS, h * SS; x, y = np.meshgrid((np.arange(W) + .5) / SS, (np.arange(H) + .5) / SS); return x, y
def box(x, y, w, h, i, r, cut=False):
    """Distance inside a box: positive inside. Corners are round, or clipped at 45 degrees."""
    a, b = np.abs(x - w / 2) - (w / 2 - i), np.abs(y - h / 2) - (h / 2 - i)
    if cut: return -np.maximum(np.maximum(a, b), (a + b + r) * math.sqrt(.5))
    a, b = a + r, b + r; return -(np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - r)
def bead(d, a, b): t = np.clip((d - a) / (b - a), 0, 1); return np.sqrt(np.maximum(0, 1 - (2 * t - 1) ** 2)) * (b - a) / 2 * ((d > a) & (d < b))
def light(z, rough=0):
    gy, gx = np.gradient(z * SS); n = np.dstack([-gx, -gy, np.ones_like(z)]); return n / np.linalg.norm(n, axis=2, keepdims=True)
L = np.array([-.45, -.62, .64]); L /= np.linalg.norm(L)
def brass(n, g=0, dark=1.0):
    """Polished in the light, brown in the hollows: a warm sky above, a dark room below."""
    r = 2 * n[..., 2:3] * n - np.array([0, 0, 1.0]); up = -r[..., 1] * .75 - r[..., 0] * .45; k = sm(-1, 1, up)[..., None]; lo, mid, hi = np.array([.115, .058, .020]), np.array([.52, .325, .115]), np.array([1.0, .83, .50]); c = np.where(k < .5, lo + (mid - lo) * k * 2, mid + (hi - mid) * (k * 2 - 1)); sp = np.maximum(0, (n @ L)) ** 38; return (c * (.86 + .10 * (g[..., None] if np.ndim(g) == 2 else g)) + sp[..., None] * np.array([1, .92, .7]) * .55) * dark
def lit(c, n, spec=.0, p=20): d = np.maximum(0, n @ L)[..., None]; return np.array(c) * (.34 + .92 * d) + (np.maximum(0, n @ L) ** p)[..., None] * spec
def over(img, rgb, a): a = np.clip(a, 0, 1)[..., None]; img[..., :3] = img[..., :3] * (1 - a) + rgb * a; img[..., 3:] = img[..., 3:] * (1 - a) + a
def save(n, img, q=92):
    H, W = img.shape[:2]; a = img.copy(); a[..., :3] *= 1; b = oiio.ImageBuf(np.ascontiguousarray(np.clip(np.dstack([a[..., :3], a[..., 3:]]) if a.shape[2] == 4 else a, 0, 1).astype('f'))); b.write(os.path.join(OUT, n + '.png'), 'uint8'); print(n, W, H, os.path.getsize(os.path.join(OUT, n + '.png')) // 1024, 'KB')
def edge(d, a=0, w=.8): return np.clip((d - a) / w + .5, 0, 1)
def rivets(x, y, pts, r): z = np.zeros_like(x); m = np.zeros_like(x); [(np.maximum(z, np.sqrt(np.maximum(0, r * r - (x - a) ** 2 - (y - b) ** 2)), out=z), np.maximum(m, np.clip(r - np.hypot(x - a, y - b) + .5, 0, 1), out=m)) for a, b in pts]; return z, m

def leather(n, s, col, amp=1):
    """A tile that repeats without a seam."""
    h = s * SS; g = noise(h, h, 2.2, 2.2); f = noise(h, h, 26, 26); z = -np.abs(noise(h, h, 3.4, 3.4)) * .30 * amp + g * .10 * amp; nn = np.dstack([-(np.roll(z, -1, 1) - np.roll(z, 1, 1)) * .8, -(np.roll(z, -1, 0) - np.roll(z, 1, 0)) * .8, np.ones_like(z)]); nn /= np.linalg.norm(nn, axis=2, keepdims=True)
    c = lit(np.array(col), nn, .035, 26) * (1 + .10 * f[..., None]); save(n, np.dstack([c, np.ones((h, h))]))

def panel(n, S, i, r, band, plate, fill=None):
    x, y = grid(S, S); img = np.zeros(x.shape + (4,)); d = box(x, y, S, S, i, r, True); g = noise(*x.shape, 7, .5) * .5 + noise(*x.shape, .6, .6) * .35
    over(img, np.zeros(3) + .02, edge(d, -1.6, 1.2) * (1 - edge(d, .8)) * .92)                                   # dark iron lip
    z = bead(d, 0, band) + bead(d, band + 1.6, band + 3.4) * .8; m = np.maximum(edge(d, .2) * (1 - edge(d, band)), edge(d, band + 1.8) * (1 - edge(d, band + 3.2))); over(img, np.array([.045, .026, .014]), edge(d, 0) * (1 - edge(d, band + 4))); over(img, brass(light(z + g * .05), g), m)
    q = []                                                                               # corner plates, each with a dome rivet
    for cx, cy in ((0, 0), (1, 0), (0, 1), (1, 1)):
        X, Y = (S - x if cx else x) - i, (S - y if cy else y) - i; e = np.minimum(np.minimum(X, Y), np.minimum((plate - (X + Y)) * .7071, (X + Y - r) * .7071)); e = np.minimum(e, np.hypot(X - plate * .60, Y - plate * .60) - plate * .20); q.append(e)
        p = 1.2 * sm(0, 1.9, e) + .5 * sm(3, 4.6, e) * (1 - sm(5.4, 7, e)); sh = np.roll(np.clip(e + 2.5, 0, 3) / 3, (3, 2), (0, 1)); over(img, np.zeros(3), sh * .45 * edge(d, 0)); over(img, brass(light(p + g * .06), g, .94), edge(e, .2))
    a = i + plate * .335; zr, mr = rivets(x, y, [(p, o) for p in (a, S - a) for o in (a, S - a)], plate * .085); over(img, np.zeros(3), np.roll(mr, (2, 1), (0, 1)) * .6); over(img, brass(light(zr * 1.3), 0, 1.06), mr)
    if fill is not None:
        inn = d > band + 3.4; img2 = np.zeros_like(img); over(img2, np.array(fill), edge(d, band + 3)); a_ = img[..., 3:]; img = img * a_ ** 0 if False else np.dstack([img2[..., :3] * (1 - a_) + img[..., :3] * a_, np.maximum(img2[..., 3:], a_)])
    save(n, img)

def key(n, face, glow, press=False):
    W, H = 168, 60; x, y = grid(W, H); img = np.zeros(x.shape + (4,)); d = box(x, y, W, H, 3, 9, True); g = noise(*x.shape, 8, .5) * .5 + noise(*x.shape, .6, .6) * .3; over(img, np.zeros(3) + .015, edge(d, -1.8, 1.4) * .95)
    over(img, brass(light(bead(d, 0, 5) + g * .04), g), edge(d, .2) * (1 - edge(d, 5))); over(img, np.array([.02, .008, .004]), edge(d, 4.8) * (1 - edge(d, 6.6)))
    e = d - 6.2; dome = 3.6 * sm(0, 7, e); t = (y - 6) / (H - 12); c = np.array(face)[None, None] * (1.32 - .72 * t[..., None] if not press else .72 + .30 * t[..., None]); nn = light(dome + noise(*x.shape, 1.2, 1.2) * .03); f = lit(c, nn, .10, 14) + np.exp(-((t - .16) / .12) ** 2)[..., None] * np.array(glow) * (.16 if not press else .03) * sm(3, 9, e)[..., None]; over(img, f, edge(e, .2))
    save(n, img)

def slot(n, rim, base, spot, glow=None):
    """A niche for one picture: thin rim, sunk floor, a pool of light in the middle."""
    S = 96; x, y = grid(S, S); img = np.zeros(x.shape + (4,)); d = box(x, y, S, S, 3, 7, True); g = noise(*x.shape, .6, .6) * .3; over(img, np.zeros(3) + .01, edge(d, -2, 1.6) * .9)
    b = brass(light(bead(d, 0, 3.4) + g * .03), g) * np.array(rim); over(img, b, edge(d, .1) * (1 - edge(d, 3.4))); e = d - 3.4; rr = np.hypot(x - S / 2, (y - S * .46) * 1.05) / (S * .56); c = np.array(spot) * (1 - sm(0, 1, rr))[..., None] + np.array(base) * sm(0, 1, rr)[..., None]; c = c * (1 + .035 * noise(*x.shape, 1.4, 1.4)[..., None]); sh = 1 - .62 * np.exp(-np.maximum(e, 0) / 4.5) * (.55 + .45 * sm(S * .75, S * .15, y)); over(img, c * sh[..., None], edge(e, .1))
    if glow: over(img, np.array(glow), np.exp(-np.maximum(e, 0) / 3.2) * edge(e, .1) * .75)
    save(n, img)

def tab(n, face, rim, hot):
    W, H = 72, 64; x, y = grid(W, H); img = np.zeros(x.shape + (4,)); d = box(x, y, W, H, 3, 7, True); g = noise(*x.shape, 5, .5) * .4; over(img, np.zeros(3) + .015, edge(d, -1.8, 1.4) * .95); over(img, brass(light(bead(d, 0, 3.6) + g * .04), g, rim), edge(d, .2) * (1 - edge(d, 3.6))); e = d - 4.2; t = (y / H)[..., None]; c = np.array(face) * (1.25 - .6 * t); f = lit(c, light(2.4 * sm(0, 5, e)), .07, 14); over(img, f, edge(e, .1)); hot and over(img, np.array([1, .86, .5]), np.exp(-((y - H + 8) / 5) ** 2) * edge(e, 1) * .55); save(n, img)

def ring(n, S, face):
    x, y = grid(S, S); d = S / 2 - 2 - np.hypot(x - S / 2, y - S / 2); img = np.zeros(x.shape + (4,)); g = noise(*x.shape, .6, .6) * .3; over(img, np.zeros(3) + .01, edge(d, -1.5, 1.4) * .95); over(img, brass(light(bead(d, 0, 7) + bead(d, 7.6, 9.6) * .7 + g * .04), g), edge(d, .2) * (1 - edge(d, 9.6))); e = d - 9.6; c = lit(np.array(face), light(5 * sm(0, 16, e)), .16, 12); over(img, c, edge(e, .1)); save(n, img)

leather('hide', 160, (.235, .152, .094)); leather('hide-deep', 160, (.185, .118, .074), .8)
def paper(n, s):
    """Old laid paper that repeats without a seam: fibres, faint wire lines, a few stains."""
    h = s * SS; f = noise(h, h, 40, 40); g = noise(h, h, .8, .8); w = noise(h, h, 5, .6); st = np.clip(noise(h, h, 18, 18) - 1.3, 0, 1); l = np.sin(np.arange(h) * math.tau / (h / 40))[:, None] * .006; c = np.array([.880, .790, .610]) * (1 + .030 * f + .018 * g + .014 * w + l)[..., None] * (1 - st[..., None] * np.array([.07, .11, .18])); save(n, np.dstack([c, np.ones((h, h))]))
paper('paper', 220)
panel('panel', 128, 4, 9, 5.2, 27); panel('box', 208, 5, 14, 8, 44); panel('slim', 96, 3, 7, 3.6, 17)
key('key', (.45, .085, .045), (1, .55, .35)); key('key-on', (.86, .60, .24), (1, .95, .7)); key('key-down', (.30, .060, .032), (1, .5, .3), True); key('key-dark', (.215, .140, .086), (.9, .7, .45))
slot('slot', (.80, .78, .74), (.120, .080, .052), (.44, .325, .205)); slot('slot-hot', (1.25, 1.2, 1.1), (.175, .118, .070), (.60, .45, .27)); slot('slot-on', (.75, 1.35, .6), (.050, .072, .030), (.25, .29, .13), (.42, .95, .25)); slot('slot-off', (.56, .52, .46), (.085, .062, .045), (.250, .195, .140))
tab('tab', (.175, .115, .072), .62, False); tab('tab-on', (.46, .29, .10), 1.05, True); ring('seal', 96, (.40, .085, .045)); ring('knob', 96, (.115, .074, .048))
