"""Trim rendered sheets and pack them into WebP atlases for the game. Runs in Blender's Python (numpy + OpenImageIO), no rendering.
blender -b --factory-startup -P pack.py [-- maps]   writes game/public/art/"""
import sys, os, json, glob, math, shutil, subprocess
import numpy as np, OpenImageIO as oiio
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE))); RAW = os.environ.get('RAW') or os.path.join(ROOT, 'art/blender/sprites_raw'); OUT = os.environ.get('OUT') or os.path.join(ROOT, 'game/public/art'); os.makedirs(OUT, exist_ok=True)
S = 2048; SIN = math.sin(math.radians(40)); MAPRAW = os.environ.get('MAPRAW', RAW); TMP = os.path.join(RAW, 'packing'); os.makedirs(TMP, exist_ok=True)
def load(p): b = oiio.ImageBuf(p); a = b.get_pixels(oiio.FLOAT); return a if a.shape[2] == 4 else np.dstack([a, np.ones(a.shape[:2] + (1,), 'f')])
def write_oiio(a, p, q=86):
    b = oiio.ImageBuf(np.ascontiguousarray(a.astype('f'))); b.specmod().attribute('Compression', f'webp:{q}')
    if a.shape[2] == 4: b.specmod().alpha_channel = 3
    if not b.write(p, 'uint8'): raise SystemExit(b.geterror())
CWEBP = shutil.which('cwebp') or ('/opt/homebrew/bin/cwebp' if os.path.exists('/opt/homebrew/bin/cwebp') else None)
def write(a, p, q=86):
    """The same picture through cwebp, which is many times faster than the encoder inside OpenImageIO."""
    if not CWEBP: return write_oiio(a, p, q)
    h, w, n = a.shape; a = a.astype('f')
    if n == 4: al = a[..., 3:]; a = np.dstack([a[..., :3] / np.maximum(al, 1e-4) ** GAMMA, al])
    b = (np.clip(a, 0, 1) * 255 + .5).astype('u1'); f = p + '.pam'
    with open(f, 'wb') as o: o.write(f'P7\nWIDTH {w}\nHEIGHT {h}\nDEPTH {n}\nMAXVAL 255\nTUPLTYPE RGB{"_ALPHA" if n == 4 else ""}\nENDHDR\n'.encode()); o.write(b.tobytes())
    r = subprocess.run([CWEBP, '-quiet', '-mt', '-q', str(q), '-m', '4', '-sharp_yuv', '-alpha_q', '100', '-alpha_filter', 'fast', f, '-o', p], capture_output=True, text=True); os.remove(f)
    if r.returncode: raise SystemExit(r.stderr)
GAMMA = 1.0  # set by the comparison below
def spring(a, sat=1.22, gain=1.34, green=.55, only=None):
    """Bright spring light: lifts the shades, freshens every green and keeps the highlights. Works on straight or premultiplied colour."""
    al = np.maximum(a[..., 3:4], 1e-4) if a.shape[2] == 4 else 1.0; c = np.clip(a[..., :3] / al, 0, 1).astype('f'); y = c @ np.array([.3, .59, .11], 'f'); g = np.clip((c[..., 1] - c[..., 2] * 1.12) * 5, 0, 1) * np.clip((c[..., 1] * 1.13 - c[..., 0]) * 14, 0, 1) * green
    c = y[..., None] + (c - y[..., None]) * (sat + .22 * g[..., None]); c[..., 0] *= 1 - .20 * g; c[..., 1] *= 1 + .10 * g; c = np.clip(c, 0, None) ** .90 * gain; c = np.where(c > .62, .62 + .38 * np.tanh((c - .62) / .38), c); out = a.astype('f').copy(); out[..., :3] = np.clip(c, 0, 1) * al; return out
def meadow(d, wm, W, H):
    """Stand-in ground painted from the plan, so a map can be played before its pictures are rendered."""
    def tile(q, w, h): q = np.concatenate([q, q[:, ::-1]], 1); q = np.concatenate([q, q[::-1]], 0); return np.tile(q, (h // q.shape[0] + 1, w // q.shape[1] + 1, 1))[:h, :w].astype('f')
    def quilt(src, w, h, S=420, F=120):
        """Lays random grassy cuttings of the finished meadow over each other with soft edges: no repeats, no mirrors."""
        R = np.random.default_rng(7); T = S + F; sm = src[::8, ::8]; ok = []
        for y in range(0, sm.shape[0] - T // 8, 12):
            for x in range(0, sm.shape[1] - T // 8, 12): c = sm[y:y + T // 8, x:x + T // 8]; m, e = c.mean((0, 1)), c.mean(2); ok.append((abs(m - np.array([.434, .462, .238])).sum() * 2 + e.std(), y * 8, x * 8))
        ok = sorted(ok)[:28]; r = np.minimum(np.arange(T) + .5, T - np.arange(T) - .5) / F; r = np.clip(r, 0, 1); r = r * r * (3 - 2 * r); k = (r[:, None] * r[None])[..., None].astype('f'); out = np.zeros((h + 2 * T, w + 2 * T, 3), 'f'); wt = np.full((h + 2 * T, w + 2 * T, 1), 1e-6, 'f')
        for y in range(0, h + T, S):
            for x in range(0, w + T, S): _, a, b = ok[R.integers(len(ok))]; out[y:y + T, x:x + T] += src[a:a + T, b:b + T] * k; wt[y:y + T, x:x + T] += k
        out /= wt; return out[F:F + h, F:F + w]
    gr = quilt(load(os.path.join(ROOT, 'art/blender/backup-2026-12-23/raw/m_arno.png'))[..., :3], W, H); di = tile(load(os.path.join(RAW, 'g_dirt.png'))[:1000, :1000, :3], W, H); w, h = 1200, 578; N = d['n']; g = np.array([list(q) for q in d['grid']]); u, v = np.meshgrid((np.arange(w) + .5) / w * d['w'] - d['w'] / 2, d['d'] / 2 - (np.arange(h) + .5) / h * d['d']); X, Y = (u - v) * .7071 + N / 2, (u + v) * .7071 + N / 2
    cell = g[np.clip(Y.astype(int), 0, N - 1), np.clip(X.astype(int), 0, N - 1)]; rock = (cell == 'r').astype('f'); road = np.zeros((h, w), 'f')
    for line in d['roads']:
        for (a, b), (e, f) in zip(line, line[1:]): dx, dy = e - a, f - b; t = np.clip(((u - a) * dx + (v - b) * dy) / (dx * dx + dy * dy), 0, 1); road = np.maximum(road, np.clip(1.6 - np.hypot(u - a - dx * t, v - b - dy * t) * .55, 0, 1))
    m = size(np.dstack([rock, road, rock * 0]).astype('f'), W, H); land = d['land']; tint = np.array(dict(snow=(2.1, 2.2, 2.5), desert=(1.9, 1.35, .95)).get(land, (1, 1, 1)), 'f')
    if land in ('snow', 'desert'): gr = gr.mean(2, keepdims=True) * tint
    out = gr * (1 - m[..., 1:2] * .85) + di * m[..., 1:2] * .85; out = out * (1 - m[..., :1] * .8) + (gr.mean(2, keepdims=True) * np.array([1.35, 1.28, 1.15], 'f')) * m[..., :1] * .8
    if d.get('sea'): q = wm[..., :3].copy(); q = sum(np.roll(q, (i, j), (0, 1)) for i in range(-3, 4) for j in range(-3, 4)) / 49; q = size(q, W, H); k = np.clip(q[..., 1:2] * 7, 0, 1); out = out * (1 - k) + np.array([.62, .55, .42], 'f') * (.8 + gr.mean(2, keepdims=True) * .6) * k
    return out
def size(a, w, h): return oiio.ImageBufAlgo.resize(oiio.ImageBuf(np.ascontiguousarray(a)), roi=oiio.ROI(0, w, 0, h, 0, 1, 0, a.shape[2])).get_pixels(oiio.FLOAT)
def shrink(a, m):
    k = m / max(a.shape[:2]); 
    if k >= 1: return a
    b = oiio.ImageBuf(np.ascontiguousarray(a.astype('f'))); b.specmod().alpha_channel = 3; h, w = max(1, round(a.shape[0] * k)), max(1, round(a.shape[1] * k)); return oiio.ImageBufAlgo.resize(b, roi=oiio.ROI(0, w, 0, h, 0, 1, 0, 4)).get_pixels(oiio.FLOAT)
def crisp(a, k=.45):
    """Give back the fine edges the render's noise filter softens. Colour only, compared with neighbours inside the outline, so no halo."""
    def blur(q):
        for ax in (0, 1): q = q * .5 + (np.roll(q, 1, ax) + np.roll(q, -1, ax)) * .25
        return q
    al = a[..., 3:4]; b = blur(a); a = a.copy(); a[..., :3] = np.clip(a[..., :3] + k * (a[..., :3] - b[..., :3] / np.maximum(b[..., 3:4], 1e-3) * al), 0, al); return a
def pack(items, name, size=S, part=lambda n: 0):
    """Shelf packing, tallest first. items: (key, pixels, ax, ay). Each `part` gets files of its own, so the game can leave some unfetched."""
    items.sort(key=lambda t: (part(t[0]), -t[1].shape[0], t[0])); pages = []; frames = {}; x = y = row = 0; page = None; now = None
    for key, a, ax, ay in items:
        h, w = a.shape[:2]; k = K.get(key, 1)
        if h > size or w > size: raise SystemExit(f'{key} is {w}x{h}, larger than the atlas')
        if part(key) != now: now, page = part(key), None
        if page is not None and x + w > size: x, y, row = 0, y + row + 2, 0
        if page is None or y + h > size: page = np.zeros((size, size, 4), 'f2'); pages.append(page); x = y = row = 0
        page[y:y + h, x:x + w] = a; frames[key] = [len(pages) - 1, x, y, w, h, round(ax, 1), round(ay, 1)] + ([k] if k != 1 else []); x += w + 2; row = max(row, h)
    files = []
    for i, p in enumerate(pages): used = np.nonzero(p[..., 3].any(1))[0].max() + 1; f = f'{name}{i}.webp'; write(p[:used], os.path.join(TMP, f)); files.append(f); print('ATLAS', f, S, used, os.path.getsize(os.path.join(TMP, f)) // 1024, 'KB', flush=True)
    with open(os.path.join(TMP, name + '.json'), 'w') as h: json.dump(dict(files=files, frames=frames, **({'at': {k: AT[k] for k in frames if k in AT}} if any(k in AT for k in frames) else {})), h, separators=(',', ':'))
    for f in files + [name + '.json']: os.replace(os.path.join(TMP, f), os.path.join(OUT, f))  # swap in only finished files
def stale(out, pats):
    """True when a sheet is newer than the packed atlas, so unchanged groups are skipped."""
    o = os.path.join(OUT, out + '.json'); src = [f for p in pats for f in glob.glob(os.path.join(RAW, p + '.json'))]; return bool(src) and (not os.path.exists(o) or max(map(os.path.getmtime, src)) > os.path.getmtime(o) or 'all' in sys.argv)
AT = {}  # where fire stands on broken models
K = {}  # frames stored smaller than drawn
def small(items, k=.7):
    out = []
    for n, a, ax, ay in items: q = shrink(a, max(a.shape[:2]) * k); f = q.shape[1] / a.shape[1]; K[n] = round(1 / f, 4); out.append((n, q, ax * f, ay * f))
    return out
OLD = ('b_walls', 'c_walls', 't_more')  # replaced by sheets with every angle; the pictures stay on disk
def shadows(n, a, ax, ay, k):
    """Cut the ground shadow away from a model. The game lays all shadows on the ground first, so none falls across a neighbour."""
    al = a[..., 3]; sh = (a[..., :3].max(2) < .10 * al + .008) & (al < .93); m = al * sh; b = a.copy(); b[sh] = 0; out = []; big = max(b.shape[:2])
    for _ in range(4): m = np.where(sh, m, np.maximum.reduce([m, np.roll(m, 1, 0), np.roll(m, -1, 0), np.roll(m, 1, 1), np.roll(m, -1, 1)])) * (al > 0)  # the shadow reaches a little under the model, or a light dotted line shows between them
    for key, q, f in ((n, b, 1), (n + '~', np.dstack([np.zeros(al.shape + (3,), 'f'), m]), min(.5, .75 * k))):
        v = q[..., 3] > .02
        if not v.any(): continue
        r, c = np.nonzero(v.any(1))[0], np.nonzero(v.any(0))[0]; q = q[r[0]:r[-1] + 1, c[0]:c[-1] + 1]; w = q.shape[1]
        if f < 1: q = shrink(q, max(q.shape[:2]) * f)
        elif max(q.shape[:2]) > 2040: q = shrink(q, 2040)  # the largest picture the game can dye
        g = q.shape[1] / w; K[key] = round(k / g, 4); out.append((key, q.astype('f2'), (ax - c[0]) * g, (ay - r[0]) * g))
    return out
def sheets(pat, split=False):
    out = []
    for j in sorted(glob.glob(os.path.join(RAW, pat + '.json'))):
        if j.endswith('.map.json') or os.path.basename(j)[:-5] in OLD: continue
        img = load(j[:-5] + '.png'); H, W = img.shape[:2]; b = os.path.basename(j)
        if b.startswith(('u_', 'b_')): img = crisp(img)
        if b.startswith('t_wood'): img = spring(img, 1.12, 1.06, .5)  # a touch greener, to sit with the meadow
        for c in json.load(open(j)):
            if os.path.basename(j) == 't_trees.json' and c['n'].rstrip('0123456789') in ('oak', 'oak_large', 'pine', 'cypress', 'blossom_pink', 'blossom_white', 'stump', 'gold_deposit', 'iron_deposit', 'stone_deposit', 'rally_flag'): continue
            k0 = 36 / c.get('ppm', 36)
            x0, y0, x1, y1 = [int(round(q)) for q in c['box']]; x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1); a = img[y0:y1, x0:x1].copy(); sh = a[..., :3].max(2) < .12 * a[..., 3] + .01; a[..., 3] = np.where(sh, np.clip((a[..., 3] - .07) / .93, 0, 1), a[..., 3]); m = a[..., 3] > .02  # drop the shadow catcher's faint haze, which showed as boxes
            if not m.any(): print('EMPTY', c['n']); continue
            r, k = np.nonzero(m.any(1))[0], np.nonzero(m.any(0))[0]; a = a[r[0]:r[-1] + 1, k[0]:k[-1] + 1].copy(); a[a[..., 3] <= .008] = 0; c.get('at') and AT.__setitem__(c['n'], c['at']); ax, ay = c['x'] - x0 - k[0], c['y'] - y0 - r[0]
            if split and 'ppm' in c: out += shadows(c['n'], a, ax, ay, k0); continue
            if k0 != 1: K[c['n']] = round(k0, 4)
            out.append((c['n'], a.astype('f2'), ax, ay))
    return out
def extend(g, pat, split=True):
    """Add new pictures to a finished set without touching its older files: they go on pages of their own behind the last one."""
    f = os.path.join(OUT, g + '.json'); d = json.load(open(f)); add = sheets(pat, split); n = len(d['files']); t = f'{g}_more'
    while f'{t}0.webp' in d['files'] and not all(d['files'][q[0]].startswith(t) for k, q in d['frames'].items() if k in {i[0] for i in add}): t += '_'
    pack(add, t); m = os.path.join(OUT, t + '.json'); e = json.load(open(m)); os.remove(m)
    old = [i for i, q in enumerate(d['files']) if q in e['files']]  # packed again: the pages are replaced in place
    at = old if len(old) == len(e['files']) else list(range(n, n + len(e['files'])))
    if at != old: d['files'] += e['files']
    d['frames'].update({k: [at[q[0]]] + q[1:] for k, q in e['frames'].items()}); json.dump(d, open(f + '.part', 'w'), separators=(',', ':')); os.replace(f + '.part', f); print('ADDED', g, len(e['frames']), e['files'])
if __name__ == '__main__':
    more = [q.split(':')[1:] for q in sys.argv if q.startswith('add:')]  # add:town:b_crimson_late
    for g, pat in more: extend(g, pat)
    if more: sys.exit()
    import fcntl; gate = open(os.path.join(RAW, 'packing' + ''.join(q.replace(':', '_') for q in sys.argv[-1:] if '--' in sys.argv and len(sys.argv) - sys.argv.index('--') == 2) + '.lock'), 'w'); fcntl.flock(gate, fcntl.LOCK_EX)  # one packer at a time: they share a work folder
    arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    REALMS = dict(court='z_*', solmere='ks_*', astravale='ka_*', norhald='kn_*', jinhai='kj_*', valmora='kv_*')  # a kingdom's own buildings; `court` holds what Zahran got later
    GROUPS = ('ui', 'town', 'azure', 'crimson', 'land', 'works', 'broken', 'people', 'forts', 'zahran', *REALMS, 'ox', 'own', 'rigs', 'torn'); pick = [q for q in arg if q in GROUPS]; go = lambda g: not pick or g in pick  # name groups to pack only those
    if pick or 'maps' not in arg and 'soil' not in arg and not any(q.startswith('map:') for q in arg):
        if go('ui') and stale('ui', ['pt_*', 'i_res', 'b_*', 's_*']):  # portraits and icons first: small and quick to see
            ui = [(n, shrink(a, 128), 0, 0) for n, a, _, _ in sheets('pt_azure') + sheets('pt_crimson')] + [(n, shrink(a, 72), 0, 0) for n, a, _, _ in sheets('i_res')]
            ui += [('b.' + n.split('.')[0], shrink(a, 104), 0, 0) for n, a, _, _ in [q for q in sheets('b_azure_*', True) if not q[0].endswith('~')] + [q for q in sheets('b_wall_*') if q[0].endswith('.0')]]
            ui += [('p.' + n[:-8], shrink(a, 120), 0, 0) for F in ('azure', 'crimson') for n, a, _, _ in sheets(f's_{F}_*') if n.endswith('.idle0.1')]
            pack(ui, 'ui', 1024)
        for g, pats in dict(town=['b_*'], azure=['s_azure_*'], crimson=['s_crimson_*'], land=['t_*', 'w_*', 'a_*']).items():
            if not go(g): continue
            if not stale(g, pats): print('SAME', g); continue
            it = [q for p in pats for q in sheets(p, p in ('b_*', 't_*'))]
            if it: pack(it, g, S, (lambda n: '.crimson' in n) if g == 'town' else lambda n: 0)
        for g, pat in (('forts', 'q_*'), ('zahran', 'z_*'), ('own', 'n_*'), *REALMS.items()):  # sets only some battles need
            if g in pick: it = sheets(pat, True); it and pack(it, g)
        for g, pre in (('rigs', 'r_'), ('torn', 'e2_')):  # one small atlas per boat, wagon or machine (and per broken flyer), fetched when the first one appears
            if g not in pick: continue
            f = os.path.join(OUT, 'rigs.json'); index = json.load(open(f)) if os.path.exists(f) else {}
            for k in sorted({os.path.basename(q)[len(pre):].split('-')[0] for q in glob.glob(os.path.join(RAW, pre + '*-*.json'))}):
                it = [(n, crisp(a, .3), ax, ay) for n, a, ax, ay in sheets(f'{pre}{k}-*')]; pack(it, pre + k, 2048); q = os.path.join(OUT, f'{pre}{k}.json'); index[k + ('.azure' if g == 'rigs' else '.broken')] = json.load(open(q)); os.remove(q)
            json.dump(index, open(f + '.part', 'w'), separators=(',', ':')); os.replace(f + '.part', f)
        if 'ox' in pick:  # story mission 8; standing still is the first step of rolling, so it needs no picture of its own
            it = sheets('o_*'); pack(it, 'ox'); f = os.path.join(OUT, 'ox.json'); d = json.load(open(f)); d['frames'].update({k.replace('.walk0.', '.idle0.'): q for k, q in d['frames'].items() if '.walk0.' in k}); json.dump(d, open(f, 'w'), separators=(',', ':'))
        if go('people'):  # one small atlas per person, fetched by the game when that person first appears
            f = os.path.join(OUT, 'people.json'); index = json.load(open(f)) if 'more' in arg and os.path.exists(f) else {}  # people more: add the newly drawn to those already packed
            for j in sorted(glob.glob(os.path.join(RAW, 'u_*.json'))):
                b = os.path.basename(j)[:-5]; F, k = b[2:].split('_', 1)
                if stale(b, [b]):
                    it = sheets(b); fall = [q for q in it if '.die' in q[0]]; it = [q for q in it if '.die' not in q[0]]
                    for n, a, ax, ay in fall: m = max(a.shape[:2]); q = shrink(a, m * .7); f = q.shape[1] / a.shape[1]; K[n] = round(K.get(n, 1) / f, 4); it.append((n, q, ax * f, ay * f))  # falling is over in a blink
                    pack(it, b, 2048 if k in ('knight', 'lightcav', 'hordeking') else 1536)
                q = json.load(open(os.path.join(OUT, b + '.json'))); index[f'{k}.{F}'] = q
            f = os.path.join(TMP, 'people.json'); json.dump(index, open(f, 'w'), separators=(',', ':')); os.replace(f, os.path.join(OUT, 'people.json'))
        it = sheets('c_*', True) if go('works') and stale('works', ['c_*']) else []; K.update({n: round(1 / .7, 4) for n, *_ in it if n not in K})  # building phases are rendered at 70% size
        if it: pack(it, 'works')
        if go('broken') and stale('broken', ['d_*', 'e_*']):
            it = sheets('d_*', True); K.update({n: 1.25 for n, *_ in it if n not in K}); pack(it + sheets('e_*'), 'broken')
    if (not arg or 'soil' in arg) and os.path.exists(os.path.join(RAW, 'g_dirt.png')):  # town ground, folded so it repeats without a seam
        for k in ('dirt', 'cobble'):
            a = load(os.path.join(RAW, f'g_{k}.png'))[..., :3]; n, e = 1024, 192; q = a[:n + e, :n + e].copy()
            for ax in (0, 1):
                t = np.linspace(0, 1, e)[:, None, None]; t = t if ax == 0 else t.transpose(1, 0, 2); lo = q.take(range(e), ax); hi = q.take(range(n, n + e), ax); q = q.take(range(n), ax); mixd = hi * (1 - t) + lo * t
                if ax == 0: q[:e] = mixd
                else: q[:, :e] = mixd
            write(q, os.path.join(OUT, f'g_{k}.webp'), 84); print('SOIL', k)
    for m in sorted(glob.glob(os.path.join(MAPRAW, 'm_*.map.json'))):
        d = json.load(open(m)); n = d['name']; want = [q[4:].split('.')[0] for q in arg if q.startswith('map:')]; dst = os.path.join(OUT, f'map_{n}.json')
        if want and n not in want or arg and not want and 'maps' not in arg: continue
        lap, (cs, rs) = d['lap'], d['cut']; parts = [[m[:-9] + f'_{r}{c}.png' for c in range(cs)] for r in range(rs)]; have = [p for q in parts for p in q if os.path.exists(p)]
        if len(have) < cs * rs and not os.environ.get('DRAFT'): print('WAIT', n, len(have), 'of', cs * rs); continue
        if have and not want and 'maps' not in arg and os.path.exists(dst) and max(map(os.path.getmtime, have + [m])) < os.path.getmtime(dst): print('SAME', n); continue
        w, h = round(d['w'] * d['ppm'] / cs), round(d['d'] * SIN * d['ppm'] / rs); wm = load(m[:-9] + '.water.png'); a = np.zeros((h * rs, w * cs, 3), 'f2') if len(have) == cs * rs else meadow(d, wm, w * cs, h * rs).astype('f2')
        for r in range(rs):
            for c in range(cs):
                if os.path.exists(parts[r][c]): q = load(parts[r][c]); oy, ox = lap if r else 0, lap if c else 0; q = q[oy:oy + h, ox:ox + w, :3]; q = np.pad(q, ((0, h - q.shape[0]), (0, w - q.shape[1]), (0, 0)), 'edge'); a[r * h:r * h + h, c * w:c * w + w] = q
        H, W = a.shape[:2]; cs, rs = 8, 4; d['tiles'] = []; d['px'] = [W, H]
        for r in range(rs):
            for c in range(cs): x0, x1, y0, y1 = W * c // cs, W * (c + 1) // cs, H * r // rs, H * (r + 1) // rs; f = f'map_{n}_{r}{c}.webp'; write(a[y0:y1, x0:x1], os.path.join(TMP, f), 82); os.replace(os.path.join(TMP, f), os.path.join(OUT, f)); d['tiles'].append([f, x0, y0, x1 - x0, y1 - y0])
        a = a.astype('f'); under = size(a, 1200, 578); mh = round(480 * H / W); mini = size(a, 480, mh)
        if d.get('sea'):
            write(wm[..., :3], os.path.join(OUT, f'water_{n}.webp'), 95); t = size(wm[..., :3], 480, mh); wet = np.clip((t[..., 1] * 3.5 - .5) / .5, 0, 1)[..., None] * .9; dp = t[..., :1]; mini = mini * (1 - wet) + wet * (np.array([.28, .66, .72]) * (1 - dp) + np.array([.10, .42, .66]) * dp)
        write(under, os.path.join(OUT, f'under_{n}.webp'), 70); write(mini, os.path.join(OUT, f'mini_{n}.webp'), 84)
        d['grid'] = [''.join(q) for q in d['grid']]; json.dump(d, open(dst, 'w'), separators=(',', ':')); print('MAP', n, W, H, sum(os.path.getsize(os.path.join(OUT, t[0])) for t in d['tiles']) // 1024, 'KB', flush=True)
