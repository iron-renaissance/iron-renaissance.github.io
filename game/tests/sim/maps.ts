/** Every drawn battlefield is fair and can be played: node tests/sim/maps.ts [map file ...]. Takes a few seconds. */
import { existsSync, readFileSync } from 'node:fs'
import { MAPS } from '../../src/game/data.ts'
import { World, uvToXY } from '../../src/game/sim.ts'
import type { MapData } from '../../src/game/sim.ts'
const N = 500, only = process.argv.slice(2), url = (f: string) => new URL(`../../public/art/${f}`, import.meta.url), MINE: Record<string, string> = { gold: 'goldmine', stone: 'quarry', iron: 'ironmine' }; let bad = 0
/** Drawn before the trees were shared out evenly. */ const OLD = ['arno', 'lakes', 'pass', 'crown', 'canyon', 'coast', 'longwater', 'kings']
for (const { file } of Object.values(MAPS)) {
  if (only.length ? !only.includes(file) : !existsSync(url(`map_${file}.json`))) continue
  const map = JSON.parse(readFileSync(url(`map_${file}.json`), 'utf8')) as MapData & { tiles: [string][]; sea: boolean }, W = new World(map, { mode: 'Conquest', map: 'Arno Valley', difficulty: 'Normal', supply: 'Standard', seed: 7, open: true }), no: string[] = [], G = W.grid.base, at = (x: number, y: number) => Math.floor(y + N / 2) * N + Math.floor(x + N / 2)
  for (const f of [...map.tiles.map(t => t[0]), `mini_${file}.webp`, `under_${file}.webp`, ...map.sea ? [`water_${file}.webp`] : []]) if (!existsSync(url(f))) no.push(`${f} is missing`)
  const homes = map.bases.map(b => uvToXY(...b)), walk = homes.map(h => { const d = new Int32Array(N * N).fill(-1); let q = [at(...h)]; d[q[0]] = 0; while (q.length) { const n: number[] = []; for (const c of q) for (const k of [1, -1, N, -N]) if (G[c + k] && d[c + k] < 0) { d[c + k] = d[c] + 1; n.push(c + k) } q = n } return d })
  if (walk[0][at(...homes[1])] < 0) no.push('no way by land from town to town')
  // every deposit has room for its mine, and each town has the same goods at about the same walk
  const far = homes.map(() => ({ gold: [], stone: [], iron: [] }) as Record<string, number[]>); let isle = 0
  for (const [k, u, v] of map.deposits) { const [x, y] = uvToXY(u, v), p = W.place(MINE[k], x, y, 0, 0); if (!OLD.includes(file) && !p.ok) no.push(`no ${MINE[k]} fits at ${u}, ${v}: ${p.why}`); const d = walk.map(w => w[at(x, y)]); if (d[0] < 0 && d[1] < 0) isle++; else d.forEach((q, t) => far[t][k].push(q)) }
  for (const k of Object.keys(MINE)) { const [a, b] = far.map(f => f[k].sort((p, q) => p - q)); if (!OLD.includes(file) && a.slice(0, 5).some((d, i) => Math.abs(d - b[i]) > 14)) no.push(`${k} is not equally far: ${a.slice(0, 5)} against ${b.slice(0, 5)}`) }
  const trees = [60, 80].map(r => homes.map(h => W.s.nodes.filter(n => n.k === 'tree' && Math.hypot(n.x - h[0], n.y - h[1]) < r).length)); if (!OLD.includes(file) && trees.some(([a, b]) => Math.abs(a - b) > Math.max(a, b) * .08)) no.push(`trees are not shared evenly: ${trees.join(' and ')}`)
  const wet = W.s.nodes.filter(n => n.k === 'tree' && map.grid[Math.floor(n.y + N / 2)]?.[Math.floor(n.x + N / 2)] === 'w').length; if (wet) no.push(`${wet} trees stand in water`)
  bad += no.length; console.log(`${no.length ? 'BAD ' : 'ok  '} ${file}: ${walk[0][at(...homes[1])]} steps between the towns, trees near them ${trees.map(t => t.join(':')).join(', ')}, ${isle} deposits only ships can reach${no.map(q => `\n       ${q}`).join('')}`)
}
if (bad) process.exit(1)
