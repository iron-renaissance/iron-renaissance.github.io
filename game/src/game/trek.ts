/** Survival as an endless journey: a land, some waves, then everybody packs up and moves on. No imports from the browser, so tests can use this file. */
import { MAPS, READY, RES, UNITS } from './data.ts'
import type { Cost, Res } from './data.ts'
import { KINGDOMS } from './rivals.ts'
import { newLords } from './lords.ts'
import type { Lord } from './lords.ts'
import type { Setup, State, Team, Unit, World } from './sim.ts'

/** How an army fights. `like` says how much more or less it wants of a soldier. */
export interface Style { name: string; text: string; strength: number; from?: number; sides?: boolean; like: (t: string) => number }
const cls = (t: string) => UNITS[t].cls, dear = (t: string) => Object.values(UNITS[t].cost as Cost).reduce((a, b) => a + b, 0)
export const STYLES: Record<string, Style> = {
  mixed: { name: 'Mixed army', text: 'A bit of everything.', strength: 1, like: () => 1 },
  horde: { name: 'Horde', text: 'Very many weak soldiers.', strength: 1.05, like: t => UNITS[t].engine ? .1 : dear(t) < 110 ? 4 : .15 },
  iron: { name: 'Iron guard', text: 'Few soldiers, but strong ones.', strength: 1, from: 2, like: t => ['heavy', 'knight', 'swordsman', 'musketeer'].includes(t) ? 5 : dear(t) < 110 ? .25 : 1 },
  riders: { name: 'Riders', text: 'Fast horses. Bring spears.', strength: .95, from: 2, like: t => cls(t) === 'cavalry' ? 9 : 1 },
  bows: { name: 'Bows and guns', text: 'They shoot from far away.', strength: 1, like: t => cls(t) === 'ranged' && !UNITS[t].fly ? 6 : .6 },
  engines: { name: 'Siege train', text: 'Rams, catapults and cannon.', strength: 1.05, from: 3, like: t => cls(t) === 'siege' ? 6 : 1 },
  sides: { name: 'From all sides', text: 'They come from three places at once.', strength: .95, from: 2, sides: true, like: () => 1 },
}
export const GIFTS: Record<string, { text: string; res?: Cost; men?: string[] }> = {
  wood: { text: '700 wood waits there', res: { wood: 700 } }, stone: { text: '600 stone waits there', res: { stone: 600 } }, gold: { text: '500 gold waits there', res: { gold: 500 } }, iron: { text: '400 iron waits there', res: { iron: 400 } }, food: { text: '900 food waits there', res: { food: 900 } },
  friends: { text: 'Six swordsmen join you', men: ['swordsman', 'swordsman', 'swordsman', 'swordsman', 'swordsman', 'swordsman'] }, families: { text: 'Six villagers join you', men: ['villager', 'villager', 'villager', 'villager', 'villager', 'villager'] }, bows: { text: 'Six archers join you', men: ['archer', 'archer', 'archer', 'archer', 'archer', 'archer'] },
}
/** A road to the next land. */
export interface Road { map: string; foe: string; style: string; waves: number; /** Strength of its waves against the usual. */ hard: number; /** Who leads the last wave. */ lords: Lord[]; gift: string; seed: number }
export interface Trek { /** Which land this is, from 1. */ land: number; /** Waves beaten here, and in all lands before. */ held: number; before: number; road: Road; /** Lands seen, newest last. */ past: string[]; /** Seconds played before this land. */ played: number; /** Battle time at which the great army arrives, once the last wave is beaten. */ host?: number; /** Kinds of enemies met so far, so that a new one can be announced. */ met?: string[]; /** Machine parts taken from bosses, and how many machines were built from them. */ parts?: string[]; built?: number; /** How often the great army has been joined by more. */ more?: number; roads?: Road[] }
export interface Traveller { t: string; hp: number; rk: number; kills: number; name?: string }
/** What goes along to the next land. */
export interface Carry { trek: Trek; king: number; people: Traveller[]; team: Pick<Team, 'res' | 'tier' | 'cards' | 'tech' | 'gathered' | 'lost' | 'killed' | 'purse' | 'god'>; hero?: { rk: number; kills: number }; powers: State['powers'] }

/** Seconds to pack up before the great army comes. */
export const PACK = 180
/** How near the King people must stand to leave with him. */
export const NEAR = 45
const pick = <T>(l: T[], rnd: () => number) => l[Math.min(l.length - 1, Math.floor(rnd() * l.length))]
/** Two to six waves: short and hard, or long and easier. */
export function newRoad(land: number, past: string[], rnd: () => number, not?: Road): Road {
  const seen = past.slice(-Math.min(9, READY.length - 3)), maps = READY.filter(m => !seen.includes(m) && m !== not?.map), styles = Object.keys(STYLES).filter(s => (STYLES[s].from ?? 1) <= land && s !== not?.style)
  let waves = 2 + Math.floor(rnd() * 5); if (not && waves === not.waves) waves = waves > 3 ? waves - 2 : waves + 2; if (land === 1) waves = Math.min(4, Math.max(3, waves))
  return { map: pick(maps, rnd), foe: pick(Object.keys(KINGDOMS).filter(k => k !== not?.foe), rnd), style: pick(styles, rnd), waves, hard: Math.round((1.45 - waves * .11) * 100) / 100, lords: newLords(land, rnd), gift: pick(Object.keys(GIFTS).filter(g => g !== not?.gift), rnd), seed: Math.floor(rnd() * 1e9) }
}
export const feel = (r: Road) => r.waves < 4 ? 'Short and hard' : r.waves > 4 ? 'Long, with weaker waves' : 'Neither short nor long'
/** The first land: the map and rival the player chose. */
export function firstTrek(q: Setup, rnd: () => number): Trek { const road = newRoad(1, [], rnd); if (READY.includes(q.map) || Object.values(MAPS).some(m => m.file === q.map)) road.map = q.map; road.foe = q.rival ?? road.foe; return { land: 1, held: 0, before: 0, road, past: [road.map], played: 0 } }
/** The strength of a wave, as the number it would have in one long battle. Every new land adds a step, because everybody you saved is still with you. */
export const force = (t: Trek) => 1 + (t.before + t.held) * .9 + (t.land - 1) * 2.5

/** Who can leave now: everybody close to the King, on land or in the air. Ships cannot come. */
export function ready(W: World): { go: Unit[]; late: Unit[]; ships: number } {
  const k = W.king(0), go: Unit[] = [], late: Unit[] = []; let ships = 0; if (!k) return { go, late, ships }; const at = (u: Unit): { x: number; y: number } => (u.in && (W.uid.get(u.in) ?? W.bid.get(u.in))) || u, c = at(k)
  for (const u of W.s.units) { if (u.team || u === k || u.t === 'decoy' || u.hp <= 0) continue; if (UNITS[u.t].naval) { ships++; continue } const p = at(u); (Math.hypot(p.x - c.x, p.y - c.y) <= NEAR ? go : late).push(u) } return { go, late, ships }
}
/** How much people can carry: a villager more than a soldier, a wagon most of all. */
export const load = (us: Unit[]) => us.reduce((a, u) => a + (u.t === 'wagon' || u.t === 'caravan' ? 500 : u.t === 'villager' ? 40 : UNITS[u.t].engine ? 0 : 15), 400)
export const goods = (T: Team) => RES.reduce((a, r) => a + T.res[r], 0)
/** Everything for the next land, or nothing if the King cannot leave. */
export function depart(W: World, i: number): Setup | null {
  const S = W.s, t = S.trek, road = t?.roads?.[i], k = W.king(0); if (!t || !road || !k || k.bound !== undefined || S.over) return null
  const { go } = ready(W), T = S.teams[0], share = Math.min(1, load(go) / Math.max(1, goods(T))), G = GIFTS[road.gift], res = Object.fromEntries(RES.map(r => [r, Math.floor(T.res[r] * share) + (G.res?.[r] ?? 0)])) as Record<Res, number>, h = go.find(u => u.t === 'general')
  // nobody starts with empty hands: enough for a farm, a house and a lumber mill
  res.wood = Math.max(res.wood, 350); res.food = Math.max(res.food, 250)
  const people: Traveller[] = go.filter(u => u.t !== 'general').map(u => ({ t: u.t, hp: Math.max(.35, u.hp / u.max), rk: u.rk, kills: u.kills })); for (const m of G.men ?? []) people.push({ t: m, hp: 1, rk: 0, kills: 0 }); while (people.filter(p => p.t === 'villager').length < 4) people.push({ t: 'villager', hp: 1, rk: 0, kills: 0 })
  const carry: Carry = { king: Math.max(.5, k.hp / k.max), people, powers: S.powers, hero: h ? { rk: h.rk, kills: h.kills } : undefined, team: { res, tier: T.tier, cards: [...T.cards], tech: { ...T.tech }, gathered: T.gathered, lost: T.lost, killed: T.killed, purse: T.purse, god: T.god }, trek: { met: t.met, parts: t.parts, built: t.built, land: t.land + 1, held: 0, before: t.before + t.held, road, past: [...t.past, road.map], played: t.played + S.time } }
  return JSON.parse(JSON.stringify({ ...S.setup, map: road.map, rival: road.foe, seed: road.seed, prep: 2.5, band: 0, carry })) as Setup
}
/** For the first land of a new journey: nothing carried. */
export const afresh = (q: Setup): Setup => { const { carry, ...rest } = q; return carry ? { ...rest, map: carry.trek.past[0], prep: 3 } : rest }
