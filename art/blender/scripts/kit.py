"""Iron Renaissance modelling kit. Original procedural geometry only.

Units are metres. Characters face -Y. +X is a character's left hand side.
Geometry is collected in plain lists (fast) and turned into one mesh per moving part.
"""
import bpy, bmesh, math, random
from contextlib import contextmanager
from mathutils import Matrix, Vector, Euler, noise

D = math.radians
TAU = math.tau

# ------------------------------------------------------------------ materials
FACTIONS = {  # team cloth, dark team cloth, slate/roof accent, sigil
    'azure':   dict(team=(.023, .049, .135), team2=(.013, .024, .085), slate=(.046, .062, .098), sigil='rook'),
    'crimson': dict(team=(.27, .026, .024), team2=(.10, .012, .013), slate=(.118, .048, .038), sigil='eagle'),
    'lagoon':  dict(team=(.018, .17, .145), team2=(.010, .065, .062), slate=(.055, .14, .13), sigil='anchor'),
}
FACTION = 'azure'

# name: (rgb linear, roughness, metallic, pattern, pattern scale)
MATS = {
    'stone':   ((0.33, 0.27, 0.19), .9, 0, 'brick', 1.0),
    'stone2':  ((0.17, 0.155, 0.13), .9, 0, 'brick', 1.0),
    'cut':     ((0.38, 0.32, 0.23), .85, 0, 'noise', 3),
    'cut2':    ((0.2, 0.185, 0.16), .9, 0, 'noise', 3),
    'rock':    ((0.19, 0.18, 0.16), .95, 0, 'noise', 1.6),
    'cobble':  ((0.24, 0.205, 0.16), .95, 0, 'cobble', 1.0),
    'plaster': ((0.52, 0.44, 0.32), .95, 0, 'noise', 1.3),
    'adobe':   ((0.56, 0.40, 0.235), .95, 0, 'noise', 1.3),
    'pale':    ((0.47, 0.44, 0.375), .85, 0, 'brick', 1.0),
    'chalk':   ((0.60, 0.555, 0.465), .95, 0, 'noise', 1.3),
    'log':     ((0.072, 0.043, 0.025), .85, 0, 'grain', 1),
    'lacquer': ((0.118, 0.030, 0.021), .55, 0, 'grain', 1),
    'turf':    ((0.050, 0.060, 0.021), 1, 0, 'noise', 2.2),
    'turf2':   ((0.098, 0.082, 0.038), 1, 0, 'noise', 2.2),
    'timber':  ((0.085, 0.05, 0.028), .8, 0, 'grain', 1),
    'wood':    ((0.16, 0.093, 0.05), .8, 0, 'grain', 1),
    'plank':   ((0.235, 0.15, 0.085), .8, 0, 'grain', 1),
    'fresh':   ((0.42, 0.29, 0.155), .8, 0, 'grain', 1),
    'bark':    ((.13, .078, .042), .95, 0, 'grain', 1),
    'cutwood': ((.68, .46, .23), .85, 0, 'noise', 8),
    'tile':    ((0.200, 0.078, 0.044), .8, 0, 'noise', 4),
    'slate':   ((0.05, 0.08, 0.15), .6, 0, 'noise', 4),
    'thatch':  ((0.33, 0.23, 0.105), 1, 0, 'straw', 1),
    'straw':   ((0.5, 0.36, 0.14), 1, 0, 'straw', 1),
    'wheat':   ((.74, .47, .09), 1, 0, 'noise', 5),
    'iron':    ((0.15, 0.15, 0.16), .42, .85, 'noise', 5),
    'steel':   ((0.31, 0.315, 0.33), .33, .9, 'noise', 5),
    'black':   ((.035, .035, .042), .4, .8, 'noise', 5),
    'brass':   ((0.44, 0.29, 0.09), .32, .9, 'noise', 5),
    'gold':    ((.90, .55, .09), .25, .95, 'noise', 5),
    'bronze':  ((.36, .19, .07), .4, .9, 'noise', 5),
    'team':    ((.026, .055, .165), .8, 0, 'cloth', 1),
    'team2':   ((0.013, 0.024, 0.085), .8, 0, 'cloth', 1),
    'linen':   ((0.40, 0.34, 0.245), .95, 0, 'cloth', 1),
    'white':   ((0.49, 0.45, 0.375), .9, 0, 'cloth', 1),
    'brown':   ((0.135, 0.082, 0.05), .9, 0, 'cloth', 1),
    'leather': ((0.095, 0.05, 0.027), .6, 0, 'noise', 6),
    'darkleather': ((0.035, 0.024, 0.017), .6, 0, 'noise', 6),
    'grey':    ((0.135, 0.135, 0.14), .9, 0, 'cloth', 1),
    'darkcloth': ((.035, .035, .045), .9, 0, 'cloth', 1),
    'red':     ((0.27, 0.03, 0.022), .8, 0, 'cloth', 1),
    'green':   ((0.062, 0.088, 0.032), .9, 0, 'cloth', 1),
    'purple':  ((0.095, 0.03, 0.11), .8, 0, 'cloth', 1),
    'ochre':   ((0.33, 0.205, 0.07), .9, 0, 'cloth', 1),
    'fur':     ((.56, .50, .40), 1, 0, 'noise', 14),
    'skin':    ((.44, .235, .145), .65, 0, 'noise', 4),
    'skin2':   ((.33, .155, .08), .65, 0, 'noise', 4),
    'darkhair': ((.030, .018, .012), .8, 0, 'noise', 12),
    'hair':    ((.10, .045, .018), .8, 0, 'noise', 12),
    'hair2':   ((.23, .115, .042), .8, 0, 'noise', 12),
    'greyhair': ((.36, .345, .32), .8, 0, 'noise', 12),
    'eye':     ((.012, .01, .01), .3, 0, None, 1),
    'horse':   ((0.135, 0.064, 0.031), .7, 0, 'noise', 2),
    'horse2':  ((.50, .47, .43), .7, 0, 'noise', 2),
    'camel':   ((.27, .150, .060), .8, 0, 'noise', 2),
    'camelwool': ((.15, .078, .030), .85, 0, 'noise', 2),
    'horse3':  ((.045, .03, .025), .6, 0, 'noise', 2),
    'ox':      ((0.19, 0.085, 0.043), .8, 0, 'noise', 2),
    'hoof':    ((.05, .035, .025), .6, 0, None, 1),
    'wool':    ((.82, .77, .66), 1, 0, 'noise', 9),
    'horn':    ((.70, .60, .42), .5, 0, None, 1),
    'leaf':    ((0.062, 0.098, 0.022), .9, 0, None, 1),
    'leaf2':   ((0.125, 0.155, 0.034), .9, 0, None, 1),
    'pine':    ((0.026, 0.058, 0.024), .9, 0, None, 1),
    'pink':    ((0.62, 0.29, 0.35), .9, 0, None, 1),
    'blossom': ((0.74, 0.69, 0.63), .9, 0, None, 1),
    'grass':   ((0.088, 0.112, 0.036), 1, 0, 'ground', 1),
    'dirt':    ((0.19, 0.135, 0.082), 1, 0, 'ground', 1),
    'soil':    ((0.105, 0.068, 0.042), 1, 0, 'ground', 1),
    'sand':    ((0.42, 0.34, 0.22), 1, 0, 'ground', 1),
    'water':   ((.018, .052, .055), .12, 0, 'water', 1),
    'foam':    ((.85, .93, .95), .6, 0, None, 1),
    'glass':   ((.020, .030, .036), .10, 0, None, 1),
    'glow':    ((.055, .030, .014), .12, 0, 'emit', .9),
    'fire':    ((1.0, .20, .02), .5, 0, 'emit', 3.2),
    'smoke':   ((.25, .24, .23), 1, 0, None, 1),
    'smokewhite': ((.72, .70, .67), 1, 0, None, 1),
    'char':    ((.022, .018, .015), 1, 0, 'noise', 5),
    'rope':    ((0.34, 0.255, 0.14), 1, 0, None, 1),
    'canvas':  ((0.54, 0.47, 0.33), .9, 0, 'cloth', 1),
    'parchment': ((.78, .62, .36), .9, 0, 'noise', 3),
    'food':    ((.42, .09, .035), .6, 0, None, 1),
    'bristle': ((.075, .050, .034), .9, 0, None, 3),
    'hound':   ((.20, .115, .055), .75, 0, None, 3),
    'copper':  ((.10, .22, .17), .5, .35, None, 2),
    'ironore': ((.20, .075, .042), .6, .25, None, 6),
    'wake2':   ((.62, .74, .76), .15, 0, None, 1),
    'eyeball': ((.40, .36, .32), .16, 0, None, 1),
    'iris':    ((.075, .050, .028), .10, 0, None, 40),
    'eyeblue': ((.055, .105, .145), .10, 0, None, 40),
    'eyegreen': ((.070, .090, .045), .10, 0, None, 40),
    'lip':     ((.36, .115, .10), .42, 0, None, 1),
    'lip2':    ((.40, .185, .125), .5, 0, None, 1),
    'wake':    ((.80, .85, .85), .7, 0, 'wake', 1),
    'corn':    ((.62, .37, .055), .5, 0, None, 8),
    'husk':    ((.17, .21, .055), .7, 0, None, 4),
    'silk':    ((.40, .24, .085), .8, 0, None, 1),
    'mail':    ((.27, .275, .29), .42, .8, 'mail', 1),
    'terrain': ((1, 1, 1), 1, 0, 'terrain', 1),
}


# Ground colours for each kind of country: two main growths, dry patches, bleached patches, dark patches, then earth and rock multipliers.
_GRASS = ((.052, .078, .022), (.098, .112, .036), (.125, .105, .052), (.150, .128, .058), (.034, .056, .016))  # the meadow the owner chose
LANDS = {'green': (*_GRASS, (1, 1, 1), (1, 1, 1)), 'spring': (*_GRASS, (1.05, 1, .95), (1.05, 1.04, 1)), 'coast': (*_GRASS, (1.2, 1.14, 1.02), (1.35, 1.28, 1.15)), 'high': (*_GRASS, (.95, .95, .96), (1.0, 1.02, 1.06))}
LAND = ['green']

WEATHER = {'team', 'team2', 'linen', 'white', 'brown', 'grey', 'red', 'green', 'ochre', 'purple', 'darkcloth', 'leather', 'steel', 'iron', 'mail', 'brass', 'stone', 'stone2', 'cut', 'cut2', 'plaster', 'adobe', 'timber', 'wood', 'plank', 'tile', 'slate', 'thatch', 'rock', 'cobble', 'bark', 'canvas'}
MOSSY = {'stone', 'stone2', 'cut2', 'cut', 'rock', 'tile', 'thatch', 'bark'}


def material(name):
    m = bpy.data.materials.get(name)
    if m:
        return m
    rgb, rough, metal, pat, sc = MATS[name]
    fac = FACTIONS[FACTION]
    if name in fac:
        rgb = fac[name]
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    bs = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['Metallic'].default_value = metal * .75
    if 'Specular IOR Level' in bs.inputs:
        bs.inputs['Specular IOR Level'].default_value = .5 if metal or rough < .5 else .18
    m.diffuse_color = (*rgb, 1)
    m.metallic, m.roughness = metal, rough
    if metal: bs.inputs['Roughness'].default_value = rough + .12

    def mul(a, b, fac=1.0):
        n = N.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = 'MULTIPLY'
        cols = [i for i in n.inputs if i.type == 'RGBA']
        n.inputs[0].default_value = fac
        for s, v in zip(cols, (a, b)):
            if isinstance(v, tuple): s.default_value = (*v, 1)
            else: L.new(v, s)
        return next(o for o in n.outputs if o.type == 'RGBA')

    def ramp(src, lo, hi, p0=.3, p1=.7):
        r = N.new('ShaderNodeValToRGB'); L.new(src, r.inputs[0])
        e = r.color_ramp.elements
        e[0].position, e[1].position = p0, p1
        e[0].color = (*([lo] * 3 if not isinstance(lo, tuple) else lo), 1)
        e[1].color = (*([hi] * 3 if not isinstance(hi, tuple) else hi), 1)
        return r.outputs[0]

    base = N.new('ShaderNodeRGB'); base.outputs[0].default_value = (*rgb, 1); base.label = 'Base colour'
    tint = N.new('ShaderNodeAttribute'); tint.attribute_name = 'Tint'
    out = mul(base.outputs[0], tint.outputs['Color'])
    height = None
    if pat and pat != 'emit':
        uv = N.new('ShaderNodeUVMap').outputs[0]
        pos = N.new('ShaderNodeTexCoord').outputs['Object']

        def nz(vec, scale, detail=4, stretch=None):
            if stretch:
                mp = N.new('ShaderNodeMapping'); L.new(vec, mp.inputs[0]); mp.inputs['Scale'].default_value = stretch; vec = mp.outputs[0]
            n = N.new('ShaderNodeTexNoise'); L.new(vec, n.inputs['Vector'])
            n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail
            return n.outputs[0]
        if pat == 'brick':
            wob = N.new('ShaderNodeTexNoise'); L.new(uv, wob.inputs['Vector']); wob.inputs['Scale'].default_value = 2.3; wob.inputs['Detail'].default_value = 3
            sub = N.new('ShaderNodeVectorMath'); sub.operation = 'MULTIPLY_ADD'; L.new(wob.outputs['Color'], sub.inputs[0]); sub.inputs[1].default_value = (.13, .13, 0); L.new(uv, sub.inputs[2])
            br = N.new('ShaderNodeTexBrick'); L.new(sub.outputs[0], br.inputs['Vector']); br.offset_frequency = 2; br.squash = .72; br.squash_frequency = 3
            for k, v in dict(Scale=1.0).items(): br.inputs[k].default_value = v
            br.inputs['Color1'].default_value = (.58, .60, .66, 1); br.inputs['Color2'].default_value = (1.32, 1.16, .94, 1)
            br.inputs['Mortar'].default_value = (.27, .22, .17, 1)
            br.inputs['Mortar Size'].default_value = .022; br.inputs['Mortar Smooth'].default_value = .5
            br.inputs['Brick Width'].default_value = .50; br.inputs['Row Height'].default_value = .25
            out = mul(out, br.outputs[0]); out = mul(out, ramp(nz(pos, .9, 6), .58, 1.22)); out = mul(out, ramp(nz(uv, 16, 6), .66, 1.25))
            height = mul(ramp(br.outputs[1], 1, 0, 0, 1), ramp(nz(uv, 13, 6), .45, 1))
        elif pat == 'cobble':
            vo = N.new('ShaderNodeTexVoronoi'); L.new(uv, vo.inputs['Vector']); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 2.6
            height = ramp(vo.outputs[0], .45, 1.08, .0, .16); out = mul(out, height); out = mul(out, ramp(nz(pos, .7), .75, 1.2))
        elif pat == 'grain':
            g = nz(uv, 3, 5, (1.2, 14, 1)); height = g
            out = mul(out, ramp(g, .36, 1.45)); out = mul(out, ramp(nz(pos, 1.7, 5), .66, 1.2))
        elif pat == 'straw':
            g = nz(uv, 3, 5, (14, 1.0, 1)); height = g
            out = mul(out, ramp(g, .28, 1.6)); out = mul(out, ramp(nz(pos, 1.2, 5), .6, 1.2))
        elif pat == 'cloth':
            folds = nz(pos, 9, 4, (1.5, 1.5, .38)); wv = N.new('ShaderNodeTexWave'); L.new(uv, wv.inputs['Vector']); wv.inputs['Scale'].default_value = 60; wv.inputs['Distortion'].default_value = 2
            out = mul(out, ramp(folds, .42, 1.35)); out = mul(out, ramp(nz(pos, 3, 6), .60, 1.18)); out = mul(out, ramp(wv.outputs[0], .90, 1.05, 0, 1)); height = folds
        elif pat == 'mail':
            vo = N.new('ShaderNodeTexVoronoi'); L.new(pos, vo.inputs['Vector']); vo.inputs['Scale'].default_value = 62; height = ramp(vo.outputs[0], 1.25, .25, .15, .6); out = mul(out, height); out = mul(out, ramp(nz(pos, 6, 4), .6, 1.15))
        elif pat == 'terrain':
            mk = N.new('ShaderNodeAttribute'); mk.attribute_name = 'Mask'; sp = N.new('ShaderNodeSeparateColor'); L.new(mk.outputs['Color'], sp.inputs[0])
            geo = N.new('ShaderNodeNewGeometry'); wpos = geo.outputs['Position']; nx = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], nx.inputs[0])
            def cmix(f, a, b):
                m_ = N.new('ShaderNodeMix'); m_.data_type = 'RGBA'; L.new(f, m_.inputs[0]); c_ = [i for i in m_.inputs if i.type == 'RGBA']
                for q, v in zip(c_, (a, b)):
                    if isinstance(v, tuple): q.default_value = (*v, 1)
                    else: L.new(v, q)
                return next(o for o in m_.outputs if o.type == 'RGBA')
            def edge(sock, n_scale, lo, hi, amt=.55):
                a_ = N.new('ShaderNodeMath'); a_.operation = 'MULTIPLY_ADD'; L.new(nz(wpos, n_scale, 7), a_.inputs[0]); a_.inputs[1].default_value = amt; L.new(sock, a_.inputs[2]); return ramp(a_.outputs[0], 0.0, 1.0, lo, hi)
            fine_, mid, big = nz(wpos, 26, 6), nz(wpos, 3.2, 7), nz(wpos, .30, 6)
            LC = LANDS[LAND[0]]; gr = cmix(ramp(big, 0.0, 1.0, .30, .72), LC[0], LC[1]); gr = cmix(ramp(mid, 0.0, .60, .58, .74), gr, LC[2]); gr = cmix(ramp(nz(wpos, .11, 4), 0.0, .75, .52, .70), gr, LC[3]); gr = cmix(ramp(nz(wpos, .75, 6), 0.0, .85, .55, .72), gr, LC[4]); gr = mul(gr, ramp(nz(wpos, 9, 6), .55, 1.35)); gr = mul(gr, ramp(nz(wpos, 38, 3, (1, 1, .3)), .50, 1.55, .32, .68))
            pv = N.new('ShaderNodeTexVoronoi'); pv.inputs['Scale'].default_value = 7.5; L.new(wpos, pv.inputs['Vector']); pc = N.new('ShaderNodeSeparateColor'); L.new(pv.outputs['Color'], pc.inputs[0])
            di = cmix(ramp(nz(wpos, .42, 9), 0.0, 1.0, .36, .64), (.072, .048, .029), (.178, .128, .078)); di = cmix(ramp(nz(wpos, .17, 5), 0.0, .7, .50, .68), di, (.215, .165, .105)); di = cmix(ramp(nz(wpos, 1.5, 9), 0.0, .75, .56, .70), di, (.050, .034, .021)); di = mul(di, ramp(nz(wpos, 14, 7), .60, 1.40))
            di = mul(di, LC[5]); pick = N.new('ShaderNodeMath'); pick.operation = 'MULTIPLY'; L.new(ramp(pc.outputs[0], 0.0, 1.0, .80, .84), pick.inputs[0]); L.new(ramp(pv.outputs[0], 1.0, 0.0, .20, .30), pick.inputs[1]); di = cmix(pick.outputs[0], di, cmix(pc.outputs[1], (.130, .118, .100), (.330, .300, .255)))
            ro = cmix(ramp(mid, 0.0, 1.0, .35, .66), (.105, .098, .085), (.285, .262, .220)); sa = cmix(ramp(mid, 0.0, 1.0, .3, .7), (.34, .270, .170), (.50, .415, .280))
            vc = N.new('ShaderNodeTexVoronoi'); vc.feature = 'DISTANCE_TO_EDGE'; vc.inputs['Scale'].default_value = 3.0; L.new(wpos, vc.inputs['Vector']); vd = N.new('ShaderNodeTexVoronoi'); vd.inputs['Scale'].default_value = 3.0; L.new(wpos, vd.inputs['Vector'])
            joint = ramp(vc.outputs[0], 0.0, 1.0, .015, .09); tone = N.new('ShaderNodeSeparateColor'); L.new(vd.outputs['Color'], tone.inputs[0]); co = cmix(joint, (.055, .046, .034), mul(cmix(tone.outputs[0], (.165, .150, .128), (.305, .268, .212)), ramp(mid, .7, 1.2)))
            cobm = edge(sp.outputs[2], 5, .62, .72)
            out = cmix(edge(sp.outputs[0], 1.1, .54, .80, .62), gr, di); out = cmix(edge(sp.outputs[1], 2.2, .60, .84), out, sa); out = cmix(cobm, out, co)
            sl = N.new('ShaderNodeMath'); sl.operation = 'MULTIPLY_ADD'; L.new(nz(wpos, 2.4, 6), sl.inputs[0]); sl.inputs[1].default_value = .32; L.new(nx.outputs[2], sl.inputs[2])
            strata = nz(wpos, 1.6, 7, (.45, .45, 3.2)); ro = mul(mul(ro, LC[6]), ramp(strata, .42, 1.3)); out = cmix(ramp(sl.outputs[0], 1.0, 0.0, .78, .94), out, ro)
            out = mul(out, ramp(fine_, .62, 1.32)); out = mul(out, tint.outputs['Color']); height = mul(cmix(cobm, fine_, joint), ramp(strata, .5, 1))
        elif pat == 'ground':
            g = nz(pos, .55, 8); out = mul(out, ramp(g, .62, 1.3)); out = mul(out, ramp(nz(pos, 9, 4), .72, 1.22)); height = nz(pos, 7, 4)
        elif pat in ('water', 'wake'):  # Mask: R shallowness, G foam
            mk = N.new('ShaderNodeAttribute'); mk.attribute_name = 'Mask'; sp = N.new('ShaderNodeSeparateColor'); L.new(mk.outputs['Color'], sp.inputs[0]); wp = N.new('ShaderNodeNewGeometry').outputs['Position']
            def mth(op, a, b_=0.0, c_=0.0):
                m_ = N.new('ShaderNodeMath'); m_.operation = op
                for q, v in zip(m_.inputs, (a, b_, c_)):
                    if isinstance(v, (int, float)): q.default_value = v
                    else: L.new(v, q)
                return m_.outputs[0]
            warp = N.new('ShaderNodeVectorMath'); warp.operation = 'ADD'; L.new(wp, warp.inputs[0]); wn = N.new('ShaderNodeTexNoise'); L.new(wp, wn.inputs['Vector']); wn.inputs['Scale'].default_value = 1.3; wn.inputs['Detail'].default_value = 4; ws = N.new('ShaderNodeVectorMath'); ws.operation = 'SCALE'; L.new(wn.outputs['Color'], ws.inputs[0]); ws.inputs['Scale'].default_value = .9; L.new(ws.outputs[0], warp.inputs[1])
            def cell(sc_): vo = N.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = sc_; L.new(warp.outputs[0], vo.inputs['Vector']); return vo.outputs[0]
            lace = mth('ADD', mth('MULTIPLY', cell(3.2), 1.5), mth('MULTIPLY', cell(9.0), 1.0)); fine_ = nz(wp, 3.5, 8)
            fo = ramp(mth('SUBTRACT', mth('SUBTRACT', sp.outputs[1], lace), mth('MULTIPLY', mth('SUBTRACT', fine_, .35), 1.15)), 0.0, 1.0, .02, .30)
            if pat == 'wake': L.new(mth('MULTIPLY', fo, .9), bs.inputs['Alpha'])
            else:
                def cmix(f, a, b_):
                    m_ = N.new('ShaderNodeMix'); m_.data_type = 'RGBA'; L.new(f, m_.inputs[0]); c_ = [i for i in m_.inputs if i.type == 'RGBA']
                    for q, v in zip(c_, (a, b_)):
                        if isinstance(v, tuple): q.default_value = (*v, 1)
                        else: L.new(v, q)
                    return next(o for o in m_.outputs if o.type == 'RGBA')
                shal = sp.outputs[0]; big = nz(wp, .13, 4)
                out = cmix(ramp(shal, 0.0, 1.0, .05, .95), cmix(ramp(big, 0.0, 1.0, .35, .7), (.0038, .0165, .0225), (.0100, .0330, .0360)), (.052, .098, .070)); out = cmix(fo, out, (.72, .77, .77))
                L.new(mth('MAXIMUM', mth('SUBTRACT', 1.0, mth('MULTIPLY', mth('POWER', shal, 1.25), .90)), fo), bs.inputs['Alpha']); L.new(ramp(fo, .055, .75), bs.inputs['Roughness']); bs.inputs['Specular IOR Level'].default_value = .5; bs.inputs['IOR'].default_value = 1.333
                height = mth('ADD', mth('MULTIPLY', nz(wp, 1.7, 5, (1, 2.1, 1)), 1.0), mth('ADD', mth('MULTIPLY', nz(wp, 6.5, 5, (1, 1.8, 1)), .32), mth('MULTIPLY', fo, .10)))
        else:
            g = nz(pos, sc, 5); out = mul(out, ramp(g, .70, 1.22)); height = g
    if name in WEATHER:  # streaks, crevice dirt and moss (AO node works in both render engines)
        geo = N.new('ShaderNodeNewGeometry'); tc = N.new('ShaderNodeTexCoord').outputs['Object']
        def fine(scale, stretch):
            mp = N.new('ShaderNodeMapping'); L.new(tc, mp.inputs[0]); mp.inputs['Scale'].default_value = stretch
            n = N.new('ShaderNodeTexNoise'); L.new(mp.outputs[0], n.inputs['Vector']); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 6; return n.outputs[0]
        out = mul(out, ramp(fine(2.2, (2.2, 2.2, .28)), (.50, .44, .38), (1.12, 1.1, 1.06), .34, .56), .8)
        if pat == 'cloth' or name in ('leather', 'darkleather'):  # wear on clothes: sun-faded shoulders, sweat and road mud around the feet
            sz = N.new('ShaderNodeSeparateXYZ'); L.new(tc, sz.inputs[0]); hz = N.new('ShaderNodeMath'); hz.operation = 'MULTIPLY_ADD'; L.new(fine(9, (1, 1, .5)), hz.inputs[0]); hz.inputs[1].default_value = -.55; L.new(sz.outputs[2], hz.inputs[2]); out = mul(out, ramp(hz.outputs[0], (.44, .34, .25), 1.0, -.22, .24)); out = mul(out, ramp(fine(13, (1, 1, 1)), .66, 1.22, .34, .64))
        ao = N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .55 if name in MOSSY | {'plaster', 'pale', 'chalk', 'log', 'lacquer', 'adobe', 'timber', 'wood', 'plank', 'slate', 'cobble'} else .10; ao.samples = 4
        out = mul(out, ramp(ao.outputs['AO'], (.30, .22, .16), 1.0, .15, .85))
        if name in MOSSY:
            sx = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], sx.inputs[0]); m1 = N.new('ShaderNodeMath'); m1.operation = 'MULTIPLY_ADD'
            L.new(sx.outputs[2], m1.inputs[0]); m1.inputs[1].default_value = .16; L.new(fine(1.5, (1, 1, 1)), m1.inputs[2])
            mk = ramp(m1.outputs[0], 0.0, .62, .63, .78); mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(mk, mx.inputs[0]); cs = [i for i in mx.inputs if i.type == 'RGBA']; L.new(out, cs[0]); cs[1].default_value = (.075, .082, .030, 1)
            out = next(o for o in mx.outputs if o.type == 'RGBA')
    if name in ('stone', 'stone2', 'cut', 'cut2', 'plaster', 'pale', 'chalk', 'log', 'adobe', 'timber', 'wood', 'plank', 'tile', 'slate', 'thatch', 'cobble'):  # age: big stains, soot runs, bleached patches, mud splashed up from the ground
        wp = N.new('ShaderNodeNewGeometry').outputs['Position']; roof = name in ('tile', 'slate', 'thatch')
        def wn(scale, stretch, detail=6):
            mp = N.new('ShaderNodeMapping'); L.new(wp, mp.inputs[0]); mp.inputs['Scale'].default_value = stretch
            n = N.new('ShaderNodeTexNoise'); L.new(mp.outputs[0], n.inputs['Vector']); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; return n.outputs[0]
        out = mul(out, ramp(wn(.55, (1, 1, 1)), (.52, .48, .44), (1.22, 1.18, 1.10), .36, .62), .9)
        out = mul(out, ramp(wn(3.4, (1, 1, .10) if not roof else (1, 1, .45), 8), (.34, .30, .27), 1.0, .36, .50), .75)
        out = mul(out, ramp(wn(16, (1, 1, 1), 3), .74, 1.26, .34, .66))
        sz = N.new('ShaderNodeSeparateXYZ'); L.new(wp, sz.inputs[0]); hi = N.new('ShaderNodeMath'); hi.operation = 'MULTIPLY_ADD'; L.new(wn(1.6, (1, 1, .6)), hi.inputs[0]); hi.inputs[1].default_value = -1.5; L.new(sz.outputs[2], hi.inputs[2])
        if not roof and name != 'cobble': out = mul(out, ramp(hi.outputs[0], (.36, .28, .20), 1.0, 0, .55))
    if name in ('leaf', 'leaf2', 'pine', 'pink', 'blossom', 'wheat', 'team', 'linen', 'canvas', 'white'):
        for k in ('Subsurface Weight',):  # light bleeding through thin cloth and leaves
            if k in bs.inputs: bs.inputs[k].default_value = .12; bs.inputs['Subsurface Radius'].default_value = (.12, .12, .06)
    if name in ('skin', 'skin2', 'lip', 'lip2'):
        bs.inputs['Subsurface Weight'].default_value = .22; bs.inputs['Subsurface Radius'].default_value = (.035, .012, .007); bs.inputs['Specular IOR Level'].default_value = .38; bs.inputs['Roughness'].default_value = .48; tc = N.new('ShaderNodeTexCoord').outputs['Object']; n1 = N.new('ShaderNodeTexNoise'); L.new(tc, n1.inputs['Vector']); n1.inputs['Scale'].default_value = 220; n1.inputs['Detail'].default_value = 3; height = n1.outputs[0]
    if name in ('horse', 'horse2', 'horse3', 'camel'): bs.inputs['Roughness'].default_value = .40; bs.inputs['Specular IOR Level'].default_value = .35
    if name in ('hair', 'darkhair', 'hair2', 'greyhair', 'horsehair'): bs.inputs['Roughness'].default_value = .42; bs.inputs['Specular IOR Level'].default_value = .4
    if height is not None:
        bp = N.new('ShaderNodeBump'); L.new(height, bp.inputs['Height'])
        bp.inputs['Strength'].default_value = {'brick': 1.0, 'cobble': 1.0, 'grain': .6, 'straw': 1.0, 'water': .55, 'ground': .6, 'cloth': .55, 'mail': .9, 'terrain': .8}.get(pat, .3)
        bp.inputs['Distance'].default_value = .16 if pat == 'water' else .0006 if name in ('skin', 'skin2', 'lip', 'lip2') else .05
        L.new(bp.outputs[0], bs.inputs['Normal'])
    L.new(out, bs.inputs['Base Color'])
    if name in ('smoke', 'smokewhite', 'fire', 'foam'):  # soft edges instead of solid balls
        lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .35; tc = N.new('ShaderNodeTexCoord').outputs['Object']; n_ = N.new('ShaderNodeTexNoise'); L.new(tc, n_.inputs['Vector']); n_.inputs['Scale'].default_value = 7 if name == 'foam' else 3.2; n_.inputs['Detail'].default_value = 5
        a1 = N.new('ShaderNodeMapRange'); L.new(lw.outputs['Facing'], a1.inputs[0]); a1.inputs[1].default_value, a1.inputs[2].default_value, a1.inputs[3].default_value, a1.inputs[4].default_value = .1, .85, {'fire': .95, 'foam': 1.0}.get(name, .5), 0
        a2 = N.new('ShaderNodeMapRange'); L.new(n_.outputs[0], a2.inputs[0]); a2.inputs[1].default_value, a2.inputs[2].default_value = .36, .62; a3 = N.new('ShaderNodeMath'); a3.operation = 'MULTIPLY'; L.new((a1 if name != 'foam' else a2).outputs[0], a3.inputs[0]); L.new(a2.outputs[0], a3.inputs[1]); L.new(a3.outputs[0], bs.inputs['Alpha'])
    if pat == 'emit':
        L.new(out, bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value = sc
    return m


def _rot(r):
    if r is None: return Matrix.Identity(4)
    if isinstance(r, Matrix): return r.to_4x4()
    return Euler([D(a) for a in r]).to_matrix().to_4x4()


def lerp(a, b, t): return a + (b - a) * t


# ------------------------------------------------------------------- builder
class B:
    def __init__(s, seed=1):
        s.r = random.Random(seed)
        s.v, s.w, s.f, s.fm, s.ft, s.fu, s.fs = [], [], [], [], [], [], []
        s.M = Matrix.Identity(4); s._bone = None; s.ao = True; s.mask = {}

    # -- context
    @contextmanager
    def at(s, loc=(0, 0, 0), rot=None, scale=1):
        old = s.M
        sc = Matrix.Diagonal((scale, scale, scale, 1)) if not isinstance(scale, (tuple, list)) else Matrix.Diagonal((*scale, 1))
        s.M = old @ Matrix.Translation(loc) @ _rot(rot if not isinstance(rot, (int, float)) else (0, 0, rot)) @ sc
        yield s
        s.M = old

    @contextmanager
    def bone(s, name):
        old = s._bone; s._bone = name
        yield s
        s._bone = old

    def add(s, vs, fs, mat, uv=None, smooth=False, jit=.10, tint=None, tints=None, wf=None):
        o = len(s.v)
        vs = [Vector(p) for p in vs]
        s.v += [s.M @ p for p in vs]
        if wf: s.w += [wf(p) for p in vs]
        else: s.w += [s._bone] * len(vs)
        g = tint if tint is not None else 1 + s.r.uniform(-jit, jit)
        flip = s.M.determinant() < 0
        for i, f in enumerate(fs):
            if uv: u = uv[i]
            else:
                n = (vs[f[1]] - vs[f[0]]).cross(vs[f[2]] - vs[f[0]])
                a = max(range(3), key=lambda k: abs(n[k]))
                ij = [(1, 2), (0, 2), (0, 1)][a]
                u = [(vs[k][ij[0]], vs[k][ij[1]]) for k in f]
            f2 = [o + k for k in f]
            if flip: f2.reverse(); u = list(u)[::-1]
            s.f.append(f2); s.fu.append(u); s.fm.append(mat); s.fs.append(smooth)
            s.ft.append(tints[i] if tints else g)
        return range(o, len(s.v))

    # -- primitives
    def box(s, p, size, mat, rot=None, ch=None, taper=1, taper_y=None, jit=.10, center=False):
        """p is the bottom centre (or centre), size xyz, ch chamfer."""
        x, y, z = [a / 2 for a in size]
        ty = taper if taper_y is None else taper_y
        if ch is None: ch = min(.025, min(size) * .16)
        if mat in ('stone', 'stone2') and size[2] >= .35 and max(size[:2]) > 1.1 and min(size[:2]) > .3 and rot is None and taper == 1 and not center and not getattr(s, 'plain', False): s.masonry(p, size, mat)
        c = min(ch, min(x, y, z) * .8)
        vs, idx = [], {}
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    kx, ky = (taper, ty) if sz > 0 else (1, 1)
                    for ax in range(3):
                        q = [sx * (x - (c if ax != 0 else 0)), sy * (y - (c if ax != 1 else 0)), sz * (z - (c if ax != 2 else 0))]
                        q[0] *= kx; q[1] *= ky
                        idx[sx, sy, sz, ax] = len(vs); vs.append(q)
        I = idx; F = []
        for sg in (-1, 1):
            F.append([I[sg, a, b, 0] for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))][::sg])
            F.append([I[a, sg, b, 1] for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1))][::sg])
            F.append([I[a, b, sg, 2] for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))][::sg])
        for a in (-1, 1):
            for b in (-1, 1):
                k = a * b
                F.append([I[a, b, -1, 0], I[a, b, -1, 1], I[a, b, 1, 1], I[a, b, 1, 0]][::k])
                F.append([I[a, -1, b, 2], I[a, -1, b, 0], I[a, 1, b, 0], I[a, 1, b, 2]][::k])
                F.append([I[-1, a, b, 1], I[-1, a, b, 2], I[1, a, b, 2], I[1, a, b, 1]][::k])
                for d in (-1, 1):
                    F.append([I[a, b, d, 0], I[a, b, d, 1], I[a, b, d, 2]][::k * d])
        long = max(range(3), key=lambda k: size[k])
        uv = []
        off = s.r.uniform(0, 9) if mat not in ('stone', 'stone2') else 0
        for f in F:
            n = (Vector(vs[f[1]]) - Vector(vs[f[0]])).cross(Vector(vs[f[2]]) - Vector(vs[f[0]]))
            a = max(range(3), key=lambda k: abs(n[k]))
            i, j = [(1, 2), (0, 2), (0, 1)][a]
            if mat not in ('stone', 'stone2') and j == long: i, j = j, i
            uv.append([(vs[k][i] + off, vs[k][j] + z + off) for k in f])
        with s.at((p[0], p[1], p[2])):
            with s.at((0, 0, 0), rot):
                with s.at((0, 0, 0 if center else z)):
                    return s.add(vs, F, mat, uv, jit=jit)

    def masonry(s, p, size, mat):
        """Individually raised stones and corner quoins over a block wall."""
        X, Y, Z = size
        for k in range(4):
            L, off = (X, Y / 2) if k % 2 == 0 else (Y, X / 2)
            with s.at(p, k * 90):
                for _ in range(min(150, int(L * Z * 3.2))):
                    w, h = s.r.uniform(.20, .46), s.r.choice((.13, .17, .21)); z = s.r.randrange(max(1, int((Z - h) / .19) + 1)) * .19; x = s.r.uniform(-L / 2 + w / 2 + .1, L / 2 - w / 2 - .1) if L > w + .25 else 0
                    if z + h > Z: continue
                    s.box((x, -off + .02, z), (w, .04 + s.r.uniform(.03, .07), h), s.r.choice((mat, mat, 'cut2', 'cut', 'stone2')), ch=.014, jit=.24)
                if Z > .9:
                    for i in range(int(Z / .27)): w = .44 if (i + k) % 2 else .26; s.box((-L / 2 + w / 2 - .035, -off + .05, i * .27), (w, .17, .255), 'cut', ch=.018, jit=.18)

    def beam(s, a, b, w, mat, h=None, ch=None, jit=.12):
        a, b = Vector(a), Vector(b); d = b - a; L = d.length
        if L < 1e-5: return
        q = d.to_track_quat('X', 'Z').to_matrix()
        s.box((a + b) / 2, (L, w, h or w), mat, rot=q, ch=ch, center=True, jit=jit)

    def tube(s, pts, rad, mat, seg=8, cap=True, smooth=True, wf=None, sx=1, sy=1, jit=.08, up=None):
        """Generalised cylinder through pts; rad number or list."""
        pts = [Vector(p) for p in pts]; n = len(pts)
        if not isinstance(rad, (list, tuple)): rad = [rad] * n
        vs, fs, uv = [], [], []
        t0 = (pts[-1] - pts[0]).normalized()
        ref = Vector(up) if up else (Vector((0, 1, 0)) if abs(t0.y) < .9 else Vector((1, 0, 0)))
        ln = 0; lens = []
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
            a = ref.cross(t).normalized(); b = t.cross(a)
            if i: ln += (p - pts[i - 1]).length
            lens.append(ln)
            for k in range(seg):
                c = TAU * (k + .5) / seg
                vs.append(p + a * math.cos(c) * rad[i] * sx + b * math.sin(c) * rad[i] * sy)
        R = max(rad)
        for i in range(n - 1):
            for k in range(seg):
                k2 = (k + 1) % seg
                fs.append([i * seg + k, i * seg + k2, (i + 1) * seg + k2, (i + 1) * seg + k])
                u0, u1 = TAU * R * k / seg, TAU * R * (k + 1) / seg
                if mat in ('timber', 'wood', 'plank', 'fresh', 'bark'):
                    uv.append([(lens[i], u0), (lens[i], u1), (lens[i + 1], u1), (lens[i + 1], u0)])
                else: uv.append([(u0, lens[i]), (u1, lens[i]), (u1, lens[i + 1]), (u0, lens[i + 1])])
        r1 = s.add(vs, fs, mat, uv, smooth, jit, wf=wf)
        if cap:
            for i, rev in ((0, True), (n - 1, False)):
                if rad[i] > 1e-3:
                    ring = vs[i * seg:(i + 1) * seg]
                    s.add(ring, [list(range(seg))[::-1] if rev else list(range(seg))], 'cutwood' if mat == 'bark' else mat, jit=jit, wf=wf)
        return r1

    def rod(s, a, b, r, mat, r2=None, seg=8, smooth=True, cap=True):
        return s.tube([a, b], [r, r if r2 is None else r2], mat, seg, cap, smooth)

    def cyl(s, p, r, h, mat, r2=None, seg=16, smooth=True, cap=True):
        return s.rod(p, (p[0], p[1], p[2] + h), r, mat, r2, seg, smooth, cap)

    def lathe(s, p, prof, mat, seg=16, sx=1, sy=1, smooth=True, wf=None, jit=.08, rot=None):
        with s.at(p, rot):
            return s.tube([(0, 0, z) for r, z in prof], [max(r, .0005) for r, z in prof], mat, seg, True, smooth, wf, sx, sy, jit, up=(0, 1, 0)) if all(prof[i][1] < prof[i + 1][1] for i in range(len(prof) - 1)) else s._lathe2(prof, mat, seg, sx, sy, smooth, wf, jit)

    def _lathe2(s, prof, mat, seg, sx, sy, smooth, wf, jit):
        vs, fs = [], []
        for r, z in prof:
            for k in range(seg):
                c = TAU * k / seg; vs.append((math.cos(c) * r * sx, math.sin(c) * r * sy, z))
        for i in range(len(prof) - 1):
            for k in range(seg):
                k2 = (k + 1) % seg; fs.append([i * seg + k, i * seg + k2, (i + 1) * seg + k2, (i + 1) * seg + k])
        return s.add(vs, fs, mat, smooth=smooth, jit=jit, wf=wf)

    def ball(s, c, r, mat, seg=12, rings=8, rot=None, z0=-1, z1=1, wf=None, jit=.06):
        """Ellipsoid; z0..z1 trims it (in unit sphere height)."""
        if not isinstance(r, (tuple, list)): r = (r, r, r)
        a0, a1 = math.asin(max(-1, z0)), math.asin(min(1, z1))
        prof = [(math.cos(lerp(a0, a1, i / rings)), math.sin(lerp(a0, a1, i / rings))) for i in range(rings + 1)]
        with s.at(c, rot, r):
            return s._lathe2([(max(a, .001), z) for a, z in prof], mat, seg, 1, 1, True, wf, jit)

    def prism(s, pts, depth, mat, p=(0, 0, 0), rot=None, jit=.08):
        """Polygon in XZ (counter-clockwise seen from -Y), extruded along Y and centred."""
        n = len(pts); h = depth / 2
        vs = [(x, -h, z) for x, z in pts] + [(x, h, z) for x, z in pts]
        fs = [list(range(n)), list(range(n, 2 * n))[::-1]] + [[(i + 1) % n, i, n + i, n + (i + 1) % n] for i in range(n)]
        with s.at(p, rot): return s.add(vs, fs, mat, jit=jit)

    def surf(s, fn, nu, nv, mat, smooth=True, wf=None, jit=.05, mats=None):
        """Parametric sheet fn(u,v), u,v in 0..1. mats(i,j) may override material."""
        vs = [fn(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]
        fs = [[j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i] for j in range(nv) for i in range(nu)]
        if not mats: return s.add(vs, fs, mat, smooth=smooth, wf=wf, jit=jit)
        groups = {}
        for k, f in enumerate(fs): groups.setdefault(mats(k % nu, k // nu), []).append(f)
        for m, g in groups.items(): s.add(vs, g, m, smooth=smooth, wf=wf, jit=jit)

    def torus(s, c, R, r, mat, rot=None, seg=20, sec=6, arc=1.0, sq=False):
        vs, fs = [], []
        n = seg if arc >= 1 else seg + 1
        for i in range(n):
            a = TAU * arc * i / seg
            for k in range(sec):
                b = TAU * (k + .5) / sec; rr = r
                vs.append(((R + rr * math.cos(b)) * math.cos(a), (R + rr * math.cos(b)) * math.sin(a), rr * math.sin(b)))
        for i in range(seg):
            for k in range(sec):
                i2, k2 = (i + 1) % n, (k + 1) % sec
                fs.append([i * sec + k, i2 * sec + k, i2 * sec + k2, i * sec + k2])
        with s.at(c, rot): return s.add(vs, fs, mat, smooth=True)

    def blob(s, c, r, mat, amp=.25, freq=1.3, seg=12, rings=8, flat=True, jit=.1):
        if not isinstance(r, (tuple, list)): r = (r, r, r)
        o = Vector([s.r.uniform(0, 99) for _ in range(3)])
        if mat == 'rock': flat = False; seg, rings = (40, 26) if max(r) > .35 else (18, 12)
        vs, fs, ti = [], [], []
        for i in range(rings + 1):
            a = -math.pi / 2 + math.pi * i / rings
            for k in range(seg):
                b = TAU * k / seg
                d = Vector((math.cos(a) * math.cos(b), math.cos(a) * math.sin(b), math.sin(a)))
                q = 1 + amp * noise.noise(d * freq + o) * 1.6
                if mat in ('rock', 'cut', 'cut2'):
                    vd = noise.voronoi(d * freq * 1.15 + o)[0]; q = 1 + amp * .9 * noise.noise(d * freq + o) + amp * 1.5 * (vd[1] - vd[0]) - amp * .55 + .05 * noise.fractal(d * 5 + o, 1.0, 2.0, 4)
                vs.append(Vector((d.x * r[0], d.y * r[1], d.z * r[2])) * q)
        for i in range(rings):
            for k in range(seg):
                k2 = (k + 1) % seg; fs.append([i * seg + k, i * seg + k2, (i + 1) * seg + k2, (i + 1) * seg + k]); ti.append(1 + s.r.uniform(-jit, jit))
        with s.at(c): return s.add(vs, fs, mat, smooth=not flat, tints=ti)

    # -- tiled roofs
    def tiles(s, a, b, c, d, mat, tw=.36, th=.34, lift=.055):
        """Tile the slope whose eave is a->b and ridge is d->c (outward normal = ab x ad)."""
        a, b, c, d = map(Vector, (a, b, c, d))
        L = ((d + c) / 2 - (a + b) / 2).length; rows = max(2, round(L / th))
        nrm = (b - a).cross((d + c) / 2 - (a + b) / 2).normalized()
        s.add([a, b, c, d] if (c - d).length > .01 else [a, b, c], [[0, 1, 2, 3] if (c - d).length > .01 else [0, 1, 2]], mat, tint=.55)
        vs, fs, ti = [], [], []
        for i in range(rows):
            t0, t1 = i / rows, min(1, (i + 1.25) / rows)
            l0, r0, l1, r1 = a.lerp(d, t0), b.lerp(c, t0), a.lerp(d, t1), b.lerp(c, t1)
            n = max(1, round((r0 - l0).length / tw)); sh = .5 / n if i % 2 else 0
            row = 1 + s.r.uniform(-.14, .12)
            for k in range(n + (1 if sh else 0)):
                u0, u1 = max(0, k / n - sh), min(1, (k + 1) / n - sh)
                if u1 - u0 < .02 / n: continue
                g = (u1 - u0) * .05
                j = s.r.uniform(-.012, .02); o = len(vs); li = lift + s.r.uniform(-.02, .028)
                down = (l0 - l1).normalized() * j
                p = [l0.lerp(r0, u0 + g) + down, l0.lerp(r0, u1 - g) + down, l1.lerp(r1, u1 - g), l1.lerp(r1, u0 + g)]
                mid = (p[0] + p[1]) / 2 + down.normalized() * .03 if j else (p[0] + p[1]) / 2
                vs += [p[0] + nrm * li, mid + nrm * (li + .012), p[1] + nrm * li, p[2] + nrm * .008, p[3] + nrm * .008, p[0], p[1]]
                fs += [[o, o + 1, o + 2, o + 3, o + 4], [o + 5, o + 6, o + 2, o + 1, o], [o + 6, o + 3, o + 2], [o + 5, o, o + 4]]
                q = row * (1 + s.r.uniform(-.34, .30)); ti += [q, q * .6, q * .7, q * .7]
        s.add(vs, fs, mat, tints=ti)

    def thatch(s, a, b, c, d, mat='thatch', rows=5, th=.16):
        a, b, c, d = map(Vector, (a, b, c, d))
        nrm = (b - a).cross((d + c) / 2 - (a + b) / 2).normalized()
        for i in range(rows):
            t0, t1 = i / rows, min(1.0, (i + 1.3) / rows)
            l0, r0, l1, r1 = a.lerp(d, t0), b.lerp(c, t0), a.lerp(d, t1), b.lerp(c, t1)
            n = max(2, round((r0 - l0).length / .13)); vs, fs, uv, ti = [], [], [], []
            slope = (l0 - l1).normalized()
            for k in range(n + 1):
                u = k / n; rag = slope * s.r.uniform(-.03, .09)
                vs += [l0.lerp(r0, u) + rag + nrm * (th + s.r.uniform(-.02, .02)), l1.lerp(r1, u) + nrm * th * .35, l0.lerp(r0, u) + rag * .4 - nrm * .02]
            W = (r0 - l0).length; H = (l1 - l0).length
            for k in range(n):
                o = k * 3; g = 1 + s.r.uniform(-.14, .14)
                fs += [[o, o + 3, o + 4, o + 1], [o + 2, o + 5, o + 3, o]]; ti += [g, g * .55]
                u0, u1 = W * k / n, W * (k + 1) / n
                uv += [[(u0, 0), (u1, 0), (u1, H), (u0, H)], [(u0, 0), (u1, 0), (u1, .1), (u0, .1)]]
            s.add(vs, fs, mat, uv, tints=ti)

    def gable(s, w, d, h, z, mat='tile', over=.35, wall='plaster', gables=True, beams=True):
        """Ridge along X. w,d are wall sizes."""
        x, y = w / 2 + over, d / 2 + over
        k = h / (d / 2); ze = z - over * k
        f = s.thatch if mat in ('thatch', 'straw') else s.tiles
        f((-x, -y, ze), (x, -y, ze), (x, 0, z + h), (-x, 0, z + h), mat)
        f((x, y, ze), (-x, y, ze), (-x, 0, z + h), (x, 0, z + h), mat)
        if mat in ('thatch', 'straw'):
            s.tube([(-x - .02, 0, z + h + .06), (0, 0, z + h + .03), (x + .02, 0, z + h + .06)], .17, mat, 8)
            for i in range(int(x * 2 / .6)):
                q = -x + .35 + i * .6; s.beam((q, -.2, z + h - .02), (q, .2, z + h + .16), .05, 'wood'); s.beam((q, .2, z + h - .02), (q, -.2, z + h + .16), .05, 'wood')
        else:
            n = max(2, round(2 * x / .4))
            for i in range(n):
                q = lerp(-x, x, (i + .5) / n); s.rod((q - .21, 0, z + h + .0), (q + .21, 0, z + h + .025), .10, mat, seg=6)
        if gables:
            for sg in (-1, 1):
                s.prism([(-d / 2, 0), (d / 2, 0), (0, h)], .12, wall, (sg * (w / 2 - .06), 0, z), (0, 0, 90))
                if beams and wall == 'plaster':
                    q = sg * (w / 2 + .02)
                    s.beam((q, 0, z), (q, 0, z + h * .95), .13, 'timber')
                    s.beam((q, -d / 2, z + .04), (q, d / 2, z + .04), .16, 'timber')
                    s.beam((q, -d * .24, z + h * .5), (q, d * .24, z + h * .5), .11, 'timber')
                    for t in (-1, 1): s.beam((q, t * d * .27, z), (q, t * d * .1, z + h * .5), .10, 'timber')
        nr = max(3, round(2 * x / .62))
        for i in range(nr):  # rafter tails under both eaves
            q = lerp(-x + .15, x - .15, i / (nr - 1))
            for t in (-1, 1): s.beam((q, t * (y - .05), ze - .07), (q, t * (y - over - .15), ze - .07 + (over + .10) * k), .085, 'timber', h=.12)
        if mat in ('tile', 'slate'):
            for _ in range(int(x * 3)): t = s.r.choice((-1, 1)); e = s.r.random() ** 2 * .8; s.blob((s.r.uniform(-x, x) * .95, t * lerp(y, 0, e), lerp(ze, z + h, e) + .06), (s.r.uniform(.05, .13), s.r.uniform(.05, .10), .035), 'leaf', .5, 5, 7, 5, False)
        for sg in (-1, 1):  # barge boards
            q = sg * (x - .02)
            for t in (-1, 1): s.beam((q, t * y, ze - .02), (q, 0, z + h - .02), .09, 'timber', h=.2)

    def hip(s, w, d, h, z, mat='slate', over=.25, ridge=None):
        x, y = w / 2 + over, d / 2 + over
        rl = max(0, (w - d) / 2) if ridge is None else ridge
        A, Bq, C, Dq = (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z); R0, R1 = (-rl, 0, z + h), (rl, 0, z + h)
        s.tiles(A, Bq, R1, R0, mat); s.tiles(C, Dq, R0, R1, mat); s.tiles(Bq, C, R1, R1, mat); s.tiles(Dq, A, R0, R0, mat)
        for p, q in ((A, R0), (Dq, R0), (Bq, R1), (C, R1)): s.rod(Vector(p) + Vector((0, 0, .05)), Vector(q) + Vector((0, 0, .05)), .07, mat, seg=6)
        if rl: s.rod(R0, R1, .09, mat, seg=6)

    def cone(s, r, h, z, mat='slate', seg=14, flare=.12, flag=True):
        """Witch-hat tower roof."""
        def ring(rr, zz): return [(math.cos(TAU * i / seg) * rr, math.sin(TAU * i / seg) * rr, zz) for i in range(seg + 1)]
        a, b = ring(r * (1 + flare), z), ring(r * .74, z + h * .3); top = (0, 0, z + h)
        for i in range(seg):
            s.tiles(a[i], a[i + 1], b[i + 1], b[i], mat, .3, .3, .045)
            s.tiles(b[i], b[i + 1], top, top, mat, .3, .3, .045)
        s.ball((0, 0, z + h), .11, 'brass', 8, 6)
        s.rod((0, 0, z + h), (0, 0, z + h + (1.3 if flag else .45)), .028, 'brass', seg=6)
        if flag: s.flag((0, 0, z + h + 1.25), .95, .5)

    # -- architecture
    def still(s, draw, faces=0):
        """Draw something new without disturbing the dice, so finished, half-built and broken versions of a model keep matching."""
        st = s.r.getstate(); draw(); s.r.setstate(st); keep = [len(q) for q in (s.v, s.w, s.f, s.fm, s.ft, s.fu, s.fs)]
        if faces: s.surf(lambda u, v: (u, 0, v), 8, faces // 8, 'team')
        for q, n in zip((s.v, s.w, s.f, s.fm, s.ft, s.fu, s.fs), keep): del q[n:]
    def flag(s, p, w, h, mat='team'):
        ph = s.r.uniform(0, 6)
        def fn(u, v):
            tail = (1 - abs(v - .5) * 2) * .22 * max(0, (u - .5) / .5)  # the notch grows along the cloth, so it never folds over itself
            return (p[0] + (u - tail) * w, p[1] + math.sin(u * 6 + ph) * .09 * u * w, p[2] - v * h * (1 - .15 * u) - .1 * u * h)
        s.still(lambda: s.surf(fn, 14, 6, mat), 8 * 2)

    def sigil(s, p, size, mat='white', rot=None, depth=.03):
        k = size; kind = FACTIONS[FACTION]['sigil']
        shapes = {
            'rook': [[(-.32, -.5), (.32, -.5), (.32, -.36), (-.32, -.36)], [(-.2, -.36), (.2, -.36), (.15, .12), (-.15, .12)], [(-.29, .12), (.29, .12), (.29, .28), (-.29, .28)],
                     [(-.29, .28), (-.13, .28), (-.13, .46), (-.29, .46)], [(-.07, .28), (.07, .28), (.07, .46), (-.07, .46)], [(.13, .28), (.29, .28), (.29, .46), (.13, .46)]],
            'eagle': [[(0, -.5), (.16, -.28), (.1, .22), (0, .34), (-.1, .22), (-.16, -.28)], [(.08, .1), (.18, -.18), (.42, -.12), (.5, .4), (.34, .22)], [(-.08, .1), (-.34, .22), (-.5, .4), (-.42, -.12), (-.18, -.18)], [(-.09, .3), (.1, .3), (.2, .4), (.05, .5), (-.08, .46)]],
            'anchor': [[(-.055, -.42), (.055, -.42), (.055, .3), (-.055, .3)], [(-.24, .12), (.24, .12), (.24, .22), (-.24, .22)], [(0, -.5), (.38, -.25), (.42, -.05), (.24, -.2), (0, -.34)], [(0, -.5), (0, -.34), (-.24, -.2), (-.42, -.05), (-.38, -.25)], [(-.12, .3), (.12, .3), (.12, .5), (-.12, .5)]],
        }[kind]
        with s.at(p, rot):
            for sh in shapes: s.prism([(x * k, z * k) for x, z in sh], depth, mat, jit=0)

    def banner(s, p, w, h, rot=0):
        """Hanging wall banner facing -Y of its local frame. p is top centre."""
        with s.at(p, rot):
            s.rod((-w * .62, 0, 0), (w * .62, 0, 0), .035, 'brass', seg=6)
            def fn(u, v):
                z = -v * h - (.16 * h * (1 - abs(u - .5) * 2) if v > .99 else 0)
                return ((u - .5) * w, -.02 - .02 * math.sin(v * 7), z)
            s.surf(fn, 4, 6, 'team')
            for q in (-1, 1): s.box((q * w * .46, -.05, -h), (w * .07, .015, h * .99), 'gold', ch=0)
            s.sigil((0, -.06, -h * .5), min(w * .72, h * .45), 'white')

    def window(s, x, z, w=.6, h=.8, arch=False, shutters=False, glow=False, box=False, frame='timber'):
        """In wall-local frame: wall plane y=0, outward -Y."""
        g = 'glow' if glow else 'glass'
        if arch:
            pts = [(-w / 2, 0), (w / 2, 0), (w / 2, h - w / 2)] + [(math.cos(a) * w / 2, h - w / 2 + math.sin(a) * w / 2 * 1.25) for a in [math.pi * i / 6 for i in range(1, 6)]] + [(-w / 2, h - w / 2)]
            s.prism([(a * 1.3, b * 1.1 - .06) for a, b in pts], .12, 'cut', (x, 0, z)); s.prism(pts, .16, g, (x, -.01, z))
            s.box((x, -.09, z), (.04, .03, h), 'iron', ch=0); s.box((x, -.09, z + h * .45), (w, .03, .04), 'iron', ch=0)
            def lead():
                for i in range(1, 4):
                    q = -w / 2 + w * i / 4
                    if i != 2: s.box((x + q, -.086, z + .02), (.018, .02, h * .93), 'iron', ch=0)
                for i in range(1, 7):
                    if i / 7 * h < h - w * .30: s.box((x, -.086, z + h * i / 7), (w * .97, .02, .018), 'iron', ch=0)
                s.box((x, -.08, z - .15), (w * 1.55, .26, .11), 'cut', ch=.015)
            s.still(lead)
        else:
            s.box((x, 0, z), (w, .10, h), g, ch=0)
            for q in (-1, 1): s.box((x + q * (w / 2 + .03), -.03, z - .05), (.09, .14, h + .1), frame)
            s.box((x, -.04, z - .09), (w + .24, .18, .1), frame); s.box((x, -.03, z + h), (w + .2, .15, .09), frame)
            s.box((x, -.06, z), (.04, .04, h), frame, ch=0); s.box((x, -.06, z + h * .5), (w, .04, .04), frame, ch=0)
        if not arch:  # leaded diamond panes, pegs and sill brackets
            n = max(2, round((w + h) / .17))
            for i in range(1, n):
                t = (w + h) * i / n
                for m in (1, -1): a, c = (max(0, t - h), min(t, h)), (min(t, w), max(0, t - w)); s.beam((x + m * (a[0] - w / 2), -.056, z + a[1]), (x + m * (c[0] - w / 2), -.056, z + c[1]), .011, 'iron', ch=0)
            for q in (-1, 1): s.box((x + q * w * .38, -.09, z - .22), (.07, .12, .13), frame, taper_y=.5); [s.ball((x + q * (w / 2 + .03), -.104, z + zz), .014, 'wood', 5, 4) for zz in (.03, h - .03)]
        if shutters:
            for q in (-1, 1):
                with s.at((x + q * (w * .78 + .06), -.055, z), q * -9): [s.box((-w * .23 + (i + .5) * w * .115, 0, 0), (w * .108, .035, h), 'team', ch=.005) for i in range(4)]; [s.box((0, -.025, h * zz), (w * .46, .022, .07), 'team2') for zz in (.13, .76)]; [s.box((-q * w * .12, -.04, h * zz + .02), (w * .24, .012, .025), 'iron', ch=0) for zz in (.13, .76)]
        if box:
            s.box((x, -.17, z - .26), (w + .1, .24, .18), 'wood')
            for i in range(9): s.ball((x + s.r.uniform(-.5, .5) * w, -.19 + s.r.uniform(-.09, .06), z - .06 + s.r.uniform(-.02, .07)), .07, s.r.choice(['leaf', 'leaf2', 'food', 'pink', 'white']), 6, 4)

    def door(s, x, w=.95, h=1.9, arch=False, z=0, frame='timber', double=False):
        if arch:
            def ap(W, H): return [(-W / 2, 0), (W / 2, 0), (W / 2, H - W / 2)] + [(math.cos(a) * W / 2, H - W / 2 + math.sin(a) * W / 2 * 1.15) for a in [math.pi * i / 8 for i in range(1, 8)]] + [(-W / 2, H - W / 2)]
            n = 11
            for i in range(n):  # voussoirs
                a = math.pi * (i + .5) / n; R = w / 2 + .14
                s.box((x + math.cos(a) * R, -.04, z + h - w / 2 + math.sin(a) * R * 1.1), (.30, .3, math.pi * R / n * .94), 'cut', rot=(0, -math.degrees(a), 0), center=True)
            for q in (-1, 1):
                for k in range(int((h - w / 2) / .32)): s.box((x + q * (w / 2 + .14), -.04, z + k * .32), (.3 + .1 * (k % 2), .3, .3), 'cut')
            s.prism(ap(w, h), .2, 'wood', (x, 0, z))
        else:
            s.box((x, 0, z), (w, .14, h), 'wood', ch=0)
            for q in (-1, 1): s.box((x + q * (w / 2 + .05), -.04, z), (.14, .2, h + .06), frame)
            s.box((x, -.04, z + h), (w + .3, .22, .15), frame)
        for i in range(1, int(w / .2)): s.box((x - w / 2 + i * w / int(w / .2), -.105 if arch else -.075, z), (.018, .015, h * (.72 if arch else .98)), 'darkleather', ch=0)
        for q in (.25, .68): s.box((x, -.11 if arch else -.085, z + h * q), (w * .9, .03, .07), 'iron', ch=0)
        s.torus((x + w * .32, -.15, z + h * .43), .055, .012, 'iron', (90, 0, 0), 12, 4); s.ball((x + w * .32, -.13, z + h * .43 + .055), .022, 'iron', 6, 4)
        if w >= 1.4:  # studs only on gates and grand doors
            for q in (.25, .68): [s.ball((x + w * (i / 6 - .5) * .82, -.135 if arch else -.105, z + h * q + .035), .014, 'iron', 5, 4) for i in range(7)]
        s.box((x, -.30, z - .06), (w + .5, .42, .12), 'cut2', ch=.03); s.box((x + w * .5 + .42, -.10, z + h * .70), (.03, .22, .03), 'iron'); s.box((x + w * .5 + .42, -.22, z + h * .70 - .24), (.12, .12, .19), 'glow', ch=.02); s.box((x + w * .5 + .42, -.22, z + h * .70 - .05), (.17, .17, .035), 'iron')

    def frame_walls(s, w, d, h, z=0, base=.5, studs=True, wall='plaster', base_mat='stone2', skip=()):
        """Half-timbered storey."""
        if base: s.box((0, 0, z), (w + .12, d + .12, base), base_mat, ch=.04)
        s.box((0, 0, z + base * .9), (w, d, h - base * .9), wall, ch=0)
        for k, (L, off) in enumerate(((w, d / 2), (d, w / 2), (w, d / 2), (d, w / 2))):
            if k in skip: continue
            with s.at((0, 0, z), k * 90):
                y = -off - .01; b = base
                for q in (-1, 1): s.box((q * (L / 2 - .05), y + .03, b), (.19, .19, h - b), 'timber')
                s.box((0, y, b - .02), (L + .06, .15, .16), 'timber'); s.box((0, y, h - .15), (L + .06, .17, .17), 'timber')
                if h - b > 1.6: s.box((0, y + .01, b + (h - b) * .52), (L, .12, .11), 'timber')
                if base and k in (1, 3) and s.r.random() < .55:
                    with s.at((s.r.choice((-1, 1)) * L * .33, y, 0)): s.ivy(min(1.5, L * .4), h * s.r.uniform(.6, .95), .08)
                if studs:
                    n = max(2, round(L / 1.3))
                    for i in range(1, n): s.box((-L / 2 + L * i / n, y + .01, b), (.12, .12, h - b), 'timber')
                    for q in (-1, 1): s.beam((q * (L / 2 - .1), y + .01, b + (h - b) * .5), (q * (L / 2 - L / n + .05), y + .01, b + .1), .09, 'timber')

    def ivy(s, w, h, off=.03):
        """Climbing ivy on the local wall plane (outward -Y), rooted at x = 0."""
        vs, fs, ti = [], [], []; sd = s.r.uniform(0, 50)
        for _ in range(int(w * h * 420)):
            z = h * s.r.random() ** 1.3; x = s.r.gauss(0, w * .30) * (1.05 - .5 * z / h)
            if noise.noise(Vector((x * 2.4 + sd, z * 2.0, 0))) < -.12 + .35 * z / h: continue
            a, k, t = s.r.uniform(0, TAU), s.r.uniform(.035, .07), s.r.uniform(-.03, .03); o = len(vs); c, q = math.cos(a) * k, math.sin(a) * k; y = -off - s.r.uniform(0, .07); vs += [(x - c, y + t, z - q), (x + q, y - t, z - c), (x + c, y - t - .02, z + q), (x - q, y + t, z + c)]; fs.append([o, o + 1, o + 2, o + 3]); ti.append(s.r.uniform(.55, 1.3))
        if fs: s.add(vs, fs, 'leaf', tints=ti)

    def wall_frame(s, k, off, z=0):
        """Context for side k (0 front -Y, 1 right +X, 2 back, 3 left) at distance off."""
        a = k * 90
        return s.at((math.sin(D(a)) * off, -math.cos(D(a)) * off, z), a)

    def chimney(s, x, y, z, h, w=.6, smoke=False):
        s.box((x, y, z), (w, w, h), 'stone2', taper=.9); s.box((x, y, z + h), (w * 1.12, w * 1.12, .16), 'cut2'); s.cyl((x, y, z + h + .14), w * .24, .24, 'tile', w * .2, 8)
        if smoke: s.smoke((x, y, z + h + .5))

    def smoke(s, p, k=1.0, mat='smokewhite'):
        for i in range(15):
            t = i / 14; s.blob((p[0] + t * 1.0 * k + s.r.uniform(-.14, .14) * k * (1 + t), p[1] + t * .3 * k + s.r.uniform(-.14, .14) * k * (1 + t), p[2] + t * 2.3 * k), (.16 + t * .42) * k * s.r.uniform(.8, 1.2), mat, .3, 1.5, 10, 7, False)

    def merlons(s, w, d, z, mat='cut', mw=.55, mh=.6, t=.35, sides=(0, 1, 2, 3)):
        for k in sides:
            L, off = ((w, d / 2) if k % 2 == 0 else (d, w / 2)); n = max(2, round(L / (mw * 1.85)))
            L -= .04 * (k % 2)  # the ends stop short of the crossing wall: two faces in one plane came out black
            with s.wall_frame(k, off - .009 * (k % 2), z + .013 * (k % 2)):
                s.box((0, t / 2, 0), (L, t, .22), mat)
                for i in range(n):
                    x = -L / 2 + mw / 2 + (L - mw) * i / (n - 1)
                    s.box((x, t / 2, .2), (mw, t, mh), mat); s.box((x, t / 2, .2 + mh), (mw + .08, t + .08, .09), mat)

    def corbels(s, w, d, z, mat='cut'):
        for k in range(4):
            L, off = ((w, d / 2) if k % 2 == 0 else (d, w / 2)); n = max(2, round(L / .55))
            with s.wall_frame(k, off, z):
                for i in range(n): s.box((-L / 2 + .1 + (L - .2) * i / (n - 1), -.1, 0), (.2, .32, .32), mat, taper_y=1.4)

    def tower(s, r, h, mat='stone', roof='slate', top=True, flag=True, rh=None, slits=True, seg=18):
        s.lathe((0, 0, 0), [(r * 1.2, 0), (r * 1.17, .35), (r * 1.03, 1.0), (r, 1.3), (r * .97, h)], mat, seg, smooth=False)
        for _ in range(int(TAU * r * h * 2.6)):
            z = 1.25 + s.r.randrange(max(1, int((h - 1.7) / .2))) * .2; w = s.r.uniform(.2, .42)
            with s.at((0, 0, z), s.r.uniform(0, 360)): s.box((0, -r * lerp(1.0, .97, z / h) * math.cos(math.pi / seg) + .015, 0), (w, .05 + s.r.uniform(.03, .06), s.r.choice((.14, .18))), s.r.choice((mat, 'cut2', 'cut', 'stone2')), ch=.014, jit=.24)
        for i in range(int(TAU * r * 1.15 / .42)):
            with s.at((0, 0, 0), i * 360 / int(TAU * r * 1.15 / .42)): [s.box((s.r.uniform(-.03, .03), -r * (1.185 - .02 * q), q * .2), (.38, .14, .19), 'cut2' if (i + q) % 3 else 'cut', ch=.02, jit=.2) for q in range(2)]
        if slits:
            for i in range(4):
                with s.at((0, 0, h * (.38 + .28 * (i % 2))), i * 90 + 45):
                    s.box((0, -r * .985, 0), (.16, .12, .8), 'eye', ch=0); s.box((0, -r * .99, -.1), (.4, .1, .1), 'cut'); s.box((0, -r * .99, .8), (.4, .1, .1), 'cut')
        if top:
            for i in range(seg):
                with s.at((0, 0, h - .35), i * 360 / seg): s.box((0, -r * 1.05, 0), (.2, .35, .35), 'cut', taper_y=1.5)
            s.lathe((0, 0, h), [(r * 1.16, 0), (r * 1.18, .5)], mat, seg, smooth=False)
            n = max(6, round(TAU * r * 1.1 / .95))
            for i in range(n):
                with s.at((0, 0, h + .48), i * 360 / n): s.box((0, -r * 1.08, 0), (.5, .3, .55), 'cut')
            if roof:
                s.cyl((0, 0, h + .4), r * .82, 1.0, mat, seg=seg); s.cone(r * 1.0, rh or r * 2.1, h + 1.35, roof, flag=flag)
        elif roof: s.cone(r * 1.1, rh or r * 2.1, h, roof, flag=flag)

    # -- props
    def barrel(s, p, r=.3, h=.8, rot=None):
        with s.at(p, rot):
            s.lathe((0, 0, 0), [(r * .8, 0), (r * .95, h * .2), (r, h * .5), (r * .95, h * .8), (r * .8, h)], 'plank', 12)
            for q in (.14, .8): s.torus((0, 0, h * q + .02), r * .93, .022, 'iron', seg=12, sec=4)

    def crate(s, p, w=.7, rot=0):
        with s.at(p, rot):
            s.box((0, 0, 0), (w, w, w), 'plank', ch=.01)
            for a in (0, 90, 180, 270):
                with s.at((0, 0, 0), a):
                    for q in (-1, 1): s.box((q * w * .45, -w / 2, 0), (w * .13, .05, w), 'wood')
                    for q in (0, .88): s.box((0, -w / 2, w * q), (w, .05, w * .12), 'wood')
                    s.beam((-w * .4, -w / 2 - .01, w * .1), (w * .4, -w / 2 - .01, w * .9), .07, 'wood', h=.03)

    def sack(s, p, r=.3, rot=0, mat='linen'):
        with s.at(p, rot): s.lathe((0, 0, 0), [(r * .7, 0), (r, r * .4), (r * .95, r * 1.1), (r * .4, r * 1.7), (r * .28, r * 1.85), (r * .45, r * 2.1)], mat, 10, sy=.8)

    def logs(s, p, n=3, L=2.2, r=.15, rot=0, mat='bark'):
        with s.at(p, rot):
            for i in range(n):
                for k in range(n - i):
                    rr = r * s.r.uniform(.88, 1.08); y = (k - (n - i - 1) / 2) * r * 2.05; j = s.r.uniform(-.12, .12)
                    s.rod((-L / 2 + j, y, r + i * r * 1.75), (L / 2 + j, y, r + i * r * 1.75), rr, mat, seg=9)

    def planks(s, p, n=4, L=2.2, rot=0):
        with s.at(p, rot):
            for i in range(n):
                for k in range(3): s.box((s.r.uniform(-.08, .08), (k - 1) * .24, i * .1), (L, .21, .08), 'fresh')

    def stones(s, p, n=3, sz=.42, rot=0, mat='cut'):
        with s.at(p, rot):
            for i in range(n):
                for k in range(n - i): s.box(((k - (n - i - 1) / 2) * sz * 1.3, s.r.uniform(-.04, .04), i * sz * .8), (sz * 1.2, sz, sz * .76), mat, rot=(0, 0, s.r.uniform(-5, 5)), ch=.04)

    def wheel(s, c, r, w=.12, spokes=8, mat='wood', axis='X', iron=True):
        with s.at(c, (0, 90, 0) if axis == 'X' else (90, 0, 0)):
            s.lathe((0, 0, 0), [(r * .8, -w / 2), (r * .98, -w / 2), (r * .98, w / 2), (r * .8, w / 2), (r * .8, -w / 2)], mat, 20, smooth=False)
            if iron: s.lathe((0, 0, 0), [(r * .98, -w * .42), (r * 1.02, -w * .42), (r * 1.02, w * .42), (r * .98, w * .42)], 'iron', 20, smooth=False)
            for i in range(spokes):
                a = TAU * i / spokes; s.beam((0, 0, 0), (math.cos(a) * r * .86, math.sin(a) * r * .86, 0), w * .5, mat, ch=0)
            s.cyl((0, 0, -w * .9), r * .17, w * 1.8, mat, seg=10); s.cyl((0, 0, -w * 1.05), r * .09, w * 2.1, 'iron', seg=8)

    def gear(s, c, r, w=.12, teeth=14, mat='wood', rot=None):
        with s.at(c, rot):
            s.lathe((0, 0, 0), [(r * .74, -w / 2), (r * .95, -w / 2), (r * .95, w / 2), (r * .74, w / 2), (r * .74, -w / 2)], mat, teeth * 2, smooth=False)
            for i in range(teeth):
                with s.at((0, 0, 0), i * 360 / teeth): s.box((0, -r, 0), (r * .16, r * .18, w * .8), 'plank', center=True)
            for i in range(4): a = TAU * i / 4; s.beam((0, 0, 0), (math.cos(a) * r * .8, math.sin(a) * r * .8, 0), w * .7, mat)
            s.cyl((0, 0, -w), r * .16, w * 2, 'iron', seg=10)

    def crane(s, p, h=5, reach=2.6, rot=0, load=True):
        with s.at(p, rot):
            s.box((0, 0, 0), (1.5, 1.5, .25), 'wood')
            s.box((0, 0, .2), (.34, .34, h), 'plank')
            for a in range(4):
                with s.at((0, 0, 0), a * 90): s.beam((0, -.7, .25), (0, -.1, h * .42), .15, 'plank')
            s.beam((-.8, 0, h - .3), (reach, 0, h + .7), .26, 'plank'); s.beam((0, 0, h * .6), (reach * .55, 0, h + .2), .17, 'plank')
            s.gear((0, -.32, h * .45), .62, .12, 12, 'wood', (90, 0, 0))
            s.rod((reach - .1, -.12, h + .65), (reach - .1, .12, h + .65), .16, 'iron', seg=10)
            s.rod((reach - .1, 0, h + .65), (reach - .1, 0, 1.6 if load else 2.4), .022, 'rope', seg=5)
            s.rod((reach - .1, 0, h + .75), (.0, -.25, h * .5), .02, 'rope', seg=5)
            if load:
                s.box((reach - .1, 0, .9), (.75, .6, .5), 'cut', ch=.04)
                for q in (-.3, .3): s.rod((reach - .1 + q, 0, 1.4), (reach - .1, 0, 1.85), .018, 'rope', seg=4)

    def leaves(s, c, r, mat, n=160, size=.16, shade=.42, mats=None):
        """Foliage clump: dark core plus scattered leaf cards, lighter on top."""
        if not isinstance(r, (tuple, list)): r = (r, r, r)
        s.blob(c, tuple(q * .84 for q in r), mat if mat not in ('pink', 'blossom') else 'leaf', .3, 2, 10, 7, False); core = len(s.ft)
        for k in range(core - 70, core): s.ft[k] *= shade
        groups = {}; n = int(n * 5.5); size *= .46
        for i in range(n):
            z = s.r.uniform(-.75, 1); a = s.r.uniform(0, TAU); q = math.sqrt(1 - z * z)
            d = Vector((q * math.cos(a), q * math.sin(a), z)); p = Vector((c[0] + d.x * r[0], c[1] + d.y * r[1], c[2] + d.z * r[2])) * 1
            p = Vector(c) + (p - Vector(c)) * s.r.uniform(.80, 1.16) * (1 + .22 * noise.noise(d * 3.1 + Vector(c)))
            nn = (d + Vector([s.r.uniform(-.7, .7) for _ in range(3)])).normalized(); u = nn.orthogonal().normalized(); u.rotate(Matrix.Rotation(s.r.uniform(0, TAU), 3, nn)); v = nn.cross(u)
            k = size * s.r.uniform(.7, 1.35); m = s.r.choice(mats) if mats else mat
            g = groups.setdefault(m, ([], [], [])); o = len(g[0])
            g[0].extend([p - u * k, p - v * k * .55 + nn * k * .15, p + u * k, p + v * k * .55 + nn * k * .15]); g[1].append([o, o + 1, o + 2, o + 3])
            g[2].append((.62 + .38 * (z + .75) / 1.75) * s.r.uniform(.6, 1.45))
        for m, (vs, fs, ti) in groups.items(): s.add(vs, fs, m, tints=ti)

    def grass(s, p, n=7, h=.35, spread=.2, mat='leaf2'):
        vs, fs = [], []
        for i in range(n):
            x, y = p[0] + s.r.uniform(-1, 1) * spread, p[1] + s.r.uniform(-1, 1) * spread; a = s.r.uniform(0, TAU); q = h * s.r.uniform(.6, 1.2); o = len(vs)
            dx, dy = math.cos(a) * .025, math.sin(a) * .025
            vs += [(x - dx, y - dy, p[2]), (x + dx, y + dy, p[2]), (x + s.r.uniform(-.4, .4) * q, y + s.r.uniform(-.4, .4) * q, p[2] + q)]; fs.append([o, o + 1, o + 2])
        s.add(vs, fs, mat, jit=.25)

    def fence(s, a, b, h=.8):
        a, b = Vector(a), Vector(b); n = max(1, round((b - a).length / 1.3))
        for i in range(n + 1): p = a.lerp(b, i / n); s.box(p, (.13, .13, h * s.r.uniform(.95, 1.1)), 'wood', rot=(s.r.uniform(-3, 3), s.r.uniform(-3, 3), 0))
        for z in (.4, .78):
            for i in range(n): p, q = a.lerp(b, i / n), a.lerp(b, (i + 1) / n); s.beam(p + Vector((0, 0, h * z + s.r.uniform(-.03, .03))), q + Vector((0, 0, h * z + s.r.uniform(-.03, .03))), .07, 'plank')

    # -- blended ground
    def land(s, fn, nu, nv, mask, jit=0):
        """Terrain sheet. mask(p, u, v) returns (dirt, sand, cobble) weights; steep faces turn to rock."""
        r = s.surf(fn, nu, nv, 'terrain', jit=jit)
        for k, i in enumerate(r):
            u, v = (k % (nu + 1)) / nu, (k // (nu + 1)) / nv; s.mask[i] = mask(fn(u, v), u, v)

    def pool(s, fn, nu, nv, depth, amp=.02, foam=.16):
        """Water sheet: fn(u,v) -> (x, y, z); depth(x, y) in metres drives colour, transparency and shoreline foam."""
        def wave(x, y):
            t = 0
            for a, f, g in ((.35, 1.25, 1.0), (.9, 2.1, .55), (-.4, 2.9, .38), (1.6, 4.3, .22)): t += g * (1 - abs(math.sin((x * math.cos(a) + y * math.sin(a)) * f + 1.6 * noise.noise(Vector((x * .35, y * .35, a)))))) ** 1.6
            return (t - .75) * amp
        P = []
        def f2(u, v): x, y, z = fn(u, v); d = depth(x, y); P.append((x, y, d)); return Vector((x, y, z + wave(x, y) * max(.12, min(1, d / .8))))
        r = s.surf(f2, nu, nv, 'water', jit=0)
        for i, (x, y, d) in zip(r, P):
            n = noise.noise(Vector((x * .55, y * .55, 4))); f = max(0, 1 - abs(d - .02) / foam) * (1.0 + .5 * n) + .55 * max(0, 1 - abs(d - foam * 2.6 - .10 * n) / (foam * .55)); s.mask[i] = (max(0, min(1, 1 - d / 1.0)), min(1, max(0, f)), 0)

    def wake(s, L, W, z=.02):
        """Foam sheet around a hull travelling toward -Y."""
        def fn(u, v): y = -L * .56 + v * L * 1.75; return Vector(((u - .5) * (W * 1.5 + max(0, v - .1) * W * 1.9), y, z))
        r = s.surf(fn, 36, 60, 'wake', jit=0)
        for k, i in enumerate(r):
            u, v = (k % 37) / 36, (k // 37) / 60; p = fn(u, v); e = W * .52 * min(1, max(0, (p.y + L * .54) / (L * .30))) ** .6 if p.y < L * .5 else W * .36; d = abs(p.x) - e; arm = W * .55 + max(0, p.y + L * .5) * .34
            f = 1.15 * math.exp(-(max(0, d) / (.16 * W ** .5)) ** 2) * (1 if p.y < L * .5 else 0) + .95 * math.exp(-((abs(p.x) - arm) / (.22 * W ** .5)) ** 2) * (1 - v) ** .8 + (.9 * math.exp(-(p.x / (W * .34)) ** 2) * max(0, 1 - (p.y - L * .5) / (L * .62)) if p.y > L * .47 else 0)
            s.mask[i] = (0, max(0, min(1, f * min(1, v * 14) * min(1, (1 - v) * 5))), 0)

    def pebbles(s, n, area, z=0.0, size=(.03, .09), mat='rock'):
        for _ in range(n):
            x, y = area(); q = s.r.uniform(*size); h = z(x, y) if callable(z) else z
            s.ball((x, y, h + q * .1), (q * s.r.uniform(.8, 1.4), q, q * .55), mat, 6, 4, rot=(0, 0, s.r.uniform(0, 180)), jit=.3)

    def tuft(s, x, y, z=0.0, h=.3, n=16, spread=.16):
        s.grass((x, y, z), n, h, spread, s.r.choice(['leaf', 'leaf2', 'leaf2', 'straw' if s.r.random() < .3 else 'leaf']))

    # -- output
    def mesh(s, name):
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(p) for p in s.v], [], s.f)
        names = []
        for m in s.fm:
            if m not in names: names.append(m)
        ix = {m: i for i, m in enumerate(names)}
        for m in names: me.materials.append(material(m))
        me.polygons.foreach_set('material_index', [ix[m] for m in s.fm]); me.polygons.foreach_set('use_smooth', s.fs)
        uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', [c for f in s.fu for p in f for c in p])
        at = me.attributes.new('Tint', 'FLOAT_COLOR', 'CORNER')
        zmin = min(p.z for p in s.v); cols = []
        for f, t, fm in zip(s.f, s.ft, s.fm):
            for k in f:
                g = lerp(.70, 1.0, min(1, max(0, (s.v[k].z - zmin) / .9))) if s.ao and fm != 'terrain' else 1; cols += (t[0] * g, t[1] * g, t[2] * g, 1) if isinstance(t, tuple) else (t * g, t * g, t * g, 1)
        at.data.foreach_set('color', cols)
        if s.mask:
            ma = me.attributes.new('Mask', 'FLOAT_COLOR', 'POINT'); ma.data.foreach_set('color', [c for i in range(len(s.v)) for c in (*s.mask.get(i, (0, 0, 0)), 1)])
        me.update()
        return me


# --------------------------------------------------------------- asset object
# Height ratios read from sampled Cossacks 3 / Red Alert 3 store screenshots (approximate, see ASSETS.md):
# hut 2.3 soldiers, two-storey block walls 2, landmark towers 6, main gates 1.6, trees 3, rider 1.6.
RATIO = dict(town_center=.76, castle=.72, fortress=.82, guildhall=.80, academy=.82, royal_academy=.80, lighthouse=.84, smelter=.9, shipyard=.95, house_tile=.88, siege_workshop=.92, waterwheel_workshop=.95, stone_wall_tower=.95)
REG = {}  # name -> (category, label, fn)


def asset(name, cat, label=None, **kw):
    def deco(fn):
        REG[name] = dict(cat=cat, label=label or name.replace('_', ' ').title(), fn=fn, kw=kw); return fn
    return deco


class A:
    """One asset: a collection with a root empty and one mesh per moving part."""
    def __init__(s, name):
        s.name = name; s.k = RATIO.get(name, 1.0); s.parts = []; s.seed = sum(ord(c) * (i + 7) for i, c in enumerate(name))
        s.col = bpy.data.collections.new(name); s.arm = None

    def part(s, name='body', origin=(0, 0, 0), rot=None):
        b = B(s.seed + len(s.parts) * 31); b.pname = name; b.M = Matrix.Scale(s.k, 4); b.origin = Vector(origin) * s.k; b.orot = rot; b.anim = None; s.parts.append(b); return b

    def finish(s):
        root = bpy.data.objects.new(s.name, None); root.empty_display_size = .4; s.col.objects.link(root); s.root = root; s.objs = []
        for b in s.parts:
            if not b.v: continue
            ob = bpy.data.objects.new(f'{s.name}.{b.pname}', b.mesh(f'{s.name}.{b.pname}')); s.col.objects.link(ob); s.objs.append(ob)
            ob.location = b.origin; ob.rotation_euler = [D(q) for q in (b.orot or (0, 0, 0))]
            ob.parent = root
            if b.anim: b.anim(ob)
        return root


def spin(axis, frames=96, sign=1):
    """Endless linear rotation over a loop of `frames`."""
    def go(ob):
        i = 'XYZ'.index(axis); base = ob.rotation_euler[i]
        for fr, a in ((1, 0), (frames + 1, TAU * sign)):
            ob.rotation_euler[i] = base + a; ob.keyframe_insert('rotation_euler', index=i, frame=fr)
        ob.rotation_euler[i] = base; linear(ob)
    return go


def keys(path, index, *kv):
    def go(ob):
        cur = getattr(ob, path)[index]
        for fr, v in kv: getattr(ob, path)[index] = cur + (D(v) if path == 'rotation_euler' else v); ob.keyframe_insert(path, index=index, frame=fr)
        getattr(ob, path)[index] = cur
    return go


def fcurves(ob):
    act = ob.animation_data.action
    if hasattr(act, 'fcurves'): return list(act.fcurves)
    return [fc for la in act.layers for st in la.strips for bag in st.channelbags for fc in bag.fcurves]


def linear(ob):
    for fc in fcurves(ob):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
        fc.modifiers.new('CYCLES')
