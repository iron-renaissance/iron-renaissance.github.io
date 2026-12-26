/** Two players over the relay, without a screen: node tests/sim/duel.ts [minutes] [map] [plain|cut|web|cheat|split]. Every player has his own battle and only his own orders; the battles must stay the same to the last soldier. *  RELAY=https://... uses the server on the internet instead of one on this computer. */
import { readFileSync } from 'node:fs'
import { relay } from '../../server/local.ts'
import { newCode } from '../../server/rooms.ts'
import { Duel, print } from '../../src/game/duel.ts'
import { Link } from '../../src/game/link.ts'
import { World } from '../../src/game/sim.ts'
const mins = +(process.argv[2] ?? 8), name = process.argv[3] ?? 'arno', way = process.argv[4] ?? 'plain', port = 5430 + Math.floor(Math.random() * 400), far = process.env.RELAY, base = far ?? `http://127.0.0.1:${port}`, R = far ? { stop() {}, cut() {} } : relay(port, way !== 'web'), code = newCode()
if (far) { // the real server only talks to the game's own pages; WebSockets are refused here by hand for the strict network
  const head = { Origin: 'https://iron-renaissance.github.io' }, WS = globalThis.WebSocket, get = globalThis.fetch; globalThis.fetch = ((u: string, o: any) => get(u, { ...o, headers: { ...o?.headers, ...head } })) as any
  globalThis.WebSocket = class extends WS { constructor(u: string) { super(way === 'web' ? 'ws://127.0.0.1:9' : u, { headers: head } as any) } } as any
}
let bad = 0; const ok = (t: string, y: boolean, x: unknown = '') => { if (!y) bad++; console.log(y ? 'ok  ' : 'FAIL', t, x) }
const map = () => JSON.parse(readFileSync(new URL(`../../public/art/map_${name}.json`, import.meta.url), 'utf8')), setup = { mode: 'Conquest', map: name, difficulty: 'Normal', supply: 'Abundant', seed: 77, friend: true, heroes: true, spies: true, weather: true, prep: +(process.env.PREP ?? 0), brave: true, band: 10 }
/** A simple player. He looks only at his own battle, as a person does. */
class Player {
  W: any = new World(map(), { ...setup } as any); L: Link; D: Duel | null = null; n = 0; steps = 0; me = -1; slow = 0; states: string[] = []
  constructor(k: string) { this.L = new Link(base, code, k.repeat(20)); this.L.onnote = d => this.D?.take(d); this.L.onstate = s => this.states.push(s) }
  begin() { this.me = this.L.seat; if (this.me) this.W.swap(); this.D = new Duel(this.W, this.me, d => this.L.send(d)) }
  /** The fingerprint, taken the right way round. */
  mark() { if (this.me) this.W.swap(); const h = print(this.W); if (this.me) this.W.swap(); return h }
  think() { // on his own screen everybody is side 0
    const W = this.W, me = 0, D = this.D!, own = W.s.units.filter((u: any) => u.team === me), vs = own.filter((u: any) => u.t === 'villager' && !u.in), army = own.filter((u: any) => !['villager', 'king', 'decoy', 'spy'].includes(u.t)), tc = W.tc(me), T = W.s.teams[me]; if (!tc) return; const n = this.n++, all = W.s.blds.filter((b: any) => b.team === me && !b.ruin)
    for (const [i, v] of vs.entries()) if (!v.o && !v.job) { const g = W.nearestNode(v.x, v.y, ['tree', 'gold', 'tree', 'stone'][i % 4], 80, me); if (g) D.give('order', [v.id], { k: 'gather', id: g.id }) }
    const want = n % 4 === 0 ? 'house' : n % 7 === 0 ? 'farm' : !all.some((b: any) => b.t === 'barracks') ? 'barracks' : n % 11 === 0 && T.tier > 1 ? 'tower' : n % 13 === 0 && T.tier > 1 && !all.some((b: any) => b.t === 'market') ? 'market' : ''
    if (want && vs.length) for (let k = 0; k < 40; k++) { const a = k * 2.4 + n, r = 13 + k * .7, x = tc.x + Math.cos(a) * r, y = tc.y + Math.sin(a) * r; if (W.place(want, x, y, 0, me).ok) { D.give('build', want, x, y, 0, vs.slice(0, 3).map((v: any) => v.id), false); break } }
    const spy = own.find((u: any) => u.t === 'spy'), hall = W.s.blds.find((b: any) => b.team !== me && b.t === 'tc'); if (spy && hall) { const dx = spy.x - hall.x, dy = spy.y - hall.y, d = Math.hypot(dx, dy) || 1; if (!spy.mask && d < 75) D.give('disguise', [spy.id]); if (n % 3 === 0) D.give('order', [spy.id], { k: 'move', x: hall.x + dx / d * 14, y: hall.y + dy / d * 14 }) }
    D.give('train', tc.id, 'villager', false); for (const b of all) if (b.t === 'barracks' && b.p >= 1 && b.q.length < 3) D.give('train', b.id, n % 2 ? 'militia' : 'spearman', false); if (n % 9 === 0) D.give('tierUp', tc.id); if (T.deck) D.give('choose', T.deck[n % 3]); if (n % 15 === 5) D.give('trade', 'wood', false); if (n % 20 === 7) D.give('banner'); if (n % 12 === 3) D.give('lead', n % 24 === 3 ? 'charge' : 'wall')
    if (army.length > 7 && n % 10 === 0) { const e = W.map.bases[1 - this.me], x = W.s.blds.find((b: any) => b.team !== me && b.t === 'tc'); D.give('moveGroup', army.map((u: any) => u.id), x ? x.x : e[0], x ? x.y + 12 : e[1], 'amove', 'Box', false) } else if (n % 25 === 12) D.give('retreat', army.slice(0, 5).map((u: any) => u.id)); else if (n % 25 === 20) D.give('guard', army.slice(0, 6).map((u: any) => u.id), tc.x, tc.y, tc.id, 'Box', false)
    if (way === 'cheat' && n % 5 === 0) { const his = W.s.units.filter((u: any) => u.team !== me).map((u: any) => u.id); D.give('stop', his); D.give('admin', 'win'); D.give('addUnit', 'knight', me, 0, 0); D.give('constructor'); D.give('order', his, { k: 'move', x: 0, y: 0 }) }
  }
}
const sleep = (ms: number) => new Promise(f => setTimeout(f, ms)), P = [new Player('a'), new Player('b')], t0 = Date.now()
while (P.some(p => p.L.state !== 'on') && Date.now() - t0 < 15_000) await sleep(10)
ok('both players meet in the room', P.every(p => p.L.state === 'on') && P[0].L.seat !== P[1].L.seat, P[0].L.way); const third = new Link(base, code, 'c'.repeat(20)); for (let i = 0; i < 300 && third.state !== 'full'; i++) await sleep(20); ok('a third is turned away', third.state === 'full'); third.close()
for (const p of P) p.begin(); for (const p of P) { if (p.me) p.W.swap(); for (const t of [0, 1]) { const h = p.W.tc(1 - t), o = p.W.tc(t), f = 60 / Math.hypot(o.x - h.x, o.y - h.y); p.W.addUnit('spy', t, h.x - (o.y - h.y) * f * .8, h.y + (o.x - h.x) * f * .8) } if (p.me) p.W.swap() } // one spy each, beside the road to the other town
 const end = mins * 1200, marks: Map<number, number>[] = [new Map(), new Map()], limit = Date.now() + 100_000; let cuts = 0, lastCut = Date.now(), off = -1, best = 0
while (P.some(p => p.steps < end && !p.W.s.over) && Date.now() < limit) {
  for (const [i, p] of P.entries()) for (let k = 0; k < 40 && p.steps < end && !p.W.s.over; k++) {
    if (!p.D!.step()) break; p.steps++; p.W.ev.length = 0; if (p.steps % 60 === 0) p.think(); if (p.steps % 100 === 0) marks[i].set(p.steps, p.mark()); if (way === 'split' && i && p.steps === 2000) p.W.s.units[0].hp -= 1
  }
  for (const [s, h] of marks[0]) { const g = marks[1].get(s); if (g === undefined) continue; if (g !== h && off < 0) off = s; best = Math.max(best, s); marks[0].delete(s); marks[1].delete(s) }
  if (way === 'cut' && Date.now() - lastCut > 400) { lastCut = Date.now(); cuts++; R.cut() } if (P.some(p => p.D!.split >= 0) && way === 'split') break; await sleep(0)
}
const [a, b] = P, s = a.W.s
if (way === 'split') ok('a battle that differs is noticed soon', a.D!.split >= 0 || b.D!.split >= 0, `changed at step 2000, noticed at step ${Math.max(a.steps, b.steps)}`)
else { ok('both battles are the same to the last soldier', off < 0 && a.mark() === b.mark() && a.steps === b.steps, off < 0 ? `${best} steps compared` : `they part at step ${off}`); { const W = b.W, was = JSON.stringify(W.save()); W.swap(); const mid = JSON.stringify(W.save()); W.swap(); ok('turned round twice is the same again', was !== mid && was === JSON.stringify(W.save())) } ok('the spies dressed up and read plans on both computers alike', (s.teams[0].stolen ?? 0) + (s.teams[1].stolen ?? 0) > 0, `${s.teams[0].stolen ?? 0} and ${s.teams[1].stolen ?? 0}`); ok('nobody saw a difference', a.D!.split < 0 && b.D!.split < 0); ok('soldiers fell on both sides', s.teams[0].killed > 3 && s.teams[1].killed > 3, `${s.teams[0].killed} and ${s.teams[1].killed}`); ok('the battle was played', a.steps >= end || !!s.over, `${(a.steps / 1200).toFixed(1)} min${s.over ? ', ' + s.over.why : ''}`) }
if (way === 'cut') ok('the line was cut and came back', cuts > 2, `${cuts} times`); if (way === 'web') ok('no live line: plain web requests did it', P.every(p => p.L.way === 'web')); else ok('a live line was used', P.every(p => p.L.way === 'live'))
console.log(`${way} ${name}: ${s.units.length} people, ${s.blds.length} buildings, killed ${s.teams[0].killed}/${s.teams[1].killed}, levels ${s.teams[0].tier}/${s.teams[1].tier}, decrees ${s.teams[0].cards.length}/${s.teams[1].cards.length}, ${((Date.now() - t0) / 1000).toFixed(0)} s`)
for (const p of P) p.L.close(); R.stop(); process.exit(bad ? 1 : 0)
