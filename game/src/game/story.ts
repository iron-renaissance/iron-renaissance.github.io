/** Story missions. A mission is data plus small rules of the form "when this, do that". Everything that must survive a save lives in `World.s.story`. */
import { DT, uvToXY } from './sim.ts'
import type { Building, Node, Unit, World } from './sim.ts'
import { burningTown } from './missions/1-burning-town.ts'

export interface Goal { id: string; text: string; done?: boolean; failed?: boolean; /** An extra goal: nice to have. */ extra?: boolean; /** Shown behind the text, for example "40%". */ note?: string }
export interface StoryState {
  id: number; goals: Goal[]; /** When each rule fired last. */ fired: Record<string, number>; groups: Record<string, number[]>; mem: Record<string, number>; said: { who: string; text: string; t: number }[]; hints: number
  clock?: { label: string; end: number }; /** Bronze, silver, gold. */ medals?: [boolean, boolean, boolean]; /** Smoke hides everybody inside it. */ smoke?: { x: number; y: number; until: number }
  /** The mission has a town to build. Without one the build list, the treasury and the purse are put away. */ town: boolean; night: boolean; /** Groups that carry torches. */ torch: string[]; /** The place the main goal talks about. */ mark?: { x: number; y: number }
}
export interface Rule { id: string; when: (g: Stage) => boolean; do: (g: Stage) => void; /** Seconds until it may fire again. Without it a rule fires once. */ again?: number }
export interface Mission {
  id: number; name: string; map: string; place: string; brief: string; goal: string; clock: string; medals: [string, string, string]; hints: string[]; night: boolean; town: boolean
  begin: (g: Stage) => void; rules: Rule[]; tick: (g: Stage) => void; /** Why the mission was lost, in one sentence. */ killed: string; taken: string
  /** Which medals a victory earns. */ medal: (g: Stage) => [boolean, boolean, boolean]; page: { name: string; text: string }; end: string
}
export const MISSIONS: Record<number, Mission> = { 1: burningTown }
/** The whole chapter, for the story map. */
export const CHAPTER: { id: number; name: string; land: string; map: string; /** Where its pin stands on the painted map, in percent. */ pin: [number, number] }[] = [
  { id: 1, name: 'The Burning Town', land: 'Arno', map: 'Arno Valley', pin: [28.5, 46] }, { id: 2, name: 'Three Horns', land: 'Norhald', map: 'Stone Pass', pin: [42, 14.5] }, { id: 3, name: 'The Price of Paper', land: 'Zahran', map: 'Serpent Canyon', pin: [68, 53] }, { id: 4, name: 'The King Who Was Not There', land: 'Astravale', map: 'Twin Lakes', pin: [50.8, 63] },
  { id: 5, name: 'The Phoenix Gate', land: 'Valmora', map: 'Highcrown Vales', pin: [64.5, 25] }, { id: 6, name: 'Dragon Fire', land: 'Jinhai', map: 'Storm Coast', pin: [65.5, 80] }, { id: 7, name: 'The Feast', land: 'Solmere', map: 'Four Rivers', pin: [27, 77] }, { id: 8, name: 'The Iron Ox', land: 'Arno', map: 'Arno Valley', pin: [17, 42] }]
/** Story levels: how long the clock runs, and how many enemies come. */
export const LEVELS: Record<string, { time: number; foes: number }> = { Easy: { time: 1.3, foes: .7 }, Normal: { time: 1, foes: 1 }, Hard: { time: .85, foes: 1.3 } }
export const SMOKE = { r: 10, time: 12 }
const EVERY = 10

/** What a mission may do to the battle. Places are given in map coordinates (u, v), the ones on the mission pages. */
export class Stage {
  W: World; m: Mission
  constructor(W: World) { this.W = W; this.m = MISSIONS[W.s.story!.id] }
  get s() { return this.W.s.story! } get mem() { return this.s.mem } get time() { return this.W.s.time }
  get level() { return LEVELS[this.W.s.setup.difficulty] ?? LEVELS.Normal } get king() { return this.W.king(0) }
  /** Seconds between two looks at the rules. */ readonly dt = DT * EVERY

  // -------------------------------------------------------- setting up
  static fresh(id: number): StoryState { const m = MISSIONS[id]; return { id, goals: [], fired: {}, groups: {}, mem: {}, said: [], hints: 0, town: m.town, night: m.night, torch: [] } }
  count(n: number) { return Math.max(1, Math.round(n * this.level.foes)) }
  /** People of one group, standing together. */
  people(group: string, team: number, t: string, n: number, u: number, v: number): Unit[] {
    const [x, y] = uvToXY(u, v), out: Unit[] = [], side = Math.ceil(Math.sqrt(n)), gap = t === 'lightcav' ? 2.2 : 1.6; for (let i = 0; i < n; i++) { const o = this.W.addUnit(t, team, x + (i % side - (side - 1) / 2) * gap, y + (Math.floor(i / side) - (side - 1) / 2) * gap); out.push(o) } (this.s.groups[group] ??= []).push(...out.map(o => o.id)); return out
  }
  /** Part of the scenery: it cannot be hurt, used or pulled down. `health` below a half sets it on fire. */
  scenery(t: string, team: number, u: number, v: number, health = 1): Building { const [x, y] = uvToXY(u, v), b = this.W.addBuilding(t, Math.round(x), Math.round(y), 0, team, 1); this.W.fell(b); b.still = true; b.hp = b.max * health; return b }
  /** A wood thick enough to hide in. */
  wood(u: number, v: number, r: number, kinds = ['t_oak1', 't_beech1', 't_oak3', 't_beech3', 't_oak2', 't_oak_large1', 't_beech0', 't_oak0']) {
    const [cx, cy] = uvToXY(u, v), W = this.W; for (let j = -r; j <= r; j += 2.7) for (let i = -r; i <= r; i += 2.7) { if (i * i + j * j > r * r) continue; const x = cx + i + (W.rnd() - .5) * 1.5, y = cy + j + (W.rnd() - .5) * 1.5; if (!W.grid.openAt(x, y, 0) || W.s.nodes.some((n: Node) => n.k !== 'beast' && Math.hypot(n.x - x, n.y - y) < 1.7)) continue; const k = kinds[Math.floor(W.rnd() * kinds.length)]; W.addNode('tree', k, x, y, k.startsWith('t_oak_large') ? 220 : 130) }
  }

  // -------------------------------------------------------- looking
  group(name: string): Unit[] { return (this.s.groups[name] ?? []).map(i => this.W.uid.get(i)).filter((q): q is Unit => !!q) }
  far(a: { x: number; y: number }, u: number, v: number) { const [x, y] = uvToXY(u, v); return Math.hypot(a.x - x, a.y - y) }
  gap(a: { x: number; y: number }, b: { x: number; y: number }) { return Math.hypot(a.x - b.x, a.y - b.y) }
  uv(a: { x: number; y: number }): [number, number] { return [(a.x + a.y) * Math.SQRT1_2, (a.y - a.x) * Math.SQRT1_2] }
  /** Fighting people of one side near a place, the King not counted. */
  near(team: number, u: number, v: number, r: number) { return this.W.s.units.filter(q => q.team === team && q.t !== 'king' && !q.in && !q.still && this.far(q, u, v) < r) }
  /** Torches that somebody of the player can see from afar, even when the rider himself is not visible. */
  torches(): [number, number, number][] { if (!this.s.night) return []; const mine = this.W.s.units.filter(q => !q.team && !q.still), out: [number, number, number][] = []; for (const g of this.s.torch) for (const q of this.group(g)) if (this.W.spots(0, q) || mine.some(o => this.gap(o, q) < 85)) out.push([q.x, q.y, q.id]); return out }
  left() { return this.s.clock ? this.s.clock.end - this.time : 1e9 }
  /** Somebody of this group fought in the last few seconds. */
  fighting(name: string, within = 3) { return this.group(name).find(q => this.time - (q.loud ?? -99) < within) }

  // -------------------------------------------------------- doing
  say(who: string, text: string) { this.s.said.push({ who, text, t: this.time }); this.W.ev.push({ k: 'say', t: who, s: text }) }
  goal(id: string, text: string, extra = false) { if (!this.s.goals.some(q => q.id === id)) { this.s.goals.push({ id, text, extra: extra || undefined }); if (this.time > 1) this.W.ev.push({ k: 'goal', s: text }) } }
  note(id: string, note?: string) { const q = this.s.goals.find(q => q.id === id); if (q) q.note = note }
  done(id: string) { const q = this.s.goals.find(q => q.id === id); if (q && !q.done) { q.done = true; q.note = undefined; this.W.ev.push({ k: 'goaldone', s: q.text }) } }
  clock(label: string, seconds: number) { this.s.clock = { label, end: this.time + seconds * this.level.time } }
  mark(u: number, v: number) { const [x, y] = uvToXY(u, v); this.s.mark = { x, y } }
  send(us: Unit[], x: number, y: number, k: 'move' | 'amove' | 'guard' = 'amove') { if (us.length) this.W.moveGroup(us.map(q => q.id), x, y, k, 'Loose', false, 1) }
  sendTo(us: Unit[], u: number, v: number, k: 'move' | 'amove' | 'guard' = 'amove') { this.send(us, ...uvToXY(u, v), k) }
  checkpoint() { this.W.ev.push({ k: 'checkpoint' }) }
  win() { const S = this.W.s; if (S.over) return; for (const q of this.s.goals) if (!q.extra) q.done = true; this.s.medals = this.m.medal(this); S.over = { win: true, why: this.m.end }; this.W.ev.push({ k: 'over' }) }

  /** Called on every step of the battle; looks at the rules twice a second. */
  step() {
    const S = this.W.s, s = this.s; if (S.over || S.tick % EVERY) return; if (s.smoke && s.smoke.until < S.time) s.smoke = undefined
    this.m.tick(this); if (S.over) return
    for (const r of this.m.rules) { const last = s.fired[r.id]; if (last !== undefined && (r.again === undefined || S.time - last < r.again)) continue; if (!r.when(this)) continue; s.fired[r.id] = S.time; r.do(this); if (S.over) return }
  }
}
