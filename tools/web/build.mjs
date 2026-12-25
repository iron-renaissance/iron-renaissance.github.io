// Builds the game for the GitHub website. Run from the game folder: node ../tools/web/build.mjs
// The page is index.html at the top of the repository; code goes to game/public/web, beside the art it uses.
import fs from 'fs'; import path from 'path'; import { pathToFileURL, fileURLToPath } from 'url'
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..'), G = process.env.GAME ?? root + '/game', out = process.env.TMP_OUT ?? root + '/game/dist-web', to = root + '/game/public/web'
process.chdir(G); const v = await import(pathToFileURL(G + '/node_modules/vite/dist/node/index.js').href)
await v.build({ root: G, base: './', logLevel: 'error', build: { outDir: out, emptyOutDir: true, copyPublicDir: false, assetsDir: 'web' } })
fs.mkdirSync(to, { recursive: true }); const fresh = new Set(fs.readdirSync(out + '/web'))
for (const f of fs.readdirSync(to)) if (!fresh.has(f)) fs.unlinkSync(`${to}/${f}`)
for (const f of fresh) fs.copyFileSync(`${out}/web/${f}`, `${to}/${f}`)
fs.writeFileSync(root + '/index.html', fs.readFileSync(out + '/index.html', 'utf8').replace('<meta charset="utf-8">', '<meta charset="utf-8">\n  <base href="game/public/">')); fs.writeFileSync(root + '/.nojekyll', ''); console.log('BUILT', fresh.size, 'files')
