"""Cuts the owner's painted icon sheets (6 x 4) into clean pictures, then packs those the game uses.
Sheet 1 has a plain pink backdrop (icons1-pink); 2 to 7 are already see-through. cut() is the older way, for a grey checkerboard.
Blender's python:  python3.13 art/ui/icons_cut.py all    cuts sheets 1 to 7 into painted/<name>.png
                   python3.13 art/ui/icons_cut.py pack   writes game/public/art/icons.webp and game/src/game/painted.ts"""
import sys, os, math, numpy as np, OpenImageIO as o
from collections import deque
H = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(H, '../../game'); S = 128
SHEETS = {1: 'gear pause play back cancel close check lock trash loop clock people idle hidden move attack stop hold patrol form build repair rally gather'.split(),
    2: 'unload range_ speed shovel glide coin coins ingot crate meat apple wheat food wood stone iron gold axe pick hammer house flag heart health'.split(),
    3: 'crown royal sword shield defence military blades bow arrows fletching spear bolt cannon barrage bomb gunpowder target burst flame fire wildfire plate horse barding'.split(),
    4: 'mill scales ship barge scroll leaf anvil furnace cross surgery book laurel tunnel dome telescope beacon eye shelter keep castle tier tower fence gate'.split(),
    5: 'timbergate spikes wall masonry economy invention parts works banking trade logistics ballistics agronomy wagon balloon balloonbomb screw kite airship wing ornithopter fish ram trebuchet'.split(),
    6: 'siegetower ladder grapple rope hoist chain flags stag cross_shield buckler halberd waraxe sabre warhammer javelins lantern sconce candle map sundial tome mana barrel goblet'.split(),
    7: 'key seal falcon ring pouch trumpet horseshoe hides spinning plane fishbarrel keys camp bear trap cloth astrolabe satchel still crystal scrollcase sandglass shackles horn'.split()}
# painted but with no place in the game yet: cut, kept in art/ui/painted, and left out of the download
SPARE = set('ladder grapple rope hoist chain stag cross_shield candle sconce lantern mana goblet key ring spinning plane keys bear cloth still crystal scrollcase sandglass shackles sundial camp barrel'.split())
# spots inside an object where the squares still show through: sheet -> (row, column) of any pixel in the gap
HOLES = {1: [(85, 147), (113, 76), (114, 158), (142, 146), (85, 89), (143, 89), (154, 118), (71, 117), (676, 1142), (314, 913), (312, 967)]}
LIFT = {'hidden': 1.45, 'cancel': 1.3, 'form': 1.2, 'gear': 1.15, 'bomb': 1.5, 'barrage': 1.2, 'ingot': 1.1, 'iron': 1.12, 'balloonbomb': 1.35, 'anvil': 1.2, 'ballistics': 1.15}      # dark things, brightened to show on dark leather
def spread(mask, may, n):
    for _ in range(n): q = np.pad(mask, 1); mask = mask | (may & (q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:]))
    return mask
def label(m):
    h, w = m.shape; L = np.zeros((h, w), int); out = []
    for sy, sx in zip(*np.nonzero(m)):
        if L[sy, sx]: continue
        n = len(out) + 1; L[sy, sx] = n; q = deque([(sy, sx)]); px = []
        while q:
            y, x = q.popleft(); px.append((y, x))
            for v, u in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= v < h and 0 <= u < w and m[v, u] and not L[v, u]: L[v, u] = n; q.append((v, u))
        out.append(np.array(px).T)
    return L, out
def blur(m): q = np.pad(m, 1, mode='edge'); return (q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:] + q[1:-1, 1:-1] * 2) / 6
def cut(k):
    p = next(f'{H}/sheets/icons{k}.{e}' for e in ('png', 'webp') if os.path.exists(f'{H}/sheets/icons{k}.{e}')); a = o.ImageBuf(p).get_pixels(o.FLOAT)[..., :3] * 255; h, w = a.shape[:2]; g = a.mean(2); ch = a.max(2) - a.min(2); X = np.arange(w)[None]
    warm = (X > w * .945) & (a[..., 0] >= a[..., 2] - 2) & (ch < 95) & (g > 72) & (g < 185); bg = ((g > 73) & (g < 113) & (ch < 9)) | warm; L, parts = label(bg); q = np.pad(g, 1, mode='edge'); st = np.stack([q[1 + j:1 + j + h, 1 + i:1 + i + w] for j in (-1, 0, 1) for i in (-1, 0, 1)]); flat = st.max(0) - st.min(0) < 4
    M = np.zeros((h, w), bool); near = [(y + j, x + i) for y, x in HOLES.get(k, []) for j in range(-7, 8) for i in range(-7, 8)]; force = {L[y, x] for y, x in near} - {0}
    for n, (ys, xs) in enumerate(parts, 1):
        if len(ys) > 5000 or (len(ys) > 45 and flat[ys, xs].mean() > .3 and ch[ys, xs].mean() < 4) or (n in force and len(ys) > 150): M[ys, xs] = True
    M = spread(M, (g > 66) & (g < 122) & (ch < 22), 2); al = np.clip((np.clip(1 - blur(blur(M.astype('f'))) * 1.55, 0, 1)), 0, 1)
    if k == 1:  # sparks: light on grey, so what is brighter and warmer than the grey is what stays
        y0, y1, x0, x1 = 440, 605, 655, 830; c = a[y0:y1, x0:x1]; hot = c[..., 0] - c[..., 2]; steel = np.clip(1 - np.abs((np.arange(x0, x1)[None] - 650) * .98 + (np.arange(y0, y1)[:, None] - 612) * 1.0) / 30, 0, 1) > .22; s = np.clip((hot - 14) / 70, 0, 1); al[y0:y1, x0:x1] = np.where(steel, np.maximum(al[y0:y1, x0:x1], s), s * (al[y0:y1, x0:x1] > .05))
    lum = np.clip(al, .08, 1)[..., None]; c = np.clip((a - 93 * (1 - lum)) / lum, 0, 255) / 255; os.makedirs(H + '/painted', exist_ok=True)
    for i, n in enumerate(SHEETS[k]):
        r, q = divmod(i, 6); y0, y1, x0, x1 = [int(v) for v in (r * h / 4, (r + 1) * h / 4, q * w / 6, (q + 1) * w / 6)]; A = al[y0:y1, x0:x1].copy(); C = c[y0:y1, x0:x1].copy(); _, ps = label(A > .1); big = max(len(p[0]) for p in ps)
        for ys, xs in ps:
            if len(ys) < (12 if n == 'attack' else 70) or (n != 'attack' and (xs.max() - xs.min() < 9 and len(ys) < 400)) and n != 'repair' or (xs.min() > A.shape[1] - 18): A[ys, xs] = 0
        C = np.clip(C * LIFT.get(n, 1.06), 0, 1)
        if n == 'gear': C, A = teeth(C, A)
        ys, xs = np.nonzero(A > .12); C, A = C[ys.min():ys.max() + 1, xs.min():xs.max() + 1], A[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; e = max(A.shape) + 4; B = np.zeros((e, e, 4), 'f'); j, i2 = (e - A.shape[0]) // 2, (e - A.shape[1]) // 2; B[j:j + A.shape[0], i2:i2 + A.shape[1], :3] = C * A[..., None]; B[j:j + A.shape[0], i2:i2 + A.shape[1], 3] = A
        b = o.ImageBuf(np.ascontiguousarray(B)); b = o.ImageBufAlgo.resize(b, roi=o.ROI(0, S, 0, S, 0, 1, 0, 4)); b.specmod().alpha_channel = 3; b.write(f'{H}/painted/{n}.png', 'uint8')
def clean(k):
    """Sheets with real transparency, or with the pink backdrop, which is taken out of the half-covered edges as well."""
    a = o.ImageBuf(f'{H}/sheets/icons{k}{"-pink" if k == 1 else ""}.webp').get_pixels(o.FLOAT); h, w = a.shape[:2]; C = a[..., :3]
    if k == 1: m = np.minimum(C[..., 0], C[..., 2]) - C[..., 1]; al = 1 - np.clip((m - .10) / .78, 0, 1); al = np.where(al < .06, 0, al); C = np.clip((C - (1 - al[..., None]) * np.array([1, 0, 1])) / np.maximum(al, .1)[..., None], 0, 1); g = np.maximum(C[..., 1], np.minimum(C[..., 0], C[..., 2]) * .9); C = np.where(((al < .97) & (np.minimum(C[..., 0], C[..., 2]) > C[..., 1] + .08))[..., None], np.stack([np.minimum(C[..., 0], g + .1), g, np.minimum(C[..., 2], g + .05)], -1), C)
    else: al = a[..., 3]
    os.makedirs(H + '/painted', exist_ok=True)
    for i, n in enumerate(SHEETS[k]):
        r, q = divmod(i, 6); y0, y1, x0, x1 = [round(v) for v in (r * h / 4, (r + 1) * h / 4, q * w / 6, (q + 1) * w / 6)]; A = al[y0:y1, x0:x1]; c = np.clip(C[y0:y1, x0:x1] * LIFT.get(n, 1.05), 0, 1); ys, xs = np.nonzero(A > .3); t = 5; y0, y1, x0, x1 = max(0, ys.min() - t), ys.max() + t + 1, max(0, xs.min() - t), xs.max() + t + 1; A, c = A[y0:y1, x0:x1], c[y0:y1, x0:x1]; e = max(A.shape); B = np.zeros((e, e, 4), 'f'); j, u = (e - A.shape[0]) // 2, (e - A.shape[1]) // 2; B[j:j + A.shape[0], u:u + A.shape[1]] = np.dstack([c * A[..., None], A])
        b = o.ImageBufAlgo.resize(o.ImageBuf(np.ascontiguousarray(B)), roi=o.ROI(0, S, 0, S, 0, 1, 0, 4)); b.specmod().alpha_channel = 3; b.write(f'{H}/painted/{n}.png', 'uint8')
def teeth(C, A):
    """The painted wheel gets ten square teeth, made from its own rim, so it reads as a gear."""
    ys, xs = np.nonzero(A > .5); cy, cx, R = (ys.min() + ys.max()) / 2, (xs.min() + xs.max()) / 2, (xs.max() - xs.min()) / 2 - 1.5; p = 26; C, A = np.pad(C, ((p, p), (p, p), (0, 0))), np.pad(A, p); cy += p; cx += p; Y, X = np.mgrid[:A.shape[0], :A.shape[1]]; dy, dx = Y - cy, X - cx; r = np.hypot(dx, dy); t = np.arctan2(dy, dx); u = (t / (2 * math.pi) * 10) % 1; D = 21; wd = .27 - .05 * np.clip((r - R) / D, 0, 1); side = np.abs(u - .5); T = np.clip((wd - side) * 2 * math.pi * r / 10 + .5, 0, 1) * np.clip(R + D - r + .5, 0, 1) * (r > R - 3)
    m = np.clip(2 * R - r - 5, R - 21, R - 5); sy, sx = np.clip((cy + m * np.sin(t)), 0, A.shape[0] - 1).astype(int), np.clip((cx + m * np.cos(t)), 0, A.shape[1] - 1).astype(int); K = C[sy, sx]; edge = np.minimum((wd - side) * 2 * math.pi * r / 10, R + D - r); lit = (-dx * .5 - dy * .8) / np.maximum(r, 1); shade = np.where(edge < 2, .28, np.where(edge < 5, 1.25 + .45 * lit, 1.0 + .18 * lit)); K = np.clip(K * shade[..., None], 0, 1); w = (T * (r > R - 1))[..., None]; return C * (1 - w) + K * w, np.maximum(A, T)
def pack():
    n = sorted(f[:-4] for f in os.listdir(H + '/painted') if f.endswith('.png') and f[:-4] not in SPARE); c = 12; r = -(-len(n) // c); im = np.zeros((r * S, c * S, 4), 'f')
    for i, k in enumerate(n): im[i // c * S:(i // c + 1) * S, i % c * S:(i % c + 1) * S] = o.ImageBuf(f'{H}/painted/{k}.png').get_pixels(o.FLOAT)
    for k in {'food', 'wood', 'stone', 'iron', 'gold'} & set(n): b = o.ImageBufAlgo.resize(o.ImageBuf(f'{H}/painted/{k}.png'), roi=o.ROI(0, 72, 0, 72, 0, 1, 0, 4)); b.specmod().attribute('Compression', 'webp:90'); b.write(f'{G}/public/art/icon_{k}.webp', 'uint8')
    b = o.ImageBuf(np.ascontiguousarray(im)); b.specmod().alpha_channel = 3; b.specmod().attribute('Compression', 'webp:84'); b.write(G + '/public/art/icons.webp', 'uint8')
    open(G + '/src/game/painted.ts', 'w').write('/** Written by art/ui/icons_cut.py: the painted icons, in the order they sit in art/icons.webp. */\nexport const COLS = %d, ROWS = %d\nexport const PAINTED = %r.split(\' \')\n' % (c, r, ' '.join(n))); print(len(n), 'icons', os.path.getsize(G + '/public/art/icons.webp') // 1024, 'KB')
pack() if sys.argv[1] == 'pack' else [clean(k) for k in SHEETS] if sys.argv[1] == 'all' else cut(int(sys.argv[1]))
