/** Checks drawn maps without a screen: node tools/maps/check.mjs [map file ...]
 *  Way: both towns can walk to each other, and how far. Rich: deposits and trees near each town. Water: where the picture shows deep water people must not walk, where it shows dry land they must not be stopped by water. Needs dwebp. */
import { execFileSync } from 'node:child_process'
import { existsSync, readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
const ART = fileURLToPath(new URL('../../game/public/art/', import.meta.url)), Q = Math.SQRT1_2, N = 500
const all = ['isles', 'bay', 'lanes', 'plains', 'narrows', 'ponds', 'ring', 'oldwood', 'winding', 'teeth', 'greatlake', 'fjords', 'rivers'], list = process.argv.length > 2 ? process.argv.slice(2) : all
for (const f of list) {
  const m = JSON.parse(readFileSync(`${ART}map_${f}.json`, 'utf8')), open = (i, j) => m.grid[j]?.[i] === '.', cell = (u, v) => [Math.floor((u - v) * Q + N / 2), Math.floor((u + v) * Q + N / 2)], [A, B] = m.bases
  // steps over open ground, eight ways, no squeezing past corners
  const walk = from => { const d = new Float32Array(N * N).fill(1e9), [i, j] = cell(...from), q = [[]]; d[j * N + i] = 0; q[0].push(j * N + i); for (let k = 0; k < q.length; k++) for (const c of q[k] ?? []) { if (d[c] < k / 2 - .5) continue; const x = c % N, y = (c / N) | 0; for (let b = -1; b < 2; b++) for (let a = -1; a < 2; a++) if ((a || b) && open(x + a, y + b) && open(x + a, y) && open(x, y + b)) { const e = d[c] + (a && b ? 1.414 : 1), n = (y + b) * N + x + a; if (e < d[n] - .01) { d[n] = e; (q[Math.round(e * 2)] ??= []).push(n) } } } return d }
  const da = walk(A), db = walk(B), at = (d, p) => { const [i, j] = cell(...p); let b = 1e9; for (let y = -7; y < 8; y++) for (let x = -7; x < 8; x++) b = Math.min(b, d[(j + y) * N + i + x] ?? 1e9); return b }
  const rich = (d, b) => { const o = {}; for (const k of ['gold', 'stone', 'iron']) o[k] = m.deposits.filter(q => q[0] === k).map(q => Math.round(at(d, [q[1], q[2]]))).sort((x, y) => x - y).slice(0, 5).map(x => x > 1e8 ? '-' : x).join(','); return o }, trees = b => [35, 60, 80].map(r => m.trees.filter(t => Math.hypot(t[0] - b[0], t[1] - b[1]) < r).length).join('/')
  const lost = m.deposits.filter(q => at(da, [q[1], q[2]]) > 1e8).map(q => q.join()), room = d => { let n = 0; for (const x of d) if (x < 60) n++; return n }, all_ = da.reduce((s, x) => s + (x < 1e8), 0), dots = m.grid.reduce((s, r) => s + r.split('.').length - 1, 0)
  let wet = '-'; if (m.sea && existsSync(`${ART}water_${f}.webp`)) { const p = execFileSync('dwebp', ['-quiet', '-ppm', `${ART}water_${f}.webp`, '-o', '-'], { maxBuffer: 1e9 }), [h, w, H] = /^P6\s+(\d+)\s+(\d+)\s+255\s/.exec(p.toString('latin1', 0, 40)); let deepWalk = 0, dryWet = 0, shoal = 0, water = 0
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const c = m.grid[j][i]; if (c !== '.' && c !== 'w') continue; const x = i - 249.5, y = j - 249.5, u = (x + y) * Q, v = (y - x) * Q, px = Math.floor((u + m.w / 2) / m.w * w), py = Math.floor((m.d / 2 - v) / m.d * H); if (px < 0 || py < 0 || px >= w || py >= H) continue; const deep = p[h.length + (py * w + px) * 3 + 1] / 255 * 3.5 - .5; if (c === 'w') { water++; if (deep < -.1) dryWet++ } else if (deep > .75) deepWalk++; else if (deep > .05) shoal++ }
    wet = `water ${water}, shallows to walk ${shoal}, walks on deep water ${deepWalk}, blocked by dry "water" ${dryWet}` }
  console.log(`${f.padEnd(10)} way ${at(da, B).toFixed(0)}  room ${room(da)}/${room(db)}  open ${dots}, reached ${all_}  trees ${trees(A)} | ${trees(B)}\n   A ${JSON.stringify(rich(da, A))}\n   B ${JSON.stringify(rich(db, B))}${lost.length ? `\n   NOT REACHED: ${lost.join(' ')}` : ''}\n   ${wet}`)
}
