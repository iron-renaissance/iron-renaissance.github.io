/** Draws the oak board and the clean parchment behind the menu pages. Both repeat without a seam. Run from game/: node ../art/ui/wood.mjs */
import { createRequire } from 'module'; import { writeFileSync } from 'fs'
const { chromium } = createRequire(process.cwd() + '/package.json')('@playwright/test'), b = await chromium.launch({ channel: 'chrome' }), p = await b.newPage()
const make = (kind, w, h, q) => p.evaluate(({ kind, w, h, q }) => {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'), im = g.createImageData(w, h), d = im.data
  const R = (x, y, s) => { let n = Math.imul(x, 374761393) + Math.imul(y, 668265263) + Math.imul(s, 1274126177) | 0; n = Math.imul(n ^ n >>> 13, 1274126177); return ((n ^ n >>> 16) >>> 0) / 4294967296 }
  const noise = (x, y, nx, ny, s) => { x *= nx / w; y *= ny / h; const a = Math.floor(x), e = Math.floor(y), f = x - a, v = y - e, u = f * f * (3 - 2 * f), t = v * v * (3 - 2 * v), k = (i, j) => R((i % nx + nx) % nx, (j % ny + ny) % ny, s); return (k(a, e) * (1 - u) + k(a + 1, e) * u) * (1 - t) + (k(a, e + 1) * (1 - u) + k(a + 1, e + 1) * u) * t }
  const put = (i, r, G, B) => { d[i] = r; d[i + 1] = G; d[i + 2] = B; d[i + 3] = 255 }
  if (kind === 'oak') { const N = 5, H = h / N; for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const n = Math.floor(y / H), v = y % H, joint = [300, 760, 120, 600, 880][n], off = Math.abs(x - joint)
      const bend = noise(x, y, 5, 20, n) * 26 + noise(x, y, 14, 40, n + 9) * 8, ring = Math.sin((v + bend) * .42 + n * 2.1) * .5 + .5, fine = noise(x, y, 26, h / 2, 31), pore = noise(x, y, 60, h, 57); let l = .30 + ring * .11 + fine * .16 + (pore > .8 ? -.09 : 0) + (R(n, 1, 77) - .5) * .1 + noise(x, y, 6, 6, 99) * .09
      const edge = Math.min(v, H - v); if (edge < 5) l *= .28 + edge * .13; else if (v < 8) l *= 1.16; if (off < 3) l *= .35 + off * .2; put((y * w + x) * 4, 205 * l, 132 * l, 78 * l) } }
  else for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const cloud = noise(x, y, 3, 3, 1) * .5 + noise(x, y, 7, 7, 2) * .3 + noise(x, y, 17, 17, 3) * .2, fibre = noise(x, y, 40, h / 2, 4) * .5 + noise(x, y, w / 2, 40, 5) * .5, speck = R(x, y, 6); const l = .90 + (cloud - .5) * .16 + (fibre - .5) * .06 + (speck - .5) * .03, a = (cloud - .5) * 14; put((y * w + x) * 4, 240 * l + 6, 213 * l + a * .5, 163 * l + a * 1.6) }
  g.putImageData(im, 0, 0)
  if (kind === 'oak') { const H = h / 5, J = [300, 760, 120, 600, 880]; J.forEach((j, n) => { for (const x of [j - 20, j + 22]) for (const y of [n * H + 26, n * H + H - 26]) { g.fillStyle = '#0009'; g.beginPath(); g.arc(x + 1.5, y + 3, 7, 0, 7); g.fill(); const r = g.createRadialGradient(x - 2, y - 2.5, 0, x, y, 6.5); r.addColorStop(0, '#a79a86'); r.addColorStop(.35, '#5b5046'); r.addColorStop(1, '#1d1712'); g.fillStyle = r; g.beginPath(); g.arc(x, y, 6, 0, 7); g.fill() } }) }
  return c.toDataURL('image/webp', q).split(',')[1]
}, { kind, w, h, q })
for (const [k, w, h, q] of [['oak', 1024, 640, .8], ['parchment', 768, 768, .72]]) { const s = Buffer.from(await make(k, w, h, q), 'base64'); writeFileSync(`public/frames/${k}.webp`, s); console.log(k, s.length) }
await b.close()
