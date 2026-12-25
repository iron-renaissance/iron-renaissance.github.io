/** How much is each kingdom's power worth in a field battle? node tests/sim/powers.ts [battles per setting, 24] [kingdom]
 *  MODS='{"hp_pike":1.1}' tries other bonuses for that kingdom.
 *  The King's own mix of soldiers fights the very same army without the power, on open ground, sides swapped every other battle.
 *  Then the army without the power gets more soldiers until the two are even. That number, in percent, is what the power is worth.
 *  Building, training and healing between battles are not in it: those are counted apart, at the end. */
import { readFileSync } from 'node:fs'
import { World } from '../../src/game/sim.ts'
import { UNITS } from '../../src/game/data.ts'
import { KINGDOMS } from '../../src/game/rivals.ts'
const map = JSON.parse(readFileSync('public/art/map_plains.json', 'utf8')), n = +(process.argv[2] ?? 24), only = process.argv[3], trial = process.env.MODS && JSON.parse(process.env.MODS), KIND: Record<string, string[]> = { infantry: ['swordsman', 'berserker'], pike: ['spearman', 'pikeman'], ranged: ['archer', 'crossbow', 'longbow'], cavalry: ['lightcav', 'knight'], siege: ['catapult', 'repeater', 'cannon'] }
const worth = (t: string) => Object.values(UNITS[t].cost).reduce((a, b) => a! + b!, 0)!
/** An army of about `gold` goods in the King's own mix. */
function army(id: string, gold: number, rnd: () => number) { const mix = Object.entries(KINGDOMS[id].mix), out: string[] = [], spent: Record<string, number> = {}; let sum = 0; for (;;) { const [c] = mix.map(([k, s]) => [k, s! * (sum + 200) - (spent[k] ?? 0)] as const).sort((a, b) => b[1] - a[1])[0], l = KIND[c], t = l[rnd() * l.length | 0], w = worth(t); if (sum + w > gold) { if (rnd() < (gold - sum) / w) out.push(t); return out } out.push(t); spent[c] = (spent[c] ?? 0) + w; sum += w } }
/** What is left of both sides, from -1 (the army with the power is gone) to 1 (the other one is). */
function fight(id: string, seed: number, extra: number, power = true) {
  let s = seed * 7919; const rnd = () => { s = (s * 1103515245 + 12345) & 0x7fffffff; return s / 0x7fffffff }, side = seed % 2, other = Object.keys(KINGDOMS).find(k => k !== id)!, W: any = new World(map, { mode: 'Conquest', map: 'Green Plains', difficulty: 'Normal', supply: 'Standard', seed, prep: 0, open: true, me: side ? other : id, rival: side ? id : other } as any)
  W.rival = () => {}; W.s.blds.length = 0; W.bid.clear(); W.grid.occ.fill(0); W.s.nodes.length = 0; W.nodeId.clear(); W.s.units = W.s.units.filter((u: any) => u.t === 'king'); for (const k of W.s.units) { k.still = true; k.max = k.hp = 1e9; k.x = k.team ? 200 : -200; k.y = k.team ? 40 : -40 } W.seen.fill(1); W.seen1.fill(1)
  W.mods[side] = power ? { ...(trial || KINGDOMS[id].gift.mods) } : {}; W.mods[1 - side] = {}; const v = [0, 0]
  for (const t of [0, 1]) { let k = (seed >> 1) * 31 + 5; const r = () => { k = (k * 1103515245 + 12345) & 0x7fffffff; return k / 0x7fffffff }, l = army(id, 3600 * (t === side ? 1 : 1 + extra), r).sort((a, b) => UNITS[a].range - UNITS[b].range), d = t ? 1 : -1; l.forEach((q, i) => { const u = W.addUnit(q, t, 0 + (i % 12 - 5.5) * 1.8, d * (24 + (i / 12 | 0) * 2.4)); u.o = { k: 'amove', x: 0, y: -d * 14 }; v[t] += worth(q) }) }
  const left = (t: number) => W.s.units.reduce((a: number, u: any) => a + (u.team === t && u.t !== 'king' ? worth(u.t) * u.hp / u.max : 0), 0); for (let i = 0; i < 20 * 150; i++) { W.s.over = null; W.s.council = null; W.step(); if (i % 20 === 0) { if (!left(0) || !left(1)) break; for (const u of W.s.units) if (u.t !== 'king' && !u.o && !u.tg) { const f = W.s.units.filter((q: any) => q.team !== u.team && q.t !== 'king').sort((a: any, b: any) => Math.hypot(a.x - u.x, a.y - u.y) - Math.hypot(b.x - u.x, b.y - u.y))[0]; if (f) u.o = { k: 'amove', x: f.x, y: f.y } } } }
  return (left(side) / v[side] - left(1 - side) / v[1 - side])
}
const mean = (id: string, extra: number, power = true) => { let a = 0, w = 0; for (let i = 0; i < n; i++) { const r = fight(id, i + 1, extra, power); a += r; if (r > 0) w++ } return [a / n, w / n] }
for (const id of only ? [only] : Object.keys(KINGDOMS)) {
  // a straight line through the results against 0, 5, 10 and 15% more soldiers: where it crosses zero, the two sides are even
  const xs = [0, .05, .1, .15], r = xs.map(x => mean(id, x)), mx = .075, my = r.reduce((a, q) => a + q[0], 0) / 4, k = xs.reduce((a, x, i) => a + (x - mx) * (r[i][0] - my), 0) / xs.reduce((a, x) => a + (x - mx) ** 2, 0)
  console.log(`${KINGDOMS[id].name.padEnd(10)} worth ${((mx - my / k) * 100).toFixed(1)}% more soldiers   wins ${r.map(q => (q[1] * 100).toFixed(0) + '%').join(' ')} against 0, 5, 10, 15% more   ${JSON.stringify(trial || KINGDOMS[id].gift.mods)}`)
}
