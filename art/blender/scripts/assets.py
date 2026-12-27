"""Single entry point: make('castle') or make('castle__ruin')."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import kit
kit.FACTION = os.environ.get('FACTION', 'azure')
from kit import *
import buildings, terrain, units, machines, roster, stages, refs_forest, refs_landmarks, refs_sky, zahran, realms, loot, ox, own
STAGED = [n for n, r in REG.items() if r['cat'] in ('buildings', 'defenses')]
WALLS = ['palisade_wall', 'palisade_gate', 'stone_wall', 'reinforced_wall', 'stone_gate', 'stone_wall_tower', 'stone_bridge', 'timber_bridge']
RUINS = ['fortress', 'watchtower', 'outpost', 'gold_mine', 'quarry', 'house_stone', 'stone_wall', 'stone_gate', 'stone_bridge', 'supply_cart', 'battering_ram', 'cannon', 'catapult', 'siege_tower', 'tent']


import people

def make(name):
    base, _, st = name.partition('__'); a = A(base)
    if st: a.name = name; a.col.name = name
    people.WHO[0] = base; REG[base]['fn'](a); a.finish(); getattr(a, 'after', lambda: 0)()
    if st[:1] == 'd' and st[1:].isdigit(): import breaking; breaking.breaking(a, int(st[1]), len(st) > 2)  # d1-d3 buildings, d11-d31 machines
    elif st: stages.stage(a, st)
    a.col['label'] = label(name); a.col['category'] = REG[base]['cat']; a.col['class'] = REG[base]['kw'].get('cls') or ''
    return a


def label(name): b, _, st = name.partition('__'); return REG[b]['label'] + (f' · {stages.LABELS.get(st, st)}' if st else '')
def names(cat):
    if cat == 'stages': return [f'{n}__{s}' for n in STAGED for s in stages.STAGES]
    if cat == 'wall_damage': return [f'{n}__{s}' for n in WALLS for s in stages.WALL_STAGES]
    if cat == 'ruins': return [f'{n}__abandoned' for n in RUINS]
    return [n for n, r in REG.items() if r['cat'] == cat and r['kw'].get('faction') in (None, kit.FACTION)]
