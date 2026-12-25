/** Gives the smeared rock of a drawn map cracks and grain: node tools/maps/rock.mjs [--try <folder>] <map file> ...
 *  Only pale, grey pixels of cliffs and hills (closed ground, not water, not the ruined houses) are touched; grass, roads, water and shapes stay as they were drawn, so the walking ground still fits.
 *  It writes the ground pictures again and marks the map with `rock: 1`, so a second run changes nothing. --try writes the pictures to a folder instead. No Blender. Needs dwebp and cwebp. */
import { execFileSync } from 'node:child_process'
import { readFileSync, renameSync, unlinkSync, writeFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
const ART = fileURLToPath(new URL('../../game/public/art/', import.meta.url)), Q = Math.SQRT1_2, N = 500, S = Math.sin(40 * Math.PI / 180), args = process.argv.slice(2), test = args[0] === '--try' ? args.splice(0, 2)[1] : null
const only = process.env.TILE // for a trial: one picture, such as 02
const h2 = (x, y) => { let n = Math.imul(x, 374761393) + Math.imul(y, 668265263) | 0; n = Math.imul(n ^ n >>> 13, 1274126177); return ((n ^ n >>> 16) >>> 0) / 4294967296 }, sm = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x) }
const vn = (x, y) => { const i = Math.floor(x), j = Math.floor(y), f = x - i, g = y - j, a = f * f * (3 - 2 * f), b = g * g * (3 - 2 * g); return (h2(i, j) * (1 - a) + h2(i + 1, j) * a) * (1 - b) + (h2(i, j + 1) * (1 - a) + h2(i + 1, j + 1) * a) * b }
const fb = (x, y) => vn(x, y) * .52 + vn(x * 2.07 + 5, y * 2.07 + 9) * .29 + vn(x * 4.2 + 17, y * 4.2 + 3) * .19
/** Broken stone: each block leans its own way; `w` is how far it is to the groove beside the block. */
const blocks = (x, y) => { const i = Math.floor(x), j = Math.floor(y); let a = 9, b = 9, k = 0, l = 0, px = 0, py = 0; for (let q = -1; q < 2; q++) for (let p = -1; p < 2; p++) { const c = i + p, d = j + q, u = c + .5 + (h2(c, d) - .5) * .95 - x, v = d + .5 + (h2(c + 91, d + 37) - .5) * .95 - y, e = u * u + v * v; if (e < a) { b = a; a = e; k = h2(c + 7, d + 53); l = h2(c + 71, d + 11); px = u; py = v } else if (e < b) b = e } return { w: Math.sqrt(b) - Math.sqrt(a), lean: px * (k - .5) * 2 + py * (l - .3) * 2, up: k } }
/** Layers of stone lying almost level, each standing out a little over the next one. */
const layer = (x, y, d) => { const s = y / d + (fb(x / 70, y / 60) - .5) * 5 + vn(x / 19, y / 23) * .5, t = s - Math.floor(s), n = h2(Math.floor(s), 3 + Math.floor(x / 90 + h2(Math.floor(s), 8) * 9)); return (t < .82 ? t / .82 : (1 - t) / .18) * (.25 + n) }
const high = (x, y) => { const wx = x + (fb(x * .05, y * .05) - .5) * 34, wy = y + (fb(x * .05 + 40, y * .05) - .5) * 26, A = blocks(wx / 46, wy / 25), B = blocks(wx / 17 + 50, wy / 10), some = sm(.46, .66, fb(x * .021 + 9, y * .03)), torn = sm(.40, .62, vn(x * .07 + 60, y * .09)); return layer(x, y, 19) * 4.2 * (.35 + .65 * torn) + A.lean * 5.5 + A.up * 2.2 + sm(0, .11, A.w) * 3.0 * some + B.lean * 2.3 + B.up * 1.3 + sm(0, .14, B.w) * .8 * torn + fb(x / 4.2, y / 3) * 3.4 }
for (const f of args) {
  const url = `${ART}map_${f}.json`, m = JSON.parse(readFileSync(url, 'utf8')); if (m.rock) { console.log(f, 'was done before'); continue }
  // closed ground in one piece; the ruined houses and carts are small square pieces and stay out
  const id = new Int32Array(N * N), big = [0]; for (let c = 0; c < N * N; c++) if (!id[c] && m.grid[c / N | 0][c % N] === 'r') { const q = [c]; id[c] = big.length; let x0 = N, x1 = 0, y0 = N, y1 = 0; for (const e of q) { const x = e % N, y = e / N | 0; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); for (const d of [1, -1, N, -N]) if (e + d >= 0 && e + d < N * N && !id[e + d] && m.grid[(e + d) / N | 0][(e + d) % N] === 'r') { id[e + d] = big.length; q.push(e + d) } } const full = q.length / ((x1 - x0 + 1) * (y1 - y0 + 1)); big.push(q.length < 60 || full > .93 ? 0 : 1) }
  const rocky = (u, v) => { for (const k of [0, -1.5, -3.5]) { const i = Math.floor((u - v - k) * Q + N / 2), j = Math.floor((u + v + k) * Q + N / 2); if (i >= 0 && j >= 0 && i < N && j < N && big[id[j * N + i]]) return true } return false }
  let n = 0; for (const [t, X, Y, w, h] of m.tiles) {
    if (only && !t.includes(`_${only}.`)) continue
    const p = execFileSync('dwebp', ['-quiet', '-ppm', ART + t, '-o', '-'], { maxBuffer: 1e9 }), o = p.length - w * h * 3, mask = new Float32Array(w * h); let any = 0
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = o + (y * w + x) * 3, r = p[i], g = p[i + 1], b = p[i + 2], hi = Math.max(r, g, b), sat = (hi - Math.min(r, g, b)) / (hi + 1); if (sat > .24 || hi < 45) continue; const u = (X + x - m.px[0] / 2) / m.ppm, v = -(Y + y - m.px[1] / 2) / m.ppm / S; if (rocky(u, v)) { mask[y * w + x] = 1 - sm(.15, .24, sat); any++ } }
    if (any < 200) continue; n++
    // the mask is softened, so the stone runs out into the grass
    const soft = new Float32Array(w * h), R = 3; for (let y = 0; y < h; y++) { let a = 0; for (let x = -R; x < w; x++) { a += (x + R < w ? mask[y * w + x + R] : 0) - (x - R - 1 >= 0 ? mask[y * w + x - R - 1] : 0); if (x >= 0) soft[y * w + x] = a / (2 * R + 1) } }
    const a = new Float32Array(w); for (let y = -R; y < h; y++) for (let x = 0; x < w; x++) { a[x] += (y + R < h ? soft[(y + R) * w + x] : 0) - (y - R - 1 >= 0 ? soft[(y - R - 1) * w + x] : 0); if (y >= 0) mask[y * w + x] = Math.min(mask[y * w + x] * .5 + .5, a[x] / (2 * R + 1)) }
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const k = mask[y * w + x]; if (k < .03) continue; const gx = X + x, gy = Y + y, c = high(gx, gy), l = (high(gx + 1.3, gy + .4) - c) * .55 + (high(gx - .3, gy + 1.3) - c) * .85, i = o + (y * w + x) * 3, dim = Math.max(p[i], p[i + 1], p[i + 2]) / 190, z = 1 + k * Math.max(-.46, Math.min(.30, -l * .13)) * (.55 + .45 * Math.min(1, dim)) + k * (fb(gx / 9, gy / 7) - .5) * .13; for (let q = 0; q < 3; q++) p[i + q] = Math.max(0, Math.min(255, p[i + q] * z)) }
    const tmp = `${test ? test + '/' : ART}${t}.ppm`, out = `${test ? test + '/' : ART}${t}`; writeFileSync(tmp, p); execFileSync('cwebp', ['-quiet', '-q', '80', '-m', '6', tmp, '-o', out + '.new']); renameSync(out + '.new', out); unlinkSync(tmp)
  }
  if (!test) { m.rock = 1; writeFileSync(url, JSON.stringify(m)) } console.log(f, n, 'pictures with rock')
}
