import { readFileSync } from 'node:fs'
import { World } from '../../src/game/sim.ts'
const map = JSON.parse(readFileSync('../art/blender/sprites_raw/m_arno.map.json', 'utf8')), W = new World(map, { mode: 'Survival', map: 'Arno Valley', difficulty: 'Normal', supply: 'Standard', seed: 7 })
const g: any = W.grid, f = g.find.bind(g); let n = 0, ms = 0, worst = 0; g.find = (...a: any[]) => { const t = performance.now(), r = f(...a); const d = performance.now() - t; n++; ms += d; worst = Math.max(worst, d); return r }
W.s.wave.next = 3
for (let i = 0; i < 20 * 150; i++) { W.step(); W.ev.length = 0; if (W.s.council) W.choose(W.s.council[0]); if (i % 400 === 0) console.log(W.s.time.toFixed(0), W.s.units.filter(u => u.team === 1).map(u => `${u.t} ${u.x.toFixed(0)},${u.y.toFixed(0)} o=${u.o?.k ?? '-'}(${u.o?.x?.toFixed(0)},${u.o?.y?.toFixed(0)}) tg=${u.tg} pi=${u.pi}/${u.path?.length} wt=${u.wt} st=${u.st.toFixed(1)} br=${u.br}`).join(' | ')) }
console.log('paths', n, 'ms', ms.toFixed(0), 'worst', worst.toFixed(1), 'tc', W.tc(0)?.x, W.tc(0)?.y)
const G = W.grid; let bad = 0; for (const u of W.s.units) if (!G.openAt(u.x, u.y, u.team)) bad++; console.log('in walls', bad)
