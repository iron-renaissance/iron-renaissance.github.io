import { expect, test as base, type Page } from '@playwright/test'
import { press } from './press.ts'
import { existsSync } from 'node:fs'
import { MAPS, READY } from '../src/game/data.ts'

/** The New Game page, the rival King, hunting, saving and the Dictionary. Any console error fails the test. */
const test = base.extend({
  page: async ({ page }, use) => {
    const errors: string[] = []
    page.on('pageerror', e => errors.push(e.message)); page.on('console', m => { if (m.type() === 'error') errors.push(m.text()) })
    await use(page); expect(errors).toEqual([])
  },
})
test.setTimeout(120_000)
const settings = async (page: Page) => { await page.goto('/'); await page.getByRole('button', { name: 'New Game' }).click(); await expect(page.locator('.maps [data-set="map"]')).toHaveCount(READY.length) }
const set = (page: Page, id: string, v: unknown) => page.locator(`[data-set="${id}"][data-v=${JSON.stringify(JSON.stringify(v))}]`).first()
const ready = (page: Page) => page.waitForFunction(() => (window as any).ir?.battle?.world?.s.time > .05, null, { timeout: 90_000 })
const begin = async (page: Page) => { await page.getByRole('button', { name: /Begin Battle/ }).click(); await ready(page) }
const run = <T>(page: Page, js: string) => page.evaluate(`(() => { const b = ir.battle, W = b.world, S = W.s, tc = W.tc(0); ${js} })()`) as Promise<T>
/** Stop the clock of the match, so a busy computer cannot change the result. The test moves time itself. */
const hold = (page: Page) => run(page, 'b.paused = true')
const pass = (page: Page, seconds: number) => run(page, `for (let i = 0; i < ${seconds * 20}; i++) W.step(); return 0`)

test('every setting on the New Game page reaches the battle', async ({ page }) => {
  await settings(page); const want = { mode: 'Conquest', map: 'Twin Lakes', me: 'dragon', rival: 'bear', difficulty: 'Hard', prep: 10, supply: 'Rich', town: 2, band: 8, limit: 400, open: true }, extra = { speed: 'Fast', talk: false }
  const supply = await page.locator('[data-set="supply"]').evaluateAll(l => l.map(e => JSON.parse((e as HTMLElement).dataset.v!) as string)), level = await page.locator('[data-set="difficulty"]').evaluateAll(l => l.map(e => JSON.parse((e as HTMLElement).dataset.v!) as string))
  expect(level).toHaveLength(6); want.supply = supply.at(-1)!; want.difficulty = level[3]
  for (const [k, v] of Object.entries({ ...want, ...extra })) { await press(set(page, k, v)); await expect(set(page, k, v)).toHaveAttribute('aria-pressed', 'true') }
  await begin(page); expect(await run(page, 'return S.setup')).toMatchObject(want); expect(await run(page, 'return b.speed')).toBe('Fast')
  expect(await run<number>(page, 'return S.teams[0].tier')).toBe(2); expect(await run<number>(page, `return S.units.filter(u => !u.team && !['villager', 'king'].includes(u.t)).length`)).toBeGreaterThanOrEqual(10); expect(await run<number>(page, 'return W.seen.filter(c => c).length / W.seen.length')).toBeGreaterThan(.95)
})

test('changing the map keeps the same page: nothing is rebuilt or reloaded', async ({ page }) => {
  await settings(page); await page.evaluate(() => { const w = window as any; w.kept = [...document.querySelectorAll('#menu dialogue, #menu .preview, #menu .preview img, #menu .maps button')]; w.mark = 1 })
  const all = await page.locator('.maps [data-set="map"]').evaluateAll(l => l.map(e => JSON.parse((e as HTMLElement).dataset.v!) as string)), names = all; for (const n of all) expect(existsSync(`public/art/card_${MAPS[n].file}.webp`), n).toBe(true); expect(new Set(all).size).toBe(READY.length); expect(names.length).toBeGreaterThan(5)
  for (const n of names) {
    await press(set(page, 'map', n)); await expect(page.locator('.preview .place')).toHaveText(n); await expect(page.locator('.preview img.on')).toHaveCount(1)
    expect(await page.locator('.preview img.on').evaluate(async i => { await (i as HTMLImageElement).decode(); return (i as HTMLImageElement).naturalWidth })).toBeGreaterThan(100)
  }
  expect(await page.evaluate(() => (window as any).mark === 1 && (window as any).kept.every((e: Element) => e.isConnected))).toBe(true)
  for (const n of names) await press(set(page, 'map', n), { delay: 0 }); await expect(page.locator('.preview .place')).toHaveText(names.at(-1)!); expect(await page.evaluate(() => performance.getEntriesByType('navigation').length)).toBe(1)
})

test('settings are remembered after a refresh, and two kings never share a crown', async ({ page }) => {
  await settings(page); await press(set(page, 'map', 'Storm Coast')); await press(set(page, 'prep', 20)); await press(set(page, 'me', 'bear')); await press(set(page, 'rival', 'bear'))
  const p = await page.evaluate(() => JSON.parse(localStorage.getItem('irPrefs')!)); expect(p.rival).toBe('bear'); expect(p.me).not.toBe('bear')
  await page.reload(); await page.getByRole('button', { name: 'New Game' }).click(); await expect(set(page, 'prep', 20)).toHaveAttribute('aria-pressed', 'true'); await expect(set(page, 'map', 'Storm Coast')).toHaveAttribute('aria-pressed', 'true')
})

test('hunting: archers bring down an animal and a villager carries the meat home', async ({ page }) => {
  await settings(page); await press(set(page, 'mode', 'Conquest')); await press(set(page, 'prep', 20)); await begin(page); await hold(page)
  const prey = await run<{ id: number; x: number; y: number } | null>(page, `const n = S.nodes.filter(n => n.k === 'beast' && !n.dead).sort((p, q) => Math.hypot(p.x - tc.x, p.y - tc.y) - Math.hypot(q.x - tc.x, q.y - tc.y))[0]; if (!n) return null; const u = [0, 1, 2].map(i => W.addUnit('archer', 0, n.x + 8, n.y + i * 1.5)), v = W.addUnit('villager', 0, n.x + 10, n.y + 6); W.step(); b.input.select(u.map(q => q.id)); b.r.look(n.x, n.y); window.hunters = u.map(q => q.id); window.porter = v.id; return { id: n.id, x: n.x, y: n.y }`); expect(prey).not.toBeNull()
  await page.waitForTimeout(400); const [x, y] = await run<[number, number]>(page, `const n = S.nodes.find(q => q.id === ${prey!.id}); return b.r.toScreen(n.x, n.y, .6)`); await page.mouse.move(x, y); await page.mouse.click(x, y, { button: 'right' })
  expect(await run<string[]>(page, `return window.hunters.map(i => W.uid.get(i).o?.k)`)).toEqual(['hunt', 'hunt', 'hunt'])
  // animals of a herd may stand on top of each other: follow the one that was really clicked
  const { ids, near } = await run<{ ids: number[]; near: number }>(page, `const ids = [...new Set(window.hunters.map(i => W.uid.get(i).o.id))], n = S.nodes.find(q => q.id === ids[0]), p = S.nodes.find(q => q.id === ${prey!.id}); return { ids, near: n.k === 'beast' ? Math.hypot(n.x - p.x, n.y - p.y) : 99 }`); expect(ids).toHaveLength(1); expect(near).toBeLessThan(2.5)
  await pass(page, 40); expect(await run<boolean>(page, `const n = S.nodes.find(q => q.id === ${ids[0]}); return !n || !!n.dead`)).toBe(true)
  const food = await run<number>(page, 'return S.teams[0].res.food'); await pass(page, 90); expect(await run<number>(page, 'return S.teams[0].res.food')).toBeGreaterThan(food)
})

for (const talk of [true, false]) test(`the rival King ${talk ? 'speaks at the start, by name' : 'stays silent when his messages are off'}`, async ({ page }) => {
  await settings(page); await press(set(page, 'mode', 'Conquest')); await press(set(page, 'rival', 'bear')); await press(set(page, 'talk', talk)); const name = await page.evaluate(async () => (window as any).ir ? document.querySelector('.side.rival h3')?.textContent ?? '' : ''); await begin(page)
  const box = page.locator('#q-rival'); if (talk) { await expect(box).toBeVisible({ timeout: 40_000 }); await expect(box.locator('p')).not.toBeEmpty(); if (name) await expect(box).toContainText(name); await expect(box).toBeInViewport({ ratio: 1 }) }
  else { await page.waitForFunction(() => (window as any).ir.battle.world.s.time > 12, null, { timeout: 60_000 }); await expect(box).toBeHidden() }
})

test('Save and quit on a wide window, then Continue where it stopped', async ({ page }) => {
  await page.setViewportSize({ width: 2000, height: 900 }); await settings(page); await begin(page); await pass(page, 30); await page.locator('[data-a="menu"]').click(); const quit = page.getByRole('button', { name: 'Save and quit' }); await expect(quit).toBeInViewport({ ratio: 1 })
  const t = await run<number>(page, 'return S.time'); await quit.click(); for (const n of ['Continue', 'New Game', 'Settings']) await expect(page.getByRole('button', { name: n, exact: true })).toBeInViewport({ ratio: 1 })
  await page.getByRole('button', { name: 'Continue' }).click(); await ready(page); const again = await run<number>(page, 'return S.time'); expect(again).toBeGreaterThanOrEqual(t); expect(again).toBeLessThan(t + 30)
})

test('save and quit, then load again works, three times in a row', async ({ page }) => {
  await settings(page); await press(set(page, 'map', 'Twin Lakes')); await press(set(page, 'me', 'crescent')); await begin(page); await pass(page, 30); const sum = `return { map: S.setup.map, me: S.setup.me, folk: S.units.filter(u => !u.team).length, homes: S.blds.length, food: Math.floor(S.teams[0].res.food / 200) }`
  for (let i = 0; i < 3; i++) {
    await hold(page); const was = await run(page, sum); await page.locator('[data-a="menu"]').click(); await page.getByRole('button', { name: 'Save and quit' }).click(); await page.getByRole('button', { name: 'Load Game' }).click(); await page.locator('[data-go^="slot"]').first().click()
    await page.waitForFunction(() => (window as any).ir?.battle?.world && (document.querySelector('#menu') as HTMLElement).hidden, null, { timeout: 90_000 }); expect(await run(page, sum)).toEqual(was); await expect(page.locator('#hud')).toBeVisible()
  }
})

for (const map of READY) test(`${map} opens with land, a town and people on dry ground`, async ({ page }) => {
  await settings(page); await press(set(page, 'map', map)); await press(set(page, 'band', 22)); await begin(page); await hold(page); expect(await run(page, 'return S.setup.map')).toBe(map); expect(await run<number>(page, 'return b.r.land.loaded')).toBeGreaterThan(0)
  expect(await run(page, `return [0, 1].map(t => !!W.tc(t) && !!W.king(t) && S.units.filter(u => u.team === t).length > 20)`)).toEqual([true, true]); expect(await run<number>(page, `return S.units.filter(u => !Number.isFinite(u.x) || !u.in && !W.grid.openAt(u.x, u.y, u.team)).length`)).toBe(0)
  // the picture on the screen is not black where the town stands
  const shot = await page.screenshot(); expect(shot.byteLength).toBeGreaterThan(400_000)
})

test('a refresh in the middle of a battle loses nothing', async ({ page }) => {
  await settings(page); await begin(page); await pass(page, 45); const was = await run<{ t: number; n: number }>(page, 'return { t: S.time, n: S.units.length }'); await page.reload(); await page.getByRole('button', { name: 'Continue' }).click(); await ready(page)
  const now = await run<{ t: number; n: number }>(page, 'return { t: S.time, n: S.units.length }'); expect(now.t).toBeGreaterThanOrEqual(was.t); expect(now.n).toBeGreaterThanOrEqual(was.n)
})

test('a battle saved before the six kingdoms still opens, even on a map that appears late', async ({ page }) => {
  await settings(page); await press(set(page, 'map', 'Storm Coast')); await begin(page); await pass(page, 20)
  await run(page, `b.save(1); b.act('quit')`); const bytes = await page.evaluate(() => { const s = JSON.parse(localStorage.getItem('irSave1')!); for (const k of ['me', 'rival', 'prep', 'town', 'band', 'limit', 'open']) delete s.s.setup[k]; localStorage.setItem('irSave1', JSON.stringify(s)); localStorage.removeItem('irSave0'); return localStorage.getItem('irSave1')!.length }); console.log(`one saved battle: ${(bytes / 1000).toFixed(0)} kB`); expect(bytes * 4).toBeLessThan(4_500_000)
  await page.addInitScript(() => { const f = window.fetch; window.fetch = (u: any, o?: any) => o?.method === 'HEAD' ? new Promise(d => setTimeout(() => d(f(u, o)), 4000)) : f(u, o) })
  await page.reload(); await page.getByRole('button', { name: 'Continue' }).click(); await ready(page); await expect(page.locator('#hud')).toBeVisible(); expect(await run<number>(page, 'return S.time')).toBeGreaterThan(19)
})

test('Save and quit warns when the browser cannot save', async ({ page }) => {
  await settings(page); await begin(page); await page.evaluate(() => { Storage.prototype.setItem = () => { throw new Error('full') } }); await page.locator('[data-a="menu"]').click(); await page.getByRole('button', { name: 'Save and quit' }).click()
  await expect(page.getByRole('heading', { name: 'Not Saved' })).toBeVisible(); await page.getByRole('button', { name: 'Keep playing' }).click(); await expect(page.locator('#hud')).toBeVisible()
})

test('the loading picture names the battle, and its bar only moves forward', async ({ page }) => {
  await settings(page); await press(set(page, 'map', 'Stone Pass')); await page.evaluate(() => { const w = window as any; w.bar = []; const go = () => { const e = document.querySelector('#menu .loading'); if (e) w.bar.push([+(e.getAttribute('aria-valuenow') ?? 0), e.textContent]); requestAnimationFrame(go) }; go() }); await begin(page)
  const bar = await page.evaluate(() => (window as any).bar as [number, string][]); expect(bar.length).toBeGreaterThan(2); expect(bar[0][1]).toContain('Stone Pass'); for (let i = 1; i < bar.length; i++) expect(bar[i][0]).toBeGreaterThanOrEqual(bar[i - 1][0]); expect(new Set(bar.map(b => b[0])).size).toBeGreaterThan(3)
})

test('Dictionary: search finds, opens and forgets', async ({ page }) => {
  await page.goto('/'); await page.getByRole('button', { name: 'Dictionary' }).click(); const find = page.getByRole('searchbox'), names = page.locator('.book .scroll .key'); await find.fill('trebuchet'); await expect(names.first()).toHaveText('Trebuchet'); await expect(find).toBeFocused()
  await names.first().click(); await expect(page.locator('.page h3')).toHaveText('Trebuchet'); await expect(page.locator('.page img.plate')).toBeVisible(); await find.fill('zzzz'); await expect(page.locator('.book .scroll')).toContainText('Nothing found'); await find.fill(''); await expect.poll(() => names.count()).toBeGreaterThan(5)
  for (const w of ['Preparation time', 'Decree', 'House', 'King']) { await find.fill(w); await expect(names.filter({ hasText: w }).first()).toBeVisible() }
})

test('Quick Battle starts a fight at once, on a finished map, and keeps the choices on the page', async ({ page }) => {
  await page.goto('/'); await page.getByRole('button', { name: 'New Game' }).click()
  const before = await page.evaluate(() => localStorage.getItem('irPrefs')); await page.getByRole('button', { name: 'Quick Battle' }).click()
  await page.waitForFunction(() => (window as any).ir?.battle?.world?.s.time > .05, null, { timeout: 90000 })
  const s = await page.evaluate(() => { const W = (window as any).ir.battle.world, S = W.s; return { prep: S.setup.prep, me: S.setup.me, rival: S.setup.rival, map: S.setup.map, army: S.units.filter((u: any) => u.team === 0 && u.t !== 'villager' && u.t !== 'king').length, town: W.tc(0).tier } })
  expect(existsSync(`public/art/map_${MAPS[s.map].file}.json`)).toBe(true); expect(READY).toContain(s.map); expect(s.prep).toBe(0); expect(s.me).not.toBe(s.rival); expect(s.army).toBeGreaterThanOrEqual(10); expect(s.town).toBe(2); expect(await page.evaluate(() => localStorage.getItem('irPrefs'))).toBe(before)
})

test('weather and night: the switch brings a sky with a sign', async ({ page }) => {
  await page.goto('/'); await page.getByRole('button', { name: 'New Game' }).click(); await press(page.locator('[data-flip="weather"]')); await page.getByRole('button', { name: /Begin Battle/ }).click()
  await page.waitForFunction(() => (window as any).ir?.battle?.world?.s.time > .5, null, { timeout: 90_000 }); const sign = page.locator('#hud .sky'); await expect(sign).toContainText(/(Rain|Fog|Night) in \d/)
  const left = await sign.textContent(), [m, s] = left!.match(/(\d+):(\d+)/)!.slice(1).map(Number); await page.evaluate(t => { const W = (window as any).ir.battle.world; W.s.time += t }, m * 60 + s + 15)
  await expect(sign).toHaveClass(/now/, { timeout: 10_000 }); await expect(sign).toContainText(/(Rain|Fog|Night) · \d/); await expect.poll(() => page.evaluate(() => (window as any).ir.battle.world.air.sight + (window as any).ir.battle.world.air.reach)).toBeLessThan(2)
})

test('an extra rule that is on can still be read when the mouse has left it', async ({ page }) => {
  await page.goto('/'); await page.getByRole('button', { name: 'New Game' }).click(); const b = page.locator('[data-flip="heroes"]'); await press(b); await page.mouse.move(5, 5); await expect(b).toHaveAttribute('aria-pressed', 'true')
  expect(await b.evaluate(e => getComputedStyle(e).backgroundImage)).toContain('gradient')
})
test('heroes: the general stands ready, and C sounds the charge once', async ({ page }) => {
  await page.goto('/'); await page.getByRole('button', { name: 'New Game' }).click(); await press(page.locator('[data-flip="heroes"]')); await page.getByRole('button', { name: /Begin Battle/ }).click(); await page.waitForFunction(() => (window as any).ir?.battle?.world?.s.time > .5, null, { timeout: 90_000 })
  await page.evaluate(() => { const b = (window as any).ir.battle; b.input.select([b.world.hero(0).id]) }); await expect(page.locator('#hud .card h2')).toHaveText('Sir Edmund'); await page.keyboard.press('c')
  await expect.poll(() => page.evaluate(() => (window as any).ir.battle.world.ready('charge'))).toBeGreaterThan(40); await expect(page.locator('[data-a="wall"]')).toBeEnabled()
})
test('How to Play: every lesson opens with a picture, and its words lead into the Dictionary', async ({ page }) => {
  await page.goto('/'); await page.getByRole('button', { name: 'How to Play' }).click(); const keys = page.locator('.guide .scroll .key'), n = await keys.count(); expect(n).toBeGreaterThan(35)
  for (let i = 0; i < n; i++) { const name = await keys.nth(i).textContent(); await keys.nth(i).click(); await expect(page.locator('.guide .page h3')).toHaveText(name!); await expect(page.locator('.guide .page .plate')).toBeVisible(); expect(await page.locator('.guide .page p').count()).toBeGreaterThan(0) }
  await keys.filter({ hasText: 'Heroes' }).click(); await expect(page.locator('.guide .page')).toContainText('Shield wall'); await page.getByRole('button', { name: 'Next Lesson' }).click(); await expect(page.locator('.guide .page h3')).toHaveText('Saving and results')
  await keys.filter({ hasText: 'Cavalry' }).click(); await page.locator('.guide .page .link').first().click(); await expect(page.getByRole('heading', { name: 'Dictionary' })).toBeVisible()
})
test('New Game has sections: one at a time, and the line below sums up the choices', async ({ page }) => {
  await settings(page); const say = page.locator('.setup .say'), tabs = page.getByRole('tab'); await expect(tabs).toHaveText(['Way to play', 'Map', 'Kingdoms', 'Start', 'Extra rules'])
  for (const n of ['Map', 'Kingdoms', 'Start', 'Extra rules', 'Way to play']) { await page.getByRole('tab', { name: n }).click(); await expect(page.locator('.part:visible')).toHaveCount(1); await expect(page.getByRole('tabpanel')).toHaveAttribute('data-part', n); expect(await page.locator('.setup .mid').evaluate(e => e.scrollHeight - e.clientHeight), n).toBeLessThan(3); await expect(page.getByRole('button', { name: 'Begin Battle' })).toBeInViewport({ ratio: .999 }) /* Chrome rounds a whole button to .99999994 */ }
  for (const m of ['Green Plains', READY.at(-1)!]) { await press(set(page, 'map', m)); for (const l of await page.locator('.setup .tabs .key, #menu dialogue > nav:last-child .key').all()) expect(await l.evaluate(e => { const r = e.getBoundingClientRect(); return [.2, .5, .8].every(f => e.contains(document.elementFromPoint(r.x + r.width / 2, r.y + r.height * f))) }), `${m}: nothing lies over ${await l.textContent()}`).toBe(true) }
  await expect(page.locator('[data-set="siege"]').first()).toBeHidden(); await press(set(page, 'mode', 'Castle Siege')); await expect(page.locator('[data-set="siege"]').first()).toBeVisible(); await press(set(page, 'map', 'Twin Lakes')); await press(page.locator('[data-flip="forts"]')); await expect(say).toContainText('Castle Siege on Twin Lakes'); await expect(say).toContainText('1 extra rule on')
})
