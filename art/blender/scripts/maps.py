"""Fifteen more battlefields for sprites.py. u runs right, v runs up the screen, in metres from the centre; the land is 400 by 300.
Every map is the same seen from either side (turned half round, or mirrored), so no kingdom starts better off.
water(u, v) is metres into the water. shallows: ((from), (to), half width) can be walked. forest(u, v) True where woods stand thick."""
import math
from terrain import sm, n2


def ell(u, v, cu, cv, a, b, s):
    q = 1 - math.hypot((u - cu) / a, (v - cv) / b)
    return q if q < -.8 else q - .20 * n2(u, v, .035, s) - .05 * n2(u, v, .14, s + 3)
def isle(w, u, v, cu, cv, a, b, s):
    q = math.hypot((u - cu) / a, (v - cv) / b); return w if q > 2.2 else min(w, 13 * (q - 1 + .18 * n2(u, v, .06, s)))
def turn(items):
    """The same things again for the other kingdom, turned half round."""
    out = []
    for q in items:
        out.append(q)
        if isinstance(q[0], str): out.append((q[0], -q[1], -q[2]))
        elif isinstance(q[0], list): out.append(([(-a, -b) for a, b in q[0]], *q[1:]))
        elif isinstance(q[0], tuple): out.append(((-q[0][0], -q[0][1]), (-q[1][0], -q[1][1]), q[2]))
        else: out.append((-q[0], -q[1], *q[2:]))
    return out
def flip(items):
    """The same things again, mirrored left to right."""
    out = []
    for q in items:
        out.append(q)
        if isinstance(q[0], str): out.append((q[0], -q[1], q[2]))
        elif isinstance(q[0], list): out.append(([(-a, b) for a, b in q[0]], *q[1:]))
        elif isinstance(q[0], tuple): out.append(((-q[0][0], q[0][1]), (-q[1][0], q[1][1]), q[2]))
        else: out.append((-q[0], *q[1:]))
    return out
back = lambda r: [(-a, -b) for a, b in r][::-1]


def rivers(u, v):
    w = max(9.5 + 1.6 * n2(u, v, .03, 3) - abs(u - 13 * math.sin(v / 38)), 9 + 1.6 * n2(u, v, .03, 7) - abs(v - 11 * math.sin(u / 46)), 20 * ell(u, v, 0, 0, 42, 32, 4)); return isle(w, u, v, 0, 0, 23, 15, 5)
def longwater(u, v): return 11 + 2.2 * n2(u, v, .03, 5) - abs(v - 12 * math.sin(u / 44) + 5 * math.sin(u / 19)) * .93
def kings(u, v): return isle(26 * ell(u, v, 0, 0, 86, 66, 6), u, v, 0, 0, 44, 29, 2)
ISLES = ((-112, -22, 80, 108), (112, 22, 80, 108), (-4, 112, 23, 17), (4, -112, 23, 17), (0, 0, 15, 12))
def isles(u, v):
    d = min(math.hypot((u - a) / p, (v - b) / q) * min(p, q) - min(p, q) for a, b, p, q in ISLES); return d + 6.5 * n2(u, v, .028, 4) + 2 * n2(u, v, .09, 8)
def bay(u, v): return isle(max(34 * ell(u, v, 0, -150, 82, 122, 3), -118 - v + 8 * n2(u, v, .03, 2) + 60 * (1 - sm(20, 95, abs(u))) - 25), u, v, 0, -92, 21, 14, 5)
def narrows(u, v): return abs(v) - (27 + 118 * sm(26, 128, abs(u))) + 7 * n2(u, v, .025, 6) + 2 * n2(u, v, .09, 3)
PONDS = turn([(-62, 58, 17, 12), (-24, 96, 15, 11), (-96, 22, 13, 10), (-20, 34, 13, 9), (-58, -18, 15, 10), (-34, -64, 16, 11), (-78, -118, 18, 11), (-130, 72, 17, 12), (22, 130, 16, 9), (-14, -112, 14, 10), (-176, 14, 12, 15), (-108, 122, 15, 10)])
def ponds(u, v): return 11 * max(ell(u, v, a, b, p, q, i) for i, (a, b, p, q) in enumerate(PONDS))
bend = lambda v: 60 * math.sin(v / 40)
def winding(u, v): return 10.5 + 1.8 * n2(u, v, .03, 9) - abs(u - bend(v)) / math.sqrt(1 + (1.5 * math.cos(v / 40)) ** 2)
def greatlake(u, v):
    w = 34 * ell(u, v, 0, 0, 100, 74, 8)
    for a, b, p, q, s in ((-34, 22, 19, 13, 2), (34, -22, 19, 13, 6)): w = isle(w, u, v, a, b, p, q, s)
    return w
def finger(u, v, cu, end): return 15 + 2.5 * n2(u, v, .035, cu) - math.hypot(u - cu - 9 * math.sin(v / 30), max(0, end - v))
def fjords(u, v): return max(finger(u, v, -54, -22), finger(-u, -v, -54, -22))
def pond2(u, v): return 12 * max(ell(u, v, -30, 96, 19, 12, 3), ell(u, v, 30, -96, 19, 12, 5))
dry = lambda u, v: -30.0

WEST, EAST = [(-132, -74), (132, 76)], [(-132, 74), (132, -76)]
MORE = {
    'rivers': dict(seed=11, land='green', water=rivers, bases=EAST, hills=turn([(-70, -120, 26, 11), (-186, -30, 12, 24)]),
        shallows=turn([((-17, 94), (30, 94), 7), ((-112, -24), (-112, 14), 7), ((-46, 22), (-10, 6), 6)]),
        roads=[[(-132, 74), (-60, 92), (6, 94), (70, 60), (112, 6), (132, -76)], [(-132, 74), (-112, -4), (-70, -62), (-6, -94), (60, -92), (132, -76)], [(-132, 74), (-46, 24), (-14, 6), (14, -6), (46, -24), (132, -76)]],
        dep=turn([('gold', -9, 0), ('gold', -52, -40), ('stone', -60, 48), ('iron', -34, 124), ('stone', -120, -60), ('gold', -168, -104), ('iron', -76, -92), ('stone', -168, 20)])),
    'longwater': dict(seed=12, land='spring', water=longwater, bases=[(-84, -96), (84, 96)], hills=turn([(20, -124, 26, 11), (-186, -70, 12, 28), (110, -60, 18, 11)]),
        shallows=turn([((-134, -28), (-134, 24), 9)]) + [((0, -22), (0, 22), 8)],
        roads=[[(-84, -96), (-30, -50), (0, -14), (0, 14), (30, 50), (84, 96)], [(-84, -96), (-134, -44), (-134, 14), (-90, 60), (0, 70), (84, 96)], [(-84, -96), (0, -72), (90, -60), (134, -14), (134, 44), (84, 96)]],
        dep=turn([('gold', -36, -28), ('gold', 44, -34), ('stone', -92, -36), ('iron', 84, -100), ('stone', 150, -96), ('gold', 168, -40), ('iron', -164, -110), ('stone', -8, -98)])),
    'kings': dict(seed=13, land='green', water=kings, bases=WEST, hills=turn([(-30, 124, 30, 12), (-186, 40, 12, 26)]),
        shallows=turn([((-92, -26), (-30, -8), 8)]) + turn([((-22, 74), (-10, 20), 7)]),
        roads=[[(-132, -74), (-92, -26), (-30, -8), (30, 8), (92, 26), (132, 76)], [(-132, -74), (-60, -96), (30, -104), (104, -60), (120, 0), (132, 76)], [(-132, -74), (-120, 0), (-104, 60), (-30, 100), (60, 96), (132, 76)]],
        dep=turn([('gold', -20, 6), ('gold', -4, 18), ('stone', 22, 12), ('iron', -108, 100), ('gold', -166, 96), ('stone', -60, -124), ('iron', -30, -92), ('stone', -160, 0)])),
    'isles': dict(seed=14, land='coast', water=isles, bases=[(-122, -26), (122, 26)], hills=turn([(-124, 48, 20, 11), (-128, -104, 18, 10)]),
        shallows=turn([((-64, 46), (-4, 106), 8), ((-4, 106), (52, 82), 8)]),
        roads=[[(-122, -26), (-70, 30), (-44, 66), (-4, 106), (44, 86), (84, 60), (122, 26)], [(-122, -26), (-84, -60), (-44, -86), (4, -106), (44, -66), (70, -30), (122, 26)]],
        dep=turn([('gold', -4, 116), ('gold', -62, 6), ('stone', -86, 48), ('iron', -72, -54), ('stone', -92, -92), ('gold', -154, 34), ('iron', -96, 18), ('stone', -160, -70)]) + [('gold', 0, 0)]),
    'bay': dict(seed=15, land='coast', water=bay, bases=[(-138, -22), (138, -22)], hills=flip([(-60, 60, 16, 10), (-186, 90, 12, 24)]) + [(0, 126, 34, 12)], shallows=[],
        roads=[[(-138, -22), (-90, 16), (-40, 30), (40, 30), (90, 16), (138, -22)], [(-138, -22), (-126, 60), (-70, 96), (0, 92), (70, 96), (126, 60), (138, -22)]],
        dep=flip([('gold', -26, 48), ('gold', -14, -92), ('stone', -86, 46), ('iron', -44, 102), ('gold', -160, 110), ('stone', -100, 124), ('iron', -96, -46), ('stone', -168, -84), ('gold', -110, -84)]) + [('gold', 0, 70)]),
    'lanes': dict(seed=16, land='high', water=dry, bases=[(-150, 0), (150, 0)], hills=turn([(-40, 8, 9, 7), (-100, 126, 22, 11)]), shallows=[],
        ridges=turn([([(-98, 52), (-60, 56), (-20, 50)], 13, 15), ([(20, 54), (60, 48), (98, 52)], 13, 15)]),
        roads=[[(-150, 0), (-60, -6), (0, 0), (60, 6), (150, 0)], [(-150, 0), (-116, 60), (-60, 92), (0, 88), (60, 92), (116, 60), (150, 0)], [(-150, 0), (-116, -60), (-60, -92), (0, -88), (60, -92), (116, -60), (150, 0)], [(0, 88), (0, -88)]],
        dep=turn([('gold', -26, 24), ('gold', -40, 112), ('stone', -76, 24), ('iron', -100, 102), ('stone', 34, 108), ('iron', -72, -18), ('gold', 176, 100), ('stone', -170, 96)])),
    'plains': dict(seed=17, land='spring', water=pond2, bases=WEST, hills=turn([(-90, 40, 11, 8)]), knolls=8, shallows=[],
        roads=[[(-132, -74), (-60, -30), (0, 0), (60, 30), (132, 76)], [(-132, -74), (-120, 30), (-60, 70), (20, 70), (132, 76)], [(-132, -74), (-20, -70), (60, -70), (120, -30), (132, 76)]],
        dep=turn([('gold', -20, 22), ('gold', -110, 104), ('stone', -56, 8), ('iron', -44, -52), ('stone', -72, 116), ('iron', -160, 40), ('gold', 44, -132), ('stone', 20, -44)])),
    'narrows': dict(seed=18, land='coast', water=narrows, bases=[(-142, -4), (142, 4)], hills=turn([(-100, 58, 15, 9), (-184, 90, 12, 20)]) + [(0, 0, 10, 7)], shallows=[],
        roads=[[(-142, -4), (-80, 12), (-30, 13), (30, 13), (80, 12), (142, 4)], [(-142, -4), (-80, -12), (-30, -13), (30, -13), (80, -12), (142, 4)]],
        dep=turn([('gold', -40, 2), ('gold', -104, 88), ('stone', -72, 30), ('iron', -78, -34), ('stone', -112, -66), ('iron', -150, 60), ('gold', -166, -104), ('stone', -178, 40)])),
    'ponds': dict(seed=19, land='green', woods=(('t_birch', 't_white', 't_beech'), ('t_birch', 't_oak', 't_birch'), ('t_oak', 't_beech', 't_white')), water=ponds, bases=WEST, hills=[], knolls=10, shallows=[],
        roads=[[(-132, -74), (-100, -12), (-40, 8), (0, 0), (40, -8), (100, 12), (132, 76)], [(-132, -74), (-128, 30), (-98, 72), (-54, 83), (0, 66), (34, 84), (90, 92), (132, 76)], [(-132, -74), (-90, -92), (-34, -84), (0, -66), (54, -83), (98, -72), (128, -30), (132, 76)]],
        dep=turn([('gold', -8, 14), ('gold', -80, 88), ('stone', -72, 26), ('iron', -30, 66), ('stone', -10, -40), ('iron', -160, 104), ('gold', -112, -28), ('stone', 60, -128)])),
    'ring': dict(seed=20, land='high', water=lambda u, v: 9 * ell(u, v, 0, 0, 13, 9, 2), bases=WEST, hills=turn([(-40, 122, 24, 11), (-184, 50, 12, 26)]), shallows=[],
        ridges=turn([([(-66, -12), (-62, 14), (-46, 34)], 12, 15), ([(-18, 48), (10, 50), (34, 42)], 12, 15)]),
        roads=[[(-132, -74), (-90, -46), (-52, -30), (-22, -10), (22, 10), (52, 30), (90, 46), (132, 76)], [(-132, -74), (-104, 10), (-70, 66), (0, 84), (80, 80), (132, 76)], [(-132, -74), (-80, -80), (0, -84), (70, -66), (104, -10), (132, 76)], [(-70, 66), (-32, 42), (-20, 14)], [(70, -66), (32, -42), (20, -14)]],
        dep=turn([('gold', -28, 14), ('gold', 6, 24), ('stone', -30, -8), ('iron', -90, 30), ('stone', -88, 96), ('iron', -20, -116), ('gold', -164, 100), ('stone', -160, 0)])),
    'oldwood': dict(seed=21, land='green', woods=(('t_oak_large', 't_oak', 't_oak'), ('t_beech', 't_oak_large', 't_oak'), ('t_oak', 't_beech', 't_birch')), water=dry, bases=EAST, hills=[], knolls=9, shallows=[],
        forest=lambda u, v: abs(u) < 78 + 12 * n2(u, v, .03, 4) and all(math.hypot(u - a, v - b) > r for a, b, r in ((0, 0, 21), (-46, 66, 15), (46, -66, 15), (-40, -62, 14), (40, 62, 14), (0, 118, 13), (0, -118, 13))),
        roads=[[(-132, 74), (-90, 40), (-40, 22), (0, 0), (40, -22), (90, -40), (132, -76)], [(-132, 74), (-46, 66), (0, 116), (40, 62), (96, 30), (132, -76)], [(-132, 74), (-96, -30), (-40, -62), (0, -116), (46, -66), (132, -76)]],
        dep=turn([('gold', -10, 8), ('gold', -46, 70), ('stone', -42, -66), ('iron', -4, 120), ('stone', -110, -30), ('iron', -104, 10), ('gold', -160, -100), ('stone', -100, 126)])),
    'winding': dict(seed=22, land='spring', water=winding, bases=WEST, hills=turn([(-120, 90, 20, 11)]), bridges=[-62, 62],
        shallows=[((-14, 9), (14, -9), 8)] + turn([((-34, 126), (24, 126), 8)]),
        roads=[[(-132, -74), (-110, -62), (-30, -62), (-10, -30), (-13, 8), (13, -8), (10, 30), (30, 62), (110, 62), (132, 76)], [(-132, -74), (-110, 10), (-60, 100), (-20, 126), (14, 126), (80, 112), (132, 76)], [(-132, -74), (-80, -112), (-14, -126), (20, -126), (60, -100), (110, -10), (132, 76)]],
        dep=turn([('gold', -30, 16), ('gold', -26, 74), ('stone', -86, 30), ('iron', 4, 90), ('stone', -14, -84), ('iron', -164, 30), ('gold', -166, 112), ('stone', -40, -124)])),
    'teeth': dict(seed=23, land='high', water=dry, bases=EAST, hills=turn([(-184, -30, 12, 26)]), knolls=6, shallows=[],
        ridges=turn([([(a, b), (a + p, b + q)], r, 17) for a, b, p, q, r in ((-6, 130, 5, 3, 13), (-36, 100, 4, -5, 11), (8, 88, 6, 2, 12), (-20, 56, 3, 6, 12), (16, 50, -4, 4, 10), (-54, 34, 5, 2, 11), (-8, 20, 5, 3, 10), (-36, -8, 3, 5, 12), (-68, -22, 4, 4, 10), (-76, 74, 4, -3, 10), (-48, -54, 5, -3, 12), (-84, -84, 5, 4, 12))]),
        roads=[[(-132, 74), (-98, 46), (-62, 12), (-36, 11), (-16, 2), (16, -2), (36, -11), (62, -12), (98, -46), (132, -76)], [(-132, 74), (-104, 102), (-62, 119), (-16, 111), (26, 106), (35, 74), (66, 53), (102, 34), (132, -76)], [(-132, 74), (-102, -34), (-66, -53), (-35, -74), (-26, -106), (16, -111), (62, -119), (104, -102), (132, -76)]],
        dep=turn([('gold', -28, 28), ('gold', 14, 112), ('stone', -50, 62), ('iron', -84, 116), ('stone', -100, 6), ('iron', -108, -58), ('gold', -166, -104), ('stone', -60, -100)])),
    'greatlake': dict(seed=24, land='green', woods=(('t_beech', 't_oak', 't_pink'), ('t_birch', 't_beech', 't_oak'), ('t_white', 't_oak', 't_beech')), water=greatlake, bases=[(-146, -40), (146, 42)], hills=turn([(-60, 118, 24, 10), (-184, 70, 12, 24)]), shallows=[],
        roads=[[(-146, -40), (-126, 40), (-80, 88), (0, 98), (80, 84), (146, 42)], [(-146, -40), (-80, -84), (0, -98), (80, -88), (126, -40), (146, 42)]],
        dep=turn([('gold', -34, 22), ('gold', -10, 120), ('stone', -110, 76), ('iron', -120, 20), ('stone', 40, 112), ('iron', -96, -110), ('gold', -170, 116), ('stone', -164, -112)])),
    'fjords': dict(seed=25, land='high', woods=(('t_pine', 't_birch', 't_pine'), ('t_birch', 't_birch', 't_pine'), ('t_pine', 't_beech', 't_birch')), water=fjords, bases=[(-138, 40), (138, -40)], hills=turn([(-8, 116, 20, 11), (-116, -84, 18, 11), (-100, 116, 14, 11)]), shallows=[],
        roads=[[(-138, 40), (-110, -20), (-60, -62), (-10, -30), (10, 30), (60, 62), (110, 20), (138, -40)], [(-138, 40), (-126, -50), (-60, -84), (0, 0), (60, 84), (126, 50), (138, -40)]],
        dep=turn([('gold', -14, 24), ('gold', -18, 84), ('stone', -82, -46), ('iron', 6, 62), ('stone', 26, 128), ('iron', -96, -10), ('gold', -166, -100), ('stone', -160, 104)])),
}
for _m in MORE.values(): _m.setdefault('fords', []); _m.setdefault('bridges', [])
