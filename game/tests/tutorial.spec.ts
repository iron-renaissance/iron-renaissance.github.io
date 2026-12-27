import { expect, test as base, type Page } from '@playwright/test'

const test = base.extend({
  page: async ({ page }, use) => {
    const errors: string[] = []
    page.on('pageerror', e => errors.push(e.message)); page.on('console', m => { if (m.type() === 'error') errors.push(m.text()) })
    await use(page); expect(errors).toEqual([])
  },
})
const run = <T>(page: Page, js: string) => page.evaluate(`(() => { const b = ir.battle, W = b.world, S = W.s, tc = W.tc(0), men = t => S.units.filter(u => !u.team && u.t === t).map(u => u.id); ${js} })()`) as Promise<T>
/** Let match time pass faster than real time. */
const pass = (page: Page, seconds: number) => run(page, `for (let i = 0; i < ${seconds * 20}; i++) W.step(); return 0`)
const step = (page: Page, title: string) => expect(page.locator('.coach h3')).toHaveText(title, { timeout: 15_000 })
const spot = (t: string) => `const at = (() => { for (let r = 9; r < 30; r++) for (let a = 0; a < 24; a++) { const x = tc.x + Math.cos(a / 3.8) * r, y = tc.y + Math.sin(a / 3.8) * r; if (W.place('${t}', x, y, 0, 0).ok) return [x, y] } })();`

test('How to Play: the guided tutorial can be played from start to finish', async ({ page }, info) => {
  test.setTimeout(150_000); await page.goto('/'); await page.getByRole('button', { name: 'How to Play' }).click(); await page.getByRole('button', { name: 'Play Tutorial' }).click()
  await page.waitForFunction(() => (window as any).ir?.battle?.world?.s.time > .2, null, { timeout: 60_000 })
  await step(page, 'What do you want to learn?'); await expect(page.locator('.coach .parts button')).toHaveCount(7); await page.screenshot({ path: info.outputPath('parts.png') }); await page.locator('.coach .parts button').first().click()
  await step(page, 'Look around'); await page.keyboard.down('ArrowRight'); await page.waitForTimeout(900); await page.keyboard.up('ArrowRight')
  await step(page, 'Go closer'); await page.mouse.move(600, 420); await page.mouse.wheel(0, -400)
  await step(page, 'Choose your villagers'); await page.keyboard.press('Home'); await expect(page.locator('.hand')).toBeVisible(); await page.waitForTimeout(900); await page.screenshot({ path: info.outputPath('drag.png') }); await run(page, `b.input.select(men('villager'))`)
  // things on the screen, one by one, each with a line or a circle
  await step(page, 'Your goods'); await expect(page.locator('.ring.wide')).toBeVisible(); await page.screenshot({ path: info.outputPath('screen.png') }); for (let i = 0; i < 7; i++) await page.locator('[data-t="on"]').click()
  await step(page, 'Gather wood'); await run(page, `const n = W.nearestNode(tc.x, tc.y, 'tree', 60); W.order(men('villager').slice(0, 3), { k: 'gather', id: n.id })`)
  await step(page, 'Build a house'); await expect(page.locator('.ring')).toBeVisible(); await page.waitForTimeout(1200); await page.screenshot({ path: info.outputPath('coach.png') }); await page.locator('.side [data-a="site:house"]').click(); await expect(page.locator('.arrow')).toBeVisible(); await page.waitForTimeout(400); await page.screenshot({ path: info.outputPath('place.png') }); await page.mouse.click(700, 420, { button: 'right' })
  // the details, for those who want them
  await page.getByRole('button', { name: 'How this works' }).click(); await expect(page.locator('.lore p').first()).toBeVisible(); await page.screenshot({ path: info.outputPath('lore.png') }); await page.getByRole('button', { name: 'Back to the lesson' }).click()
  for (const [title, kind] of [['Build a house', 'house'], ['Open a gold mine', 'goldmine'], ['Feed the town', 'farm']]) {
    await step(page, title); await run(page, kind === 'goldmine' ? `const n = W.nearestNode(tc.x, tc.y, 'gold', 60); return W.build('goldmine', n.x, n.y, 0, men('villager'))` : `${spot(kind)} return W.build('${kind}', at[0], at[1], 0, men('villager'))`); await pass(page, 60)
  }
  await step(page, 'Train more villagers'); await run(page, `b.input.select([tc.id])`); const v = page.locator('[data-a="train:villager"]'); await v.click(); await v.click(); await pass(page, 40)
  await step(page, 'Raise a barracks'); await run(page, `${spot('barracks')} return W.build('barracks', at[0], at[1], 0, men('villager'))`); await pass(page, 70)
  await step(page, 'Muster soldiers'); await run(page, `b.input.select([S.blds.find(q => q.t === 'barracks').id])`); await page.locator('[data-a="train:militia"]').click({ modifiers: ['Shift'] }); await pass(page, 80)
  await step(page, 'House'); await page.locator('[data-t="on"]').click(); await step(page, 'Farm'); await page.locator('[data-t="skip"]').click()
  await step(page, 'Reach level 2'); await run(page, `b.input.select([tc.id])`); await page.locator('[data-a="tier"]').click(); await pass(page, 60)
  await expect(page.locator('.coach footer b')).toHaveText('What level 2 gives you', { timeout: 15_000 }); await page.waitForTimeout(1200); await page.screenshot({ path: info.outputPath('tour.png') }); await page.locator('[data-t="part"]').click()
  await step(page, 'Reach level 3'); await page.locator('[data-t="parts"]').click(); await step(page, 'What do you want to learn?'); await page.locator('.coach .parts button').nth(6).click()
  await step(page, 'Hide the King'); await page.keyboard.press('k'); await page.locator('[data-a="shelter"]').click(); await pass(page, 30)
  await step(page, 'Sneak through the forest'); await run(page, `const n = S.nodes.filter(n => n.k === 'tree' && W.deepWoods(n.x, n.y)).sort((p, q) => Math.hypot(p.x - tc.x, p.y - tc.y) - Math.hypot(q.x - tc.x, q.y - tc.y))[0]; W.moveGroup([men('militia')[0]], n.x, n.y, 'move', 'Box', false, 0)`); await pass(page, 40)
  await step(page, 'Beat the raiders'); await run(page, `const e = S.units.find(u => u.team === 1); W.moveGroup(men('militia'), e.x, e.y, 'amove', 'Box', false, 0)`); await pass(page, 60)
  await expect(page.getByRole('heading', { name: 'Lessons Complete' })).toBeVisible({ timeout: 15_000 })
})

/** Opens the tutorial and gives back a few short cuts: lessons that take time are finished at once. */
const lessons = async (page: Page) => {
  await page.goto('/'); await page.getByRole('button', { name: 'How to Play' }).click(); await page.getByRole('button', { name: 'Play Tutorial' }).click(); await page.waitForFunction(() => (window as any).ir?.battle?.world?.s.time > .2, null, { timeout: 60_000 })
  const soon = () => run(page, `for (const b of S.blds) if (!b.team) for (const q of b.q) q.p = .97; for (let i = 0; i < 120; i++) W.step(); return 0`), part = async (n: number) => { await expect(page.locator('.coach h3')).toBeVisible(); if (await page.locator('[data-t="parts"]').count()) await page.locator('[data-t="parts"]').click(); await page.locator('.coach .parts button').nth(n).click() }, seen = async () => { await expect(page.locator('.coach nav')).toBeVisible({ timeout: 15_000 }); await page.locator('[data-t="skip"]').click() }, tierUp = async () => { await run(page, `b.input.select([W.tc(0).id])`); await page.locator('[data-a="tier"]').click(); await soon() }, make = async (house: string, unit: string, n: number) => { await run(page, `b.input.select([S.blds.find(q => q.t === '${house}' && !q.team).id])`); for (let i = 0; i < n; i++) await page.locator(`[data-a="train:${unit}"]`).click(); await soon() }
  return { part, tierUp, seen, make }
}
test('tutorial: levels 2 and 3 can be started on their own', async ({ page }) => {
  test.setTimeout(45_000); const { tierUp, seen, make } = await lessons(page)
  await page.locator('.coach .parts button').nth(2).click(); await step(page, 'Reach level 2'); await tierUp(); await seen(); await step(page, 'Build an archery range'); await run(page, `${spot('range')} return W.build('range', at[0], at[1], 0, men('villager'))`); await pass(page, 90); await step(page, 'Train three archers'); await make('range', 'archer', 3); await step(page, 'Learn an upgrade'); await run(page, `b.input.select([S.blds.find(q => q.t === 'blacksmith').id])`); await page.locator('[data-a="tech:blades"]').click()
  await step(page, 'Reach level 3'); await tierUp(); await seen(); await step(page, 'Draw a wall'); await run(page, `for (let i = 0; i < 4; i++) { const p = W.place('palisade', tc.x - 24, tc.y - 26 + i * 4, 6, 0); W.build('palisade', p.x, p.y, 6, men('villager'), true) } return 0`); await page.waitForTimeout(300); if (await page.locator('.coach h3').textContent() === 'Draw a wall') await page.locator('[data-t="skip"]').click(); await step(page, 'Ride out'); await make('stables', 'lightcav', 2)
})
test('tutorial: levels 4 and 5 can be started on their own', async ({ page }) => {
  test.setTimeout(90_000); const { part, tierUp, seen, make } = await lessons(page)
  await part(4); await step(page, 'Reach level 4'); await tierUp(); await seen(); await step(page, 'Build a catapult'); await make('siege', 'catapult', 1)
  await step(page, 'Reach level 5'); await tierUp(); await seen(); await step(page, 'Take to the air'); await make('glider', 'balloon', 1); await step(page, 'Hide the King')
})

test('levels, locks and long queues', async ({ page }, info) => {
  test.setTimeout(60_000); await page.goto('/'); await page.getByRole('button', { name: 'New Game' }).click(); await page.locator('[data-set="mode"]').first().click(); await page.getByRole('button', { name: /Begin Battle/ }).click()
  await page.waitForFunction(() => (window as any).ir?.battle?.world?.s.time > .2, null, { timeout: 45_000 })
  await run(page, `b.input.select(men('villager'))`); await page.keyboard.press('b'); await page.locator('[data-a="cat:defence"]').click(); const wall = page.locator('[data-a="place:cannontower"]'); await expect(wall.locator('u')).toHaveText('Lv 5'); await wall.hover(); await expect(page.locator('#q-tip')).toContainText('Unlocks at level 5')
  await page.locator('#q-tier').click(); await expect(page.getByRole('heading', { name: 'Kingdom Levels' })).toBeVisible(); await expect(page.locator('.levels section')).toHaveCount(5); await page.screenshot({ path: info.outputPath('levels.png') }); await page.getByRole('button', { name: 'Back to battle' }).click()
  expect(await run<number>(page, `S.teams[0].res.food = 5000; for (let i = 0; i < 40; i++) W.train(tc.id, 'villager'); b.input.select([tc.id]); return tc.q.length`)).toBe(40); await expect(page.locator('.list button b').first()).toHaveText(/\d\d/)
})

test('build list: what each building unlocks, and training without selecting anything', async ({ page }, info) => {
  test.setTimeout(60_000); await page.goto('/'); await page.getByRole('button', { name: 'New Game' }).click(); await page.locator('[data-set="mode"]').first().click(); await page.getByRole('button', { name: /Begin Battle/ }).click()
  await page.waitForFunction(() => (window as any).ir?.battle?.world?.s.time > .2, null, { timeout: 45_000 }); await run(page, `b.input.select([]); for (const r in S.teams[0].res) S.teams[0].res[r] = 3000`)
  const bar = page.locator('.side'), tip = page.locator('#q-tip'); await bar.locator('[data-a="site:barracks"]').hover(); await expect(tip).toContainText('Unlocks these people'); await expect(tip).toContainText('Champion Lv 5'); await expect(tip).toBeInViewport(); await page.screenshot({ path: info.outputPath('build-list.png') })
  await bar.locator('[data-a="tab:army"]').click(); const mil = bar.locator('[data-a="muster:militia"]'), pike = bar.locator('[data-a="muster:lightcav"]'); await expect(pike).toHaveClass(/locked/); await pike.hover(); await expect(tip).toContainText('Unlocks at level 3')
  await run(page, `S.teams[0].tier = 3`); await expect(pike).toHaveClass(/locked/); await page.mouse.move(400, 300); await pike.hover(); await expect(tip).toContainText('Needs Stables')
  await run(page, `W.addBuilding('stables', tc.x + 30, tc.y + 20, 0, 0, 1)`); await expect(pike).not.toHaveClass(/locked/); await pike.click(); await pike.click(); await expect(pike.locator('b')).toHaveText('2'); await pike.click({ button: 'right' }); await expect(pike.locator('b')).toHaveText('1')
  await mil.click(); await bar.locator('[data-a="tab:build"]').click(); await bar.locator('[data-a="site:house"]').click(); expect(await run(page, `return b.input.mode?.t ?? b.mode?.t ?? 'none'`)).toBe('house'); expect(await run<number>(page, `return b.input.sel.length`)).toBeGreaterThan(0); await page.screenshot({ path: info.outputPath('placing.png') })
})

test('popups show in front, a right-click puts a building away, and the King has his own panel', async ({ page }) => {
  test.setTimeout(60_000); await page.goto('/'); await page.getByRole('button', { name: 'New Game' }).click(); await page.locator('[data-set="mode"]').first().click(); await page.getByRole('button', { name: /Begin Battle/ }).click()
  await page.waitForFunction(() => (window as any).ir?.battle?.world?.s.time > .2, null, { timeout: 45_000 }); const mode = () => run(page, `return b.mode?.t ?? 'none'`), tip = page.locator('#q-tip')
  await page.locator('.royal').click(); await page.locator('[data-a="hire"]').hover(); await expect(tip).toContainText('royal purse'); const front = await tip.evaluate(e => { const r = e.getBoundingClientRect(), old = (e as HTMLElement).style.pointerEvents; (e as HTMLElement).style.pointerEvents = 'auto'; const hit = [[.1, .1], [.5, .5], [.9, .9]].every(([x, y]) => e.contains(document.elementFromPoint(r.x + r.width * x, r.y + r.height * y))); (e as HTMLElement).style.pointerEvents = old; return hit }); expect(front).toBe(true)
  const n = await run<number>(page, `return S.units.length`); await page.locator('[data-a="hire"]').click(); await expect.poll(() => run<number>(page, `return S.units.filter(u => !u.team).length`)).toBeGreaterThan(9); void n; await expect(page.locator('.royal')).toContainText('650')
  const house = page.locator('.side [data-a="site:house"]'); await house.click(); expect(await mode()).toBe('house'); await page.mouse.click(500, 320, { button: 'right' }); expect(await mode()).toBe('none'); await house.click(); expect(await mode()).toBe('house'); await house.click({ button: 'right' }); expect(await mode()).toBe('none'); await house.click(); await house.click(); expect(await mode()).toBe('none')
})

test.describe('first visit', () => {
  test.use({ storageState: { cookies: [], origins: [] } })
  test('somebody new gets the tutorial by itself, can skip it, and does not get it twice', async ({ page }, info) => {
    test.setTimeout(120_000); await page.goto('/'); await page.waitForFunction(() => (window as any).ir?.battle?.world?.s.time > .2, null, { timeout: 60_000 })
    await step(page, 'Look around'); const skip = page.locator('.coach .quit'); await expect(skip).toHaveText('Skip tutorial'); await expect(skip).toBeInViewport(); await page.screenshot({ path: info.outputPath('first.png') })
    await skip.click(); await expect(page.getByRole('heading', { name: 'Tutorial Skipped' })).toBeVisible(); await expect(page.locator('.coach')).toHaveCount(0); await page.screenshot({ path: info.outputPath('skipped.png') })
    await page.getByRole('button', { name: 'Main menu' }).click(); await expect(page.getByRole('button', { name: 'New Game', exact: true })).toBeVisible({ timeout: 20_000 })
    await page.reload(); await expect(page.getByRole('button', { name: 'New Game', exact: true })).toBeVisible(); await page.waitForTimeout(1500); expect(await page.evaluate(() => !!(window as any).ir.battle), 'the second visit opens the menu').toBe(false)
  })
})
