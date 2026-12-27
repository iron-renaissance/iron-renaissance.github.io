"""Render game sprites and battlefields. Raw sheets go to art/blender/sprites_raw (git-ignored); pack.py turns them into atlases.
blender -b --factory-startup -P sprites.py -- units|builds|siege|trees|ships|icons|map:<name> ...     env FACTION, SPP
Directions: five are rendered (screen S, SW, W, NW, N); the game mirrors the other three."""
import sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from assets import *; from render import *
import people, units, desert, nature, buildings, numpy as np
buildings.BARE[0] = True
from terrain import sm, n2
RAW = os.environ.get('RAW') or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'sprites_raw'); os.makedirs(RAW, exist_ok=True)
PPM = 36; SE, CE = math.sin(D(ELEV)), math.cos(D(ELEV)); F = kit.FACTION
RT = Vector((math.cos(D(45)), math.sin(D(45)), 0)); FW = Vector((-RT.y, RT.x, 0)); VD = Vector((math.sin(D(45)) * CE, -math.cos(D(45)) * CE, SE)); UP = VD.cross(RT).normalized()
DIRS = (45, 0, -45, -90, -135)
SPP = int(os.environ.get('SPP', 28))
bpy.ops.wm.read_factory_settings(use_empty=True)


def clear():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for c in list(bpy.data.collections): bpy.data.collections.remove(c)
    for m in list(bpy.data.meshes): m.users == 0 and bpy.data.meshes.remove(m)
    return bpy.context.scene


def shoot(sc, name, w, h, ctr, cells, ppm=PPM, clip=6000, spp=SPP):
    w, h = int(math.ceil(w / 2) * 2), int(math.ceil(h / 2) * 2); setup(sc, w, h, True, spp); cam = iso_cam(sc, ctr, max(w, h) / ppm); cam.data.clip_end = clip; cam.location = Vector(ctr) + VD * clip * .5
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.filepath = os.path.join(RAW, name + '.png'); t = time.time(); bpy.ops.render.render(write_still=True)
    json.dump(cells, open(os.path.join(RAW, name + '.json'), 'w'), default=float); print(f'SPRITE {name} {w}x{h} {len(cells)} cells {time.time() - t:.0f} s', flush=True)


# ------------------------------------------------------------------ animated units: 22 poses x 5 directions
AT = dict(melee=(3, 6, 9, 11, 13, 15, 18), polearm=(3, 6, 9, 11, 13, 15, 17), bow=(5, 9, 13, 17, 19, 21, 23), gun=(4, 8, 13, 16, 17, 19, 22), tool=(4, 8, 11, 13, 15, 18, 22), none=(4, 9, 13, 16, 20, 23, 26), load=(4, 9, 13, 16, 20, 23, 26))
UNITS = dict(villager='villager_m', villagerf='villager_f', farmer='farmer', woodcutter='woodcutter', miner='miner', builder='builder', c_wood='carrier_wood', c_food='carrier_food', c_stone='carrier_stone', c_gold='carrier_gold',
             king='king', militia='militia', spearman='spearman', swordsman='swordsman', heavy='heavy_infantry', guard='royal_guard', archer='archer', crossbow='crossbowman', musketeer='musketeer', forester='forester', medic='medic', scout='scout_foot', shieldman='shield_bearer', pikeman='pikeman', berserker='berserker', champion='champion', longbow='longbowman', handgun='hand_cannoneer', grenadier='grenadier', assassin='assassin', standard='standard_bearer', lightcav='light_cavalry', knight='heavy_knight')
SPECIAL = dict(camel='camel_rider', scimitar='scimitar_guard')  # one kingdom's own, in place of a common soldier
BOSSES = dict(siegelord='boss_siege_lord', hordeking='boss_horde_king', emperor='boss_iron_emperor', architect='boss_architect', blackgeneral='boss_black_general')


SINCE = os.path.getmtime(os.environ['SINCE']) if os.environ.get('SINCE') else 0  # with RESUME: sheets older than this file are rendered again
def have(n): return bool(os.environ.get('RESUME')) and all(os.path.exists(f) and os.path.getmtime(f) > SINCE for f in (os.path.join(RAW, n + '.json'), os.path.join(RAW, n + '.png')))


PPMU = int(os.environ.get('PPMU', 92))  # people are drawn two and a half times as sharp as the ground is laid out: full zoom on a sharp screen shows 115 dots a metre
def figure_look():
    """People are small on screen: polished metal needs dark and bright bands, and every seam a deeper shade, or armour reads as plaster."""
    for n, (tone, metal, rough) in dict(steel=(.80, .96, .30), iron=(.85, .92, .38), brass=(.95, .95, .30), bronze=(1, .95, .34), black=(1, .9, .32), mail=(.85, .85, .42)).items():
        m = bpy.data.materials.get(n)
        if not m or m.get('figure'): continue
        m['figure'] = 1; b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough; q = next(q for q in m.node_tree.nodes if q.type == 'RGB'); q.outputs[0].default_value = [v * tone for v in q.outputs[0].default_value[:3]] + [1]
    for m in bpy.data.materials:
        for q in m.node_tree.nodes if m.node_tree else ():
            if q.type == 'AMBIENT_OCCLUSION' and q.inputs['Distance'].default_value < .12: q.inputs['Distance'].default_value = .15; r = q.outputs['AO'].links[0].to_node; r.color_ramp.elements[0].position, r.color_ramp.elements[1].position, r.color_ramp.elements[0].color = .22, .92, (.17, .13, .10, 1)
def unit_sheet(key, asset_):
    if have(f'u_{F}_{key}'): return
    sc = clear(); people.LOD[0] = 1.0; a = make(asset_); figure_look(); sc.collection.children.link(a.col); cls = REG[asset_]['kw']['cls']; mt = cls.startswith('mounted_'); c = cls.replace('mounted_', ''); pre = cls if mt else f'human_{cls}'
    poses = [('idle', f'{pre}_idle', f) for f in (1, 15, 30, 45)] + [('walk', f'{pre}_gallop' if mt else f'{pre}_walk', f) for f in ((1, 3, 5, 7, 9, 11, 13, 15) if mt else (1, 4, 7, 10, 13, 16, 19, 22))] + [('act', f'{pre}_attack' if mt else f'{pre}_{units.FACT[cls]}', f) for f in AT[c]] + [('die', f'{pre}_death', f) for f in ((5, 9, 13, 17, 24) if mt else (4, 8, 12, 17, 24))]
    if os.environ.get('TRY'): poses = poses[:1] + poses[6:7] + poses[14:15]  # a quick look
    nc = len(poses); cells = []; objs = []; baked = []; ext = [0, 0, 0, 0]; bas = np.array([RT, UP], 'f')
    for st, ac, fr in poses:  # bake every pose first, then draw them only as far apart as their own reach needs
        units.use(a.arm, bpy.data.actions[ac]); sc.frame_set(fr); dg = bpy.context.evaluated_depsgraph_get(); ms = [(bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg), o.matrix_world.copy()) for o in a.objs]; baked.append(ms)
        for me, mw in ms:
            if not len(me.vertices): continue
            co = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', co); co = np.c_[co.reshape(-1, 3), np.ones(len(me.vertices), 'f')]
            for th in DIRS: q = (bas @ np.array(Matrix.Rotation(D(th), 4, 'Z') @ mw, 'f')[:3] @ co.T); ext = [max(ext[0], -q[0].min()), max(ext[1], q[0].max()), max(ext[2], q[1].max()), max(ext[3], -q[1].min())]
    L_, R_, T_, B_ = [e + .07 for e in ext]; cw, ch = L_ + R_, T_ + B_; UP_ = min(PPMU, int(math.sqrt(28e6 / (nc * cw * len(DIRS) * ch))))  # riders and pikemen need wide sheets: stay within the graphics memory
    for i, (st, ac, fr) in enumerate(poses):
        for r, th in enumerate(DIRS):
            p = RT * (i * cw) - UP * (r * ch) - VD * ((r * nc + i) * 40); M = Matrix.Translation(p) @ Matrix.Rotation(D(th), 4, 'Z')
            for me, mw in baked[i]: o = bpy.data.objects.new('p', me); o.matrix_world = M @ mw; objs.append(o)
            cells.append(dict(n=f'{key}.{F}.{st}{sum(q[0] == st for q in poses[:i])}.{r}', x=(i * cw + L_) * UP_, y=(r * ch + T_) * UP_, box=[i * cw * UP_, r * ch * UP_, (i + 1) * cw * UP_, (r + 1) * ch * UP_], ppm=UP_))
    a.col.hide_render = True; bpy.context.view_layer.layer_collection.children[a.col.name].exclude = True
    for o in objs: sc.collection.objects.link(o)
    ctr = RT * (nc * cw / 2 - L_) - UP * (len(DIRS) * ch / 2 - T_) - VD * (nc * 5 * 20); shoot(sc, f'u_{F}_{key}', nc * cw * UP_, len(DIRS) * ch * UP_, ctr, cells, ppm=UP_, clip=nc * 5 * 40 + 800)


# ------------------------------------------------------------------ models standing on the ground with real shadows
def fade_ground():
    """Worn ground under a building fades out so it blends into any battlefield."""
    m = material('terrain'); nt = m.node_tree; N, L = nt.nodes, nt.links; out = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); src = out.inputs[0].links[0].from_socket
    if 'Fade' in N: return
    at = N.new('ShaderNodeAttribute'); at.attribute_name = 'Mask'; sp = N.new('ShaderNodeSeparateColor'); L.new(at.outputs['Color'], sp.inputs[0]); g = N.new('ShaderNodeNewGeometry'); sz = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'], sz.inputs[0]); mr = N.new('ShaderNodeMapRange'); L.new(sz.outputs[2], mr.inputs[0]); mr.inputs[1].default_value, mr.inputs[2].default_value = .16, .40
    def mth(op, a, b): q = N.new('ShaderNodeMath'); q.operation = op; [L.new(v, q.inputs[i]) if not isinstance(v, float) else setattr(q.inputs[i], 'default_value', v) for i, v in enumerate((a, b))]; return q.outputs[0]
    nz = N.new('ShaderNodeTexNoise'); L.new(g.outputs['Position'], nz.inputs['Vector']); nz.inputs['Scale'].default_value = 3; nz.inputs['Detail'].default_value = 5
    mx = mth('MAXIMUM', mth('MAXIMUM', sp.outputs[0], sp.outputs[1]), sp.outputs[2]); r2 = N.new('ShaderNodeMapRange'); L.new(mth('ADD', mx, mth('MULTIPLY', mth('SUBTRACT', nz.outputs[0], .5), .7)), r2.inputs[0]); r2.inputs[1].default_value, r2.inputs[2].default_value = .30, .72
    f = mth('MAXIMUM', r2.outputs[0], mr.outputs[0]); ms = N.new('ShaderNodeMixShader'); ms.name = 'Fade'; tr = N.new('ShaderNodeBsdfTransparent'); L.new(f, ms.inputs[0]); L.new(tr.outputs[0], ms.inputs[1]); L.new(src, ms.inputs[2]); L.new(ms.outputs[0], out.inputs[0])


def posed(sc, lib, an, rot, fr, step=None, turn=None):
    """A frozen copy of an asset at one frame, so one sheet can hold many moments. Rigid parts share their mesh."""
    if (an, step) not in lib:
        units.STEP[0] = step; lib[an, step] = make(an); units.STEP[0] = None; q = lib[an, step].col; sc.collection.children.link(q)
    a = lib[an, step]; arm = getattr(a, 'arm', None)
    if arm: units.use(arm, bpy.data.actions['horse_walk' if fr > 1000 else 'horse_idle'])
    sc.frame_set(fr % 1000); dg = bpy.context.evaluated_depsgraph_get(); root = bpy.data.objects.new('at', None); sc.collection.objects.link(root); objs = []
    for o in a.objs:
        e = o.evaluated_get(dg); me = bpy.data.meshes.new_from_object(e, preserve_all_data_layers=True, depsgraph=dg) if any(m.type == 'ARMATURE' for m in o.modifiers) else o.data; M = e.matrix_world.copy()
        if turn is not None and 'wheel_' in o.name or turn is not None and 'rear_' in o.name: M = Matrix.Translation(M.translation) @ Matrix.Rotation(turn, 4, 'X')
        n = bpy.data.objects.new('p', me); n['w'] = [list(r) for r in M]; n.parent = root; n.matrix_local = M; sc.collection.objects.link(n); objs.append(n)
    root.rotation_euler[2] = D(rot); return root, objs


def ground_sheet(sheet, items, ppm=PPM, plane='shadow', maxw=4000, lod=.45):
    """items: (key, asset, rotation, frame[, crew step, wheel turn])."""
    if have(sheet): return
    sc = clear(); people.LOD[0] = lod; fade_ground(); X = Y = rowh = 0; pos = []; W = 0; lib = {}
    for key, an, rot, fr, *mv in items:
        root, objs = posed(sc, lib, an, rot, fr, *mv); bpy.context.view_layer.update(); P = []
        for o in objs:
            me = o.data; v = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', v); m = np.array(o.matrix_world); P.append(v.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3])
        P = np.concatenate(P); r_, f_ = P @ np.array(RT), P @ np.array(FW); sx, sy = r_, f_ * SE + P[:, 2] * CE; hz = P[:, 2].clip(0)
        if plane == 'shadow': sx = np.concatenate([sx, r_ + hz * 1.03]); sy = np.concatenate([sy, f_ * SE + hz * .44])
        elif plane == 'hold': k = P[:, 2] > -.05; sx, sy = sx[k], sy[k]
        x0, x1, y0, y1 = sx.min() - .3, sx.max() + .3, sy.min() - .3, sy.max() + .3; w, h = x1 - x0, y1 - y0
        if X and (X + w) * ppm > maxw: X = 0; Y += rowh; rowh = 0
        hits = getattr(lib[an, mv[0] if mv else None], 'hits', None); rz = Matrix.Rotation(D(rot), 3, 'Z'); hits = hits and [[round((rz @ Vector(p)).dot(RT) * PPM, 1), round(-((rz @ Vector(p)).dot(FW) * SE + p[2] * CE) * PPM, 1)] for p in hits]; pos.append((root, key, X - x0, Y + y1, [X, Y, X + w, Y + h], hits)); X += w; W = max(W, X); rowh = max(rowh, h)
    Hh = Y + rowh; cells = []
    for a, key, ox, oy, bx, hits in pos: a.location = RT * ox - FW * (oy / SE); cells.append(dict(n=key, x=ox * ppm, y=oy * ppm, box=[q * ppm for q in bx], ppm=ppm, **(dict(at=hits) if hits else {})))
    for a in lib.values(): a.col.hide_render = True; bpy.context.view_layer.layer_collection.children[a.col.name].exclude = True
    ctr = RT * (W / 2) - FW * (Hh / 2 / SE); me = bpy.data.meshes.new('pl'); S = 900; z = 0 if plane == 'shadow' else .0; me.from_pydata([(-S, -S, z), (S, -S, z), (S, S, z), (-S, S, z)], [], [[0, 1, 2, 3]]); p = bpy.data.objects.new('pl', me); sc.collection.objects.link(p)
    if plane == 'shadow': p.is_shadow_catcher = True
    elif plane == 'hold': p.is_holdout = True
    else: p.hide_render = True
    shoot(sc, sheet, W * ppm, Hh * ppm, ctr, cells, ppm)


B_AZ = dict(tc1='hamlet_hall', tc2='village_hall', tc3='town_center', tc4='castle', tc5='royal_palace', house1='house_thatch', house3='house_tile', farm='farm', windmill='windmill', lumber='lumber_mill', goldmine='gold_mine', ironmine='iron_mine', quarry='quarry', warehouse='warehouse', market='market', blacksmith='blacksmith', barracks='barracks', range='archery_range', stables='stables', siege='siege_workshop', hospital='hospital', academy='academy', tower='watchtower', archertower='archer_tower', ballista='ballista_tower', cannontower='cannon_tower', glider='glider_tower')
B_CR = [k for k in B_AZ if k not in ('tc5', 'glider', 'hospital', 'academy', 'ballista')]
FINE = 54  # sharper than the 36 the game is laid out in, so trees stay crisp when zoomed in
HOUSE = 72; HW = 5300  # finished buildings are twice as sharp as the layout
LINES = dict(palisade='palisade_wall', wall='stone_wall', spikes='wooden_spikes', palgate='palisade_gate', gate='stone_gate')
def chunks(q, n): return [q[i:i + n] for i in range(0, len(q), n)]
B_LATE = ('hospital', 'academy', 'glider', 'ballista')  # their red pictures came later, on a sheet of their own, so the older sheets stay as they are
def late(): ground_sheet(f'b_{F}_late', [(f'{k}.{F}', B_AZ[k], 0, 1) for k in B_LATE], ppm=HOUSE, maxw=HW)
def builds():
    for i, c in enumerate(chunks([k for k in B_AZ if F == 'azure' or k in B_CR], 9)): ground_sheet(f'b_{F}_{i}', [(f'{k}.{F}', B_AZ[k], 0, 1) for k in c], ppm=HOUSE, maxw=HW)
    if F != 'azure': late(); return
    ground_sheet('b_mill', [(f'windmill{i}.azure', 'windmill', 0, 1 + i * 4) for i in range(1, 6)], ppm=HOUSE, maxw=HW)
PH = (('build0', 's1'), ('build1', 's2'), ('build2', 's3'), ('build3', 's4'), ('ruin', 's0'), ('wreck', 'sx'))
B_NEW = dict(camp='forester_camp', treehouse='treehouse', works='workshop_mill', cathedral='domed_cathedral', guildhall='guildhall', lodge='outpost', keep='fortress', guardhq='royal_guard_hq', hillcastle='hill_castle', orchard='orchard_plot', dock='fishing_docks', smelter='smelter', training='training_grounds', tunnel='tunnel_mouth', residence='residential_block', quarters='military_quarters', forge='royal_forge', platform='archer_platform', cauldron='oil_cauldron', alchemist='alchemist', observatory='observatory', lighthouse='lighthouse', university='royal_academy')
Z_NEW = dict(zh1='z_house', zh3='z_house2', ztc1='z_hall1', ztc2='z_hall2', ztc3='z_hall3', ztc4='z_hall4', ztc5='z_hall5', zmarket='z_market')  # Zahran's own houses and halls
B_NEW.update(Z_NEW)
B_NEW.update(lootcart='lootcart', caravan='caravan', chest='chest', fortold='fortress__abandoned')
def supplies():
    """The lost supplies on the map, twice as sharp as the layout. Packed with: pack.py -- add:land:a_supplies"""
    ground_sheet('a_supplies', [('crate', 'supplies', 0, 1)], ppm=HOUSE)
def zahran():
    """Zahran's own buildings: finished, then the building stages and the ruin."""
    for k, n in Z_NEW.items(): ground_sheet(f'z_{k}', [(f'{k}.azure', n, 0, 1)], ppm=HOUSE); print('ZAHRAN', k, flush=True)
    for k, n in Z_NEW.items(): ground_sheet(f'z_s_{k}', [(f'{k}.{t}', f'{n}__{s}', 0, 1) for s, t in PH], ppm=PPM * .7); print('ZAHRAN stages', k, flush=True)
REALMS = dict(s='solmere', a='astravale', n='norhald', j='jinhai', v='valmora')  # every kingdom's own houses and halls
def realm(q, only=None):
    """Finished buildings, then the building stages and the ruin. Sheets already drawn are kept."""
    own = {f'{q}{k}': f'{q}_{n}' for k, n in dict(h1='house', h3='house2', tc1='hall1', tc2='hall2', tc3='hall3', tc4='hall4', tc5='hall5').items()} if q != 'z' else Z_NEW
    for k, n in own.items():
        if only and k not in only: continue
        pre = 'z' if q == 'z' else 'k' + q; ground_sheet(f'{pre}_{k}', [(f'{k}.azure', n, 0, 1)], ppm=HOUSE); ground_sheet(f'{pre}_s_{k}', [(f'{k}.{t}', f'{n}__{s}', 0, 1) for s, t in PH], ppm=PPM * .7); print('REALM', k, flush=True)
def phases(only=None):
    """Four construction phases, the ruin, and the wreck of an unfinished site, for every building."""
    st = {**B_AZ, **B_NEW}
    for s, t in PH:
        if only and t not in only: continue
        for i, c in enumerate(chunks(list(st), 8)): ground_sheet(f'c_{t}_{i}', [(f'{k}.{t}', f'{st[k]}__{s}', 0, 1) for k in c], ppm=PPM * .7)
def wall(k):
    """One kind of wall at 24 angles, 7.5 degrees apart, so a line can run any way the player likes."""
    [ground_sheet(f'b_wall_{k}' + '_' * h, [(f'{k}.{i}', LINES[k], 7.5 * i, 1) for i in range(h * 12, h * 12 + 12)], ppm=HOUSE, maxw=HW) for h in (0, 1)]
    if k in ('palisade', 'wall'): ground_sheet(f'c_wall_{k}', [(f'{k}{i}.{t}', f'{LINES[k]}__{s}', 7.5 * i, 1) for i in range(24) for s, t in PH[:4:2]]); r = 'palisade_breach' if k == 'palisade' else 'stone_wall_breach'; ground_sheet(f'b_wallruin_{k}', [(f"{'pal' if k == 'palisade' else 'wall'}ruin.{i}", r, 30 * i, 1) for i in range(6)], ppm=HOUSE)
ACT = dict(ram=(8, 18, 24, 32), catapult=(1, 22, 25, 45), trebuchet=(33, 38, 44, 90), cannon=(7, 9, 18, 28), warwagon=(), repeater=(), wagon=(), mortar=(), organgun=(), turtle=(), caravan=())
def engine(k, n):
    """Standing, four rolling frames (one spoke gap, crew walking) and the firing stroke, in five directions."""
    ground_sheet(f's_{F}_{k}', [(f'{k}.{F}.idle0.{r}', n, th, 1) for r, th in enumerate(DIRS)] + [(f'{k}.{F}.walk{i}.{r}', n, th, 1, i / 4, D(36 * i / 4)) for i in range(4) for r, th in enumerate(DIRS)] + [(f'{k}.{F}.act{i}.{r}', n, th, f, None, 0.0) for i, f in enumerate(ACT[k]) for r, th in enumerate(DIRS)])
ENGINES = dict(ram='ram_crewed', catapult='catapult_crewed', trebuchet='trebuchet_crewed', cannon='cannon_crewed', warwagon='war_wagon', repeater='repeating_ballista', wagon='royal_coach', mortar='mortar', organgun='organ_gun', turtle='turtle_engine', caravan='ox_cart')
CRAFT = dict(barge=('transport_barge', ()), galley=('war_galley', (1, 5, 9, 13, 17, 21)), balloon=('observation_balloon', ()), ornithopter=('ornithopter', (1, 4, 6, 8, 11, 14)), skyscrew=('aerial_screw', (1, 3, 5, 7, 9, 11)), firekite=('war_kite', ()), airship=('war_airship', (1, 2, 3, 4)), fishboat=('fishing_boat', ()), cog=('cog', ()), fireship=('fire_ship', ()), diver=('diving_boat', ()), ketch=('bomb_ketch', ()), trooper=('troop_glider', ()), bomber=('bomber_balloon', ()))
def craft():
    """Boats and flying machines: no ground shadow; oars pull and wings beat."""
    for k, (n, fr) in CRAFT.items(): ground_sheet(f's_{F}_{k}', [(f'{k}.{F}.idle0.{r}', n, th, 1) for r, th in enumerate(DIRS)] + [(f'{k}.{F}.walk{i}.{r}', n, th, f) for i, f in enumerate(fr) for r, th in enumerate(DIRS)], plane='hold' if k in ('barge', 'galley', 'fishboat', 'cog', 'fireship', 'diver', 'ketch') else 'none')
FLYERS = ('balloon', 'ornithopter', 'skyscrew', 'firekite', 'airship', 'trooper', 'bomber')
OXP = 48  # the Iron Ox is as long as a barn: drawn a third sharper than the ground is laid out
def ox(what='roll,open,wreck', r=None):
    """Story mission 8. walk: rolling, one spoke gap in four steps; open: plates folded out, the winding wheels turning; wreck."""
    D5 = [(i, th) for i, th in enumerate(DIRS) if r is None or i in r]
    if 'roll' in what: ground_sheet('o_roll', [(f'ox.azure.walk{i}.{r}', 'iron_ox', th, 1, None, D(9 * i)) for i in range(4) for r, th in D5], ppm=OXP)
    if 'open' in what: ground_sheet('o_open', [(f'ox.azure.open{i}.{r}', 'iron_ox_open', th, 1, None, D(9 * i)) for i in range(4) for r, th in D5], ppm=OXP)
    if 'wreck' in what: ground_sheet('o_wreck', [(f'ox.azure.wreck0.{r}', 'iron_ox_wreck', th, 1) for r, th in D5], ppm=OXP)
def oxlook():
    """A quick look: LOOK=asset,asset DIR=0,1 PPMX=36, one step each."""
    ground_sheet('o_look', [(f'{n}.{r}', n, DIRS[r], 1) for n in os.environ.get('LOOK', 'iron_ox').split(',') for r in map(int, os.environ.get('DIR', '0,1').split(','))], ppm=int(os.environ.get('PPMX', 48)))
OWN = dict(body=('runner', 'fortress', 'beetle'), gun=('cannon', 'pipes', 'bow', 'dragon'), extra=('plates', 'sails', 'drum', 'horn'))
def own():
    """Machines made from boss parts: each part alone, so the game can stack them. Sharp, because they are looked at closely."""
    P = int(os.environ.get('PPMX', 66)); D5 = list(enumerate(DIRS))  # small sheets: a large one is written to disk in tiles while it is drawn
    for k in OWN['body']:
        for i in range(5): ground_sheet(f'n_{k}{i}', [(f'own_{k}.azure.' + (f'walk{i - 1}' if i else 'idle0') + f'.{r}', f'own_{k}', th, 1, *((None, D(36 * (i - 1) / 4)) if i else ())) for r, th in D5], ppm=P, maxw=1300)
    for k in OWN['gun']:
        for n, f in (('idle0', 1), ('act0', 8), ('act1', 14), ('act2', 22)): ground_sheet(f'n_{k}_{n}', [(f'own_{k}.azure.{n}.{r}', f'own_{k}', th, f) for r, th in D5], ppm=P, plane='none', maxw=1300)
    for k in OWN['extra']: ground_sheet(f'n_{k}', [(f'own_{k}.azure.idle0.{r}', f'own_{k}', th, 1) for r, th in D5], ppm=P, plane='none', maxw=1300)
BIG = ('galley', 'airship', 'trebuchet')  # so large that a little less sharpness saves a lot of memory
def rigs(only=None):
    """Every boat, wagon and machine at twice the layout, in blue only: the game dyes the other kingdoms. One small sheet per step, so nothing is written to disk in tiles. Packed with: pack.py -- rigs"""
    D5 = list(enumerate(DIRS)); water = ('barge', 'galley', 'fishboat', 'cog', 'fireship', 'diver', 'ketch')
    for k in [*ENGINES, *CRAFT]:
        if only and k not in only: continue
        P = 60 if k in BIG else HOUSE
        if k in ENGINES: n = ENGINES[k]; pl = 'shadow'; L = [('idle0', 1, ())] + [(f'walk{i}', 1, (i / 4, D(36 * i / 4))) for i in range(4)] + [(f'act{i}', f, (None, 0.0)) for i, f in enumerate(ACT[k])]
        else: n, fr = CRAFT[k]; pl = 'hold' if k in water else 'none'; L = [('idle0', 1, ())] + [(f'walk{i}', f, ()) for i, f in enumerate(fr)]
        for st, f, mv in L: ground_sheet(f'r_{k}-{st}', [(f'{k}.azure.{st}.{r}', n, th, f, *mv) for r, th in D5], plane=pl, ppm=P, maxw=1500)
def broken():
    """Three break-down stages cut from the real models. One side is rendered; the game recolours the team cloth for the other."""
    st = {**B_AZ, **B_NEW}
    for i, c in enumerate(chunks(list(st), 4)): ground_sheet(f'd_{i:02d}', [(f'{k}.d{l}', f'{st[k]}__d{l}', 0, 1) for k in c for l in (1, 2, 3)], ppm=PPM * .8, maxw=3400)
def torn():
    for k in FLYERS: n, fr = CRAFT[k]; ground_sheet(f'e_{k}', [(f'{k}.d{l}.idle0.{r}', f'{n}__d{l}1', th, 1) for l in (1, 2, 3) for r, th in enumerate(DIRS)] + [(f'{k}.d{l}.walk{i}.{r}', f'{n}__d{l}1', th, f) for l in (1, 2, 3) for i, f in enumerate(fr) for r, th in enumerate(DIRS)], plane='none')
def torn2(only=('balloon', 'firekite', 'ornithopter', 'skyscrew')):
    """Broken flying machines at twice the layout, one small sheet per stage and step. Packed with: pack.py -- torn"""
    for k in only:
        n, fr = CRAFT[k]
        for l in (1, 2, 3):
            for st, f in [('idle0', 1)] + [(f'walk{i}', f) for i, f in enumerate(fr)]: ground_sheet(f'e2_{k}-{l}{st}', [(f'{k}.d{l}.{st}.{r}', f'{n}__d{l}1', th, f) for r, th in enumerate(DIRS)], plane='none', ppm=HOUSE, maxw=1500)
def wallruins():
    """The broken pieces of both walls as sharp as the walls beside them. Packed with: pack.py -- add:town:b_wallruin_*"""
    for k, n, r in (('palisade', 'pal', 'palisade_breach'), ('wall', 'wall', 'stone_wall_breach')): ground_sheet(f'b_wallruin_{k}', [(f'{n}ruin.{i}', r, 30 * i, 1) for i in range(6)], ppm=HOUSE, maxw=1300)
def siege():
    for k, n in ENGINES.items(): engine(k, n)
def beasts():
    for k in ('sheep', 'cow', 'deer'): ground_sheet(f't_{k}', [(f'{k}.idle{i}.{r}', k, th, f) for i, f in enumerate((1, 30)) for r, th in enumerate(DIRS)] + [(f'{k}.walk{i}.{r}', k, th, 1000 + 1 + i * 4) for i in range(8) for r, th in enumerate(DIRS)])
def trees():
    ground_sheet('t_trees', [(f'{k}{i}', k, rot, 1) for k in ('oak', 'oak_large', 'pine', 'cypress', 'blossom_pink', 'blossom_white') for i, rot in enumerate((0, 130))] + [(k, k, 0, 1) for k in ('stump', 'gold_deposit', 'iron_deposit', 'stone_deposit', 'rally_flag', 'campfire', 'tent', 'banner_post', 'barrel', 'crate', 'hay' if 'hay' in REG else 'haystack', 'fountain', 'well', 'market' if 0 else 'lamp_post')] + [(f'{k}.{r}', k, th, 1) for k in ('sheep', 'cow', 'deer', 'chicken') for r, th in enumerate(DIRS[:3])])
WOOD = ('t_oak', 't_oak_large', 't_beech', 't_birch', 't_autumn', 't_maple', 't_olive', 't_dead', 't_pink', 't_white', 't_pine', 't_snowpine', 't_cypress')
def wood():
    for i, c in enumerate(chunks(WOOD, 5)): ground_sheet(f't_wood{i}', [(f'{k}{j}', f'{k}{j}', 0, 1) for k in c for j in range(4)], ppm=FINE)
    ground_sheet('t_props', [(k, k, 0, 1) for k in ('stump', 'gold_deposit', 'iron_deposit', 'stone_deposit', 'rally_flag')], ppm=FINE)
def soil():
    """Flat town ground, earth and cobbles, seen from the battle camera. pack.py folds it into tiles without a visible edge."""
    for k, m in (('dirt', (1, 0, 0)), ('cobble', (1, 0, 1))):
        sc = clear(); kit.LAND[0] = 'green'; b = B(5); b.ao = False; S = 40; b.land(lambda u, v: Vector(((u - .5) * S, (v - .5) * S, 0)), 60, 60, lambda p, u, v: m); b.pebbles(900 if k == 'dirt' else 60, lambda: (b.r.uniform(-15, 15), b.r.uniform(-15, 15)), lambda x, y: 0, (.02, .07)); sc.collection.objects.link(bpy.data.objects.new('G', b.mesh('G')))
        w, h = 1280, 1280; setup(sc, w, h, False, 48); cam = iso_cam(sc, (0, 0, 0), w / 54); cam.data.clip_end = 1000; cam.location = VD * 300; sc.view_settings.exposure = .95; sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = os.path.join(RAW, f'g_{k}.png'); bpy.ops.render.render(write_still=True); print('SOIL', k, flush=True)
def ships(): ground_sheet('w_ships', [(f'{k}.{r}', k, th, 1) for k in ('cog', 'fishing_boat', 'transport_barge') for r, th in enumerate(DIRS)], plane='hold')
def air(): ground_sheet('a_air', [(f'glider.{r}', 'glider', th, 1) for r, th in enumerate(DIRS)], plane='hold')


def extra():
    """Buildings, engines and trees taken from the concept paintings."""
    for i, c in enumerate(chunks(list(B_NEW), 5)): ground_sheet(f'b_{F}_x{i}', [(f'{k}.{F}', B_NEW[k], 0, 1) for k in c], ppm=HOUSE, maxw=HW)
    if os.environ.get('ONLYB'): return
    unit_sheet('forester', 'forester')
    if F == 'azure': ground_sheet('t_more', [('ancient0', 'ancient_oak', 0, 1), ('ancient1', 'ancient_oak', 140, 1)])


def bust(a, n, at):
    """Turn a figure so its face looks into the lens: portraits are taken at eye level, not from the battlefield's height."""
    mt = REG[n]['kw']['cls'].startswith('mounted'); k = REG[n]['spec']['scale'] if 'spec' in REG[n] else 1; z = 2.56 if n == 'camel_rider' else 2.36 if mt else 1.69 * k; t = Matrix.Rotation(D(-31), 3, RT) @ Matrix.Rotation(D(16), 3, 'Z'); a.root.rotation_mode = 'XYZ'; a.root.rotation_euler = t.to_euler(); a.root.location = Vector(at) - t @ Vector((0, .1 if mt else 0, z))
def fill(sc):
    e = bpy.data.lights.new('Fill', 'SUN'); e.energy = 1.5; e.angle = .6; e.color = (1, .95, .88); o = bpy.data.objects.new('Fill', e); o.rotation_euler = (-VD).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
def icons(L=None, sheet='pt', ppm=230):
    sc = clear(); fill(sc); people.LOD[0] = 1.0; L = L or {**UNITS, **({} if F != 'crimson' else BOSSES)}; cells = []; i = 0; cw = .56; rh = 4.0  # rows stand far apart so nobody's legs or pike cross another portrait
    for key, n in L.items():
        a = make(n); sc.collection.children.link(a.col); bust(a, n, RT * (i % 8 * cw) - UP * (i // 8 * rh) - VD * (i * 40))
        x, y = i % 8 * cw * ppm, i // 8 * rh * ppm; cells.append(dict(n=f'p.{key}.{F}', x=x, y=y, box=[x, y, x + cw * ppm, y + cw * ppm], icon=1)); i += 1
    rows = math.ceil(i / 8); n = min(i, 8); H_ = (rows - 1) * rh + cw; shoot(sc, f'{sheet}_{F}', n * cw * ppm, H_ * ppm, RT * ((n - 1) / 2 * cw) - UP * ((H_ - cw) / 2) - VD * (i * 20), cells, ppm, i * 40 + 600)
def faces():
    """Portraits of one kingdom's own soldiers."""
    icons(SPECIAL, 'pf', 400)
    if F == 'azure': ground_sheet('i_res', [(f'r.{k}', f'resource_{k}', 20, 1) for k in ('food', 'wood', 'stone', 'gold', 'iron')], ppm=150)


# ------------------------------------------------------------------ battlefields. u runs right, v runs up the screen, both in metres from the centre.
MW, MD, MP, EDGE = 400, 300, 24, 2
COLS, ROWS, LAP = 4, 2, 16  # the ground is rendered in pieces that overlap by LAP pixels
def uv(x, y): p = Vector((x, y, 0)); return p.dot(RT), p.dot(FW)
def seg(p, pts):
    best = 999
    for (ax, ay), (bx, by) in zip(pts, pts[1:]): dx, dy = bx - ax, by - ay; t = max(0, min(1, ((p[0] - ax) * dx + (p[1] - ay) * dy) / (dx * dx + dy * dy))); best = min(best, math.hypot(p[0] - ax - dx * t, p[1] - ay - dy * t))
    return best
def ell(u, v, cu, cv, a, b, s): return 1 - math.hypot((u - cu) / a, (v - cv) / b) - .22 * n2(u, v, .035, s) - .06 * n2(u, v, .14, s + 3)
def isle(w, u, v, cu, cv, a, b, s): return min(w, 13 * (math.hypot((u - cu) / a, (v - cv) / b) - 1 + .20 * n2(u, v, .06, s)))
def river(u, v): return 11.5 + 2.2 * n2(u, v, .03, 3) - abs(u - 24 * math.sin(v / 42) + 16 * math.sin(v / 90 + 1))
def lakes(u, v): w = 26 * max(ell(u, v, -52, 62, 62, 44, 5), ell(u, v, 52, -62, 62, 44, 9)); return isle(isle(w, u, v, -56, 66, 15, 11, 3), u, v, 56, -66, 15, 11, 8)
def sea(u, v):
    a, b = -68 - v, u - 122; k = 30; h = max(k - abs(a - b), 0) / k; w = max(a, b) + h * h * k * .25  # two shores that meet in a round bay
    w += 15 * n2(u, v, .016, 6) + 5 * n2(u, v, .05, 2) + 1.0 * n2(u, v, .2, 2)
    for cu, cv, a, b, s in ((-40, -118, 19, 12, 1), (60, -112, 23, 15, 4), (165, -30, 15, 21, 7), (163, 62, 12, 15, 9)): w = isle(w, u, v, cu, cv, a, b, s)
    return w
def oasis(u, v): return 15 * max(ell(u, v, -30, 104, 24, 15, 5), ell(u, v, 30, -104, 24, 15, 9), ell(u, v, 0, 0, 17, 12, 3))
def tarn(u, v): return 26 * ell(u, v, 0, 0, 40, 26, 4)
WOODS = {'green': (('t_oak', 't_oak', 't_beech', 't_oak_large'), ('t_beech', 't_birch', 't_oak'), ('t_oak', 't_pink', 't_white', 't_oak_large')), 'spring': (('t_pink', 't_white', 't_oak', 't_oak_large'), ('t_birch', 't_beech', 't_pink'), ('t_beech', 't_oak', 't_white')),
         'snow': (('t_snowpine', 't_snowpine', 't_pine'), ('t_snowpine', 't_snowpine', 't_dead'), ('t_snowpine', 't_pine', 't_snowpine')), 'desert': (('t_beech', 't_beech', 't_olive'), ('t_olive', 't_dead', 't_olive'), ('t_beech', 't_olive')),
         'coast': (('t_oak', 't_cypress', 't_beech'), ('t_cypress', 't_pine', 't_oak'), ('t_beech', 't_beech', 't_oak')), 'high': (('t_pine', 't_pine', 't_birch'), ('t_pine', 't_pine', 't_beech'), ('t_birch', 't_pine', 't_oak'))}
MAPS = {
    'arno': dict(seed=1, land='green', water=river, fords=[(0, -104), (0, 98)], bridges=[-6], bases=[(-128, -66), (128, 70)],
                 hills=[(-70, 96, 26, 13), (74, -96, 26, 13), (-190, 20, 12, 30), (192, -16, 12, 30), (60, 134, 22, 9), (-66, -138, 26, 9)],
                 roads=[[(-128, -66), (-80, -48), (-30, -6), (30, -6), (84, 40), (128, 70)], [(-128, -66), (-68, -96), (-12, -104), (60, -62), (120, -28), (128, 70)], [(-128, -66), (-124, 24), (-68, 62), (8, 98), (72, 94), (128, 70)]],
                 dep=[('gold', -40, 30), ('gold', 44, -34), ('stone', -52, -58), ('stone', 52, 62), ('iron', -46, 124), ('iron', 50, -126), ('gold', -168, 92), ('gold', 170, -90), ('stone', -110, 118), ('stone', 110, -118), ('iron', -172, -10), ('iron', 172, 14)]),
    'lakes': dict(seed=2, land='spring', water=lakes, fords=[], bridges=[], bases=[(-132, -72), (132, 74)], hills=[(-2, 136, 34, 12), (6, -138, 34, 12), (-190, 40, 12, 34), (192, -38, 12, 34), (0, 2, 12, 8)],
                  roads=[[(-132, -72), (-62, -30), (-16, -18), (24, 18), (64, 30), (132, 74)], [(-132, -72), (-60, -112), (20, -122), (120, -96), (146, -14), (132, 74)], [(-132, -72), (-146, 28), (-114, 104), (-16, 116), (64, 100), (132, 74)]],
                  dep=[('gold', -56, 66), ('gold', 56, -66), ('iron', 22, -8), ('stone', -22, 10), ('gold', -160, 112), ('gold', 160, -112), ('stone', -96, -6), ('stone', 98, 8), ('iron', -80, 128), ('iron', 84, -130), ('stone', 40, 74), ('stone', -40, -76)]),
    'pass': dict(seed=3, land='high', water=lambda u, v: -9, fords=[], bridges=[], bases=[(-130, -70), (130, 72)], hills=[(-92, 122, 28, 11), (92, -124, 28, 11), (-190, 60, 12, 30), (192, -56, 12, 30), (-70, 20, 13, 9), (72, -16, 13, 9)],
                 ridges=[([(-6, 156), (2, 122), (-6, 88)], 17, 15), ([(6, 58), (-2, 38), (6, 16)], 14, 13), ([(-8, -14), (4, -34), (-6, -58)], 14, 13), ([(6, -90), (-4, -120), (6, -156)], 17, 15)],
                 roads=[[(-130, -70), (-70, -14), (0, 1), (62, 14), (130, 72)], [(-130, -70), (-64, -92), (0, -74), (70, -76), (124, -22), (130, 72)], [(-130, -70), (-126, 26), (-70, 78), (0, 73), (70, 86), (130, 72)]],
                 dep=[('gold', -30, 34), ('gold', 32, -32), ('iron', -34, 104), ('iron', 34, -104), ('stone', -40, -46), ('stone', 42, 48), ('gold', -166, 104), ('gold', 166, -104), ('stone', -110, 60), ('stone', 112, -58), ('iron', -60, -130), ('iron', 60, 130)]),
    # ridges: (line, half width, height). Each kingdom sits in a mountain bowl with one main gate and a back trail, around a mountain lake.
    'crown': dict(seed=4, land='high', water=tarn, fords=[], bridges=[], bases=[(-132, -74), (132, 76)], hills=[(-10, 122, 30, 13), (10, -122, 30, 13)],
                  ridges=[([(-206, 14), (-160, 12), (-112, 4)], 14, 15), ([(-64, -22), (-54, -60), (-62, -102)], 14, 15), ([(206, -12), (160, -10), (112, -2)], 14, 15), ([(64, 24), (54, 62), (62, 104)], 14, 15)],
                  roads=[[(-132, -74), (-88, -10), (-44, 38), (44, -36), (88, 12), (132, 76)], [(-132, -74), (-94, -118), (-52, -126), (48, -68), (88, 12), (132, 76)], [(-132, -74), (-88, -10), (-48, 72), (52, 128), (94, 120), (132, 76)]],
                  dep=[('gold', -60, 60), ('gold', 60, -58), ('iron', -140, 60), ('iron', 140, -58), ('stone', -30, -44), ('stone', 30, 44), ('gold', -174, 112), ('gold', 174, -110), ('stone', -96, 112), ('stone', 96, -110), ('iron', 20, 90), ('iron', -20, -90)]),
    # two long walls that overlap, so the open road winds; three green pools in the red sand
    'canyon': dict(seed=5, land='green', water=oasis, fords=[], bridges=[], bases=[(-136, -72), (136, 74)], hills=[(-190, 90, 12, 34), (192, -88, 12, 34), (-104, 60, 15, 10), (104, -58, 15, 10)],
                   ridges=[([(-62, 156), (-70, 104), (-62, 48)], 14, 15), ([(-64, 8), (-54, -40), (-64, -92)], 14, 15), ([(62, -156), (70, -102), (62, -46)], 14, 15), ([(64, -6), (54, 42), (64, 94)], 14, 15)],
                   roads=[[(-136, -72), (-96, 24), (-60, 28), (-24, 24), (24, -24), (60, -26), (96, -20), (136, 74)], [(-136, -72), (-90, -118), (-58, -122), (-14, -70), (14, 72), (58, 124), (92, 120), (136, 74)]],
                   dep=[('gold', -26, 60), ('gold', 26, -58), ('iron', -30, -34), ('iron', 30, 36), ('stone', -100, 100), ('stone', 100, -98), ('gold', -168, 40), ('gold', 170, -38), ('stone', -20, -120), ('stone', 20, 122), ('iron', -110, 10), ('iron', 112, -8), ('gold', -8, 128), ('gold', 8, -128)]),
    # open sea along two sides, with coves, islands and a way round the mountains
    'coast': dict(seed=6, land='coast', water=sea, fords=[], bridges=[], bases=[(-124, -14), (84, 82)], hills=[(-190, 90, 12, 34), (-90, 134, 34, 11), (48, -14, 14, 9)],
                  ridges=[([(-24, 156), (-16, 112), (-20, 74)], 15, 16), ([(-14, 40), (-22, 10), (-10, -22)], 13, 15)],
                  dep=[('gold', -40, -118), ('gold', 60, -112), ('gold', 165, -30), ('gold', 163, 62), ('gold', -60, 60), ('gold', 40, 34), ('stone', -56, -24), ('stone', 24, 60), ('iron', -70, 104), ('iron', 34, -44), ('stone', -164, 60), ('stone', 90, -20), ('iron', 26, 128), ('iron', -174, -36)],
                  roads=[[(-124, -14), (-62, 28), (-18, 57), (32, 62), (84, 82)], [(-124, -14), (-60, -40), (-6, -42), (50, -40), (88, 10), (84, 82)], [(-124, -14), (-126, 70), (-70, 88), (-18, 57), (40, 98), (84, 82)]]),
}
from maps import MORE; MAPS.update(MORE)
def battlefield(name):
    if os.environ.get('RESUME') and os.path.exists(os.path.join(RAW, f'm_{name}.map.json')) and all(os.path.exists(os.path.join(RAW, f'm_{name}_{r}{c}.png')) for r in range(ROWS) for c in range(COLS)): return
    m = dict(MAPS[name]); water = m['water']; land = m['land']; bases = m['bases']; m['fords'] = [(float(max(np.linspace(-90, 90, 900), key=lambda q: water(q, fv))), fv) for _, fv in m['fords']]; sd = m['seed']; R = random.Random(sd * 77); sc = clear(); kit.LAND[0] = land; cx = {v: u for u, v in m['fords']}; roads = [[(cx.get(v, u), v) for u, v in r] for r in m['roads']]
    [bpy.data.materials.remove(q) for q in list(bpy.data.materials) if q.name.startswith('terrain')]
    dep = [(k, bu + s * a, bv + s * b) for (bu, bv), s in zip(bases, (1, -1)) for k, a, b in (('gold', 17, -17), ('stone', -19, 15), ('iron', 22, 12), ('gold', -27, -8))] + m['dep']
    near = lambda u, v: min(math.hypot(u - a, v - b) for a, b in bases)
    def rd(u, v): return min(seg((u, v), r) for r in roads)
    hills = list(m['hills']); ridges = m.get('ridges', []); walk = m.get('shallows', [])
    for _ in range(400):  # small knolls break up the open ground, away from towns, roads, deposits and water
        u, v = R.uniform(-MW / 2 + 12, MW / 2 - 12), R.uniform(-MD / 2 + 12, MD / 2 - 12); ra, rb = R.uniform(6, 11), R.uniform(5, 8)
        if near(u, v) > 48 and rd(u, v) > ra + 7 and water(u, v) < -ra - 6 and all(math.hypot(u - a, v - b) > ra + 10 for _, a, b in dep) and all(math.hypot(u - a, v - b) > ra + c + 6 for a, b, c, _ in hills) and all(seg((u, v), l) > w + ra + 4 for l, w, _ in ridges): hills.append((u, v, ra, rb))
        if len(hills) > m.get('knolls', 20): break
    def ford(u, v):  # 0 to 1 inside a shallow crossing: ragged at the sides, as wide as its half width says
        return max([0] + [1 - sm(r * .35, r * 2.7, seg((u, v), (p, q)) + r * 1.25 * n2(u, v, .05, 71 + sd) + r * .55 * n2(u, v, .14, 75 + sd) + r * .15 * n2(u, v, .45, 72)) for p, q, r in walk])
    def dw(u, v):  # signed metres into the water, reduced at fords
        d = water(u, v); return d, max([0] + [1 - sm(4.5, 9, abs(v - b)) for a, b in m['fords']] + [ford(u, v)] * bool(walk)) if d > -2 else 0
    def H(u, v):
        d, f = dw(u, v); z = .05 * n2(u, v, .12, 5 + sd) + .02 * n2(u, v, .5, 1); z -= sm(-1.6, 3.2, d) * lerp(1.9, .24, f) + sm(4, 16, d) * 1.4 * (1 - f)
        if walk and d > .5:  # a crossing lies just under the water, with a few low bars of gravel that stay dry
            k = ford(u, v) * sm(.5, 3.5, d); z -= k * .25; z += k * .36 * sm(.12, .42, n2(u, v, .17, 73 + sd))
        for i, (a, b, ra, rb) in enumerate(hills):
            q = math.hypot((u - a) / ra, (v - b) / rb)
            if q > 1.6: continue
            e = q + .16 * n2(u, v, .10, i * 3 + sd) + .05 * n2(u, v, .4, i)
            if e < 1.15: hh = (3.2 + .26 * min(ra, rb)) * (1 - sm(.15, 1.0, e)) * (1 + .34 * n2(u, v, .16, i + 9)); t = hh / 1.25; g = math.floor(t); hh = 1.25 * lerp(t, g + sm(.25, .8, t - g), .72); z += max(0, hh) + .16 * n2(u, v, 1.1, 4) * min(1, max(0, hh))
        for i, (line, r, top) in enumerate(ridges):
            q = seg((u, v), line) / r
            if q > 1.6: continue
            e = q + .20 * n2(u, v, .09, i * 5 + sd) + .06 * n2(u, v, .4, i)
            if e < 1.1: hh = top * (1 - sm(.05, 1.0, e)) * (1 + .30 * n2(u, v, .13, i + 4)); t = hh / 1.6; g = math.floor(t); z += max(0, 1.6 * lerp(t, g + sm(.25, .8, t - g), .75)) + .22 * n2(u, v, .9, 4) * min(1, max(0, hh))
        return z
    dry = bool(os.environ.get('DRY')); st = 1.6 if dry else .45; NU, NV = round((MW + 12) / st), round((MD + 26) / st); us, vs = np.linspace(-MW / 2 - 6, MW / 2 + 6, NU + 1), np.linspace(-MD / 2 - 18, MD / 2 + 8, NV + 1); t0 = time.time(); Z = np.array([[H(u, v) for u in us] for v in vs], 'f')
    def zat(u, v): i = min(NU - 1, max(0, (u - us[0]) / (us[1] - us[0]))); j = min(NV - 1, max(0, (v - vs[0]) / (vs[1] - vs[0]))); a, b = int(i), int(j); p, q = i - a, j - b; return float((Z[b, a] * (1 - p) + Z[b, a + 1] * p) * (1 - q) + (Z[b + 1, a] * (1 - p) + Z[b + 1, a + 1] * p) * q)
    W3 = lambda u, v, z=0: RT * u + FW * v + Vector((0, 0, z)); br = []
    for bv in m['bridges']: row = [q for q in np.linspace(-90, 90, 900) if water(q, bv) > -1.5]; br.append(((row[0] + row[-1]) / 2, bv, row[-1] - row[0]))
    # walkability on a 1 m world-aligned grid: . open, w water, r rock, o outside
    N_ = 500; g = [['o'] * N_ for _ in range(N_)]; tall = max([0] + [1 for _ in hills + ridges])
    for j in range(N_):
        for i in range(N_):
            x, y = i - N_ / 2 + .5, j - N_ / 2 + .5; u, v = uv(x, y)
            if abs(u) > MW / 2 - EDGE or abs(v) > MD / 2 - EDGE - 1: continue
            z = zat(u, v); on = any(abs(u - a) < L / 2 + 1.5 and abs(v - q) < 1.7 for a, q, L in br); hid = tall and z > -.6 and any(zat(u, v - s) > .45 + s * SE / CE for s in (0, 1, 2, 3, 4.5, 6, 8, 10, 13)); g[j][i] = '.' if on else 'w' if z < -.62 else 'r' if hid else '.'
    at = lambda u, v: g[int(W3(u, v).y + N_ / 2)][int(W3(u, v).x + N_ / 2)] if abs(u) < MW / 2 and abs(v) < MD / 2 else 'o'
    dep = [q for q in dep if all(at(q[1] + a, q[2] + b) == '.' for a in (-4, 0, 4) for b in (-4, 0, 4)) or print('  DROPPED', name, q)]
    RU = []  # abandoned places, painted into the land and solid underfoot
    for _ in range(4000):
        if len(RU) > 6: break
        u, v = R.uniform(-MW / 2 + 15, MW / 2 - 15), R.uniform(-MD / 2 + 15, MD / 2 - 15)
        if near(u, v) > 52 and 5 < rd(u, v) < 40 and all(at(u + a, v + b) == '.' for a in (-6, 0, 6) for b in (-6, 0, 6)) and all(math.hypot(u - a, v - b) > 14 for _, a, b in dep) and all(math.hypot(u - a, v - b) > 60 for a, b, *_ in RU): RU.append((u, v, ('house_stone__abandoned', 'tent__abandoned', 'supply_cart__abandoned')[len(RU) % 3], R.choice((0, 90, 180, 270)), (4.2, 2.2, 1.8)[len(RU) % 3]))
    for u, v, _, _, r in RU:
        p = W3(u, v)
        for j in range(int(p.y + N_ / 2 - r), int(p.y + N_ / 2 + r) + 1):
            for i in range(int(p.x + N_ / 2 - r), int(p.x + N_ / 2 + r) + 1): g[j][i] = 'r'
    a, b = [(int(W3(*q).x + N_ / 2), int(W3(*q).y + N_ / 2)) for q in bases]; far = {a}; todo = [a]  # both kingdoms must be able to walk to each other
    while todo:
        i, j = todo.pop()
        for q in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if q not in far and g[q[1]][q[0]] == '.': far.add(q); todo.append(q)
    print(f'MAP {name} joined {b in far} open {sum(q.count(".") for q in g)} water {sum(q.count("w") for q in g)} deposits {len(dep)} ruins {len(RU)}', flush=True)
    if dry and os.environ['DRY'] != '1':  # a small coloured plan of the whole map
        im = bpy.data.images.new('dry', MW, MD); px = np.ones((MD, MW, 4), 'f')
        for j in range(MD):
            for i in range(MW):
                u, v = i + .5 - MW / 2, j + .5 - MD / 2; c = at(u, v); q = min(math.hypot(u - a, v - e) for _, a, e in dep); px[j, i, :3] = (1, 0, 0) if near(u, v) < 6 else (1, .85, 0) if q < 3.5 else dict(w=(.1, .4, .8), r=(.4, .36, .33), o=(0, 0, 0)).get(c, (.45, .65, .9) if zat(u, v) < -.15 else (.75, .62, .4) if rd(u, v) < 1.6 else (.12, .32, .1) if m.get('forest') and m['forest'](u, v) else (.35, .6, .25))
        im.pixels.foreach_set(px.ravel()); im.filepath_raw = os.path.join(os.environ['DRY'], name + '.png'); im.file_format = 'PNG'; im.save(); print('ROOM', name, [sum(at(b[0] + x, b[1] + y) == '.' and zat(b[0] + x, b[1] + y) > -.15 for x in range(-44, 45, 4) for y in range(-44, 45, 4) if x * x + y * y < 1936) for b in bases], flush=True); return
    if dry: print('\n'.join(''.join('G' if any(math.hypot(u - q[1], v - q[2]) < 3.5 for q in dep) else 'B' if near(u, v) < 6 else at(u, v) for u in range(-198, 200, 4)) for v in range(146, -148, -6)), flush=True); return
    if b not in far: raise SystemExit(f'{name}: the kingdoms cannot reach each other')
    TR = []; cellz = {}
    for _ in range(60000):
        u, v = R.uniform(-MW / 2, MW / 2), R.uniform(-MD / 2, MD / 2); f = n2(u, v, .026, 21 + sd); e = max(abs(u) / (MW / 2), abs(v) / (MD / 2)); nr = near(u, v); deep = 'forest' in m and m['forest'](u, v); f = 1 if deep and R.random() < .8 else -1 if 'forest' in m and nr < 90 and f < .3 else f; grove = 27 < nr < 38 and n2(u, v, .05, 31 + sd) > .06; thin = .45 if land == 'desert' else 1; w = water(u, v); green = land == 'desert' and -9 < w < -2.4
        if nr < 26 or not (f > .20 / thin or e > .955 or grove or green or R.random() < .010) or rd(u, v) < 3.4 or w > -2.4 or zat(u, v) > 2.4 or at(u, v) != '.' and e < .97 or any(math.hypot(u - a, v - q) < 9 for _, a, q in dep) or any(math.hypot(u - a, v - q) < 7 for a, q, *_ in RU): continue
        c = (int(u // 3), int(v // 3))
        if any(math.hypot(u - a, v - q) < 2.9 for i in (-1, 0, 1) for j in (-1, 0, 1) for a, q in cellz.get((c[0] + i, c[1] + j), ())): continue
        k = n2(u, v, .03, 50); s = m.get('woods') or WOODS[land]; s = s[0] if k > .05 else s[1] if k > -.2 else s[2]; cellz.setdefault(c, []).append((u, v)); TR.append((round(u, 2), round(v, 2), R.choice(s) + str(R.randrange(4))))
        if len(TR) >= 1900: break
    # depth and shore distance, two samples a metre, so the game can move the water
    ww, wh = MW * 2, MD * 2; wa = np.zeros((wh, ww, 4), 'f'); wa[..., 3] = 1
    if not land == 'snow':
        for j in range(wh):
            for i in range(ww): u, v = (i + .5) / 2 - MW / 2, (j + .5) / 2 - MD / 2; d = water(u, v); d = lerp(d, min(d, 2.8), ford(u, v)) if walk and d > 2.8 else d; wa[j, i, 0] = min(1, max(0, (d + 6) / 24)); wa[j, i, 1] = min(1, max(0, (-.30 - zat(u, v) + .5) / 3.5)) if d > -5 else 0
    im = bpy.data.images.new('w', ww, wh); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(wa.ravel()); im.filepath_raw = os.path.join(RAW, f'm_{name}.water.png'); im.file_format = 'PNG'; im.save()
    json.dump(dict(name=name, w=MW, d=MD, ppm=MP, n=N_, land=land, grid=[''.join(q) for q in g], trees=TR, deposits=[(k, round(a, 1), round(b, 1)) for k, a, b in dep], bases=bases, roads=roads, sea=any('w' in q for q in g), lap=LAP, cut=[COLS, ROWS]), open(os.path.join(RAW, f'm_{name}.map.json'), 'w'), default=float); print(f'PLAN {name} trees {len(TR)} {time.time() - t0:.0f} s', flush=True)
    if os.environ.get('PLAN'): return

    def mask(u, v, z):
        d = water(u, v); w = 1 - sm(.9, 3.0, rd(u, v) + 1.0 * n2(u, v, .4, 8)); tr = .66 * sm(-.05, .6, n2(u, v, .09, 3 + sd)); b_ = 1 - sm(8, 19, near(u, v) + 5 * n2(u, v, .13, 2)); b_ *= .52 + .30 * n2(u, v, .23, 12) + .16 * n2(u, v, .7, 13); return (max(w * (.80 + .28 * n2(u, v, .55, 14)), tr * .55, b_) if z < 1.2 else .25, max(sm(-2.6, .3, d + 1.6 * n2(u, v, .16, 4)) * (.72 + .5 * n2(u, v, .2, 6)), sm(1, 4, d) * .75), 0)
    nv_ = (NU + 1) * (NV + 1); U_, V_ = np.meshgrid(us, vs); P = (np.array(RT)[None] * U_.reshape(-1, 1) + np.array(FW)[None] * V_.reshape(-1, 1)).astype('f'); P[:, 2] = Z.ravel(); q = np.arange(nv_).reshape(NV + 1, NU + 1); F_ = np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new('Ground'); me.vertices.add(nv_); me.vertices.foreach_set('co', P.ravel()); me.loops.add(F_.size); me.loops.foreach_set('vertex_index', F_.ravel().astype('i')); me.polygons.add(len(F_)); me.polygons.foreach_set('loop_start', np.arange(0, F_.size, 4).astype('i')); me.polygons.foreach_set('use_smooth', np.ones(len(F_), bool)); me.update(calc_edges=True)
    mk = np.array([(*mask(float(u), float(v), float(z)), 1) for u, v, z in zip(U_.ravel(), V_.ravel(), Z.ravel())], 'f'); me.attributes.new('Mask', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', mk.ravel()); me.attributes.new('Tint', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.ones(nv_ * 4, 'f')); me.materials.append(material('terrain')); o = bpy.data.objects.new('Ground', me); sc.collection.objects.link(o)
    MK = mk[:, :2].max(1).reshape(NV + 1, NU + 1); mat = lambda u, v: MK[min(NV, max(0, int((v - vs[0]) / (vs[1] - vs[0])))), min(NU, max(0, int((u - us[0]) / (us[1] - us[0]))))]; lib = {}
    def put(n, u, v, rot, k=1, z=None):
        if n not in lib: lib[n] = make(n).col
        e = bpy.data.objects.new(n, None); e.instance_type = 'COLLECTION'; e.instance_collection = lib[n]; e.location = W3(u, v, zat(u, v) if z is None else z); e.rotation_euler[2] = D(rot); e.scale = [k] * 3; sc.collection.objects.link(e)
    for u, bv, L in br: n = math.ceil((L + 3) / 8.4); [put('pontoon_bridge', u + (i - (n - 1) / 2) * 8.4, bv, -45, 1, -.52) for i in range(n)]
    for u, v, n, rot, _ in RU: put(n, u, v, rot)
    TU = []; blade = {'snow': ('straw', 'leaf'), 'desert': ('straw', 'leaf2'), 'spring': ('leaf2', 'leaf', 'leaf2', 'leaf')}.get(land, ('leaf', 'leaf2', 'leaf2', 'leaf'))
    for i in range(14):
        q = B(40 + i); [q.grass((q.r.uniform(-1.3, 1.3), q.r.uniform(-1.3, 1.3), 0), 15, q.r.uniform(.12, .38), .16, q.r.choice(blade)) for _ in range(12)]; c = bpy.data.collections.new(f'tuft{i}'); c.objects.link(bpy.data.objects.new(f'tuft{i}', q.mesh(f'tuft{i}'))); TU.append(c)
    for _ in range(int(34000 * {'snow': .22, 'desert': .16}.get(land, 1))):
        u, v = R.uniform(-MW / 2, MW / 2), R.uniform(-MD / 2 - 4, MD / 2)
        if mat(u, v) < .42 and zat(u, v) > -.25: e = bpy.data.objects.new('t', None); e.instance_type = 'COLLECTION'; e.instance_collection = R.choice(TU); e.location = W3(u, v, zat(u, v)); e.rotation_euler[2] = R.uniform(0, 6); e.scale = [R.uniform(.7, 1.3)] * 3; sc.collection.objects.link(e)
    dull = land in ('snow', 'desert')
    for _ in range(6500):
        u, v = R.uniform(-MW / 2, MW / 2), R.uniform(-MD / 2, MD / 2); d = water(u, v); dry_ = d < -3 and rd(u, v) > 3
        if -.9 < d < 1.1 and all(math.hypot(u - a, v - q) > 14 for a, q in m['fords'] + [b_[:2] for b_ in br]) and all(seg((u, v), (p, q)) > r + 6 for p, q, r in walk): R.random() < .8 and put(R.choice(['reeds', 'reeds', 'rocks']), u, v, R.uniform(0, 360), R.uniform(.35, .75))
        elif dry_ and not dull and n2(u, v, .13, 9) > .12 and R.random() < .55: put('flowers', u, v, R.uniform(0, 360), R.uniform(.6, 1))
        elif dry_ and zat(u, v) > .5 and R.random() < .35 or dry_ and dull and R.random() < .06: put('rocks', u, v, R.uniform(0, 360), R.uniform(.4, .9))
        elif dry_ and land != 'snow' and near(u, v) > 24 and R.random() < .07: put('bush', u, v, R.uniform(0, 360), R.uniform(.5, .9))
    pb = B(77); pb.ao = False; pb.pebbles(6000, lambda: tuple(W3(R.uniform(-MW / 2, MW / 2), R.uniform(-MD / 2, MD / 2)))[:2], lambda x, y: zat(*uv(x, y)), (.03, .11)); o = bpy.data.objects.new('Peb', pb.mesh('Peb')); sc.collection.objects.link(o)
    w_, h_ = MW * MP, round(MD * SE * MP); setup(sc, w_, h_, False, SPP); cam = iso_cam(sc, (0, 0, 0), MW); cam.data.clip_end = 1400; cam.location = Vector((0, 0, 0)) + VD * 600; sc.render.image_settings.file_format = 'PNG'; sc.view_settings.exposure = .95; t1 = time.time(); rn = sc.render; rn.use_border = rn.use_crop_to_border = True
    only = os.environ.get('PIECE')
    for r in range(ROWS):
        for c in range(COLS):
            f = os.path.join(RAW, f'm_{name}_{r}{c}.png')
            if only and only != f'{r}{c}' or os.environ.get('RESUME') and os.path.exists(f): continue
            x0, x1, y0, y1 = w_ * c // COLS - LAP, w_ * (c + 1) // COLS + LAP, h_ * r // ROWS - LAP, h_ * (r + 1) // ROWS + LAP; rn.border_min_x, rn.border_max_x, rn.border_min_y, rn.border_max_y = max(0, x0) / w_, min(w_, x1) / w_, 1 - min(h_, y1) / h_, 1 - max(0, y0) / h_
            rn.filepath = f + '.part.png'; bpy.ops.render.render(write_still=True); os.replace(f + '.part.png', f); print(f'GROUND {name} {r}{c} {time.time() - t1:.0f} s', flush=True)


SKIP = os.environ.get('SKIP', '').split(',')
if __name__ == '__main__':
    for job in sys.argv[sys.argv.index('--') + 1:]:
        try:
            if job.startswith('map:'): battlefield(job[4:])
            elif job.startswith('unit:'): k = job[5:]; unit_sheet(k, {**UNITS, **BOSSES, **SPECIAL}[k])
            elif job.startswith('wall:'): wall(job[5:])
            elif job.startswith('build:'): k = job[6:]; ground_sheet(f'b_{F}_try_{k}', [(f'{k}.{F}', {**B_AZ, **B_NEW}[k], 0, 1)], ppm=HOUSE)  # one building, for a quick look
            elif job.startswith('realm:'): realm(*(lambda q: (q[0], q[1].split(',') if len(q) > 1 else None))(job[6:].split(':')))
            elif job.startswith('phase:'): phases(job[6:].split(','))
            elif job.startswith('rigs:'): rigs(job[5:].split(','))
            elif job.startswith('engine:'): engine(job[7:], ENGINES[job[7:]])
            elif job == 'units': [unit_sheet(k, n) for k, n in UNITS.items()]; F == 'crimson' and [unit_sheet(k, n) for k, n in BOSSES.items()]
            else: globals()[job]()
        except Exception: import traceback; traceback.print_exc(); print('JOBFAIL', job, flush=True)
