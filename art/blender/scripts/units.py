"""Rigged people, mounts and livestock. All humans share one skeleton so actions are reusable."""
import bisect
from kit import *
from people import *
import people

BONES = [('root', None, (0, 0, 0)), ('hips', 'root', (0, 0, HIP)), ('spine', 'hips', (0, 0, 1.06)), ('head', 'spine', (0, 0, 1.53)), ('cape', 'spine', (0, .12, 1.45))]
for S, q in (('L', 1), ('R', -1)):
    BONES += [(f'uarm.{S}', 'spine', (q * .225, 0, SH)), (f'farm.{S}', f'uarm.{S}', (q * .245, 0, EL)), (f'hand.{S}', f'farm.{S}', (q * .25, 0, WR)),
              (f'thigh.{S}', 'hips', (q * .105, 0, HIP - .03)), (f'shin.{S}', f'thigh.{S}', (q * .11, 0, KN)), (f'foot.{S}', f'shin.{S}', (q * .11, 0, AN))]
HB = [('hroot', None, (0, 0, 0)), ('hbody', 'hroot', (0, 0, 1.15)), ('hneck', 'hbody', (0, -.68, 1.32)), ('hhead', 'hneck', (0, -1.06, 1.86)), ('htail', 'hbody', (0, .83, 1.36))]
for S, q in (('L', 1), ('R', -1)):
    for E, y in (('F', -.55), ('B', .60)):
        HB += [(f'h{E}up.{S}', 'hbody', (q * .17, y, 1.0)), (f'h{E}lo.{S}', f'h{E}up.{S}', (q * .17, y + (.0 if E == 'F' else .07), .56))]
SEAT = (0, .02, .60)  # rider offset


def plume(b, mat, z=1.84, k=1.0):
    with b.bone('head'):
        for j in range(5): b.tube([(0, .02, z), (j * .008 - .016, .05, z + .13 * k), (j * .015 - .03, .16 * k, z + .17 * k), (j * .018 - .036, .29 * k, z + .05 * k), (j * .02 - .04, .32 * k, z - .08 * k)], [.012, .035, .042, .03, .006], mat, 6)


def helm(b, kind, mat='steel', trim='brass', feather='team'):
    with b.bone('head'):
        if kind == 'kettle': b.lathe((0, 0, 1.715), [(.205, 0), (.20, .012), (.118, .042), (.114, .09), (.07, .15), (.004, .17)], mat, 18); b.torus((0, 0, 1.765), .116, .008, trim, seg=18, sec=4)
        elif kind == 'morion':
            b.lathe((0, 0, 1.73), [(.125, 0), (.12, .05), (.085, .12), (.004, .155)], mat, 18)
            b.surf(lambda u, v: (math.cos(u * TAU) * lerp(.118, .19, v) * (.9), math.sin(u * TAU) * lerp(.118, .215, v), 1.735 + .06 * v * (math.sin(u * TAU) ** 2) * 1.2 - .02 * v), 24, 2, mat)
            b.prism([(-.12, .10), (.12, .10), (.07, .20), (0, .225), (-.07, .20)], .014, mat, (0, 0, 1.73), (0, 0, 90)); feather and plume(b, feather, 1.80, .7)
        elif kind == 'sallet':
            b.ball((0, .008, 1.70), (.127, .145, .15), mat, 18, 10, z0=-.18); b.surf(lambda u, v: (math.cos(math.pi * u) * (.127 + .03 * v), .008 + math.sin(math.pi * u) * (.145 + .10 * v), 1.675 - v * .07), 14, 3, mat)
            b.box((0, -.133, 1.685), (.19, .03, .018), 'eye', ch=0); b.lathe((0, -.012, 1.565), [(.10, 0), (.125, .06), (.128, .115)], mat, 16, 1, 1.08); b.prism([(-.14, .10), (.15, .10), (.07, .165), (-.05, .165)], .012, trim, (0, 0, 1.70), (0, 0, 90))
        elif kind == 'great':
            b.lathe((0, 0, 1.55), [(.128, 0), (.135, .10), (.13, .23), (.07, .30), (.004, .315)], mat, 18, 1, 1.12); b.box((0, -.148, 1.69), (.20, .02, .017), 'eye', ch=0); b.box((0, -.153, 1.56), (.022, .012, .27), trim, ch=0); b.box((0, -.155, 1.71), (.2, .012, .02), trim, ch=0)
            [b.ball((x, -.146, z), .007, 'eye', 5, 4) for x in (-.05, -.03, .03, .05) for z in (1.60, 1.63)]
        elif kind == 'nasal': b.lathe((0, 0, 1.71), [(.122, 0), (.118, .06), (.08, .14), (.004, .195)], mat, 16, 1, 1.08); b.torus((0, 0, 1.72), .122, .011, trim, seg=16, sec=4); b.box((0, -.137, 1.645), (.02, .012, .085), mat)
        elif kind == 'hood':
            b.surf(lambda u, v: (math.cos(math.pi * (.5 + (u - .5) * 1.62) ) * .135 * math.sin(math.pi * (.10 + v * .78)) ** .6, .02 + math.sin(math.pi * (.5 + (u - .5) * 1.62)) * .15 * math.sin(math.pi * (.10 + v * .78)) ** .6 + .05 * (1 - v) ** 3, 1.865 - v * .33), 16, 10, mat); b.lathe((0, .01, 1.42), [(.225, 0), (.20, .05), (.125, .13), (.10, .16)], mat, 16, 1, .78)
        elif kind == 'cap': b.ball((0, .012, 1.745), (.13, .14, .085), mat, 14, 7, z0=-.15); b.torus((0, .01, 1.74), .118, .016, trim, seg=16, sec=5)
        elif kind == 'beret': b.ball((.02, .015, 1.80), (.165, .165, .05), mat, 16, 7, rot=(0, 12, 0)); b.torus((0, .005, 1.77), .115, .017, trim, seg=16, sec=5); feather and plume(b, feather, 1.80, .8)
        elif kind == 'straw': b.lathe((0, 0, 1.745), [(.235, 0), (.22, .012), (.12, .03), (.11, .09), (.06, .115), (.003, .12)], 'straw', 18); b.torus((0, 0, 1.785), .117, .012, trim, seg=16, sec=4)
        elif kind == 'widebrim': b.surf(lambda u, v: (math.cos(u * TAU) * lerp(.115, .245, v), math.sin(u * TAU) * lerp(.12, .25, v), 1.765 + .06 * v * max(0, math.cos(u * TAU)) ** 2 + .012 * math.sin(u * TAU * 2)), 24, 3, mat); b.lathe((0, 0, 1.76), [(.12, 0), (.108, .085), (.07, .11), (.003, .115)], mat, 16); b.torus((0, 0, 1.785), .119, .013, trim, seg=16, sec=4); feather and plume(b, feather, 1.80, 1)
        elif kind == 'crown':
            b.lathe((0, 0, 1.765), [(.118, 0), (.13, .055), (.124, .055), (.112, 0)], 'gold', 16, 1, 1.06, smooth=False)
            for i in range(8): a = TAU * i / 8; b.prism([(-.026, 0), (.026, 0), (0, .075)], .012, 'gold', (math.sin(a) * .128, -math.cos(a) * .135, 1.815), (0, 0, i * 45)); b.ball((math.sin(a) * .13, -math.cos(a) * .137, 1.89), .012, 'red' if i % 2 else 'team', 6, 4)
            b.ball((0, 0, 1.79), (.11, .118, .085), 'team', 12, 6, z0=0)
        elif kind == 'mitre': b.prism([(-.10, 0), (.10, 0), (.12, .16), (0, .32), (-.12, .16)], .14, mat, (0, 0, 1.75)); b.box((0, -.075, 1.76), (.03, .012, .25), 'gold'); b.box((0, -.078, 1.77), (.20, .012, .03), 'gold')
        elif kind == 'horned': b.lathe((0, 0, 1.71), [(.125, 0), (.12, .06), (.075, .14), (.004, .17)], mat, 16, 1, 1.08); b.lathe((0, 0, 1.70), [(.14, 0), (.145, .03), (.125, .05)], 'fur', 14); [b.tube([(q * .11, 0, 1.76), (q * .20, 0, 1.79), (q * .25, -.01, 1.90), (q * .23, -.02, 2.0)], [.036, .03, .02, .003], 'horn', 7) for q in (-1, 1)]
        elif kind == 'visor': b.ball((0, 0, 1.70), (.13, .145, .155), mat, 16, 10, z0=-.7); b.tube([(0, -.10, 1.68), (0, -.21, 1.665)], [.095, .012], mat, 12); b.box((0, -.128, 1.725), (.18, .035, .014), 'eye', ch=0); b.lathe((0, 0, 1.52), [(.13, 0), (.112, .06)], mat, 14); feather and plume(b, feather, 1.84)
        elif kind == 'turban': b.ball((0, .01, 1.77), (.15, .16, .10), mat, 14, 8); [b.torus((0, .01, 1.745 + i * .035), .135 - i * .02, .026, mat, (8 * (-1) ** i, 6, 0), 16) for i in range(3)]; b.ball((0, -.15, 1.79), .022, 'gold', 7, 5)

        elif kind == 'spired':  # a pointed steel cap wound with cloth, mail hanging over the neck
            b.lathe((0, .006, 1.775), [(.124, 0), (.120, .06), (.092, .125), (.045, .175), (.016, .21), (.010, .29), (.002, .32)], mat, 20, 1, 1.08); b.ball((0, .006, 1.995), .015, 'brass', 9, 6); [b.torus((0, .016, 1.778 + i * .030), .134 - i * .013, .027, trim, ((-7, 5, -3)[i], 6 - 5 * i, 0), 22) for i in range(3)]; b.ball((0, -.156, 1.800), .015, 'brass', 8, 6)
            b.surf(lambda u, v: (math.cos(math.pi * (.02 + .96 * u)) * (.118 + .040 * v), .012 + math.sin(math.pi * (.02 + .96 * u)) * (.130 + .040 * v), 1.765 - v * .27), 18, 6, 'mail')


def cape(b, mat='team', L=1.0, w=.30, trim='gold'):
    def fn(u, v): a = (u - .5) * (2.5 - .9 * v); r = lerp(.20, w, v) * (1 + .06 * math.sin(u * 22) * v); return Vector((math.sin(a) * r * 1.1, .035 + math.cos(a) * r * .72 + .10 * v * v, 1.48 - v * L))
    b.surf(fn, 22, 9, mat, wf=lambda p: 'spine' if p.z > 1.42 else 'cape')
    if trim: b.surf(lambda u, v: fn(u, 1) + Vector((0, .006, v * .045)), 22, 1, trim, wf=lambda p: 'cape')
    with b.bone('spine'): [b.ball((q * .13, -.12, 1.455), .026, 'gold', 8, 5) for q in (-1, 1)]


# ----- held gear: rest pose arm hangs down, so a weapon shaft runs along -Y (up once the elbow is bent)
HR, HL = (-.25, 0, WR - .05), (.25, 0, WR - .05)
def shaft(b, up, dn, r=.022, mat='plank', bone='hand.R', at=HR):
    b.rod((at[0], at[1] + dn, at[2]), (at[0], at[1] - up, at[2]), r, mat, seg=7); return at[1] - up


def blade(b, L=.84, w=.094, at=HR, bone='hand.R', hilt='brass', mat='steel'):
    with b.bone(bone), b.at(at, (90, 0, 0)):
        b.rod((0, 0, -.10), (0, 0, .07), .016, 'leather', seg=6); b.ball((0, 0, -.115), .027, hilt, 7, 5); b.box((0, 0, .065), (.19, .032, .025), hilt)
        b.add([(-w / 2, 0, .08), (0, -.016, .08), (w / 2, 0, .08), (0, .016, .08), (-w * .36, 0, L), (0, -.006, L), (w * .36, 0, L), (0, .006, L), (0, 0, L + .10)], [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 8], [5, 6, 8], [6, 7, 8], [7, 4, 8]], mat)


def weapon(b, k):
    if k == 'sword': blade(b)
    elif k == 'greatsword': blade(b, 1.22, .095)
    elif k == 'rapier':
        blade(b, .95, .036)
        with b.bone('hand.R'), b.at(HR, (90, 0, 0)): b.ball((0, 0, .055), (.055, .055, .035), 'brass', 10, 5, z0=-.2); b.torus((0, 0, -.01), .062, .007, 'brass', (90, 0, 0), 12, 4)
    elif k == 'sabre':
        with b.bone('hand.R'), b.at(HR, (90, 0, 0)): b.rod((0, 0, -.09), (0, 0, .06), .017, 'leather', seg=6); b.box((0, 0, .06), (.14, .035, .022), 'brass'); b.tube([(0, 0, .07), (.01, 0, .3), (-.035, 0, .55), (-.13, 0, .78)], [.040, .043, .042, .005], 'steel', 6, sy=.28)
    elif k in ('scimitar', 'greatscimitar'):  # wide and strongly curved, widest near the point
        g = 1.0 if k == 'scimitar' else 1.42; pts = [(-.012, .07), (.028, .24), (.012, .42), (-.060, .60), (-.175, .74)]; wd = [.030, .036, .046, .056, .004]
        with b.bone('hand.R'), b.at(HR, (90, 0, 0)): b.rod((0, 0, -.10 * g - (.10 if g > 1 else 0)), (0, 0, .06), .018, 'leather', seg=7); b.ball((0, 0, -.115 * g - (.10 if g > 1 else 0)), .028, 'gold', 8, 6); b.box((0, 0, .055), (.19, .04, .024), 'gold'); b.tube([(x * g, 0, .07 + (z - .07) * g) for x, z in pts], [w * (1.18 if g > 1 else 1) for w in wd], 'steel', 8, sy=.20)
    elif k in ('spear', 'pike', 'halberd', 'lance', 'banner', 'harpoon', 'rammer'):
        up, dn = dict(spear=(1.25, .75), pike=(2.6, 1.0), halberd=(1.15, .8), lance=(2.0, .7), banner=(1.9, .85), harpoon=(1.15, .7), rammer=(1.1, .8))[k]
        with b.bone('hand.R'):
            y = shaft(b, up, dn, .024 if k == 'lance' else .018, 'team' if k == 'lance' else 'plank')
            with b.at((HR[0], y, HR[2]), (90, 0, 0)):
                if k == 'halberd':
                    b.lathe((0, 0, 0), [(.025, 0), (.032, .06), (.003, .38)], 'steel', 6); b.prism([(.02, .03), (.11, -.05), (.21, -.03), (.235, .08), (.20, .20), (.10, .15), (.02, .15)], .013, 'steel', rot=(0, 0, 90)); b.prism([(-.02, .06), (-.02, .12), (-.17, .07)][::-1], .013, 'steel', rot=(0, 0, 90)); b.ball((0, 0, -.06), (.036, .036, .06), 'team', 7, 5)
                elif k == 'banner': b.lathe((0, 0, 0), [(.02, 0), (.04, .06), (.003, .16)], 'gold', 7)
                elif k == 'rammer': b.rod((0, 0, -.02), (0, 0, .16), .055, 'fur', seg=12); b.rod((0, 0, .16), (0, 0, .19), .058, 'wood', seg=12)
                elif k == 'harpoon': b.lathe((0, 0, 0), [(.022, 0), (.014, .2), (.035, .22), (.002, .34)], 'steel', 6); [b.tube([(0, 0, .24), (q * .05, 0, .13)], [.012, .002], 'steel', 5) for q in (-1, 1)]
                else: b.lathe((0, 0, -.04), [(.022, 0), (.026, .05), (.045, .12), (.003, .30)], 'steel', 6, 1, .35)
                if k == 'lance': b.lathe((0, 0, -1.92), [(.03, 0), (.10, .06), (.03, .22)], 'steel', 10)
            if k in ('spear', 'lance'): b.surf(lambda u, v: (HR[0] + .02 + u * .34, y + .12 + v * .2 + (u * v - u * .5) * .06, HR[2] + .03 * math.sin(u * 7)), 6, 2, 'team')
            if k == 'banner':
                b.rod((HR[0] - .02, y + .06, HR[2]), (HR[0] + .74, y + .06, HR[2]), .014, 'brass', seg=5); b.surf(lambda u, v: (HR[0] + .02 + u * .7, y + .06 + v * 1.0 - (.14 * (1 - abs(u - .5) * 2) if v > .99 else 0), HR[2] + .035 * math.sin(v * 7 + u * 2)), 6, 8, 'team')
                b.sigil((HR[0] + .37, y + .54, HR[2] + .05), .5, 'white', (90, 0, 0), .025); b.sigil((HR[0] + .37, y + .54, HR[2] - .05), .5, 'white', (90, 0, 0), .025)
    elif k in ('axe', 'pick', 'hammer', 'mace', 'waraxe', 'scythe', 'hoe'):
        up, dn = dict(axe=(.55, .22), pick=(.58, .22), hammer=(.32, .12), mace=(.5, .15), waraxe=(.85, .4), scythe=(1.0, .55), hoe=(.95, .5))[k]
        with b.bone('hand.R'):
            y = shaft(b, up, dn, .017)
            with b.at((HR[0], y, HR[2]), (90, 0, 90)):
                if k in ('axe', 'waraxe'):
                    q = 1 if k == 'axe' else 1.5; hd = [(-.02 * q, -.03 * q), (.07 * q, -.045 * q), (.15 * q, -.10 * q), (.17 * q, .0), (.15 * q, .09 * q), (.07 * q, .035 * q), (-.02 * q, .035 * q)]; b.prism(hd, .022, 'steel'); k == 'waraxe' and b.prism([(-x, z) for x, z in hd][::-1], .022, 'steel')
                elif k == 'pick': b.tube([(-.26, 0, -.09), (-.13, 0, .0), (0, 0, .02), (.13, 0, .0), (.26, 0, -.09)], [.004, .024, .03, .024, .004], 'iron', 6)
                elif k == 'hammer': b.box((0, 0, -.03), (.17, .065, .065), 'iron')
                elif k == 'mace': b.ball((0, 0, .02), .055, 'iron', 8, 6); [b.prism([(.03, -.05), (.085, 0), (.03, .09)], .012, 'steel', rot=(0, 0, i * 60)) for i in range(6)]
                elif k == 'scythe': b.tube([(0, 0, 0), (.2, 0, .02), (.42, 0, -.03), (.6, 0, -.14)], [.03, .035, .028, .003], 'steel', 6, sy=.25)
                elif k == 'hoe': b.box((.07, 0, -.05), (.03, .16, .1), 'iron'); b.rod((0, 0, 0), (.08, 0, .02), .012, 'iron')
    elif k in ('bow', 'longbow'):
        q = .62 if k == 'bow' else .86
        with b.bone('hand.L'):
            x, y, z = HL; b.tube([(x, -q, z + .20), (x, -q * .72, z + .045), (x, -q * .3, z - .02), (x, 0, z), (x, q * .3, z - .02), (x, q * .72, z + .045), (x, q, z + .20)], [.007, .014, .018, .021, .018, .014, .007], 'wood', 6); b.rod((x, -q, z + .20), (x, q, z + .20), .004, 'white', seg=4)
        with b.bone('spine'):
            with b.at((-.10, .17, 1.05), (0, 24, 0)): b.lathe((0, 0, 0), [(.05, 0), (.065, .42), (.07, .46)], 'leather', 10); [b.rod((math.cos(i * 2.4) * .035, math.sin(i * 2.4) * .035, .3), (math.cos(i * 2.4) * .045, math.sin(i * 2.4) * .045, .60), .012, 'white' if i % 2 else 'team', seg=5) for i in range(7)]
            b.beam((-.18, -.06, 1.42), (.14, -.13, 1.08), .035, 'leather', h=.012)
    elif k in ('musket', 'arquebus', 'crossbow', 'pistol', 'handcannon', 'blunderbuss'):  # barrel along -Z in rest pose
        with b.bone('hand.R'), b.at(HR, (180, 0, 0)):  # local +Z runs forward along the forearm
            if k == 'crossbow': b.box((0, .03, -.22), (.05, .07, .78), 'wood'); b.tube([(-.36, .03, .42), (-.2, .03, .52), (0, .03, .56), (.2, .03, .52), (.36, .03, .42)], [.009, .02, .024, .02, .009], 'steel', 6); [b.rod((q * .36, .03, .42), (0, .03, .12), .004, 'white', seg=4) for q in (-1, 1)]; b.rod((0, .075, .1), (0, .075, .6), .009, 'plank', seg=5)
            elif k == 'pistol': b.rod((0, .02, .02), (0, .02, .34), .017, 'steel', seg=8); b.box((0, 0, -.02), (.035, .045, .24), 'wood'); b.beam((0, -.01, 0), (0, -.09, -.08), .035, 'wood')
            else:
                L = dict(musket=1.12, arquebus=.92, handcannon=.62, blunderbuss=.6)[k]; r = .017 if k in ('musket', 'arquebus') else .035
                b.tube([(0, .035, .05), (0, .035, L * .92), (0, .035, L)], [r * 1.15, r, r * (1.2 if k != 'blunderbuss' else 2.2)], 'steel' if k != 'handcannon' else 'bronze', 9); b.box((0, .005, -.02), (.042, .05, L * .78), 'wood'); b.prism([(-.022, -.36), (.022, -.36), (.022, .02), (-.022, .02)], .085, 'wood', (0, -.012, 0)); b.box((.03, .035, .03), (.018, .05, .12), 'brass'); [b.torus((0, .02, L * q), .033, .006, 'brass', seg=9, sec=4) for q in (.4, .7)]
    elif k == 'staff':
        with b.bone('hand.R'): y = shaft(b, .95, .85, .02, 'gold'); b.torus((HR[0] + .06, y - .06, HR[2]), .085, .016, 'gold', seg=14, arc=.8)
    elif k == 'sceptre':
        with b.bone('hand.R'): y = shaft(b, .35, .18, .016, 'gold'); b.ball((HR[0], y, HR[2]), .045, 'red', 9, 6); b.torus((HR[0], y, HR[2]), .05, .01, 'gold', seg=12)
    elif k == 'torchpot':
        with b.bone('hand.R'): b.ball((HR[0], -.02, HR[2] - .06), .075, 'black', 10, 7); b.rod((HR[0], -.09, HR[2] - .06), (HR[0], -.14, HR[2] - .05), .012, 'rope', seg=5); b.ball((HR[0], -.15, HR[2] - .05), .022, 'glow', 6, 4)
    elif k == 'dagger': blade(b, .30, .035)
    elif k == 'spanner':
        with b.bone('hand.R'), b.at(HR, (90, 0, 0)): b.rod((0, 0, -.1), (0, 0, .32), .018, 'iron'); b.torus((0, 0, .38), .055, .018, 'iron', (90, 0, 0), 10, arc=.78)


def shield(b, k, mat='team'):
    with b.bone('farm.L'), b.at((.325, 0, 1.0), (0, 0, 90)):
        if k == 'round': b.lathe((0, 0, 0), [(.30, 0), (.27, .03), (.10, .055), (.07, .10), (.003, .115)], mat, 20, rot=(90, 0, 0)); b.torus((0, 0, 0), .30, .018, 'steel', (90, 0, 0), 20); b.ball((0, -.08, 0), .06, 'brass', 9, 6)
        else:
            w, h = (.25, .34) if k == 'heater' else (.32, .60); base = -.62 if k == 'heater' else -1.0
            def fn(u, v): x = (u - .5) * 2; t = v; wd = w * (1 if t < .45 or k == 'tower' else math.cos((t - .45) / .55 * math.pi / 2) ** .7); return (x * wd, -.05 + .07 * x * x, h - t * 2 * h)
            b.surf(fn, 10, 14, mat); b.surf(lambda u, v: Vector(fn(u, v)) + Vector((0, .014, 0)), 10, 14, 'wood'); b.sigil((0, -.07, .02), w * 1.35, 'linen', depth=.012)
            for u in (0, 1): b.tube([Vector(fn(u, v / 14)) for v in range(14 if k == 'heater' else 15)], .014, 'steel', 5)
            b.tube([Vector(fn(u / 8, 0)) for u in range(9)], .014, 'steel', 5); k == 'tower' and b.tube([Vector(fn(u / 8, 1)) for u in range(9)], .014, 'steel', 5)


def r_(z): return .180 + .040 * math.sin(max(0, min(1, (z - 1.0) / .42)) * math.pi * .62) + .010 * max(0, 1.02 - z) * 8 - .03 * max(0, z - 1.42) * 10


def human(A, s, b=None, at=(0, 0, 0)):
    """Build one person from a specification dictionary."""
    b = b or A.part('body'); b.ao = False; g = s.get; k = g('scale', 1.0); skin = g('skin', 'skin')
    with b.at(at, None, k):
        coat, leg, boot = g('coat', 'team'), g('leg', 'brown'), g('boot', 'leather'); body = g('body', 'tunic'); pl = g('plate')
        limbs(b, g('sleeve', coat), g('fore', g('sleeve', coat)), g('glove', skin), leg, g('shin', leg), boot, g('bulk', 1.0) * (1 if g('female') else people.STURDY), skin, pl, g('cuff'), body == 'doublet')
        torso(b, coat, .15 * g('girth', 1), .195 * g('chest', 1) * (1 if g('female') or g('armour') else 1.05), g('belt', 'leather'), female=g('female', False), collar=not g('fur') and body != 'doublet')
        if body == 'tunic': skirt(b, 1.02, .66, .165 * g('girth', 1), .235 * g('girth', 1), coat, trim=g('trim'))
        elif body == 'gambeson':
            skirt(b, 1.02, .60, .168, .24, coat, trim=g('trim'))
            with b.bone('spine'): [b.lathe((0, 0, z), [(q, -.017), (q + .008, -.006), (q + .008, .006), (q, .017)], coat, 34, 1, .74) for z, q in ((1.095, .160), (1.13, .170), (1.165, .180), (1.20, .190), (1.235, .196), (1.27, .200), (1.305, .204), (1.34, .205), (1.375, .203), (1.41, .196))]; [b.beam((x, -.150, 1.075), (x * 1.15, -.156, 1.42), .006, 'darkleather') for x in (-.12, -.06, .06, .12)]; [b.ball((0, -.158, 1.10 + i * .055), .009, 'brass', 7, 5) for i in range(7)]
        elif body in ('dress', 'robe'):
            skirt(b, 1.04, .06, .16, .36 if body == 'dress' else .30, coat, .92, trim=g('trim', None))
        elif body == 'doublet':
            skirt(b, 1.02, .86, .17, .215, coat, trim=g('trim'))
            with b.bone('spine'): [b.ball((0, -.137 - .008 * i, 1.09 + i * .042), .0085, 'gold', 8, 5) for i in range(9)]; b.surf(lambda p, v: (lambda a: Vector((math.cos(a) * (.068 + .060 * v), math.sin(a) * (.066 + .056 * v) - .004, 1.515 + .013 * math.sin(a * 20) * v + .010 * v)))(-p * TAU), 160, 3, 'white'); b.surf(lambda p, v: (lambda a: Vector((math.cos(a) * (.068 + .056 * v), math.sin(a) * (.066 + .052 * v) - .004, 1.500 + .013 * math.sin(a * 20 + 2) * v + .006 * v)))(-p * TAU), 160, 3, 'white')
            for S, q in (('L', 1), ('R', -1)):
                with b.bone(f'uarm.{S}'): [b.ball((q * .222, math.sin(t) * .088, SH + .022 + math.cos(t) * .012), (.030, .020, .016), coat, 8, 6) for t in [-1.4 + i * .4 for i in range(8)]]
                bm_ = g('breeches', 'team2')
                with b.bone(f'thigh.{S}'):
                    for i in range(12): a = i * TAU / 12; c, s_ = math.cos(a), math.sin(a); b.surf(lambda p, v: (lambda e, w: Vector((q * .110 + math.cos(e) * w, math.sin(e) * w, HIP + .035 - v * .30)))(a - (p - .5) * TAU / 12 * .97, .070 + .068 * math.sin(math.pi * min(1, .12 + v * .86)) ** .7 + .010 * math.cos((p - .5) * math.pi)), 5, 12, bm_ if i % 2 else 'ochre' if bm_ != 'ochre' else 'red')
                    b.torus((q * .110, 0, HIP - .268), .082, .012, bm_, seg=22, sec=6); b.torus((q * .11, 0, KN + .02), .066, .008, 'red', seg=18, sec=5); b.ball((q * .175, -.01, KN + .02), (.012, .024, .018), 'red', 8, 5)
        if g('apron'): 
            with b.bone('hips'): b.surf(lambda u, v: ((u - .5) * (.27 + .06 * v), -.168 - v * .085 - .012 * math.sin(u * 17 + v * 2) * v, 1.045 - v * .47 + .006 * math.sin(u * 9)), 26, 14, g('apron')); b.lathe((0, 0, 1.03), [(.176, 0), (.178, .016)], g('apron'), 24, 1, .80)
            with b.bone('spine'): b.surf(lambda u, v: ((u - .5) * (.19 + .05 * v), -.166 + .022 * (abs(u - .5) * 2) ** 2 + .004 * math.sin(v * 13 + u * 5), 1.375 - v * .34), 12, 10, g('apron')); [b.tube([(q * .09, -.158, 1.37), (q * .085, -.10, 1.49), (q * .06, .05, 1.51)], .008, 'linen', 5) for q in (-1, 1)]
        if g('vest'):
            with b.bone('spine'): gr = g('girth', 1); b.surf(lambda p, v: (lambda a, z: Vector((math.cos(a) * r_(z) * gr, math.sin(a) * r_(z) * .76 * gr, z)))(-math.pi / 2 + .20 + p * (TAU - .40), lerp(.95, 1.455, v)), 44, 18, g('vest')); [b.tube([(lambda a, z: (math.cos(a) * (r_(z) + .003) * gr, math.sin(a) * (r_(z) + .003) * .76 * gr, z))(-math.pi / 2 + q * .20, lerp(.95, 1.455, k / 10)) for k in range(11)], .006, 'darkleather', 5) for q in (-1, 1)]; [b.beam((-.032, -.150 - .006 * k, 1.10 + k * .055), (.032, -.150 - .006 * k, 1.125 + k * .055), .005, 'linen') for k in range(5)]
        if g('weapon') and not g('armour'):
            with b.bone('spine'): b.tube([(.15, -.04, 1.46), (.05, -.150, 1.32), (-.08, -.142, 1.14), (-.15, -.03, 1.04)], .013, 'leather', 5, sy=1.9); b.tube([(.15, .04, 1.46), (.0, .145, 1.28), (-.15, .03, 1.04)], .013, 'leather', 5, sy=1.9)
        if g('weapon') in ('sword', 'rapier', 'sabre', 'scimitar', 'musket', 'bow', 'longbow', 'crossbow', 'greatsword'):
            with b.bone('hips'): b.tube([(.19, -.06, .98), (.23, .06, .76), (.25, .15, .55)], [.024, .021, .012], 'darkleather', 7); b.torus((.195, -.05, .96), .026, .007, 'brass', (20, 0, 0), 8, 4)
        if g('sash'):
            with b.bone('spine'): b.tube([(.155, -.05, 1.44), (.05, -.165, 1.30), (-.10, -.145, 1.12), (-.155, -.04, 1.03)], .03, g('sash'), 7, sy=1.6); b.tube([(.155, .05, 1.44), (.0, .15, 1.28), (-.155, .04, 1.03)], .03, g('sash'), 7)
        if g('armour'): armour(b, g('armour'), g('atrim', 'brass'), g('tabard'))
        if g('fur'):
            with b.bone('spine'):
                b.ball((0, .012, 1.462), (.232, .175, .066), g('fur'), 20, 9)
                strands(b, g('fur'), 420, lambda: (lambda a, c: [Vector((math.cos(a) * math.cos(c) * .228, .012 + math.sin(a) * math.cos(c) * .172, 1.462 + math.sin(c) * .064)), Vector((math.cos(a) * (math.cos(c) * .228 + .022), .012 + math.sin(a) * (math.cos(c) * .172 + .022), 1.452 + math.sin(c) * .066)), Vector((math.cos(a) * (math.cos(c) * .228 + .036), .012 + math.sin(a) * (math.cos(c) * .172 + .036), 1.425 + math.sin(c) * .06))])(b.r.uniform(0, TAU), b.r.uniform(-1.0, 1.35)), .007)
        with b.at((0, .0, 1.53 * (1 - people.HEAD)), None, people.HEAD):  # about 7 heads tall
            hk = (g('helm') if isinstance(g('helm'), tuple) else (g('helm'),)) if g('helm') else None
            face(b, skin, g('hair', 'hair'), g('beard'), g('style', 'short'), g('female', False), bool(hk) and hk[0] not in ('crown', 'hood'))
            if hk: helm(b, *hk)
        if g('scarf'):
            with b.bone('spine'):
                sm_ = g('scarf'); [b.torus((0, -.006, 1.492 + i * .020), .086 - i * .006, .021, sm_, (b.r.uniform(-7, 7), b.r.uniform(-7, 7), 0), 26, 8) for i in range(2)]; b.ball((.030, -.098, 1.468), (.026, .022, .024), sm_, 9, 7); [b.tube([(.030, -.104, 1.462), (.044 + i * .022, -.150, 1.40), (.040 + i * .034, -.168, 1.31 + i * .03)], [.012, .020, .024], sm_, 7, sy=.45) for i in range(2)]
        if g('mantle'):
            with b.bone('spine'):
                mm = g('mantle'); b.surf(lambda u, v: (lambda a, w: Vector((math.cos(a) * (.085 + .190 * w + .010 * v * math.sin(a * 13)), .004 + math.sin(a) * (.082 + .125 * w + .010 * v * math.sin(a * 13)), 1.512 - .20 * v ** 1.5)))(-u * TAU, math.sin(v * math.pi / 2)), 78, 14, mm); b.torus((0, -.092, 1.488), .016, .006, 'brass', (90, 0, 0), 12, 5)
        if g('cape'): cape(b, g('cape') if isinstance(g('cape'), str) else 'team', g('capelen', 1.0), trim=g('ctrim', 'gold'))
        if g('shield'): shield(b, g('shield'), g('shieldmat', 'team'))
        if g('weapon'): weapon(b, g('weapon'))
        if g('extra'): g('extra')(b)
    return b


# ------------------------------------------------------------------ rigging and animation
def rig(A, bones, weights_from, at=(0, 0, 0), k=1.0):
    ad = bpy.data.armatures.new(A.name + '_rig'); arm = bpy.data.objects.new(A.name + '_rig', ad); A.col.objects.link(arm); bpy.context.scene.collection.children.link(A.col); vl = bpy.context.view_layer; vl.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
    for n, p, c in bones:
        e = ad.edit_bones.new(n); off, kk = (Vector(at), k) if not n.startswith('h') or n in ('hips', 'head', 'hand.L', 'hand.R') else (Vector(), 1); h = Vector(c) * kk + off; e.head = h; e.tail = h + Vector((0, 0, .1)); e.align_roll(Vector((0, -1, 0)))
        if p: e.parent = ad.edit_bones[p]
    if any(n == 'hbody' for n, _, _ in bones) and any(n == 'root' for n, _, _ in bones): ad.edit_bones['root'].parent = ad.edit_bones['hbody']
    bpy.ops.object.mode_set(mode='OBJECT'); bpy.context.scene.collection.children.unlink(A.col); arm.show_in_front = True; ad.display_type = 'STICK'
    for pb in arm.pose.bones: pb.rotation_mode = 'XYZ'
    for ob, b in zip(A.objs, A.parts):
        gs = {}
        for i, w in enumerate(b.w):
            if w is None: w = weights_from
            for n, q in (w.items() if isinstance(w, dict) else ((w, 1.0),)): gs.setdefault(n, {}).setdefault(round(q, 2), []).append(i)
        for n, d in gs.items():
            vg = ob.vertex_groups.new(name=n)
            for q, ix in d.items(): q > 0 and vg.add(ix, q, 'REPLACE')
        m = ob.modifiers.new('Rig', 'ARMATURE'); m.object = arm; ob.parent = arm
    arm.parent = A.root; A.arm = arm; return arm


def act(arm, name, frames, loop=True):
    """frames: list of (frame, {bone: (x, y, z) or ('loc', x, y, z)}). Missing bones hold rest pose."""
    a = bpy.data.actions.get(name); loc = {'@root', '@hips', '@hbody', '@hroot'}
    if arm.animation_data is None: arm.animation_data_create()
    if a is None:
        a = bpy.data.actions.new(name); a.use_fake_user = True; arm.animation_data.action = a; used = {b.name for b in arm.pose.bones} | loc
        for fr, p in frames:
            for bn in used:
                pb = arm.pose.bones.get(bn.replace('@', ''))
                if not pb: continue
                if bn.startswith('@'): pb.location = p.get(bn, (0, 0, 0)); pb.keyframe_insert('location', frame=fr)
                else: pb.rotation_euler = [D(q) for q in p.get(bn, (0, 0, 0))]; pb.keyframe_insert('rotation_euler', frame=fr)
        if loop:
            for fc in fcurves(arm): fc.modifiers.new('CYCLES')
        a.use_frame_range = True; a.frame_start, a.frame_end = frames[0][0], frames[-1][0]
    return a


# Upper body carry poses. X negative swings a limb forward; Z positive lifts it toward +X.
CARRY = {
    'melee': {'uarm.R': (12, 0, -10), 'farm.R': (-72, 0, 4), 'hand.R': (18, 0, 0), 'uarm.L': (-14, 0, 12), 'farm.L': (-62, 0, -20)},
    'polearm': {'uarm.R': (-22, 0, -14), 'farm.R': (-66, 0, 0), 'uarm.L': (4, 0, 8), 'farm.L': (-14, 0, 0)},
    'bow': {'uarm.L': (-22, 0, 14), 'farm.L': (-34, 0, 0), 'uarm.R': (6, 0, -10), 'farm.R': (-22, 0, 0)},
    'gun': {'uarm.R': (18, 0, -14), 'farm.R': (-98, 0, 30), 'hand.R': (-42, 0, 0), 'uarm.L': (-26, 0, 2), 'farm.L': (-76, 0, -38)},
    'tool': {'uarm.R': (4, 0, -8), 'farm.R': (-48, 0, 0), 'hand.R': (-22, 0, 0), 'uarm.L': (2, 0, 8), 'farm.L': (-16, 0, 0)},
    'load': {'uarm.R': (-38, 0, -10), 'farm.R': (-62, 0, 30), 'uarm.L': (-38, 0, 10), 'farm.L': (-62, 0, -30)},
    'none': {'uarm.R': (2, 0, -9), 'farm.R': (-16, 0, 0), 'uarm.L': (2, 0, 9), 'farm.L': (-16, 0, 0)},
}


def mix(a, *more):
    o = dict(a)
    for m in more:
        for k, v in m.items(): o[k] = tuple(p + q for p, q in zip(o.get(k, (0, 0, 0)), v))
    return o


STRIKE = {
    'melee': [(1, {}), (9, {'uarm.R': (-135, 0, -14), 'farm.R': (4, 0, 0), 'hand.R': (-20, 0, 0), 'spine': (-4, -26, 0), 'thigh.L': (-14, 0, 0), 'shin.L': (8, 0, 0), '@root': (0, 0, 0)}), (13, {'uarm.R': (-62, 0, 24), 'farm.R': (58, 0, 0), 'hand.R': (32, 0, 0), 'spine': (14, 30, 0), 'thigh.L': (-34, 0, 0), 'shin.L': (30, 0, 0), 'thigh.R': (18, 0, 0), '@root': (0, -.03, .12)}), (18, {'uarm.R': (-44, 0, 26), 'farm.R': (52, 0, 0), 'hand.R': (30, 0, 0), 'spine': (16, 30, 0), 'thigh.L': (-32, 0, 0), 'shin.L': (28, 0, 0), 'thigh.R': (16, 0, 0), '@root': (0, -.03, .12)}), (30, {})],
    'polearm': [(1, {}), (9, {'uarm.R': (58, 0, -6), 'farm.R': (-28, 0, 0), 'hand.R': (62, 0, 0), 'uarm.L': (-46, 0, -20), 'farm.L': (-34, 0, -22), 'spine': (0, -24, 0)}), (13, {'uarm.R': (-30, 0, 2), 'farm.R': (40, 0, 0), 'hand.R': (74, 0, 0), 'uarm.L': (-74, 0, -14), 'farm.L': (0, 0, -8), 'spine': (12, 18, 0), 'thigh.L': (-36, 0, 0), 'shin.L': (30, 0, 0), 'thigh.R': (20, 0, 0), '@root': (0, -.03, .16)}), (17, {'uarm.R': (-30, 0, 2), 'farm.R': (40, 0, 0), 'hand.R': (74, 0, 0), 'uarm.L': (-74, 0, -14), 'farm.L': (0, 0, -8), 'spine': (12, 18, 0), 'thigh.L': (-36, 0, 0), 'shin.L': (30, 0, 0), 'thigh.R': (20, 0, 0), '@root': (0, -.03, .16)}), (30, {})],
    'bow': [(1, {}), (8, {'uarm.L': (-64, 0, -8), 'farm.L': (30, 0, 0), 'uarm.R': (-76, 0, 24), 'farm.R': (-10, 0, 26), 'spine': (0, -12, 0)}), (17, {'uarm.L': (-66, 0, 2), 'farm.L': (32, 0, 0), 'uarm.R': (-58, 0, -46), 'farm.R': (-98, 0, 40), 'spine': (-3, -26, 0), 'thigh.L': (-10, 0, 0), 'thigh.R': (12, 0, 0)}), (21, {'uarm.L': (-66, 0, 2), 'farm.L': (32, 0, 0), 'uarm.R': (-58, 0, -46), 'farm.R': (-98, 0, 40), 'spine': (-3, -26, 0), 'thigh.L': (-10, 0, 0), 'thigh.R': (12, 0, 0)}), (23, {'uarm.L': (-62, 0, 4), 'farm.L': (30, 0, 0), 'uarm.R': (-50, 0, -66), 'farm.R': (-84, 0, 20), 'spine': (-5, -28, 0), 'thigh.L': (-10, 0, 0), 'thigh.R': (12, 0, 0)}), (36, {})],
    'gun': [(1, {}), (10, {'uarm.R': (-52, 0, -14), 'farm.R': (-4, 0, -14), 'hand.R': (90, 0, 0), 'uarm.L': (-46, 0, -20), 'farm.L': (46, 0, 14), 'spine': (4, -8, 0), 'head': (6, 6, 0), 'thigh.L': (-14, 0, 0), 'thigh.R': (12, 0, 0)}), (16, {'uarm.R': (-52, 0, -14), 'farm.R': (-4, 0, -14), 'hand.R': (90, 0, 0), 'uarm.L': (-46, 0, -20), 'farm.L': (46, 0, 14), 'spine': (4, -8, 0), 'head': (6, 6, 0), 'thigh.L': (-14, 0, 0), 'thigh.R': (12, 0, 0)}), (18, {'uarm.R': (-46, 0, -14), 'farm.R': (-14, 0, -14), 'hand.R': (82, 0, 0), 'uarm.L': (-46, 0, -20), 'farm.L': (38, 0, 14), 'spine': (-8, -8, 0), 'head': (6, 6, 0), 'thigh.L': (-14, 0, 0), 'thigh.R': (12, 0, 0), '@root': (0, 0, -.04)}), (24, {'uarm.R': (-52, 0, -14), 'farm.R': (-4, 0, -14), 'hand.R': (90, 0, 0), 'uarm.L': (-46, 0, -20), 'farm.L': (46, 0, 14), 'spine': (4, -8, 0), 'thigh.L': (-14, 0, 0), 'thigh.R': (12, 0, 0)}), (40, {})],
    'tool': [(1, {}), (11, {'uarm.R': (-138, 0, 6), 'farm.R': (6, 0, 0), 'hand.R': (-10, 0, 0), 'uarm.L': (-128, 0, -22), 'farm.L': (-22, 0, -10), 'spine': (-12, 0, 0)}), (17, {'uarm.R': (-50, 0, 14), 'farm.R': (22, 0, 0), 'hand.R': (52, 0, 0), 'uarm.L': (-52, 0, -26), 'farm.L': (-14, 0, -20), 'spine': (32, 0, 0), 'thigh.L': (-26, 0, 0), 'shin.L': (30, 0, 0), 'thigh.R': (-6, 0, 0), 'shin.R': (24, 0, 0), '@root': (0, -.05, 0)}), (21, {'uarm.R': (-54, 0, 14), 'farm.R': (22, 0, 0), 'hand.R': (46, 0, 0), 'uarm.L': (-56, 0, -26), 'farm.L': (-14, 0, -20), 'spine': (28, 0, 0), 'thigh.L': (-26, 0, 0), 'shin.L': (30, 0, 0), 'thigh.R': (-6, 0, 0), 'shin.R': (24, 0, 0), '@root': (0, -.05, 0)}), (32, {})],
}
STRIKE['load'] = STRIKE['none'] = [(1, {}), (12, {'uarm.R': (-118, 0, -12), 'farm.R': (-14, 0, 0), 'head': (-8, 0, 0)}), (20, {'uarm.R': (-88, 0, 6), 'farm.R': (10, 0, 0), 'head': (4, 0, 0)}), (34, {})]
FACT = dict(melee='attack', polearm='attack', bow='attack', gun='attack', tool='work', load='gesture', none='gesture')


# Standing still nobody is a doll: weight on one leg, hips and shoulders turned against each other, weapon at the ready.
STAND = {
    'melee': {'thigh.L': (-17, 0, 7), 'shin.L': (15, 0, 0), 'thigh.R': (9, 0, -9), 'shin.R': (7, 0, 0), 'spine': (4, -13, 0), 'head': (-2, 15, 0), 'uarm.R': (-12, 0, -9), 'farm.R': (-16, 0, 0), 'uarm.L': (-10, 0, 2)},
    'polearm': {'thigh.L': (-10, 0, 8), 'shin.L': (12, 0, 0), 'thigh.R': (5, 0, -7), 'shin.R': (4, 0, 0), 'spine': (2, 10, 0), 'head': (-2, -14, 0), 'uarm.L': (6, 0, 10), 'farm.L': (-34, 0, -22)},
    'bow': {'thigh.L': (-13, 0, 7), 'shin.L': (12, 0, 0), 'thigh.R': (7, 0, -8), 'shin.R': (6, 0, 0), 'spine': (3, -12, 0), 'head': (-2, 18, 0), 'uarm.R': (-4, 0, -8), 'farm.R': (-24, 0, 14)},
    'gun': {'thigh.L': (-12, 0, 7), 'shin.L': (12, 0, 0), 'thigh.R': (6, 0, -8), 'shin.R': (5, 0, 0), 'spine': (1, 10, 0), 'head': (-2, -12, 0)},
    'tool': {'thigh.L': (-12, 0, 8), 'shin.L': (14, 0, 0), 'thigh.R': (4, 0, -6), 'shin.R': (3, 0, 0), 'spine': (4, 12, 0), 'head': (2, -16, 0), 'uarm.L': (5, 0, 3), 'farm.L': (-22, 0, -12)},
    'load': {'thigh.L': (-9, 0, 6), 'shin.L': (10, 0, 0), 'thigh.R': (3, 0, -6), 'spine': (-5, 6, 0), 'head': (4, -8, 0)},
    'none': {'thigh.L': (-12, 0, 8), 'shin.L': (14, 0, 0), 'thigh.R': (4, 0, -6), 'shin.R': (3, 0, 0), 'spine': (2, 11, 0), 'head': (0, -16, 0), 'uarm.L': (6, 0, 2), 'farm.L': (-24, 0, -14), 'uarm.R': (-6, 0, -2), 'farm.R': (-20, 0, 6)},
}


def human_actions(arm, cls):
    C = CARRY[cls]; I = mix(C, STAND[cls]); G = mix(C, {k: tuple(q * .45 for q in v) for k, v in STAND[cls].items() if k in ('uarm.R', 'farm.R', 'uarm.L', 'spine')}) if cls in ('melee', 'bow') else C; armed = .28 if cls in ('polearm', 'gun', 'load') else .5
    breath = {'spine': (2.5, 3, 0), 'uarm.R': (3, 0, -2), 'uarm.L': (3, 0, 2), 'cape': (5, 0, 2), '@hips': (0, -.010, 0)}
    idle = act(arm, f'human_{cls}_idle', [(1, I), (15, mix(I, breath)), (30, mix(I, {'spine': (0, 5, 0), 'head': (-2, 16, 0), 'cape': (2, 0, -3), '@hips': (.012, 0, 0)})), (45, mix(I, breath, {'head': (0, 8, 0)})), (60, I)])
    for pb in arm.pose.bones: pb.rotation_euler = (0, 0, 0); pb.location = (0, 0, 0)
    fr = []
    for i in range(9):
        t = TAU * i / 8; s, c = math.sin(t), math.cos(t)
        def leg(p): return (-27 * math.sin(p), 0, 0), (max(4, 46 * max(0, math.cos(p)) ** 1.3 + 6), 0, 0), (-8 * math.sin(p), 0, 0)
        L, R = leg(t), leg(t + math.pi)
        fr.append((1 + i * 3, mix(G, {'thigh.L': L[0], 'shin.L': L[1], 'foot.L': L[2], 'thigh.R': R[0], 'shin.R': R[1], 'foot.R': R[2], 'uarm.L': (24 * s * armed, 0, 0), 'uarm.R': (-24 * s * armed * (0.4 if cls != 'none' else 1), 0, 0), 'spine': (7, -8 * s, 0), 'head': (-4, 5 * s, 0), 'cape': (17 + 7 * math.sin(2 * t), 0, 4 * s), '@hips': (0, .022 * math.cos(2 * t) - .014, 0)})))
    act(arm, f'human_{cls}_walk', fr)
    act(arm, f'human_{cls}_{FACT[cls]}', [(f, mix(C, p)) for f, p in STRIKE[cls]])
    fall = {'root': (84, 0, 0), '@root': (0, .08, .1), 'uarm.R': (-40, 0, -50), 'uarm.L': (-20, 0, 55), 'thigh.L': (-22, 0, 8), 'shin.L': (34, 0, 0), 'head': (-14, 24, 0)}
    act(arm, f'human_{cls}_death', [(1, C), (7, mix(C, {'spine': (-14, 10, 0), 'head': (-18, 0, 0), 'shin.L': (24, 0, 0), 'thigh.L': (-18, 0, 0)})), (18, mix(C, {k: tuple(q * .72 for q in v) for k, v in fall.items()})), (24, mix(C, fall)), (40, mix(C, fall))], loop=False)
    use(arm, idle)


def use(arm, a):
    arm.animation_data.action = a
    if hasattr(arm.animation_data, 'action_slot') and arm.animation_data.action_slot is None and len(a.slots): arm.animation_data.action_slot = a.slots[0]


SOLDIER = 1.14  # slight emphasis over buildings, as in the sampled games
def unit(name, label, cls, cat='units', fac=None, **spec):
    spec['scale'] = spec.get('scale', 1.0) * SOLDIER
    @asset(name, cat, label, faction=fac, cls=cls)
    def _(A): human(A, spec); A.after = lambda: (rig(A, BONES, 'hips', k=1.0 if not spec.get('scale') else spec['scale']), human_actions(A.arm, cls))
    REG[name]['spec'] = spec


STEP = [None]  # phase 0-1 makes ground crews walk while a sheet of a moving engine is rendered
def crew(b, name, at, rot=0, pose=None, cls=None, lod=.42):
    """Stand a registered person on a ship or beside an engine in a baked pose."""
    if STEP[0] is not None and at[2] < .12: t = math.sin(STEP[0] * TAU + at[0]); k = math.cos(STEP[0] * TAU + at[0]); pose = {**(pose or {}), 'thigh.L': (-30 * t, 0, 0), 'thigh.R': (30 * t, 0, 0), 'shin.L': (8 + 26 * max(0, k), 0, 0), 'shin.R': (8 + 26 * max(0, -k), 0, 0)}; rot = 0
    s = REG[name]['spec']; c = cls or REG[name]['kw']['cls']; figure(b, BONES, lambda t: human(None, s, t), mix(CARRY[c], pose or {}), at, rot, lod, s['scale'])
HAUL = {'uarm.R': (-50, 0, 6), 'uarm.L': (-58, 0, -6), 'farm.R': (-30, 0, 0), 'farm.L': (-26, 0, 0), 'spine': (16, 0, 0), 'thigh.L': (-26, 0, 0), 'shin.L': (26, 0, 0), 'thigh.R': (14, 0, 0), 'shin.R': (10, 0, 0)}
POINT = {'uarm.R': (-88, 0, -8), 'farm.R': (4, 0, 0), 'spine': (0, 8, 0)}
SIT = {'thigh.L': (-84, 0, 4), 'thigh.R': (-84, 0, -4), 'shin.L': (78, 0, 0), 'shin.R': (78, 0, 0), 'uarm.R': (-46, 0, 0), 'uarm.L': (-46, 0, 0), 'farm.R': (-34, 0, 0), 'farm.L': (-34, 0, 0), '@root': (0, -.42, 0)}


# ---- extras
def quiver_furs(b):
    with b.bone('spine'): b.lathe((-.10, .19, 1.02), [(.05, 0), (.065, .42), (.07, .46)], 'leather', 10); [b.rod((-.10 + math.cos(i * 2.4) * .035, .19 + math.sin(i * 2.4) * .035, 1.3), (-.10 + math.cos(i * 2.4) * .045, .19 + math.sin(i * 2.4) * .045, 1.62), .010, 'white', seg=5) for i in range(7)]
    with b.bone('hips'): [b.tube([(.18, -.08 + i * .06, .98), (.21, -.08 + i * .06, .86), (.20, -.08 + i * .06, .70)], [.02, .045, .015], 'fur', 7) for i in range(3)]
def net(b):
    with b.bone('spine'): [b.tube([(-.16 + i * .03, -.16 - .02 * math.sin(i), 1.38 - i * .01), (-.02 + i * .02, .21, 1.36 - i * .03), (.18, .10 - i * .02, 1.10 - i * .02)], .006, 'rope', 4) for i in range(10)]; [b.tube([(-.16 + j * .035, .17 + .02 * math.sin(j * 2), 1.42), (-.14 + j * .035, .22, 1.2), (-.12 + j * .035, .20, 1.0)], .005, 'rope', 4) for j in range(9)]
    with b.bone('hand.L'): [b.tube([(HL[0] + i * .03, -.02 * i, HL[2] - .02), (HL[0] + i * .035, -.03 * i, HL[2] - .15), (HL[0] + i * .04, -.03 * i, HL[2] - .30)], [.006, .032, .008], 'steel', 7, sx=.5) for i in (-1, 0, 1)]
def horn(b):
    with b.bone('hips'): b.tube([(.18, -.12, .98), (.23, -.10, .86), (.22, .0, .78), (.18, .08, .82)], [.034, .028, .018, .010], 'horn', 9)
    with b.bone('spine'): b.box((-.13, .15, 1.05), (.24, .10, .18), 'leather'); b.box((-.13, .205, 1.12), (.22, .012, .09), 'team')
def coilrope(b):
    with b.bone('spine'): [b.torus((0, .02, 1.24 + i * .008), .235 + i * .006, .012, 'rope', (0, 52, i * 4), 26, 5) for i in range(4)]
def powderkit(b):
    pouch(b)
    with b.bone('spine'): b.lathe((-.02, .17, 1.08), [(.09, 0), (.10, .12), (.09, .26)], 'plank', 12); [b.torus((-.02, .17, 1.08 + z), .097, .006, 'iron', seg=12, sec=4) for z in (.05, .2)]


def pouch(b):
    with b.bone('hips'): b.box((.15, -.06, .90), (.08, .06, .10), 'leather'); b.box((-.14, .06, .90), (.07, .06, .09), 'leather')
def bandolier(b):
    with b.bone('spine'): b.tube([(-.16, -.05, 1.44), (-.04, -.165, 1.28), (.12, -.13, 1.08)], .02, 'leather', 6); [b.lathe((lerp(-.14, .10, i / 5), -.17 + abs(i - 2.5) * .008, lerp(1.38, 1.07, i / 5)), [(.013, 0), (.015, .05), (.006, .065)], 'plank', 6) for i in range(6)]
    pouch(b)
def backpack(b):
    with b.bone('spine'): b.box((0, .20, 1.08), (.28, .16, .32), 'leather'); b.rod((-.18, .20, 1.44), (.18, .20, 1.44), .06, 'canvas'); b.box((.10, .29, 1.12), (.03, .03, .30), 'iron')
def satchel(b):
    with b.bone('hips'): b.box((.20, 0, .82), (.09, .22, .18), 'white'); b.box((.25, 0, .87), (.012, .10, .03), 'red', ch=0); b.box((.25, 0, .84), (.012, .03, .10), 'red', ch=0)
def carry(kind):
    def f(b):
        with b.bone('spine'):
            if kind == 'wood': [b.rod((-.42, -.30 + j * .10, 1.18 + i * .09), (.42, -.30 + j * .10, 1.18 + i * .09), .05, 'bark', seg=7) for i in range(2) for j in range(2)]
            elif kind == 'sack': b.ball((0, -.32, 1.24), (.22, .17, .17), 'linen', 12, 8); b.ball((.2, -.32, 1.30), (.07, .06, .05), 'linen', 7, 5)
            elif kind == 'stone': b.box((0, -.34, 1.12), (.34, .26, .22), 'cut', ch=.03)
            elif kind == 'gold': b.box((0, -.33, 1.10), (.36, .24, .18), 'plank'); [b.blob((x, y, 1.30), .06, 'gold') for x in (-.1, 0, .1) for y in (-.38, -.28)]
            elif kind == 'wheat': [b.tube([(x * .4, -.30 + y * .3, .92), (x * .25, -.30 + y * .2, 1.2), (x, -.30 + y, 1.62)], [.03, .03, .05], 'straw', 5) for x, y in [(math.cos(i * 2.4) * .032 * i ** .7, math.sin(i * 2.4) * .032 * i ** .7) for i in range(16)]]; b.torus((0, -.30, 1.2), .12, .02, 'rope', seg=12)
    return f
def scroll(b):
    with b.bone('hand.L'): b.rod((HL[0] - .14, -.03, HL[2]), (HL[0] + .14, -.03, HL[2]), .04, 'parchment'); [b.ball((HL[0] + q * .15, -.03, HL[2]), .028, 'wood', 6, 4) for q in (-1, 1)]
def orb(b):
    with b.bone('hand.L'): b.ball((HL[0], -.03, HL[2] - .05), .065, 'gold', 10, 7)
def book(b):
    with b.bone('hand.L'): b.box((HL[0], -.05, HL[2] - .08), (.05, .17, .22), 'team'); b.box((HL[0], -.055, HL[2] - .07), (.04, .165, .20), 'parchment')
def spyglass(b):
    with b.bone('hand.L'): b.rod((HL[0], .02, HL[2] + .06), (HL[0], -.02, HL[2] - .34), .022, 'brass', .036)
def quarrels(b):
    with b.bone('hips'): b.box((-.18, 0, .82), (.08, .12, .22), 'leather'); [b.rod((-.18, -.04 + i * .03, 1.0), (-.18, -.04 + i * .03, 1.10), .008, 'white', seg=4) for i in range(4)]
def drum(b):
    with b.bone('hips'): b.lathe((0, -.33, .80), [(.19, 0), (.19, .26)], 'team', 16); [b.torus((0, -.33, z), .19, .016, 'gold', seg=16, sec=4) for z in (.80, 1.06)]; b.lathe((0, -.33, 1.06), [(.18, 0), (.01, .005)], 'white', 16)
def twoshot(b): pouch(b)

U = unit
# --- workers and civilians
U('villager_m', 'Villager', 'none', coat='linen', vest='brown', leg='brown', boot='leather', helm=('straw', 'steel', 'team'), extra=pouch, scarf='team', fore='skin')
U('villager_f', 'Villager woman', 'none', body='dress', coat='team', sleeve='white', fore='skin', apron='white', female=True, hair='hair2', style='bun', scale=.95, vest='brown', mantle='linen')
U('farmer', 'Farmer', 'tool', coat='ochre', sleeve='linen', fore='skin', vest='brown', leg='brown', helm='straw', weapon='scythe', scarf='red')
U('woodcutter', 'Woodcutter', 'tool', coat='green', fore='skin', leg='brown', beard='hair2', hair='hair2', helm=('cap', 'brown', 'brown'), weapon='axe', bulk=1.1, vest='leather', scarf='ochre')
U('miner', 'Miner', 'tool', coat='grey', fore='skin2', skin='skin2', leg='brown', vest='leather', helm=('kettle', 'iron', 'leather'), weapon='pick', bulk=1.08, scarf='team')
U('builder', 'Builder', 'tool', coat='linen', fore='skin', vest='team', apron='leather', leg='brown', helm=('cap', 'team', 'team2'), weapon='hammer', extra=pouch, scarf='ochre')
U('smith', 'Blacksmith', 'tool', coat='linen', fore='skin', apron='leather', leg='grey', beard='hair', style='none', weapon='hammer', bulk=1.15, girth=1.12)
U('carrier_wood', 'Villager carrying wood', 'load', helm=('straw', 'steel', 'team'), coat='linen', vest='team', leg='brown', extra=carry('wood'), scarf='team', fore='skin')
U('carrier_food', 'Villager carrying wheat', 'load', coat='ochre', vest='brown', leg='brown', helm='straw', extra=carry('wheat'), scarf='team', fore='skin')
U('carrier_stone', 'Villager carrying stone', 'load', coat='grey', vest='leather', leg='brown', skin='skin2', extra=carry('stone'), scarf='team', fore='skin')
U('carrier_gold', 'Villager carrying gold', 'load', helm=('straw', 'steel', 'team'), coat='linen', vest='brown', leg='grey', extra=carry('gold'), scarf='team', fore='skin')
U('carrier_sack', 'Villager carrying sack', 'load', coat='green', vest='brown', leg='brown', beard='hair', extra=carry('sack'))
U('merchant', 'Merchant', 'none', body='robe', coat='purple', trim='gold', vest='ochre', girth=1.2, beard='greyhair', hair='greyhair', helm=('beret', 'purple', 'gold', 'white'), extra=pouch)
# --- royal court (chess roles)
U('king', 'King (loss condition)', 'melee', body='robe', coat='team', trim='gold', armour='steel', atrim='gold', tabard=None, fur='fur', cape='red', ctrim='fur', helm='crown', beard='greyhair', hair='greyhair', style='long', weapon='sword', glove='leather', boot='darkleather', scale=1.08, extra=orb)
U('queen', 'Queen', 'melee', body='dress', coat='team', trim='gold', sleeve='white', fur='fur', cape='purple', helm='crown', hair='hair2', style='long', female=True, weapon='sceptre', scale=1.02)
U('rook_commander', 'Rook (fortification commander)', 'melee', coat='team', plate='steel', armour='steel', tabard='team', helm=('great', 'steel', 'brass'), shield='tower', weapon='mace', cape='team2', bulk=1.15, scale=1.06, glove='iron')
U('bishop', 'Bishop (recovery support)', 'polearm', body='robe', coat='white', trim='gold', vest='team', sash='gold', cape='team', helm=('mitre', 'white', 'gold'), weapon='staff', beard='greyhair', hair='greyhair', extra=book)
# --- infantry
U('militia', 'Militia', 'polearm', coat='brown', sleeve='linen', leg='grey', helm=('cap', 'leather', 'leather'), weapon='spear', vest='leather', scarf='team', shield='round')
U('swordsman', 'Swordsman', 'melee', body='gambeson', coat='team', sleeve='mail', fore='mail', leg='grey', helm=('nasal', 'steel', 'brass'), weapon='sword', shield='heater', glove='leather', sash='white', cape='team2', capelen=0.62, ctrim='steel')
U('spearman', 'Spearman', 'polearm', body='gambeson', coat='team', sleeve='mail', fore='leather', leg='brown', helm=('kettle', 'steel', 'leather'), weapon='spear', shield='round', glove='leather', mantle='team2', tabard='team')
U('pikeman', 'Pikeman (anti-cavalry)', 'polearm', body='doublet', coat='team', breeches='team2', leg='white', armour='steel', helm=('morion', 'steel', 'brass', 'red'), weapon='pike', sash='white', glove='leather')
U('shield_bearer', 'Shield bearer', 'melee', coat='team', sleeve='mail', fore='mail', leg='grey', armour='iron', helm=('sallet', 'iron', 'brass'), shield='tower', weapon='mace', plate='iron', bulk=1.08, glove='leather', cape='team2', capelen=0.6, ctrim='brass')
U('heavy_infantry', 'Heavy infantry', 'melee', coat='mail', armour='steel', plate='steel', tabard='team', helm=('sallet', 'steel', 'brass'), weapon='greatsword', glove='iron', bulk=1.1, cape='team', capelen=0.85)
U('royal_guard', 'Royal guard', 'polearm', body='doublet', coat='team', breeches='red', leg='white', armour='steel', atrim='gold', plate='steel', helm=('morion', 'steel', 'gold', 'white'), weapon='halberd', cape='team', capelen=.75, scale=1.04)
U('grenadier', 'Grenadier (siege specialist)', 'gun', body='doublet', coat='red', breeches='grey', leg='brown', helm=('widebrim', 'darkleather', 'team', 'team'), weapon='blunderbuss', extra=lambda b: (bandolier(b), b.ball((.17, .10, .93), .06, 'black', 8, 6)), sash='white', scarf='team', glove='leather')
# --- ranged
U('archer', 'Archer', 'bow', coat='team', sleeve='linen', fore='leather', leg='brown', helm=('hood', 'team2'), weapon='bow', mantle='team2', vest='leather')
U('longbowman', 'Longbowman', 'bow', body='gambeson', coat='green', fore='leather', leg='brown', helm=('hood', 'green'), weapon='longbow', cape='brown', capelen=.7, ctrim=None, vest='leather', sash='team')
U('crossbowman', 'Crossbowman', 'gun', body='gambeson', coat='team', leg='grey', helm=('kettle', 'steel', 'brass'), weapon='crossbow', extra=quarrels, mantle='team2', sash='white', glove='leather')
U('hand_cannoneer', 'Hand cannoneer', 'gun', body='gambeson', coat='ochre', leg='brown', helm=('sallet', 'iron', 'brass'), weapon='handcannon', extra=pouch, scarf='team', vest='leather', sash='team')
U('musketeer', 'Musketeer', 'gun', body='doublet', coat='team', breeches='red', leg='white', helm=('widebrim', 'darkleather', 'team', 'white'), weapon='musket', beard='hair', style='long', extra=bandolier, cape='team2', capelen=0.55, sash='white')
# --- support
U('engineer', 'Military engineer', 'tool', coat='linen', vest='leather', leg='grey', helm=('beret', 'brown', 'leather', None), weapon='spanner', extra=lambda b: (backpack(b), scroll(b)))
U('medic', 'Field medic', 'none', body='robe', coat='white', vest='team', female=True, hair='hair', style='bun', extra=satchel, mantle='team', sash='red')
U('scout_foot', 'Scout', 'melee', coat='green', leg='brown', helm=('hood', 'brown'), weapon='dagger', cape='green', capelen=.7, ctrim=None, extra=spyglass, vest='leather', scarf='team')
U('spy', 'Spy', 'melee', body='doublet', coat='darkcloth', breeches='grey', leg='darkcloth', helm=('widebrim', 'darkcloth', 'grey', None), cape='darkcloth', ctrim=None, weapon='dagger')
U('officer', 'Officer', 'melee', body='doublet', coat='team', breeches='team2', leg='white', armour='steel', atrim='gold', sash='red', helm=('widebrim', 'team2', 'gold', 'red'), weapon='rapier', cape='red', beard='hair', style='long', scale=1.03)
U('standard_bearer', 'Standard bearer', 'polearm', body='gambeson', coat='team', leg='grey', armour='steel', helm=('kettle', 'steel', 'gold'), weapon='banner', cape='team', capelen=0.8, sash='gold')
U('drummer', 'Field drummer', 'none', body='doublet', coat='red', breeches='team', leg='white', helm=('beret', 'team', 'gold', 'white'), extra=drum, scale=.96)
# --- professions and specialists from the design's character tables
U('hunter', 'Hunter', 'bow', coat='green', vest='fur', fore='leather', leg='brown', helm=('hood', 'brown'), weapon='bow', beard='hair', extra=quiver_furs)
U('fisherman', 'Fisher', 'none', coat='grey', vest='leather', fore='skin2', skin='skin2', leg='linen', helm=('cap', 'red', 'red'), beard='greyhair', hair='greyhair', extra=net)
U('scholar', 'Scholar', 'none', body='robe', coat='darkcloth', trim='ochre', vest='purple', beard='greyhair', hair='greyhair', style='long', helm=('beret', 'darkcloth', 'gold', None), extra=lambda b: (book(b), pouch(b)))
U('messenger', 'Messenger', 'none', coat='team', leg='grey', helm=('beret', 'team', 'white', 'white'), cape='team2', capelen=.6, ctrim=None, extra=horn)
U('caravan_driver', 'Caravan driver', 'tool', coat='ochre', vest='brown', leg='brown', fore='leather', helm=('widebrim', 'brown', 'leather', None), weapon='hoe', beard='hair2', hair='hair2', cape='brown', capelen=.6, ctrim=None, extra=pouch)
U('sailor', 'Sailor', 'none', coat='white', vest='team', fore='skin2', skin='skin2', leg='linen', helm=('cap', 'red', 'red'), sash='red', extra=coilrope)
U('marine', 'Marine', 'gun', body='gambeson', coat='team', sleeve='white', fore='leather', leg='linen', helm=('kettle', 'iron', 'brass'), weapon='arquebus', sash='white', extra=bandolier)
U('siege_crew', 'Siege crew', 'tool', coat='linen', vest='leather', fore='skin', leg='brown', helm=('kettle', 'iron', 'leather'), weapon='hammer', bulk=1.08, extra=coilrope)
U('gunner', 'Cannon crew', 'polearm', coat='brown', vest='team', fore='skin', leg='grey', helm=('morion', 'iron', 'brass', None), weapon='rammer', beard='hair', extra=powderkit)
U('champion', 'Champion (elite)', 'melee', coat='mail', armour='steel', atrim='gold', plate='steel', tabard='team', helm=('horned', 'steel'), weapon='greatsword', cape='fur', capelen=.8, ctrim=None, fur='fur', beard='hair2', hair='hair2', glove='iron', bulk=1.15, scale=1.06)
U('assassin', 'Assassin (elite)', 'melee', body='gambeson', coat='darkcloth', fore='darkleather', glove='darkleather', leg='darkcloth', boot='darkleather', helm=('hood', 'darkcloth'), weapon='dagger', cape='darkcloth', capelen=.7, ctrim=None, sash='red', scarf='red')
U('berserker', 'Berserker (elite)', 'melee', coat='brown', sleeve='skin', fore='skin', vest='fur', fur='fur', leg='grey', weapon='waraxe', beard='hair2', hair='hair2', style='long', bulk=1.22, chest=1.08, scale=1.05, scarf='team')
U('captain', 'Captain', 'melee', body='doublet', coat='team', breeches='red', leg='white', armour='steel', atrim='brass', helm=('morion', 'steel', 'gold', 'red'), weapon='sword', sash='white', beard='hair', scale=1.02)
U('general', 'General', 'melee', body='doublet', coat='team2', breeches='team', leg='white', armour='black', atrim='gold', plate='black', helm=('widebrim', 'black', 'gold', 'white'), weapon='sabre', cape='team', sash='gold', beard='greyhair', hair='greyhair', style='long', scale=1.05, extra=scroll)
# --- faction specialists
U('azure_bastion', 'Azure unique: Bastion guard', 'melee', fac='azure', coat='team', armour='steel', atrim='gold', plate='steel', helm=('visor', 'steel', 'gold', 'team'), shield='tower', weapon='waraxe', bulk=1.12, scale=1.05, glove='iron')
U('crimson_doppel', 'Crimson unique: Doppelsoldner', 'melee', fac='crimson', body='doublet', coat='ochre', breeches='red', leg='white', armour='black', atrim='gold', helm=('beret', 'red', 'gold', 'white'), weapon='greatsword', beard='hair2', hair='hair2', scale=1.05)
U('lagoon_marine', 'Lagoon unique: Harpoon marine', 'polearm', fac='lagoon', coat='team', sleeve='white', fore='skin2', skin='skin2', leg='linen', sash='ochre', helm=('turban', 'white', 'gold'), weapon='harpoon', shield='round')
# --- commanders
B_ = dict(cat='bosses')
U('boss_siege_lord', 'Siege Lord', 'melee', **B_, coat='brown', armour='bronze', atrim='gold', plate='bronze', beard='hair2', hair='hair2', helm=('horned', 'bronze'), weapon='mace', cape='brown', bulk=1.3, girth=1.2, chest=1.15, scale=1.25, extra=lambda b: [b.ball((q * .17, .06, .93), .07, 'black', 8, 6) for q in (-1, 1)])
U('boss_iron_emperor', 'Iron Emperor', 'melee', **B_, coat='darkcloth', armour='black', atrim='gold', plate='black', helm=('great', 'black', 'gold'), weapon='greatsword', cape='red', fur='fur', bulk=1.3, chest=1.12, scale=1.28, glove='black', extra=lambda b: helm_spikes(b))
U('boss_architect', 'The Architect', 'polearm', **B_, body='robe', coat='ochre', trim='brown', vest='brown', sash='linen', beard='greyhair', hair='greyhair', style='long', helm=('beret', 'brown', 'gold', None), weapon='staff', scale=1.15, extra=lambda b: (scroll(b), backpack(b)))
U('boss_black_general', 'Black General', 'melee', **B_, coat='darkcloth', leg='darkcloth', armour='black', atrim='iron', plate='black', helm=('visor', 'black', 'iron', 'darkcloth'), weapon='rapier', cape='darkcloth', ctrim='grey', scale=1.2, glove='black')
U('boss_conqueror', 'The Conqueror', 'melee', **B_, coat='red', armour='brass', atrim='gold', plate='brass', helm=('visor', 'brass', 'gold', 'red'), weapon='sword', shield='heater', shieldmat='red', cape='red', scale=1.22, bulk=1.1)
U('boss_twin_sun', 'Twin King of Day', 'melee', **B_, coat='white', armour='gold', plate='gold', helm='crown', weapon='sabre', cape='ochre', beard='hair2', hair='hair2', scale=1.18)
U('boss_twin_moon', 'Twin King of Night', 'melee', **B_, coat='purple', armour='steel', plate='steel', helm='crown', weapon='sabre', cape='purple', ctrim='steel', beard='hair', scale=1.18)
U('boss_admiral', 'The Admiral', 'melee', **B_, body='doublet', coat='team2', trim='gold', breeches='white', leg='white', sash='red', helm=('widebrim', 'team2', 'gold', 'white'), weapon='sabre', cape='team2', beard='greyhair', hair='greyhair', style='long', scale=1.18, extra=spyglass)


def helm_spikes(b):
    with b.bone('head'): [b.lathe((math.sin(a) * .10, -math.cos(a) * .11, 1.80), [(.022, 0), (.002, .14)], 'gold', 6) for a in [i * TAU / 7 for i in range(7)]]


# ------------------------------------------------------------------ mounts
def horse(b, mat='horse', cloth=None, barding=None, k=1.0):
    b.ao = False; mane = 'hair' if mat != 'horse3' else 'eye'; dark = 'hoof'
    st = len(b.f)
    def nw(p): t = max(0, min(1, (-p.y - .52) / .25)); return {'hbody': 1 - t, 'hneck': t}
    with b.bone('hbody'):
        b.tube([(0, .88, 1.24), (0, .78, 1.27), (0, .52, 1.25), (0, .1, 1.17), (0, -.32, 1.18), (0, -.62, 1.21), (0, -.80, 1.20)], [.05, .19, .27, .268, .272, .235, .09], mat, 18, sx=.84, sy=1.06)
        for q in (-1, 1): b.ball((q * .125, .60, 1.13), (.135, .22, .24), mat, 12, 9); b.ball((q * .13, -.50, 1.10), (.105, .17, .24), mat, 12, 9); b.ball((q * .075, -.76, 1.10), (.085, .085, .12), mat, 10, 8); b.ball((q * .15, .46, .98), (.085, .13, .14), mat, 10, 8)
        b.tube([(0, .60, 1.50), (0, .20, 1.42), (0, -.30, 1.46), (0, -.55, 1.52)], [.07, .07, .075, .07], mat, 8)
    b.tube([(0, -.48, 1.26), (0, -.70, 1.42), (0, -.88, 1.64), (0, -1.02, 1.85)], [.24, .175, .128, .10], mat, 16, sx=.60, sy=1.14, wf=nw)
    with b.bone('hhead'):
        b.tube([(0, -.99, 1.93), (0, -1.08, 1.90), (0, -1.22, 1.77), (0, -1.36, 1.62), (0, -1.44, 1.55)], [.075, .112, .088, .060, .045], mat, 14, sx=.74)
        for q in (-1, 1): b.ball((q * .048, -1.10, 1.82), (.036, .085, .085), mat, 10, 8, rot=(40, 0, 0)); b.ball((q * .062, -1.125, 1.885), (.022, .035, .018), mat, 8, 6); b.ball((q * .030, -1.445, 1.578), (.020, .024, .022), mat, 8, 6); b.tube([(q * .050, -1.0, 1.99), (q * .066, -1.0, 2.06), (q * .060, -1.03, 2.135)], [.024, .028, .006], mat, 8)
        b.ball((0, -1.425, 1.520), (.036, .042, .024), mat, 9, 6)
    for S, q in (('L', 1), ('R', -1)):
        for E, y in (('F', -.55), ('B', .60)):
            o = 0 if E == 'F' else .07; wf = blend([(9, f'h{E}up.{S}'), (.56, f'h{E}lo.{S}')])
            b.tube([(q * .15, y, 1.10), (q * .160, y - .01, .90), (q * .165, y + o * .7, .70), (q * .17, y + o * 1.1, .58), (q * .17, y + o, .51), (q * .17, y + o * .8, .40), (q * .17, y + o * .7, .22), (q * .17, y + o * .5 - .01, .155), (q * .17, y + o * .5 - .02, .09)], [.12, .095 if E == 'F' else .115, .062, .051, .049, .034, .032, .041, .046], mat, 12, wf=wf, sx=.86)
    organic(b, st, .0125, 5, lambda p: p + Vector((0, .010, 0)) * math.exp(-((abs(p.x) - .060) / .02) ** 2 - ((p.y + 1.135) / .02) ** 2 - ((p.z - 1.868) / .014) ** 2) if p.y < -1 else p, lambda c: (.90 + .14 * noise.noise(c * 5)) * (.62 if c.z < .42 else 1) * (.70 if c.y < -1.38 else 1))
    with b.bone('hhead'):
        for q in (-1, 1): b.ball((q * .069, -1.13, 1.868), .0165, 'eye', 10, 8); b.ball((q * .041, -1.462, 1.585), (.008, .010, .012), 'eye', 7, 5)
        b.torus((0, -1.30, 1.69), .076, .009, 'leather', (48, 0, 0), 18, 5); b.torus((0, -1.385, 1.60), .062, .007, 'leather', (48, 0, 0), 16, 5); [b.beam((q * .064, -1.30, 1.70), (q * .078, -1.04, 1.93), .016, 'leather', h=.006) for q in (-1, 1)]; b.torus((0, -1.03, 1.915), .102, .008, 'leather', (78, 0, 0), 18, 5); [b.torus((q * .066, -1.385, 1.585), .022, .005, 'steel', (0, 90, 0), 12, 4) for q in (-1, 1)]
    def lock():
        t = b.r.random(); y, z = lerp(-.44, -1.02, t), lerp(1.545, 2.01, t) - .015; s_ = 1 if b.r.random() < .8 else -1; L = b.r.uniform(.16, .27) * (1 - .25 * t); x = b.r.uniform(-.012, .012); return [Vector((x, y, z)), Vector((x + s_ * .045, y + .01, z + .008)), Vector((x + s_ * .098, y + .035, z - L * .45)), Vector((x + s_ * .108, y + .055, z - L))]
    n0 = len(b.v); strands(b, mane, 230, lock, .0095); b.w[n0:] = ['hneck'] * (len(b.v) - n0)
    with b.bone('hhead'): strands(b, mane, 34, lambda: [Vector((b.r.uniform(-.02, .02), -1.0, 2.035)), Vector((b.r.uniform(-.03, .03), -1.09, 2.01)), Vector((b.r.uniform(-.045, .045), -1.19, 1.90))], .008)
    with b.bone('htail'): b.tube([(0, .85, 1.36), (0, .93, 1.35), (0, .985, 1.24)], [.035, .034, .026], mat, 9); strands(b, mane, 150, lambda: (lambda a, r: [Vector((0, .93, 1.345)), Vector((math.cos(a) * r * .5, .99 + math.sin(a) * r * .4, 1.20)), Vector((math.cos(a) * r, 1.02 + math.sin(a) * r, .95)), Vector((math.cos(a) * r * .7, 1.0 + math.sin(a) * r * .7, b.r.uniform(.50, .74)))])(b.r.uniform(0, TAU), b.r.uniform(.02, .075)), .010)
    for S, q in (('L', 1), ('R', -1)):
        for E, y in (('F', -.55), ('B', .60)):
            o = 0 if E == 'F' else .07
            with b.bone(f'h{E}lo.{S}'): b.lathe((q * .17, y + o * .5 - .032, 0), [(.062, 0), (.060, .012), (.047, .088), (.040, .094)], dark, 16); strands(b, mane if mat != 'horse' else 'hair', 16, lambda: (lambda a: [Vector((q * .17 + math.cos(a) * .036, y + o * .5 - .012 + math.sin(a) * .036, .155)), Vector((q * .17 + math.cos(a) * .054, y + o * .5 - .01 + math.sin(a) * .054, .11)), Vector((q * .17 + math.cos(a) * .056, y + o * .5 - .01 + math.sin(a) * .056, .06))])(b.r.uniform(0, math.pi)), .006)
    with b.bone('hbody'):
        b.ball((0, .02, 1.43), (.20, .30, .06), 'leather', 12, 6); b.beam((-.12, .27, 1.50), (.12, .27, 1.50), .07, 'leather', h=.13); b.ball((0, -.24, 1.50), (.04, .05, .06), 'leather', 8, 5); b.torus((0, .0, 1.17), .283, .014, 'leather', (90, 0, 0), 18, 4)
        [b.rod((q * .24, -.02, 1.35), (q * .32, -.06, .88), .011, 'leather', seg=5) for q in (-1, 1)]
    [b.tube([(q * .07, -1.31, 1.68), (q * .12, -.8, 1.60), (q * .06, -.32, 1.62)], .009, 'leather', 4, wf=lambda p: 'hneck' if p.y < -.6 else 'hbody') for q in (-1, 1)]
    if cloth:
        with b.bone('hbody'):
            for q in (-1, 1):
                b.surf(lambda u, v: (q * (.05 + .29 * math.sin(min(1, v * 1.6) * math.pi / 2) + .035 * math.sin(u * 20) * v), lerp(.20, .93, u), 1.50 - .02 - (v ** 1.5) * .82), 12, 8, cloth); b.surf(lambda u, v: (q * (.05 + .27 * math.sin(min(1, v * 1.6) * math.pi / 2) + .03 * math.sin(u * 20) * v), lerp(-.84, -.16, u), 1.47 - (v ** 1.5) * .76), 12, 8, cloth)
                b.surf(lambda u, v: (q * (.345 + .035 * math.sin(u * 20)), lerp(.20, .93, u), .66 + v * .05), 12, 1, 'gold'); b.sigil((q * .37, .56, 1.0), .34, 'white', (0, 0, q * 90), .025)
            b.surf(lambda u, v: ((u - .5) * .68, .93 + .02 * math.sin(u * 18), 1.40 - v * .72 - .1 * (1 - abs(u * 2 - 1))), 8, 4, cloth)
    if barding:
        with b.bone('hhead'): b.tube([(0, -1.03, 1.975), (0, -1.17, 1.87), (0, -1.36, 1.69)], [.10, .105, .065], barding, 10, sx=.8, sy=.5); b.lathe((0, -1.16, 1.93), [(.02, 0), (.002, .20)], 'gold', 6, rot=(48, 0, 0))
        [b.torus((0, -.62 - i * .085, 1.36 + i * .115), .225 - i * .024, .035, barding, (55, 0, 0), 14, 5) and None for i in range(4)] if False else None
        for i in range(5):
            t = i / 4; b.tube([(0, lerp(-.60, -.95, t), lerp(1.40, 1.78, t)), (0, lerp(-.67, -1.0, t), lerp(1.47, 1.84, t))], [lerp(.235, .145, t), lerp(.215, .13, t)], barding, 12, sx=.72, sy=1.12, wf=lambda p: 'hneck')
        with b.bone('hbody'): b.ball((0, -.60, 1.18), (.29, .27, .30), barding, 14, 8, z0=-.5, z1=.75); b.ball((0, .60, 1.24), (.31, .34, .30), barding, 14, 8, z0=-.2)


RIDE = {'thigh.L': (-62, 0, 34), 'thigh.R': (-62, 0, -34), 'shin.L': (66, 0, -10), 'shin.R': (66, 0, 10)}


def horse_pose(ph, amp, gallop=False):
    p = {}
    for S, E, o in (('L', 'F', 0), ('R', 'B', 0 if not gallop else .5), ('R', 'F', .5 if not gallop else .12), ('L', 'B', .5 if not gallop else .62)):
        t = (ph + o) * TAU; p[f'h{E}up.{S}'] = (-amp * math.sin(t), 0, 0); k = max(0, math.cos(t)); p[f'h{E}lo.{S}'] = ((1.5 if E == 'F' else -1.2) * amp * k * (1 if E == 'F' else 1) + (0 if E == 'F' else 4), 0, 0)
    return p


def mounted_actions(arm, cls, graze=None):
    C = mix(CARRY[cls], RIDE) if cls else {}; n = f'mounted_{cls}' if cls else 'horse'
    idle = act(arm, f'{n}_idle', [(1, C), (30, mix(C, graze or {'hneck': (6, 0, 0), 'hhead': (5, 4, 0), 'htail': (6, 0, 10), 'spine': (2, 0, 0)})), (60, C)])
    for nm, amp, st, bob, g in (('walk', 22, 4, .02, False), ('gallop', 42, 2, .07, True)):
        act(arm, f'{n}_{nm}', [(1 + i * st, mix(C, horse_pose(i / 8, amp, g), {'@hbody': (0, bob * math.sin(TAU * i / 8 * (1 if g else 2)), 0), 'hbody': ((4 if g else 0) * math.sin(TAU * i / 8 + 1), 0, 0), 'hneck': ((9 if g else 4) * math.sin(TAU * i / 8 + .6) + (12 if g else 0), 0, 0), 'htail': ((34 if g else 8) + 6 * math.sin(TAU * i / 8), 0, 0), 'spine': ((10 if g else 2) + 3 * math.sin(TAU * i / 8), 0, 0), 'cape': (26 if g else 8, 0, 0)})) for i in range(9)])
    if cls:
        up = lambda p: {k: v for k, v in p.items() if not k.startswith(('thigh', 'shin', '@root', 'foot'))}
        act(arm, f'{n}_attack', [(f, mix(C, up(p))) for f, p in STRIKE[cls]])
    fall = {'hroot': (0, 0, 82), '@hroot': (.12, .16, 0), 'hneck': (22, 0, 0), 'hFup.L': (-24, 0, 0), 'hBup.L': (20, 0, 0), 'hFlo.R': (40, 0, 0)}
    act(arm, f'{n}_death', [(1, C), (8, mix(C, {'hbody': (-12, 0, 0), 'hneck': (-18, 0, 0), 'hFup.L': (-40, 0, 0), 'hFup.R': (-36, 0, 0), 'hFlo.L': (60, 0, 0), 'hFlo.R': (60, 0, 0)})), (20, mix(C, fall)), (40, mix(C, fall))], loop=False)
    use(arm, idle)


def cavalry(name, label, cls, mat, cloth, bard, cat='cavalry', fac=None, **spec):
    @asset(name, cat, label, faction=fac, cls='mounted_' + cls)
    def _(A):
        b = A.part('body'); horse(b, mat, cloth, bard); spec['scale'] = spec.get('scale', 1.0); human(A, spec, b, SEAT)
        A.after = lambda: (rig(A, HB + BONES, 'hbody', SEAT, spec['scale']), mounted_actions(A.arm, cls))


cavalry('scout_cavalry', 'Scout rider', 'melee', 'horse', None, None, coat='team', leg='brown', helm=('hood', 'brown'), weapon='sabre', extra=spyglass)
cavalry('light_cavalry', 'Light cavalry', 'melee', 'horse3', None, None, body='gambeson', coat='team', leg='white', armour='steel', helm=('morion', 'steel', 'brass', 'red'), weapon='sabre', glove='leather')
cavalry('heavy_knight', 'Heavy knight', 'polearm', 'horse', 'team', 'steel', coat='mail', leg='grey', armour='steel', plate='steel', helm=('visor', 'steel', 'gold', 'team'), weapon='lance', shield='heater', glove='iron')
cavalry('mounted_archer', 'Mounted archer', 'bow', 'horse2', None, None, coat='green', leg='brown', fore='leather', helm=('cap', 'fur', 'brown'), weapon='bow')
cavalry('knight_commander', 'Knight (chess role commander)', 'melee', 'horse2', 'team', 'steel', coat='team', armour='steel', atrim='gold', plate='steel', helm=('visor', 'steel', 'gold', 'red'), weapon='sword', cape='red', glove='iron')
cavalry('crimson_reiter', 'Crimson unique: Pistol reiter', 'gun', 'horse3', None, None, fac='crimson', body='doublet', coat='darkcloth', breeches='red', leg='grey', armour='black', atrim='brass', helm=('widebrim', 'darkleather', 'red', 'red'), weapon='pistol', sash='red', beard='hair')
cavalry('boss_horde_king', 'Horde King', 'melee', 'horse3', 'brown', 'bronze', cat='bosses', coat='brown', armour='leather', fur='fur', helm=('horned', 'iron'), weapon='waraxe', cape='brown', beard='hair', style='long', bulk=1.25, scale=1.1)


@asset('horse', 'animals', 'Riderless horse', cls='horse')
def _(A): horse(A.part('body')); A.after = lambda: (rig(A, HB, 'hbody'), mounted_actions(A.arm, None))


# ---- livestock and wildlife, built on the same quadruped skeleton scaled per species
def fuse_coats(b):
    """Fuse every primitive of the main coat colour into one body."""
    from collections import Counter
    m = Counter(x for x in b.fm if x not in ('eye', 'hoof', 'horn')).most_common(1)[0][0]; keep = [i for i in range(len(b.f)) if b.fm[i] != m]; coat = [i for i in range(len(b.f)) if b.fm[i] == m]; st = len(keep)
    for k in ('f', 'fm', 'ft', 'fu', 'fs'): L = getattr(b, k); L[:] = [L[i] for i in keep] + [L[i] for i in coat]
    organic(b, st, .013, 4, None, lambda c: .92 + .16 * noise.noise(c * 6))
    if m == 'team': return
    # short coat hair lying back along the body
    area, fs = 0, b.f[st:]; tri = []
    for f in fs: p = [b.v[i] for i in f[:3]]; n = (p[1] - p[0]).cross(p[2] - p[0]); area += n.length; tri.append((area, f, n.normalized() if n.length else Vector((0, 0, 1))))
    keys = [q[0] for q in tri]; vs, hf, ws = [], [], []; L = .050 if m in ('bristle', 'fur', 'white') else .026; N = min(5200, int(area * 5200))
    for _ in range(N):
        _, f, n = tri[min(len(tri) - 1, bisect.bisect(keys, b.r.random() * area))]; w = [b.r.random() for _ in f]; sw = sum(w); p = sum((b.v[i] * (q / sw) for i, q in zip(f, w)), Vector()); d = Vector((0, 1, -.35)); d = d - n * d.dot(n)
        if d.length < .15: continue
        d.normalize(); sd = d.cross(n) * L * .085; tip = p + (d + n * .30 + sd.normalized() * b.r.uniform(-.25, .25)) * L * b.r.uniform(.6, 1.25); o = len(b.v); b.v += [p - sd, p + sd, tip]; b.w += [b.w[f[0]]] * 3; b.f.append([o, o + 1, o + 2]); b.fm.append(m); b.ft.append(b.r.uniform(.72, 1.22)); b.fu.append([(0, 0), (1, 0), (.5, 1)]); b.fs.append(False)


def beast(name, label, k, fn):
    @asset(name, 'animals', label, cls='horse')
    def _(A):
        b = A.part('body'); b.ao = False
        with b.at((0, 0, 0), None, k): fn(b)
        fuse_coats(b)
        bones = [(n, p, tuple(q * s_ for q, s_ in zip(c, k))) for n, p, c in HB]; A.after = lambda: (rig(A, bones, 'hbody'), mounted_actions(A.arm, None))


def legs4(b, mat, r=.07, hoof='hoof', top=.13):
    for S, q in (('L', 1), ('R', -1)):
        for E, y in (('F', -.55), ('B', .60)):
            b.tube([(q * .19, y, 1.1), (q * .19, y, .8), (q * .19, y, .55), (q * .19, y, .12)], [top, top * .85, r, r * .75], mat, 9, wf=blend([(9, f'h{E}up.{S}'), (.56, f'h{E}lo.{S}')]))
            with b.bone(f'h{E}lo.{S}'): b.lathe((q * .19, y - .01, 0), [(r * 1.05, 0), (r * .8, .13)], hoof, 8)


def ox(mat, patch=None):
    def f(b):
        legs4(b, mat, .085, top=.17)
        with b.bone('hbody'):
            b.tube([(0, .92, 1.22), (0, .75, 1.24), (0, .2, 1.18), (0, -.35, 1.24), (0, -.72, 1.26), (0, -.9, 1.2)], [.08, .33, .40, .42, .34, .12], mat, 16, sx=.88)
            if patch: [b.ball((q * .24, y, z), (.16, .25, .2), patch, 10, 7) for q, y, z in ((1, .3, 1.35), (-1, -.2, 1.3), (-1, .6, 1.25), (1, -.5, 1.2))]
        with b.bone('htail'): b.tube([(0, .95, 1.35), (0, 1.04, 1.1), (0, 1.03, .7)], [.03, .025, .02], mat, 6); b.ball((0, 1.03, .66), (.04, .04, .1), 'hair', 6, 5)
        with b.bone('hneck'): b.tube([(0, -.7, 1.3), (0, -1.0, 1.38), (0, -1.12, 1.4)], [.30, .23, .18], mat, 12)
        with b.bone('hhead'):
            b.tube([(0, -1.02, 1.47), (0, -1.15, 1.42), (0, -1.38, 1.2), (0, -1.45, 1.12)], [.13, .17, .115, .08], mat, 12); b.ball((0, -1.43, 1.13), (.105, .08, .075), 'skin' if patch else 'hoof', 9, 6)
            for q in (-1, 1): b.tube([(q * .12, -1.08, 1.55), (q * .30, -1.12, 1.60), (q * .36, -1.2, 1.76)], [.04, .03, .004], 'horn', 7); b.ball((q * .20, -1.05, 1.46), (.09, .03, .045), mat, 7, 5); b.ball((q * .135, -1.24, 1.40), .02, 'eye', 6, 4)
    return f


beast('ox', 'Draught ox', (.95, .95, .95), ox('ox'))


# ---- farm and forest animals with real proportions: ribs, haunches, hocks, and a coat coloured face by face
def fur(b, st, L, N, lift=.30, back=(0, 1, -.35), curl=0):
    """Short hair over every face since st; each hair takes the colour under it."""
    area, tri = 0, []
    for k in range(st, len(b.f)):
        f = b.f[k]; p = [b.v[i] for i in f[:3]]; n = (p[1] - p[0]).cross(p[2] - p[0]); area += n.length; tri.append((area, f, n.normalized() if n.length else Vector((0, 0, 1)), b.fm[k], b.ft[k]))
    keys = [q[0] for q in tri]
    for _ in range(N):
        _, f, n, m, t = tri[min(len(tri) - 1, bisect.bisect(keys, b.r.random() * area))]; w = [b.r.random() for _ in f]; sw = sum(w); p = sum((b.v[i] * (q / sw) for i, q in zip(f, w)), Vector()); d = Vector(back) + Vector((b.r.uniform(-1, 1), b.r.uniform(-1, 1), b.r.uniform(-1, 1))) * curl; d = d - n * d.dot(n)
        if d.length < .15: continue
        d.normalize(); sd = d.cross(n) * L * .09; tip = p + (d + n * lift) * L * b.r.uniform(.6, 1.25); o = len(b.v); b.v += [p - sd, p + sd, tip]; b.w += [b.w[f[0]]] * 3; b.f.append([o, o + 1, o + 2]); b.fm.append(m); b.ft.append(t * b.r.uniform(.80, 1.16)); b.fu.append([(0, 0), (1, 0), (.5, 1)]); b.fs.append(False)


def beast_legs(b, mat, x, thick, hoof=True, hip=1.0):
    """Four jointed legs: straight knee in front, bent hock behind, cloven foot."""
    for S, q in (('L', 1), ('R', -1)):
        for E, y in (('F', -.55), ('B', .60)):
            h = E == 'B'; wf = blend([(9, f'h{E}up.{S}'), (.56, f'h{E}lo.{S}')]); o = (0, .01, .06, .115, .12, .085, .05, .02) if h else (0, -.01, -.005, 0, 0, .005, 0, -.02); r = (3.5, 3.0, 1.95, 1.38, 1.26, .92, .96, 1.16) if h else (2.9, 2.35, 1.72, 1.40, 1.30, .92, .98, 1.18)
            b.tube([(q * x, y + e, z) for e, z in zip(o, (hip, .84, .68, .57, .50, .32, .17, .09))], [thick * k for k in r], mat, 14, wf=wf, sx=.78)
            b.ball((q * x, y + (.10 if h else -.02), .575), (thick * 1.18, thick * 1.35, thick * 1.5), mat, 10, 8, wf=wf)


def hoofs(b, x, r):
    for S, q in (('L', 1), ('R', -1)):
        for E, y in (('F', -.57), ('B', .62)):
            with b.bone(f'h{E}lo.{S}'): [b.lathe((q * x + e * r * .48, y - r * .3, 0), [(r * .62, 0), (r * .50, .085)], 'hoof', 8, sy=1.5) for e in (-1, 1)]


def livestock(name, label, k, fn, graze):
    @asset(name, 'animals', label, cls='horse')
    def _(A):
        b = A.part('body'); b.ao = False
        with b.at((0, 0, 0), None, k): fn(b)
        bones = [(n, p, tuple(q * s_ for q, s_ in zip(c, k))) for n, p, c in HB]; A.after = lambda: (rig(A, bones, 'hbody'), mounted_actions(A.arm, None, graze))


def cow(b):
    st = len(b.f); m = 'white'; nw = lambda p: (lambda t: {'hbody': 1 - t, 'hneck': t})(max(0, min(1, (-p.y - .58) / .3)))
    with b.bone('hbody'):
        b.tube([(0, 1.0, 1.24), (0, .90, 1.20), (0, .62, 1.11), (0, .2, 1.03), (0, -.25, 1.04), (0, -.58, 1.10), (0, -.82, 1.08)], [.10, .30, .40, .465, .455, .40, .22], m, 22, sx=.80, sy=1.0)
        for q in (-1, 1): b.ball((q * .18, .62, 1.27), (.11, .17, .12), m, 10, 8); b.ball((q * .20, .70, 1.00), (.17, .27, .36), m, 14, 10); b.ball((q * .22, -.50, 1.05), (.155, .25, .38), m, 14, 10); b.ball((q * .10, -.52, 1.40), (.10, .20, .10), m, 10, 8)
        b.ball((0, .40, .66), (.15, .19, .13), m, 12, 9); b.ball((0, -.78, .98), (.045, .15, .17), m, 10, 8)
    b.tube([(0, -.55, 1.22), (0, -.82, 1.29), (0, -1.02, 1.37), (0, -1.14, 1.42)], [.36, .30, .235, .175], m, 16, sx=.66, wf=nw)
    with b.bone('hhead'):
        b.tube([(0, -1.08, 1.50), (0, -1.18, 1.47), (0, -1.33, 1.32), (0, -1.46, 1.15), (0, -1.53, 1.05)], [.09, .155, .128, .096, .082], m, 16, sx=.86); b.ball((0, -1.53, 1.06), (.098, .066, .070), m, 12, 9)
        for q in (-1, 1): b.ball((q * .085, -1.24, 1.44), (.045, .06, .045), m, 9, 7); b.tube([(q * .11, -1.10, 1.50), (q * .20, -1.09, 1.50), (q * .29, -1.10, 1.45), (q * .33, -1.12, 1.41)], [.022, .050, .046, .010], m, 9, sy=.5)
    beast_legs(b, m, .19, .074)
    s0 = Vector((3.1, 7.7, 1.9))
    def coat(c):
        j = .93 + .12 * noise.noise(c * 7)
        if c.y < -1.50 and c.z < 1.14: return ('skin', .85)
        if c.y > .2 and c.y < .62 and c.z < .64 and abs(c.x) < .14: return ('skin', 1.05)
        n = noise.noise(c * 2.1 + s0) + .35 * noise.noise(c * 5 + s0)
        if c.y < -1.0: n = .5 if abs(c.x) > .045 + .02 * noise.noise(c * 9) else -1
        if c.z < .52 or c.y > -.9 and c.z < .74: n = -1
        return ('hound', j * .74) if n > -.06 else ('white', j * .86)
    organic(b, st, .0135, 9, None, coat); fur(b, st, .034, 17000, .22, (0, 1, -.55), .22)
    hoofs(b, .19, .080)
    with b.bone('hhead'):
        for q in (-1, 1): b.tube([(q * .085, -1.12, 1.57), (q * .19, -1.13, 1.61), (q * .265, -1.18, 1.68), (q * .265, -1.23, 1.76)], [.036, .030, .020, .004], 'horn', 9); b.ball((q * .122, -1.262, 1.435), .021, 'eye', 9, 7); b.ball((q * .045, -1.592, 1.075), (.014, .010, .012), 'eye', 7, 5)
        strands(b, 'hound', 60, lambda: [Vector((b.r.uniform(-.06, .06), -1.11, 1.60)), Vector((b.r.uniform(-.07, .07), -1.20, 1.60)), Vector((b.r.uniform(-.06, .06), -1.27, 1.50))], .010)
    with b.bone('htail'): b.tube([(0, .90, 1.36), (0, 1.01, 1.34), (0, 1.07, 1.20), (0, 1.07, .95), (0, 1.06, .72)], [.045, .042, .032, .022, .016], 'hound', 9); strands(b, 'hound', 90, lambda: (lambda a, r: [Vector((0, 1.05, .76)), Vector((math.cos(a) * r, 1.05 + math.sin(a) * r, .62)), Vector((math.cos(a) * r * .6, 1.05 + math.sin(a) * r * .6, b.r.uniform(.40, .50)))])(b.r.uniform(0, TAU), b.r.uniform(.01, .055)), .010)


def sheep(b):
    st = len(b.f); m = 'wool'
    with b.bone('hbody'):
        b.tube([(0, .94, 1.08), (0, .80, 1.06), (0, .45, 1.00), (0, 0, .96), (0, -.40, .99), (0, -.72, 1.07), (0, -.88, 1.14)], [.20, .39, .48, .51, .49, .39, .22], m, 20, sx=.86)
        for q in (-1, 1): b.ball((q * .21, .62, .76), (.18, .25, .30), m, 12, 9); b.ball((q * .21, -.53, .78), (.16, .22, .29), m, 12, 9)
        b.ball((0, .97, 1.08), (.07, .08, .17), m, 9, 7)
    with b.bone('hneck'): b.tube([(0, -.68, 1.25), (0, -.88, 1.42), (0, -.98, 1.54)], [.35, .275, .20], m, 14, sx=.85)
    def clump(p):
        a = Vector((0, max(-.75, min(.8, p.y)), 1.08)); d = p - a
        if d.length < .05: return p
        v = noise.voronoi(p * 7.5)[0][0]; return p + d.normalized() * (.062 * (1 - min(1, v * 1.7)) + .024 * noise.noise(p * 17))
    def wool(c): v = noise.voronoi(c * 7.5)[0][0]; return (.74 - .34 * min(1, v * 1.35)) * (.74 if c.z < .82 else 1)
    organic(b, st, .018, 2, clump, wool); fur(b, st, .021, 17000, .55, (0, .3, -.6), 1.9)
    st = len(b.f); f = 'hound'; beast_legs(b, f, .20, .060, hip=.86)
    with b.bone('hhead'):
        b.tube([(0, -.98, 1.60), (0, -1.08, 1.585), (0, -1.22, 1.46), (0, -1.36, 1.32), (0, -1.41, 1.27)], [.09, .130, .105, .072, .055], f, 14, sx=.82)
        for q in (-1, 1): b.tube([(q * .09, -1.03, 1.60), (q * .17, -1.02, 1.585), (q * .26, -1.04, 1.52), (q * .29, -1.06, 1.48)], [.022, .046, .038, .008], f, 9, sy=.5)
    organic(b, st, .0135, 3, None, lambda c: .30 + .10 * noise.noise(c * 8)); fur(b, st, .024, 5000, .2); hoofs(b, .20, .064)
    with b.bone('hhead'):
        for q in (-1, 1): b.ball((q * .095, -1.155, 1.545), .019, 'horn', 9, 7); b.ball((q * .101, -1.162, 1.546), .014, 'eye', 9, 7)
        st = len(b.f); b.ball((0, -1.0, 1.70), (.12, .12, .075), m, 12, 9); b.ft[st:] = [.62] * (len(b.ft) - st); fur(b, st, .024, 500, .7, (0, -.3, -.4), 1.6)


def deer(b):
    st = len(b.f); m = 'hound'; nw = lambda p: (lambda t: {'hbody': 1 - t, 'hneck': t})(max(0, min(1, (-p.y - .52) / .25)))
    with b.bone('hbody'):
        b.tube([(0, .88, 1.25), (0, .78, 1.25), (0, .52, 1.20), (0, .15, 1.14), (0, -.25, 1.12), (0, -.52, 1.15), (0, -.74, 1.20)], [.09, .24, .285, .295, .325, .31, .17], m, 20, sx=.76, sy=1.04)
        for q in (-1, 1): b.ball((q * .125, .64, 1.10), (.13, .25, .32), m, 14, 10); b.ball((q * .14, -.50, 1.08), (.11, .20, .32), m, 14, 10)
        b.ball((0, .93, 1.30), (.040, .035, .095), m, 8, 6)
    b.tube([(0, -.50, 1.22), (0, -.70, 1.42), (0, -.84, 1.64), (0, -.95, 1.84)], [.29, .225, .165, .118], m, 16, sx=.72, sy=1.08, wf=nw)
    with b.bone('hhead'):
        b.tube([(0, -.93, 1.92), (0, -1.01, 1.915), (0, -1.13, 1.83), (0, -1.27, 1.73), (0, -1.34, 1.68)], [.075, .115, .094, .062, .048], m, 14, sx=.82)
        for q in (-1, 1): b.tube([(q * .055, -.95, 1.97), (q * .115, -.93, 2.03), (q * .185, -.93, 2.09), (q * .225, -.94, 2.12)], [.020, .048, .040, .006], m, 9, sy=.45)
    beast_legs(b, m, .14, .052)
    def coat(c):
        j = .95 + .12 * noise.noise(c * 6)
        if c.y < -1.315: return ('eye', 1.6)
        if c.y > .80 and 1.12 < c.z < 1.42 and abs(c.x) < .13: return ('white', j)
        if c.z < .97 and -.42 < c.y < .55 and abs(c.x) < .15 and c.z > .84: return ('white', j * .78)
        if c.y < -1.12 and c.z < 1.76: return ('white', j * .80)
        if -.4 < c.y < .8 and 1.12 < c.z < 1.33 and noise.voronoi(c * 8.5)[0][0] < .20: return ('white', j * .85)
        return j * (.86 if c.z > .6 else .52) * (.66 if c.z > 1.345 and c.y > -.5 and abs(c.x) < .05 else 1)
    organic(b, st, .0115, 9, None, coat); fur(b, st, .034, 17000, .24, (0, 1, -.5), .20); hoofs(b, .14, .054)
    with b.bone('hhead'):
        for q in (-1, 1):
            b.ball((q * .073, -1.065, 1.895), .019, 'eye', 9, 7); P = [(q * .045, -.965, 1.98), (q * .10, -.90, 2.12), (q * .22, -.84, 2.27), (q * .315, -.87, 2.44), (q * .31, -.96, 2.60), (q * .25, -1.04, 2.70)]; b.tube(P, [.027, .023, .022, .019, .013, .003], 'horn', 9)
            for a, e in (((.075, -.93, 2.06), (.10, -1.13, 2.18)), ((.20, -.85, 2.25), (.25, -1.06, 2.36)), ((.315, -.87, 2.44), (.44, -.86, 2.62)), ((.31, -.95, 2.58), (.36, -.86, 2.73))): b.tube([(q * a[0], a[1], a[2]), (q * (a[0] + e[0]) / 2, (a[1] + e[1]) / 2 - .01, (a[2] + e[2]) / 2 - .025), (q * e[0], e[1], e[2])], [.018, .013, .002], 'horn', 7)


DOWN = {'hneck': (52, 0, 0), 'hhead': (14, 0, 0), 'htail': (4, 0, 12)}
livestock('cow', 'Cow', (.88, .88, .88), cow, DOWN); livestock('sheep', 'Sheep', (.62, .62, .58), sheep, DOWN); livestock('deer', 'Deer', (.85, .85, .85), deer, {'hneck': (14, 0, 16), 'hhead': (0, 0, 14), 'htail': (0, 0, 20)})


def pig(b):
    legs4(b, 'skin', .07, top=.10)
    with b.bone('hbody'): b.tube([(0, .9, 1.1), (0, .7, 1.1), (0, 0, 1.04), (0, -.6, 1.1), (0, -.8, 1.1)], [.10, .36, .42, .36, .2], 'skin', 14); b.torus((0, .96, 1.2), .07, .02, 'skin', (0, 90, 0), 8)
    with b.bone('hhead'): b.tube([(0, -.75, 1.15), (0, -.95, 1.15), (0, -1.2, 1.05), (0, -1.3, 1.03)], [.25, .24, .13, .11], 'skin', 11); [b.ball((q * .15, -.9, 1.4), (.07, .04, .1), 'skin', 7, 5) for q in (-1, 1)]; [b.ball((q * .14, -1.12, 1.2), .02, 'eye', 5, 4) for q in (-1, 1)]
beast('pig', 'Pig', (.55, .55, .52), pig)


def dog(b):
    with b.bone('hbody'): b.tube([(0, .42, .62), (0, .25, .64), (0, -.1, .60), (0, -.40, .62), (0, -.52, .66)], [.06, .125, .135, .165, .10], 'hound', 12, sx=.8)
    with b.bone('hneck'): b.tube([(0, -.42, .68), (0, -.58, .84)], [.11, .085], 'hound', 10)
    with b.bone('hhead'):
        b.ball((0, -.63, .90), (.085, .10, .085), 'hound', 10, 8); b.tube([(0, -.68, .885), (0, -.80, .855), (0, -.84, .85)], [.055, .036, .024], 'hound', 9); b.ball((0, -.86, .862), .016, 'eye', 6, 5)
        for q in (-1, 1): b.tube([(q * .06, -.60, .96), (q * .095, -.60, .94), (q * .10, -.63, .85)], [.022, .026, .008], 'hound', 7); b.ball((q * .043, -.705, .925), .010, 'eye', 6, 5)
    with b.bone('htail'): b.tube([(0, .42, .68), (0, .56, .76), (0, .64, .90)], [.028, .024, .010], 'hound', 7)
    for S, q in (('L', 1), ('R', -1)):
        for E, y in (('F', -.38), ('B', .30)): b.tube([(q * .085, y, .62), (q * .09, y + (.03 if E == 'B' else 0), .36), (q * .09, y + (.05 if E == 'B' else 0), .22), (q * .09, y, .05), (q * .09, y - .05, .025)], [.07, .045, .028, .024, .022], 'hound', 8, wf=blend([(9, f'h{E}up.{S}'), (.3, f'h{E}lo.{S}')]))
def fowl(mat, comb=True):
    def f(b):
        with b.bone('hbody'): b.tube([(0, .16, .30), (0, .06, .25), (0, -.06, .235), (0, -.14, .27), (0, -.17, .35), (0, -.18, .40)], [.02, .085, .10, .075, .040, .036], mat, 12); [b.ball((q * .085, .02, .255), (.025, .10, .06), mat, 9, 6) for q in (-1, 1)]; b.ball((0, -.195, .415), (.030, .036, .032), mat, 9, 7); b.lathe((0, -.225, .410), [(.012, 0), (.001, .035)], 'horn', 6, rot=(90, 0, 0)); [b.ball((q * .024, -.21, .425), .006, 'eye', 5, 4) for q in (-1, 1)]
        if comb:
            with b.bone('hbody'): b.prism([(-.03, 0), (.03, 0), (.028, .03), (.012, .018), (0, .036), (-.014, .018), (-.028, .028)], .008, 'red', (0, -.195, .440), (0, 0, 90)); b.ball((0, -.215, .380), (.008, .010, .018), 'red', 6, 5)
        with b.bone('htail'): [b.tube([(0, .13, .30), (x, .20, .38), (x * 1.6, .25, .36)], [.02, .022, .004], 'eye' if comb else mat, 5) for x in (-.03, 0, .03)]
        for q, S in ((1, 'L'), (-1, 'R')): b.rod((q * .035, .0, .18), (q * .035, -.01, .01), .008, 'horn', seg=5, ) ; [b.rod((q * .035, -.01, .008), (q * .035 + x, -.05, .006), .005, 'horn', seg=4) for x in (-.02, 0, .02)]
    return f
def goat(b):
    with b.bone('hbody'): b.tube([(0, .50, .72), (0, .3, .74), (0, -.1, .70), (0, -.42, .74), (0, -.52, .76)], [.06, .16, .19, .17, .09], 'white', 12, sx=.84)
    with b.bone('hneck'): b.tube([(0, -.42, .80), (0, -.60, 1.02)], [.12, .075], 'white', 10)
    with b.bone('hhead'):
        b.tube([(0, -.58, 1.08), (0, -.68, 1.05), (0, -.82, .96)], [.07, .075, .038], 'white', 10); [b.tube([(q * .03, -.60, 1.12), (q * .05, -.55, 1.24), (q * .08, -.44, 1.30)], [.020, .016, .003], 'horn', 7) for q in (-1, 1)]; [b.ball((q * .10, -.60, 1.07), (.05, .018, .026), 'white', 8, 5) for q in (-1, 1)]; [b.ball((q * .058, -.71, 1.065), .011, 'eye', 6, 5) for q in (-1, 1)]; b.tube([(0, -.80, .93), (0, -.80, .83)], [.022, .003], 'white', 6)
    for S, q in (('L', 1), ('R', -1)):
        for E, y in (('F', -.38), ('B', .36)):
            b.tube([(q * .10, y, .70), (q * .10, y, .45), (q * .10, y + (.03 if E == 'B' else 0), .30), (q * .10, y, .07)], [.075, .045, .028, .024], 'white', 8, wf=blend([(9, f'h{E}up.{S}'), (.34, f'h{E}lo.{S}')]))
            with b.bone(f'h{E}lo.{S}'): b.lathe((q * .10, y - .005, 0), [(.032, 0), (.024, .07)], 'hoof', 8)
def boar(b):
    with b.bone('hbody'): b.tube([(0, .56, .52), (0, .36, .56), (0, 0, .58), (0, -.30, .64), (0, -.50, .60)], [.07, .20, .235, .265, .18], 'bristle', 14, sx=.8); strands(b, 'bristle', 420, lambda: (lambda y: [Vector((b.r.uniform(-.04, .04), y, .80 - abs(y + .2) * .18)), Vector((b.r.uniform(-.05, .05), y + .05, .90 - abs(y + .2) * .2)), Vector((b.r.uniform(-.06, .06), y + .10, .93 - abs(y + .2) * .24))])(b.r.uniform(-.5, .4)), .0032)
    with b.bone('hhead'): b.tube([(0, -.48, .62), (0, -.66, .54), (0, -.84, .43), (0, -.92, .39)], [.17, .13, .07, .055], 'bristle', 12); b.ball((0, -.935, .388), (.05, .014, .045), 'skin2', 9, 6); [b.tube([(q * .055, -.84, .40), (q * .085, -.88, .43), (q * .080, -.88, .50)], [.013, .011, .002], 'horn', 6) for q in (-1, 1)]; [b.tube([(q * .09, -.56, .70), (q * .12, -.55, .80)], [.04, .006], 'bristle', 7, sy=.5) for q in (-1, 1)]; [b.ball((q * .085, -.72, .57), .012, 'eye', 6, 5) for q in (-1, 1)]
    for S, q in (('L', 1), ('R', -1)):
        for E, y in (('F', -.32), ('B', .36)):
            b.tube([(q * .11, y, .52), (q * .11, y, .30), (q * .11, y, .06)], [.085, .045, .030], 'bristle', 8, wf=blend([(9, f'h{E}up.{S}'), (.26, f'h{E}lo.{S}')]))
            with b.bone(f'h{E}lo.{S}'): b.lathe((q * .11, y - .005, 0), [(.036, 0), (.027, .06)], 'hoof', 8)
def rabbit(b):
    with b.bone('hbody'): b.tube([(0, .16, .10), (0, .07, .125), (0, -.05, .125), (0, -.12, .15)], [.035, .072, .060, .042], 'hound', 10); b.ball((0, -.16, .19), (.042, .058, .045), 'hound', 9, 7); [b.tube([(q * .018, -.14, .22), (q * .026, -.10, .30), (q * .028, -.08, .34)], [.012, .016, .004], 'hound', 6) for q in (-1, 1)]; [b.ball((q * .035, -.18, .20), .008, 'eye', 5, 4) for q in (-1, 1)]; b.ball((0, .19, .13), .032, 'white', 7, 6); [b.ball((q * .055, .06, .06), (.03, .08, .055), 'hound', 8, 6) for q in (-1, 1)]; [b.ball((q * .035, -.10, .04), (.016, .035, .04), 'hound', 7, 5) for q in (-1, 1)]
beast('dog', 'Guard dog', (1, 1, 1), dog); beast('chicken', 'Chicken', (1, 1, 1), fowl('white')); beast('goose', 'Goose', (1.5, 1.5, 1.5), fowl('white', False)); beast('goat', 'Goat', (1, 1, 1), goat); beast('boar', 'Wild boar', (1.05, 1.05, 1.05), boar); beast('rabbit', 'Rabbit', (1, 1, 1), rabbit)
