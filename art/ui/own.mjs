// Small pictures of the machine parts for the workshop window. Run from the game folder after packing: node ../art/ui/own.mjs
// art/own/<part>.webp: all on the same frame, so they can be stacked (half size, the ground point at 50%, 62%). art/own/i_<part>.webp: the part alone.
import { createRequire } from 'module'; import fs from 'fs'
const { chromium } = createRequire(process.cwd() + '/package.json')('@playwright/test'), A = 'public/art', d = JSON.parse(fs.readFileSync(A + '/own.json', 'utf8')), b = await chromium.launch({ channel: 'chrome' }), p = await b.newPage()
const src = d.files.map(f => 'data:image/webp;base64,' + fs.readFileSync(`${A}/${f}`).toString('base64')); fs.mkdirSync(A + '/own', { recursive: true })
for (const [k, q] of Object.entries(d.frames)) {
  if (!k.endsWith('.idle0.1')) continue; const n = k.split('.')[0].slice(4)
  const out = await p.evaluate(async ([src, q]) => { const i = new Image(); i.src = src; await i.decode(); const [, x, y, w, h, ax, ay, k = 1] = q, s = k * 33 / 36, draw = (W, f) => { const c = document.createElement('canvas'); c.width = c.height = W; const g = c.getContext('2d'); g.imageSmoothingQuality = 'high'; f(g); return c.toDataURL('image/webp', .88).split(',')[1] }; return [draw(240, g => g.drawImage(i, x, y, w, h, 120 - ax * s, 149 - ay * s, w * s, h * s)), draw(96, g => { const t = Math.min(94 / w, 94 / h); g.drawImage(i, x, y, w, h, 48 - w * t / 2, 48 - h * t / 2, w * t, h * t) })] }, [src[q[0]], q])
  fs.writeFileSync(`${A}/own/${n}.webp`, Buffer.from(out[0], 'base64')); fs.writeFileSync(`${A}/own/i_${n}.webp`, Buffer.from(out[1], 'base64')); console.log(n, q.slice(3))
}
await b.close()
