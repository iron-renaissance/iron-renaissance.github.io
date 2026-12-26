/** Meeting a friend: a room with a code, both kingdoms, then the same battle on both computers. */
import { Duel, RULES, type Cmd } from './duel.ts'
import { Link, type LinkState } from './link.ts'
import { BUILDS, MAPS, SUPPLY, TECHS, TIER_COST, UNITS } from './data.ts'
import { KINGDOMS } from './rivals.ts'
import { PURSE, type Setup, type World } from './sim.ts'

/** The relay on the internet. Empty: no Friend button in the game. For trying things out on this computer: /?relay=http://127.0.0.1:5420 */
const HOME = 'https://iron-renaissance-relay.iron-renaissance.workers.dev', asked = new URLSearchParams(location.search).get('relay') ?? ''
export const RELAY = /^http:\/\/127\.0\.0\.1:\d+$/.test(asked) ? asked : HOME
export const CODE = /^[A-HJKMNP-Z2-9]{6}$/
const LETTERS = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789', random = (n: number, from: string) => [...crypto.getRandomValues(new Uint8Array(n))].map(b => from[b % from.length]).join('')
/** Both must run the same build, or the battles would drift apart. */
const BUILD = import.meta.url.split('/').pop()!.split('?')[0]
type Note = { k: 'hi'; v: string; me: string } | { k: 'go'; setup: Setup } | { k: 'ready' } | { k: 'bye' }

/** What the other computer sends is never trusted: only known words and sensible numbers get through. */
export function clean(q: Partial<Setup>): Setup | null {
  if (!q || typeof q !== 'object' || !Object.hasOwn(MAPS, String(q.map)) || !Object.hasOwn(SUPPLY, String(q.supply)) || !Object.hasOwn(KINGDOMS, String(q.me)) || !Object.hasOwn(KINGDOMS, String(q.rival)) || !Number.isInteger(q.seed)) return null
  const n = (v: unknown, lo: number, hi: number, or: number) => Number.isInteger(v) && (v as number) >= lo && (v as number) <= hi ? v as number : or, f = (v: unknown) => v === true
  return { friend: true, mode: 'Conquest', map: q.map!, difficulty: 'Normal', supply: q.supply!, seed: q.seed!, prep: n(q.prep, 0, 20, 0), me: q.me, rival: q.rival, town: n(q.town, 1, 3, 1), band: n(q.band, 0, 40, 0), limit: n(q.limit, 50, 400, 200), open: f(q.open), powers: f(q.powers), mills: f(q.mills), fresh: f(q.fresh), brave: f(q.brave), clues: f(q.clues), finds: f(q.finds), forts: f(q.forts), weather: f(q.weather), heroes: f(q.heroes), spies: f(q.spies) }
}

export class Meet {
  code: string; link: Link; his = ''; trouble = ''; duel: Duel | null = null; gone = false; private ready = false; private mine = false; private hello = false; private world: World | null = null
  /** Something on the page changed. */ onchange: () => void = () => {}; /** Both are here and the host has begun. */ onstart: (s: Setup) => void = () => {}; onduel: () => void = () => {}; ongone: () => void = () => {}; onnote: () => void = () => {}
  host: boolean; me: string
  constructor(me: string, code = '') { this.me = me; this.host = !code; this.code = code || random(6, LETTERS); this.link = new Link(RELAY, this.code, random(24, 'abcdefghijkmnpqrstuvwxyz23456789')); this.link.onstate = s => this.state(s); this.link.onnote = d => this.note(d as Note) }
  private say(n: Note) { this.link.send(n) }
  private state(s: LinkState) {
    if (s === 'full') this.stop('Two players are already in that room.'); if (s === 'waiting' && !this.host && this.link.seat === 0) this.stop('Nobody is in that room. Check the code.')
    if (s === 'on' && !this.hello) { this.hello = true; this.say({ k: 'hi', v: BUILD, me: this.me }) } this.onchange()
  }
  private stop(why: string) { this.trouble = why; this.link.close(); this.onchange() }
  private note(d: Note) {
    if (!d || typeof d !== 'object') return; if (!('k' in d)) { this.duel?.take(d); this.onnote(); return }
    if (d.k === 'hi') { if (d.v !== BUILD) { this.stop('You two have different versions of the game. Both refresh the page and try again.'); return } this.his = Object.hasOwn(KINGDOMS, String(d.me)) ? d.me : 'sun'; this.onchange() }
    if (d.k === 'go' && !this.host && !this.mine) { const s = clean(d.setup); if (s) { this.mine = true; this.onstart(s) } else this.stop('The battle could not be read.') }
    if (d.k === 'ready') { this.ready = true; this.begin() } if (d.k === 'bye') { this.gone = true; if (this.duel) this.ongone(); else this.stop('Your friend has left.') }
  }
  /** Only the one who made the room can begin. */
  go(s: Setup) { const q = clean({ ...s, me: this.me, rival: this.his }); if (!q || !this.host || !this.his || this.mine) return; this.mine = true; this.say({ k: 'go', setup: q }); this.onstart(q) }
  /** The battle is loaded here. It starts when it is loaded there too. */
  loaded(W: World) { this.world = W; this.say({ k: 'ready' }); this.begin() }
  private begin() { if (!this.ready || !this.world || this.duel) return; this.duel = new Duel(this.world, this.link.seat, d => this.link.send(d)); this.onduel() }
  leave() { if (!this.gone) this.say({ k: 'bye' }); setTimeout(() => this.link.close(), 1500) }
}

/** The screen keeps asking the battle to do things, as it always did. With a friend those wishes travel first and are carried out on both computers in the same turn. What comes back at once is a good guess for the message on the screen. */
export function together(W: World, D: () => Duel | null) {
  const any = W as unknown as Record<string, (...a: unknown[]) => unknown>, poor = (c: Partial<Record<string, number>>) => W.can(0, c) ? '' : 'Not enough resources'
  const guess: Record<string, (...a: never[]) => unknown> = {
    train: (id: number, t: string) => { const u = UNITS[t]; return t === 'decoy' && W.s.units.some(q => q.t === t && !q.team) ? 'You already have a decoy King' : W.s.teams[0].tier < u.tier ? `Unlocks at level ${u.tier}` : W.bid.get(id) ? poor(u.cost) : '' },
    research: (_: number, t: string) => W.tech(0, t) >= TECHS[t].levels ? 'Fully researched' : W.s.blds.some(b => !b.team && b.q.some(i => i.t === t)) ? 'Already in progress' : poor(W.techCost(t, 0)), tierUp: (id: number) => W.bid.get(id)?.q.some(i => i.k === 'tier') ? 'Already in progress' : W.s.teams[0].tier >= 5 ? 'Highest level reached' : poor(TIER_COST[W.s.teams[0].tier]),
    build: (t: string, x: number, y: number, rot: number) => !W.locked(t, 0) && W.can(0, BUILDS[t].cost) && W.place(t, x, y, rot, 0).ok ? { id: 0 } : null, trade: (r: 'wood', buy: boolean) => buy ? W.s.teams[0].res.gold < Math.round(115 * W.s.px[r]) ? 'Not enough gold' : '' : W.s.teams[0].res[r] < 100 ? `Not enough ${r}` : '',
    retreat: (l: number[]) => l.some(i => { const u = W.uid.get(i); return u && !u.team && u.t !== 'villager' && !u.in }) ? W.tc(0) ? 'hall' : 'king' : '', guard: (l: number[]) => l.filter(i => { const u = W.uid.get(i); return u && !u.team && u.t !== 'villager' && UNITS[u.t].dmg > 0 }).length, shelter: (l: number[]) => l.length, slip: (id: number) => W.aboard(id).length, unload: () => true, flee: () => true, banner: () => true,
    hire: () => (W.s.teams[0].purse ?? 0) < PURSE.guards ? `The royal purse needs ${PURSE.guards} gold` : '', found: () => '', dig: () => '', lead: (k: 'charge') => W.ready(k, 0) === 0, disguise: () => '', launchGlider: () => W.s.blds.some(b => b.t === 'glider' && !b.team && b.p >= 1 && !b.ruin) && !(W.s.glide && !W.s.glide.team && W.s.time < W.s.glide.cd),
  }
  for (const k of Object.keys(RULES)) { const real = any[k].bind(W); any[k] = (...a: unknown[]) => { const d = D(); if (d?.live) return real(...a); if (!d || W.s.over) return undefined; d.give(k, ...a as unknown as [Cmd]); return (guess[k] as ((...q: unknown[]) => unknown) | undefined)?.(...a) } }
}
