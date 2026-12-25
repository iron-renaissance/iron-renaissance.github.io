// Checks every "Places" table in story/missions against the real maps: right ground, and reachable on foot (or by ship) from the first place.
// Run from anywhere: node story/check.mjs
import fs from 'fs'
import path from 'path'
import { fileURLToPath } from 'url'
const here = path.dirname(fileURLToPath(import.meta.url)), art = path.join(here, '../game/public/art')
const MAP = { 1: 'arno', 2: 'pass', 3: 'canyon', 4: 'lakes', 5: 'crown', 6: 'coast', 7: 'rivers', 8: 'arno' }, ISLAND = /Isle|Heron|Ore island/
let bad = 0, all = 0
for (const f of fs.readdirSync(path.join(here, 'missions')).filter(f => f.endsWith('.md')).sort()) {
  const m = JSON.parse(fs.readFileSync(path.join(art, `map_${MAP[f[0]]}.json`))), N = m.n, Q = Math.SQRT1_2
  const cell = (u, v) => [Math.floor((u - v) * Q + N / 2), Math.floor((u + v) * Q + N / 2)], at = (u, v) => { const [i, j] = cell(u, v); return m.grid[j]?.[i] }
  const flood = (u, v, ok) => { const [i, j] = cell(u, v), S = new Uint8Array(N * N), q = [j * N + i]; S[q[0]] = 1; while (q.length) { const c = q.pop(), x = c % N, y = (c - x) / N; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const X = x + a, Y = y + b, k = Y * N + X; if (X >= 0 && Y >= 0 && X < N && Y < N && !S[k] && m.grid[Y][X] === ok) { S[k] = 1; q.push(k) } } } return S }
  const rows = [...fs.readFileSync(path.join(here, 'missions', f), 'utf8').matchAll(/^\| ([^|]+) \| (-?\d+) \| (-?\d+) \| (land|water) \|/gm)].map(r => ({ name: r[1], u: +r[2], v: +r[3], kind: r[4] })), first = {}
  for (const p of rows) {
    all++; const ok = p.kind === 'land' ? '.' : 'w', [i, j] = cell(p.u, p.v); let why = ''
    if (at(p.u, p.v) !== ok) why = `is on "${at(p.u, p.v)}"`
    else if (!ISLAND.test(p.name)) { first[ok] ??= flood(p.u, p.v, ok); if (!first[ok][j * N + i]) why = 'cannot be reached' }
    if (why) { bad++; console.log(`${f}: ${p.name} (${p.u}, ${p.v}) ${why}`) }
  }
  console.log(`${f}: ${rows.length} places on ${MAP[f[0]]}`)
}
console.log(bad ? `${bad} of ${all} need moving` : `All ${all} places are good`); process.exitCode = bad ? 1 : 0
