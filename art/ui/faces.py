"""Cuts the portrait sheet art/incoming/faces.png (7 across, 5 down, order as faces-names.png) into the game's portrait atlas.
blender -b --factory-startup -P art/ui/faces.py"""
import os, json, numpy as np, OpenImageIO as oiio
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'); a = oiio.ImageBuf(os.path.join(R, 'art/incoming/faces.png')).get_pixels(oiio.FLOAT)[..., :3]; H, W = a.shape[:2]
def cuts(v, n):  # the black rules between cells; look near each expected place
    L = len(v); out = [0]
    for k in range(1, n): c = L * k // n; s = 22; i = c - s + int(v[c - s:c + s].argmin()); out.append(i)
    return out + [L]
g = a.max(2); X, Y = cuts(g.mean(0), 7), cuts(g.mean(1), 5); print('SIZE', W, H, 'COLS', X, 'ROWS', Y)
NAMES = 'king villager villagerf farmer woodcutter miner builder medic forester scout militia spearman pikeman swordsman shieldman heavy guard berserker champion standard lightcav archer longbow crossbow handgun musketeer grenadier assassin knight king! siegelord hordeking emperor architect blackgeneral'.split()
S = 192; put = []
def red(c):  # team blue becomes team red; skin, steel and gold stay
    r, g, b = c[..., 0], c[..., 1], c[..., 2]; m = (np.clip((b - np.maximum(r, g)) / .06 - .5, 0, 1) * np.clip((1 - np.minimum(r, g) / np.maximum(b, .02) - .30) / .15, 0, 1))[..., None]; q = np.stack([b * .92, g * .42, r * .62], 2); return c * (1 - m) + q * m
for i, n in enumerate(NAMES):
    x, y = i % 7, i // 7; c = a[Y[y] + 4:Y[y + 1] - 4, X[x] + 4:X[x + 1] - 4]; h, w = c.shape[:2]; d = min(h, w); ox = (w - d) // 2; c = c[h - d if h > w else 0:, ox:ox + d][:d]; c = np.clip(oiio.ImageBufAlgo.resize(oiio.ImageBuf(np.ascontiguousarray(c)), roi=oiio.ROI(0, S, 0, S, 0, 1, 0, 3)).get_pixels(oiio.FLOAT), 0, 1)
    if n == 'king!': put.append(('p.king.crimson', c))
    elif i > 29: put.append((f'p.{n}.crimson', c))
    else:
        put.append((f'p.{n}.azure', c)); n != 'king' and put.append((f'p.{n}.crimson', red(c)))
cols = 9; rows = -(-len(put) // cols); at = np.zeros((rows * S, cols * S, 3), np.float32); fr = {}
for i, (n, c) in enumerate(put): x, y = i % cols * S, i // cols * S; at[y:y + S, x:x + S] = c; fr[n] = [x, y, S, S]
b = oiio.ImageBuf(at); b.specmod().attribute('Compression', 'webp:86'); o = os.path.join(R, 'game/public/art'); b.write(os.path.join(o, 'faces.webp')); json.dump(dict(size=[cols * S, rows * S], frames=fr), open(os.path.join(o, 'faces.json'), 'w'), separators=(',', ':')); print('FACES', len(put), at.shape, os.path.getsize(os.path.join(o, 'faces.webp')) // 1024, 'KB')
