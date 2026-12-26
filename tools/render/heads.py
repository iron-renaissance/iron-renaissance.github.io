import sys, os
sys.path.insert(0, __import__("os").environ["HOME"] + "/Desktop/Iron Renaissance/art/blender/scripts"); sys.dont_write_bytecode = True
from sprites import *
L = {**UNITS, **BOSSES}; cw = .56; ppm = 420
for name, keys in [q.split('=') for q in os.environ['ROWS'].split(';')]:
    sc = clear(); fill(sc); people.LOD[0] = 1.0; keys = keys.split(',')
    for i, k in enumerate(keys): n = L[k]; a = make(n); sc.collection.children.link(a.col); bust(a, n, RT * (i * cw) - VD * (i * 40))
    shoot(sc, name, len(keys) * cw * ppm, cw * ppm, RT * ((len(keys) - 1) / 2 * cw) - VD * 140, [], ppm, 1200, 24)
