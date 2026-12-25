"""Contact sheet: blender's python art/ui/icons_sheet.py OUT.png names..."""
import sys, os, numpy as np, OpenImageIO as oiio
H = os.path.dirname(os.path.abspath(__file__)); out, S, C, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]; D = os.environ.get('SRC', os.path.join(H, 'icons'))
names = names or sorted(f[:-4] for f in os.listdir(D) if f.endswith('.png')); rows = -(-len(names) // C); im = np.zeros((rows * S, C * S, 3), 'f') + np.array([.13, .075, .04], 'f')
for i, n in enumerate(names):
    p = f'{D}/{n}.png'
    if not os.path.exists(p): continue
    a = oiio.ImageBuf(p); a = oiio.ImageBufAlgo.resize(a, roi=oiio.ROI(0, S, 0, S, 0, 1, 0, 4)).get_pixels(oiio.FLOAT); y, x = i // C * S, i % C * S; al = np.clip(a[..., 3:], 0, 1); im[y:y + S, x:x + S] = im[y:y + S, x:x + S] * (1 - al) + np.clip(a[..., :3], 0, 1)
oiio.ImageBuf(np.ascontiguousarray(im)).write(out, 'uint8'); print(len(names), names)
