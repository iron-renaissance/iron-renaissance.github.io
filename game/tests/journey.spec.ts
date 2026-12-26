import { expect, test } from '@playwright/test'
import { press } from './press.ts'

/** The endless Survival, through the real screens: the last wave, the roads, the next land, and the way back into it. */
test('Survival moves on from land to land', async ({ page }, info) => {
  test.setTimeout(150_000); const errors: string[] = []; page.on('pageerror', e => errors.push(e.message)); page.on('console', m => { if (m.type() === 'error') errors.push(m.text()) }); await page.goto(process.env.GAME_URL ?? '/')
  await page.evaluate(() => { const p = JSON.parse(localStorage.getItem('irPrefs') ?? '{}'); localStorage.setItem('irPrefs', JSON.stringify({ ...p, mode: 'Survival', map: 'Arno Valley', prep: 5 })) }); await page.reload()
  await press(page.getByRole('button', { name: 'New Game', exact: true })); await press(page.getByRole('button', { name: /Begin Battle/ }))
  await page.waitForFunction(() => (window as any).ir.battle?.steps > 5, null, { timeout: 40_000 }); await expect(page.locator('#q-wave')).toContainText(/Land 1 · Wave 1 of [2-6]/)
  // the last wave, with its boss
  await page.evaluate(() => { const B = (window as any).ir.battle, W = B.world, J = W.s.trek; W.s.teams[0].god = { safe: true }; J.road.lords = [{ t: 'emperor', trick: 'shield', name: 'Osric' }, { t: 'hordeking', trick: 'riders', name: 'Rurik' }]; J.held = J.road.waves - 1; W.planWave(); W.s.wave.next = 1 })
  await expect(page.locator('.lords b').first()).toHaveText('Osric, The Iron Emperor', { timeout: 20_000 }); await page.evaluate(() => { const B = (window as any).ir.battle, u = B.world.s.units.find((q: any) => q.trick); B.r.look(u.x, u.y) }); await page.waitForTimeout(1200); await page.screenshot({ path: info.outputPath('bosses.png') })
  await page.evaluate(() => { const W = (window as any).ir.battle.world; for (const u of [...W.s.units]) if (u.team) W.hurt(u, 1e6, 0, 'hit', 0) })
  await press(page.locator('.decree').first()); await expect(page.locator('#q-wave')).toContainText('Pack up! Great army in'); await press(page.getByRole('button', { name: 'Choose a road' })); await expect(page.locator('.roads > button')).toHaveCount(2); await page.waitForTimeout(500); await page.screenshot({ path: info.outputPath('roads.png') })
  for (const b of await page.locator('.roads .take').all()) await expect(b).toBeInViewport()
  const map = await page.locator('.roads h2').nth(1).textContent(); await press(page.locator('.roads > button').nth(1))
  await page.waitForFunction(() => (window as any).ir.battle?.world.s.trek.land === 2 && (window as any).ir.battle.steps > 5, null, { timeout: 40_000 }); expect(await page.evaluate(() => (window as any).ir.battle.world.s.setup.map)).toBe(map); await expect(page.locator('#q-wave')).toContainText(/Land 2 · Wave 1 of/); await page.waitForTimeout(800); await page.screenshot({ path: info.outputPath('land2.png') })
  // the second land is saved by itself and can be taken up again
  await page.reload(); await press(page.getByRole('button', { name: 'Load Game', exact: true })); await expect(page.locator('.slots')).toContainText('Land 2'); await press(page.locator('.slots button').first()); await page.waitForFunction(() => (window as any).ir.battle?.world.s.trek.land === 2, null, { timeout: 40_000 })
  // the King falls: the end counts the lands
  await page.evaluate(() => { const W = (window as any).ir.battle.world; W.s.teams[0].god = undefined; W.hurt(W.king(0), 1e9, 0, 'hit', 1) }); await expect(page.locator('.stats')).toContainText('Lands reached2', { timeout: 15_000 }); await page.screenshot({ path: info.outputPath('end.png') }); expect(errors).toEqual([])
})
