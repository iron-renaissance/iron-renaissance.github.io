import { expect, test, type Page } from '@playwright/test'

/** Moving and zooming with the mouse, and that neither gives an order by accident. */
test.setTimeout(120_000)
const run = <T>(page: Page, js: string) => page.evaluate(`(() => { const b = ir.battle, W = b.world, S = W.s, tc = W.tc(0); ${js} })()`) as Promise<T>
const cam = (page: Page) => run<[number, number, number]>(page, 'return [b.r.cam.x, b.r.cam.y, b.r.cam.z]')
/** Left: a double click whose second press is held. Right: one press. */
const pull = async (page: Page, button: 'left' | 'right') => { await page.mouse.move(600, 420); if (button === 'left') { await page.mouse.down(); await page.mouse.up() } await page.mouse.down({ button }); await page.mouse.move(500, 360, { steps: 4 }); await page.mouse.up({ button }); await page.waitForTimeout(150) }

test('double click and hold moves the view, drag selects, scroll zooms, clicks still work', async ({ page }) => {
  await page.goto('/'); await page.getByRole('button', { name: 'New Game' }).click(); await page.getByRole('button', { name: /Begin Battle/ }).click()
  await page.waitForFunction(() => (window as any).ir?.battle?.world?.s.time > .05, null, { timeout: 90_000 }); await run(page, 'b.paused = true')
  const ids = await run<number[]>(page, `const l = S.units.filter(u => !u.team && u.t === 'villager').map(u => u.id); b.input.select(l); return l`), orders = () => run<string>(page, `return JSON.stringify(S.units.filter(u => !u.team).map(u => u.o ?? u.order ?? u.q))`), before = await orders()
  for (const button of ['left', 'right'] as const) {
    const a = await cam(page); await pull(page, button); const c = await cam(page)
    expect(c[0] - a[0]).toBeCloseTo(100 / a[2], -1); expect(c[1] - a[1]).toBeCloseTo(60 / a[2], -1); expect(c[2]).toBe(a[2])
    expect(await run(page, 'return [...b.r.selected]'), `${button} drag keeps the selection`).toEqual(ids); expect(await orders(), `${button} drag gives no order`).toBe(before)
  }
  const z = (await cam(page))[2]; await page.mouse.wheel(0, -100); await page.waitForTimeout(100); const near = (await cam(page))[2]; expect(near).toBeGreaterThan(z); await page.mouse.wheel(0, 100); await page.mouse.wheel(0, 100); await page.waitForTimeout(100); expect((await cam(page))[2]).toBeLessThan(near)
  await page.waitForTimeout(250); const f = (await cam(page))[2]; for (let i = 0; i < 8; i++) await page.mouse.wheel(0, -7); await page.waitForTimeout(100); expect((await cam(page))[2], 'two fingers zoom').toBeGreaterThan(f)
  await page.waitForTimeout(250); const s = await cam(page); for (let i = 0; i < 5; i++) await page.mouse.wheel(-9, 1); await page.waitForTimeout(100); const t = await cam(page); expect(t[0]).toBeLessThan(s[0]); expect(t[2]).toBe(s[2])
  // a plain right click is still an order; one press and drag draws a box and leaves the view alone; Shift adds to it
  await run(page, 'b.r.look(tc.x, tc.y); b.paused = false'); const p = await run<[number, number]>(page, 'return b.r.toScreen(tc.x - 14, tc.y - 14)'); await page.mouse.click(p[0], p[1], { button: 'right' }); await expect.poll(orders).not.toBe(before)
  await run(page, 'b.paused = true; b.input.select([])'); const { width, height } = page.viewportSize()!, still = await cam(page), box = async () => { await page.mouse.move(120, 130); await page.mouse.down(); await page.mouse.move(width * .72, height * .85, { steps: 5 }); await page.mouse.up() }
  await box(); const n = await run<number>(page, 'return b.r.selected.size'); expect(n).toBeGreaterThan(1); expect(await cam(page)).toEqual(still)
  const king = await run<number>(page, `const k = S.units.find(u => !u.team && u.t === 'king'); b.input.select([k.id]); return k.id`); await page.waitForTimeout(450); await page.keyboard.down('Shift'); await box(); await page.keyboard.up('Shift'); expect(await run<number[]>(page, 'return [...b.r.selected]')).toContain(king); expect(await run<number>(page, 'return b.r.selected.size')).toBeGreaterThan(n - 1)
  // two slow presses are not a double click: the second drag selects
  await page.mouse.click(600, 420); await page.waitForTimeout(500); const quiet = await cam(page); await box(); expect(await cam(page)).toEqual(quiet)
})
