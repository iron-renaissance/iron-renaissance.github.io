/** Makes a drawn battlefield fair: node tools/maps/balance.mjs <map file> ... Run it after pack.py has written game/public/art/map_<name>.json.
 *  The land is drawn the same for both kingdoms, but trees fall at random and a deposit can end up on a slope where no mine fits.
 *  1. A deposit without room for its mine moves to the nearest free ground, and its twin on the other side moves with it.
 *  2. Within 80 m of the towns both get the same trees: the poorer side is given the richer side's trees, the total stays the same.
 *  Trees and deposits are not part of the painted ground, so nothing has to be drawn again. A second run changes nothing. */
import { readFileSync, writeFileSync } from 'node:fs'
const Q = Math.SQRT1_2, ART = new URL('../../game/public/art/', import.meta.url), R = 80
for (const f of process.argv.slice(2)) {
  const url = new URL(`map_${f}.json`, ART), m = JSON.parse(readFileSync(url, 'utf8')), [A, B] = m.bases, sx = A[0] * B[0] < 0 ? -1 : 1, sy = Math.abs(A[1] + B[1]) < Math.abs(A[1] - B[1]) || Math.abs(A[1]) < 5 && A[1] !== B[1] ? -1 : 1
  const twin = (u, v) => [u * sx, v * sy], at = (u, v) => m.grid[Math.floor((u + v) * Q + 250)]?.[Math.floor((u - v) * Q + 250)], off = (u, v, l) => Math.min(...l.map(q => Math.hypot(q[1] - u, q[2] - v)))
  const room = (u, v, r) => { const x = Math.round((u - v) * Q), y = Math.round((u + v) * Q); for (let j = -r; j < r; j++) for (let i = -r; i < r; i++) if (m.grid[y + j + 250]?.[x + i + 250] !== '.') return false; return true }
  const seg = (u, v, a, b) => { const x = b[0] - a[0], y = b[1] - a[1], t = Math.max(0, Math.min(1, ((u - a[0]) * x + (v - a[1]) * y) / (x * x + y * y || 1))); return Math.hypot(u - a[0] - x * t, v - a[1] - y * t) }, road = (u, v) => Math.min(...m.roads.flatMap(r => r.slice(1).map((q, i) => seg(u, v, r[i], q))))
  let moved = 0
  for (const d of m.deposits) {
    if (room(d[1], d[2], 5)) continue; const [p, q] = twin(d[1], d[2]), e = m.deposits.filter(o => o !== d && o[0] === d[0]).sort((a, b) => Math.hypot(a[1] - p, a[2] - q) - Math.hypot(b[1] - p, b[2] - q))[0], own = e && Math.hypot(e[1] - p, e[2] - q) < 6 ? e : null, rest = m.deposits.filter(o => o !== d && o !== own), u0 = d[1], v0 = d[2]; let done = false
    for (let r = 1; r < 26 && !done; r++) for (let k = 0; k < 32 && !done; k++) { const u = Math.round(u0 + Math.cos(k / 5.093) * r), v = Math.round(v0 + Math.sin(k / 5.093) * r), t = twin(u, v); if (!room(u, v, 6) || own && !room(...t, 6) || off(u, v, rest) < 14 || own && off(...t, rest) < 14) continue; console.log(`  ${f}: ${d[0]} ${u0},${v0} moves to ${u},${v}`); d[1] = u; d[2] = v; if (own) [own[1], own[2]] = t; moved++; done = true }
    if (!done) console.log(`  ${f}: no room near ${d}`)
  }
  m.trees = m.trees.filter(t => off(t[0], t[1], m.deposits) > 8.5)
  const near = (b, r) => m.trees.filter(t => Math.hypot(t[0] - b[0], t[1] - b[1]) < r), count = () => [35, 60, R].map(r => [near(A, r).length, near(B, r).length].join(':')).join(' '), was = count()
  // ring by ring, half of the difference changes sides
  for (let r0 = 0; r0 < R; r0 += 8) {
    const ring = b => m.trees.filter(t => { const d = Math.hypot(t[0] - b[0], t[1] - b[1]); return d >= r0 && d < r0 + 8 }), a = ring(A), b = ring(B), [rich, poor, home] = a.length > b.length ? [a, b, B] : [b, a, A]; let gap = rich.length - poor.length
    for (const t of rich) {
      if (gap < 2) break; const [x, y] = twin(t[0], t[1]), u = x + home[0] - twin(...(home === B ? A : B))[0], v = y + home[1] - twin(...(home === B ? A : B))[1]
      if (at(u, v) !== '.' || !room(u, v, 1) || road(u, v) < 3.4 || off(u, v, m.deposits) < 9 || m.trees.some(o => o !== t && Math.hypot(o[0] - u, o[1] - v) < 2.9)) continue
      t[0] = Math.round(u * 100) / 100; t[1] = Math.round(v * 100) / 100; gap -= 2
    }
  }
  writeFileSync(url, JSON.stringify(m)); console.log(`${f}: trees within 35, 60 and ${R} m were ${was}, now ${count()}; ${moved} deposits moved; ${m.trees.length} trees`)
}
