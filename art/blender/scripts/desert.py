"""Zahran's own soldiers: a rider on a camel and a guard with a great curved sword. The camel moves on the horse's skeleton."""
from units import *
from units import blend, organic, strands
import units

PERCH = (0, .10, .80)  # the rider sits higher than on a horse, on a saddle over the hump


def camel(b, mat='camel'):
    b.ao = False; st = len(b.f)
    def nw(p): t = max(0, min(1, (-p.y - .56) / .26)); return {'hbody': 1 - t, 'hneck': t}
    def hw(p): t = max(0, min(1, (p.z - 1.86) / .16)); return {'hneck': 1 - t, 'hhead': t}
    with b.bone('hbody'):
        b.tube([(0, .86, 1.24), (0, .76, 1.30), (0, .50, 1.33), (0, .1, 1.27), (0, -.30, 1.24), (0, -.60, 1.25), (0, -.80, 1.24)], [.05, .17, .235, .275, .285, .235, .10], mat, 18, sx=.82, sy=1.10)
        b.tube([(0, .50, 1.46), (0, .30, 1.62), (0, .08, 1.70), (0, -.14, 1.62), (0, -.34, 1.46)], [.10, .165, .185, .165, .10], mat, 16, sx=.80)  # the hump
        for q in (-1, 1): b.ball((q * .115, .58, 1.20), (.115, .20, .24), mat, 12, 9); b.ball((q * .125, -.50, 1.14), (.10, .17, .25), mat, 12, 9)
        b.ball((0, -.62, .99), (.10, .10, .10), mat, 10, 8)  # the pad under the chest
    b.tube([(0, -.56, 1.26), (0, -.80, 1.20), (0, -1.02, 1.27), (0, -1.15, 1.46), (0, -1.18, 1.70), (0, -1.16, 1.92)], [.225, .172, .138, .114, .098, .088], mat, 16, sx=.72, sy=1.08, wf=nw)
    with b.bone('hhead'):
        b.tube([(0, -1.09, 2.02), (0, -1.18, 2.03), (0, -1.32, 1.985), (0, -1.47, 1.925), (0, -1.56, 1.90)], [.060, .098, .080, .062, .046], mat, 14, sx=.78)
        for q in (-1, 1): b.ball((q * .060, -1.23, 2.075), (.024, .040, .022), mat, 8, 6); b.tube([(q * .070, -1.10, 2.07), (q * .105, -1.07, 2.11), (q * .115, -1.06, 2.15)], [.020, .024, .006], mat, 8); b.ball((q * .030, -1.575, 1.915), (.024, .028, .026), mat, 8, 6)
        b.ball((0, -1.535, 1.862), (.036, .050, .026), mat, 9, 6)  # the hanging lower lip
    for S, q in (('L', 1), ('R', -1)):
        for E, y in (('F', -.55), ('B', .60)):
            o = 0 if E == 'F' else .07; wf = blend([(9, f'h{E}up.{S}'), (.56, f'h{E}lo.{S}')])
            b.tube([(q * .15, y, 1.14), (q * .158, y - .01, .92), (q * .165, y + o * .7, .72), (q * .17, y + o * 1.1, .60), (q * .17, y + o, .52), (q * .17, y + o * .8, .40), (q * .17, y + o * .7, .22), (q * .17, y + o * .5 - .01, .12), (q * .17, y + o * .5 - .02, .06)], [.115, .086 if E == 'F' else .105, .062, .064, .063, .043, .040, .050, .064], mat, 12, wf=wf, sx=.88)
    organic(b, st, .0125, 22, None, lambda c: (.90 + .16 * noise.noise(c * 5)) * (.80 if c.z < .45 else 1) * (.78 if c.y < -1.52 else 1) * (1.06 if c.z > 1.55 and c.y > -.6 else 1))
    with b.bone('hhead'):
        for q in (-1, 1): b.ball((q * .073, -1.235, 2.045), .0165, 'eye', 10, 8); b.ball((q * .040, -1.592, 1.918), (.006, .014, .006), 'eye', 7, 5)
        strands(b, 'camelwool', 60, lambda: (lambda a: [Vector((math.cos(a) * .045, -1.13 + math.sin(a) * .045, 2.10)), Vector((math.cos(a) * .065, -1.13 + math.sin(a) * .065, 2.15)), Vector((math.cos(a) * .09, -1.13 + math.sin(a) * .09, 2.12))])(b.r.uniform(0, TAU)), .008)
        b.torus((0, -1.44, 1.94), .072, .009, 'leather', (68, 0, 0), 18, 5); b.torus((0, -1.13, 1.985), .104, .010, 'leather', (64, 0, 0), 18, 5); [b.beam((q * .066, -1.42, 1.95), (q * .082, -1.14, 2.02), .017, 'leather', h=.007) for q in (-1, 1)]
        for q in (-1, 1): b.ball((q * .088, -1.20, 1.93), .017, 'brass', 8, 6); strands(b, 'brass', 14, lambda: (lambda x, y: [Vector((q * .090, -1.20, 1.92)), Vector((q * .092 + x, -1.20 + y, 1.86)), Vector((q * .092 + x * 1.4, -1.20 + y * 1.4, 1.80))])(b.r.uniform(-.018, .018), b.r.uniform(-.018, .018)), .006)
    def wool(y0, y1, z0, z1, x, L):
        t = b.r.random(); s_ = b.r.choice((-1, 1)); y, z = lerp(y0, y1, t), lerp(z0, z1, t); return [Vector((s_ * x * .7, y, z)), Vector((s_ * x, y - .012, z - L * .5)), Vector((s_ * x * .7, y - .02, z - L))]
    n0 = len(b.v); strands(b, 'camelwool', 150, lambda: wool(-.74, -1.06, 1.12, 1.24, .05, b.r.uniform(.08, .15)), .009); b.w[n0:] = ['hneck'] * (len(b.v) - n0)
    with b.bone('htail'): b.tube([(0, .84, 1.36), (0, .91, 1.28), (0, .935, 1.02)], [.030, .022, .014], mat, 8); strands(b, 'camelwool', 40, lambda: [Vector((b.r.uniform(-.01, .01), .935, 1.05)), Vector((b.r.uniform(-.035, .035), .945 + b.r.uniform(-.02, .03), .94)), Vector((b.r.uniform(-.02, .02), .945, .82))], .009)
    for S, q in (('L', 1), ('R', -1)):
        for E, y in (('F', -.55), ('B', .60)):
            o = 0 if E == 'F' else .07
            with b.bone(f'h{E}lo.{S}'): [b.ball((q * .17 + k * .032, y + o * .5 - .050, .030), (.040, .072, .036), 'camelwool', 10, 7) for k in (-1, 1)]; [b.ball((q * .17 + k * .034, y + o * .5 - .118, .020), (.013, .014, .012), 'hoof', 6, 5) for k in (-1, 1)]  # soft feet with two toes
    # saddle over the hump, a long cloth in the owner's colour, bags and tassels
    with b.bone('hbody'):
        def cloth(y0, y1, grow, L, m):
            for q in (-1, 1):
                def fn(u, v): y = lerp(y0, y1, u); top = 1.55 + .36 * math.exp(-((y - .08) / .27) ** 2); return Vector((q * (.03 + (.285 + grow) * math.sin(min(1, v * 2.3) * math.pi / 2) ** .8 + .018 * math.sin(u * 22) * v), y, top + grow - (v ** 1.35) * (top - 1.52 + L)))
                b.surf(fn, 24, 14, m); b.surf(lambda u, v: fn(u, 1) + Vector((q * .006, 0, v * .06)), 24, 1, 'ochre')
                for i in range(7): p = fn((i + .5) / 7, 1); b.ball(p, .018, 'brass', 6, 5); b.lathe((p.x, p.y, p.z - .10), [(.022, 0), (.014, .09)], 'brown' if i % 2 else 'linen', 6)
        cloth(-.36, .58, .022, .76, 'team'); cloth(-.22, .42, .040, .40, 'brown')
        for y in (-.17, .37): b.beam((-.10, y, 1.80), (.10, y, 1.80), .05, 'timber', h=.05); b.tube([(-.10, y, 1.80), (0, y, 1.93), (.10, y, 1.80)], .022, 'timber', 7); b.ball((0, y, 1.95), .032, 'brass', 8, 6)
        b.ball((0, .10, 1.86), (.17, .25, .055), 'ochre', 14, 7)
        for q in (-1, 1): b.ball((q * .335, .40, 1.20), (.065, .13, .15), 'brown', 12, 8); b.beam((q * .345, .30, 1.27), (q * .345, .50, 1.27), .02, 'brass', h=.02); b.rod((q * .29, .02, 1.62), (q * .35, -.06, 1.02), .010, 'leather', seg=5)
        b.torus((0, -.10, 1.24), .300, .014, 'leather', (90, 0, 0), 20, 4)
    [b.tube([(q * .07, -1.40, 1.95), (q * .13, -.82, 1.78), (q * .06, -.26, 1.86)], .009, 'leather', 4, wf=lambda p: 'hneck' if p.y < -.6 else 'hbody') for q in (-1, 1)]


def camel_actions(arm, cls):
    """The camel holds its head level: the neck swings less than a horse's, and it sways."""
    mounted_actions(arm, cls)


@asset('camel_rider', 'cavalry', 'Zahran unique: Camel rider', cls='mounted_melee')
def _(A):
    spec = dict(body='gambeson', coat='team', sleeve='linen', leg='linen', fore='leather', skin='skin2', vest='darkleather', helm=('spired', 'iron', 'linen'), mantle='brown', weapon='scimitar', shield='round', shieldmat='leather', beard='darkhair', hair='darkhair', glove='leather', bulk=.84, girth=.90, chest=.93)
    b = A.part('body'); camel(b); human(A, spec, b, PERCH); A.after = lambda: (rig(A, HB + BONES, 'hbody', PERCH, 1.0), camel_actions(A.arm, 'melee'))


U('scimitar_guard', 'Zahran unique: Curved-sword guard', 'melee', body='gambeson', coat='team', sleeve='mail', fore='leather', leg='brown', skin='skin2', vest='darkleather', helm=('spired', 'iron', 'linen'), weapon='greatscimitar', cape='team', capelen=.80, ctrim='brown', sash='brown', beard='darkhair', hair='darkhair', glove='leather', bulk=.86, girth=.90, chest=.93, scale=1.03)
