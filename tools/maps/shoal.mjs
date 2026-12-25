/** Lays a shallow crossing where the drawn one has a deep gap: node tools/maps/shoal.mjs [map file ...]. Run it after pack.py, before balance.mjs. Needs dwebp and cwebp.
 *  It raises the bed in water_<name>.webp, which the game draws the water from, and opens the same strip in the walking grid, so eye and feet agree.
 *  The painted ground stays as it is: the whole sea bed is already sand. A second run changes nothing. */
import { execFileSync } from 'node:child_process'
import { mkdtempSync, readFileSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { fileURLToPath } from 'node:url'
/** From, to and half width, in metres from the middle of the map. The other kingdom gets the same, turned half round. */
const GAPS = { isles: [[-54, 62, -28, 82, 6], [22, 95, 54, 83, 6]] }
const Q = Math.SQRT1_2, ART = fileURLToPath(new URL('../../game/public/art/', import.meta.url)), tmp = mkdtempSync(join(tmpdir(), 'shoal-')), smooth = (a, b, x) => { x = Math.max(0, Math.min(1, (x - a) / (b - a))); return x * x * (3 - 2 * x) }
const wave = (u, v) => (Math.sin(u * .55 + v * .21) + Math.sin(v * .47 - u * .29 + 2) + Math.sin(u * 1.13 + v * .9 + 5) * .5) / 2.5
for (const f of process.argv.length > 2 ? process.argv.slice(2) : Object.keys(GAPS)) {
  const strips = GAPS[f].flatMap(([a, b, c, d, r]) => [[a, b, c, d, r], [-a, -b, -c, -d, r]]), m = JSON.parse(readFileSync(`${ART}map_${f}.json`, 'utf8')), pic = `${ART}water_${f}.webp`
  /** Metres outside the ragged edge of the nearest strip; below 0 is inside. */
  const out = (u, v) => Math.min(...strips.map(([a, b, c, d, r]) => { const x = c - a, y = d - b, t = Math.max(0, Math.min(1, ((u - a) * x + (v - b) * y) / (x * x + y * y))); return Math.hypot(u - a - x * t, v - b - y * t) - r - 1.4 * wave(u, v) }))
  let cells = 0; m.grid = m.grid.map((row, j) => [...row].map((c, i) => { const x = i - 249.5, y = j - 249.5; return c === 'w' && out((x + y) * Q, (y - x) * Q) < 0 ? (cells++, '.') : c }).join('')); if (!cells) { console.log(`${f}: nothing to do`); continue }
  execFileSync('dwebp', ['-quiet', '-ppm', pic, '-o', join(tmp, 'a.ppm')]); const p = readFileSync(join(tmp, 'a.ppm')), [head, w, h] = /^P6\s+(\d+)\s+(\d+)\s+255\s/.exec(p.toString('latin1', 0, 40)), o = head.length
  for (let j = 0; j < +h; j++) for (let i = 0; i < +w; i++) { const u = (i + .5) / w * m.w - m.w / 2, v = m.d / 2 - (j + .5) / h * m.d, k = 1 - smooth(-.5, 5, out(u, v)); if (!k) continue; const q = o + (j * w + i) * 3, deep = p[q + 1] / 255 * 3.5 - .5, far = p[q] / 255 * 24 - 6, bed = .14 + .10 * wave(u * 1.7 + 9, v * 1.7); if (deep > bed) p[q + 1] = Math.round((deep + (bed - deep) * k + .5) / 3.5 * 255); if (far > 2.8) p[q] = Math.round((far + (2.8 - far) * k + 6) / 24 * 255) }
  writeFileSync(join(tmp, 'b.ppm'), p); execFileSync('cwebp', ['-quiet', '-q', '95', '-m', '6', join(tmp, 'b.ppm'), '-o', pic]); writeFileSync(`${ART}map_${f}.json`, JSON.stringify(m)); console.log(`${f}: ${cells} square metres of shallows added`)
}
