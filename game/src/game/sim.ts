/** Fixed-step battle simulation. All persistent state lives in `World.s` and is plain JSON. */
import { GENERALS, kingdom, kingdomId, rivalOf } from './rivals.ts'
import { SKY, skyAt } from './weather.ts'
import { COURT, OWN_BUILDS, ownBuild, ADAPT, FRIGHT, ownKind, SWEEP, blend, BOSSES, BUILDS, CARDS, DIFF, folk, GROWS, levelOf, POWERS, RARITY_WEIGHT, RES, SPY, SUPPLY, TAX, TC_SIZE, TECHS, TIER_COST, TIER_TIME, UNITS, WARY, YIELD } from './data.ts'
import type { Cls, Cost, Level, Mods, Res } from './data.ts'
import { keyOf, PARTS, partsOf, REACH as ROUND, SECRET, spoil } from './craft.ts'
import { firstTrek, force, newRoad, PACK, STYLES } from './trek.ts'
import type { Carry, Trek } from './trek.ts'
import { OATH, OLD, TRICK, TRICKS, vigour } from './lords.ts'
import type { Lord } from './lords.ts'
import { Grid, HALF, N, cell, rectDist, SWIM } from './path.ts'
import type { Rect } from './path.ts'
import { SMOKE, Stage } from './story.ts'
import type { StoryState } from './story.ts'

export const DT = 1 / 20
export type NodeKind = 'tree' | 'gold' | 'stone' | 'iron' | 'beast' | 'find'
/** Food carried by each kind of animal. */
export const MEAT: Record<string, number> = { sheep: 100, cow: 220, deer: 130 }
export interface MapData { name: string; w: number; d: number; ppm: number; n: number; grid: string[]; trees: [number, number, string][]; deposits: [string, number, number][]; bases: [number, number][] }
/** Gold in the King's purse, and what it buys. */
export const PURSE = { start: 200, cap: 250, gain: .25, guards: 75, hall: 200 }
/** How much hurt an animal takes before it falls. */
export const PREY: Record<string, number> = { sheep: 18, deer: 26, cow: 45 }
/** Enemies needed within 8 m, and seconds to take him. */
/** How far everybody stays from the other side's hall during the peace, in metres. */
export const KEEP = 75
export const CAPTURE = { foes: 4, time: 9 }
/** Seconds without a hall before someone gives the King away, and how often after that. */
export const BETRAY = { after: 180, every: 45 }
export interface Setup { /** Survival: who and what came along from the last land. */ carry?: Carry; /** "Fits you": the player's strength when the battle began, 0 to 4. */ skill?: number; /** Two people play: the other side is a friend, not the computer. */ friend?: boolean; mode: 'Conquest' | 'Survival' | 'King Hunt' | 'Castle Siege' | 'Story'; /** Story: which mission. */ mission?: number; map: string; difficulty: string; supply: string; seed: number; tutorial?: boolean; /** Minutes before the rival attacks or the first wave comes. */ prep?: number; /** Kingdom level both sides start at. */ town?: number; /** The whole map is known from the start. */ open?: boolean; /** Your kingdom, and the one you face. */ me?: string; rival?: string; /** Extra soldiers each side starts with. */ band?: number; /** Most people a kingdom may have. */ limit?: number; /** Each kingdom has its own strength. */ powers?: boolean; /** Mills drive the workshops and big guns. */ mills?: boolean; /** The deposits around both towns lie somewhere new in every battle. */ fresh?: boolean; /** A King may raise his banner. */ brave?: boolean; /** Kings leave footprints the other side can follow. */ clues?: boolean; /** Supplies, lost soldiers and healing wells lie on the map. */ finds?: boolean; /** Old fortresses to occupy, with loot beside them. */ forts?: boolean; /** Rain, fog and night come and go. */ weather?: boolean; /** Each side has a named general with two abilities. */ heroes?: boolean; /** Spies in the enemy's clothes. */ spies?: boolean; /** The day, for the daily challenge. */ daily?: string; /** Castle Siege: what the player does. */ siege?: 'Attack' | 'Defend' }
export interface Order { k: 'move' | 'amove' | 'attack' | 'gather' | 'build' | 'hold' | 'patrol' | 'enter' | 'hunt' | 'guard'; x?: number; y?: number; x2?: number; y2?: number; id?: number; g?: number }
export interface Unit { /** Survival ships: when they came, from where, and where they land. */ came?: number; home?: [number, number]; land?: [number, number]; /** Ships: where and since when she has been trying to get on, and until when she may squeeze past others. */ jam?: [number, number, number]; slip?: number;
  id: number; t: string; team: number; x: number; y: number; hp: number; max: number; dir: number; o: Order | null; q: Order[]; path: number[] | null; pi: number; br?: boolean
  cd: number; an: 'idle' | 'walk' | 'act'; at: number; tg: number; gx: number; gy: number; hold?: boolean; job?: { id: number; r: Res }; /** Work left to fetch meat, taken up again afterwards. */ was?: { id: number; r: Res }; ph: 'go' | 'work' | 'back' | 'in' | 'dig' | 'out'; hid?: boolean; in?: number; tun?: number; cov?: boolean; loud?: number; tn?: { k: number; x: number; y: number; w: number }; haul?: 'wood' | 'stone'; job2?: { t: number; to: number; left: number; trip: number; next?: 'wood' | 'stone' }; car: { r: Res; n: number } | null; wt: number
  kills: number; rk: number; st: number; hw: number; ht: number; rp: number; slow: number; /** A boss: his trick, and whether he has risen already. */ trick?: string; risen?: boolean; /** Takes half the damage until this time. */ ward?: number; spot?: [number, number]; female?: boolean; charge?: number; /** The King's banner is up. */ banner?: boolean; /** A spy: in the enemy's clothes until this time, may dress up again from this time, and how long he has listened. */ mask?: number; dress?: number; heard?: number; /** King Hunt: the side that holds him, and whether they are walking him home right now. */ bound?: number; led?: boolean; /** Story: somebody with a name, scenery that takes no orders and cannot be hurt, and a coat of another colour than his side wears. */ name?: string; still?: boolean; coat?: string; /** In the water right now, and whether his way leads through water. */ swim?: boolean; ford?: boolean
}
export interface QItem { k: 'unit' | 'tech' | 'tier'; t: string; p: number; loop?: boolean }
export interface Building { /** Homes: seconds since the last person came out. */ born?: number; id: number; t: string; team: number; x: number; y: number; w: number; d: number; rot: number; hp: number; max: number; p: number; q: QItem[]; rx?: number; ry?: number; rid?: number; cd: number; node?: number; wk: number; tier?: number; ruin?: number; link?: number; /** Tunnel mouths are secret: when the other side found this one. */ found?: number; /** Story scenery: cannot be hurt, used or pulled down. */ still?: boolean }
export interface Node { id: number; k: NodeKind; v: string; x: number; y: number; amt: number; busy?: number; /** Animals: home, next step, heading, pause and whether it has been killed. */ hx?: number; hy?: number; tx?: number; ty?: number; a?: number; w?: number; run?: number; dead?: boolean; hp?: number; /** Seconds of hard running left behind it, and the side whose soldiers killed it. */ worn?: number; by?: number }
export interface Shot { x: number; y: number; sx: number; sy: number; tx: number; ty: number; h0: number; t: number; T: number; k: string; dmg: number; team: number; tgt: number; src: number; splash: number; vs?: Partial<Record<Cls | 'building', number>>; pierce?: number }
export interface Team { /** Playing with a friend: the decrees this side may choose from. The battle does not wait. */ deck?: string[] | null; res: Record<Res, number>; tier: number; cards: string[]; tech: Record<string, number>; gathered: number; lost: number; killed: number; /** Admin switches: endless money, instant work, no population limit, nothing can hurt you, whole map in view. */ god?: Partial<Record<'money' | 'fast' | 'people' | 'safe' | 'map', boolean>>; /** The King's own gold, kept apart from the treasury. */ purse?: number; /** Seconds without a finished hall. */ exile?: number; /** A spy has read the other side's plans: their town is in view until this time. */ plans?: number; /** How often plans were read. */ stolen?: number; /** How far enemies are towards capturing the King, 0 to 1. */ grip?: number; /** The general: when each ability can be used again and until when it works, and when he comes back after falling. */ hero?: { charge: number; wall: number; chargeTo: number; wallTo: number; back?: number; kills: number; rk: number }; /** Where the enemy last saw the King. */ trail?: { x: number; y: number; t: number } }
export interface Wave { /** What joins the enemy for the first time in the coming wave. */ fresh?: string; n: number; next: number; active: boolean; comp: Record<string, number>; from: number[]; boss?: string; /** Survival journey: who leads the coming wave. */ lords?: Lord[]; /** Ships that come with it, on maps with enough water, and their way in: open sea first, then the landing place. */ sea?: { ships: Record<string, number>; from: [number, number]; to: [number, number] } }
export interface PowerSlot { id: string; charges: number; until: number }
export interface State { /** Survival: the journey from land to land. */ trek?: Trek; /** The story mission being played. */ story?: StoryState; /** Footprints of the Kings, with the Clues switch on. */ marks?: Mark[];
  v: 2; setup: Setup; time: number; tick: number; rng: number; nid: number; teams: Team[]; units: Unit[]; blds: Building[]; nodes: Node[]; shots: Shot[]; wave: Wave; council: string[] | null; round: number; powers: PowerSlot[]
  buffs: { iron: number; ambush: number }; px: Record<string, number>; over: null | { win: boolean; why: string; /** How the losing King went: it decides the reward. */ how?: End_ }; /** Fighting strength of both sides, noted every ten seconds. */ log?: [number, number][]; seen: string; seen1?: string; seenBy: Record<string, number>; ai: { t: number; thr: number; last: number; /** When he may train the next spy. */ spy?: number; rounds?: number; scout?: number; finder?: number; /** When enemies were last seen at his buildings. */ hit?: number; /** "Fits you": the level during this battle, 0 to 4. */ skill?: number; skillAt?: number; /** Player's soldiers he has seen lately, and of which kinds. */ foe?: number; know?: Record<string, number>; /** The wall towards the enemy: material, angle, next piece. */ wall?: { t: string; a: number; i: number }; /** Where a harbour fits, or null. */ dock?: [number, number] | null; /** Square metres of water his ships can reach from there. */ sea?: number; /** Soldiers on their way by boat or by air. */ land?: { id: number; ph: number; x: number; y: number; ax: number; ay: number; t: number; men: number[] }; /** The same by wagon. */ cart?: { id: number; ph: number; x: number; y: number; ax: number; ay: number; t: number; men: number[] }; /** When he looks at the player's town from the air again, and whether the player was told about this flight. */ eye?: number; eyed?: boolean; /** When he last turned back. */ back?: number }; tut?: number; glide: { t: number; x: number; y: number; cd: number; team?: number } | null; /** The same for the second side. */ glide1?: { t: number; x: number; y: number; cd: number; team?: number } | null
}
export type Ev = { /** Only for the screen of this side. */ to?: number; k: string; x?: number; y?: number; t?: string; team?: number; s?: string; n?: number; id?: number }

/** The ground a mine needs on each deposit. */
const ORE: Record<string, [number, number]> = { gold: [10, 9], iron: [10, 9], stone: [11, 9] }
export const sizeOf = (t: string, rot = 0, tier = 1): [number, number] => { const [w, d] = t === 'tc' ? TC_SIZE[tier - 1] : [BUILDS[t].w, BUILDS[t].d]; return !isAngled(t) && rot % 2 ? [d, w] : [w, d] }
/** What lies beside an old fortress. */
export const LOOT: Record<string, Cost> = { lootcart: { wood: 100, gold: 50 }, caravan: { food: 100, gold: 100 }, chest: { gold: 150 } }
export const uvToXY = (u: number, v: number): [number, number] => [(u - v) * Math.SQRT1_2, (u + v) * Math.SQRT1_2]
export const FOG = N / 2
const HN = 128
export const isWall = (t: string) => t === 'palisade' || t === 'wall' || t === 'palgate' || t === 'gate'
/** Pieces that may stand at any of 24 angles, 7.5 degrees apart. For these `rot` is the angle, not a quarter turn. */
export const TURNS = 24
/** Square of the radius of the post at each end of a wall. */
const END = 1.1
export const isAngled = (t: string) => isWall(t) || t === 'spikes'
export const angleOf = (rot: number) => rot * Math.PI / TURNS
export const turnOf = (a: number) => ((Math.round(a / Math.PI * TURNS) % TURNS) + TURNS) % TURNS
/** Towers a wall can start from, and the longest single stretch of wall, in metres. */
export const HUBS = ['tower', 'platform', 'archertower', 'ballista', 'cannontower']
export const REACH = 32
/** How far from his hall the computer's wall stands. */
const BELT = 37
export interface Piece { t: string; x: number; y: number; rot: number; ok: boolean; why: string }
export interface End { x: number; y: number; id?: number; /** Width of a tower about to be built here. */ size?: number }
/** Half length and half width of each hull in metres, oars included. Ships are long, so a circle cannot keep them apart. */
export const HULL: Record<string, [number, number]> = { galley: [6.3, 2.3], cog: [5, 2], ketch: [5, 2], barge: [4.2, 1.8], fireship: [4, 1.6], diver: [3.6, 1.5], fishboat: [2.7, 1.3], dock: [6, 6], cannon: [2.1, 1.2], mortar: [1.8, 1.2], organgun: [1.8, 1.2], catapult: [2.1, 1.3], repeater: [2, 1.2], trebuchet: [2.6, 1.7], ram: [2.4, 1.3], warwagon: [2.5, 1.3], wagon: [2.6, 1.2], caravan: [2.6, 1.2], turtle: [2.3, 2.2] }
interface Hull { t: string; x: number; y: number; dir: number }
/** Water left between two hulls (negative: they overlap) and the direction that parts them. */
export function clearance(a: Hull, b: Hull): [number, number, number] {
  const [la, wa] = HULL[a.t] ?? [2.5, 1.5], [lb, wb] = HULL[b.t] ?? [2.5, 1.5], h = la - wa, k = lb - wb, ax = Math.cos(a.dir), ay = Math.sin(a.dir), bx = Math.cos(b.dir), by = Math.sin(b.dir), rx = a.x - b.x, ry = a.y - b.y
  const lim = (v: number, m: number) => Math.max(-m, Math.min(m, v)), dot = ax * bx + ay * by, da = ax * rx + ay * ry, db = bx * rx + by * ry, den = 1 - dot * dot; let i = den > 1e-4 ? lim((dot * db - da) / den, h) : lim(-da, h), j = lim(i * dot + db, k); i = lim(j * dot - da, h); j = lim(i * dot + db, k)
  let dx = rx + ax * i - bx * j, dy = ry + ay * i - by * j, d = Math.hypot(dx, dy); if (d < .01) { const q = Math.hypot(rx, ry); if (q > .01) { dx = rx / q; dy = ry / q } else { dx = -ay; dy = ax } d = 0 } else { dx /= d; dy /= d } return [d - wa - wb, dx, dy]
}
const layer = (t: string) => UNITS[t].fly ? 2 : UNITS[t].naval ? 1 : 0
/** Elbow room: ships and flying machines are much longer than their radius suggests. */
const room = (t: string) => { const l = layer(t), r = UNITS[t].r; return l === 1 ? Math.max(4.2, r * 2.7) : l ? Math.max(2.9, r * 1.75) : r }

/** Who can swim: people without armour or a horse. */
export const SWIMMERS = new Set(['villager', 'militia', 'spearman', 'archer', 'scout'])
export class World {
  s!: State; map: MapData; grid = new Grid(); sea = new Grid(); ev: Ev[] = []
  uid = new Map<number, Unit>(); bid = new Map<number, Building>(); nodeId = new Map<number, Node>()
  /** Every water cell; `sea` keeps hulls a little way off the banks. */ private wet = new Uint8Array(N * N); mods: Mods[] = [{}, {}]; seen = new Uint8Array(FOG * FOG); vis = new Uint8Array(FOG * FOG); seen1 = new Uint8Array(FOG * FOG); vis1 = new Uint8Array(FOG * FOG); woods = new Uint8Array(FOG * FOG); private woodN = -1; fogV = 0; workers = new Map<number, number>()
  private hash: Unit[][] = Array.from({ length: HN * HN }, () => []); private full: Unit[][] = []; private budget = 0; private shared = new Map<number, { x: number; y: number; p: number[]; br: boolean }>(); private gid = 1

  constructor(map: MapData, setup: Setup, saved?: State) {
    this.map = map
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) this.grid.base[j * N + i] = map.grid[j][i] === '.' ? 1 : 0
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) this.wet[j * N + i] = this.grid.wet[j * N + i] = map.grid[j][i] === 'w' ? 1 : 0
    for (let j = 2; j < N - 2; j++) for (let i = 2; i < N - 2; i++) { const c = j * N + i, W = this.wet; this.sea.base[c] = W[c] && W[c - 2] && W[c + 2] && W[c - 2 * N] && W[c + 2 * N] && W[c - N - 1] && W[c - N + 1] && W[c + N - 1] && W[c + N + 1] ? 1 : 0 }
    if (saved) { this.s = saved; const b = atob(saved.seen); for (let i = 0; i < b.length; i++) this.seen[i] = b.charCodeAt(i); if (saved.seen1) { const c = atob(saved.seen1); for (let i = 0; i < c.length; i++) this.seen1[i] = c.charCodeAt(i) } } else this.fresh(setup)
    if (!this.s.nodes.some(n => n.k === 'beast') && this.s.tick < 2) this.stock()
    for (const u of this.s.units) this.uid.set(u.id, u)
    for (const b of this.s.blds) { this.bid.set(b.id, b); if (!b.ruin || b.t === 'fort') this.stamp(b, true) }
    for (const n of this.s.nodes) this.nodeId.set(n.id, n)
    if (this.s.story) this.stage ??= new Stage(this)
    if (setup.weather) this.weather(); this.remod(0); this.remod(1); this.fog()
  }

  // ------------------------------------------------------------ setup and saving
  /** The story mission, if this is one. */
  stage?: Stage
  private fresh(setup: Setup) {
    const D = levelOf(setup), sup = SUPPLY[setup.supply], team = (k: number): Team => ({ res: Object.fromEntries(RES.map(r => [r, Math.round(sup[r] * k)])) as Record<Res, number>, tier: 1, cards: [], tech: {}, gathered: 0, lost: 0, killed: 0 })
    this.s = { v: 2, setup, time: 0, tick: 0, rng: setup.seed >>> 0 || 1, nid: 1, teams: [team(1), team(D.start)], units: [], blds: [], nodes: [], shots: [], wave: { n: 0, next: setup.mode === 'Survival' ? setup.prep === undefined ? 170 : Math.max(20, setup.prep * 60) : 0, active: false, comp: {}, from: [] }, council: null, round: 0, powers: [], buffs: { iron: 0, ambush: 0 }, px: { food: 1, wood: 1, stone: 1.3, iron: 1.6 }, over: null, seen: '', seenBy: {}, ai: { t: 0, thr: 9, last: 0 }, glide: null }
    const lie = setup.fresh ? this.scatter() : this.map.deposits
    for (const [u, v, k] of this.map.trees) { if (setup.fresh && lie.some(q => Math.hypot(q[1] - u, q[2] - v) < 8)) continue; const [x, y] = uvToXY(u, v); this.addNode('tree', k, x, y, k.startsWith('t_oak_large') ? 220 : 130) }
    for (const [k, u, v] of lie) { const [x, y] = uvToXY(u, v); this.addNode(k as NodeKind, k + '_deposit', Math.round(x), Math.round(y), 4500) }
    const sides = setup.mode === 'Story' ? 0 : setup.mode !== 'Survival' ? 2 : 1
    for (let t = 0; t < sides; t++) {
      const [bx, by] = uvToXY(...this.map.bases[t]), x = Math.round(bx), y = Math.round(by), tc = this.addBuilding('tc', x, y, 0, t, 1), dir = t ? 1 : -1; const town = !t && setup.carry ? setup.carry.team.tier : setup.town ?? 1; for (let L = 1; L < town; L++) this.levelUp(tc); const y0 = y - (TC_SIZE[town - 1][1] - 8) / 2; tc.rx = x; tc.ry = y0 - 9
      const king = this.addUnit('king', t, x + 1, y0 - 7); king.dir = -Math.PI / 2; if (setup.carry && !t) { this.arrive(setup.carry, king, x, y0); continue }
      for (let i = 0; i < 6; i++) this.addUnit('villager', t, x - 5 + i * 1.6, y0 - 8.5 - (i % 2))
      for (let i = 0; i < 2 + (['Beginner', 'Easy'].includes(setup.difficulty) ? 2 : 0); i++) this.addUnit('militia', t, x + 6 + i * 1.6, y0 - 7)
      if (setup.heroes) { this.s.teams[t].hero = { charge: 0, wall: 0, chargeTo: 0, wallTo: 0, kills: 0, rk: 0 }; this.general(t, x + 3.5, y0 - 8.5) }
      for (let i = 0; i < (setup.band ?? 0); i++) this.addUnit(i % 3 === 2 ? 'archer' : i % 3 ? 'spearman' : 'militia', t, x - 6 + i % 8 * 1.6, y0 - 11 - Math.floor(i / 8) * 1.6)
      void dir
    }
    if (setup.mode === 'Castle Siege') this.castle()
    if (setup.forts) this.forts()
    if (setup.finds) this.hide()
    const [hx, hy] = uvToXY(...this.map.bases[0]); for (let y = -34; y <= 34; y += 2) for (let x = -34; x <= 34; x += 2) if (x * x + y * y < 1156) this.seen[this.fc(hx + x, hy + y)] = 1
    if (setup.open) { this.seen.fill(1); if (setup.friend) this.seen1.fill(1) } if (setup.mode === 'Story') { this.s.story = Stage.fresh(setup.mission ?? 1); if (!this.s.story.town) for (const T of this.s.teams) for (const r of RES) T.res[r] = 0; this.stage = new Stage(this); this.stage.m.begin(this.stage) } this.ev.length = 0
    if (setup.mode === 'Survival') { if (!setup.tutorial) { this.s.trek = setup.carry?.trek ? { ...setup.carry.trek } : firstTrek(setup, () => this.rnd()); this.s.wave.n = this.s.trek.before } this.planWave(); if (setup.tutorial) this.s.wave.next = 1e12 }
  }
  /** The people who came along stand before the new hall, with all they know and carry. */
  private arrive(c: Carry, king: Unit, x: number, y: number) {
    const T = this.s.teams[0]; Object.assign(T, JSON.parse(JSON.stringify(c.team))); this.s.powers = c.powers.map(p => ({ ...p })); this.remod(0); king.max = this.maxHp(king); king.hp = king.max * c.king
    if (this.s.setup.heroes) { T.hero = { charge: 0, wall: 0, chargeTo: 0, wallTo: 0, kills: c.hero?.kills ?? 0, rk: c.hero?.rk ?? 0 }; this.general(0, x + 3.5, y - 8.5) }
    c.people.forEach((p, i) => { const e = UNITS[p.t].engine, u = this.addUnit(p.t, 0, x - 11 + i % 14 * 1.7, y - (e ? 20 : 10) - Math.floor(i / 14) * 1.8); u.rk = p.rk; u.kills = p.kills; u.max = this.maxHp(u); u.hp = u.max * p.hp })
  }
  save(): State { let b = ''; for (const q of this.seen) b += String.fromCharCode(q); this.s.seen = btoa(b); let c = ''; for (const q of this.seen1) c += String.fromCharCode(q); this.s.seen1 = btoa(c); return this.s }
  rnd() { let t = this.s.rng = this.s.rng + 0x6D2B79F5 | 0; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296 }

  // ------------------------------------------------------------ modifiers
  remod(team: number) {
    const m: Mods = {}; for (const c of this.s.teams[team].cards) for (const [k, v] of Object.entries(CARDS[c].mods ?? {})) m[k] = k[0] === '+' ? (m[k] ?? 0) + v : (m[k] ?? 1) * v
    if (this.s.setup.powers) for (const [k, v] of Object.entries(kingdom(team ? this.s.setup.rival : this.s.setup.me, team).gift.mods)) m[k] = (m[k] ?? 1) * v
    this.mods[team] = m
    for (const u of this.s.units) if (u.team === team) { const n = this.maxHp(u); if (Math.abs(n - u.max) > .5) { u.hp *= n / u.max; u.max = n } }
    for (const b of this.s.blds) if (b.team === team) { const n = this.bMax(b.t, team, b.tier); if (Math.abs(n - b.max) > .5) { b.hp *= n / b.max; b.max = n } }
  }
  mul(team: number, k: string) { return this.mods[team]?.[k] ?? 1 }
  add(team: number, k: string) { return this.mods[team]?.['+' + k] ?? 0 }
  tech(team: number, k: string) { return this.s.teams[team].tech[k] ?? 0 }
  private grp(t: string) { const c = UNITS[t].cls; return c === 'pike' ? 'infantry' : c }
  maxHp(u: { t: string; team: number; rk: number }) { const g = this.grp(u.t); return UNITS[u.t].hp * (g === 'worker' || g === 'royal' ? 1 : this.mul(u.team, 'hp_all')) * this.mul(u.team, 'hp_' + g) * (UNITS[u.t].cls === 'pike' ? this.mul(u.team, 'hp_pike') : 1) * (u.t === 'king' ? this.mul(u.team, 'king') : 1) * (1 + u.rk * .12) * (UNITS[u.t].boss ? this.s.trek ? vigour(this.s.trek.land, this.s.trek.road.lords.length) : 1 + Math.max(0, this.s.wave.n - 10) * .05 : 1) }
  bMax(t: string, team: number, tier = 1) { return BUILDS[t].hp * (t === 'tc' ? 1 + (tier - 1) * .5 : 1) * this.mul(team, 'hp_building') * (1 + .25 * this.tech(team, 'masonry')) }
  range(t: string, team: number) { const d = UNITS[t] ?? BUILDS[t]; return (d.range ?? 0) * (d.proj ? this.mul(team, 'range') * (1 + .1 * this.tech(team, 'ballistics')) * (UNITS[t] && !UNITS[t].engine ? this.air.reach : 1) : 1) }
  /** What the sky does to everybody right now. */
  air = SKY.clear
  /** What a delivered load is worth. The computer's share follows its level. */
  gain(team: number) { return YIELD[this.human(team) ? 0 : team] * (!this.human(team) ? this.level().work : 1) }
  private lv?: { at: number; d: Level }
  /** How the computer plays right now. On "Fits you" this moves a little during the battle as well. */
  level(): Level { const S = this.s; if (S.setup.difficulty !== ADAPT) return DIFF[S.setup.difficulty] ?? DIFF.Normal; const at = S.ai.skill ?? S.setup.skill ?? 1.5; if (this.lv?.at !== at) this.lv = { at, d: blend(at) }; return this.lv.d }
  /** The most people a side may ever have, however many houses it builds. */
  most(team: number) { if (team && this.s.setup.mode === 'Castle Siege' && this.holder() === 1) return 50 /* a castle under siege cannot feed more */; return !this.human(team) ? Math.min(220, this.s.setup.limit || 999) : this.s.setup.limit || 1e9 }
  popCap(team: number) { let n = 0; for (const b of this.s.blds) if (b.team === team && b.p >= 1 && !b.ruin) n += (BUILDS[b.t].pop ?? 0) + (b.t === 'tc' ? (b.tier! - 1) * 6 : 0); const q = Math.round(n * this.mul(team, 'pop')); return !team && this.god(0, 'people') ? 999 : Math.min(this.most(team), q) }
  /** People in training right now: each has a place kept, so two buildings cannot fill the same one. */
  private coming(team: number) { let n = 0; for (const b of this.s.blds) if (b.team === team && b.q.length && b.q[0].k === 'unit' && b.q[0].p > 0) n += UNITS[b.q[0].t].pop; return n }
  pop(team: number) { let n = 0; for (const u of this.s.units) if (u.team === team) n += UNITS[u.t].pop; return n }
  can(team: number, c: Cost) { const r = this.s.teams[team].res; return !!this.god(team, 'money') || RES.every(k => r[k] >= (c[k] ?? 0)) }
  /** News that reads differently for the side it happened to and for the other. */
  private news(e: Ev, team: number, own: string, other: string) { const a = team ? other : own, b = team ? own : other; if (a) this.ev.push({ ...e, to: 0, s: a }); if (b && this.s.setup.friend) this.ev.push({ ...e, to: 1, s: b }) }
  /** Turns the battle round for the second player, who then sees himself as side 0, as every screen expects. The rules only ever run the right way round. */
  swap() {
    const S = this.s, T = this as unknown as { mods: Mods[]; drive: unknown[]; weak: boolean[] }, f = <X extends { team?: number }>(q: X) => { if (q.team !== undefined) q.team = 1 - q.team }
    for (const u of S.units) { f(u); if (u.bound !== undefined) u.bound = 1 - u.bound } for (const q of [S.blds, S.shots, S.marks ?? [], this.ev] as { team?: number }[][]) for (const o of q) f(o); for (const e of this.ev) if (e.to !== undefined) e.to = 1 - e.to; for (const n of S.nodes) if (n.by !== undefined) n.by = 1 - n.by
    S.teams.reverse(); T.mods.reverse(); T.drive.reverse(); T.weak.reverse(); [this.seen, this.seen1] = [this.seen1, this.seen]; [this.vis, this.vis1] = [this.vis1, this.vis]; [S.setup.me, S.setup.rival] = [S.setup.rival, S.setup.me]; [S.glide, S.glide1] = [S.glide1 ?? null, S.glide]; if (S.glide) S.glide.team = 0; if (S.glide1) S.glide1.team = 1
    if (S.log) S.log = S.log.map(([a, b]) => [b, a]); if (S.over) { S.over.win = !S.over.win; S.over.why = S.over.win ? 'The enemy King is dead.' : 'The King is dead.' } this.grid.turned ^= 1; this.sea.turned ^= 1
  }
  /** Whether a person leads this side. */
  human(team: number) { return !team || !!this.s.setup.friend }
  god(team: number, k: 'money' | 'fast' | 'people' | 'safe' | 'map') { return this.s.teams[team].god?.[k] }
  pay(team: number, c: Cost, k = 1) { if (this.god(team, 'money') && k > 0) return; const r = this.s.teams[team].res; for (const q of RES) r[q] = Math.max(0, r[q] - (c[q] ?? 0) * k) }

  // ------------------------------------------------------------ entities
  addNode(k: NodeKind, v: string, x: number, y: number, amt: number) { const n: Node = { id: this.s.nid++, k, v, x, y, amt }; this.s.nodes.push(n); this.nodeId.set(n.id, n); return n }
  /** The soldier this side has in place of the common one. */
  /** What this side calls a building, and whether it has one of its own. */
  built(team: number, t: string) { return ownBuild(kingdomId(team ? this.s.setup.rival : this.s.setup.me, team), t) }
  private court(team: number) { return !!OWN_BUILDS[kingdomId(team ? this.s.setup.rival : this.s.setup.me, team)]?.market }
  kind(team: number, t: string) { return ownKind(kingdomId(team ? this.s.setup.rival : this.s.setup.me, team), t) }
  addUnit(t: string, team: number, x: number, y: number): Unit {
    t = this.kind(team, t)
    if (!UNITS[t].fly) [x, y] = (UNITS[t].naval ? this.sea : this.grid).near(x, y, team); const u: Unit = { id: this.s.nid++, t, team, x, y, hp: 0, max: 0, dir: this.rnd() * 6.28, o: null, q: [], path: null, pi: 0, cd: 0, an: 'idle', at: this.rnd() * 3, tg: 0, gx: x, gy: y, ph: 'go', car: null, wt: 0, kills: 0, rk: 0, st: 0, hw: -1, ht: 0, rp: 0, slow: 0 }
    if (t === 'villager' && u.id % 2) u.female = true
    if (!['worker', 'royal', 'transport', 'siege'].includes(UNITS[t].cls) && this.has('training', team)) { u.rk = 1; u.kills = 3 }
    u.hp = u.max = this.maxHp(u); this.s.units.push(u); this.uid.set(u.id, u); return u
  }
  addBuilding(t: string, x: number, y: number, rot: number, team: number, p = 0): Building {
    const tier = t === 'tc' ? 1 : undefined, [w, d] = sizeOf(t, rot, 1), max = this.bMax(t, team), b: Building = { id: this.s.nid++, t, team, x, y, w, d, rot, hp: p >= 1 ? max : max * .08, max, p, q: [], cd: this.rnd(), wk: 0, tier }
    this.s.blds.push(b); this.bid.set(b.id, b); this.stamp(b, true); this.evict(b); return b
  }
  rect(b: { x: number; y: number; w: number; d: number }): Rect { return { x0: b.x - b.w / 2, y0: b.y - b.d / 2, x1: b.x + b.w / 2, y1: b.y + b.d / 2 } }
  /** Solid part of a building; farms are walkable apart from the cottage. Slanted walls answer with a box around their middle. */
  solid(b: Building): Rect { if (b.t === 'farm') return { x0: b.x - 6.5, y0: b.y - .3, x1: b.x - 3, y1: b.y + 3.2 }; if (isAngled(b.t)) { const a = angleOf(b.rot), l = b.w / 2, h = b.d / 2, X = Math.max(h, Math.abs(Math.cos(a)) * l), Y = Math.max(h, Math.abs(Math.sin(a)) * l); return { x0: b.x - X, y0: b.y - Y, x1: b.x + X, y1: b.y + Y } } return this.rect(b) }
  private cells(r: Rect, f: (c: number) => void) { for (let j = Math.floor(r.y0 + HALF + .01); j < r.y1 + HALF - .01; j++) for (let i = Math.floor(r.x0 + HALF + .01); i < r.x1 + HALF - .01; i++) if (i >= 0 && j >= 0 && i < N && j < N) f(j * N + i) }
  /** Ground cells under a slanted piece. Wide enough that nobody can slip between two cells touching at a corner. Each end is a round post, so two walls that meet leave no gap. */
  private strip(b: { x: number; y: number; w: number; d: number; rot: number }, f: (c: number) => void, more = .3) {
    const a = angleOf(b.rot), ca = Math.cos(a), sa = Math.sin(a), L = b.w / 2 + more, H = Math.max(.76, b.d / 2), R = Math.hypot(L, H); this.cells({ x0: b.x - R, y0: b.y - R, x1: b.x + R, y1: b.y + R }, c => { const x = c % N - HALF + .5 - b.x, y = (c / N | 0) - HALF + .5 - b.y; const p = Math.abs(x * ca + y * sa), q = Math.abs(y * ca - x * sa); if (p <= L && q <= H || more && (p - b.w / 2) ** 2 + q * q <= END) f(c) })
  }
  private stamp(b: Building, on: boolean) {
    const G = this.grid, set = (c: number) => { if (!on && G.occ[c] && G.occ[c] !== b.id) return; /* a neighbour stands there: his wall stays shut */ G.occ[c] = on ? b.id : 0; G.gate[c] = on && BUILDS[b.t].gate && b.p >= 1 ? b.team + 1 : 0 }
    if (isAngled(b.t)) this.strip(b, c => { const o = G.occ[c]; if (on ? o && o !== b.id && !(BUILDS[b.t].gate && isWall(this.bid.get(o)?.t ?? '')) : o && o !== b.id) return; G.taken[c] = on ? 1 : 0; if (b.t !== 'spikes') set(c) })
    else { this.cells(this.rect(b), c => { G.taken[c] = on ? 1 : 0 }); this.cells(this.solid(b), set) }
    if (!on) for (const o of this.s.blds) if (o !== b && isAngled(o.t) && !o.ruin && Math.abs(o.x - b.x) < 12 && Math.abs(o.y - b.y) < 12) this.stamp(o, true)  // pieces that shared ground with it
  }
  private evict(b: Building) { if (b.t === 'spikes') return; const r = this.solid(b); for (const u of this.s.units) if (!u.in && !UNITS[u.t].fly && !UNITS[u.t].naval && rectDist(u.x, u.y, r) < 1 && (rectDist(u.x, u.y, r) < .2 && !isAngled(b.t) || !this.grid.openAt(u.x, u.y, u.team))) { [u.x, u.y] = this.grid.near(u.x, u.y, u.team); u.path = null; u.rp = 0 } }

  // ------------------------------------------------------------ walls
  /** The tower or free wall end nearest a point, so walls meet what is already there. */
  anchor(x: number, y: number, team = 0, r = 3): End {
    let best: End = { x, y }, bd = r; for (const b of this.s.blds) { if (b.team !== team || b.ruin) continue; if (HUBS.includes(b.t)) { const d = Math.max(0, rectDist(x, y, this.rect(b)) - .5); if (d < bd) { bd = d; best = { x: b.x, y: b.y, id: b.id } } } else if (isWall(b.t)) for (const k of [-1, 1]) { const ex = b.x + Math.cos(angleOf(b.rot)) * b.w / 2 * k, ey = b.y + Math.sin(angleOf(b.rot)) * b.w / 2 * k, d = Math.hypot(ex - x, ey - y); if (d < bd) { bd = d; best = { x: ex, y: ey } } } } return best
  }
  /** Which wall the kingdom can raise between towers today. */
  wallKind(team = 0) { return this.locked('wall', team) ? 'palisade' : 'wall' }
  /** Pieces of wall from one point to another. Each is checked, and pieces beyond what the treasury can pay for are refused. */
  span(t: string, from: End, to: End, team = 0): Piece[] {
    const L0 = Math.hypot(to.x - from.x, to.y - from.y); if (L0 < 1) return []; const free = to.id === undefined && !to.size, a0 = Math.atan2(to.y - from.y, to.x - from.x), a = free ? Math.round(a0 / Math.PI * TURNS) * Math.PI / TURNS : a0, c = Math.cos(a), s = Math.sin(a), [w] = sizeOf(t)
    const edge = (id?: number, size = 0) => { const b = id ? this.bid.get(id) : undefined, h = b ? b.w / 2 : size / 2; return h ? h / Math.max(Math.abs(c), Math.abs(s)) - .45 : 0 }, s0 = edge(from.id, from.size), s1 = L0 - edge(to.id, to.size), L = s1 - s0; if (L < .9) return []
    const n = Math.max(1, free ? Math.round(L / w) : Math.ceil(L / w - .06)), step = free ? w : L / n, rot = turnOf(a), out: Piece[] = [], cost = BUILDS[t].cost, R = this.s.teams[team].res; let lock = this.locked(t, team), paid = 0
    for (let i = 0; i < n; i++) { const d = s0 + step * (i + .5), x = from.x + c * d, y = from.y + s * d; let why = lock; if (!why && d + w / 2 > REACH + 3) why = `Walls reach ${REACH} m at a time`; if (!why) why = this.place(t, x, y, rot, team).why; if (!why && !this.god(team, 'money') && RES.some(r => R[r] < (cost[r] ?? 0) * (paid + 1))) why = 'Not enough resources'; if (!why) paid++; out.push({ t, x, y, rot, ok: !why, why }) } return out
  }
  /** Trees that must come down for a building: those on the plot, those crowding it, and those standing in front of it on screen. */
  inTheWay(b: { t: string; x: number; y: number; w: number; d: number; rot: number }): Node[] {
    const wall = isAngled(b.t), q = b as Building, r = this.solid(b.t === 'farm' ? { ...q, t: 'house' } : q), wild = ['lumber', 'treehouse', 'lodge', 'camp'].includes(b.t), side = wild ? 2.6 : wall ? 2.2 : 5, front = wild ? 5 : wall ? 5 : 10, half = (Math.max(b.w, wall ? 2 : b.d) + (wall ? 0 : Math.min(b.w, b.d))) * .36 + 1
    return this.s.nodes.filter(n => { if (n.k !== 'tree') return false; const dx = n.x - b.x, dy = n.y - b.y; if (Math.abs(dx) > 24 || Math.abs(dy) > 24) return false; const d = rectDist(n.x, n.y, r); return d < side || d < front && dx - dy > 0 && Math.abs(dx + dy) * Math.SQRT1_2 < half })
  }

  /** Snap and validate a placement. */
  place(t: string, x: number, y: number, rot: number, team: number): { x: number; y: number; rot?: number; ok: boolean; why: string; node?: number; swap: number[] } {
    { const w = this.ward(team); if (w && Math.hypot(x - w.x, y - w.y) < KEEP) return { x, y, ok: false, why: 'Too near the other town while there is peace', swap: [] } }
    const d = BUILDS[t], G = this.grid, swap: number[] = []; let node: number | undefined
    if (d.needs) { let best: Node | null = null, bd = 9; for (const n of this.s.nodes) if (n.k === d.needs) { const q = Math.hypot(n.x - x, n.y - y); if (q < bd) { bd = q; best = n } } if (!best) return { x: Math.round(x), y: Math.round(y), ok: false, why: `Place on a ${d.needs} deposit`, swap }; x = best.x; y = best.y; node = best.id; if (best.busy) return { x, y, ok: false, why: 'Deposit already in use', swap } }
    const [w, h] = sizeOf(t, rot, 1)
    if (isAngled(t)) return this.placeWall(t, x, y, rot, team, w, h)
    x = Math.round(x - w / 2) + w / 2; y = Math.round(y - h / 2) + h / 2
    if (HUBS.includes(t)) { let bd = 2.6; for (const o of this.s.blds) if (o.team === team && !o.ruin && (o.t === 'palisade' || o.t === 'wall')) { const q = Math.hypot(o.x - x, o.y - y); if (q < bd) { bd = q; x = o.x; y = o.y; swap[0] = o.id } } }  // a tower set on a wall takes the place of one piece
    const out = (why: string) => ({ x, y, ok: false, why, node, swap }), r = this.rect({ x, y, w, d: h }), m = d.cat === 'defence' || d.needs ? 0 : 1; let bad = '', dark = false, wet = 0, dry = 0
    this.cells({ x0: r.x0 - m, y0: r.y0 - m, x1: r.x1 + m, y1: r.y1 + m }, c => {
      const inner = c % N - HALF + .5 > r.x0 && c % N - HALF + .5 < r.x1 && (c / N | 0) - HALF + .5 > r.y0 && (c / N | 0) - HALF + .5 < r.y1
      if (inner && d.shore) { if (this.wet[c]) wet++; else if (G.base[c]) dry++ } else if (inner && !G.base[c]) bad ||= 'Uneven ground or water'
      if (G.taken[c]) { const o = G.occ[c] ? this.bid.get(G.occ[c]) : undefined; if (o && o.team === team && isWall(o.t) && HUBS.includes(t)) { /* towers may straddle their own walls */ } else if (inner || !isWall(o?.t ?? '')) bad ||= 'Too close to another building' }
      if (this.human(team) && !(team ? this.seen1 : this.seen)[this.fc(c % N - HALF, (c / N | 0) - HALF)]) dark = true
    })
    if (d.shore && !bad && (wet < 8 || dry < 8)) bad = 'Build it across the water\'s edge'
    if (bad) return out(bad); if (dark) return out('Unexplored ground')
    if (d.cat !== 'defence' || t === 'tower' || t === 'treehouse') for (const b of this.s.blds) if (b.t === 'tc' && !b.ruin && Math.abs(b.x - x) < 11 + w / 2 && Math.abs(b.y - y) < 9.5 + h / 2) return out('Too close to the town hall')
    for (const n of this.s.nodes) if (n.id !== node && n.k !== 'tree' && n.k !== 'beast' && (rectDist(n.x, n.y, r) < 3.2 || !n.busy && ORE[n.k] && Math.abs(n.x - x) < (w + ORE[n.k][0]) / 2 + 1 && Math.abs(n.y - y) < (h + ORE[n.k][1]) / 2 + 1)) return out('Keep room for a mine here')
    for (const u of this.s.units) if (u.team !== team && rectDist(u.x, u.y, r) < 2) return out('Enemies nearby')
    return { x, y, ok: true, why: '', node, swap }
  }
  /** Like place, but a building that does not quite fit slides to the nearest spot that does, up to sixteen metres away. */
  slide(t: string, x: number, y: number, rot: number, team: number): ReturnType<World['place']> {
    const p = this.place(t, x, y, rot, team), stuck = (q: { why: string }) => /^(Too close|Keep |Uneven)/.test(q.why); if (p.ok || isAngled(t) || !stuck(p)) return p
    if (BUILDS[t].needs) { const q = this.place(t, x, y, rot ^ 1, team); return q.ok ? { ...q, rot: rot ^ 1 } : p } if (BUILDS[t].shore) return p
    for (let r = 1; r <= 16; r++) { let best: typeof p | undefined, bd = 1e9; const n = r * 6; for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2, X = x + Math.cos(a) * r, Y = y + Math.sin(a) * r, d = Math.hypot(X - x, Y - y); if (d >= bd) continue; const q = this.place(t, X, Y, rot, team); if (q.ok) { best = q; bd = Math.hypot(q.x - x, q.y - y) } } if (best) return best } return p
  }
  /** Ground that stays free for buildings: where the hall will grow, and where a mine still has to fit. */
  keeps(x: number, y: number, team: number) {
    const l = this.s.blds.filter(b => b.t === 'tc' && b.team === team && !b.ruin).map(b => ({ x: b.x, y: b.y, w: 22, d: 19 })); for (const n of this.s.nodes) if (ORE[n.k] && !n.busy && (team ? this.seen1 : this.seen)[this.fc(n.x, n.y)]) l.push({ x: n.x, y: n.y, w: ORE[n.k][0], d: ORE[n.k][1] }); return l.filter(q => Math.hypot(q.x - x, q.y - y) < 34)
  }
  /** Walls, gates and spikes: any angle, may touch own towers and walls, and gates take over the pieces they are dropped on. */
  private placeWall(t: string, x: number, y: number, rot: number, team: number, w: number, d: number) {
    const G = this.grid, B = BUILDS[t], swap: number[] = []; rot = ((rot % TURNS) + TURNS) % TURNS
    if (B.gate) {
      const own = this.s.blds.filter(o => o.team === team && !o.ruin && (o.t === 'palisade' || o.t === 'wall')); let a: Building | undefined, bd = 3.5; for (const o of own) { const q = Math.hypot(o.x - x, o.y - y); if (q < bd) { bd = q; a = o } }
      if (a) { const m = a; rot = m.rot; swap.push(m.id); let nx = m.x, ny = m.y; if (w > 5) { const mate = own.filter(o => o !== m && Math.hypot(o.x - m.x, o.y - m.y) < 4.6 && Math.min(Math.abs(o.rot - m.rot), TURNS - Math.abs(o.rot - m.rot)) < 2).sort((p, q) => Math.hypot(p.x - x, p.y - y) - Math.hypot(q.x - x, q.y - y))[0]; if (mate) { swap.push(mate.id); nx = (m.x + mate.x) / 2; ny = (m.y + mate.y) / 2 } } x = nx; y = ny }
    }
    let bad = '', dark = false; const box = { x, y, w, d, rot }, end = (why: string) => ({ x, y, rot, ok: !why, why, node: undefined, swap })
    this.strip(box, c => { if (!G.base[c]) bad ||= 'Uneven ground or water'; if (G.taken[c]) { const o = this.bid.get(G.occ[c]); if (o ? o.team !== team || !isWall(o.t) && !HUBS.includes(o.t) : t !== 'spikes') bad ||= 'Too close to another building' } if (!team && !this.seen[this.fc(c % N - HALF, (c / N | 0) - HALF)]) dark = true }, 0)
    if (bad) return end(bad); if (dark) return end('Unexplored ground')
    for (const o of this.s.blds) if (o.team === team && !o.ruin && !swap.includes(o.id)) { if (isAngled(o.t)) { const q = Math.min(Math.abs(o.rot - rot), TURNS - Math.abs(o.rot - rot)); if (Math.hypot(o.x - x, o.y - y) < (q < 4 ? Math.min(o.w, w) * .5 : .8)) return end('Already built') } else if (HUBS.includes(o.t) && Math.abs(o.x - x) < o.w / 2 && Math.abs(o.y - y) < o.d / 2) return end('Already built') }
    const r = this.solid(box as Building & { t: string } && { ...box, t } as Building); if (!swap.length) for (const n of this.s.nodes) if (n.k !== 'tree' && n.k !== 'beast' && rectDist(n.x, n.y, r) < 3.2) return end('Keep the deposit clear')
    for (const u of this.s.units) if (u.team !== team && !UNITS[u.t].fly && rectDist(u.x, u.y, r) < 2) return end('Enemies nearby'); return end('')
  }
  locked(t: string, team: number) { const d = BUILDS[t], T = this.s.teams[team]; if (T.tier < d.tier) return d.tier > 5 ? 'Not available' : `Unlocks at level ${d.tier}`; if (d.limit && this.s.blds.filter(b => b.t === t && b.team === team && !b.ruin).length >= d.limit) return 'Limit reached'; return '' }
  build(t: string, x: number, y: number, rot: number, ids: number[], queue = false, team = 0): Building | null {
    if (this.locked(t, team) || !this.can(team, BUILDS[t].cost)) return null
    const p = this.place(t, x, y, rot, team); if (!p.ok) return null
    this.pay(team, BUILDS[t].cost); for (const id of p.swap) { const o = this.bid.get(id); if (o) this.removeB(o) }
    const b = this.addBuilding(t, p.x, p.y, p.rot ?? rot, team); this.fell(b); if (p.node) { b.node = p.node; this.nodeId.get(p.node)!.busy = b.id }
    this.order(ids.filter(i => this.uid.get(i)?.t === 'villager'), { k: 'build', id: b.id }, queue, team); this.ev.push({ k: 'place', x: p.x, y: p.y }); return b
  }
  /** Open grass: no water, wall, building or planted field, with room for the animal's body. */
  private pasture(x: number, y: number) { for (const [i, j] of [[0, 0], [.9, 0], [-.9, 0], [0, .9], [0, -.9]]) { const a = Math.floor(x + i + HALF), b = Math.floor(y + j + HALF); if (a < 0 || b < 0 || a >= N || b >= N) return false; const c = b * N + a; if (!this.grid.base[c] || this.grid.taken[c]) return false } return true }
  private stock() {
    const add = (k: string, x: number, y: number, n: number) => { for (let i = 0; i < n; i++) for (let t = 0; t < 30; t++) { const r = 2 + t * .5, px = x + (this.rnd() - .5) * r * 2, py = y + (this.rnd() - .5) * r * 2; if (!this.pasture(px, py)) continue; const b = this.addNode('beast', k, px, py, MEAT[k]); b.hx = x; b.hy = y; b.tx = px; b.ty = py; b.a = this.rnd() * 6.28; b.w = this.rnd() * 6; break } }
    for (const t of [0, 1]) { const [x, y] = uvToXY(...this.map.bases[t]), s = t ? -1 : 1; add('sheep', x + 17 * s, y - 5 * s, 6); add('cow', x - 4 * s, y + 18 * s, 4) }
    const T = this.s.nodes.filter(n => n.k === 'tree'); for (let i = 0; i < 5 && T.length; i++) { const n = T[(i * 97 + 31) % T.length]; add('deer', n.x, n.y, 3) }
  }
  /** Animals graze near home, shy away from people, and stand still once a villager has come for them. */
  private graze() {
    const dt = DT * 4; for (const n of this.s.nodes) {
      if (n.k !== 'beast') continue; if (n.dead) { if (n.by !== undefined && (this.s.tick / 4 + n.id) % 25 === 0) this.fetch(n); continue } n.w = (n.w ?? 0) - dt; n.run = Math.max(0, (n.run ?? 0) - dt); n.worn = Math.max(0, Math.min(9, (n.worn ?? 0) + (n.run ? dt : -dt * .4)))
      if (!this.pasture(n.x, n.y)) { for (let r = 1; r < 24; r++) { let ok = false; for (let a = 0; a < 12 && !ok; a++) { const x = n.x + Math.cos(a / 1.91) * r, y = n.y + Math.sin(a / 1.91) * r; if (this.pasture(x, y)) { n.x = n.tx = n.hx = x; n.y = n.ty = n.hy = y; ok = true } } if (ok) break } continue }
      if (this.workers.get(n.id)) { n.tx = n.x; n.ty = n.y; continue }
      if (!n.run && (this.s.tick / 4 + n.id) % 5 === 0) this.around(n.x, n.y, n.v === 'deer' ? 8 : 2.5, o => { const a = Math.atan2(n.y - o.y, n.x - o.x); n.tx = n.x + Math.cos(a) * 8; n.ty = n.y + Math.sin(a) * 8; n.run = 2 })
      const dx = n.tx! - n.x, dy = n.ty! - n.y, d = Math.hypot(dx, dy); if (d > .3) { const v = Math.min(d, (n.run ? n.worn! > 4 ? 2.1 : 4.6 : .9) * dt), x = n.x + dx / d * v, y = n.y + dy / d * v; n.a = Math.atan2(dy, dx); if (this.pasture(x, y)) { n.x = x; n.y = y } else { n.tx = n.x; n.ty = n.y } }
      else if (n.w! < 0) { n.w = 3 + this.rnd() * 8; const x = n.hx! + (this.rnd() - .5) * 12, y = n.hy! + (this.rnd() - .5) * 12; if (this.pasture(x, y)) { n.tx = x; n.ty = y } }
    }
  }
  fell(b: Building) { let left = this.s.setup.mode === 'Story' && !this.s.story?.town ? 0 : 60; for (const n of this.inTheWay(b)) { const w = Math.min(left, 12, n.amt * .25); left -= w; this.s.teams[b.team].res.wood += w; this.spent(n) } }
  private onSpikes(b: Building, u: Unit) { const a = angleOf(b.rot), x = u.x - b.x, y = u.y - b.y; return Math.abs(x * Math.cos(a) + y * Math.sin(a)) < b.w / 2 + .4 && Math.abs(y * Math.cos(a) - x * Math.sin(a)) < b.d / 2 + .4 }
  removeB(b: Building) { this.stamp(b, false); this.bid.delete(b.id); this.s.blds.splice(this.s.blds.indexOf(b), 1); if (b.node) { const n = this.nodeId.get(b.node); if (n) n.busy = undefined } }
  demolish(id: number, team = 0) { const b = this.bid.get(id); if (!b || b.team !== team || b.still || b.t === 'tc' || b.t === 'fort') return; if (b.p < 1) { this.pay(team, BUILDS[b.t].cost, -.75); this.removeB(b) } else { this.pay(team, BUILDS[b.t].cost, -.25); this.ruin(b) } }

  // ------------------------------------------------------------ player commands
  order(ids: number[], o: Order, queue = false, team = 0) {
    const us = ids.map(i => this.uid.get(i)).filter((u): u is Unit => !!u && u.team === team); if (!us.length) return
    if (o.k === 'attack' && this.peace) { if (this.human(team)) this.ev.push({ to: team, k: 'msg', s: `Peace for ${Math.floor(this.peace / 60)}:${String(Math.floor(this.peace % 60)).padStart(2, '0')} more. Nobody can attack yet`, team }); return }
    const g = this.gid++
    for (const u of us) this.give(u, { ...o, g }, queue)
  }
  give(u: Unit, o: Order, queue = false) {
    if (u.bound !== undefined || u.still) return
    if (this.peace && o.k !== 'attack') {
      if (o.x !== undefined && o.y !== undefined) { const [x, y] = this.outside(u.team, o.x, o.y); if (x !== o.x || y !== o.y) { const G = this.water(u), [a, b] = UNITS[u.t].fly || G.openAt(x, y, u.team) ? [x, y] : G.near(x, y, u.team, 45); o = { ...o, x: a, y: b } } if (o.x2 !== undefined && o.y2 !== undefined) { const [c, d] = this.outside(u.team, o.x2, o.y2); o = { ...o, x2: c, y2: d } } }
      else if (o.k === 'gather') { const n = this.s.nodes.find(q => q.id === o.id); if (n) { const [x, y] = this.outside(u.team, n.x, n.y); if (x !== n.x || y !== n.y) { const [a, b] = this.grid.near(x, y, u.team, 45); o = { k: 'move', x: a, y: b } } } }
    }
    if (u.tun !== undefined) { u.q = queue ? [...u.q, o] : [o]; return }  // underground: he does it when he comes out
    if (queue && u.o) { u.q.push(o); return } if (u.in && !this.alight(u)) { if (this.human(u.team)) this.ev.push({ to: u.team, k: 'msg', s: 'Too far from the shore', team: 0 }); return }
    if (o.k !== 'build' && o.k !== 'gather') u.job = undefined
    u.was = undefined; u.o = o; u.q = []; this.reset(u); if (o.k === 'move' || o.k === 'amove' || o.k === 'guard') { u.gx = o.x!; u.gy = o.y! }
  }
  private reset(u: Unit) { this.free(u); u.path = null; u.pi = 0; u.tg = 0; u.ph = 'go'; u.wt = 0; u.rp = 0; u.st = 0; u.hold = false; u.br = false; u.spot = undefined; u.haul = undefined; u.job2 = undefined; if (u.an !== 'act') u.an = 'idle' }
  // ------------------------------------------------------------ shelter and transport: people inside a building, wagon, boat or balloon
  private water(u: Unit) { return UNITS[u.t].naval ? this.sea : this.grid }
  /** Sappers dig an exit at a distant explored spot. */
  dig(id: number, x: number, y: number, team = 0): string {
    const b = this.bid.get(id), T = this.s.teams[team]; if (!b || b.ruin || b.p < 1 || !BURROWS.includes(b.t)) return 'No tunnel there'; const old = this.bid.get(b.link ?? 0); if (old && !old.ruin) return 'This tunnel already has an exit'; const L = Math.hypot(x - b.x, y - b.y); if (L > DIG) return 'Too far to dig'; if (L < 14) return 'Dig further away'
    const q = this.place('tunnelexit', x, y, 0, team); if (!q.ok) return q.why || 'Cannot surface here'; const c = Math.round(40 + L); if (T.res.wood < c) return 'Not enough wood'; T.res.wood -= c; const e = this.addBuilding('tunnelexit', q.x, q.y, 0, team); e.link = b.id; b.link = e.id; return ''
  }
  /** Does this side know of that building? Tunnel mouths stay secret, even on explored ground, until somebody comes upon them. */
  aware(b: Building, team: number) { return b.team === team && !(b.t === 'fort' && b.ruin) || this.known(b.x, b.y, team) && (!BUILDS[b.t].tunnel || !!b.found || !!this.god(team, 'map')) }
  private reveal(b: Building) { if (b.found) return; b.found = this.s.time || .1; this.ev.push(b.team ? { k: 'rumour', x: b.x, y: b.y, s: 'You found a secret enemy tunnel' } : { k: 'danger', x: b.x, y: b.y, s: 'The enemy found your secret tunnel' }) }
  /** Whoever walks right up to a hidden mouth finds it. Scouts and lookouts notice it from further away. */
  private search() {
    for (const b of this.s.blds) if (BUILDS[b.t].tunnel && !b.found && !b.ruin) {
      let hit = false; this.around(b.x, b.y, 15, (u, q) => { if (u.team !== b.team && !u.in && u.hp > 0 && !UNITS[u.t].fly && q < (u.t === 'scout' ? 15 : 8)) hit = true })
      if (hit || this.s.blds.some(o => o.team !== b.team && !o.ruin && o.p >= 1 && BUILDS[o.t].spy && Math.hypot(o.x - b.x, o.y - b.y) < 18)) this.reveal(b)
    }
  }
  /** Everyone sheltering in a castle leaves by its secret passage. */
  slip(id: number, team = 0) { const b = this.bid.get(id); if (!b || b.team !== team || b.ruin || !this.linked(b)) return 0; const e = this.bid.get(b.link!)!; let n = 0; for (const u of this.aboard(id)) if (u.tun === undefined) { u.tun = 1.5 + n++ * .35 + Math.hypot(e.x - b.x, e.y - b.y) / 7; u.hid = true } return n }
  /** Where somebody in a tunnel is right now, under the ground. Only his own side is ever shown this. */
  below(u: Unit): { x: number; y: number; a: number } | null {
    const b = u.tun === undefined ? undefined : this.bid.get(u.in!), e = this.bid.get(b?.link ?? 0); if (!b || !e) return null
    const f = Math.max(0, Math.min(1, 1 - u.tun! / (1.5 + Math.hypot(e.x - b.x, e.y - b.y) / 7))), a = Math.atan2(e.y - b.y, e.x - b.x), w = (u.id % 5 - 2) * .55; return { x: b.x + (e.x - b.x) * f - Math.sin(a) * w, y: b.y + (e.y - b.y) * f + Math.cos(a) * w, a }
  }
  private drive = [{ made: 0, used: 0 }, { made: 0, used: 0 }]; private weak = [false, false]
  /** Mill power made and used by one side. */
  millPower(team: number) { return this.drive[team] }
  /** How well a building that needs mill power runs: 1 is full speed, 0 stands still. Below a third of the power needed, everything stops. */
  juice(b: Building) { if (!this.s.setup.mills || !((BUILDS[b.t].mill ?? 0) < 0)) return 1; const { made, used } = this.drive[b.team], k = used ? made / used : 1; return k >= 1 ? 1 : k < .34 ? 0 : k }
  private gears() {
    if (!this.s.setup.mills) return; for (const t of [0, 1]) { let made = 0, used = 0; for (const b of this.s.blds) if (b.team === t && b.p >= 1 && !b.ruin) { const m = BUILDS[b.t].mill ?? 0; if (m > 0) made += m; else used -= m } this.drive[t] = { made, used } }
    for (const t of [0, 1]) if (this.human(t)) { const d = this.drive[t], weak = d.used > d.made; if (weak && !this.weak[t]) this.ev.push({ k: 'msg', s: d.made < d.used * .34 ? 'No mill power: workshops and big guns have stopped. Build windmills' : 'Not enough mill power: workshops and big guns are slow. Build a windmill', team: t }); this.weak[t] = weak }
  }
  /** Soldiers of one side, weighed by the room they take. */
  might(team: number) { let n = 0; for (const u of this.s.units) if (u.team === team && UNITS[u.t].dmg > 0 && u.t !== 'villager' && u.t !== 'king' && u.t !== 'decoy') n += UNITS[u.t].pop || 3; return n }
  /** The horn calls soldiers out of a fight: to the hospital if there is one, or else to the hall or the King. They do not stop to fight on the way. */
  retreat(ids: number[], team = 0) {
    const us = ids.map(i => this.uid.get(i)).filter((u): u is Unit => !!u && u.team === team && u.t !== 'villager' && !u.in && !UNITS[u.t].naval); if (!us.length) return ''
    const x = us.reduce((a, u) => a + u.x, 0) / us.length, y = us.reduce((a, u) => a + u.y, 0) / us.length, H = this.s.blds.filter(b => b.team === team && b.t === 'hospital' && b.p >= 1 && !b.ruin).sort((a, b) => Math.hypot(a.x - x, a.y - y) - Math.hypot(b.x - x, b.y - y))[0], to = H ?? this.tc(team), k = this.king(team); if (!to && !k) return ''
    for (const u of us) { u.tg = 0; u.hold = undefined } this.moveGroup(us.map(u => u.id), to?.x ?? k!.x, to ? to.y - to.d / 2 - 6 : k!.y - 4, 'move', 'Box', false, team); return H ? 'hospital' : to ? 'hall' : 'king'
  }
  /** Raise or lower the King's banner: soldiers near him fight harder, but the enemy sees where he stands, wherever he is. */
  banner(team = 0, up?: boolean) { const k = this.king(team); if (!k || k.bound !== undefined || !this.s.setup.brave || k.in) return false; k.banner = (up ?? !k.banner) || undefined; if (k.banner) { k.cov = undefined; this.news({ k: 'msg' }, team, 'Your King raises his banner. The enemy can see him', 'The rival King has raised his banner') } return !!k.banner }
  private linked(b: Building) { const e = this.bid.get(b.link ?? 0); return !!e && !e.ruin && e.p >= 1 }
  holdOf(id: number) { const q = this.bid.get(id); if (q?.still || this.uid.get(id)?.still) return 0; if (q && BUILDS[q.t].tunnel) return q.p >= 1 && !q.ruin && this.linked(q) ? 60 : 0; const u = this.uid.get(id), b = this.bid.get(id); return u ? UNITS[u.t].hold ?? 0 : b && b.p >= 1 && (!b.ruin || b.t === 'fort') ? BUILDS[b.t].hold ?? 0 : 0 }
  aboard(id: number) { return this.s.units.filter(u => u.in === id) }
  private load(id: number) { let n = 0; for (const u of this.s.units) if (u.in === id) n += UNITS[u.t].engine ? 3 : 1; return n }
  canEnter(u: Unit, id: number) { const d = UNITS[u.t], h = this.uid.get(id) ?? this.bid.get(id); return !!h && (h.team === u.team || h.t === 'fort' && !!(h as Building).ruin) && h !== u && !d.hold && !d.naval && !d.fly && !d.boss && this.load(id) + (d.engine ? 3 : 1) <= this.holdOf(id) && !(d.engine && h.t !== 'barge' && h.t !== 'cog') }
  private board(u: Unit, o: Order) {
    const h = this.uid.get(o.id!), b = this.bid.get(o.id!); if (!this.canEnter(u, o.id!)) { if (this.human(u.team) && (h || b)) this.ev.push({ to: u.team, k: 'msg', s: b && b.team !== u.team ? 'Enemies got inside first' : 'No room inside', team: 0 }); this.next(u); return }
    const R = h ? pt(h.x, h.y) : this.solid(b!), near = h ? UNITS[h.t].r + (UNITS[h.t].naval ? 7 : 1.6) : 1.6
    if (rectDist(u.x, u.y, R) <= near) { const later = b && BUILDS[b.t].tunnel ? [...u.q] : []; u.job = undefined; this.next(u); u.o = null; u.q = later; u.in = o.id; u.banner = undefined; u.hid = true; u.an = 'idle'; u.cov = undefined; if (b?.t === 'fort' && b.ruin) this.occupy(b, u.team); if (b && BUILDS[b.t].tunnel) { const e = this.bid.get(b.link!)!; u.tun = 1.5 + Math.hypot(e.x - b.x, e.y - b.y) / 7 } if (u.team === 0) this.ev.push({ k: 'board', x: u.x, y: u.y, t: u.t }); return }
    if (h && u.rp > 1) u.rp = 1; this.route(u, R, near - .4); if (this.walk(u) || u.wt > 8) { if (u.wt > 4) this.next(u); else { u.path = null; u.rp = 0; u.wt++ } }
  }
  /** Step out beside the host. Boats need a bank close by. */
  private alight(u: Unit, force = false) {
    const h = this.uid.get(u.in!), b = this.bid.get(u.in!); let x = u.x, y = u.y; if (h) { const a = this.rnd() * 6.28; x = h.x + Math.cos(a) * (UNITS[h.t].r + 1); y = h.y + Math.sin(a) * (UNITS[h.t].r + 1) } else if (b) { x = b.x + (this.rnd() - .5) * b.w * .6; y = b.y - b.d / 2 - 1.4 }
    const [px, py] = this.grid.near(x, y, u.team, force ? 60 : h && UNITS[h.t].naval ? 10 : 24); if (!this.grid.openAt(px, py, u.team)) return false
    u.x = px; u.y = py; u.gx = px; u.gy = py; u.in = undefined; u.hid = undefined; return true
  }
  unload(id: number, team = 0) { let ok = true; for (const u of this.aboard(id)) if (!this.alight(u)) ok = false; if (!ok) this.ev.push({ k: 'msg', s: 'Too far from the shore', team }); return ok }
  /** Send units to the nearest friendly place with room. */
  shelter(ids: number[], team = 0) {
    let n = 0; for (const i of ids) { const u = this.uid.get(i); if (!u || u.in || u.team !== team) continue; let best = 0, bd = 1e9; for (const b of this.s.blds) if (b.team === team && !BUILDS[b.t].tunnel && this.canEnter(u, b.id)) { const q = rectDist(u.x, u.y, this.solid(b)) - (BUILDS[b.t].hp / 400); if (q < bd) { bd = q; best = b.id } } if (best) { this.give(u, { k: 'enter', id: best }); n++ } } return n
  }
  /** Move a group into a formation facing the direction of travel. */
  moveGroup(ids: number[], x: number, y: number, k: 'move' | 'amove' | 'guard', form: string, queue = false, team = 0, face?: number) {
    const us = ids.map(i => this.uid.get(i)).filter((u): u is Unit => !!u && u.team === team); if (!us.length) return
    [x, y] = this.outside(team, x, y, 10); const cx = us.reduce((a, u) => a + u.x, 0) / us.length, cy = us.reduce((a, u) => a + u.y, 0) / us.length, f = face ?? Math.atan2(y - cy, x - cx), g = this.gid++
    const front = (u: Unit) => ({ cavalry: 0, pike: 1, infantry: 1, royal: 3, worker: 5, ranged: 3, support: 4, siege: 6, transport: 7 })[UNITS[u.t].cls]; us.sort((a, b) => front(a) - front(b)); const sl = slots(us.map(u => room(u.t)), form), got: [number, number][] = []
    us.forEach((u, i) => { const [a, b] = sl[i], c = Math.cos(f), s = Math.sin(f); let px = x + a * c - b * s, py = y + a * s + b * c; const G = this.water(u); if (!UNITS[u.t].fly && !G.openAt(px, py, team)) [px, py] = UNITS[u.t].naval ? this.berth(u.t, px, py, team, got, ids) : G.near(px, py, team, 45); got.push([px, py]); this.give(u, k === 'guard' ? { k, x: px, y: py, x2: x, y2: y } : { k, x: px, y: py, g }, queue) })
  }
  /** A free place near a point: no two of a kind are ever sent to the same spot. Ships and flying machines keep a hull's length apart. */
  berth(t: string, x: number, y: number, team: number, taken: [number, number][] = [], skip: number[] = []): [number, number] {
    const lay = layer(t), gap = lay ? room(t) * 2 : 1.5, G = lay === 1 ? this.sea : this.grid; if (lay < 2) [x, y] = G.near(x, y, team, 60)
    const mine = this.s.units.filter(u => !u.in && layer(u.t) === lay && !skip.includes(u.id) && Math.hypot(u.gx - x, u.gy - y) < 60), fits = (px: number, py: number) => (lay === 2 ? Math.abs((px + py) * Math.SQRT1_2) < this.map.w / 2 - 3 && Math.abs((py - px) * Math.SQRT1_2) < this.map.d / 2 - 3 : G.openAt(px, py, team)) && mine.every(u => { const g = lay ? Math.max(gap, (room(t) + room(u.t)) * 1.02) : gap; return Math.hypot(u.gx - px, u.gy - py) >= g && (u.o || Math.hypot(u.x - px, u.y - py) >= g) }) && taken.every(q => Math.hypot(q[0] - px, q[1] - py) >= gap)
    for (let ring = 0; ring < 14; ring++) for (let k = 0, n = ring ? ring * 6 : 1; k < n; k++) { const a = k / n * Math.PI * 2 + ring * .4, px = x + Math.cos(a) * ring * gap, py = y + Math.sin(a) * ring * gap; if (fits(px, py)) return [px, py] } return [x, y]
  }
  stop(ids: number[], team = 0) { for (const i of ids) { const u = this.uid.get(i); if (u && u.team === team) { if (u.in && !this.alight(u)) continue; u.o = null; u.q = []; this.reset(u); u.job = u.was = undefined; u.gx = u.x; u.gy = u.y } } }
  holdPos(ids: number[], team = 0) { this.stop(ids, team); for (const i of ids) { const u = this.uid.get(i); if (u) u.hold = true } }
  train(id: number, t: string, loop = false, team = 0): string {
    const b = this.bid.get(id), d = UNITS[t]; if (!b || b.p < 1 || b.team !== team || !this.knows(t)) return ''; if (t === 'decoy' && (this.s.units.some(u => u.t === t && u.team === team) || this.s.blds.some(q => q.team === team && q.q.some(i => i.t === t)))) return 'You already have a decoy King'; if (this.s.teams[team].tier < d.tier) return `Unlocks at level ${d.tier}`; if (!this.can(team, d.cost)) return 'Not enough resources'
    this.pay(team, d.cost); b.q.push({ k: 'unit', t, p: 0, loop }); return ''
  }
  /** The machine whose horn can be heard, looked up once a second. */ private horn = 0
  /** What the drum and the horn of your machine do. */
  private tune() { const m = this.machine(), x = m && !m.in ? partsOf(m.t)![2] : ''; this.horn = x === 'horn' ? m!.id : 0; if (x === 'drum') this.around(m!.x, m!.y, ROUND, u => { if (!u.team && !UNITS[u.t].engine && u.hp > 0) u.hp = Math.min(u.max, u.hp + 1.5) }) }
  /** Your own machine: alive, or being built. Only one at a time. */
  machine() { return this.s.units.find(u => !u.team && !!partsOf(u.t)) } making() { return this.s.blds.find(b => !b.team && b.q.some(i => !!partsOf(i.t))) }
  /** Builds a machine from three parts at your hall. The parts are used up. */
  craft(body: string, gun: string, extra: string): string {
    const J = this.s.trek, have = J?.parts ?? [], want = [body, gun, extra], t = keyOf(body, gun, extra), tc = this.tc(0); if (!J || !UNITS[t]) return 'Choose a body, a weapon and an extra'; if (want.some(p => !have.includes(p))) return 'You do not have that part'
    if (this.machine() || this.making()) return 'You can have one machine at a time'; if (!tc || tc.p < 1) return 'You need your hall'; const no = this.train(tc.id, t); if (no) return no; J.parts = have.filter((p, i) => !want.includes(p) || have.indexOf(p) !== i); return ''
  }
  research(id: number, t: string, team = 0): string { const b = this.bid.get(id), T = TECHS[t], l = this.tech(team, t); if (!b || b.p < 1) return ''; if (l >= T.levels) return 'Fully researched'; if (this.s.blds.some(q => q.team === team && q.q.some(i => i.t === t))) return 'Already in progress'; const c = this.techCost(t, team); if (!this.can(team, c)) return 'Not enough resources'; this.pay(team, c); b.q.push({ k: 'tech', t, p: 0 }); return '' }
  techCost(t: string, team: number): Cost { const l = this.tech(team, t) + 1; return Object.fromEntries(Object.entries(TECHS[t].cost).map(([k, v]) => [k, v! * l])) }
  tierUp(id: number, team = 0): string { const b = this.bid.get(id), T = this.s.teams[team]; if (!b || b.t !== 'tc') return ''; if (T.tier >= 5) return 'Highest level reached'; if (b.q.some(i => i.k === 'tier')) return 'Already in progress'; const c = TIER_COST[T.tier]; if (!this.can(team, c)) return 'Not enough resources'; this.pay(team, c); b.q.push({ k: 'tier', t: 'tier', p: 0 }); return '' }
  cancel(id: number, i: number, team?: number) { void team; const b = this.bid.get(id), it = b?.q[i]; if (!b || !it) return; const c = it.k === 'unit' ? UNITS[it.t].cost : it.k === 'tier' ? TIER_COST[this.s.teams[b.team].tier] : this.techCost(it.t, b.team); this.pay(b.team, c, -1); b.q.splice(i, 1); const own = partsOf(it.t); if (own && this.s.trek) (this.s.trek.parts ??= []).push(...own) }
  rally(id: number, x: number, y: number, target?: number, team?: number) { void team; const b = this.bid.get(id); if (b) { b.rx = x; b.ry = y; b.rid = target } }
  trade(r: Res, buy: boolean, team = 0): string { const S = this.s, R = S.teams[team].res, p = S.px[r]; if (buy) { const c = Math.round(100 * p * 1.15); if (R.gold < c) return 'Not enough gold'; R.gold -= c; R[r] += 100; S.px[r] = Math.min(4, p * 1.08) } else { if (R[r] < 100) return `Not enough ${r}`; R[r] -= 100; R.gold += Math.round(100 * p * .7); S.px[r] = Math.max(.25, p * .93) } return '' }
  choose(card: string, team = 0) {
    const S = this.s, T = S.teams[team]; if (!(S.setup.friend ? T.deck : S.council)?.includes(card)) return; if (S.setup.friend) T.deck = null; else S.council = null; T.cards.push(card); this.remod(team); const now = CARDS[card].now, tc = this.tc(team)
    if (now === 'supplies') for (const r of RES) T.res[r] += 350
    if (now === 'reserves' && tc) for (let i = 0; i < 8; i++) this.addUnit('swordsman', team, tc.x - 6 + i * 1.6, tc.y - 13)
  }
  power(id: string, x = 0, y = 0): boolean {
    const S = this.s, p = S.powers.find(q => q.id === id); if (!p || p.charges < 1) return false; p.charges--; if (!p.charges) S.powers.splice(S.powers.indexOf(p), 1); this.ev.push({ k: 'power', s: id, x, y })
    if (id === 'barrage') this.bombard(x, y, 0, 14)
    if (id === 'riders') for (let i = 0; i < 8; i++) this.addUnit(i < 3 ? 'knight' : 'lightcav', 0, x + (i % 4) * 2.4 - 4, y + (i >> 2) * 2.4)
    if (id === 'ironskin') S.buffs.iron = S.time + 25
    if (id === 'ambush') S.buffs.ambush = S.time + 15
    if (id === 'smoke' && S.story) { const k = this.king(0), h = k?.in ? this.uid.get(k.in) ?? k : k; if (h) { S.story.smoke = { x: h.x, y: h.y, until: S.time + SMOKE.time }; this.stealth() } }
    if (id === 'blueprint') for (const b of S.blds) if (b.team === 0 && !b.ruin) { b.hp = b.max; if (b.p < 1) { b.p = 1; this.finish(b) } }
    return true
  }
  bombard(x: number, y: number, team: number, n: number) { for (let i = 0; i < n; i++) { const a = this.rnd() * 6.28, r = Math.sqrt(this.rnd()) * 6.5, tx = x + Math.cos(a) * r, ty = y + Math.sin(a) * r, [ox, oy] = uvToXY(-6, -40); this.s.shots.push({ x: tx + ox, y: ty + oy, sx: tx + ox, sy: ty + oy, tx, ty, h0: 14, t: -i * .22, T: 1.7, k: 'boulder', dmg: 85, team, tgt: 0, src: 0, splash: 3, vs: { building: 1.8 } }) } }
  launchGlider(x: number, y: number, team = 0): boolean { const S = this.s, b = S.blds.find(q => q.t === 'glider' && q.team === team && q.p >= 1 && !q.ruin); const was = team ? S.glide1 : S.glide; if (!b || was && S.time < was.cd) return false; const g = { t: S.time, x, y, cd: S.time + 60, team }; if (team) S.glide1 = g; else S.glide = g; this.ev.push({ k: 'glide', x, y, team }); return true }
  /** Where a side's scout glider is now, or null when none is in the air. It flies fast, then circles over the place it was sent to. */
  gliderAt(team = 0) { const g = team ? this.s.glide1 : this.s.glide, h = g && this.s.time - g.t < 14 && this.s.blds.find(b => b.t === 'glider' && b.team === team && !b.ruin); if (!g || !h) return null; const f = Math.min(1, (this.s.time - g.t) / 14 * 1.6); return { x: h.x + (g.x - h.x) * f, y: h.y + (g.y - h.y) * f, a: Math.atan2(g.y - h.y, g.x - h.x) } }
  callWave() { const w = this.s.wave; if (this.s.setup.mode !== 'Survival' || w.active || w.next < 6 || this.s.trek?.host !== undefined) return; const bonus = Math.round(w.next * 1.2); this.s.teams[0].res.gold += bonus; w.next = 5; this.ev.push({ k: 'msg', s: `Wave called early: ${bonus} gold` }) }

  // ------------------------------------------------------------ queries
  tc(team: number) { return this.s.blds.find(b => b.t === 'tc' && b.team === team && !b.ruin) }
  king(team: number) { return this.s.units.find(u => u.t === 'king' && u.team === team) }
  fc(x: number, y: number) { const i = Math.max(0, Math.min(FOG - 1, (x + HALF) >> 1)), j = Math.max(0, Math.min(FOG - 1, (y + HALF) >> 1)); return j * FOG + i }
  visible(x: number, y: number, team = 0) { return (team ? this.vis1 : this.vis)[this.fc(x, y)] > 0 }
  known(x: number, y: number, team = 0) { return (team ? this.seen1 : this.seen)[this.fc(x, y)] > 0 }
  /** Can this side see that unit? Ground in sight, and not hidden among trees. */
  spots(team: number, u: Unit) { return u.team === team || !!u.banner && !u.in || !u.cov && !u.mask && this.visible(u.x, u.y, team) }
  /** Whether this side sees somebody who is only dressed up as one of its own villagers. */
  fooled(team: number, u: Unit) { return !!u.mask && u.team !== team && !u.in && this.visible(u.x, u.y, team) }
  /** Spies belong to a switch: without it nobody can train one. */
  knows(t: string) { return t !== 'spy' || !!this.s.setup.spies }
  /** Spies put on the other side's clothes. Not while somebody watches who would notice. */
  disguise(ids: number[], team = 0): string {
    let why = 'Choose a spy first', n = 0; for (const i of ids) { const u = this.uid.get(i); if (!u || u.t !== 'spy' || u.team !== team || u.in || u.mask) continue; if ((u.dress ?? 0) > this.s.time) { why = `He can dress up again in ${Math.ceil(u.dress! - this.s.time)} seconds`; continue } if (this.watched(u)) { why = 'Somebody is watching him'; continue } u.mask = this.s.time + SPY.time; u.dress = u.mask + SPY.wait; u.heard = 0; n++ } return n ? '' : why
  }
  /** Somebody sharp enough to see through a disguise is close. */
  private watched(u: Unit) { let hit = false; this.around(u.x, u.y, 9, (o, q) => { if (o.team !== u.team && !o.in && q < (WARY[o.t] ?? 0)) hit = true }); return hit || this.s.blds.some(b => b.team !== u.team && !b.ruin && b.p >= 1 && WARY[b.t] !== undefined && rectDist(u.x, u.y, this.solid(b)) < WARY[b.t]) }
  private unmask(u: Unit, seen: boolean) { u.mask = undefined; u.dress = this.s.time + SPY.wait; u.loud = this.s.time; if (seen) { this.news({ k: 'danger', x: u.x, y: u.y, team: u.team }, u.team, 'Your spy has been noticed! Get him out', 'One of your villagers was a spy!') } else this.news({ k: 'msg' }, u.team, 'Your spy wears his own clothes again', '') }
  /** Once a second: disguises run out or are seen through, and whoever stands by the enemy hall listens. */
  private spies() {
    const S = this.s; for (const u of S.units) { if (!u.mask) continue; if (u.in) { u.mask = undefined; continue } if (S.time >= u.mask) { this.unmask(u, false); continue } if (this.watched(u)) { this.unmask(u, true); continue }
      const hall = this.tc(1 - u.team); if (!hall || rectDist(u.x, u.y, this.solid(hall)) > SPY.near) continue; u.heard = (u.heard ?? 0) + 1; if (u.heard === SPY.listen) { u.heard = 0; const T = S.teams[u.team], first = (T.plans ?? 0) < S.time; T.plans = S.time + SPY.plans; T.stolen = (T.stolen ?? 0) + 1; if (first) this.news({ k: 'msg' }, u.team, 'Your spy has read their plans. You see their whole town', '') } }
  }
  inWoods(x: number, y: number) { return this.woods[this.fc(x, y)] >= 3 }
  /** Deep enough that a soldier stopping anywhere beside the tree is still under cover. */
  deepWoods(x: number, y: number) { return [[0, 0], [2, 0], [-2, 0], [0, 2], [0, -2]].every(([a, b]) => this.inWoods(x + a, y + b)) }
  /** People on foot vanish under the trees until they fight or an enemy comes close. Lookouts and foresters notice from further off. */
  private stealth() {
    if (this.woodN !== this.s.nodes.length) { this.woodN = this.s.nodes.length; const W = this.woods; W.fill(0); for (const n of this.s.nodes) if (n.k === 'tree') for (let y = -4; y <= 4; y += 2) for (let x = -4; x <= 4; x += 2) if (x * x + y * y < 22) { const c = this.fc(n.x + x, n.y + y); if (W[c] < 9) W[c]++ } }
    const S = this.s, eyes = S.blds.filter(b => !b.ruin && b.p >= 1 && ['treehouse', 'tower', 'observatory', 'lighthouse'].includes(b.t)); for (const u of S.units) {
      const d = UNITS[u.t]; let c = !u.in && (!d.engine || u.t === 'diver') && !d.mounted && !d.boss && (u.t === 'assassin' || u.t === 'diver' || this.inWoods(u.x, u.y)) && S.time - (u.loud ?? -9) > 4 && u.ph !== 'work'
      if (c) this.around(u.x, u.y, 13, (o, q) => { if (o.team !== u.team && !o.in && q < (o.t === 'forester' ? 13 : 5.5)) c = false }); if (c) for (const b of eyes) if (b.team !== u.team && Math.hypot(b.x - u.x, b.y - u.y) < (b.t === 'observatory' ? 58 : b.t === 'treehouse' ? 24 : 12)) { c = false; break } if (S.story?.smoke && !u.team && !u.in && Math.hypot(u.x - S.story.smoke.x, u.y - S.story.smoke.y) < SMOKE.r) c = true; u.cov = c && !u.banner || undefined
    }
  }
  around(x: number, y: number, r: number, f: (u: Unit, d: number) => void) { const a = Math.max(0, (x - r + HALF) >> 2), b = Math.min(HN - 1, (x + r + HALF) >> 2), c = Math.max(0, (y - r + HALF) >> 2), e = Math.min(HN - 1, (y + r + HALF) >> 2); for (let j = c; j <= e; j++) for (let i = a; i <= b; i++) for (const u of this.hash[j * HN + i]) { const d = Math.hypot(u.x - x, u.y - y); if (d <= r) f(u, d) } }
  private dist(u: Unit, id: number) { const t = this.uid.get(id); if (t) return Math.hypot(t.x - u.x, t.y - u.y) - UNITS[t.t].r - UNITS[u.t].r * .5; const b = this.bid.get(id); return b ? rectDist(u.x, u.y, this.solid(b)) - UNITS[u.t].r * .5 : 1e9 }

  // ------------------------------------------------------------ main step
  step() {
    const S = this.s; if (S.over || S.council) return; if (S.tick % 10 === 0) this.gears(); if (S.tick % 200 === 0) (S.log ??= []).push([this.might(0), this.might(1)]); const calm = this.peace; this.wards = calm ? [this.ward(0), this.ward(1)] : []; S.tick++; S.time += DT; if (calm && !this.peace) this.ev.push({ k: 'truce', s: 'The peace is over. Now both sides can attack' }); this.budget = 7; if (S.tick % 40 === 0) this.shared.clear()
    for (const h of this.full) h.length = 0; this.full.length = 0  // only the squares somebody stood in: emptying all 16,384 took most of the step
    for (const u of S.units) if (!u.in) { const h = this.hash[Math.min(HN - 1, Math.max(0, (u.y + HALF) >> 2)) * HN + Math.min(HN - 1, Math.max(0, (u.x + HALF) >> 2))]; if (!h.length) this.full.push(h); h.push(u) }
    if (S.tick % 20 === 1) { this.workers.clear(); for (const u of S.units) if (u.job) this.workers.set(u.job.id, (this.workers.get(u.job.id) ?? 0) + 1) }
    for (const u of [...S.units]) if (u.hp > 0) this.unit(u)
    this.hulls(); this.elbows()
    if (S.tick % 10 === 0) for (const t of [0, 1]) this.crown(t); if (S.over) return
    for (const b of [...S.blds]) this.bld(b)
    if (S.trek && S.tick % 20 === 0) this.tune(); if (S.setup.weather && S.tick % 20 === 0) this.weather(true); if (S.setup.heroes && S.tick % 20 === 0) this.heroes(); if (S.setup.spies && S.tick % 20 === 0) this.spies(); if (S.tick % 4 === 0) this.graze(); this.shots(); if (S.tick % 8 === 0) { this.fog(); this.stealth() }
    if (S.setup.mode === 'Castle Siege' && S.tick % 20 === 0) this.siege()
    if ((S.setup.finds || S.setup.forts) && S.tick % 10 === 0) this.seek()
    if (this.stage) this.stage.step(); else if (S.setup.mode === 'Survival') this.waves(); else if (S.setup.friend) this.pair(); else this.rival()
  }

  // ------------------------------------------------------------ the King: purse, flight, hunt and capture
  /** Twice a second for each side. */
  private crown(team: number) {
    const S = this.s, T = S.teams[team], k = this.king(team), dt = DT * 10; if (!k) return; this.tracks(team, k); if (k.bound !== undefined) { this.captive(k, dt); return } const hall = this.tc(team), home = hall && hall.p >= 1, story = S.story, smoked = !!story?.smoke && !!k.cov
    if (story && !story.town) { T.purse = 0; T.exile = 0 } else T.purse ??= PURSE.start; if (story && !story.town) { /* no hall to live in, and nobody to give him away */ } else if (home) { T.purse = Math.max(T.purse, Math.min(PURSE.cap * T.tier, T.purse + PURSE.gain * dt)); T.exile = 0 } else T.exile = (T.exile ?? 0) + dt
    if (!story && hall && !home && !k.in && Math.hypot(k.x - hall.x, k.y - hall.y) < 16) hall.wk += 80
    if (!k.in && this.spots(1 - team, k)) T.trail = { x: k.x, y: k.y, t: S.time }
    if (T.exile! >= BETRAY.after && (T.exile! - BETRAY.after) % BETRAY.every < dt) { T.trail = { x: k.x, y: k.y, t: S.time }; this.ev.push(team ? { k: 'rumour', x: k.x, y: k.y, s: 'Enemy King sighted' } : { k: 'rumour', x: k.x, y: k.y, s: 'The King has been discovered' }) }
    let foes = 0, guards = 0; if (!k.in) this.around(k.x, k.y, 10, (o, q) => { const d = UNITS[o.t]; if (o.hid || o === k || d.dmg <= 5 || d.engine || d.fly || d.naval || d.cls === 'worker') return; if (o.team === team) guards++; else if (q < 8) foes++ })
    const was = T.grip ?? 0, held = !smoked && !this.peace && foes >= CAPTURE.foes && foes >= guards * 3; T.grip = Math.max(0, Math.min(1, was + (held ? dt / CAPTURE.time : -dt / 6)))
    // men closing the ring round a King hold him instead of cutting him down. Only a direct order to attack still kills him
    if (held) this.around(k.x, k.y, 8, o => { if (o.team !== team && o.tg === k.id && o.o?.k !== 'attack') { o.tg = 0; o.path = null; if (o.o?.k === 'amove') this.next(o) } })
    if (held && !was) this.ev.push(team ? { k: 'msg', s: 'Enemy King surrounded' } : { k: 'danger', x: k.x, y: k.y, s: 'The King is surrounded' })
    if (T.grip >= 1 && S.setup.mode === 'King Hunt') this.bind(k); else if (T.grip >= 1) { S.over = team ? { win: true, why: 'The enemy King was taken prisoner.', how: 'taken' } : { win: false, why: this.stage?.m.taken ?? 'The King was taken prisoner.' }; this.ev.push({ k: 'over' }) }
  }
  /** King Hunt: whoever surrounds a King holds him, and may walk him home for the greatest reward. */
  private bind(k: Unit) {
    const S = this.s, T = S.teams[k.team]; if (k.in) this.alight(k, true); k.bound = 1 - k.team; k.led = true; k.hp = Math.max(k.hp, k.max * .35); k.o = null; k.q = []; k.tg = 0; k.path = null; k.rp = 0; k.banner = k.cov = k.hid = undefined; T.grip = 1; T.trail = { x: k.x, y: k.y, t: S.time }
    for (const u of S.units) if (u.team !== k.team) { if (u.tg === k.id) u.tg = 0; if (u.o?.k === 'attack' && u.o.id === k.id) this.next(u) }
    this.news({ k: 'danger', x: k.x, y: k.y, team: k.team }, k.team, 'Your King is a prisoner! Free him before he reaches the enemy hall', 'You have the enemy King! Bring him home for the most XP')
  }
  /** Settle for the prisoner: end the battle now, for less than bringing him home would pay. */
  claim() { const S = this.s, k = this.king(1); if (S.over || k?.bound !== 0) return false; S.over = { win: true, why: 'The enemy King was taken prisoner.', how: 'taken' }; this.ev.push({ k: 'over' }); return true }
  /** Twice a second for a captive: his guards walk with him, his own people can win him back. */
  private captive(k: Unit, dt: number) {
    const S = this.s, T = S.teams[k.team], by = k.bound!; let foes = 0, own = 0; const men: Unit[] = []
    this.around(k.x, k.y, 11, o => { const d = UNITS[o.t]; if (o.hid || o.in || o === k || d.dmg <= 5 || d.engine || d.fly || d.naval || d.cls === 'worker') return; if (o.team === by) { foes++; if (!o.o && !o.tg) men.push(o) } else own++ })
    k.led = foes > 0 && foes >= own; T.trail = { x: k.x, y: k.y, t: S.time }; T.grip = Math.max(0, Math.min(1, (T.grip ?? 1) + dt * (k.led ? 1 / 8 : own ? -1 / 5 : -1 / 10)))
    if (T.grip <= 0) { k.bound = k.led = undefined; k.path = null; k.hp = Math.max(k.hp, k.max * .5); this.news({ k: 'msg' }, k.team, 'Your King is free again', 'The enemy King has escaped'); return }
    if (k.led) for (const m of men) if (Math.hypot(m.x - k.x, m.y - k.y) > 3.5) this.give(m, { k: 'move', x: k.x + (this.rnd() - .5) * 4, y: k.y + (this.rnd() - .5) * 4 })
    const h = this.tc(by); if (!h) return; const far = rectDist(k.x, k.y, this.solid(h)); if (far < 45 && !k.kills) { k.kills = 1; this.news({ k: 'danger', x: k.x, y: k.y, team: k.team }, k.team, 'Last chance! Your King is close to the enemy hall', 'Almost home with the enemy King') } else if (far > 60) k.kills = 0
    if (far < 5 && k.led) { S.over = k.team ? { win: true, why: 'The enemy King was brought to your hall.', how: 'home' } : { win: false, why: 'Your King was brought to the enemy hall.' }; this.ev.push({ k: 'over' }) }
  }
  /** A captive walks towards the hall of the side that holds him, slowly, and stands still when nobody leads him. */
  private marched(k: Unit) {
    const h = this.tc(k.bound!), to = h ?? this.king(k.bound!); if (!k.led || !to) { if (k.an === 'walk') { k.an = 'idle'; k.at = 0 } return }
    k.slow = Math.max(k.slow ?? 0, DT * 2); this.route(k, h ? this.solid(h) : pt(to.x, to.y), 2.5); this.walk(k)
  }
  /** Footprints of a King, and of a decoy, which looks just like him from the ground up. Whoever sees one knows where he went. */
  private tracks(team: number, k: Unit) {
    const S = this.s; if (!S.setup.clues) return; const M = S.marks ??= []
    for (const u of S.units) { if (u.team !== team || u.t !== 'king' && u.t !== 'decoy' || u.in) continue; let last: Mark | undefined; for (const m of M) if (m.u === u.id) last = m; if (!last || Math.hypot(last.x - u.x, last.y - u.y) > 4) M.push({ u: u.id, x: u.x, y: u.y, a: last ? Math.atan2(u.y - last.y, u.x - last.x) : u.dir, t: S.time, team }) }
    if (!team) S.marks = M.filter(m => S.time - m.t < CLUE); const T = S.teams[team]; for (const m of M) if (m.team === team && m.t > (T.trail?.t ?? -1) && this.visible(m.x, m.y, 1 - team)) T.trail = { x: m.x, y: m.y, t: m.t }; void k
  }
  /** Thick forest near the King, away from any enemy his side can see. */
  private refuge(k: Unit) {
    this.stealth(); const foes = this.s.units.filter(u => u.team !== k.team && !u.in && UNITS[u.t].dmg > 5 && this.spots(k.team, u)); let best: [number, number] | null = null, bs = 1e9
    for (const n of this.s.nodes) if (n.k === 'tree' && this.woods[this.fc(n.x, n.y)] >= 4) { const d = Math.hypot(n.x - k.x, n.y - k.y); if (d > 95) continue; let near = 45; for (const f of foes) near = Math.min(near, Math.hypot(f.x - n.x, f.y - n.y)); const s = d - near * 1.6 + (near < 16 ? 80 : 0); if (s < bs) { const p = this.grid.near(n.x + 1, n.y + 1, k.team); if ([[0, 0], [1.6, 0], [-1.6, 0], [0, 1.6], [0, -1.6]].every(([i, j]) => this.inWoods(p[0] + i, p[1] + j))) { bs = s; best = p } } } return best
  }
  /** Send the King running for the trees. */
  flee(team = 0) { const k = this.king(team); if (!k) return false; if (k.in) this.alight(k); const p = this.refuge(k); if (!p) return false; k.q = []; this.give(k, { k: 'move', x: p[0], y: p[1] }); return true }
  /** Loyal men who answer the King's gold, wherever he is. */
  hire(team = 0): string { const k = this.king(team), T = this.s.teams[team]; if (!k) return ''; if (k.bound !== undefined) return 'The King is a prisoner'; if (k.in) return 'The King must step outside first'; if ((T.purse ?? 0) < PURSE.guards) return `The royal purse needs ${PURSE.guards} gold`; if (this.pop(team) + this.coming(team) + 3 > this.most(team)) return `Your kingdom is full: ${this.most(team)} people`; T.purse! -= PURSE.guards; for (let i = 0; i < 3; i++) this.addUnit(T.tier > 1 ? 'swordsman' : 'militia', team, k.x + (i - 1) * 1.6, k.y - 2); return '' }
  /** A new seat beside the King. The purse pays first, then the treasury. */
  found(team = 0): string {
    const k = this.king(team), T = this.s.teams[team]; if (!k) return ''; if (this.tc(team)) return 'Your hall still stands'; if (k.in) return 'The King must step outside first'; if ((T.purse ?? 0) + T.res.gold < PURSE.hall) return `A new hall needs ${PURSE.hall} gold`
    for (let r = 8; r < 30; r += 2) for (let a = 0; a < 16; a++) { const p = this.place('tc', k.x + Math.cos(a / 2.55) * r, k.y + Math.sin(a / 2.55) * r, 0, team); if (!p.ok) continue; const own = Math.min(T.purse ?? 0, PURSE.hall); T.purse = (T.purse ?? 0) - own; T.res.gold -= PURSE.hall - own; const b = this.addBuilding('tc', p.x, p.y, 0, team); this.fell(b); b.rx = p.x; b.ry = p.y - 9; k.q = []; this.give(k, { k: 'move', x: p.x, y: p.y - 7 }); this.ev.push({ k: 'place', x: p.x, y: p.y }); return '' }
    return 'No room for a town hall here'
  }
  /** Where a hunter should look for the other side's King. It only uses what that side has seen or heard. */
  private hunt(u: { x: number; y: number }, team: number) {
    const k = this.king(1 - team), T = this.s.teams[1 - team], t = T.trail, two = this.s.units.find(o => o.t === 'decoy' && o.team !== team && this.spots(team, o)), see = k && !k.in && this.spots(team, k) ? k : null, go = see && two ? Math.hypot(see.x - u.x, see.y - u.y) < Math.hypot(two.x - u.x, two.y - u.y) ? see : two : see ?? two; if (go) return { x: go.x, y: go.y }; if (t && this.s.time - t.t < (this.s.setup.clues ? CLUE : 45)) { const a = this.rnd() * 6.28, r = 4 + this.rnd() * 18; return { x: t.x + Math.cos(a) * r, y: t.y + Math.sin(a) * r } } return this.unknown(u)
  }

  // ------------------------------------------------------------ movement
  private route(u: Unit, goal: Rect, reach: number): boolean {
    if (u.rp > 0 && u.path) return true; if (this.budget <= 0) return !!u.path
    if (UNITS[u.t].fly) { u.path = [Math.max(goal.x0, Math.min(goal.x1, u.x)), Math.max(goal.y0, Math.min(goal.y1, u.y))]; u.pi = 0; u.br = false; u.rp = .5; return true }
    // a place inside a building means: up to that building
    if (goal.x0 === goal.x1 && goal.y0 === goal.y1 && !UNITS[u.t].naval && (u.o?.k === 'amove' || u.o?.k === 'move') && !this.grid.openAt(goal.x0, goal.y0, u.team)) { const b = this.bid.get(this.grid.occ[cell(goal.x0, goal.y0)]); if (b) { goal = this.solid(b); reach = Math.max(reach, 1.6) } }
    const G = this.water(u), g = u.o?.g, swim = this.swims(u) && (!!u.swim || u.o?.k === 'move'), sh = g && !u.swim ? this.shared.get(g) : undefined
    if (sh && Math.hypot(sh.x - u.x, sh.y - u.y) < 16 && sh.p.length >= 4 && G.los(u.x, u.y, sh.p[0], sh.p[1], u.team)) { u.path = sh.p.slice(0, -2); const cx = (goal.x0 + goal.x1) / 2, cy = (goal.y0 + goal.y1) / 2; if (reach < 1) u.path.push(cx, cy); else u.path.push(sh.p[sh.p.length - 2], sh.p[sh.p.length - 1]); u.pi = 0; u.br = sh.br; u.rp = 6; return true }
    this.budget--; let p = G.find(u.x, u.y, goal, reach, u.team, false, undefined, swim), br = false; this.budget -= G.work / 12000 | 0; u.ford = swim && G.swam || undefined; const e = p && p.length ? rectDist(p[p.length - 2], p[p.length - 1], goal) : 99
    if (e > reach + 2.5 && u.t !== 'villager' && !UNITS[u.t].naval && (u.team === 1 || u.o?.k !== 'move')) { this.budget -= 2; const q = this.grid.find(u.x, u.y, goal, reach, u.team, true, 150000); this.budget -= this.grid.work / 12000 | 0; if (q) { p = q; br = true } }
    if (e > reach + 2.5 && !br && this.human(u.team) && !UNITS[u.t].naval && u.o) this.shutIn(u, goal, reach)
    if (!p) return false; u.path = p; u.pi = 0; u.br = br; u.rp = 5 + this.rnd() * 3; if (g && u.o?.k === 'amove') this.shared.set(g, { x: u.x, y: u.y, p, br }); return true
  }
  private told = -99
  /** Somebody cannot get where he was sent. If a wall or building is all that stands in the way, say so, and show which one. */
  private shutIn(u: Unit, goal: Rect, reach: number) {
    if (this.s.time - this.told < 9) return; this.told = this.s.time; const q = this.grid.find(u.x, u.y, goal, reach, u.team, true, 150000); if (!q || rectDist(q[q.length - 2], q[q.length - 1], goal) > reach + 2.5) return
    for (let i = 0; i < q.length; i += 2) { const c = cell(q[i], q[i + 1]); if (c < 0 || this.grid.open(c, u.team)) continue; const b = this.bid.get(this.grid.occ[c]); if (!b || !this.aware(b, u.team)) return
      const name = BUILDS[b.t].name.toLowerCase(); this.ev.push({ k: 'shut', team: u.team, x: b.x, y: b.y, id: b.id, s: b.team !== u.team ? `Everything is blocked. Break the enemy ${name} to get through` : `Everything is blocked. Demolish a ${isWall(b.t) ? 'wall or add a gate' : name}` }); return }
  }
  /** Your light people cross a river by themselves when they are told to walk. Armour, horses and an old King do not. */
  swims(u: Unit) { return this.human(u.team) && SWIMMERS.has(u.t) }
  private speed(u: Unit) { const g = this.grp(u.t); return (u.swim ? .42 : 1) * UNITS[u.t].speed * this.mul(u.team, 'spd_' + g) * (this.led(u, 'chargeTo') ? 1 + HERO.speed : 1) * (u.slow > 0 ? .45 : 1) * (u.car && u.t === 'villager' ? .9 : 1) }
  /** Advance along the path. Returns true on arrival. */
  private walk(u: Unit): boolean {
    const p = u.path; if (!p) return false; if (u.pi >= p.length) return true
    const tx = p[u.pi], ty = p[u.pi + 1], dx = tx - u.x, dy = ty - u.y, d = Math.hypot(dx, dy), last = u.pi + 2 >= p.length, sp = this.speed(u) * DT
    if (d < (last ? .25 : u.br ? .8 : .7) + (last ? 0 : UNITS[u.t].r * .5) && (last || u.br || d < .2 || UNITS[u.t].fly || this.water(u).los(u.x, u.y, p[u.pi + 2], p[u.pi + 3], u.team, u.ford))) { u.pi += 2; return u.pi >= p.length }
    if (u.br && this.grid.occ[cell(tx, ty)] && !this.grid.openAt(tx, ty, u.team)) { const b = this.bid.get(this.grid.occ[cell(tx, ty)]); if (b && b.team !== u.team && this.dist(u, b.id) < Math.max(1.4, this.range(u.t, u.team) * .8)) { u.tg = b.id; return false } }
    let vx = dx / d, vy = dy / d, sx = 0, sy = 0; const r = room(u.t), lay = layer(u.t)
    this.around(u.x, u.y, r + (lay ? 6.5 : 1.5), (o, q) => { if (o === u || layer(o.t) !== lay) return; const m = r + room(o.t); if (q < m) { const k = (m - q) / m, a = q > .01 ? (u.x - o.x) / q : Math.cos(u.id), b = q > .01 ? (u.y - o.y) / q : Math.sin(u.id); sx += a * k; sy += b * k; if (lay === 1 && vx * -a + vy * -b > .2) { sx += vy * k * .9; sy -= vx * k * .9 } else if (o.an === 'walk' ? false : o.team === u.team) { const side = (vx * b - vy * a) >= 0 ? 1 : -1; sx += -vy * side * k * -.6; sy += vx * side * k * -.6 } } })
    vx += sx * 1.4; vy += sy * 1.4; const l = Math.hypot(vx, vy) || 1, q = Math.min(sp, d); vx = vx / l * q; vy = vy / l * q
    const ox = u.x, oy = u.y; this.shift(u, vx, vy); u.dir = turn(u.dir, Math.atan2(dy, dx), .35); if (u.an !== 'act' || u.hw < 0) { if (u.an !== 'walk') { u.an = 'walk'; u.at = 0 } }
    if (Math.hypot(u.x - ox, u.y - oy) < sp * .3) { u.st += DT; if (u.st > 1.3) { u.st = 0; u.rp = 0; u.path = null; u.wt++; if (last && d < 3.5) { u.path = [u.x, u.y]; u.pi = 2; return true } } } else u.st = Math.max(0, u.st - DT)
    return false
  }
  private shift(u: Unit, vx: number, vy: number) {
    const w = this.wards[u.team]; if (!w) { this.budge(u, vx, vy); return } // during the peace: along the edge of the other town, never further in
    const ox = u.x, oy = u.y, x = ox - w.x, y = oy - w.y, d = Math.hypot(x, y) || 1, v = (vx * x + vy * y) / d; if (v < 0 && d + v < KEEP) { vx -= v * x / d; vy -= v * y / d }
    this.budge(u, vx, vy); const e = Math.hypot(u.x - w.x, u.y - w.y); if (e < KEEP && e < d) { u.x = ox; u.y = oy }
  }
  private budge(u: Unit, vx: number, vy: number) {
    if (UNITS[u.t].fly) { u.x += vx; u.y += vy; return } const T = u.team, W = this.water(u), wade = u.ford || u.swim, G = wade ? { openAt: (x: number, y: number, t: number) => W.openAt(x, y, t) || W.wet[cell(x, y)] === 1, near: (x: number, y: number, t: number) => W.near(x, y, t) } : W; if (G.openAt(u.x + vx, u.y + vy, T)) { u.x += vx; u.y += vy } else if (G.openAt(u.x + vx, u.y, T)) u.x += vx; else if (Math.abs(vy) > Math.abs(vx) * .35 && G.openAt(u.x, u.y + vy, T)) u.y += vy; else { const l = Math.hypot(vx, vy); for (const k of [1, -1]) { const a = u.x - vy * k + vx * .1, b = u.y + vx * k + vy * .1, f = 9 * k; if (l > 0 && G.openAt(a, b, T) && G.openAt(u.x - vy * f + vx * 9, u.y + vx * f + vy * 9, T)) { u.x = a; u.y = b; return } } if (G.openAt(u.x, u.y + vy, T)) u.y += vy; else if (!G.openAt(u.x, u.y, T)) [u.x, u.y] = G.near(u.x, u.y, T) } }
  /** The last word on ships and engines: after everything has moved, any two hulls that touch are parted. The one under way gives way more. */
  private hulls() {
    const big = this.s.units.filter(u => !u.in && u.hp > 0 && HULL[u.t]), fleet = big.filter(u => UNITS[u.t].naval), piers = this.s.blds.filter(b => b.t === 'dock' && !b.ruin)
    for (const u of fleet) if (u.t !== 'fishboat') for (const b of piers) if (Math.abs(u.x - b.x) < 15 && Math.abs(u.y - b.y) < 15) { const [gap, x, y] = clearance(u, { t: 'dock', x: b.x, y: b.y, dir: 0 }); if (gap < 0) this.shift(u, -x * gap * .3, -y * gap * .3) }
    // a ship that has been trying for fourteen seconds and has not come three metres in a narrow channel, still far from her goal, squeezes past the others of her side for the next six, or two could block a channel for ever
    const now = this.s.time; for (const u of fleet) { const j = u.jam; if (!j || Math.hypot(u.x - j[0], u.y - j[1]) > 3 || u.an !== 'walk' && u.t !== 'fishboat') u.jam = [u.x, u.y, now]; else if (now - j[2] > 14) { let open = 0; for (let i = 0; i < 12; i++) if (this.sea.openAt(u.x + Math.cos(i / 12 * 6.283) * 10, u.y + Math.sin(i / 12 * 6.283) * 10, u.team)) open++; if (open < 8 && (u.t === 'fishboat' || u.o?.x !== undefined && Math.hypot(u.o.x - u.x, u.o.y! - u.y) > 22)) u.slip = now + 6; u.jam = [u.x, u.y, now] } }
    this.part(fleet, .5); this.part(big.filter(u => !UNITS[u.t].naval), .2)
  }
  /** People on foot and horses never stand inside one another for long, not in a melee and not in a narrow pass. Half of them are looked at each step. */
  private elbows() {
    const free = (u: Unit) => !u.in && !u.hid && u.hp > 0 && !UNITS[u.t].engine && !UNITS[u.t].fly && (u.t !== 'villager' || !u.o || u.o.k === 'move')
    for (const u of this.s.units) if ((this.s.tick + u.id) % 2 === 0 && free(u)) { let x = 0, y = 0; const r = UNITS[u.t].r; this.around(u.x, u.y, r * .8 + .75, (o, d) => { if (o === u || !free(o)) return; const m = (r + UNITS[o.t].r) * .8; if (d >= m) return; const k = (m - d) * .3, a = d > .02 ? 0 : u.id * 2.4; x += (d > .02 ? (u.x - o.x) / d : Math.cos(a)) * k; y += (d > .02 ? (u.y - o.y) / d : Math.sin(a)) * k }); const l = Math.hypot(x, y); if (l > .01) { const k = Math.min(1, .14 / l); this.shift(u, x * k, y * k) } }
  }
  private part(fleet: Unit[], room: number) {
    for (let turn = 0; turn < 3; turn++) { let hit = false; for (let i = 0; i < fleet.length; i++) for (let j = i + 1; j < fleet.length; j++) {
      const a = fleet[i], b = fleet[j]; if (Math.abs(a.x - b.x) > 14 || Math.abs(a.y - b.y) > 14 || a.team !== b.team && (a.t === 'fireship' || b.t === 'fireship')) continue
      if (a.team === b.team && ((a.slip ?? 0) > this.s.time || (b.slip ?? 0) > this.s.time)) continue
      const [gap, x, y] = clearance(a, b), need = room - gap; if (need <= 0) continue; hit = true; const ga = a.an === 'walk', gb = b.an === 'walk', k = ga === gb ? .5 : ga ? .75 : .25, ox = a.x, oy = a.y; this.shift(a, x * need * k, y * need * k); const done = (a.x - ox) * x + (a.y - oy) * y, left = Math.max(0, need - done), px = b.x, py = b.y; this.shift(b, -x * left, -y * left); const rest = left - (px - b.x) * x - (py - b.y) * y; if (rest > .05) this.shift(a, x * rest, y * rest)
    } if (!hit) break }
  }
  private settle(u: Unit) { const r = room(u.t), lay = layer(u.t); this.around(u.x, u.y, r + (lay ? 6.5 : 1.2), (o, q) => { if (o === u || layer(o.t) !== lay || o.team !== u.team && q > .3) return; const m = (r + room(o.t)) * .92; if (q < m) { const k = (m - q) * .12, a = q > .01 ? (u.x - o.x) / q : Math.cos(u.id), b = q > .01 ? (u.y - o.y) / q : Math.sin(u.id); this.shift(u, a * k, b * k) } }) }

  // ------------------------------------------------------------ unit behaviour
  private unit(u: Unit) {
    const d = UNITS[u.t], S = this.s; u.at += DT; u.cd -= DT; u.rp -= DT; if (u.slow > 0) u.slow -= DT
    if (u.in && u.tun !== undefined) { u.tun -= DT; if (u.tun > 0) return; const a = this.bid.get(u.in), b = this.bid.get(a?.link ?? 0); u.tun = undefined; if (b && !b.ruin) u.in = b.id; this.alight(u, true); const later = u.q; if (b && !b.found && BUILDS[b.t].tunnel && this.visible(u.x, u.y, 1 - u.team)) this.reveal(b); this.ev.push({ k: 'dig', x: u.x, y: u.y, team: u.team }); u.gx = u.x + (this.rnd() - .5) * 7; u.gy = u.y - 2 - this.rnd() * 4; this.give(u, { k: 'move', x: u.gx, y: u.gy }); u.q = later; return }
    if (u.in) { const h = this.uid.get(u.in) ?? this.bid.get(u.in); if (!h || 'ruin' in h && h.ruin) { this.alight(u, true); return } u.x = h.x; u.y = h.y; if (u.hp < u.max && !d.engine) u.hp = Math.min(u.max, u.hp + (u.t === 'king' ? 7 : 3) * DT); return }
    if (u.still) return; if (u.bound !== undefined) return this.marched(u)
    if (u.swim || u.ford) { // in the water there is nothing but getting out of it: to the place he was sent, or else to the nearest bank
      const was = u.swim; u.swim = this.wet[cell(u.x, u.y)] === 1 || undefined; if (u.swim !== was) { this.ev.push({ k: 'splash', x: u.x, y: u.y, team: u.team }); u.st = 0 }
      if (u.swim) { u.hw = -1; u.tg = 0; if (u.o?.k !== 'move') { if (!u.path || u.pi >= u.path.length) { u.path = null; u.rp = 0 } const q = u.o, [x, y] = q?.x !== undefined && (q.k === 'amove' || q.k === 'guard') ? [q.x, q.y!] : this.grid.near(u.x, u.y, u.team, SWIM); if (!q) { u.gx = x; u.gy = y } this.route(u, pt(x, y), .7); this.walk(u); return } } else if (u.o?.k !== 'move') u.ford = undefined
    }
    if (u.hw >= 0) { u.hw -= DT; if (u.hw < 0) this.strike(u) }
    if (u.an === 'act' && u.at > 1.05 && u.ph !== 'work' && u.ph !== 'dig') { u.an = 'idle'; u.at = 0 }
    if (d.cls === 'support' && u.t !== 'spy' && S.tick % 10 === u.id % 10) this.around(u.x, u.y, d.range, o => { if (o.team === u.team && o.hp < o.max && !UNITS[o.t].engine) o.hp = Math.min(o.max, o.hp + (u.t === 'standard' ? .8 : 2.2) * this.mul(u.team, 'heal') * (1 + .4 * this.tech(u.team, 'surgery'))) })
    if (u.t === 'king' && u.hp < u.max && u.hp > 0) u.hp = Math.min(u.max, u.hp + .8 * DT)
    const o = u.o
    if (o?.k === 'gather') return this.gather(u, o)
    if (o?.k === 'build') return this.construct(u, o)
    if (o?.k === 'enter') return this.board(u, o)
    if (o?.k === 'hunt') return this.chase(u, o)
    if (o?.k === 'guard') return this.sentry(u, o)
    if (o?.k === 'move') { this.route(u, pt(o.x!, o.y!), .7); if (this.walk(u) || u.wt > 6) this.next(u); return }
    if (o?.k === 'attack') { if (!this.uid.has(o.id!) && !(this.bid.has(o.id!) && !this.bid.get(o.id!)!.ruin)) return this.next(u); if (this.uid.has(o.id!) && !this.spots(u.team, this.uid.get(o.id!)!)) return this.next(u); this.engage(u, o.id!); return }
    if (!o && !u.hold && (u.t === 'fishboat' || u.t === 'caravan') && this.rounds(u)) return
    // idle, hold, attack-move and patrol all look for targets
    if (d.dmg > 0 && (S.tick + u.id) % 7 === 0) this.acquire(u, o?.k === 'amove' || o?.k === 'patrol')
    if (u.tg && !d.proj && this.uid.get(u.tg)?.swim) { u.tg = 0; u.path = null; u.rp = 0 }
    if (u.tg) { if (this.valid(u.tg, u.team)) { const stay = u.hold || !!d.fly && !o && this.human(u.team), far = !o && !stay && Math.hypot(u.x - u.gx, u.y - u.gy) > 38; if (!far && this.engage(u, u.tg, stay)) return; if (far) { u.tg = 0; u.o = { k: 'move', x: u.gx, y: u.gy } } } else { u.tg = 0; u.path = null; u.rp = 0 } }
    if (o?.k === 'amove') { this.route(u, pt(o.x!, o.y!), 1); if (this.walk(u) || u.wt > 9) this.next(u); return }
    if (o?.k === 'patrol') { this.route(u, pt(o.x!, o.y!), 1); if (this.walk(u)) { u.o = { ...o, x: o.x2, y: o.y2, x2: o.x, y2: o.y }; u.path = null; u.rp = 0 } return }
    if (u.an === 'walk') { u.an = 'idle'; u.at = 0 } this.settle(u)
    if (!o && !u.hold && !u.tg && Math.hypot(u.x - u.gx, u.y - u.gy) > 4 && u.t !== 'villager' && u.t !== 'fishboat' && u.t !== 'caravan' && S.tick % 60 === u.id % 60) u.o = { k: 'move', x: u.gx, y: u.gy }
  }
  private next(u: Unit) { const n = u.q.shift(); const job = u.job; u.o = null; this.reset(u); u.gx = u.x; u.gy = u.y; if (n) { u.o = n; if (n.x !== undefined) { u.gx = n.x; u.gy = n.y! } } else if (job && u.t === 'villager') u.o = { k: 'gather', id: job.id } }
  /** Seconds of peace left. While both sides prepare, nobody can hurt or capture anybody. In Survival it is simply the time before the first wave. */
  get peace() { const q = this.s.setup; return q.prep && q.mode !== 'Survival' && q.mode !== 'Story' ? Math.max(0, q.prep * 60 - this.s.time) : 0 }
  /** The town this side may not come near yet: the other side's hall, while there is peace. */
  private ward(team: number) { return this.peace && (team === 0 || team === 1) ? this.tc(1 - team) : undefined }
  private wards: (Building | undefined)[] = []; private hushed = -9
  /** Pulls a point that lies too close to the other town back to the edge, on the side it is approached from. */
  private outside(team: number, x: number, y: number, more = 0): [number, number] {
    const w = this.ward(team); if (!w) return [x, y]; const R = KEEP + more, d = Math.hypot(x - w.x, y - w.y); if (d >= R) return [x, y]
    if (this.human(team) && Math.abs(this.s.time - this.hushed) > 2) { this.hushed = this.s.time; this.ev.push({ to: team, k: 'msg', s: 'Peace: nobody may go near the other town until the horn', team }) }
    const o = this.tc(team), ax = d > 8 || !o ? x - w.x : o.x - w.x, ay = d > 8 || !o ? y - w.y : o.y - w.y, l = Math.hypot(ax, ay) || 1; return [w.x + ax / l * R, w.y + ay / l * R]
  }
  private valid(id: number, team: number) { if (this.peace) return false; const t = this.uid.get(id); if (t) return t.hp > 0 && t.team !== team && this.spots(team, t); const b = this.bid.get(id); return !!b && b.team !== team && !b.ruin }
  private acquire(u: Unit, blds: boolean) {
    const d = UNITS[u.t]; if (u.t === 'villager') return; let best = 0, bs = 1e9; const R = u.hold ? this.range(u.t, u.team) + 1 : Math.max(d.sight * .8 * this.air.sight, this.range(u.t, u.team) + 2)
    this.around(u.x, u.y, R, (o, q) => { if (o.team === u.team || o.hp <= 0 || o.hid || o.still || o.bound !== undefined || o.t === 'king' && (this.s.teams[o.team].grip ?? 0) > 0 && !u.hold || UNITS[o.t].fly && !d.proj || (UNITS[o.t].naval || o.swim) && !d.proj || !d.proj && o.t === 'villager' && this.grid.occ[cell(o.x, o.y)] && !this.grid.openAt(o.x, o.y, u.team) /* at work inside a mine: no blade reaches him, so the mine itself is struck */ || !this.spots(u.team, o)) return; const c = UNITS[o.t].cls, v = d.vs?.[c] ?? 1, s = q / v + (c === 'worker' ? 5 : 0) + (o.id === u.tg ? -2.5 : 0) + (c === 'royal' ? -1 : 0); if (d.vs?.building && c !== 'siege' && d.engine && !d.proj) return; if (s < bs) { bs = s; best = o.id } })
    if (!best && (blds || u.team === 1 || u.hold)) for (const b of this.s.blds) if (b.team !== u.team && !b.ruin && !b.still && this.aware(b, u.team)) { const q = rectDist(u.x, u.y, this.solid(b)); if (q > R || (isWall(b.t) || b.t === 'spikes') && !(d.engine && q < 6)) continue; const s = q + (BUILDS[b.t].dmg ? -4 : 0) + 6; if (s < bs) { bs = s; best = b.id } }
    if (best && best !== u.tg && !(u.br && this.bid.has(u.tg))) { u.tg = best; u.path = null; u.rp = 0 }
  }
  /** Soldiers keep watch over a place or a building: they meet whoever comes near, never run far after them, and walk back to their post. `id` is the building, x and y the place to be kept. */
  guard(ids: number[], x: number, y: number, id = 0, form = 'Box', queue = false, team = 0) {
    const us = ids.map(i => this.uid.get(i)).filter((u): u is Unit => !!u && u.team === team && u.t !== 'villager' && UNITS[u.t].dmg > 0), b = this.bid.get(id); if (!us.length) return 0
    if (!b || b.ruin || b.team !== team) { this.moveGroup(us.map(u => u.id), x, y, 'guard', form, queue, team); return us.length }
    const R = this.rect(b), got: [number, number][] = [], side = 2 * (b.w + b.d) + 16; let row = 0, k = 0, per = Math.max(1, Math.min(us.length, Math.floor(side / 2.2)))
    // posts lie evenly on a line around the walls; a large company stands in several rows
    for (const u of us) {
      if (k >= per) { k = 0; row++; per = Math.max(1, Math.floor((side + row * 16) / 2.2)) } const e = 2 + row * 2 + UNITS[u.t].r, w = b.w + e * 2, h = b.d + e * 2; let s = (k + .5) / per * 2 * (w + h), px = 0, py = 0; k++
      if (s < w) { px = R.x0 - e + s; py = R.y0 - e } else if ((s -= w) < h) { px = R.x1 + e; py = R.y0 - e + s } else if ((s -= h) < w) { px = R.x1 + e - s; py = R.y1 + e } else { s -= w; px = R.x0 - e; py = R.y1 + e - s }
      if (UNITS[u.t].naval) [px, py] = this.berth(u.t, px, py, 0, got, ids); else if (!UNITS[u.t].fly) [px, py] = this.grid.near(px, py, 0, 45); got.push([px, py]); this.give(u, { k: 'guard', x: px, y: py, x2: b.x, y2: b.y, id }, queue)
    } return us.length
  }
  private sentry(u: Unit, o: Order) {
    const d = UNITS[u.t], cx = o.x2 ?? o.x!, cy = o.y2 ?? o.y!, b = o.id ? this.bid.get(o.id) : undefined, reach = 20 + (b ? Math.max(b.w, b.d) / 2 : 0) + (d.proj ? 4 : 0)
    const off = (id: number) => { const t = this.uid.get(id) ?? this.bid.get(id); return t ? Math.hypot(t.x - cx, t.y - cy) : 1e9 }
    if ((this.s.tick + u.id) % 7 === 0) { this.acquire(u, false); if (u.tg && off(u.tg) > reach + 6) u.tg = 0; if (!u.tg) { let best = 0, bd = 1e9; this.around(cx, cy, reach, (t, q) => { if (t.team !== u.team && t.hp > 0 && !t.hid && !t.mask && !((UNITS[t.t].fly || UNITS[t.t].naval) && !d.proj) && this.spots(u.team, t) && q < bd) { bd = q; best = t.id } }); if (best) { u.tg = best; u.path = null; u.rp = 0 } } }
    if (u.tg) { if (this.valid(u.tg, u.team) && off(u.tg) <= reach + 6 && Math.hypot(u.x - cx, u.y - cy) < reach + 10 && this.engage(u, u.tg)) return; u.tg = 0; u.path = null; u.rp = 0 }
    if (Math.hypot(u.x - o.x!, u.y - o.y!) > (u.ph === 'work' ? 2.5 : 1)) { if (u.rp > 0 && u.path && !u.path.length) return this.settle(u); /* waiting before another try */ u.ph = 'go'; this.route(u, pt(o.x!, o.y!), .7); if (this.walk(u) || u.wt > 6) { u.wt = 0; u.path = []; u.pi = 0; u.rp = 3; u.ph = 'work'; if (u.an === 'walk') { u.an = 'idle'; u.at = 0 } } return }
    u.ph = 'work'; u.wt = 0; u.path = null; if (u.an === 'walk') { u.an = 'idle'; u.at = 0; if (b) u.dir = Math.atan2(u.y - cy, u.x - cx) } this.settle(u)
  }
  /** Can this fighter bring down an animal? Anyone with a weapon who walks or rides. */
  canHunt(u: Unit) { const d = UNITS[u.t]; return u.t !== 'villager' && d.dmg > 0 && !d.engine && !d.fly && !d.naval && u.t !== 'king' }
  /** Soldiers and archers kill the animal, then villagers near by carry the meat home. */
  private chase(u: Unit, o: Order) {
    // an enemy close by comes first; the hunt goes on afterwards
    if ((this.s.tick + u.id) % 7 === 0) this.acquire(u, false); if (u.tg) { if (this.valid(u.tg, u.team) && this.uid.has(u.tg) && this.dist(u, u.tg) < 22) { this.engage(u, u.tg); return } u.tg = 0; u.path = null; u.rp = 0 }
    let n = this.nodeId.get(o.id!); if (!n || n.dead) { const m = u.q.length ? null : this.preyNear(u.x, u.y, 16, u.team); if (!m) return this.next(u); u.o = { ...o, id: m.id }; u.path = null; u.rp = 0; n = m }
    const r = Math.max(1.4, this.range(u.t, u.team)), D = Math.hypot(n.x - u.x, n.y - u.y); if (D <= r) {
      u.dir = turn(u.dir, Math.atan2(n.y - u.y, n.x - u.x), .3); u.path = null; u.rp = 0; u.wt = 0; if (u.an === 'walk') { u.an = 'idle'; u.at = 0 }
      if (u.cd <= 0) { u.cd = UNITS[u.t].rate; u.an = 'act'; u.at = 0; u.hw = .42; u.ht = n.id } return
    }
    if (u.rp > 0 && u.path && !u.path.length) return  // waiting before another try
    if (u.rp > .8) u.rp = .8; this.route(u, pt(n.x, n.y), Math.max(.9, r * .8)); if (this.walk(u)) {
      u.path = null; u.rp = Math.min(u.rp, .3); if ((D < r + 3 || this.grid.los(u.x, u.y, n.x, n.y, u.team)) && ++u.wt < 30) return
      u.rp = 1.5; u.path = []; u.pi = 0; if (u.an === 'walk') { u.an = 'idle'; u.at = 0 } if (++u.wt > 3) { if (this.human(u.team)) this.ev.push({ to: u.team, k: 'msg', s: 'Your hunters cannot reach that animal', team: 0 }); this.next(u) }  // it stands behind water or rock
    }
  }
  private preyNear(x: number, y: number, max: number, team: number) { let best: Node | null = null, bd = max; for (const n of this.s.nodes) if (n.k === 'beast' && !n.dead && (team || this.seen[this.fc(n.x, n.y)])) { const d = Math.hypot(n.x - x, n.y - y); if (d < bd) { bd = d; best = n } } return best }
  /** A blow or shot reaches an animal: it falls after a few, and the herd bolts. */
  private wound(n: Node, dmg: number, x: number, y: number, team: number) {
    if (n.dead) return; n.hp = (n.hp ?? PREY[n.v] ?? 30) - dmg; for (const m of this.s.nodes) if (m.k === 'beast' && !m.dead && Math.hypot(m.x - n.x, m.y - n.y) < 9) { const a = Math.atan2(m.y - y, m.x - x); m.tx = m.x + Math.cos(a) * 9; m.ty = m.y + Math.sin(a) * 9; m.run = 3 }
    if (n.hp > 0) return; n.dead = true; n.by = team; this.ev.push({ k: 'slain', x: n.x, y: n.y, t: n.v, id: n.id }); this.fetch(n)
  }
  /** Meat brought down by soldiers: an idle villager comes for it. If all are busy, one leaves the work nearest by, two at most, and goes back to it afterwards. */
  private fetch(n: Node) {
    const team = n.by!, V = this.s.units.filter(u => u.team === team && u.t === 'villager' && !u.in); if (V.some(u => u.job?.id === n.id || u.o?.k === 'gather' && u.o.id === n.id)) return
    const lent = V.filter(u => u.was).length; let v: Unit | null = null, bd = 1e9; for (const u of V) { const idle = !u.o, d = Math.hypot(u.x - n.x, u.y - n.y) + (idle ? 0 : 60); if (!idle && (lent > 1 || u.was || u.o!.k !== 'gather' || u.q.length || u.car || !u.job || u.job.r === 'food')) continue; if (d < bd && d < (idle ? 60 : 110)) { bd = d; v = u } }
    if (v) { const was = v.o ? v.job : undefined; this.give(v, { k: 'gather', id: n.id }); v.was = was }
  }
  private engage(u: Unit, id: number, hold = false): boolean {
    const r = this.range(u.t, u.team), D = this.dist(u, id), t = this.uid.get(id), b = this.bid.get(id)
    if (D <= r) {
      const tx = t ? t.x : b!.x, ty = t ? t.y : b!.y; u.dir = turn(u.dir, Math.atan2(ty - u.y, tx - u.x), .3); if (u.an === 'walk') { u.an = 'idle'; u.at = 0 } u.path = null; u.rp = 0
      if (u.cd <= 0) { const g = this.grp(u.t); u.cd = UNITS[u.t].rate / (this.mul(u.team, 'rate_' + g) * this.mul(u.team, 'rate_all')) * (.94 + this.rnd() * .12); u.an = 'act'; u.at = 0; u.hw = UNITS[u.t].engine ? .15 : .42; u.ht = id } else this.settle(u); return true
    }
    if (hold) return false; if (UNITS[u.t].mounted && D > 7) u.charge = 1
    if (t && D < 5 && this.water(u).los(u.x, u.y, t.x, t.y, u.team)) { u.path = [t.x, t.y]; u.pi = 0; u.rp = .3 } else { if (u.rp > .8 && t) u.rp = .8; this.route(u, t ? pt(t.x, t.y) : this.solid(b!), Math.max(.9, r * .8)) }
    if (this.walk(u)) { u.path = null; u.rp = Math.min(u.rp, .3) } return true
  }
  private strike(u: Unit) {
    const d = UNITS[u.t], t = this.uid.get(u.ht), b = this.bid.get(u.ht), prey = this.nodeId.get(u.ht); if (prey) { if (prey.dead) return; if (d.proj) this.fire(u.x, u.y, 1.4, prey.x, prey.y, d.proj, d.dmg, u.team, prey.id, u.id, 0, d.vs); else if (Math.hypot(prey.x - u.x, prey.y - u.y) < d.range + 2) this.wound(prey, d.dmg, u.x, u.y, u.team); return } if (!t && !b) return; const T = u.team, S = this.s, g = this.grp(u.t); let dmg = d.dmg * (1 + u.rk * .1) * this.mul(T, 'dmg_' + g) * (1 + .15 * this.tech(T, d.proj ? 'fletching' : 'blades')); if (u.t === 'king') dmg *= this.mul(T, 'king'); if (['ball', 'boulder'].includes(d.proj ?? '') || ['handgun', 'musketeer', 'organgun'].includes(u.t)) dmg *= 1 + .2 * this.tech(T, 'gunpowder'); if (this.s.units.length < 900 && d.cls !== 'siege') { let f = false; this.around(u.x, u.y, 9, o => { if (o.t === 'standard' && o.team === T) f = true }); if (f) dmg *= 1.15 }
    if (d.cls === 'cavalry' && u.t !== 'camel') { let shy = false; this.around(u.x, u.y, FRIGHT.near, o => { if (o.t === 'camel' && o.team !== T && !o.in) shy = true }); if (shy) dmg *= 1 - FRIGHT.less }
    if (this.led(u, 'chargeTo')) dmg *= 1 + HERO.dmg; if (u.hp < u.max * .3) dmg *= this.mul(T, 'laststand'); if (T === 0 && S.buffs.ambush > S.time) dmg *= 2; const k = this.king(T); if (k && k !== u && Math.hypot(k.x - u.x, k.y - u.y) < (k.banner ? BANNER : 11) * this.mul(T, 'aura')) dmg *= 1 + (k.banner ? .3 : .15) * this.mul(T, 'aura'); if (u.charge) { dmg *= u.charge > 0 ? 1.8 : 1; u.charge = 0 }
    if (u.t === 'fireship' && t && Math.hypot(t.x - u.x, t.y - u.y) > d.splash! - .05) { u.cd = .2; return } // it was pushed out of reach: keep the fire for later
    if (u.t === 'fireship') { const D0 = dmg, R = d.splash!; this.ev.push({ k: 'land', t: 'boulder', x: u.x, y: u.y }, { k: 'land', t: 'ball', x: u.x + 1.5, y: u.y - 1 }); this.around(u.x, u.y, R, (o, q) => { if (o.team !== T) this.hurt(o, D0 * (1 - .5 * q / R), 0, 'blast', T) }); for (const o of [...S.blds]) if (o.team !== T && !o.ruin && rectDist(u.x, u.y, this.solid(o)) < R) this.hurtB(o, D0 * d.vs!.building!, T, u.id); if (this.uid.has(u.id)) this.kill(u); return }
    if (d.proj) {
      if (d.proj !== 'rock' && d.proj !== 'boulder') dmg *= 1 + this.add(T, 'fire') * this.air.fire; const n = d.proj === 'arrow' ? 1 + this.add(T, 'multishot') : 1
      for (let i = 0; i < n; i++) this.fire(u.x, u.y, d.engine ? 2 : 1.4, t ? t.x : b!.x, t ? t.y : b!.y, d.proj, dmg, T, u.ht, u.id, (d.splash ?? 0) * this.mul(T, 'splash'), d.vs, i * .12); return
    }
    if (this.dist(u, u.ht) > d.range + 1.6) return; if (t) { this.hurt(t, dmg * (d.vs?.[UNITS[t.t].cls] ?? 1), u.id, 'melee', T); if (u.t === 'scimitar') { const by: [Unit, number][] = []; this.around(t.x, t.y, SWEEP.near, (o, q) => { if (o.team !== T && o !== t && !o.in && !UNITS[o.t].fly && !UNITS[o.t].naval) by.push([o, q]) }); for (const [o] of by.sort((p, q) => p[1] - q[1] || p[0].id - q[0].id).slice(0, SWEEP.more)) this.hurt(o, dmg * SWEEP.part, u.id, 'melee', T) } if (d.mounted && this.add(T, 'thunder')) this.around(t.x, t.y, 2.6, o => { if (o.team !== T && o !== t) this.hurt(o, dmg * .5, u.id, 'melee', T) }) } else this.hurtB(b!, dmg * (d.vs?.building ?? .5), T, u.id); this.ev.push({ k: 'clash', x: u.x, y: u.y, t: u.t })
  }
  private fire(x: number, y: number, h: number, tx: number, ty: number, k: string, dmg: number, team: number, tgt: number, src: number, splash: number, vs?: Shot['vs'], delay = 0) {
    const d = Math.hypot(tx - x, ty - y), sp = { arrow: 24, bolt: 32, ball: 60, rock: 15, boulder: 14 }[k] ?? 24; if (splash) { const j = d * .035; tx += (this.rnd() - .5) * 2 * j; ty += (this.rnd() - .5) * 2 * j }
    this.s.shots.push({ x, y, sx: x, sy: y, tx, ty, h0: h, t: -delay, T: Math.max(.12, d / sp), k, dmg, team, tgt, src, splash, vs, pierce: k === 'arrow' || k === 'bolt' ? this.add(team, 'pierce') : 0 }); this.ev.push({ k: 'fire', t: k, x, y, n: Math.atan2(ty - y, tx - x), id: src }); const s = this.uid.get(src); if (s) { s.loud = this.s.time; s.cov = undefined }
  }
  private shots() {
    const S = this.s; for (let i = S.shots.length - 1; i >= 0; i--) {
      const q = S.shots[i]; q.t += DT; if (q.t < 0) continue; const t = this.uid.get(q.tgt); const prey = t ? undefined : this.nodeId.get(q.tgt), mark = t ?? prey; if (mark && !q.splash) { q.tx = mark.x; q.ty = mark.y } const f = Math.min(1, q.t / q.T); q.x = q.sx + (q.tx - q.sx) * f; q.y = q.sy + (q.ty - q.sy) * f; if (f < 1) continue; S.shots.splice(i, 1)
      const b = this.bid.get(q.tgt); this.ev.push({ k: 'land', t: q.k === 'ball' && !q.splash ? 'shot' : q.k, x: q.tx, y: q.ty })
      if (prey) { this.wound(prey, q.dmg, q.sx, q.sy, q.team); continue }
      if (q.splash) { this.around(q.tx, q.ty, q.splash + .5, (o, d) => { if (o.team !== q.team) this.hurt(o, q.dmg * (q.vs?.[UNITS[o.t].cls] ?? 1) * (1 - .55 * Math.min(1, d / q.splash)), q.src, 'blast', q.team) }); for (const o of [...S.blds]) if (o.team !== q.team && !o.ruin && (o === b || rectDist(q.tx, q.ty, this.solid(o)) < q.splash * .6)) this.hurtB(o, q.dmg * (q.vs?.building ?? 1), q.team, q.src) }
      else if (t) { this.hurt(t, q.dmg * (q.vs?.[UNITS[t.t].cls] ?? 1), q.src, 'shot', q.team); if (q.pierce) { let n = 0; this.around(t.x, t.y, 2.4, o => { if (o !== t && o.team !== q.team && !n++) this.hurt(o, q.dmg * .7, q.src, 'shot', q.team) }) } } else if (b && !b.ruin) this.hurtB(b, q.dmg * (.12 + this.add(q.team, 'fire') * .4 * this.air.fire) * (1 + .3 * this.tech(q.team, 'wildfire') * this.air.fire) * (q.vs?.building ?? 1) * (q.k === 'ball' ? 2 : 1), q.team, q.src)
    }
  }
  hurt(t: Unit, raw: number, src: number, how: string, team: number) {
    if (t.team !== team && this.peace) return
    if (t.team === 0 && this.god(0, 'safe')) return
    if (t.in || t.still || t.bound !== undefined) return; if (t.t === 'king' && this.has('guardhq', t.team)) raw *= .75; if (UNITS[t.t].mounted) raw *= 1 - .15 * this.tech(t.team, 'barding'); if (UNITS[t.t].engine && how === 'shot') raw *= 1 + .3 * this.tech(team, 'wildfire')
    if (t.hp <= 0) return; const S = this.s, g = this.grp(t.t); t.loud = S.time; t.cov = undefined; if (t.mask) this.unmask(t, true); { const a = this.uid.get(src); if (a) { a.loud = S.time; a.cov = undefined } } let arm = UNITS[t.t].armor + this.add(t.team, 'armor_' + g) + (g === 'worker' ? 0 : this.tech(t.team, 'plate')); if (t.team === 1) { const e = S.units.find(o => o.t === 'emperor'); if (e && Math.hypot(e.x - t.x, e.y - t.y) < 14) arm += 4 }
    let d = Math.max(raw * .2, raw - arm); if (how === 'shot' && g === 'infantry') d *= this.mul(t.team, 'arrowproof'); if (t.team === 0 && S.buffs.iron > S.time) d *= .5; if (this.horn && t.team === 1 && team === 0) { const h = this.uid.get(this.horn), w = this.uid.get(src); if (h && w && w !== h && Math.hypot(h.x - w.x, h.y - w.y) < ROUND) d *= 1.2 } if (how === 'shot' && partsOf(t.t)?.[0] === 'beetle') d *= .6; if (this.led(t, 'wallTo')) d *= 1 - HERO.shield; if (t.ward && t.ward > S.time) d *= .5; if (t.trick && this.allied(t)) d *= 1 - OATH.less; t.hp -= d; if (t.hp <= 0 && t.trick === 'rise' && !t.risen) { t.risen = true; t.hp = t.max / 2; this.ev.push({ k: 'power' }, { k: 'msg', s: `${t.name} gets up again!` }); return } const a = this.uid.get(src)
    if (how !== 'blast' || this.rnd() < .4) this.ev.push({ k: 'blood', x: t.x, y: t.y, t: t.t }); if (this.human(t.team) && S.tick % 5 === 0) this.ev.push({ to: t.team, k: 'alarm', x: t.x, y: t.y, t: t.t })
    if (a) this.rouse(t.x, t.y, t.team, a.id)
    if (a && (!t.o || t.o.k === 'guard') && !t.tg && t.t !== 'villager' && !t.hold) { t.tg = a.id; t.path = null; t.rp = 0 } if (a && t.t === 'villager' && t.team === 1 && UNITS[a.t].cls !== 'worker') { const c = this.tc(1); if (c && t.o?.k !== 'move') { t.q = []; const job = t.job; t.o = { k: 'move', x: c.x, y: c.y - 8 }; this.reset(t); t.job = job } }
    if (t.hp <= 0) { if (a) { a.kills++; const rk = a.kills >= 14 ? 3 : a.kills >= 7 ? 2 : a.kills >= 3 ? 1 : 0; if (rk > a.rk && a.t !== 'villager' && !UNITS[a.t].boss) { a.rk = rk; const m = this.maxHp(a); a.hp += m - a.max; a.max = m; if (a.team === 0) this.ev.push({ k: 'rank', x: a.x, y: a.y }) } } S.teams[team].killed++; S.teams[t.team].lost++; if (this.add(team, 'bounty')) S.teams[team].res.gold += this.add(team, 'bounty'); if (team === 0 && a) S.seenBy['by_' + UNITS[a.t].cls] = (S.seenBy['by_' + UNITS[a.t].cls] ?? 0) + 1; this.kill(t) }
  }
  /** Fishing boats and caravans work a round on their own until they are told otherwise. */
  private rounds(u: Unit): boolean {
    const own = (l: string[]) => this.s.blds.filter(b => b.team === u.team && b.p >= 1 && !b.ruin && l.includes(b.t)), D = (b: Building) => Math.hypot(b.x - u.x, b.y - u.y); u.tn ??= { k: 0, x: u.x, y: u.y, w: 0 }; const n = u.tn
    if (n.w > 0) { n.w -= DT; if (u.an === 'walk') { u.an = 'idle'; u.at = 0 } return true }
    if (u.t === 'fishboat') {
      const h = own(['dock']).sort((a, b) => D(a) - D(b))[0]; if (!h) return false
      if (n.k === 0) { const a = this.rnd() * 6.28, r = 14 + this.rnd() * 20; [n.x, n.y] = this.sea.near(h.x + Math.cos(a) * r, h.y + Math.sin(a) * r, u.team); n.k = 1; u.path = null; u.rp = 0 }
      if (n.k === 2 && D(h) < 13) { const c = 30 * this.mul(u.team, 'g_food') * this.gain(u.team); this.s.teams[u.team].res.food += c; this.earn(u, 'food', c); n.k = 0; n.w = 1.5; u.path = null; u.rp = 0; return true }
      if (n.k === 2) [n.x, n.y] = this.sea.near(h.x, h.y, u.team); this.route(u, pt(n.x, n.y), 1); if (this.walk(u) || u.wt > 5) { u.wt = 0; u.path = null; u.rp = 0; if (n.k === 1) { n.k = 2; n.w = 6 } else if (D(h) >= 13) n.k = 0 } return true
    }
    const m = own(['market']), t = this.tc(u.team); if (!m.length || !t) return false; const far = m.sort((a, b) => Math.hypot(b.x - t.x, b.y - t.y) - Math.hypot(a.x - t.x, a.y - t.y))[0], g = n.k % 2 ? t : far
    this.route(u, this.solid(g), 1.8); if (this.walk(u) || rectDist(u.x, u.y, this.solid(g)) < 2.6) { const c = Math.round((8 + Math.hypot(far.x - t.x, far.y - t.y) * .55) * (this.court(u.team) ? COURT.road : 1) * this.mul(u.team, 'g_gold') * this.gain(u.team)); if (n.k) { this.s.teams[u.team].res.gold += c; this.earn(u, 'gold', c) } n.k++; n.w = 2; u.path = null; u.rp = 0 } else if (u.wt > 5) { u.wt = 0; n.k++ } return true
  }
  private earn(u: Unit, t: Res, n: number) { if (this.human(u.team)) this.ev.push({ to: u.team, k: 'earn', x: u.x, y: u.y, t, n: Math.round(n) }) }
  /** Idle soldiers nearby come to the aid of whoever is being attacked. */
  private rouse(x: number, y: number, team: number, foe: number) { if (this.s.tick % 6) return; this.around(x, y, 30, o => { if (o.team === team && (!o.o || o.o.k === 'guard') && !o.tg && !o.hold && o.t !== 'villager' && o.t !== 'king' && UNITS[o.t].dmg) { o.tg = foe; o.path = null; o.rp = 0 } }) }
  /** The general of one side, if he is on his feet. */
  hero(team: number) { return this.s.teams[team].hero ? this.s.units.find(u => u.t === 'general' && u.team === team) : undefined }
  private general(team: number, x: number, y: number) { const u = this.addUnit('general', team, x, y), H = this.s.teams[team].hero!; u.name = GENERALS[kingdomId(team ? this.s.setup.rival : this.s.setup.me, team)]; u.kills = H.kills; u.rk = H.rk; u.hp = u.max = this.maxHp(u); return u }
  /** Is a soldier close enough to his general while that ability works? */
  private led(u: Unit, k: 'chargeTo' | 'wallTo') { const H = this.s.teams[u.team].hero; if (!H || H[k] <= this.s.time || UNITS[u.t].cls === 'worker' || UNITS[u.t].engine) return false; const h = this.hero(u.team); return !!h && Math.hypot(h.x - u.x, h.y - u.y) < HERO.r }
  /** Seconds until an ability can be used again, or -1 without a general. */
  ready(k: 'charge' | 'wall', team = 0) { const H = this.s.teams[team].hero; return H && this.hero(team) ? Math.max(0, H[k] - this.s.time) : -1 }
  lead(k: 'charge' | 'wall', team = 0) { const h = this.hero(team), H = this.s.teams[team].hero; if (!h || !H || h.in || this.ready(k, team) > 0) return false; H[k] = this.s.time + HERO.wait; H[`${k}To`] = this.s.time + HERO.time; for (const t of this.s.setup.friend ? [0, 1] : [0]) if (t === team || this.spots(t, h)) this.ev.push({ to: t, k: 'msg', s: `${h.name}: ${k === 'charge' ? 'Charge!' : 'Shields up!'}` }); return true }
  /** Once a second: the fallen general comes back to his hall, and the rival's general gives his orders. */
  private heroes() {
    for (const t of [0, 1]) { const H = this.s.teams[t].hero, tc = H?.back && this.s.time >= H.back ? this.tc(t) : undefined; if (H && tc) { H.back = undefined; const u = this.general(t, tc.x + 3, tc.y - tc.d / 2 - 3); if (this.human(t)) this.ev.push({ to: t, k: 'msg', s: `${u.name} is back` }) } }
    const h = this.hero(1); if (!h || h.in || this.s.setup.friend) return; let own = 0, foes = 0; this.around(h.x, h.y, HERO.r, o => { if (UNITS[o.t].cls === 'worker') return; if (o.team === 1) own++; else if (this.spots(1, o)) foes++ }); if (foes < 3 || own < 4) return; const H = this.s.teams[1].hero!; if (H.chargeTo > this.s.time || H.wallTo > this.s.time) return; if (!(foes > own ? this.lead('wall', 1) : this.lead('charge', 1))) this.lead(foes > own ? 'charge' : 'wall', 1)
  }
  private kill(t: Unit) {
    if (t.t === 'general') { const H = this.s.teams[t.team].hero; if (H) { H.back = this.s.time + HERO.back; H.kills = t.kills; H.rk = t.rk; H.chargeTo = H.wallTo = 0; this.news({ k: 'msg' }, t.team, `${t.name} has fallen. He comes back in ${HERO.back / 60} minutes`, `${t.name} has fallen`) } }
    const S = this.s, drowned: Unit[] = [] /* too far from any shore */; if (t.t === 'decoy') this.news({ k: 'msg' }, t.team, 'Your decoy King has fallen', 'That was only a decoy King'); if (UNITS[t.t].hold) for (const p of this.aboard(t.id)) { if (!this.alight(p, true)) { if (p.t === 'king') { const [x, y] = this.grid.near(t.x, t.y, p.team, 400); p.x = p.gx = x; p.y = p.gy = y; p.in = undefined } else drowned.push(p) } if (UNITS[t.t].fly || UNITS[t.t].naval) p.hp = Math.max(1, p.hp * .5) }
    if (drowned.length && this.human(t.team)) this.ev.push({ to: t.team, k: 'msg', s: `${drowned.length} drowned far from the shore`, team: t.team }); for (const p of drowned) { S.teams[p.team].lost++; this.gone(p) }
    S.units.splice(S.units.indexOf(t), 1); this.uid.delete(t.id); this.ev.push({ k: 'die', x: t.x, y: t.y, t: t.t, team: t.team, n: t.dir })
    if (t.t === 'king') { S.over = t.team === 0 ? { win: false, why: this.stage?.m.killed ?? 'The King is dead.' } : { win: true, why: 'The enemy King is dead.', how: 'killed' }; this.ev.push({ k: 'over' }) }
    if (t.trick && t.team === 1 && S.trek) { const n = spoil(S.trek.parts ??= [], () => this.rnd()); S.trek.parts.push(n); this.ev.push({ k: 'part', s: PARTS[n].name }) } if (!t.team && partsOf(t.t)) this.ev.push({ k: 'msg', s: `${UNITS[t.t].name} is destroyed` })
    const p = UNITS[t.t].boss && Object.entries(POWERS).find(([, q]) => q.from === t.t); if (p) { S.powers.push({ id: p[0], charges: p[1].charges, until: S.wave.n + 3 }); while (S.powers.length > 2) S.powers.shift(); this.ev.push({ k: 'msg', s: `${t.name?.split(',')[0] ?? UNITS[t.t].name} slain. Captured: ${p[1].name}` }) }
  }
  hurtB(b: Building, raw: number, team: number, src = 0) {
    if (b.team !== team && this.peace) return
    if (b.team === 0 && team === 1 && this.god(0, 'safe')) return
    if (b.ruin || b.still) return; if (b.t === 'fort') { const l = this.aboard(b.id), o = l[Math.floor(this.rnd() * l.length)]; this.ev.push({ k: 'chip', x: b.x, y: b.y, t: b.t }); if (o) { o.in = undefined; this.hurt(o, raw * .6, src, 'blast', team); if (o.hp > 0) { o.in = b.id; o.tg = 0 } } this.empty(b); return }
    b.hp -= Math.max(raw * .25, raw - (BUILDS[b.t].cost.stone ? 4 : 0)); this.ev.push({ k: 'chip', x: b.x, y: b.y, t: b.t }); if (this.human(b.team) && this.s.tick % 5 === 0) this.ev.push({ to: b.team, k: 'alarm', x: b.x, y: b.y, t: b.t }); if (this.uid.has(src)) this.rouse(b.x, b.y, b.team, src)
    if (b.hp <= 0) { this.s.teams[team].killed++; this.ruin(b) }
  }
  private ruin(b: Building) {
    const S = this.s; this.stamp(b, false); b.ruin = S.time; b.hp = 0; b.q = []; const inner = b.t === 'tc' ? this.aboard(b.id).find(p => p.t === 'king') : undefined; for (const p of this.aboard(b.id)) this.alight(p, true); if (b.node) { const n = this.nodeId.get(b.node); if (n) n.busy = undefined } this.ev.push({ k: 'collapse', x: b.x, y: b.y, t: b.t, n: b.w }); if (b.t === 'tc') {
      const T = S.teams[b.team], W = S.teams[1 - b.team]; for (const r of RES) { const q = Math.floor(T.res[r] * .3); T.res[r] -= q; if (S.setup.mode !== 'Survival') W.res[r] += q } if (inner) { const p = this.refuge(inner); if (p) { [inner.x, inner.y] = p; this.next(inner); inner.loud = undefined } }
      this.news({ k: 'fallen', team: b.team, x: inner?.x, y: inner?.y }, b.team, inner ? 'Town hall lost. The King has escaped' : 'Town hall lost', 'Enemy town hall destroyed')
    }
    for (const u of S.units) if (u.tg === b.id) { u.tg = 0; u.path = null; u.rp = 0 } this.bid.delete(b.id); this.bid.set(b.id, b)
  }

  // ------------------------------------------------------------ work
  private drop(u: Unit, r: Res) { let best: Building | null = null, bd = 1e9; for (const b of this.s.blds) if (b.team === u.team && b.p >= 1 && !b.ruin && BUILDS[b.t].drop?.includes(r)) { const d = rectDist(u.x, u.y, this.solid(b)); if (d < bd) { bd = d; best = b } } return best }
  nearestNode(x: number, y: number, k: NodeKind, max = 40, team = 0) { let best: Node | null = null, bd = max; for (const n of this.s.nodes) if (n.k === k && !n.busy && (!this.human(team) || (team ? this.seen1 : this.seen)[this.fc(n.x, n.y)])) { const d = Math.hypot(n.x - x, n.y - y) + (k === 'tree' || k === 'beast' ? (this.workers.get(n.id) ?? 0) * 2.5 : 0); if (d < bd) { bd = d; best = n } } return best }
  /** Another animal already lying near by, with nobody working on it. */
  private meatNear(u: Unit) { return this.s.nodes.find(n => n.k === 'beast' && n.dead && !this.workers.get(n.id) && Math.hypot(n.x - u.x, n.y - u.y) < 32) ?? null }
  private gather(u: Unit, o: Order) {
    const n = this.nodeId.get(o.id!), b0 = this.bid.get(o.id!), b = b0 && !b0.ruin && b0.team === u.team ? b0 : undefined, mine = b?.node ? this.nodeId.get(b.node) : undefined, r: Res | null = b?.t === 'farm' ? 'food' : mine ? mine.k as Res : n ? (n.k === 'tree' ? 'wood' : n.k === 'beast' ? 'food' : n.k as Res) : null
    if (u.ph === 'back' && u.car) {
      const d = this.drop(u, u.car.r); if (!d) { u.an = 'idle'; return } const R = this.solid(d); if (rectDist(u.x, u.y, R) < 1.5) { const T = this.s.teams[u.team]; { const n = u.car.n * this.gain(u.team); T.res[u.car.r] += n; T.gathered += n } u.car = null; u.ph = 'go'; u.path = null; u.rp = 0; if (u.q.length) this.next(u); return }
      this.route(u, R, 1.2); if (this.walk(u)) { u.path = null; u.rp = 0 } return
    }
    if (!r || b && b.p < 1) { if (u.car) { this.free(u); u.ph = 'back'; u.path = null; u.rp = 0; return } const k = u.job?.r; if (u.was && !this.meatNear(u)) { const w = u.was, h = this.bid.get(w.id); u.was = undefined; const id = this.nodeId.has(w.id) || h && !h.ruin ? w.id : w.r === 'food' ? 0 : this.nearestNode(u.x, u.y, w.r === 'wood' ? 'tree' : w.r as NodeKind, 60, u.team)?.id; if (id) { this.give(u, { k: 'gather', id }); return } } const m = u.was ? this.meatNear(u) : k ? this.nearestNode(u.x, u.y, k === 'wood' ? 'tree' : k === 'food' ? 'beast' : k as NodeKind, k === 'food' ? 32 : 45, u.team) : null; if (m) { u.o = { k: 'gather', id: m.id }; u.job = { id: m.id, r: k! }; this.reset(u) } else { u.job = undefined; this.next(u) } return }
    if (n?.busy) { const m = this.bid.get(n.busy); if (m && m.team === u.team && m.p >= 1) { u.o = { k: 'gather', id: m.id }; u.job = { id: m.id, r }; this.reset(u); return } }
    if (b && !u.job && (this.workers.get(b.id) ?? 0) >= (b.t === 'farm' ? 5 : 8)) { this.ev.push({ k: 'msg', s: `${BUILDS[b.t].name}: no free places`, team: u.team }); this.next(u); return }
    if (!u.job || u.job.id !== o.id) { u.job = { id: o.id!, r }; this.workers.set(o.id!, (this.workers.get(o.id!) ?? 0) + 1) } if (u.car && u.car.r !== r) u.car = null
    if (b?.node && mine) { this.shaft(u, b, mine, r); return }
    let goal: Rect, reach = 1.1
    if (b?.t === 'farm') { u.spot ??= [b.x - 1 + this.rnd() * 7, b.y - 3.6 + this.rnd() * 7.2]; goal = pt(...u.spot); reach = .8 } else if (b) goal = this.solid(b); else { goal = pt(n!.x, n!.y); reach = n!.k === 'tree' || n!.k === 'beast' ? 1.3 : 3 }
    if (u.ph !== 'work') { if (rectDist(u.x, u.y, goal) <= reach + .35) { u.ph = 'work'; u.at = 0; if (n?.k === 'beast' && !n.dead) { n.dead = true; this.ev.push({ k: 'slain', x: n.x, y: n.y, t: n.v, id: n.id }) } } else { this.route(u, goal, reach); if (this.walk(u) && rectDist(u.x, u.y, goal) > reach + .5) { u.path = null; u.rp = 0; if (u.wt > 3) { u.wt = 0; const m = n && this.nearestNode(u.x + (this.rnd() - .5) * 16, u.y + (this.rnd() - .5) * 16, n.k, 40, u.team); if (m) { u.o = { k: 'gather', id: m.id }; u.job = { id: m.id, r } } } } return } }
    const cx = b?.t === 'farm' ? u.x + Math.cos(u.id) : b ? b.x : n!.x, cy = b?.t === 'farm' ? u.y + Math.sin(u.id) : b ? b.y : n!.y; u.dir = turn(u.dir, Math.atan2(cy - u.y, cx - u.x), .2); if (u.an !== 'act' || u.at > 1.15) { u.an = 'act'; u.at = 0; if (this.human(u.team)) this.ev.push({ to: u.team, k: 'chop', x: u.x, y: u.y, t: r }) }
    const T = this.s.teams[u.team], mill = r === 'food' && this.s.blds.some(q => q.t === 'windmill' && q.team === u.team && q.p >= 1 && !q.ruin && Math.hypot(q.x - u.x, q.y - u.y) < 22) ? 1.3 : 1
    const rate = (r === 'food' ? (n?.k === 'beast' ? .95 : .72) * mill * (1 + .2 * this.tech(u.team, 'agronomy')) : r === 'wood' ? .85 : b ? .9 : .5) * this.mul(u.team, 'g_' + r) * (r !== 'food' && this.has('works', u.team) ? 1.15 : 1) * DT, src = mine ?? (b ? undefined : n); u.car ??= { r, n: 0 }; const q = src ? Math.min(rate, src.amt) : rate; u.car.n += q; if (src) { src.amt -= q; if (src.amt <= .01) this.spent(src) }
    if (b?.node) { if (u.car.n >= 5) { { const n = u.car.n * this.gain(u.team); T.res[r] += n; T.gathered += n } u.car = null; if (u.q.length) this.next(u) } } else if (u.car && u.car.n >= 10) { u.car.n = Math.round(u.car.n); u.ph = 'back'; u.path = null; u.rp = 0; u.an = 'idle' }
  }
  /** Mines and quarries: walk to the portal, disappear into the dark, dig, come back out loaded and tip the load on the stockpile. */
  private shaft(u: Unit, b: Building, mine: Node, r: Res) {
    const cave = b.t !== 'quarry', lane = ((u.id % 5) - 2) * (cave ? .22 : 1.25), S: Record<string, [number, number]> = { front: [b.x + lane, b.y - b.d / 2 - .8], face: [b.x + lane, b.y + (cave ? .5 : -.8)], pile: cave ? [b.x + 3.2 + lane * .5, b.y - 3.6] : [b.x + 2.6 + lane * .3, b.y - 3.6] }
    const to = (p: [number, number], k = 1) => { const dx = p[0] - u.x, dy = p[1] - u.y, d = Math.hypot(dx, dy), v = UNITS[u.t].speed * k * DT; u.dir = turn(u.dir, Math.atan2(dy, dx), .3); if (d <= v) { [u.x, u.y] = p; return true } u.x += dx / d * v; u.y += dy / d * v; u.an = 'walk'; return false }
    if (u.ph === 'go' || u.ph === 'back') { if (Math.hypot(u.x - S.front[0], u.y - S.front[1]) < 2.2) u.ph = u.car && u.car.n >= 10 ? 'out' : 'in'; else { this.route(u, pt(...S.front), .7); if (this.walk(u)) { if (rectDist(u.x, u.y, this.solid(b)) < 2.4) u.ph = 'in'; else { u.path = null; u.rp = 0 } } return } }
    if (u.ph === 'work') u.ph = 'in'
    if (u.ph === 'in') { if (to(S.face)) { u.ph = 'dig'; u.at = 0; u.an = 'act' } u.hid = cave && u.y > b.y - 1.1; return }
    if (u.ph === 'dig') {
      u.hid = cave; u.dir = turn(u.dir, Math.PI / 2, .2); if (u.an !== 'act' || u.at > 1.15) { u.an = 'act'; u.at = 0; if (this.human(u.team)) this.ev.push({ to: u.team, k: 'chop', x: u.x, y: u.y, t: r }) }
      u.car ??= { r, n: 0 }; const q = Math.min(1.5 * this.mul(u.team, 'g_' + r) * (this.has('works', u.team) ? 1.15 : 1) * (r !== 'stone' && this.has('smelter', u.team) ? 1.25 : 1) * DT, mine.amt); u.car.n += q; mine.amt -= q; if (mine.amt <= .01) this.spent(mine)
      if (u.car.n >= 10 || !this.nodeId.has(mine.id)) { u.car.n = Math.round(u.car.n); u.ph = 'out' } return
    }
    if (to(S.pile, .85)) { const T = this.s.teams[u.team]; if (u.car) { { const n = u.car.n * this.gain(u.team); T.res[u.car.r] += n; T.gathered += n } u.car = null } u.ph = 'in'; if (u.q.length) { this.next(u); return } } u.hid = cave && u.y > b.y - 1.1
  }
  /** Step off a building's footprint before taking an ordinary order. */
  private free(u: Unit) { u.hid = undefined; if (u.ph === 'in' || u.ph === 'dig' || u.ph === 'out') { [u.x, u.y] = this.grid.near(u.x, u.y, u.team); u.ph = 'go'; u.path = null; u.rp = 0 } }
  private spent(n: Node) { const S = this.s; S.nodes.splice(S.nodes.indexOf(n), 1); this.nodeId.delete(n.id); if (n.k !== 'beast') this.ev.push({ k: n.k === 'tree' ? 'timber' : 'msg', x: n.x, y: n.y, s: `${n.k[0].toUpperCase() + n.k.slice(1)} deposit exhausted` }) }
  private construct(u: Unit, o: Order) {
    if (this.uid.has(o.id!)) return this.mend(u, this.uid.get(o.id!)!)
    const b = this.bid.get(o.id!); if (!b || b.ruin || b.team !== u.team || b.p >= 1 && b.hp >= b.max - .5) { this.afterBuild(u, b); return }
    const R = this.solid(b); if (rectDist(u.x, u.y, R) > 1.6) { this.route(u, R, 1.2); if (this.walk(u) && rectDist(u.x, u.y, R) > 1.8) { u.path = null; u.rp = .5; if (++u.wt > 5) this.next(u) } return }
u.ph = 'work'; b.wk++; this.bustle(u, b, R)
  }
  /** Villagers patch up engines, ships (from the shore) and flying machines (from the ground below), paying a little wood as they go. */
  mendable(id: number, team = 0) { const t = this.uid.get(id); return !!t && t.team === team && !!UNITS[t.t].engine && t.hp > 0 && t.hp < t.max - 1 }
  private mend(u: Unit, t: Unit) {
    if (!this.mendable(t.id, u.team)) { this.afterBuild(u, undefined); return }
    const d = UNITS[t.t], reach = d.r + (d.naval ? 7 : 1.6), D = Math.hypot(u.x - t.x, u.y - t.y)
    if (D > reach) { this.route(u, pt(t.x, t.y), reach * .8); if (this.walk(u) && D > reach + .4) { u.path = null; u.rp = .5; if (++u.wt > 5) this.next(u) } return }
    u.ph = 'work'; u.path = null; u.dir = turn(u.dir, Math.atan2(t.y - u.y, t.x - u.x), .2); if (u.an !== 'act' || u.at > 1.1) { u.an = 'act'; u.at = 0; this.ev.push({ k: 'hammer', x: u.x + Math.cos(u.dir) * .8, y: u.y + Math.sin(u.dir) * .8, t: 'wood', team: u.team }) }
    const k = DT / Math.max(18, d.time), cost = Object.values(d.cost).reduce((a, c) => a + c, 0) * k * .35, R = this.s.teams[u.team].res; if (R.wood >= cost) { R.wood -= cost; t.hp = Math.min(t.max, t.hp + t.max * k) }
  }
  /** Builders hammer for a while, walk round the site, and every other trip carry timber or stone over from the stacks. Work counts throughout, so this is only for show. */
  private bustle(u: Unit, b: Building, R: Rect) {
    const x0 = R.x0 - .9, y0 = R.y0 - .9, w = R.x1 - R.x0 + 1.8, h = R.y1 - R.y0 + 1.8, L = 2 * (w + h), at = (t: number): [number, number] => { t = ((t % L) + L) % L; return t < w ? [x0 + t, y0] : t < w + h ? [x0 + w, y0 + t - w] : t < 2 * w + h ? [x0 + w - (t - w - h), y0 + h] : [x0, y0 + h - (t - 2 * w - h)] }
    if (!u.job2) { let best = 0, bd = 1e9; for (let t = 0; t < L; t += .5) { const [x, y] = at(t), d = Math.hypot(x - u.x, y - u.y); if (d < bd) { bd = d; best = t } } u.job2 = { t: best, to: best, left: 2 + this.rnd() * 3, trip: u.id % 2 } }
    const J = u.job2, gap = ((J.to - J.t + L * 1.5) % L) - L / 2
    if (Math.abs(gap) > .1) { const st = Math.sign(gap) * Math.min(Math.abs(gap), this.speed(u) * .8 * DT); J.t += st; const [x, y] = at(J.t); u.dir = turn(u.dir, Math.atan2(y - u.y, x - u.x), .35); if (this.grid.openAt(x, y, u.team)) { u.x = x; u.y = y } else J.to = J.t; if (u.an !== 'walk') { u.an = 'walk'; u.at = 0 } return }
    J.left -= DT; u.dir = turn(u.dir, Math.atan2(b.y - u.y, b.x - u.x), .2)
    if (J.left <= 0) { J.trip++; const line = BUILDS[b.t].line, stack = w * .8, c = BUILDS[b.t].cost; if (J.next) { u.haul = J.next; J.next = undefined; J.to = J.t + L * (.3 + this.rnd() * .4); J.left = .3 } else if (line) { J.to = J.t + (this.rnd() - .5) * w; J.left = 2 + this.rnd() * 2 } else if (u.haul) { u.haul = undefined; J.left = 2.5 + this.rnd() * 3 } else if (J.trip % 2) { J.to = stack; J.left = .7; J.next = c.stone && (!c.wood || this.rnd() < .5) ? 'stone' : 'wood' } else { J.to = this.rnd() * L; J.left = 2.5 + this.rnd() * 3 } return }
    if (J.next) { u.an = 'idle'; return }
    if (!u.haul && (u.an !== 'act' || u.at > 1.1)) { u.an = 'act'; u.at = 0; this.ev.push({ k: 'hammer', x: u.x + Math.cos(u.dir) * .8, y: u.y + Math.sin(u.dir) * .8, t: b.p < .3 || BUILDS[b.t].cost.stone ? 'stone' : 'wood', team: u.team }) }
  }
  private afterBuild(u: Unit, b?: Building) {
    const job = u.job; if (u.q.length) return this.next(u)
    if (b && !b.ruin && b.p >= 1 && b.team === u.team && (b.t === 'farm' && (this.workers.get(b.id) ?? 0) < 5 || b.node)) { u.job = undefined; u.o = { k: 'gather', id: b.id }; this.reset(u); return }
    if (b?.t === 'lumber' && !job) { const n = this.nearestNode(u.x, u.y, 'tree', 30, u.team); if (n) { u.o = { k: 'gather', id: n.id }; this.reset(u); return } }
    let site: Building | null = null, bd = 26; for (const q of this.s.blds) if (q.team === u.team && q.p < 1 && !q.ruin) { const d = Math.hypot(q.x - u.x, q.y - u.y); if (d < bd) { bd = d; site = q } } if (site) { u.o = { k: 'build', id: site.id }; this.reset(u); u.job = job } else this.next(u)
  }
  private has(t: string, team: number) { return this.s.blds.some(q => q.t === t && q.team === team && q.p >= 1 && !q.ruin) }
  private finish(b: Building) { this.stamp(b, true); if (b.t === 'guildhall' && !this.human(b.team)) { const T = this.s.teams[b.team], c = Object.keys(CARDS).filter(k => !T.cards.includes(k) && !CARDS[k].now && !CARDS[k].cost); if (c.length) { T.cards.push(c[Math.floor(this.rnd() * c.length)]); this.remod(b.team) } } if (b.t === 'guildhall' && this.human(b.team) && !this.s.council) this.draw(b.team); if (b.t !== 'tunnelexit' && (!b.team || !BUILDS[b.t].tunnel)) this.ev.push({ k: 'built', x: b.x, y: b.y, t: b.t, team: b.team }) }

  // ------------------------------------------------------------ buildings
  private bld(b: Building) {
    const S = this.s, d = BUILDS[b.t], T = S.teams[b.team]; if (b.t === 'fort') this.empty(b); if (b.ruin) { if (b.t !== 'fort' && S.time - b.ruin > 60) { this.bid.delete(b.id); S.blds.splice(S.blds.indexOf(b), 1) } return }
    const fast = this.god(b.team, 'fast') ? 60 : 1; if (fast > 1 && b.p < 1 && b.t !== 'tunnelexit') b.wk ||= 1
    if (b.wk) { const k = b.wk ** .7 * DT / d.time * fast; if (b.p < 1) { const q = k * this.mul(b.team, 'build') * (1 + .2 * this.tech(b.team, 'parts')) * (b.team === 1 ? .9 : 1); b.p += q; b.hp = Math.min(b.max, b.hp + q * b.max * .92); if (b.p >= 1) { b.p = 1; this.finish(b) } } else { const cost = Object.values(d.cost).reduce((a, c) => a + c, 0) * k * .35; if (T.res.wood >= cost) { T.res.wood -= cost; b.hp = Math.min(b.max, b.hp + b.max * k * .8) } } b.wk = 0 }
      if (b.p < 1) { if (b.t === 'tunnelexit') { const a = this.bid.get(b.link ?? 0); if (!a || a.ruin) { this.removeB(b); return } b.wk = 0; b.p += DT / (6 + Math.hypot(a.x - b.x, a.y - b.y) / 3.2); b.hp = Math.min(b.max, b.max * (.1 + b.p * .9)); if (S.tick % 14 === 0 && (!b.team || b.found)) this.ev.push({ k: 'dig', x: b.x + (this.rnd() - .5) * 3, y: b.y + (this.rnd() - .5) * 3, team: b.team }); if (b.p >= 1) { b.p = 1; this.finish(b); this.ev.push({ k: 'msg', s: 'Tunnel completed', team: b.team }) } } return }
    if (b.t === 'spikes' && S.tick % 10 === 0) this.around(b.x, b.y, 2.6, u => { if (u.team !== b.team && this.onSpikes(b, u)) { u.slow = 1; this.hurt(u, UNITS[u.t].mounted ? 16 : 5, 0, 'melee', b.team); this.hurtB(b, 3, 1 - b.team) } })
    if (b.t === 'tc') T.res.gold += TAX.hall * T.tier * this.gain(b.team) / 2.5 * DT; else if (b.t === 'house' || b.t === 'residence') T.res.gold += TAX.house * this.gain(b.team) / 2.5 * DT
    if (b.t === 'tc' && this.tech(b.team, 'banking')) T.res.gold += .9 * DT * this.tech(b.team, 'banking'); if (b.t === 'orchard') T.res.food += .55 * this.gain(b.team) * DT * this.mul(b.team, 'g_food'); if (b.t === 'dock') T.res.food += .7 * this.gain(b.team) * DT * this.mul(b.team, 'g_food')
    if (b.t === 'market') T.res.gold += (this.court(b.team) ? COURT.trickle : .45) * this.gain(b.team) * DT * this.mul(b.team, 'g_gold')
    if (b.t === 'cathedral' && S.tick % 40 === 0) for (const u of S.units) if (u.team === b.team && !UNITS[u.t].engine && u.hp < u.max) u.hp = Math.min(u.max, u.hp + 2 * this.mul(b.team, 'heal'))
    if (b.t === 'hospital' && S.tick % 20 === 0) this.around(b.x, b.y, 20, u => { if (u.team === b.team && !UNITS[u.t].engine) u.hp = Math.min(u.max, u.hp + 3 * this.mul(b.team, 'heal') * (1 + .4 * this.tech(b.team, 'surgery'))) })
    if (d.dmg) { const run = this.juice(b); b.cd -= DT * run; if (b.cd <= 0 && run) { let best: Unit | null = null, bs = 1e9; const R = this.range(b.t, b.team) + (b.t === 'tc' ? 3 : 0); this.around(b.x, b.y, R, (u, q) => { if (u.team === b.team || u.mask) return; const v = q / (d.vs?.[UNITS[u.t].cls] ?? 1); if (v < bs) { bs = v; best = u } }); if (best) { const t = best as Unit, n = b.t === 'tc' ? Math.min(4, b.tier!) : 1; for (let i = 0; i < n; i++) this.fire(b.x, b.y, b.t === 'tc' ? 6 : 7, t.x, t.y, d.proj!, d.dmg * (1 + .15 * this.tech(b.team, 'fletching')) * (1 + this.add(b.team, 'fire')), b.team, t.id, 0, (d.splash ?? 0) * this.mul(b.team, 'splash'), d.vs, i * .1); b.cd = d.rate! / this.mul(b.team, 'rate_tower') / (d.hold ? 1 + .12 * Math.min(10, this.load(b.id)) : 1) } else b.cd = .25 } }
    if (GROWS[b.t] && S.setup.mode !== 'Story') this.grow(b, fast)
    const it = b.q[0]; if (!it) return
    const run = this.juice(b)
    if (it.k === 'unit') { const u = UNITS[it.t]; if (it.p === 0 && this.pop(b.team) + this.coming(b.team) + u.pop > this.popCap(b.team) - (!this.human(b.team) && !u.naval && !['worker', 'support', 'transport'].includes(u.cls) && this.popCap(b.team) > 60 && (this.has('dock', b.team) || this.has('hospital', b.team)) ? 10 : 0)) { if (S.tick % 200 === 0 && this.human(b.team)) this.ev.push({ to: b.team, k: 'msg', s: this.popCap(b.team) >= this.most(b.team) ? `Your kingdom is full: ${this.most(b.team)} people` : 'Not enough houses' }); return } it.p += fast * run * DT / u.time * this.mul(b.team, 'train') * (1 + .2 * this.tech(b.team, 'logistics')) * (this.has('quarters', b.team) ? 1.1 : 1) * (u.engine ? 1 + .2 * this.tech(b.team, 'parts') : 1); if (it.p >= 1) { b.q.shift(); this.spawn(b, it.t); const own = partsOf(it.t); if (own && S.trek) { S.trek.built = (S.trek.built ?? 0) + 1; this.ev.push({ k: 'own', s: SECRET[own.join('.')] ? `A secret machine: ${UNITS[it.t].name}!` : `${UNITS[it.t].name} is ready` }) } if (it.loop && this.can(b.team, u.cost)) { this.pay(b.team, u.cost); b.q.push({ ...it, p: 0 }) } } }
    else if (it.k === 'tech') { it.p += fast * run * DT / TECHS[it.t].time; if (it.p >= 1) { b.q.shift(); T.tech[it.t] = (T.tech[it.t] ?? 0) + 1; this.remod(b.team); if (this.human(b.team)) this.ev.push({ to: b.team, k: 'msg', s: `${TECHS[it.t].name} ${['I', 'II', 'III'][T.tech[it.t] - 1]} researched` }) } }
    else { it.p += fast * DT / TIER_TIME[T.tier]; if (it.p >= 1) { b.q.shift(); this.levelUp(b) } }
  }
  /** What keeps a home from sending out the next person, or nothing. */
  growth(b: Building): '' | 'full' | 'enough' {
    const T = this.s.teams[b.team], men = b.t === 'quarters', room = this.popCap(b.team) - this.pop(b.team) - this.coming(b.team); if (room < (men ? this.human(b.team) ? 4 : 14 : 1)) return 'full'
    if (men) return ''; let n = 0; for (const u of this.s.units) if (u.team === b.team && u.t === 'villager') n++; return n >= folk(T.tier) ? 'enough' : ''
  }
  /** Homes send out people by themselves, for free. */
  private grow(b: Building, fast: number) {
    const S = this.s, T = S.teams[b.team], last = GROWS[b.t]; b.born ??= 0; if (b.born < last) { b.born += DT * fast; return } if (S.tick % 20 !== b.id % 20 || this.growth(b)) return; b.born = 0
    if (b.t === 'quarters') { this.spawn(b, T.tier >= 4 ? 'swordsman' : 'spearman'); return }
    this.spawn(b, 'villager'); const u = S.units[S.units.length - 1]; if (b.rid || b.rx !== undefined || !this.human(b.team)) return
    // nobody told him where to go, so he does what the town is shortest of
    const jobs: [number, number][] = [], res = T.res, farm = S.blds.find(q => q.t === 'farm' && q.team === b.team && q.p >= 1 && !q.ruin && (this.workers.get(q.id) ?? 0) < 5), tree = this.nearestNode(b.x, b.y, 'tree', 70, b.team)
    if (farm) jobs.push([res.food, farm.id]); if (tree) jobs.push([res.wood, tree.id]); for (const [t, r] of [['goldmine', 'gold'], ['ironmine', 'iron'], ['quarry', 'stone']] as [string, Res][]) { const m = S.blds.find(q => q.t === t && q.team === b.team && q.p >= 1 && !q.ruin && (this.workers.get(q.id) ?? 0) < 3); if (m) jobs.push([res[r] * 1.6 + 150, m.id]) }
    jobs.sort((x, y) => x[0] - y[0]); if (jobs[0]) { this.give(u, { k: 'gather', id: jobs[0][1] }); this.workers.set(jobs[0][1], (this.workers.get(jobs[0][1]) ?? 0) + 1) }
  }
  private levelUp(b: Building) { const T = this.s.teams[b.team]; { { T.tier++; this.stamp(b, false); b.tier = T.tier; [b.w, b.d] = TC_SIZE[T.tier - 1]; const m = this.bMax('tc', b.team, T.tier); b.hp += m - b.max; b.max = m; this.stamp(b, true); this.evict(b); this.fell(b); this.ev.push({ k: 'tier', x: b.x, y: b.y, team: b.team, n: T.tier }) } }
  }
  /** Admin orders, typed or clicked: "gold 5000", "all 1000", "set wood 300", "level 5", "spawn knight 10", "heal", "clear", or a switch by name. Returns what happened, or '' if it made no sense. */
  admin(line: string): string {
    const w = line.trim().toLowerCase().split(/\s+/), T = this.s.teams[0], num = (s?: string) => { const m = /^(-?[\d,.]+)([km]?)$/.exec(s ?? ''); return m ? +m[1].replace(/,/g, '') * (m[2] === 'k' ? 1e3 : m[2] === 'm' ? 1e6 : 1) : NaN }, top = 1e9, name = (r: string) => r[0].toUpperCase() + r.slice(1); const set = w[0] === 'set' && !!w.shift(); T.god ??= {}
    const key = w[0] === 'money' && w[1] ? 'gold' : w[0], n = num(w[1])
    if (key === 'all' || (RES as string[]).includes(key)) { if (!Number.isFinite(n)) return ''; for (const r of key === 'all' ? RES : [key as Res]) T.res[r] = Math.max(0, Math.min(top, set ? n : T.res[r] + n)); return `${key === 'all' ? 'Every resource' : name(key)} ${set ? 'set to' : n < 0 ? 'lowered by' : 'raised by'} ${Math.abs(n).toLocaleString('en')}` }
    if (key === 'purse') { if (!Number.isFinite(n)) return ''; T.purse = Math.max(0, Math.min(top, set ? n : (T.purse ?? 0) + n)); return 'Royal purse changed' }
    const S: Record<string, [keyof NonNullable<Team['god']>, string]> = { money: ['money', 'Endless money'], fast: ['fast', 'Instant building and training'], people: ['people', 'No population limit'], safe: ['safe', 'Nothing can hurt you'], map: ['map', 'Whole map in view'] }
    if (S[key]) { const [k, label] = S[key]; T.god[k] = !T.god[k]; return `${label}: ${T.god[k] ? 'on' : 'off'}` }
    if (key === 'level') { const b = this.tc(0), to = Math.min(5, Number.isFinite(n) ? n : T.tier + 1); if (!b || b.p < 1) return 'You need a finished town hall'; if (to <= T.tier) return `Already at level ${T.tier}`; b.q = b.q.filter(i => i.k !== 'tier'); while (T.tier < to) this.levelUp(b); return `Kingdom level ${T.tier}` }
    if (key === 'heal') { for (const u of this.s.units) if (!u.team) u.hp = u.max; for (const b of this.s.blds) if (!b.team && b.p >= 1 && !b.ruin) b.hp = b.max; return 'Everyone healed, everything repaired' }
    if (key === 'clear') { let c = 0; for (const u of [...this.s.units]) if (u.team === 1 && u.t !== 'king') { this.kill(u); c++ } return `${c} enemies removed` }
    if (key === 'spawn') { const t = Object.keys(UNITS).find(k => k === w[1] || UNITS[k].name.toLowerCase().replace(/ /g, '') === w[1]), b = this.tc(0) ?? this.king(0); if (!t || !b || UNITS[t].boss || t === 'king') return ''; const h = UNITS[t].naval ? this.s.blds.find(q => q.t === 'dock' && !q.team && q.p >= 1 && !q.ruin) : undefined; if (UNITS[t].naval && !h) return 'Build a harbour first'; const c = Math.max(1, Math.min(50, Math.round(num(w[2]) || 1))), [ox, oy] = h ? this.offing(h) : [b.x, b.y - 13]; for (let i = 0; i < c; i++) this.addUnit(t, 0, ...this.berth(t, ox, oy, 0)); return `${c} × ${UNITS[t].name}` }
    return ''
  }
  private spawn(b: Building, t: string) {
    const lay = layer(t), dx = b.x + (this.rnd() - .5) * Math.min(3, b.w * .4), dy = b.y - b.d / 2 - 1.2; let x = dx, y = dy
    if (lay) { const busy = (px: number, py: number) => this.s.units.some(u => !u.in && layer(u.t) === lay && Math.hypot(u.x - px, u.y - py) < room(t) + room(u.t)); for (let i = 0; i < 40; i++) { const r = lay === 2 ? i * .9 : i * 1.1, a = i * 2.4; let px = b.x + Math.cos(a) * r, py = b.y + Math.sin(a) * r; if (lay === 1) [px, py] = this.sea.near(px, py, b.team, 60); if (!busy(px, py)) { x = px; y = py; break } } }
    const u = this.addUnit(t, b.team, x, y); if (this.human(b.team)) this.ev.push({ to: b.team, k: 'ready', x: u.x, y: u.y, t })
    if (b.rid && t === 'villager') { const q = this.nodeId.get(b.rid) ?? this.bid.get(b.rid); if (q) { this.give(u, { k: 'gather', id: b.rid }); return } }
    const rest = b.rx === undefined; let tx = b.rx ?? b.x, ty = b.ry ?? b.y - b.d / 2 - (lay === 2 ? 8 : 5); if (rest && lay === 1) [tx, ty] = this.offing(b)
    const [px, py] = this.berth(t, tx, ty, b.team, [], [u.id]); this.give(u, { k: t === 'villager' || lay || rest ? 'move' : 'amove', x: px, y: py })
  }
  /** How much water a ship can reach from this harbour. Fords cut some rivers into ponds, where a fleet would only block itself. */
  private reaches(b: Building) {
    const [ox, oy] = this.offing(b), W = Math.ceil(HALF), seen = new Uint8Array((W + 1) * (W + 1)), q: number[] = [], add = (i: number, j: number) => { if (i < 0 || j < 0 || i > W || j > W || seen[j * (W + 1) + i]) return; seen[j * (W + 1) + i] = 1; if (this.sea.openAt(i * 2 - HALF, j * 2 - HALF, b.team)) q.push(i, j) }
    const a = Math.round((ox + HALF) / 2), c = Math.round((oy + HALF) / 2); for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) add(a + i, c + j); let n = 0; while (q.length && n < 5000) { const j = q.pop()!, i = q.pop()!; n++; add(i + 1, j); add(i - 1, j); add(i, j + 1); add(i, j - 1) } return n * 4
  }
  /** Open water a little way out from a harbour, where new ships wait. */
  private offing(b: Building): [number, number] { let best: [number, number] = this.sea.near(b.x, b.y, b.team, 60), bs = -1; for (let i = 0; i < 16; i++) { const a = i / 16 * Math.PI * 2, c = Math.cos(a), s = Math.sin(a); let n = 0; for (let r = 4; r <= 30; r += 2) if (this.sea.openAt(b.x + c * r, b.y + s * r, b.team)) n++; if (n > bs) { bs = n; best = this.sea.near(b.x + c * 15, b.y + s * 15, b.team, 60) } } return best }

  // ------------------------------------------------------------ fog of war
  /** The sky changes for both sides in the same moment. */
  private weather(tell = false) { const q = skyAt(this.s.setup.seed, this.s.time), was = this.air; this.air = SKY[q.k]; if (tell && was !== this.air) this.ev.push({ k: 'msg', s: q.k === 'clear' ? 'The sky is clear again' : this.air.text }) }
  fog() { this.look(0); if (this.s.setup.mode !== 'Survival' || this.s.units.some(u => u.team === 1)) this.look(1); this.search(); this.fogV++ }
  private look(team: number) { const V = team ? this.vis1 : this.vis, K = team ? this.seen1 : this.seen; V.fill(0); if (!team && this.god(0, 'map')) { V.fill(1); K.fill(1) } const eye = (x: number, y: number, r: number) => { const cx = (x + HALF) / 2, cy = (y + HALF) / 2, q = r / 2; for (let j = Math.max(0, Math.ceil(cy - q)); j <= Math.min(FOG - 1, cy + q); j++) { const w = Math.sqrt(q * q - (j - cy) ** 2); for (let i = Math.max(0, Math.ceil(cx - w)); i <= Math.min(FOG - 1, cx + w); i++) { V[j * FOG + i] = 1; K[j * FOG + i] = 1 } } }; if ((this.s.teams[team].plans ?? 0) > this.s.time) for (const b of this.s.blds) if (b.team !== team && !b.ruin) eye(b.x, b.y, 13)
    for (const u of this.s.units) if (u.team === team && !(u.in && u.tun !== undefined)) eye(u.x, u.y, UNITS[u.t].sight * (this.inWoods(u.x, u.y) ? .62 : .85) * this.air.sight); for (const b of this.s.blds) if (b.team === team && !b.ruin) eye(b.x, b.y, b.p < 1 ? 8 : (BUILDS[b.t].sight ?? 16) * this.air.sight); const g = this.gliderAt(team); if (g) eye(g.x, g.y, 26) }

  // ------------------------------------------------------------ Survival
  gates(): [number, number][] {
    if (this.doors) return this.doors; const [hu, hv] = this.map.bases[0], W = this.map.w / 2 - 16, D = this.map.d / 2 - 16, out: [number, number][] = [this.map.bases[1]], [hx, hy] = uvToXY(hu, hv)
    for (const q of [[W, -D], [-W, D], [0, D], [W * .5, D], [-W, D * .5], [W, 0], [0, -D]] as [number, number][]) { if (out.length > 2) break; const [x, y] = uvToXY(...q), far = Math.hypot(q[0] - hu, q[1] - hv) > 80 && out.every(o => Math.hypot(o[0] - q[0], o[1] - q[1]) > 60); if (!far || !this.grid.openAt(x, y, 1)) continue; const p = this.grid.find(x, y, pt(hx, hy), 14, 1, false, 250000); if (p && p.length && Math.hypot(p[p.length - 2] - hx, p[p.length - 1] - hy) < 18) out.push(q) }
    while (out.length < 3) out.push(out[0]); return this.doors = out.map(q => uvToXY(...q))
  }
  private doors?: [number, number][]
  /** Hides eight things on the map, in pairs that lie equally far from both towns: supplies, lost soldiers and healing wells. */
  private hide() {
    const [A, B] = this.map.bases, free = (x: number, y: number) => { for (let i = -3; i <= 3; i++) for (let j = -3; j <= 3; j++) if (!this.grid.openAt(x + i, y + j, 0)) return false; return this.s.nodes.every(n => n.k === 'beast' || Math.hypot(n.x - x, n.y - y) > (n.k === 'tree' ? 3.5 : n.k === 'find' ? 34 : 13)) }, h = this.king(0)!, reach = (x: number, y: number) => { const p = this.grid.find(h.x, h.y, pt(x, y), 2, 0, false, 250000); return !!p && p.length > 1 && Math.hypot(p[p.length - 2] - x, p[p.length - 1] - y) < 5 }
    for (const v of ['crate', 'tent', 'crate', 'well']) for (let n = 0; n < 250; n++) { const t = this.rnd() * 6.283, r = 55 + this.rnd() * 95, u = A[0] + Math.cos(t) * r, w = A[1] + Math.sin(t) * r, a = uvToXY(u, w), b = uvToXY(B[0] - Math.cos(t) * r, B[1] - Math.sin(t) * r); const lim = (q: number[]) => Math.abs(q[0]) < HALF - 8 && Math.abs(q[1]) < HALF - 8; if (!lim(a) || !lim(b) || Math.hypot(u - B[0], w - B[1]) < r || Math.hypot(a[0] - b[0], a[1] - b[1]) < 34 || !free(a[0], a[1]) || !free(b[0], b[1]) || !reach(a[0], a[1]) || !reach(b[0], b[1])) continue; for (const q of [a, b]) this.addNode('find', v, Math.round(q[0]), Math.round(q[1]), 1); break }
  }
  /** Two pairs of old fortresses, each pair equally far from both towns, with loot lying beside every one. */
  private forts() {
    const [A, B] = this.map.bases, h = this.king(0)!, dry = (x: number, y: number) => { for (let i = -11; i <= 11; i += 2) for (let j = -13; j <= 11; j += 2) if (!this.grid.openAt(x + i, y + j, 0) && !this.s.nodes.some(n => n.k === 'tree' && Math.hypot(n.x - x - i, n.y - y - j) < 2.6)) return false; return this.s.nodes.every(n => n.k === 'beast' || n.k === 'tree' || Math.hypot(n.x - x, n.y - y) > 24) && this.s.blds.every(b => Math.hypot(b.x - x, b.y - y) > (b.t === 'fort' ? 60 : 34)) }
    const reach = (x: number, y: number) => { const p = this.grid.find(h.x, h.y, pt(x, y), 2, 0, false, 250000); return !!p && p.length > 1 && Math.hypot(p[p.length - 2] - x, p[p.length - 1] - y) < 12 }
    for (const far of [62, 100]) for (let n = 0; n < 500; n++) { const t = this.rnd() * 6.283, r = far + this.rnd() * 34, u = A[0] + Math.cos(t) * r, w = A[1] + Math.sin(t) * r, a = uvToXY(u, w), b = uvToXY(B[0] - Math.cos(t) * r, B[1] - Math.sin(t) * r), lim = (q: number[]) => Math.abs(q[0]) < HALF - 18 && Math.abs(q[1]) < HALF - 18; if (!lim(a) || !lim(b) || Math.hypot(u - B[0], w - B[1]) < r || Math.hypot(a[0] - b[0], a[1] - b[1]) < 60 || !dry(a[0], a[1]) || !dry(b[0], b[1]) || !reach(a[0], a[1]) || !reach(b[0], b[1])) continue
      for (const q of [a, b]) { const x = Math.round(q[0]), y = Math.round(q[1]); for (const o of this.s.nodes.filter(o => o.k === 'tree' && o.x > x - 13 && o.x < x + 16 && o.y > y - 19 && o.y < y + 11)) this.spent(o); const f = this.addBuilding('fort', x, y, 0, 0, 1); f.ruin = .1; this.addNode('find', 'lootcart', x - 6, y - 11, 1); this.addNode('find', 'caravan', x + 5, y - 11, 1); this.addNode('find', 'chest', x + 10, y - 2, 1) } break }
  }
  /** Somebody stepped into an empty fortress: it is theirs. */
  private occupy(b: Building, team: number) { b.team = team; b.ruin = undefined; b.hp = b.max; this.ev.push(team ? { k: 'rumour', x: b.x, y: b.y, s: 'The enemy holds an old fortress' } : { k: 'msg', s: 'The fortress is yours while your people are inside', team: 0 }) }
  /** How whole a building is, 0 to 1. For an old fortress: how well the people inside are. */
  health(b: Building) { if (b.t !== 'fort') return b.hp / b.max; const l = this.aboard(b.id); return l.length ? l.reduce((a, u) => a + u.hp / u.max, 0) / l.length : 0 }
  /** A fortress without people belongs to nobody. */
  private empty(b: Building) { if (b.ruin || this.aboard(b.id).some(u => u.hp > 0)) return; b.ruin = this.s.time || .1; for (const u of this.s.units) if (u.tg === b.id) { u.tg = 0; u.path = null; u.rp = 0 } if (this.aware(b, 0)) this.news({ k: 'rumour', x: b.x, y: b.y }, b.team, 'Your fortress stands empty. Anybody can take it', 'The enemy lost a fortress. It stands empty') }
  /** Twice a second: whoever walks up to a find gets it. A well stays and heals people of both sides. */
  private seek() {
    const S = this.s; for (const n of S.nodes.filter(q => q.k === 'find')) { if (n.v === 'well') { this.around(n.x, n.y, 8, u => { if (!UNITS[u.t].engine && !UNITS[u.t].fly && u.hp < u.max) u.hp = Math.min(u.max, u.hp + 3) }); continue }
      let by: Unit | undefined; this.around(n.x, n.y, 3, u => { if (!UNITS[u.t].fly && !UNITS[u.t].naval && u.bound === undefined) by ??= u }); if (!by) continue; const t = by.team, T = S.teams[t]; S.nodes.splice(S.nodes.indexOf(n), 1); this.nodeId.delete(n.id)
      if (n.v === 'tent') { for (let i = 0; i < 3; i++) this.addUnit(i ? 'swordsman' : 'archer', t, n.x + i - 1, n.y - 1); if (!t) this.ev.push({ k: 'msg', s: 'Three lost soldiers join you' }) }
      else if (LOOT[n.v]) { for (const [r, c] of Object.entries(LOOT[n.v]) as [Res, number][]) { T.res[r] += c; if (!t) this.ev.push({ k: 'earn', x: n.x, y: n.y, t: r, n: c }) } if (!t) this.ev.push({ k: 'msg', s: 'Loot: ' + Object.entries(LOOT[n.v]).map(([r, c]) => `${c} ${r}`).join(' and ') }) }
      else { const l = [...RES].filter(r => r !== 'food').sort((a, b) => T.res[a] - T.res[b])[0]; T.res[l] += 200; if (!t) this.ev.push({ k: 'msg', s: `Lost supplies found: 200 ${l}` }, { k: 'earn', x: n.x, y: n.y, t: l, n: 200 }) } }
  }
  /** The side that holds the castle in a Castle Siege. */
  holder() { return this.s.setup.siege === 'Defend' ? 0 : 1 }
  /** Seconds left before the castle is relieved and the siege has failed. */
  relief() { return ((this.s.setup.prep ?? 0) + SIEGE) * 60 - this.s.time }
  /** Castle Siege: a walled town that already stands on one side, an army with siege engines on the other. */
  private castle() {
    const S = this.s, D = this.holder(), A = 1 - D, t = this.tc(D)!, foe = this.tc(A)!, dark = this.seen; this.seen = new Uint8Array(dark.length).fill(1); for (const team of [0, 1]) while (S.teams[team].tier < 3) this.levelUp(this.tc(team)!)
    const put = (k: string, x: number, y: number, rot = 0) => { const p = this.place(k, x, y, rot, D); if (!p.ok) return undefined; for (const id of p.swap) { const o = this.bid.get(id); if (o) this.removeB(o) } const b = this.addBuilding(k, p.x, p.y, p.rot ?? rot, D, 1); this.fell(b); return b }
    // a deposit where the wall will run moves inside it: the castle keeps its own gold and stone
    for (const n of S.nodes) { if (n.k === 'tree' || n.k === 'beast') continue; const r = Math.hypot(n.x - t.x, n.y - t.y); if (r < 22 || r > 47) continue; const a0 = Math.atan2(n.y - t.y, n.x - t.x); let to: [number, number] | undefined; for (let i = 0; i < 24 && !to; i++) for (const q of [21, 18, 24]) { const a = a0 + (i % 2 ? 1 : -1) * Math.ceil(i / 2) * .26, x = Math.round(t.x + Math.cos(a) * q), y = Math.round(t.y + Math.sin(a) * q); if (Math.hypot(x - t.rx!, y - t.ry!) > 9 && this.grid.openAt(x, y, 1) && S.nodes.every(o => o === n || o.k === 'tree' || o.k === 'beast' || Math.hypot(o.x - x, o.y - y) > 9)) { to = [x, y]; break } } if (to) [n.x, n.y] = to }
    // eight towers round the town, each as near the ring as the ground allows
    const face = Math.atan2(foe.y - t.y, foe.x - t.x), T: Building[] = []; for (let i = 0; i < 8; i++) { const a = face + (i + .5) * Math.PI / 4; for (const r of [35, 33, 37, 31, 39, 29, 41, 27, 25]) { let b: Building | undefined; for (const j of [0, .07, -.07, .14, -.14]) if (b = put('archertower', t.x + Math.cos(a + j) * r, t.y + Math.sin(a + j) * r)) break; if (b) { T.push(b); break } } }
    for (let i = 0; i < T.length; i++) { const a = T[i], b = T[(i + 1) % T.length]; for (const q of this.span('wall', { x: a.x, y: a.y, id: a.id }, { x: b.x, y: b.y, id: b.id }, D)) put('wall', q.x, q.y, q.rot) }
    // the great gate looks at the enemy, the postern away from him
    for (const g of [face, face + Math.PI]) { let best: Building | undefined, bd = 1e9; for (const b of S.blds) if (b.team === D && b.t === 'wall') { const q = Math.abs(turn(0, Math.atan2(b.y - t.y, b.x - t.x) - g, 1)); if (q < bd) { bd = q; best = b } } if (best) put('gate', best.x, best.y, best.rot) }
    const inside = (k: string) => { for (let r = 12; r < 27; r += 2) for (let i = 0; i < 16; i++) { const a = face + Math.PI + (i % 2 ? 1 : -1) * Math.ceil(i / 2) * .39, b = put(k, t.x + Math.cos(a) * r, t.y + Math.sin(a) * r); if (b) return b } return undefined }
    for (const k of ['barracks', 'range', 'house', 'house', 'farm']) inside(k)
    const hard = D ? { Beginner: .5, Easy: .75, Normal: 1, Hard: 1.25, Expert: 1.5 }[S.setup.difficulty] ?? 1 : 1 // the computer's garrison follows its level
    const men = (team: number, l: string[], x: number, y: number) => l.forEach((k, i) => this.addUnit(k, team, x + (i % 6 - 2.5) * 1.7, y + Math.floor(i / 6) * 1.7)), gx = t.x + Math.cos(face) * 18, gy = t.y + Math.sin(face) * 18
    men(D, [...Array(Math.round(10 * hard)).fill('archer'), ...Array(Math.round(8 * hard)).fill('spearman'), ...Array(Math.round(6 * hard)).fill('swordsman')], gx, gy); men(A, [...Array(14).fill('swordsman'), ...Array(8).fill('spearman'), ...Array(12).fill('archer'), 'ram', 'ram', 'ram', 'catapult', 'catapult', 'trebuchet', 'trebuchet'], foe.x, foe.y - 14); S.teams[A].res.iron += 300; S.teams[A].res.wood += 400
    this.seen = dark
  }
  /** Once a second: time is on the side of the castle, and a castle without its hall has fallen. */
  private siege() {
    const S = this.s; if (S.over) return; const D = this.holder(), t = this.tc(D), end = (win: boolean, why: string, how?: End_) => { S.over = { win, why, how }; this.ev.push({ k: 'over' }) }
    if (!t) end(D === 1, D ? 'The castle has fallen.' : 'Your castle has fallen.', D ? 'taken' : undefined); else if (this.relief() <= 0) end(D === 0, D ? 'Help reached the castle in time. The siege has failed.' : 'Help has come. The castle stands!', D ? undefined : 'taken')
  }
  /** Moves the deposits round both towns to new places, by the battle's own number. What one town gets at some distance, the other gets at the same distance on its own side, so both are served alike. */
  private scatter(): MapData['deposits'] {
    const D = this.map.deposits.map(q => [...q] as [string, number, number]), [A, B] = this.map.bases, s0 = this.s.rng, open = (u: number, v: number, self: number[]) => { for (let a = -5; a <= 5; a++) for (let b = -5; b <= 5; b++) { const [x, y] = uvToXY(u + a, v + b); if (!this.grid.openAt(x, y, 0)) return false } return D.every((q, i) => self.includes(i) || Math.hypot(q[1] - u, q[2] - v) > 17) }
    const near = (b: [number, number]) => D.map((q, i) => ({ i, k: q[0], r: Math.hypot(q[1] - b[0], q[2] - b[1]) })).filter(q => q.r < 75).sort((a, b) => a.r - b.r), a = near(A), b = near(B), got = new Set<number>()
    for (const p of a) { const m = b.find(q => q.k === p.k && !got.has(q.i) && Math.abs(q.r - p.r) < 14); if (!m) continue; got.add(m.i)
      for (let n = 0; n < 60; n++) { const t = this.rnd() * 6.283, r = Math.max(22, p.r * (.85 + this.rnd() * .35)), u = A[0] + Math.cos(t) * r, v = A[1] + Math.sin(t) * r; let done = false
        // the same place seen from the other town: turned half round, or mirrored either way
        for (const [f, g] of [[-1, -1], [-1, 1], [1, -1]]) { const x = B[0] + Math.cos(t) * r * f, y = B[1] + Math.sin(t) * r * g; if (Math.hypot(u - x, v - y) > 34 && open(u, v, [p.i, m.i]) && open(x, y, [p.i, m.i])) { D[p.i] = [p.k, u, v]; D[m.i] = [m.k, x, y]; done = true; break } } if (done) break } }
    this.s.rng = s0; return D
  }
  private planWave() {
    const S = this.s, w = S.wave, J = S.trek, style = J && STYLES[J.road.style], n = J ? force(J) : w.n + 1, D = this.level(); let pts = (22 + n * 15 + n * n * 1.35) * D.wave * (J ? J.road.hard * style!.strength : 1); const c: Record<string, number> = {}, mine: Record<string, number> = {}; for (const u of S.units) if (u.team === 0) mine[UNITS[u.t].cls] = (mine[UNITS[u.t].cls] ?? 0) + 1
    // the enemy answers what it has seen you field
    const all = Object.entries(mine).filter(([k]) => k !== 'worker' && k !== 'royal').reduce((a, [, v]) => a + v, 1), ran = (mine.ranged ?? 0) / all, cav = (mine.cavalry ?? 0) / all, walls = S.blds.filter(b => b.team === 0 && isWall(b.t)).length
    const pool: [string, number, number, number][] = [['militia', 7, 1, n < 6 ? 5 : 1], ['spearman', 10, 2, 2 + cav * 8], ['archer', 11, 2, 2.4], ['swordsman', 13, 3, 2.5 + ran * 3], ['lightcav', 20, 4, 1 + ran * 5], ['crossbow', 16, 6, 1.8], ['heavy', 28, 8, 1.6 + ran * 2], ['musketeer', 24, 9, 1.6], ['knight', 40, 9, 1 + ran * 2.5], ['ram', 36, 5, walls > 3 ? 1.8 : .5], ['catapult', 46, 7, walls > 3 ? 1.1 : .5], ['trebuchet', 65, 11, .5], ['cannon', 70, 13, .7], ['grenadier', 30, 10, 1.3], ['firekite', 42, 12, .9], ['organgun', 62, 14, .7], ['bomber', 80, 17, .7]]
    if (S.setup.rival) for (const p of pool) p[3] *= .5 + 2.5 * (rivalOf(S.setup.rival).mix[UNITS[p[0]].cls] ?? 0); if (style) for (const p of pool) p[3] *= style.like(p[0]); const open = pool.filter(p => n >= p[2]); w.lords = J && J.held === J.road.waves - 1 ? J.road.lords : undefined; w.boss = !J && n % 5 === 0 ? BOSSES[(n / 5 - 1) % BOSSES.length] : undefined; if (w.boss) pts *= .75; if (w.lords) pts *= [.8, .65, .55][w.lords.length - 1]; let guard = 400; pts -= this.fleet(n, pts)
    while (pts > 6 && guard--) { let r = this.rnd() * open.reduce((a, p) => a + p[3], 0); const p = open.find(q => (r -= q[3]) <= 0) ?? open[0]; if (p[1] > pts + 4) continue; if (UNITS[p[0]].engine && (c[p[0]] ?? 0) >= (UNITS[p[0]].fly ? 1 + Math.floor(Math.max(0, n - p[2]) / 4) : 1 + n / 6)) continue; c[p[0]] = (c[p[0]] ?? 0) + 1; pts -= p[1] }
    const first = pool.find(p => p[2] === n && n > 3); if (J) { const met = J.met ??= ['militia', 'spearman', 'archer'], news = Object.keys(c).filter(t => !met.includes(t)); w.fresh = news[0]; met.push(...news) } else w.fresh = first && c[first[0]] ? first[0] : undefined; w.comp = c; w.from = n < 4 ? [0] : n < 8 ? [Math.floor(this.rnd() * 3)] : [0, 1, 2].filter(() => this.rnd() < .6); if (style?.sides) w.from = [0, 1, 2]; if (!w.from.length) w.from = [0]
  }
  /** Places on the water from which a ship can hit one of the player's buildings, nearest first. */
  private targets(from: [number, number], reach: number) { return this.s.blds.filter(b => !b.team && !b.ruin).map(b => { const [x, y] = this.sea.near(b.x, b.y, 1, Math.min(30, reach)); return { x, y, ok: this.sea.openAt(x, y, 1) && Math.hypot(x - b.x, y - b.y) < reach, d: Math.hypot(x - from[0], y - from[1]) } }).filter(o => o.ok).sort((a, b) => a.d - b.d) }
  /** Survival: some waves also come by ship. The ships are paid for with soldiers, so the wave is no stronger, only different. Returns what they cost. */
  private fleet(n: number, pts: number): number {
    const S = this.s, w = S.wave; w.sea = undefined; if (S.setup.tutorial || n < SHIPS.boat || this.rnd() > .7) return 0; const way = this.seaway(); if (!way) return 0
    const c: Record<string, number> = { [n < 10 ? 'barge' : 'cog']: n < 14 ? 1 : 2 }, wet = S.units.some(u => !u.team && UNITS[u.t].naval) || S.blds.some(b => !b.team && b.t === 'dock' && !b.ruin); let left = pts * .4 - 12 * (n < 14 ? 1 : 2), cost = pts * .4 - left, wide = 0; for (let i = 0; i < 16; i++) if (this.sea.openAt(way.to[0] + Math.cos(i / 16 * 6.283) * 14, way.to[1] + Math.sin(i / 16 * 6.283) * 14, 1)) wide++
    let room = wide > 6 ? 5 : 1 /* a narrow channel would only jam */; const shell = (t: string) => t === 'fireship' || this.targets(way.from, UNITS[t].range + 1).length > 0
    for (const [t, from, price, most] of [['ketch', SHIPS.ketch, 90, 1], ['galley', SHIPS.galley, 48, 1 + Math.floor((n - SHIPS.galley) / 4)], ['fireship', SHIPS.fire, 30, wet ? 2 : 0]] as [string, number, number, number][]) while (n >= from && room > 0 && left >= price && (c[t] ?? 0) < most && shell(t)) { room--; c[t] = (c[t] ?? 0) + 1; left -= price; cost += price }
    w.sea = { ships: c, ...way }; return cost
  }
  /** Where enemy ships come from and where they land: one stretch of water that is big enough, starts out of sight and passes close to the town. */
  private seaway(): { from: [number, number]; to: [number, number] } | null {
    const S = this.s, tc = this.tc(0) ?? this.king(0); if (!tc) return null; const W = Math.ceil(HALF), seen = new Uint8Array((W + 1) * (W + 1)), mine = [...S.blds.filter(b => !b.team && !b.ruin), ...S.units.filter(u => !u.team && !u.in)]
    const guns = S.blds.filter(b => !b.team && !b.ruin && BUILDS[b.t].dmg); let best: { from: [number, number]; to: [number, number] } | null = null, bd = 1e9
    for (let i = 1; i < W; i++) for (let j = 1; j < W; j++) {
      if (seen[j * (W + 1) + i] || Math.hypot(i * 2 - HALF - tc.x, j * 2 - HALF - tc.y) > LANDING || !this.sea.openAt(i * 2 - HALF, j * 2 - HALF, 1)) continue
      const q = [i, j], all: [number, number][] = []; seen[j * (W + 1) + i] = 1; while (q.length) { const b = q.pop()!, a = q.pop()!; all.push([a * 2 - HALF, b * 2 - HALF]); for (const [x, y] of [[a + 1, b], [a - 1, b], [a, b + 1], [a, b - 1]]) if (x > 0 && y > 0 && x < W && y < W && !seen[y * (W + 1) + x] && this.sea.openAt(x * 2 - HALF, y * 2 - HALF, 1)) { seen[y * (W + 1) + x] = 1; q.push(x, y) } }
      if (all.length * 4 < FLEET) continue; let from: [number, number] | null = null, fd = 60; for (let k = 0; k < all.length; k += 7) { const [x, y] = all[k]; if (this.visible(x, y, 0)) continue; const d = mine.reduce((m, o) => Math.min(m, Math.hypot(o.x - x, o.y - y)), 150); if (d < 90) continue; const e = d - Math.hypot(x - tc.x, y - tc.y) * .35 + this.rnd() * 12 /* far enough to be a surprise, near enough to arrive within a minute or so */; if (e > fd) { fd = e; from = all[k] } } if (!from) continue
      const shore = all.map(([x, y]) => ({ x, y, d: Math.hypot(x - tc.x, y - tc.y) })).filter(o => o.d > 26 && o.d < LANDING).map(o => ({ ...o, d: o.d + guns.reduce((a, b) => a + (Math.hypot(b.x - o.x, b.y - o.y) < 26 ? 12 : 0), 0) + this.rnd() * 25 })).sort((a, b) => a.d - b.d); let tries = 0
      for (const o of shore) { if (o.d >= bd || tries > 5) break; const [gx, gy] = this.grid.near(o.x, o.y, 1, 8); if (Math.hypot(gx - o.x, gy - o.y) > 6.5 || this.wet[cell(gx, gy)]) continue; tries++; const l = this.grid.find(gx, gy, 'w' in tc ? this.solid(tc) : pt(tc.x, tc.y), 6, 1, false, 120000); if (!l || !l.length || Math.hypot(l[l.length - 2] - tc.x, l[l.length - 1] - tc.y) > 26) continue; const p = this.sea.find(from[0], from[1], pt(o.x, o.y), 4, 1, false, 120000); if (!p || !p.length || Math.hypot(p[p.length - 2] - o.x, p[p.length - 1] - o.y) > 7) continue; bd = o.d; best = { from, to: [o.x, o.y] }; break }
    } return best
  }
  /** Puts part of the wave aboard and sets sail. */
  private launch(crew: Unit[]) {
    const S = this.s, Q = S.wave.sea; if (!Q) return; const [fx, fy] = Q.from; let i = 0; const foot = crew.filter(u => !UNITS[u.t].engine && !UNITS[u.t].mounted && !UNITS[u.t].fly && !u.trick && !UNITS[u.t].boss), half = Math.ceil(foot.length * .5)
    for (const t of Object.keys(Q.ships)) for (let k = 0; k < Q.ships[t]; k++) { const a = i * 2.4, r = i++ * 5; let [x, y] = this.sea.near(fx + Math.cos(a) * r, fy + Math.sin(a) * r, 1); const way = this.sea.find(x, y, pt(fx, fy), 3, 1); if (r && (!way || !way.length || Math.hypot(way[way.length - 2] - fx, way[way.length - 1] - fy) > 6)) [x, y] = Q.from /* that was another pool */; const u = this.addUnit(t, 1, x, y); u.came = S.time; u.home = [fx, fy]; u.land = Q.to; if (UNITS[t].hold) for (const m of foot.splice(0, Math.min(UNITS[t].hold!, Math.ceil(half / Q.ships[t])))) { m.in = u.id; m.o = null; m.x = x; m.y = y } }
    this.ev.push({ k: 'msg', s: 'Enemy ships are coming over the water', team: 0 })
  }
  /** Enemy ships in Survival: boats land their men and leave, warships shell what they can reach. When nobody of the wave is left on land they sail away, so a town without ships is never stuck with them. */
  private armada() {
    const S = this.s, w = S.wave, Q = w.sea; for (const u of S.units.filter(q => q.team === 1 && UNITS[q.t].naval && q.came !== undefined)) {
      const on = this.aboard(u.id), late = S.time - u.came!, to = u.land ?? (u.land = Q?.to ?? [u.x, u.y]), home = u.home ?? (u.home = [u.x, u.y])
      if (on.length) { const d = Math.hypot(u.x - to[0], u.y - to[1]); if (d < 16 || late > 150 || u.hp < u.max * .3) { for (const m of on) if (this.alight(m)) { const T = this.tc(0) ?? this.hunt(m, 1); m.o = { k: 'amove', x: T.x, y: T.y - 8 } } } if (this.aboard(u.id).length) { if (late > 240) { for (const m of this.aboard(u.id)) this.gone(m); this.gone(u) } else if (!u.o) this.give(u, { k: 'move', x: to[0], y: to[1] }) } continue }
      const hold = UNITS[u.t].hold; if (!hold && w.active && late < 260) { if (u.o || u.tg) continue; const reach = UNITS[u.t].range + 1, q = u.t === 'fireship' ? [...S.units.filter(o => !o.team && !o.in && UNITS[o.t].naval && this.spots(1, o)), ...S.blds.filter(b => !b.team && b.t === 'dock' && !b.ruin)].sort((a, b) => Math.hypot(a.x - u.x, a.y - u.y) - Math.hypot(b.x - u.x, b.y - u.y))[0] : undefined; if (q) { this.give(u, { k: 'attack', id: q.id }); continue }
        const goal = this.targets([u.x, u.y], reach)[0]; if (goal && goal.d > 5) { this.give(u, { k: 'amove', x: goal.x, y: goal.y }); continue } if (goal) continue }
      if (Math.hypot(u.x - home[0], u.y - home[1]) < 14 || late > 420 && !this.visible(u.x, u.y, 0)) this.gone(u); else if (u.o?.k !== 'move' || Math.hypot(u.o.x! - home[0], u.o.y! - home[1]) > 20) { u.tg = 0; this.give(u, { k: 'move', x: home[0], y: home[1] }) }
    }
  }
  /** Leaves the map without a fight. */
  private gone(u: Unit) { const i = this.s.units.indexOf(u); if (i >= 0) this.s.units.splice(i, 1); this.uid.delete(u.id) }
  private waves() {
    const S = this.s, w = S.wave, J = S.trek; if (S.tick % 20 === 0) this.armada(); if (J?.host !== undefined) this.flood(J)
    if (!w.active && J?.host === undefined) { w.next -= DT; if (w.next <= 0) { w.n++; w.active = true; const G = this.gates(), list = Object.entries(w.comp).flatMap(([t, n]) => Array(n).fill(t) as string[]); if (w.boss) list.push(w.boss); const lords = list.length; if (w.lords) list.push(...w.lords.map(q => q.t)); const tc = this.tc(0), gid = w.from.map(() => this.gid++), first = S.units.length; list.forEach((t, i) => { const f = i % w.from.length, [gx, gy] = G[w.from[f]], u = this.addUnit(t, 1, gx + (this.rnd() - .5) * 12, gy + (this.rnd() - .5) * 12), T = tc ?? this.hunt(u, 1); if (i >= lords) { const L = w.lords![i - lords]; u.name = `${L.name}, ${UNITS[L.t].name}`; u.trick = L.trick } u.o = { k: 'amove', x: T.x + (this.rnd() - .5) * 6, y: T.y - 8, g: gid[f] } }); this.launch(S.units.slice(first)); this.ev.push({ k: 'wave', n: w.n, s: w.lords ? w.lords.map(q => q.name).join(' and ') : w.boss ? UNITS[w.boss].name : '' }) } return }
    let left = 0; for (const u of S.units) if (u.team === 1 && !(UNITS[u.t].naval && u.came !== undefined)) { left++; if (u.in) continue; if (!u.o && !u.tg && S.tick % 40 === u.id % 40) { const k = this.king(0), tc = this.tc(0), q = tc && !(k && this.spots(1, k) && !k.in) ? tc : this.hunt(u, 1); u.o = { k: 'amove', x: q.x, y: q.y, g: tc ? 1e6 + (S.tick / 40 | 0) : undefined } } }
    if (S.tick % 20 === 0) for (const u of [...S.units]) if (u.team === 1 && UNITS[u.t].boss && (S.tick / 20 + u.id * 5) % TRICK === 0) this.bossPower(u)
    if (!left && J && w.active) J.held++; if (!left && w.active && J && J.held >= J.road.waves) { this.lastWave(J); return }
    if (!left && w.active) { w.active = false; w.next = J && J.road.waves < 4 ? 60 : 75; S.teams[0].res.gold += 30 + w.n * 6; S.powers = S.powers.filter(p => p.until >= w.n); this.planWave(); if (w.sea) this.ev.push({ k: 'msg', s: 'The next wave also comes over the water', team: 0 }); if (w.fresh) this.ev.push({ k: 'msg', s: `The next wave brings something new: ${UNITS[w.fresh].name}${UNITS[w.fresh].fly ? '. Only archers and guns can reach it' : ''}`, team: 0 }); this.draw(); this.ev.push({ k: 'cleared', n: w.n }) }
  }
  /** The land is held. Now the great army comes, and two roads lead away. */
  private lastWave(J: Trek) {
    const S = this.s, w = S.wave; w.active = false; w.comp = {}; w.boss = w.lords = w.sea = undefined; S.teams[0].res.gold += 60 + w.n * 8; S.powers = S.powers.filter(p => p.until >= w.n); J.host = S.time + PACK; const a = newRoad(J.land + 1, J.past, () => this.rnd()); J.roads = [a, newRoad(J.land + 1, [...J.past, a.map], () => this.rnd(), a)]
    this.draw(); this.ev.push({ k: 'cleared', n: w.n }, { k: 'pack' })
  }
  /** Nobody can beat the great army: it comes from every side, and more of it every half minute. */
  private flood(J: Trek) {
    const S = this.s; if (S.time < J.host! + (J.more ?? 0) * 30) return; const k = J.more = (J.more ?? 0) + 1, G = this.gates(), tc = this.tc(0), n = Math.min(150 - S.units.filter(u => u.team).length, 40 + k * 14 + J.land * 4), kinds = ['heavy', 'swordsman', 'crossbow', 'knight', 'pikeman', 'ram', 'swordsman', 'heavy']; if (k === 1) this.ev.push({ k: 'host' })
    for (let i = 0; i < n; i++) { const [gx, gy] = G[i % 3], u = this.addUnit(kinds[i % kinds.length], 1, gx + (this.rnd() - .5) * 18, gy + (this.rnd() - .5) * 18), T = tc ?? this.hunt(u, 1); u.o = { k: 'amove', x: T.x + (this.rnd() - .5) * 8, y: T.y - 8 } }
  }
  /** Bosses who fight side by side protect each other. */
  allied(b: Unit) { return this.s.units.some(u => u !== b && u.team === b.team && !!u.trick && Math.hypot(u.x - b.x, u.y - b.y) < OATH.r) }
  private bossPower(b: Unit) {
    const S = this.s, trick = b.trick ?? OLD[b.t], who = b.name?.split(',')[0] ?? UNITS[b.t].name, say = (s: string) => { this.ev.push({ k: 'msg', s: `${who} ${s}` }) }
    let t: Unit | null = null; this.around(b.x, b.y, 40, u => { if (u.team === 0 && (!t || this.rnd() < .3)) t = u }); const tower = S.blds.find(q => q.team === 0 && !q.ruin && Math.hypot(q.x - b.x, q.y - b.y) < 45), q = (t as Unit | null) ?? tower; if (trick === 'hunter') { const k = this.king(0); if (k && !k.in) { b.o = { k: 'amove', x: k.x, y: k.y }; b.tg = Math.hypot(k.x - b.x, k.y - b.y) < 12 ? k.id : 0; if (q) say('looks for your King') } return } if (!q) return
    const near = (f: (u: Unit) => void) => this.around(b.x, b.y, 16, f)
    if (trick === 'stones') { this.bombard(q.x, q.y, 1, 7); say('calls down great stones') } else if (trick === 'riders') { for (let i = 0; i < 3; i++) this.addUnit('lightcav', 1, b.x + i * 2, b.y).o = { k: 'amove', x: q.x, y: q.y }; say('calls his riders') }
    else if (trick === 'flank') { const [x, y] = this.gates()[S.tick / 20 % 3 | 0]; for (let i = 0; i < 4; i++) this.addUnit('swordsman', 1, x + i, y).o = { k: 'amove', x: q.x, y: q.y }; say('sends hidden soldiers around you') } else if (trick === 'breaker' && tower) { this.hurtB(tower, 260, 1); say('cracks your walls') }
    else if (trick === 'shield') { near(u => { if (u.team === 1) u.ward = S.time + 6 }); say('calls for shields') } else if (trick === 'dread') { let n = 0; near(u => { if (!u.team) { u.slow = Math.max(u.slow, 7); n++ } }); if (n) say('fills your soldiers with dread') }
    else if (trick === 'mend') { let n = 0; near(u => { if (u.team === 1 && u !== b && !UNITS[u.t].engine && u.hp < u.max) { u.hp = Math.min(u.max, u.hp + u.max * .3); n++ } }); if (n) say('beats the healing drum') } else if (trick === 'rob') { const r = S.teams[0].res, g = Math.floor(r.gold * .08), f = Math.floor(r.food * .08); r.gold -= g; r.food -= f; if (g + f) say(`takes ${g} gold and ${f} food`) }
  }
  /** Survival: everybody walks to the King. */
  callAll() { const k = this.king(0); if (!k) return; const h = k.in ? this.uid.get(k.in) ?? this.bid.get(k.in) ?? k : k; this.moveGroup(this.s.units.filter(u => !u.team && u !== k && !u.in && !UNITS[u.t].naval).map(u => u.id), h.x, h.y - (h === k ? 3 : 10), 'move', 'Box') }
  private draw(team = 0) { const S = this.s, pool = Object.entries(CARDS).filter(([k]) => !S.teams[team].cards.includes(k) || CARDS[k].now), out: string[] = []; while (out.length < 3 && pool.length) { let r = this.rnd() * pool.reduce((a, [, c]) => a + RARITY_WEIGHT[c.rarity], 0); const i = Math.max(0, pool.findIndex(([, c]) => (r -= RARITY_WEIGHT[c.rarity]) <= 0)); out.push(pool[i][0]); pool.splice(i, 1) } if (S.setup.friend) S.teams[team].deck = out; else S.council = out; S.round++ }

  /** A walkable spot this rival has never seen, preferring the far side of the map. */
  private unknown(from: { x: number; y: number }) { let best = { x: -from.x, y: -from.y }, q = -1; for (let i = 0; i < 14; i++) { const [x, y] = uvToXY((this.rnd() - .5) * this.map.w * .9, (this.rnd() - .5) * this.map.d * .85), d = Math.hypot(x - from.x, y - from.y) * (this.known(x, y, 1) ? .15 : 1); if (d > q && this.grid.openAt(x, y, 1)) { q = d; best = { x, y } } } return best }
  /** The rival digs too. Once he knows where the player lives he sinks a tunnel on that side of his town, and comes up behind trees and hills where nobody is looking. A tunnel that was found is given up, and he digs another. */
  private burrow(tc: Building, bs: Building[], vs: Unit[], men: number) {
    const S = this.s, D = this.level(), T = S.teams[1]; if (T.tier < 2 || D.think > 2) return; const b = bs.find(q => q.t === 'tunnel'), aim = S.blds.find(q => q.team === 0 && q.t === 'tc' && !q.ruin && this.known(q.x, q.y, 1)); if (!aim) return
    if (!b) { if (men < 7 || S.time < 300 || T.res.wood < 420 || T.res.stone < 110) return; const w = vs.filter(v => v.o?.k !== 'build').slice(0, 3).map(v => v.id), a = Math.atan2(aim.y - tc.y, aim.x - tc.x); if (w.length) for (let i = 0; i < 14; i++) { const c = a + (this.rnd() - .5) * 1.5, r = 24 + this.rnd() * 22, x = tc.x + Math.cos(c) * r, y = tc.y + Math.sin(c) * r; if (this.place('tunnel', x, y, 0, 1).ok) { this.build('tunnel', x, y, 0, w, false, 1); return } } return }
    if (b.p < 1) return; const e = this.bid.get(b.link ?? 0); if (e && !e.ruin) { if (e.found && S.time - e.found > 45 && !this.aboard(b.id).length && !this.aboard(e.id).length) this.ruin(e); return }
    if (T.res.wood < 300) return; for (let i = 0; i < 10; i++) {
      const c = this.rnd() * 6.283, r = 36 + this.rnd() * 34, x = aim.x + Math.cos(c) * r, y = aim.y + Math.sin(c) * r, L = Math.hypot(x - b.x, y - b.y); if (L > DIG || L < 14 || this.visible(x, y, 0) || !this.place('tunnelexit', x, y, 0, 1).ok || S.blds.some(q => q.team === 0 && !q.ruin && Math.hypot(q.x - x, q.y - y) < 20)) continue
      const p = this.grid.find(x, y, this.solid(aim), 3, 1, true, 60000); if (p && p.length && rectDist(p[p.length - 2], p[p.length - 1], this.solid(aim)) < 6) { this.dig(b.id, x, y, 1); return } return
    }
  }
  /** Part of an attack goes underground, so the player is struck from two sides. */
  private raiders(home: Unit[], aim: { x: number; y: number }) {
    const b = this.s.blds.find(q => q.team === 1 && q.t === 'tunnel' && !q.ruin && this.linked(q)); if (!b || this.bid.get(b.link!)!.found || this.rnd() > .6 + this.level().mind * .1) return []
    const go = home.filter(u => this.canEnter(u, b.id)).slice(0, Math.min(16, Math.max(5, Math.round(home.length * .45)))); for (const u of go) { this.give(u, { k: 'enter', id: b.id }); this.give(u, { k: 'amove', x: aim.x + (this.rnd() - .5) * 8, y: aim.y + (this.rnd() - .5) * 8 }, true) } return go
  }
  // ------------------------------------------------------------ Conquest rival: gathers, builds, pays for and commands a real army
  /** With a friend there is no computer king: both sides only get their decrees, every four minutes. */
  private pair() { const S = this.s, n = Math.floor(S.time / 240); if (n > (S.ai.rounds ?? 0)) { S.ai.rounds = n; for (const t of [0, 1]) this.draw(t); this.ev.push({ k: 'cleared', n }) } }
  // ------------------------------------------------------------ how clever the computer is
  /** "Fits you": every minute the level moves a little towards an even fight, never far from where the battle began. */
  private fit() {
    const S = this.s, A = S.ai; if (S.setup.difficulty !== ADAPT || S.time < 300 || S.time - (A.skillAt ?? 0) < 60) return; A.skillAt = S.time
    const at = S.setup.skill ?? 1.5, mine = this.might(0) + 6, his = this.might(1) + 6, now = A.skill ?? at, step = mine > his * 1.5 ? .08 : his > mine * 1.5 ? -.08 : 0
    A.skill = Math.max(0, Math.min(4, Math.max(at - .6, Math.min(at + .6, now + step))))
  }
  /** Buildings that found no place, and when to look again. */
  private noRoom = new Map<string, number>()
  /** Everything a king builds once the town stands on its feet, in the order he wants it. */
  private wishes(tc: Building, bs: Building[], vs: Unit[], men: number, has: (t: string) => number, tight: boolean): [string, boolean][] {
    const S = this.s, T = S.teams[1], n = T.tier, calm = S.time - (S.ai.hit ?? -99) > 30, rich = (t: string) => { const c = BUILDS[t].cost; return RES.every(r => !c[r] || T.res[r] >= c[r]! * 1.25 + 60) }, one = (t: string, more = true): [string, boolean] => [t, !has(t) && more && calm && rich(t)]
    const near = (l: string[]) => bs.some(b => b.p >= 1 && l.includes(b.t))
    return [['residence', tight && n > 3 && has('residence') < 3], one('warehouse', vs.length > 14), ['orchard', has('orchard') < Math.min(3, n - 1) && calm && rich('orchard')], one('dock', S.time > 200), one('hospital', men > 8), one('academy'), one('smelter'), one('works'), one('training', men > 6), one('camp', men > 6), one('alchemist'), one('guildhall'), one('forge'), one('guardhq'), ['ballista', has('ballista') < 2 && calm && rich('ballista')], ['treehouse', has('treehouse') < 1 && calm && rich('treehouse')], one('lighthouse', near(['dock'])), one('observatory'), one('university'), one('cathedral'), one('hillcastle')]
  }
  /** Which soldiers beat what the player has: above 0 is a good answer. */
  private answers(t: string) {
    const know = this.s.ai.know, vs = UNITS[t].vs; if (!know || !vs) return 0; let all = 0, v = 0; for (const c in know) { all += know[c]; v += know[c] * ((vs[c as Cls] ?? 1) - 1) } return all ? v / all * 5 : 0
  }
  /** One upgrade at a time in every building that teaches something, the most useful for his army first. */
  private study(bs: Building[], have: Record<string, number>, men: number, save: boolean) {
    const T = this.s.teams[1], D = this.level(), part = (c: string) => (have[c] ?? 0) / men, foot = part('infantry') + part('pike'), worth: Record<string, number> = { blades: foot + part('cavalry'), plate: .7, fletching: part('ranged') + .15, masonry: .25, logistics: .5, ballistics: part('ranged') + part('siege'), gunpowder: part('siege') + part('ranged') * .4, barding: part('cavalry') * 1.4, wildfire: part('ranged') * .6 + .1, surgery: .3, banking: .8, parts: .3 + part('siege'), agronomy: .6 }
    if (men < 4 || save && D.mind < 3) return
    for (const b of bs) { const l = BUILDS[b.t].research; if (!l || b.p < 1 || b.q.length) continue
      const t = l.filter(k => this.tech(1, k) < TECHS[k].levels && T.tier >= TECHS[k].tier).filter(k => { const c = this.techCost(k, 1); return RES.every(r => T.res[r] >= (c[r] ?? 0) + (c[r] ? 70 : 0)) }).sort((x, y) => (worth[y] ?? 0) - (worth[x] ?? 0) || (x < y ? -1 : 1)); const pick = D.mind < 1 ? t[Math.floor(this.rnd() * t.length)] : t[0]; if (pick && (worth[pick] ?? 0) > .12) this.research(b.id, pick, 1) }
  }
  /** He sells what lies about and buys what he is short of. */
  private deals(T: Team, bs: Building[]) {
    if (this.level().mind < 1 || !bs.some(b => b.t === 'market' && b.p >= 1)) return; const goods = RES.filter(r => r !== 'gold'), much = goods.filter(r => T.res[r] > 1100).sort((a, b) => T.res[b] - T.res[a])[0]
    if (much && T.res.gold < 900) this.trade(much, false, 1); const few = goods.filter(r => T.res[r] < (this.level().mind >= 2 ? 240 : 90) && (r !== 'iron' || T.tier > 1)).sort((a, b) => T.res[a] - T.res[b])[0]; if (few && T.res.gold > 420) this.trade(few, true, 1)
  }
  /** Healers, a banner bearer, merchants and boats. */
  private helpers(bs: Building[], us: Unit[], men: number) {
    const D = this.level(), S = this.s, T = S.teams[1], ready = (t: string) => bs.find(b => b.t === t && b.p >= 1 && !b.q.length), n = (t: string) => us.filter(u => u.t === t).length + bs.reduce((a, b) => a + b.q.filter(i => i.t === t).length, 0); let b: Building | undefined
    if (D.mind >= 1 && (b = ready('hospital')) && men > 10) { if (n('standard') < 1) this.train(b.id, 'standard', false, 1); else if (n('medic') < Math.min(5, men / 10)) this.train(b.id, 'medic', false, 1) }
    if (S.setup.spies) this.intrigue(us, D.mind >= 2 && men > 7 && T.tier > 1 ? ready('camp') : undefined)
    if (D.mind >= 1 && (b = ready('market')) && n('caravan') < 2 && T.res.wood > 300) this.train(b.id, 'caravan', false, 1)
    if (b = ready('dock')) {
      const pond = (S.ai.sea ??= this.reaches(b)) < FLEET; if (pond && n('fishboat') > 1) return
      if (n('fishboat') < 2 + Math.min(2, Math.round(D.mind / 2)) && T.res.wood > 160) { this.train(b.id, 'fishboat', false, 1); return }
      const foes = S.units.some(u => u.team === 0 && UNITS[u.t].naval && u.t !== 'fishboat' && this.spots(1, u)), aim = S.blds.find(q => q.team === 0 && !q.ruin && this.known(q.x, q.y, 1)); if (D.mind < 2 || T.res.wood < 420) return
      if (S.ai.land === undefined && aim && !us.some(u => UNITS[u.t].hold && UNITS[u.t].naval) && n('barge') + n('cog') < 1) this.train(b.id, T.tier > 2 && T.res.wood > 600 ? 'cog' : 'barge', false, 1)
      else if (T.tier > 3 && n('galley') < (foes ? 4 : 1 + Math.round(D.mind / 2))) this.train(b.id, 'galley', false, 1); else if (T.tier > 3 && n('diver') < (D.mind > 3 ? 2 : 1) && (foes || S.blds.some(q => q.t === 'dock' && !q.team && !q.ruin && this.known(q.x, q.y, 1)))) this.train(b.id, 'diver', false, 1); else if (T.tier > 4 && n('ketch') < D.mind - 2) this.train(b.id, 'ketch', false, 1); else if (foes && T.tier > 2 && n('fireship') < 2) this.train(b.id, 'fireship', false, 1)
    }
    if (D.mind >= 2 && T.tier > 3 && (b = ready('glider')) && n('trooper') < 1 && T.res.wood > 500 && T.res.gold > 260) this.train(b.id, 'trooper', false, 1)
  }
  /** The computer's spy: he walks up to the player's town, dresses up outside it, listens by the hall and slips home when he is noticed. */
  private intrigue(us: Unit[], camp?: Building) {
    const S = this.s, own = us.filter(u => u.t === 'spy'), hall = this.tc(0), home = this.tc(1); if (this.peace || !hall || !home) return; if (camp && !own.length && S.time > (S.ai.spy ?? 0)) { if (!this.train(camp.id, 'spy', false, 1)) S.ai.spy = S.time + 240 }
    for (const u of own) { if (u.in) continue; const d = Math.hypot(u.x - hall.x, u.y - hall.y), go = (x: number, y: number) => { if (!u.o || Math.hypot((u.o.x ?? 0) - x, (u.o.y ?? 0) - y) > 8) this.give(u, { k: 'move', x, y }) }, a = Math.atan2(home.y - hall.y, home.x - hall.x); if (u.mask) go(hall.x + Math.cos(a) * 15, hall.y + Math.sin(a) * 15); else if ((u.dress ?? 0) > S.time) go(home.x, home.y - 12); else if (d > 62) go(hall.x + Math.cos(a) * 55, hall.y + Math.sin(a) * 55); else this.disguise([u.id], 1) }
  }
  /** Water big enough for ships, close to town. He looks for it once. */
  private harbour(tc: Building, vs: Unit[]) {
    const A = this.s.ai; if (A.dock === undefined) { A.dock = null; out: for (let r = 16; r < 72; r += 4) for (let i = 0; i < 20; i++) { const a = i / 20 * 6.283, x = tc.x + Math.cos(a) * r, y = tc.y + Math.sin(a) * r; if (Math.abs(x) > HALF - 8 || Math.abs(y) > HALF - 8 || ![0, 1, 2, 3, 4, 5, 6, 7].some(k => this.sea.openAt(x + Math.cos(k * .785) * 6, y + Math.sin(k * .785) * 6, 1)) || !this.place('dock', x, y, 0, 1).ok) continue; let n = 0; for (let k = 0; k < 24; k++) for (let q = 6; q < 34; q += 4) if (this.sea.openAt(x + Math.cos(k * .262) * q, y + Math.sin(k * .262) * q, 1)) n++; if (n > 34) { A.dock = [x, y]; break out } } }
    if (!A.dock || (this.noRoom.get('dock') ?? 0) > this.s.time) return false; const w = vs.filter(v => v.o?.k !== 'build').slice(0, 3).map(v => v.id); if (!w.length) return false; const b = this.build('dock', A.dock[0], A.dock[1], 0, w, false, 1); if (!b) { A.dock = undefined; this.noRoom.set('dock', this.s.time + 40) } return !!b
  }
  /** A wall across the side the enemy comes from: first the gate, then a few pieces at a time to the left and right, then oil and spikes. The ends stay open, so nobody is ever locked in. */
  private rampart(tc: Building, bs: Building[], vs: Unit[]) {
    const S = this.s, A = S.ai, T = S.teams[1], D = this.level(); if (D.mind < 1 || T.tier < 2 || vs.length < 14 || S.time < 330 || S.time - (A.hit ?? -99) < 40 || bs.some(b => b.p < 1 && isAngled(b.t))) return
    if (!A.wall) { const stone = T.tier > 2 && D.mind > 1; if (stone ? T.res.stone < 420 || T.res.iron < 120 : T.res.wood < 420 || T.tier > 2 && D.mind > 1) return; const foe = S.blds.find(b => b.team === 0 && b.t === 'tc' && this.known(b.x, b.y, 1)) ?? { x: -tc.x, y: -tc.y }; A.wall = { t: stone ? 'wall' : 'palisade', a: Math.atan2(foe.y - tc.y, foe.x - tc.x), i: 0 } }
    const w = A.wall, stone = w.t === 'wall', gate = stone ? 'gate' : 'palgate', R = BELT, [pw] = sizeOf(w.t), [gw] = sizeOf(gate), most = Math.round((D.mind + 3) * 5), mason = vs.find(v => v.o?.k !== 'build'); if (!mason || w.i > most + 5) return; if (stone ? T.res.stone < 260 : T.res.wood < 260) return
    const at = (a: number, r: number): [number, number] => [tc.x + Math.cos(a) * r, tc.y + Math.sin(a) * r], put = (t: string, a: number, r: number) => { const [x, y] = at(a, r); return !this.locked(t, 1) && this.can(1, BUILDS[t].cost) && this.place(t, x, y, turnOf(a + Math.PI / 2), 1).ok && !!this.build(t, x, y, turnOf(a + Math.PI / 2), [mason.id], true, 1) }
    if (!w.i) { w.i = 1; for (const off of [0, .12, -.12, .24, -.24, .38, -.38]) if (put(gate, w.a + off, R)) { w.a += off; break } return }
    for (let k = 0; k < 3 && w.i <= most; k++) { const n = Math.ceil(w.i / 2), side = w.i % 2 ? 1 : -1; w.i++; put(w.t, w.a + side * ((gw + pw) / 2 + (n - 1) * pw) / R, R) }
    if (w.i > most) { const n = w.i++ - most; if (n === 1) put('cauldron', w.a + .14, R - 5); else if (n < 5) put('spikes', w.a + (n - 3) * .3, R + 6); else put('ballista', w.a - .16, R - 8) }
  }
  /** Soldiers in the field turn back from a fight they cannot win. The cleverest king also pulls out men who are badly hurt. */
  private caution(army: Unit[], home: { x: number; y: number }) {
    const S = this.s, A = S.ai, D = this.level(), out = army.filter(u => !u.in && u.o?.k === 'amove' && u.id !== A.scout && Math.hypot(u.x - home.x, u.y - home.y) > 48); if (!out.length) return
    if (D.mind > 3.4 && this.tc(1)) { const hurt = out.filter(u => u.hp < u.max * .28 && !UNITS[u.t].engine); if (hurt.length) this.retreat(hurt.map(u => u.id), 1) }
    if (out.length < 3 || S.time - (A.back ?? -99) < 45 || this.pop(1) >= this.most(1) - 8) return
    const l = out.reduce((a, u) => u.tg && !a.tg ? u : a), mine = army.reduce((a, u) => a + (Math.hypot(u.x - l.x, u.y - l.y) < 34 ? UNITS[u.t].pop * (.3 + .7 * u.hp / u.max) : 0), 0); let foe = 0; this.around(l.x, l.y, 34, u => { if (u.team === 0 && UNITS[u.t].dmg > 5 && !u.in && this.spots(1, u)) foe += (u.t === 'king' ? 3 : UNITS[u.t].pop || 3) * (.3 + .7 * u.hp / u.max) }); for (const b of S.blds) if (b.team === 0 && !b.ruin && b.p >= 1 && BUILDS[b.t].dmg && Math.hypot(b.x - l.x, b.y - l.y) < 28) foe += b.t === 'tc' ? 4 : 2.5
    if (foe < 7 || foe < mine * (2.5 - D.mind * .28)) return; A.back = S.time; A.last = S.time; A.thr = Math.min(50, A.thr + 3); this.retreat(army.filter(u => !u.in && Math.hypot(u.x - l.x, u.y - l.y) < 50).map(u => u.id), 1)
  }
  /** Where the player's town is least guarded: a place to gather before the last run. */
  private weakSide(aim: { x: number; y: number }, from: Unit): [number, number] | null {
    const S = this.s; let best: [number, number] | null = null, bd = 1e9; const guns = S.blds.filter(b => b.team === 0 && !b.ruin && BUILDS[b.t].dmg && b.t !== 'tc' && this.known(b.x, b.y, 1)), men = S.units.filter(u => u.team === 0 && UNITS[u.t].dmg > 5 && this.spots(1, u)), walls = S.blds.filter(b => b.team === 0 && !b.ruin && isWall(b.t) && this.known(b.x, b.y, 1))
    for (let i = 0; i < 12; i++) { const a = i / 12 * 6.283, x = aim.x + Math.cos(a) * 40, y = aim.y + Math.sin(a) * 40; if (Math.abs(x) > HALF - 6 || Math.abs(y) > HALF - 6 || !this.grid.openAt(x, y, 1)) continue; const close = (l: { x: number; y: number }[], r: number) => l.reduce((n, q) => n + +(Math.hypot(q.x - (x + aim.x) / 2, q.y - (y + aim.y) / 2) < r), 0), d = close(guns, 26) * 5 + close(men, 26) + close(walls, 16) * .8 + Math.hypot(x - from.x, y - from.y) * .05; if (d < bd) { bd = d; best = [x, y] } } return best
  }
  /** Part of an attack goes by boat or by air, if there is a carrier and a landing place behind the town. */
  private embark(home: Unit[], aim: { x: number; y: number }, by: 'land' | 'cart' = 'land'): Unit[] {
    const S = this.s, A = S.ai, cart = by === 'cart'; if (A[by] || home.length < 12) return []
    for (const h of S.units.filter(u => u.team === 1 && !u.o && !this.aboard(u.id).length && (cart ? u.t === 'wagon' : UNITS[u.t].hold && (UNITS[u.t].naval || UNITS[u.t].fly)))) {
      const fly = !!UNITS[h.t].fly || cart, side = Math.atan2(h.y - aim.y, h.x - aim.x); let to: [number, number] | null = null, bd = 1e9; for (let i = 0; i < 16; i++) for (const r of fly ? [30, 42, 56] : [30, 42, 56, 72, 88]) { const a = i / 16 * 6.283, x = aim.x + Math.cos(a) * r, y = aim.y + Math.sin(a) * r; if (Math.abs(x) > HALF - 8 || Math.abs(y) > HALF - 8 || (fly ? !this.grid.openAt(x, y, 1) : !this.sea.openAt(x, y, 1))) continue; if (!fly) { const [gx, gy] = this.grid.near(x, y, 1, 9); if (Math.hypot(gx - x, gy - y) > 8) continue } const d = r + S.blds.reduce((n, b) => n + (b.team === 0 && !b.ruin && BUILDS[b.t].dmg && this.known(b.x, b.y, 1) && Math.hypot(b.x - x, b.y - y) < 24 ? 14 : 0), 0) + (cart ? Math.cos(a - side) * 16 : 0) /* a wagon drives round to the far side */; if (d < bd) { bd = d; to = [x, y] } }
      if (!to) continue; if (cart) { const p = this.grid.find(h.x, h.y, pt(to[0], to[1]), 4, 1); if (!p || !p.length || Math.hypot(p[p.length - 2] - to[0], p[p.length - 1] - to[1]) > 8) continue }
      if (!fly) { const p = this.sea.find(h.x, h.y, pt(to[0], to[1]), 4, 1); if (!p || !p.length || Math.hypot(p[p.length - 2] - to[0], p[p.length - 1] - to[1]) > 8) continue }
      const men = home.filter(u => this.canEnter(u, h.id) && !UNITS[u.t].engine && !(cart && UNITS[u.t].mounted)).sort((a, b) => Math.hypot(a.x - h.x, a.y - h.y) - Math.hypot(b.x - h.x, b.y - h.y)).slice(0, Math.min(UNITS[h.t].hold!, 14, Math.floor(home.length * .4))); if (men.length < 4) continue
      if (!fly) { const [x, y] = this.quay(h); this.give(h, { k: 'move', x, y }) } for (const u of men) this.give(u, { k: 'enter', id: h.id }); A[by] = { id: h.id, ph: 0, x: to[0], y: to[1], ax: aim.x, ay: aim.y, t: S.time, men: men.map(u => u.id) }; return men
    } return []
  }
  /** The nearest spot where a ship lies close enough to the bank for people to climb aboard. */
  private quay(h: Unit): [number, number] {
    let best: [number, number] = [h.x, h.y], bd = 1e9; for (let r = 0; r < 40 && r < bd + 3; r += 2) for (let i = 0; i < 16; i++) { const x = h.x + Math.cos(i * .3927) * r, y = h.y + Math.sin(i * .3927) * r; if (r >= bd || !this.sea.openAt(x, y, 1)) continue; const [gx, gy] = this.grid.near(x, y, 1, 8); if (Math.hypot(gx - x, gy - y) < 6.5 && !this.wet[cell(gx, gy)]) { bd = r; best = [x, y] } } return best
  }
  /** Sees a landing through: wait for the men, cross, put them ashore, come home. */
  private voyage(us: Unit[], by: 'land' | 'cart' = 'land') {
    const S = this.s, A = S.ai, L = A[by], cart = by === 'cart'; if (!L) return; const h = this.uid.get(L.id), men = L.men.map(i => this.uid.get(i)).filter((u): u is Unit => !!u), on = men.filter(u => u.in === L.id), dry = () => { for (const u of men) if (!u.in) this.give(u, { k: 'amove', x: L.ax, y: L.ay }) }
    if (!h || !men.length) { for (const u of men) if (u.o?.k === 'enter') this.give(u, { k: 'amove', x: L.ax, y: L.ay }); A[by] = undefined; return }
    if (!L.ph) { if (on.length < men.length && S.time - L.t < 50) return; dry(); if (!on.length) { A[by] = undefined; return } L.men = on.map(u => u.id); this.give(h, { k: 'move', x: L.x, y: L.y }); L.ph = 1; L.t = S.time; return }
    if (L.ph === 1) { if (Math.hypot(h.x - L.x, h.y - L.y) > 7 && h.o && S.time - L.t < 150 && !(cart && h.hp < h.max * .5)) return; /* a wagon that is being shot to pieces lets them out early */ this.unload(h.id, 1); if (this.aboard(h.id).length && S.time - L.t < 170) { h.o ??= { k: 'move', x: L.x, y: L.y }; return } dry(); L.ph = 2 }
    const b = S.blds.find(q => q.team === 1 && !q.ruin && q.t === (cart ? 'stables' : UNITS[h.t].fly ? 'glider' : 'dock')) ?? this.tc(1); if (b) { const [x, y] = UNITS[h.t].fly || cart ? [b.x, b.y - 8] : this.offing(b); this.give(h, { k: 'move', x, y }); if (this.aboard(h.id).length) this.give(h, { k: 'move', x, y }) } A[by] = undefined; void us
  }
  /** His diving boats creep up on ships he can see, else on a harbour he knows of. A damaged one slips home. */
  private lurk(us: Unit[]) {
    const S = this.s; if (this.peace) return; for (const u of us) { if (u.t !== 'diver' || u.in || u.o?.k === 'attack' && this.valid(u.o.id!, 1)) continue
      const home = S.blds.find(b => b.t === 'dock' && b.team === 1 && !b.ruin); if (u.hp < u.max * .35) { if (home && !u.o) { const [x, y] = this.offing(home); if (Math.hypot(u.x - x, u.y - y) > 12) this.give(u, { k: 'move', x, y }) } continue }
      const prey = [...S.units.filter(q => q.team === 0 && !q.in && UNITS[q.t].naval && this.spots(1, q)).map(q => ({ id: q.id, x: q.x, y: q.y, w: UNITS[q.t].dmg || UNITS[q.t].hold ? 0 : 30 })), ...S.blds.filter(b => b.team === 0 && b.t === 'dock' && !b.ruin && this.aware(b, 1)).map(b => { const [x, y] = this.sea.near(b.x, b.y, 1, 20); return { id: b.id, x, y, w: 45 } })].sort((a, b) => Math.hypot(a.x - u.x, a.y - u.y) + a.w - Math.hypot(b.x - u.x, b.y - u.y) - b.w)
      for (const q of prey.slice(0, 2)) { const p = this.sea.find(u.x, u.y, pt(q.x, q.y), 6, 1); if (p && p.length && Math.hypot(p[p.length - 2] - q.x, p[p.length - 1] - q.y) < 10) { this.give(u, { k: 'attack', id: q.id }); break } } }
  }
  /** His scout glider: over unknown land until he has found the player, then over the player's town to count the soldiers. */
  private peek(from: { x: number; y: number }, bs: Building[]) {
    const S = this.s, A = S.ai, g = this.gliderAt(1); if (g) { if (!A.eyed && this.visible(g.x, g.y)) { A.eyed = true; this.ev.push({ k: 'msg', s: 'An enemy glider is watching you' }) } return }
    if (this.peace || S.time < (A.eye ?? 0) || !bs.some(b => b.t === 'glider' && b.p >= 1)) return; const hall = S.blds.find(b => b.team === 0 && b.t === 'tc' && !b.ruin && this.known(b.x, b.y, 1)), to = hall ?? this.hunt(from, 1)
    if (this.launchGlider(to.x, to.y, 1)) { A.eyed = false; A.eye = S.time + (hall ? 260 - this.level().mind * 35 : 75) }
  }
  /** Without a hall the King does not run on foot if a wagon stands close: he climbs in, and it carries him away from the soldiers. */
  private carriage(k: Unit): boolean {
    const S = this.s, h = k.in ? this.uid.get(k.in) : S.units.find(u => u.t === 'wagon' && u.team === 1 && S.ai.cart?.id !== u.id && Math.hypot(u.x - k.x, u.y - k.y) < 26 && this.canEnter(k, u.id)); if (!h || h.t !== 'wagon') return false; if (!k.in) { this.give(k, { k: 'enter', id: h.id }); return true } if (h.o) return true
    const foes = S.units.filter(u => u.team === 0 && !u.in && UNITS[u.t].dmg > 5 && this.spots(1, u)); let best: [number, number] | null = null, bd = -1e9
    for (let i = 0; i < 16; i++) { const x = h.x + Math.cos(i / 16 * 6.283) * 70, y = h.y + Math.sin(i / 16 * 6.283) * 70; if (Math.abs(x) > HALF - 10 || Math.abs(y) > HALF - 10 || !this.grid.openAt(x, y, 1)) continue; const d = foes.reduce((m, f) => Math.min(m, Math.hypot(f.x - x, f.y - y)), 200) - S.blds.reduce((n, b) => n + (b.team === 0 && !b.ruin && !!BUILDS[b.t].dmg && Math.hypot(b.x - x, b.y - y) < 30 ? 30 : 0), 0); if (d > bd) { bd = d; best = [x, y] } }
    if (best) this.give(h, { k: 'move', x: best[0], y: best[1] }); return true
  }
  /** Warships shell whatever stands near the water, on the way to the target. */
  private sail(us: Unit[], aim: { x: number; y: number }) {
    const fleet = us.filter(u => UNITS[u.t].naval && UNITS[u.t].dmg > 0 && u.t !== 'diver' && !u.o); if (!fleet.length) return; const near = this.s.blds.filter(b => b.team === 0 && !b.ruin && this.known(b.x, b.y, 1)).map(b => { const [x, y] = this.sea.near(b.x, b.y, 1, 30); return { x, y, d: Math.hypot(x - b.x, y - b.y), a: Math.hypot(b.x - aim.x, b.y - aim.y) } }).filter(q => q.d < 24 && this.sea.openAt(q.x, q.y, 1)).sort((a, b) => a.a - b.a)[0]; if (near) this.moveGroup(fleet.map(u => u.id), near.x, near.y, 'amove', 'Box', false, 1)
  }
  private rival() {
    const S = this.s, A = S.ai, D = this.level(), T = S.teams[1], K = rivalOf(S.setup.rival), most = this.most(1); if (Math.floor(S.time / 240) > (A.rounds ?? 0)) { A.rounds = Math.floor(S.time / 240); this.draw(); this.ev.push({ k: 'cleared', n: A.rounds }); if (S.teams[1].cards.length < 14) { const c = Object.keys(CARDS).filter(k => !T.cards.includes(k) && !CARDS[k].now && !CARDS[k].cost); T.cards.push(c[Math.floor(this.rnd() * c.length)]); this.remod(1) } }
    if (S.time < A.t) return; A.t = S.time + 1.3 * D.think; const mind = D.mind; this.fit(); const tc = this.tc(1), k = this.king(1); if (!k) return; const us = S.units.filter(u => u.team === 1), vs = us.filter(u => u.t === 'villager'), army = us.filter(u => u.t !== 'villager' && u.t !== 'king' && u.t !== 'decoy' && u.t !== 'spy' && UNITS[u.t].cls !== 'transport' && !UNITS[u.t].naval), bs = S.blds.filter(b => b.team === 1 && !b.ruin), has = (t: string) => bs.filter(b => b.t === t).length, done = (t: string) => bs.find(b => b.t === t && b.p >= 1)
    if (tc) {
      const want = Math.min(34 + (D.think < 1 ? 5 : 0), 12 + T.tier * 6 + (D.think < 1 ? 4 : 0), Math.round(most * .36)); if (vs.length < want && tc.q.length < 2) this.train(tc.id, 'villager', false, 1); const cap = this.popCap(1), pop = this.pop(1), save = T.tier < 5 && vs.length >= 8 + T.tier * 4 && !!done('barracks') && (T.tier < 2 || !!done('range')) && army.length >= T.tier * 5 * (K.hurry ?? 1) * Math.min(1, D.think) && S.time > T.tier * 210 * D.think * (K.hurry ?? 1)
      if (save) this.tierUp(tc.id, 1); // ore near by, closest first: a mine goes on the first that is free, and other buildings leave room for it
      const rocks = S.nodes.filter(n => (n.k === 'gold' || n.k === 'stone' || n.k === 'iron') && Math.hypot(n.x - tc.x, n.y - tc.y) < 75).sort((a, b) => Math.hypot(a.x - tc.x, a.y - tc.y) - Math.hypot(b.x - tc.x, b.y - tc.y)); let misses = 0; const site = (t: string, r0: number) => { if (has(t) && bs.some(b => b.t === t && b.p < 1)) return false; if (this.locked(t, 1) || !this.can(1, BUILDS[t].cost) || (this.noRoom.get(t) ?? 0) > S.time || misses > 1) return false; const w = vs.filter(v => v.o?.k !== 'build').slice(0, 3).map(v => v.id); if (!w.length) return false; let cx = tc.x, cy = tc.y; const need = BUILDS[t].needs; if (need) { for (const n of rocks) if (n.k === need && !n.busy && this.build(t, n.x, n.y, 0, w, false, 1)) return true; return false } if (t === 'lumber') { const n = this.nearestNode(tc.x, tc.y, 'tree', 60, 1); if (n) { cx = n.x; cy = n.y; r0 = 5 } } if (BUILDS[t].w > 9) r0 += 5; for (let r = r0 + this.rnd() * 3; r < (T.tier > 2 ? 66 : 46); r += 3.5) for (let i = 0; i < 6 + (r / 4 | 0); i++) { const a = this.rnd() * 6.28, x = cx + Math.cos(a) * r, y = cy + Math.sin(a) * r; if (mind >= 1 && Math.abs(Math.hypot(x - tc.x, y - tc.y) - BELT) < BUILDS[t].w / 2 + 3) { const q = Math.abs(Math.atan2(y - tc.y, x - tc.x) - (A.wall?.a ?? Math.atan2(-tc.y, -tc.x))) % 6.283; if (Math.min(q, 6.283 - q) < 1) continue /* room for the wall */ } if (rocks.some(n => !n.busy && Math.abs(n.x - x) < 7 + BUILDS[t].w / 2 && Math.abs(n.y - y) < 7 + BUILDS[t].d / 2)) continue; if (this.place(t, x, y, 0, 1).ok) return !!this.build(t, x, y, 0, w, false, 1) } misses++; this.noRoom.set(t, S.time + 20); return false }
      const plan: [string, boolean][] = [['house', pop + 5 + T.tier > cap && cap < most], ['farm', has('farm') < 1 + T.tier + Math.floor(vs.length / 7)], ['barracks', !has('barracks') && has('farm') > 1], ['lumber', !has('lumber')], ['goldmine', !has('goldmine') && vs.length > 9], ['quarry', !has('quarry') && vs.length > 10], ['platform', has('platform') < 2 && T.tier < 3 && has('barracks') > 0], ['quarters', !has('quarters') && T.tier > 2], ['ironmine', !has('ironmine')], ['range', !has('range')], ['blacksmith', !has('blacksmith')], ['tower', has('tower') < T.tier + K.guard], ['stables', !has('stables')], ['windmill', !has('windmill') || !!S.setup.mills && has('windmill') < 5 && this.drive[1].used + (T.tier > 2 ? 4 : 0) > this.drive[1].made], ['lodge', !has('lodge') && T.tier > 1], ['keep', !has('keep')], ...K.halls.map(([t, n]): [string, boolean] => [t, has(t) < n && army.length > 5 && (n < 2 || has(t) < T.tier)]), ['barracks', D.think <= 1 && T.tier > 1 && T.res.food > 1200 && T.res.wood > 500 && has('barracks') < 3 + (D.think < 1 ? 1 : 0)], ['archertower', has('archertower') < 2 + K.guard], ['siege', !has('siege')], ['market', !has('market')], ['cannontower', has('cannontower') < 2], ['glider', !has('glider') && T.tier > 3], ...this.wishes(tc, bs, vs, army.length, has, pop + 14 > cap && cap < most)]; for (const [t, c] of plan) if (c && (t === 'house' || !save || BUILDS[t].cat === 'economy' && T.res.wood > 400) && (t === 'dock' ? this.harbour(tc, vs) : site(t, 15))) break; this.rampart(tc, bs, vs); this.deals(T, bs)
      // workforce split
      const goal: Record<Res, number> = { food: .5, wood: .30, stone: T.tier > 1 ? .10 : .04, gold: .11, iron: T.tier > 1 ? .12 : 0 }, on: Record<string, number> = {}; for (const g of RES) if (g !== 'food' && T.res[g] > 450 + T.tier * 150) goal[g] = 0; for (const v of vs) if (v.job) on[v.job.r] = (on[v.job.r] ?? 0) + 1
      if (mind >= 1 && T.res.food > 2600) { goal.food = .06; goal.wood += .15; goal.stone += .05 }
      // from Easy up he does not let food rot while wood and iron run out: one farmer at a time changes work
      if (K.likes) for (const [r, c] of Object.entries(WANTS[K.likes] ?? {})) if (T.res[r as Res] < c * 4) goal[r as Res] += .12
      if (D.think < 2 && (T.res.food > 900 + T.tier * 300 || T.res.food > 450 && T.res.wood < 120)) { goal.food = Math.min(goal.food, .2); const v = (on.food ?? 0) > vs.length * (T.res.food > 2600 ? .08 : .25) ? vs.find(q => q.o?.k === 'gather' && q.job?.r === 'food' && !q.car) : undefined; if (v) { v.job = undefined; v.o = null; this.reset(v); on.food-- } }
      for (const v of vs) if (!v.o) { let r: Res = 'wood', q = -9; for (const g of RES) { const s = goal[g] - (on[g] ?? 0) / vs.length; if (s > q) { q = s; r = g } } on[r] = (on[r] ?? 0) + 1; const farm = r === 'food' && bs.find(b => b.t === 'farm' && b.p >= 1 && (this.workers.get(b.id) ?? 0) < 5), m = r !== 'food' && r !== 'wood' && done({ gold: 'goldmine', iron: 'ironmine', stone: 'quarry' }[r]); const id = farm ? farm.id : m ? m.id : ((r === 'food' ? this.nearestNode(tc.x, tc.y, 'beast', 45, 1) : null) ?? this.nearestNode(tc.x, tc.y, r === 'food' || r === 'wood' ? 'tree' : r as NodeKind, 90, 1))?.id; if (id) { this.give(v, { k: 'gather', id }); this.workers.set(id, (this.workers.get(id) ?? 0) + 1) } }
      if (vs.length > 9) for (const v of vs.filter(q => q.job && (q.job.r === 'wood' || goal[q.job.r] === 0)).sort((a, b) => goal[a.job!.r] - goal[b.job!.r]).slice(0, 1)) { const f = bs.find(b => b.t === 'farm' && b.p >= 1 && (this.workers.get(b.id) ?? 0) < 4); if (f && (on.food ?? 0) / vs.length < goal.food) { this.give(v, { k: 'gather', id: f.id }); this.workers.set(f.id, (this.workers.get(f.id) ?? 0) + 1) } }
      for (const b of bs) if (b.p >= 1 && b.hp < b.max * .6 && !vs.some(v => v.o?.id === b.id)) { const v = vs[0]; if (v) this.give(v, { k: 'build', id: b.id }) } { const wall = bs.filter(b => b.p < 1 && isAngled(b.t)); if (wall.length && !vs.some(v => v.o?.k === 'build' && wall.some(b => b.id === v.o!.id))) { const v = vs.find(q => q.o?.k !== 'build'); if (v) this.give(v, { k: 'build', id: wall[0].id }) } } for (const b of bs) if (b.p < 1 && !isAngled(b.t) && !vs.some(v => v.o?.k === 'build' && v.o.id === b.id)) { const v = vs.find(q => q.o?.k !== 'build'); if (v) this.give(v, { k: 'build', id: b.id }) }
      // counter what the player fields
      const foe: Record<string, number> = {}; for (const u of S.units) if (u.team === 0 && this.spots(1, u)) foe[UNITS[u.t].cls] = (foe[UNITS[u.t].cls] ?? 0) + 1; 
      { let n = 0; for (const c in foe) n += foe[c]; A.foe = Math.max((A.foe ?? 0) * .992, S.units.reduce((a, u) => a + (u.team === 0 && UNITS[u.t].dmg > 5 && u.t !== 'king' && this.spots(1, u) ? UNITS[u.t].pop : 0), 0)); if (n > 3) A.know = { ...foe } }
      // each king wants his own mix of soldiers, out of the kinds he can train today
      const have: Record<string, number> = {}; let men = 1; for (const t of [...army.map(u => u.t), ...bs.flatMap(b => b.q.filter(i => i.k === 'unit' && i.t !== 'villager').map(i => i.t))]) { const c = UNITS[t].cls; have[c] = (have[c] ?? 0) + 1; men++ }
      const known = [...new Set(bs.filter(b => b.p >= 1 && b.t !== 'tc').flatMap(b => BUILDS[b.t].trains ?? []))].filter(t => t !== 'spy' && UNITS[t].tier <= T.tier), sum = [...new Set(known.map(t => UNITS[t].cls as string))].reduce((a, c) => a + (K.mix[c] ?? 0), 0) || 1, lack = (t: string) => (K.mix[UNITS[t].cls] ?? 0) / sum - (have[UNITS[t].cls] ?? 0) / men, engines = army.filter(u => UNITS[u.t].engine).length, calm = S.time - (A.hit ?? -99) > 40 && army.length > 7 && T.res.food < 2500, short = known.some(t => (lack(t) > 0 && this.can(1, UNITS[t].cost) || calm && lack(t) > .12) && (!UNITS[t].engine || engines < K.engines))
      const pref = (l: string[]) => l.filter(t => t !== 'scout' && t !== 'spy' && (men < 5 || !short || lack(t) > (T.res.food > 1500 && T.res.wood > 800 ? -.06 : -.04)) && (!UNITS[t].engine || engines < K.engines) && UNITS[t].cls !== 'transport' && UNITS[t].tier <= T.tier && this.can(1, UNITS[t].cost)).sort((a, b) => score(b) - score(a))[0], score = (t: string) => { return UNITS[t].tier + this.rnd() * 3 + lack(t) * 14 + this.answers(t) * (.4 + mind * .55) }
      const early = !!K.hurry && !known.some(t => UNITS[t].cls === K.likes) && S.time - (A.hit ?? -99) > 40 && army.length > 9 && S.time < 900  // he keeps his money for the soldiers he really wants
      if (mind >= 2 && T.tier > 2 && army.length > 11 && T.res.wood > 380 && T.res.gold > 200 && !us.some(u => u.t === 'wagon') && !bs.some(b => b.q.some(i => i.t === 'wagon'))) { const b = done('stables'); if (b && b.q.length < 2) this.train(b.id, 'wagon', false, 1) } // before the riders, or the stables are never free for it
      if (!early && (!save || army.length < 6 + T.tier * 5)) for (const b of bs) if (b.p >= 1 && BUILDS[b.t].trains && b.t !== 'tc' && b.t !== 'dock' && b.q.length < 2) { const t = pref(BUILDS[b.t].trains!); if (t) this.train(b.id, t, false, 1) } this.study(bs, have, men, save); this.helpers(bs, us, army.length); for (const b of bs) if (b.t !== 'dock' && (b.rx === undefined || b.t === 'barracks')) { /* ships wait at the harbour, not beside the hall on dry land */ b.rx = tc.x - 12; b.ry = tc.y - 14 }
    }
    // the rival king takes cover when soldiers come close, and steps out once it is quiet
    { let close = false; this.around(k.x, k.y, 19, u => { if (u.team === 0 && UNITS[u.t].dmg > 5) close = true }); if (k.in) { if (!close && k.hp > k.max * .95) { this.alight(k); k.o = null } else if (close) this.carriage(k) } else if ((close || k.hp < k.max * .5) && k.o?.k !== 'enter') { if (!this.shelter([k.id], 1) && !(mind >= 2 && this.carriage(k)) && !k.o) this.flee(1) }
      if (!tc && !k.in) { const X = S.teams[1]; if (!close && !k.o && !k.cov) this.flee(1); if (close && k.o?.k !== 'enter' && (X.purse ?? 0) >= PURSE.hall + PURSE.guards) this.hire(1); if (!close && X.exile! > 50 / D.think) this.found(1) } else if (tc && tc.p < 1 && !k.in && !k.o && !close && Math.hypot(k.x - tc.x, k.y - tc.y) > 14) this.give(k, { k: 'move', x: tc.x, y: tc.y - 8 }) }
    // one soldier walks the dark parts of the map until the player's town has been found
    { let sc = S.units.find(u => u.id === A.scout); if (!sc && army.length > 2 && !S.blds.some(b => b.team === 0 && b.t === 'tc' && this.known(b.x, b.y, 1))) { sc = army.filter(u => !UNITS[u.t].engine).sort((a, b) => UNITS[b.t].speed - UNITS[a.t].speed)[0]; A.scout = sc?.id } if (sc && !sc.o && !sc.tg) { if (S.blds.some(b => b.team === 0 && b.t === 'tc' && this.known(b.x, b.y, 1))) { this.moveGroup([sc.id], (tc ?? k).x, (tc ?? k).y - 12, 'move', 'Box', false, 1); A.scout = undefined } else { const q = this.unknown(tc ?? k); this.moveGroup([sc.id], q.x, q.y, 'move', 'Box', false, 1) } } }
    if (tc) this.burrow(tc, bs, vs, army.length)
    this.voyage(us); this.voyage(us, 'cart'); if (mind >= 2) { this.lurk(us); this.peek(tc ?? k, bs) }
    if (mind >= 2) this.caution(army, tc ?? k)
    if (S.setup.forts && army.length > 9 && S.tick % 80 < 20) { const f = S.blds.filter(q => q.t === 'fort' && q.ruin && this.known(q.x, q.y, 1)).sort((a, b) => Math.hypot(a.x - k.x, a.y - k.y) - Math.hypot(b.x - k.x, b.y - k.y))[0], mine = S.blds.filter(q => q.t === 'fort' && !q.ruin && q.team === 1).length; if (f && mine < 2 && !army.some(u => u.o?.k === 'enter' && u.o.id === f.id)) for (const u of army.filter(q => !q.o && !q.tg && !q.in && !UNITS[q.t].engine && q.id !== A.scout && this.canEnter(q, f.id)).sort((a, b) => +(UNITS[b.t].cls === 'ranged') - +(UNITS[a.t].cls === 'ranged')).slice(0, 4)) this.give(u, { k: 'enter', id: f.id }) }
    if ((S.setup.finds || S.setup.forts) && army.length > 4 && !army.some(u => u.id === A.finder && u.o)) { const n = S.nodes.filter(q => q.k === 'find' && q.v !== 'well' && this.known(q.x, q.y, 1)).sort((a, b) => Math.hypot(a.x - k.x, a.y - k.y) - Math.hypot(b.x - k.x, b.y - k.y))[0], u = n && army.find(q => !q.o && !q.tg && !q.in && !UNITS[q.t].engine && q.id !== A.scout); if (n && u) { A.finder = u.id; this.give(u, { k: 'move', x: n.x, y: n.y }) } }
    if (S.setup.mode === 'King Hunt') { // a decoy stands by the hall while the real King goes into hiding
      const two = us.find(u => u.t === 'decoy'); if (tc && !two && T.tier > 1 && D.think < 2 && T.res.gold > 260) this.train(tc.id, 'decoy', false, 1); if (two && tc && !two.o && Math.hypot(two.x - tc.x, two.y - tc.y) > 20) this.give(two, { k: 'move', x: tc.x + 4, y: tc.y - 10 }); if (two && tc && !k.in && !k.cov && !k.o && k.bound === undefined && Math.hypot(k.x - tc.x, k.y - tc.y) < 22) this.flee(1)
      const mine = k.bound !== undefined, his = this.king(0), g = mine ? k : his?.bound === 1 ? his : null
      // win the King back with everybody, or walk with the prisoner
      if (g) { for (const u of army) if (!u.in && !u.tg && Math.hypot(u.x - g.x, u.y - g.y) > (mine ? 5 : 9) && (mine || Math.hypot(u.x - g.x, u.y - g.y) < 90)) this.give(u, { k: 'amove', x: g.x + (this.rnd() - .5) * 5, y: g.y + (this.rnd() - .5) * 5 }); return }
    }
    // defend, then attack
    let threat: Unit | null = null; for (const u of S.units) if (u.team === 0 && u.t !== 'villager' && !u.in && this.spots(1, u) && bs.some(b => Math.hypot(b.x - u.x, b.y - u.y) < 20)) { threat = u; break } if (S.setup.brave && !k.in) { const up = !!threat && k.hp > k.max * .7 && army.filter(u => Math.hypot(u.x - k.x, u.y - k.y) < BANNER).length > 4; if (up !== !!k.banner) this.banner(1, up) } if (threat) { A.hit = S.time; const q = threat as Unit; for (const u of army) if (!u.in && !u.tg && Math.hypot(u.x - q.x, u.y - q.y) < 75 && u.o?.k !== 'attack') this.give(u, { k: 'amove', x: q.x, y: q.y, g: 9e5 + (S.tick / 60 | 0) }); return }
    const home = army.filter(u => u.id !== A.scout && !u.in && (!u.o || u.o.k !== 'amove' && u.o.k !== 'enter')); const strong = mind < 3 || S.time - A.last > 330 || home.reduce((a, u) => a + UNITS[u.t].pop, 0) >= (A.foe ?? 0) * .85, need = Math.min(A.thr * K.army * (D.think < 1 ? 1.3 : D.think > 2 ? .8 : 1), 80), full = this.pop(1) >= most - 8 && home.length > 11, angry = !!K.back && !!A.hit && S.time - A.hit < 45 && home.length >= Math.max(6, need * .5)
    if (S.setup.mode === 'Castle Siege' && this.holder() === 1) { for (const u of home) if (tc && Math.hypot(u.x - tc.x, u.y - tc.y) > 30) this.give(u, { k: 'move', x: tc.x + (this.rnd() - .5) * 20, y: tc.y - 12 - this.rnd() * 6 }); return } // he stays behind his walls
    if (S.time >= (S.setup.prep ?? 0) * 60 && (angry || (home.length >= need && strong || full) && (full || S.time > (K.first ?? 0) * 60 * Math.min(1.3, D.think)) && S.time - A.last > 65 * D.think ** 1.4 * K.wait)) { A.hit = undefined; const pk = this.king(0), pb = S.blds.filter(b => b.team === 0 && !b.ruin && this.aware(b, 1)); const far = pb.filter(b => S.setup.mills && (BUILDS[b.t].mill ?? 0) > 0 || b.node || b.t === 'lumber' || b.t === 'farm'), raid = this.rnd() < K.raid && far.length ? far[Math.floor(this.rnd() * far.length)] : null, tr = S.teams[0].trail, warm = !this.tc(0) && (!!pk && this.spots(1, pk) || !!tr && S.time - tr.t < 45), seat = pb.find(b => b.t === 'tc') ?? (warm ? this.hunt(tc ?? k, 1) : pb[0]), aim = raid ?? seat ?? this.hunt(tc ?? k, 1); if (aim) { const under = this.raiders(home, aim), over = mind >= 2 ? this.embark(home.filter(u => !under.includes(u)), aim) : [], ride = mind >= 2 ? this.embark(home.filter(u => !under.includes(u) && !over.includes(u)), aim, 'cart') : [], main = home.filter(u => !under.includes(u) && !over.includes(u) && !ride.includes(u)).map(u => u.id), side = mind >= 3 && !warm ? this.weakSide(aim, home[0]) : null; if (side) this.moveGroup(main, side[0], side[1], 'amove', 'Box', false, 1); this.moveGroup(main, aim.x, aim.y - 6, 'amove', 'Box', !!side, 1); this.sail(us, aim); A.last = S.time; A.thr = Math.min(50, A.thr + 4); if (this.visible(home[0].x, home[0].y)) this.ev.push({ k: 'msg', s: 'Enemy army sighted' }) } }
    // an army that found nobody where he guessed does not stand about: it takes what he knows of, or searches on. A few stragglers walk home
    if (tc && D.think < 2) { const lost = army.filter(u => !u.o && !u.tg && !u.in && !u.hold && u.id !== A.scout && Math.hypot(u.x - tc.x, u.y - tc.y) > 70); if (lost.length > 3) { const l = lost[0], b = S.blds.filter(q => q.team === 0 && !q.ruin && !isWall(q.t) && this.aware(q, 1)).sort((x, y) => Math.hypot(x.x - l.x, x.y - l.y) - Math.hypot(y.x - l.x, y.y - l.y))[0], q = b ?? this.hunt(l, 1); this.moveGroup(lost.map(u => u.id), q.x, b ? q.y - 4 : q.y, 'amove', 'Box', false, 1) } else for (const u of lost) this.give(u, { k: 'move', x: tc.x + (this.rnd() - .5) * 16, y: tc.y - 12 - this.rnd() * 6 }) }
    if (!tc) for (const u of army) if (!u.o && !u.tg) { const q = this.hunt(u, 1); this.give(u, { k: 'amove', x: q.x, y: q.y }) }
  }
}
/** What each king's favourite soldiers mostly cost, so his villagers bring in enough of it. */
const WANTS: Record<string, Cost> = { ranged: { wood: 60, iron: 20 }, cavalry: { gold: 40, iron: 40, food: 100 }, infantry: { food: 80, iron: 30 }, pike: { wood: 35, food: 60 }, siege: { wood: 160, iron: 90, gold: 60 } }
const pt = (x: number, y: number): Rect => ({ x0: x, y0: y, x1: x, y1: y })
/** Buildings a secret passage can start from, and how far sappers can dig in metres. */
/** What a win over the enemy King is worth: killing him is easiest and pays least. */
export type End_ = 'killed' | 'taken' | 'home'
export const XP: Record<End_, number> = { killed: 100, taken: 200, home: 400 }
/** Minutes a castle must hold out. */
export const SIEGE = 20
/** Heroes: how near soldiers must be, how long an ability works, how long until the next, and seconds until a fallen general is back. */
export const HERO = { r: 16, time: 10, wait: 60, back: 150, dmg: .2, speed: .25, shield: .35 }
export const BANNER = 18
/** Square metres of water the computer wants before it builds warships. */
export const FLEET = 6000
/** Survival: how strong a wave must be before each kind of ship joins it, and how far from the town they may land. */
export const SHIPS = { boat: 4, galley: 8, fire: 9, ketch: 14 }, LANDING = 115
/** Seconds a footprint stays. */
export const CLUE = 150
export interface Mark { u: number; x: number; y: number; a: number; t: number; team: number }
export const BURROWS = ['tunnel', 'keep', 'hillcastle'], DIG = 200
export const turn = (a: number, b: number, k: number) => { let d = (b - a) % (Math.PI * 2); if (d > Math.PI) d -= Math.PI * 2; if (d < -Math.PI) d += Math.PI * 2; return a + d * k }
/** Slot offsets (forward, sideways) for a formation. */
export function slots(rs: number[], form: string): [number, number][] {
  const n = rs.length, gap = Math.max(1.25, Math.max(...rs) * 2.1) * (form === 'Loose' ? 2 : 1), cols = form === 'Line' ? Math.min(n, 16) : form === 'Column' ? Math.min(3, n) : Math.ceil(Math.sqrt(n * 1.7)), out: [number, number][] = []
  if (form === 'Wedge') { let row = 0, i = 0; while (i < n) { for (let k = 0; k <= row * 2 && i < n; k++, i++) out.push([-row * gap, (k - row) * gap]); row++ } }
  else for (let i = 0; i < n; i++) { const r = Math.floor(i / cols), c = i % cols, m = Math.min(cols, n - r * cols); out.push([-r * gap, (c - (m - 1) / 2) * gap]) }
  const ox = out.reduce((a, q) => a + q[0], 0) / n; return out.map(([a, b]) => [a - ox, b])
}
