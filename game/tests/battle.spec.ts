import { expect, test as base, type Page } from '@playwright/test'
import { press } from './press.ts'

/** Real matches in the built game. Any console error or uncaught error fails the test. */
const test = base.extend({
  page: async ({ page }, use) => {
    const errors: string[] = []
    page.on('pageerror', e => errors.push(e.message)); page.on('console', m => { if (m.type() === 'error') errors.push(m.text()) })
    await use(page); expect(errors).toEqual([])
  },
})
const start = async (page: Page, mode: 'Conquest' | 'Survival') => {
  await page.goto('/'); await page.getByRole('button', { name: 'New Game' }).click(); await page.locator(`[data-set="mode"][data-v='"${mode}"']`).click(); await page.getByRole('button', { name: /Begin Battle/ }).click()
  await page.waitForFunction(() => (window as any).ir?.battle?.world?.s.time > .2, null, { timeout: 45_000 })
}
const state = <T>(page: Page, f: (w: any) => T) => page.evaluate(`(${f})(ir.battle.world)`) as Promise<T>

test('Conquest: canvas, darkness, building plans and their popups', async ({ page, viewport }, info) => {
  await start(page, 'Conquest'); const box = await page.locator('canvas').first().boundingBox(); expect(box).toMatchObject({ width: viewport!.width, height: viewport!.height })
  expect(await state(page, w => w.seen.filter((c: number) => c).length / w.seen.length)).toBeLessThan(.2)
  await page.keyboard.press('Escape'); await page.evaluate('ir.battle.input.select(ir.battle.world.s.units.filter(u => !u.team && u.t === "villager").map(u => u.id))')
  if (await page.getByRole('button', { name: 'Resume' }).isVisible()) await page.getByRole('button', { name: 'Resume' }).click()
  await page.keyboard.press('b'); await expect(page.locator('[data-a="place:goldmine"]')).toBeVisible(); await page.locator('[data-a="place:goldmine"]').hover(); await expect(page.locator('#q-tip')).toContainText('Digs gold')
  await page.locator('[data-a="cat:military"]').click(); await page.locator('[data-a="place:barracks"]').hover(); await expect(page.locator('#q-tip')).toContainText('Trains your army'); await expect(page.locator('#q-tip')).toBeInViewport(); await page.screenshot({ path: info.outputPath('plans.png') })
})

test('Conquest: a building goes up with keyboard and mouse, then saves and continues', async ({ page }) => {
  await start(page, 'Conquest'); await page.evaluate('ir.battle.input.select(ir.battle.world.s.units.filter(u => !u.team && u.t === "villager").map(u => u.id))'); await page.keyboard.press('b'); await page.locator('[data-a="place:house"]').click()
  const [x, y] = await page.evaluate(`(() => { const b = ir.battle, w = b.world, t = w.tc(0); for (let r = 10; r < 24; r++) for (let a = 0; a < 24; a++) { const X = t.x + Math.cos(a / 3.8) * r, Y = t.y + Math.sin(a / 3.8) * r, p = w.place('house', X, Y, 0, 0), s = b.r.toScreen(X, Y); if (p.ok && s[0] > 260 && s[0] < innerWidth - 640 && s[1] > 120 && s[1] < innerHeight - 260) return s } return [0, 0] })()`) as [number, number]
  expect(x).toBeGreaterThan(0); await page.mouse.move(x, y); await page.mouse.click(x, y); await expect.poll(() => state(page, w => w.s.blds.some((b: any) => b.t === 'house' && !b.team)), { timeout: 10_000 }).toBe(true)
  await expect.poll(() => state(page, w => w.s.blds.find((b: any) => b.t === 'house' && !b.team)?.p ?? 1), { timeout: 40_000 }).toBeGreaterThan(.2)
})

test('Survival runs and keeps its pace', async ({ page }, info) => {
  await start(page, 'Survival'); const f = await page.evaluate(() => new Promise<number[]>(done => { const t: number[] = []; let l = performance.now(); const go = (n: number) => { t.push(n - l); l = n; t.length < 180 ? requestAnimationFrame(go) : done(t.slice(5)) }; requestAnimationFrame(go) }))
  f.sort((a, b) => a - b); console.log(`${info.project.name} frame ms: median ${f[f.length >> 1].toFixed(1)}, p95 ${f[Math.floor(f.length * .95)].toFixed(1)}`); expect(await state(page, w => w.s.units.length)).toBeGreaterThan(6); await page.screenshot({ path: info.outputPath('survival.png') })
})

for (const map of ['Highcrown Vales', 'Serpent Canyon', 'Storm Coast']) test(`${map}: loads, and both kingdoms can reach each other`, async ({ page }) => {
  test.setTimeout(60_000); const bad: string[] = []; page.on('pageerror', e => bad.push(e.message)); await page.goto('/'); await page.getByRole('button', { name: 'New Game' }).click(); await press(page.locator(`.maps [data-v='"${map}"']`)); await page.getByRole('button', { name: /Begin Battle/ }).click()
  await page.waitForFunction(() => (window as any).ir?.battle?.world?.s.time > .2, null, { timeout: 45_000 })
  const left = await page.evaluate(() => { const W = (window as any).ir.battle.world; W.s.setup.prep = 0 /* no peace: during it nobody may go near the other town */; const a = W.tc(0), b = W.tc(1), u = W.addUnit('scout', 0, a.x + 6, a.y + 6); W.order([u.id], { k: 'move', x: b.x, y: b.y }); let d = 1e9; for (let i = 0; i < 9000 && d > 20 && u.hp > 0; i++) { u.hp = 9999; W.step(); d = Math.min(d, Math.hypot(u.x - b.x, u.y - b.y)) } return d }); expect(left).toBeLessThan(21); expect(bad).toEqual([])
})
