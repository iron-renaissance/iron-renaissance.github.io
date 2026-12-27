import { expect, test } from '@playwright/test'
/** What the side panel and the card show for one kingdom against another. */
const look = async (page: any, me: string, rival: string) => {
  await page.goto('/'); await page.evaluate((q: any) => localStorage.setItem('irPrefs', JSON.stringify({ mode: 'Conquest', map: 'Arno Valley', prep: 0, ...q })), { me, rival }); await page.reload(); await page.getByRole('button', { name: 'New Game', exact: true }).click(); await page.getByRole('button', { name: /Begin Battle/ }).click(); await page.waitForFunction(() => (window as any).ir?.battle?.steps > 5, null, { timeout: 90_000 })
  const card = async (team: number) => { await page.evaluate((t: number) => { const B = (window as any).ir.battle, W = B.world; W.seen.fill(1); W.look = () => {}; W.vis.fill(1); B.input.select([W.tc(t).id]) }, team); await expect(page.locator('#hud .por img')).toBeVisible(); await page.waitForTimeout(400); return page.locator('#hud .por img').first().getAttribute('src') }
  const house = await page.locator('[data-a="site:house"] img').first().getAttribute('src'), farm = await page.locator('[data-a="site:farm"] img').first().getAttribute('src'); const market = await page.locator('[data-a="site:market"]').getAttribute('data-name') ?? (await page.locator('[data-a="site:market"]').innerText()).split('\n').map((q: string) => q.trim()).filter((q: string) => q && !/^Level/.test(q))[0]; return { house, farm, market, mine: await card(0), his: await card(1) }
}
test('Zahran has its own houses and halls in the panel, on either side', async ({ page }, info) => {
  test.setTimeout(240_000); const errors: string[] = []; page.on('pageerror', e => errors.push(e.message))
  const z = await look(page, 'crescent', 'star'); await page.screenshot({ path: info.outputPath('zahran.png') }); const a = await look(page, 'star', 'crescent'); await page.screenshot({ path: info.outputPath('against.png') })
  for (const q of [z, a]) for (const s of [q.house, q.farm, q.mine, q.his]) expect(s).toMatch(/^data:image/)
  expect(z.house).not.toBe(a.house); expect(z.mine).not.toBe(a.mine); expect(z.mine, 'the hall of Zahran looks the same whoever plays it').toBe(a.his); expect(a.mine).toBe(z.his); expect(z.market).toBe('Caravan court'); expect(a.market).toBe('Market'); expect(errors).toEqual([])
})
