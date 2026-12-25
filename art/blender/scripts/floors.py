"""After pack.py: in the first building stage the inside was drawn pitch black. Here it becomes shade, so the earth shows through.
Blender's python:  python3.13 floors.py <copy of the original works*.webp files>   (reads the originals there, writes game/public/art)"""
import sys, json, os, numpy as np, OpenImageIO as o
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../game/public/art/'); B = sys.argv[1] + '/'
def box(m, r):
    q = np.pad(m.astype('f8'), ((r + 1, r), (r + 1, r))).cumsum(0).cumsum(1); n = 2 * r + 1; return (q[n:, n:] - q[:-n, n:] - q[n:, :-n] + q[:-n, :-n]) / (n * n)
j = json.load(open(A + 'works.json')); im, hit = {}, set()
for k, (p, x, y, w, h, *_) in j['frames'].items():
    if not k.endswith('.s1'): continue
    if p not in im: im[p] = o.ImageBuf(B + j['files'][p]).get_pixels(o.FLOAT)
    q = im[p][y:y + h, x:x + w]; L = q[..., :3].max(2); dark = np.clip(1 - (L - .03) / .06, 0, 1) * (q[..., 3] > .9); core = box(dark > .5, 4) > .8; near = np.clip(box(core, 5) * 6, 0, 1); k0 = dark * near
    q[..., 3] *= 1 - .5 * k0; q[..., :3] *= (1 - .5 * k0)[..., None]; hit.add(p)
for p in hit: b = o.ImageBuf(np.ascontiguousarray(im[p])); b.specmod().alpha_channel = 3; b.specmod().attribute('Compression', 'webp:93'); b.write(A + j['files'][p], 'uint8'); print(j['files'][p], os.path.getsize(A + j['files'][p]) // 1024, 'KB')
