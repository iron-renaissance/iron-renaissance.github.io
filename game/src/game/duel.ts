/** Two players, one battle. Both computers run the same rules and send each other only their orders. Time is cut into short turns; a turn runs once both sides' orders for it are here, so both battles stay the same to the last soldier. */
import { BUILDS } from './data.ts'
import type { World } from './sim.ts'
export const TICKS = 4, AHEAD = 3, CHECK = 25
export type Cmd = [string, ...unknown[]]
interface Turn { t: number; c: Cmd[]; /** Fingerprint of the battle, now and then. */ h?: [number, number] }
/** The orders a player may give. The numbers say where a list of people (l) or one thing (i) of his own stands; anything not his is left out. */
export const RULES: Record<string, { l?: number; i?: number; team: number }> = {
  order: { l: 0, team: 3 }, moveGroup: { l: 0, team: 6 }, guard: { l: 0, team: 6 }, stop: { l: 0, team: 1 }, holdPos: { l: 0, team: 1 }, retreat: { l: 0, team: 1 }, shelter: { l: 0, team: 1 }, build: { l: 4, team: 6 }, demolish: { i: 0, team: 1 }, dig: { i: 0, team: 3 }, slip: { i: 0, team: 1 }, train: { i: 0, team: 3 }, research: { i: 0, team: 2 }, tierUp: { i: 0, team: 1 }, cancel: { i: 0, team: 2 }, rally: { i: 0, team: 4 }, unload: { i: 0, team: 1 }, trade: { team: 2 }, choose: { team: 1 }, launchGlider: { team: 2 }, hire: { team: 0 }, found: { team: 0 }, flee: { team: 0 }, lead: { team: 1 }, disguise: { l: 0, team: 1 }, banner: { team: 0 },
}
const plain = (v: unknown): boolean => v === undefined || v === null || typeof v === 'boolean' || typeof v === 'number' && Number.isFinite(v) && Math.abs(v) < 1e9 || typeof v === 'string' && v.length < 40 || Array.isArray(v) && v.length < 600 && v.every(plain) || typeof v === 'object' && Object.values(v!).every(plain)
/** Carries out one order for one side. What it returns is only for that player's own screen. */
export function obey(W: World, team: number, cmd: Cmd): unknown {
  const [name, ...a] = cmd, r = Object.hasOwn(RULES, String(name)) ? RULES[name] : undefined; if (!r || !a.every(plain) || W.s.over) return undefined; const own = (i: unknown) => typeof i === 'number' && (W.uid.get(i) ?? W.bid.get(i))?.team === team
  if (r.l !== undefined) { if (!Array.isArray(a[r.l])) return undefined; a[r.l] = (a[r.l] as unknown[]).filter(own) } if (r.i !== undefined && !own(a[r.i])) return undefined
  if (name === 'train' && !BUILDS[W.bid.get(a[0] as number)!.t].trains?.includes(a[1] as string) || name === 'research' && !BUILDS[W.bid.get(a[0] as number)!.t].research?.includes(a[1] as string)) return undefined
  const args = Array.from({ length: r.team }, (_, i) => a[i] ?? undefined); args.push(team); if (name === 'moveGroup') args.push(a[7] ?? undefined); return (W as unknown as Record<string, (...q: unknown[]) => unknown>)[name](...args)
}
/** A short fingerprint: the same number on both computers as long as the battles are the same. */
export function print(W: World) {
  let h = 2166136261; const f = new Float64Array(1), w = new Uint32Array(f.buffer), add = (n: number) => { f[0] = n; h = Math.imul(h ^ w[0], 16777619); h = Math.imul(h ^ w[1], 16777619) }, S = W.s; add(S.tick); add(S.rng); add(S.nid)
  for (const u of S.units) { add(u.id); add(u.x); add(u.y); add(u.hp) } for (const b of S.blds) { add(b.id); add(b.hp); add(b.p) } for (const t of S.teams) for (const k in t.res) add(t.res[k as 'food']); return h >>> 0
}
export class Duel {
  /** True while the rules run, so that orders given inside them are carried out at once. */ live = false; turn = 0; private due: Cmd[] = []; private mine = new Map<number, Turn>(); private his = new Map<number, Turn>(); private marks = new Map<number, number>(); private left = 0; /** Set when the two battles are no longer the same. */ split = -1; private seen: [number, number][] = []
  private W: World; me: number; private send: (d: unknown) => void
  constructor(W: World, me: number, send: (d: unknown) => void) { this.W = W; this.me = me; this.send = send; for (let t = 0; t < AHEAD; t++) { this.mine.set(t, { t, c: [] }); this.his.set(t, { t, c: [] }) } }
  give(...c: Cmd) { this.due.push(c) }
  take(d: unknown) { const q = d as Turn; if (!q || !Number.isInteger(q.t) || !Array.isArray(q.c) || q.c.length > 400 || this.his.has(q.t) || q.t < this.turn || q.t > this.turn + 60) return; this.his.set(q.t, q); if (Array.isArray(q.h)) this.seen.push(q.h) }
  /** Whether the friend's orders for the next turn are still on their way. */
  get waiting() { return !this.left && !this.his.has(this.turn) }
  /** One step of the battle, or false while waiting for the friend. The second player's battle is turned the right way round for it. */
  step() { if (this.split >= 0 || this.waiting) return false; if (this.me) this.W.swap(); this.live = true; try { return this.run() } finally { this.live = false; if (this.me) this.W.swap() } }
  private run() {
    const W = this.W; if (this.split >= 0) return false
    if (!this.left) {
      const a = this.mine.get(this.turn), b = this.his.get(this.turn); if (!a || !b) return false
      if (this.turn % CHECK === 0) this.marks.set(this.turn, print(W)); this.seen = this.seen.filter(([t, h]) => { const m = this.marks.get(t); if (m === undefined) return t > this.turn; if (m !== h) this.split = t; return false }); if (this.split >= 0) return false
      for (const team of [0, 1]) for (const c of (team === this.me ? a : b).c) if (Array.isArray(c)) try { obey(W, team, c) } catch (e) { console.error('order', c[0], e) }
      const t = this.turn + AHEAD, next: Turn = { t, c: this.due }; if (this.turn % CHECK === 0) next.h = [this.turn, this.marks.get(this.turn)!]; this.due = []; const sent = JSON.parse(JSON.stringify(next)) as Turn; this.mine.set(t, sent); this.send(sent)
      this.mine.delete(this.turn); this.his.delete(this.turn); this.marks.delete(this.turn - CHECK * 8); this.turn++; this.left = TICKS
    }
    this.left--; W.step(); return true
  }
}
