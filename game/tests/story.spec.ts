import { expect, test as base, type Page } from '@playwright/test'
/** Story mode on the page: the map, a mission, its goals and clock, winning, losing and trying again. Any console error fails the test. */
const test = base.extend({
  page: async ({ page }, use) => { const errors: string[] = []; page.on('pageerror', e => errors.push(e.message)); page.on('console', m => { if (m.type() === 'error') errors.push(m.text()) }); await use(page); expect(errors).toEqual([]) },
})
test.setTimeout(120_000)
const run = <T>(page: Page, js: string) => page.evaluate(`(() => { const b = ir.battle, W = b.world, S = W.s, k = W.king(0); ${js} })()`) as Promise<T>
const ready = (page: Page) => page.waitForFunction(() => (window as any).ir?.battle?.world?.s.time > .05, null, { timeout: 90_000 })
const shot = (page: Page, name: string) => process.env.SHOTS ? page.screenshot({ path: `${process.env.SHOTS}/${name}-${page.viewportSize()!.width}.png` }) : Promise.resolve()
const open = async (page: Page) => { await page.goto('/?story'); await page.getByRole('button', { name: /^Story/ }).click(); await expect(page.locator('.lands .pin')).toHaveCount(1) }
const begin = async (page: Page) => { await open(page); await page.getByRole('button', { name: 'Begin Mission' }).click(); await ready(page) }
/** Puts a unit somewhere at once, in map coordinates. */
const put = (u: number, v: number) => `const [x, y] = [(${u} - ${v}) * Math.SQRT1_2, (${u} + ${v}) * Math.SQRT1_2]; k.x = k.gx = x; k.y = k.gy = y; k.o = null; k.path = null;`

test('the home page has no Story button for now', async ({ page }) => {
  await page.goto('/'); await expect(page.getByRole('button', { name: 'New Game' })).toBeVisible(); await expect(page.getByRole('button', { name: /^Story/ })).toHaveCount(0); await page.getByRole('button', { name: 'New Game' }).click(); await expect(page.getByRole('button', { name: 'Castle Siege' })).toBeVisible(); await expect(page.getByRole('button', { name: /^Story/ })).toHaveCount(0)
})
test('the story map opens the first mission and shows its goal, clock and speech', async ({ page }) => {
  await page.goto('/?story'); await shot(page, 'home'); await open(page); await page.waitForTimeout(700); await shot(page, 'chapter')
  await expect(page.locator('.lands .pin:enabled')).toHaveCount(1); await page.getByRole('button', { name: 'Easy' }).click(); await expect(page.getByRole('button', { name: 'Easy' })).toHaveAttribute('aria-pressed', 'true')
  await page.getByRole('button', { name: 'Begin Mission' }).click(); await ready(page); expect(await run(page, 'return S.setup')).toMatchObject({ mode: 'Story', mission: 1, map: 'Arno Valley', difficulty: 'Easy' })
  await expect(page.locator('#hud .orders')).toContainText('Bring King Henry to the boat'); await expect(page.locator('.sclock')).toContainText(/Sunrise in\s*7:\d\d/) // only Easy has more than six minutes; a slow computer may read it late
  await expect(page.locator('.speech')).toBeVisible({ timeout: 15_000 }); await page.waitForTimeout(1500); await shot(page, 'start'); await page.getByRole('button', { name: 'Who said what' }).click(); await expect(page.locator('#hud .said')).toContainText('Who burns a town'); await page.getByRole('button', { name: 'Close' }).click()
  await expect(page.locator('#hud .side')).toBeHidden(); await expect(page.locator('#hud .res')).toBeHidden()
  await page.getByRole('button', { name: 'Hint' }).click(); await expect(page.locator('.clue')).toHaveCount(1); await page.keyboard.press('k'); await expect(page.locator('#hud .card h2')).toHaveText('King Henry'); await expect(page.locator('[data-a="hire"]')).toHaveCount(0); await expect(page.locator('[data-a="flee"]')).toBeVisible(); await shot(page, 'king')
})
test('the King reaches the boat: medals, the notebook page, and the map remembers', async ({ page }) => {
  await begin(page); await run(page, `b.paused = true; ${put(14, 126)} for (let i = 0; i < 40; i++) W.step(); b.paused = false`)
  await expect(page.locator('#hud .box h1')).toHaveText('The Burning Town', { timeout: 15_000 }); await expect(page.locator('.medal.got')).toHaveCount(2); await expect(page.locator('.leaf')).toContainText('Smoke'); await shot(page, 'won')
  await page.getByRole('button', { name: 'Story map' }).click(); await expect(page.locator('.pin .got')).toHaveCount(2); await shot(page, 'after')
})
test('losing says why, and offers the river once it was crossed', async ({ page }) => {
  await begin(page); await run(page, `b.paused = true; ${put(30, 60)} for (let i = 0; i < 20; i++) W.step(); b.paused = false`); await page.waitForFunction(() => !!localStorage.getItem('irCheck'))
  await run(page, 'W.hurt(k, 1e6, 0, "melee", 1)'); await expect(page.locator('#hud .box')).toContainText('Keep shields between him', { timeout: 15_000 }); await shot(page, 'lost'); await page.getByRole('button', { name: 'Try again from the river' }).click()
  await page.waitForFunction(() => { const b = (window as any).ir?.battle; return b && !b.world.s.over && b.world.king(0) }, null, { timeout: 60_000 }); await expect(page.locator('#hud .orders')).toContainText('Bring King Henry'); expect(await run(page, 'return S.story.mem.over')).toBe(1)
  await page.evaluate(() => (window as any).ir.battle.act('quit')); await page.getByRole('button', { name: 'Continue' }).click(); await ready(page); await expect(page.locator('.sclock')).toBeVisible()
})
test('night on the battlefield: fires, torches and smoke are drawn quickly', async ({ page }) => {
  await begin(page); await run(page, `b.paused = false; const i = S.story.groups.riders1; for (const [n, q] of i.entries()) { const u = W.uid.get(q); u.x = k.x + 26 + n * 2; u.y = k.y - 6; u.o = null; u.path = null } S.powers.push({ id: 'smoke', charges: 1, until: 99 })`); await page.waitForTimeout(2500); await shot(page, 'riders')
  await page.locator('#hud .powers button').click(); await expect.poll(() => run<boolean>(page, 'return !!S.story.smoke && !!k.cov'), { timeout: 10_000, intervals: [100] }).toBe(true) // the cloud lasts 12 seconds, so before any picture
  await page.waitForTimeout(2500); await shot(page, 'smoke'); await run(page, 'b.r.look(-58 * .707 - 34 * .707 + 0, (-62 + 34) * .707); S.story.clock.end = S.time + 20'); await page.waitForTimeout(1200); await shot(page, 'dawn')
  const f = await run<number[]>(page, 'return b.r.frames.slice(-200)'); f.sort((a, b) => a - b); console.log('frame ms: middle', f[f.length >> 1].toFixed(1), 'slowest 5%', f[Math.floor(f.length * .95)].toFixed(1)); expect(f[f.length >> 1]).toBeLessThan(25)
})
