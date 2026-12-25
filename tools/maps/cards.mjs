/** Pictures of the maps for the New Game page, with the woods drawn in: node tools/maps/cards.mjs [map file ...]. Without names it does every map.
 *  The small map in a battle (mini_<name>.webp) has no trees, because there they are felled. Here a forest must look like one. Writes card_<name>.webp. Needs dwebp and cwebp. */
import { execFileSync } from 'node:child_process'
import { readFileSync, readdirSync, unlinkSync, writeFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
const ART = fileURLToPath(new URL('../../game/public/art/', import.meta.url)), list = process.argv.length > 2 ? process.argv.slice(2) : readdirSync(ART).flatMap(f => /^map_([a-z]+)\.json$/.exec(f)?.[1] ?? [])
for (const f of list) {
  const m = JSON.parse(readFileSync(`${ART}map_${f}.json`, 'utf8')), p = execFileSync('dwebp', ['-quiet', '-ppm', `${ART}mini_${f}.webp`, '-o', '-'], { maxBuffer: 1e8 }), [, W, H] = /^P6\s+(\d+)\s+(\d+)/.exec(p.toString('latin1', 0, 30)).map(Number), o = p.length - W * H * 3
  const dot = (x, y, c, a) => { x = Math.round(x); y = Math.round(y); if (x < 0 || y < 0 || x >= W || y >= H || a <= 0) return; const i = o + (y * W + x) * 3; for (let n = 0; n < 3; n++) p[i + n] = p[i + n] * (1 - a) + c[n] * a }
  const at = m.trees.map(([u, v, k]) => [(u / m.w + .5) * W, (.5 - v / m.d) * H, String(k)]).sort((a, b) => a[1] - b[1])
  for (const [x, y] of at) for (let b = -2; b < 3; b++) for (let a = -2; a < 5; a++) dot(x + a, y + b, [22, 28, 14], .34 * (1 - Math.hypot((a - 1.2) / 3.4, b / 2.1)))
  for (const [x, y, k] of at) { const fir = /fir|pine|spruce/.test(k), c = fir ? [30, 56, 32] : /blossom|cherry/.test(k) ? [150, 122, 122] : [52, 76, 30], r = 2.5; for (let b = -3; b < 3; b++) for (let a = -3; a < 4; a++) { const q = Math.hypot(a, b * 1.1) / r, l = 1 + (-a - b * 1.3) * .13; dot(x + a, y + b - 1.5, c.map(n => Math.max(0, Math.min(255, n * l))), .92 * Math.min(1, (1.12 - q) * 2.6)) } }
  const tmp = `${ART}card_${f}.ppm`; writeFileSync(tmp, p); execFileSync('cwebp', ['-quiet', '-q', '84', '-m', '6', tmp, '-o', `${ART}card_${f}.webp`]); unlinkSync(tmp); console.log(f, W, H, m.trees.length, 'trees')
}
