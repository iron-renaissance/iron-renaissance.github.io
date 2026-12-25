/** Paints the swimming pictures (game/public/art/swim_*.webp and swim.json) out of the game's own people: a head, a back and an arm are cut
 *  from each person's sheet, then laid in the water as small solid shapes and seen from the game's camera, 40 degrees above the ground.
 *  Needs no Blender. Run from the game folder:  node ../art/blender/swim-refs/make-swim.mjs [folder to write to] */
import { createRequire } from 'module'
import { join, resolve } from 'path'
import fs from 'fs'
const { chromium } = createRequire(resolve('package.json'))('playwright'), ART = resolve('public/art'), OUT = resolve(process.argv[2] ?? ART)
const people = JSON.parse(fs.readFileSync(join(ART, 'people.json')))

/** Where the pieces lie, in pixels of the source frame. head: [frame, middle x, y, half width, half height of hat or hood, neck from x, to x, down to y] for the five drawn directions.
 *  back: [frame, spine x, neck y, half width, hem y, true to use the right half for both (the left lies in a shield's shadow)]. arm: [frame, shoulder x, y, hand x, y, outline]. */
const CUT = {
  villager: { head: [['idle0.0', 27.5, 12, 17, 12.5, 20.5, 35.5, 31], ['idle0.1', 33.3, 11.5, 17, 12.3, 25.5, 42, 31], ['idle0.2', 24.5, 11, 17, 11.8, 17, 33, 30], ['idle0.3', 25.8, 11, 17, 11.8, 17.5, 34.5, 30], ['idle0.4', 28, 10, 17, 11.5, 20.5, 37.3, 29]], back: ['idle0.4', 28.5, 24, 15.5, 84], arm: ['villagerf.act4.2', 38, 12, 1, 11, [[0, 5], [9, 5], [28, 6], [39.5, 6], [39.5, 17], [28, 16.5], [9, 15], [0, 15]]] },
  villagerf: { head: [['idle0.0', 33, 11, 7.8, 12, 26.5, 38.5, 25], ['idle0.1', 33.4, 9, 9.6, 11, 26, 38, 22], ['idle0.2', 32.4, 7, 10.3, 10, 25, 37, 21.5], ['idle0.3', 36, 8, 8.3, 9, 30.3, 41.3, 22], ['idle0.4', 34, 8, 7.9, 9, 28, 39, 22]], back: ['idle0.4', 33, 20, 15.5, 112], arm: ['villagerf.act4.2', 38, 12, 1, 11, [[0, 5], [9, 5], [28, 6], [39.5, 6], [39.5, 17], [28, 16.5], [9, 15], [0, 15]]] },
  militia: { head: [['act4.0', 34, 8, 9.8, 9.5, 26, 40.7, 28], ['act4.1', 85.7, 8, 9.8, 9.5, 78.4, 95, 28], ['idle0.2', 40.5, 49.5, 10.3, 10, 32, 47.4, 68], ['idle0.3', 44, 67.5, 9.8, 9.6, 36, 51, 85.5], ['idle0.4', 43, 80, 9.8, 9.6, 35, 51.6, 97]], back: ['idle0.4', 42.5, 92, 15, 150, true], arm: ['militia.act4.1', 70, 21, 50, 58, [[46, 60], [46, 54], [56, 30], [64, 16], [75, 15], [73, 27], [62, 44], [54, 60]]] },
  spearman: { head: [['act4.0', 34.3, 11.5, 14.9, 12.3, 27, 42, 27], ['act4.1', 85.4, 11.5, 14.7, 12.3, 78, 93, 27], ['idle0.2', 39, 48.5, 14.7, 11.2, 33, 47, 64], ['idle0.3', 43.3, 66.5, 14.5, 11.2, 36, 52, 82], ['idle0.4', 42.5, 78.5, 14.2, 10.9, 35, 51, 96]], back: ['idle0.4', 42.5, 92, 15, 152, true], arm: ['spearman.act4.1', 70, 21, 51, 58, [[46, 60], [46, 54], [56, 30], [64, 16], [72, 17], [70, 30], [62, 44], [54, 60]]] },
  archer: { head: [['idle0.0', 32.6, 13, 10, 14, 23, 42, 31], ['idle0.1', 32.2, 13, 10.3, 14, 23, 42, 30], ['idle0.2', 49.8, 12, 10.9, 13, 40, 60, 27], ['idle0.3', 43, 12, 10.5, 12.2, 34, 53, 27], ['idle0.4', 38.3, 27, 10, 11.6, 29, 48, 41]], back: ['idle0.4', 38.5, 38, 15.5, 97], arm: ['archer.act3.2', 46, 49, 4, 37, [[2.5, 33], [9, 33], [24, 39], [46, 42], [50, 49], [47, 56], [38, 55], [22, 49], [9, 42], [2.5, 41]]] },
  scout: { head: [['idle0.0', 38, 14, 10, 14.5, 28, 49, 32], ['idle0.1', 41, 13, 10.4, 14, 31, 52, 30], ['idle0.2', 62, 13, 10.8, 14, 53, 73, 29], ['idle0.3', 48.7, 14, 10.6, 12.6, 38, 59, 31], ['idle0.4', 27.4, 12, 10.3, 12.6, 16, 38, 29]], back: ['idle0.4', 26, 27, 16.5, 82], arm: ['scout.idle0.0', 56, 31, 51, 68, [[50, 29], [54, 27], [60, 30], [65, 42], [64, 54], [55, 71], [47, 69], [52, 60], [55, 48]]] },
}
const STROKE = 12, TREAD = 8, SIZE = 1024

const paint = async ({ kind, cut, sheets, STROKE, TREAD, SIZE }) => {
  const pics = {}; for (const [id, q] of Object.entries(sheets)) pics[id] = { frames: q.frames, im: await Promise.all(q.files.map(async s => { const m = new Image(); m.src = s; await m.decode(); return m })) }
  /** One source frame as bare numbers, read softly between its pixels. */
  const read = name => { const who = name.split('.').length === 3 ? name.split('.')[0] : kind, at = name.split('.').slice(-2).join('.'), q = pics[who], [p, x, y, w, h] = q.frames[`${who}.azure.${at}`], c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(q.im[p], x, y, w, h, 0, 0, w, h); const d = g.getImageData(0, 0, w, h).data
    return (u, v, o) => { u -= .5; v -= .5; const i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j; o[0] = o[1] = o[2] = o[3] = 0; for (const [m, n, f] of [[i, j, (1 - a) * (1 - b)], [i + 1, j, a * (1 - b)], [i, j + 1, (1 - a) * b], [i + 1, j + 1, a * b]]) if (m >= 0 && n >= 0 && m < w && n < h) { const k = (n * w + m) * 4, z = d[k + 3] * f; o[0] += d[k] * z; o[1] += d[k + 1] * z; o[2] += d[k + 2] * z; o[3] += z } if (o[3] > 0) { o[0] /= o[3]; o[1] /= o[3]; o[2] /= o[3] } o[3] /= 255; return o } }
  const inside = (P, x, y) => { let r = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) if (P[i][1] > y !== P[j][1] > y && x < (P[j][0] - P[i][0]) * (y - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]) r = !r; return r }
  const S = Math.sin(40 * Math.PI / 180), C = Math.cos(40 * Math.PI / 180), W = 150, H = 120, X0 = 75, Y0 = 66, K = 3, smooth = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t) }
  const heads = cut.head.map(h => read(h[0])), back = read(cut.back[0]), arm = read(cut.arm[0]), px = [0, 0, 0, 0]
  // soft random spots, for foam where the water touches him
  const spot = (i, j) => { const q = Math.sin(i * 127.1 + j * 311.7) * 43758.5453; return q - Math.floor(q) }, grain = (x, y) => { const i = Math.floor(x), j = Math.floor(y), a = smooth(0, 1, x - i), b = smooth(0, 1, y - j); return (spot(i, j) * (1 - a) + spot(i + 1, j) * a) * (1 - b) + (spot(i, j + 1) * (1 - a) + spot(i + 1, j + 1) * a) * b }
  /** One picture. dir: 0 towards us, 2 to the left, 4 away. t: 0 to 1 through the stroke. */
  const frame = (dir, t, tread) => {
    const w = W * K, h = H * K, col = new Float32Array(w * h * 3), al = new Float32Array(w * h), dep = new Float32Array(w * h).fill(-1e9), a = (dir * 45 + 90) * Math.PI / 180, gx = Math.cos(a), gy = Math.sin(a), rx = -gy, ry = gx, T = t * Math.PI * 2, wave = Math.sin(T)
    // f forward, r to his right, u above the water: put one speck of paint there. What is under water fades out.
    const dot = (f, r, u, c, shade, alpha, near = 0) => { const X = gx * f + rx * r, Y = gy * f + ry * r, sx = Math.floor((X0 + X) * K), sy = Math.floor((Y0 + Y * S - u * C) * K); if (sx < 0 || sy < 0 || sx >= w || sy >= h) return; const i = sy * w + sx, z = Y * C + u * S + near, wet = u, fade = wet > 1 ? 1 : wet > -2 ? .42 + .58 * smooth(-2, 1, wet) : .42 * Math.max(0, 1 - (-2 - wet) / 13), v = alpha * fade; if (v < .02 || z < dep[i]) return; dep[i] = z; const dim = shade * (wet < 0 ? .8 : 1), edge = Math.max(0, 1 - Math.abs(wet + .3) / 1.7) * smooth(.35, .7, grain(sx / K / 4.2, sy / K / 2.8 + t * 5)) * .75; col[i * 3] = c[0] * dim + (232 - c[0] * dim) * edge; col[i * 3 + 1] = c[1] * dim + (242 - c[1] * dim) * edge; col[i * 3 + 2] = c[2] * dim + (243 - c[2] * dim) * edge; al[i] = Math.max(v, edge * .9) }
    const roll = tread ? wave * .05 : wave * .36, pitch = tread ? 1.02 : .2, bob = tread ? Math.sin(T) * 1 : Math.sin(T * 2) * .8, sf = tread ? 1 : 11, su = (tread ? 2.4 : 2.2) + bob
    // the back, rounded, sloping down towards the feet; legs kick
    const [, bx, by, bw, hem, twin] = cut.back, legs = tread ? 0 : 24
    for (let v = -3; v < hem - by + legs; v += .22) for (let q = -bw; q <= bw; q += .22) {
      const top = v < 5 ? bw * (.55 + .45 * smooth(-3, 5, v)) : bw; if (Math.abs(q) > top) continue; back(bx + (twin ? Math.abs(q) : q), by + v, px); if (px[3] < .5) continue
      const n = q / bw, thick = 7.5 * Math.sqrt(Math.max(0, 1 - n * n)), far = v * (tread ? .9 : .82), kick = v > hem - by ? Math.sin(T * 3 + (q > 0 ? 0 : Math.PI)) * 5.5 * (v - hem + by) / legs + 2 : 0
      const r = q * Math.cos(roll) + thick * Math.sin(roll), up = thick * Math.cos(roll) - q * Math.sin(roll) - 3, f = sf - far * Math.cos(pitch) + (tread ? -up * .85 : 0), u = su + up * (tread ? .45 : 1) - far * Math.sin(pitch) + kick
      dot(f, r, u, px, .84 + .22 * (thick / 7.5) + (dir < 2 ? -.03 : .03), 1) }
    // two arms, half a stroke apart: over the water with a bent elbow, in ahead, and back underneath
    const [, ax, ay, hx, hy, line] = cut.arm, L = Math.hypot(hx - ax, hy - ay), ux = (hx - ax) / L, uy = (hy - ay) / L
    for (const side of [1, -1]) {
      const p = ((t + (side > 0 ? 0 : .5)) % 1 + 1) % 1, over = p < .56, g = over ? p / .56 : (p - .56) / .44, e = g * g * (3 - 2 * g) * .5 + g * .5; let A, B
      if (tread) { const s = Math.sin(T + (side > 0 ? 0 : .6)) * .45, k = .95 + s; A = [Math.cos(k) * .8, side * Math.sin(k), -.13]; B = [Math.cos(k - .9) * .9, side * Math.sin(k - .9), .02 + .12 * s] }
      else { const th = over ? Math.PI * (1.0 - e * 1.02) : -Math.PI * .02 - e * Math.PI * .98, tb = th - (over ? .55 * Math.sin(Math.PI * g) : -.35 * Math.sin(Math.PI * g)); A = [Math.cos(th), side * (over ? .34 * Math.sin(Math.PI * g) + .06 : .05), Math.sin(th)]; B = [Math.cos(tb), side * (over ? .2 * Math.sin(Math.PI * g) : -.1), Math.sin(tb)] }
      for (const q of [A, B]) { const m = Math.hypot(...q); q[0] /= m; q[1] /= m; q[2] /= m } const half = 19, sr = side * 12.5 * Math.cos(roll), sh = su + 1 - side * 12.5 * Math.sin(roll), flat = q => { const x = gx * q[0] + rx * q[1], y = (gy * q[0] + ry * q[1]) * S - q[2] * C, m = Math.hypot(x, y) || 1; return [-y / m, x / m] }, NA = flat(A), NB = flat(B)
      for (let s = -3; s < L + 5; s += .2) for (let q = -9; q <= 9; q += .2) {
        const U = ax + ux * s - uy * q, V = ay + uy * s + ux * q; if (!inside(line, U, V)) continue; arm(U, V, px); if (px[3] < .55) continue
        const s1 = Math.min(s, half) * 38 / L, s2 = Math.max(0, s - half) * 38 / L, m = smooth(half - 5, half + 5, s), N = [NA[0] + (NB[0] - NA[0]) * m, NA[1] + (NB[1] - NA[1]) * m], o = q * 1.08, F = sf - 2 + A[0] * s1 + B[0] * s2, R = sr + A[1] * s1 + B[1] * s2, u = sh + A[2] * s1 + B[2] * s2, X = N[0] * o, Y = N[1] * o
        // sideways across the arm is sideways on the picture, so turn it back into places in the world
        dot(F + (gx * X + gy * Y * .6), R + (rx * X + ry * Y * .6), u - Y * .8, px, 1.02, 1, 3.5 - Math.abs(q) * .3) } }
    // the head, held up, nodding with each stroke
    const [, cx, cy, hw, hh, n0, n1, n1y] = cut.head[dir], tip = (tread ? .02 : .13) * gx + wave * (tread ? .03 : .09), hf = sf + (tread ? 3 : 11), hu = su + (tread ? 8 : 5.5) + hh * .35, ct = Math.cos(tip), st = Math.sin(tip)
    for (let y = -hh - 1; y < n1y - cy; y += .2) for (let x = -hw - 1; x <= hw + 1; x += .2) {
      const U = cx + x, V = cy + y, on = (x / hw) ** 2 + (y / hh) ** 2 <= 1.03 || y > 0 && U > n0 && U < n1; if (!on) continue; heads[dir](U, V, px); if (px[3] < .55) continue
      const X = x * ct - y * st, Y = x * st + y * ct, u = hu - Y / C; const F = hf + gx * X, R = rx * X; dot(F, R, u , px, 1.03, 1, 6 + (1 - Math.abs(x) / hw) * 3) }
    // shrink to the finished size
    const out = new ImageData(W, H), o = out.data; for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { let R = 0, G = 0, B = 0, A = 0; for (let j = 0; j < K; j++) for (let i = 0; i < K; i++) { const k = (y * K + j) * w + x * K + i, z = al[k]; R += col[k * 3] * z; G += col[k * 3 + 1] * z; B += col[k * 3 + 2] * z; A += z } if (A) { const k = (y * W + x) * 4; o[k] = R / A; o[k + 1] = G / A; o[k + 2] = B / A; o[k + 3] = 255 * A / K / K } }
    return out
  }
  const all = []; for (let d = 0; d < 5; d++) { for (let i = 0; i < STROKE; i++) all.push([`swim${i}.${d}`, frame(d, i / STROKE, false)]); for (let i = 0; i < TREAD; i++) all.push([`tread${i}.${d}`, frame(d, i / TREAD, true)]) }
  // trim and pack
  const box = all.map(([k, m]) => { let a = W, b = H, c = 0, e = 0; for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (m.data[(y * W + x) * 4 + 3] > 8) { a = Math.min(a, x); b = Math.min(b, y); c = Math.max(c, x); e = Math.max(e, y) } return { k, m, a, b, w: c - a + 1, h: e - b + 1 } }).sort((p, q) => q.h - p.h)
  let x = 0, y = 0, row = 0; for (const q of box) { if (x + q.w + 2 > SIZE) { x = 0; y += row + 2; row = 0 } q.x = x; q.y = y; x += q.w + 2; row = Math.max(row, q.h) } const c = document.createElement('canvas'); c.width = SIZE; c.height = y + row; const g = c.getContext('2d'), frames = {}
  for (const q of box) { g.putImageData(q.m, q.x - q.a, q.y - q.b, q.a, q.b, q.w, q.h); frames[`${kind}.azure.${q.k}`] = [0, q.x, q.y, q.w, q.h, X0 - q.a, Y0 - q.b, .5294] }
  return { url: c.toDataURL('image/webp', .86), frames, size: [c.width, c.height] }
}

const b = await chromium.launch({ channel: 'chrome' }), p = await b.newPage(), index = {}
p.on('pageerror', e => console.log(e.message))
for (const [kind, cut] of Object.entries(CUT)) {
  const sheets = Object.fromEntries([...new Set([kind, cut.arm[0].split('.')[0]])].map(k => [k, { frames: people[`${k}.azure`].frames, files: people[`${k}.azure`].files.map(f => 'data:image/webp;base64,' + fs.readFileSync(join(ART, f)).toString('base64')) }]))
  const r = await p.evaluate(paint, { kind, cut, sheets, STROKE, TREAD, SIZE }), data = Buffer.from(r.url.split(',')[1], 'base64'); fs.writeFileSync(join(OUT, `swim_${kind}.webp`), data); index[`swim_${kind}.azure`] = { files: [`swim_${kind}.webp`], frames: r.frames }; console.log(kind, r.size.join('x'), Math.round(data.length / 1024) + ' KB')
}
fs.writeFileSync(join(OUT, 'swim.json'), JSON.stringify(index)); await b.close()
