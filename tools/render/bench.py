"""Looks at models at game scale and enlarged on real battlefield grass. blender -b --factory-startup -P bench.py -- out.png PPM asset[:rot[:frame]] ..."""
import sys, os; R_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'); sys.path.insert(0, os.path.join(R_, 'art/blender/scripts')); arg = sys.argv[sys.argv.index('--') + 1:]; sys.argv = ['x', '--']; os.environ['RAW'] = os.path.dirname(arg[0])
import sprites as S, json
S.setdefault = 0
try: import nature
except ImportError: pass
n = os.path.basename(arg[0])[:-4]; it = [(f'q{i}', q.split(':')[0], float((q.split(':') + ['0'])[1]), int((q.split(':') + ['0', '1'])[2])) for i, q in enumerate(arg[2:])]
S.ground_sheet(n, it, ppm=float(arg[1]), maxw=int(os.environ.get('MAXW', 1900)), lod=.6)
import numpy as np, OpenImageIO as oiio
a = oiio.ImageBuf(arg[0]).get_pixels(oiio.FLOAT); h, w = a.shape[:2]; g = np.array([.27, .29, .13]) * (1 + .10 * np.random.RandomState(1).randn(h, w, 1)); c = np.ones((h, w, 4), 'f'); al = a[..., 3:4]; c[..., :3] = np.clip(a[..., :3] + g * (1 - al), 0, 1); oiio.ImageBuf(c[..., :3].astype('f').copy()).write(arg[0]); print('BENCH', w, h)
