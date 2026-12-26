import { expect, test, type Browser, type Page } from '@playwright/test'
import { relay } from '../server/local.ts'

const port = 5900 + (process.pid % 90)
/** One player in a browser of his own. */
async function player(browser: Browser, name: string, errors: string[]) {
  const c = await browser.newContext(), page = await c.newPage(); page.on('pageerror', e => errors.push(`${name}: ${e.message}`)); page.on('console', m => { if (m.type() === 'error' && !/WebSocket/.test(m.text())) errors.push(`${name}: ${m.text()}`) })
  await page.goto(`/?relay=http://127.0.0.1:${port}`); await page.getByRole('button', { name: 'New Game' }).click(); await page.getByRole('button', { name: 'Friend' }).click(); return page
}
const run = <T>(p: Page, js: string) => p.evaluate(`(() => { const b = ir.battle, W = b.world, S = W.s; ${js} })()`) as Promise<T>
/** People and buildings by number, seen from the first player's side. */
const count = (p: Page, me: number) => run<string>(p, `return JSON.stringify([S.units.filter(u => u.team === ${me}).map(u => u.id), S.units.filter(u => u.team !== ${me}).map(u => u.id), S.blds.map(q => q.id)])`)
for (const live of [true, false]) test(`two friends meet with a code and fight the same battle${live ? '' : ', on a network that blocks live lines'}`, async ({ browser }, info) => {
  test.setTimeout(150_000); const R = relay(port, live), errors: string[] = []
  try {
    const a = await player(browser, 'host', errors), b = await player(browser, 'guest', errors); await a.getByRole('button', { name: 'Zahran' }).click(); await b.getByRole('button', { name: 'Norhald' }).click()
    await b.getByLabel('Room code').fill('ZZZZZZ'); await b.getByRole('button', { name: 'Join' }).click(); await expect(b.getByRole('alert')).toContainText('Nobody is in that room', { timeout: 15_000 })
    await a.getByRole('button', { name: 'Make a Room' }).click(); const code = (await a.locator('.code').textContent())!; expect(code).toMatch(/^[A-Z2-9]{6}$/); await expect(a.getByText('Waiting for your friend')).toBeVisible({ timeout: 15_000 })
    await b.getByLabel('Room code').fill(code.toLowerCase()); await b.getByLabel('Room code').press('Enter'); await expect(b.getByText('You are in.')).toBeVisible({ timeout: 15_000 }); await expect(a.getByText('Your friend is here')).toBeVisible(); await a.screenshot({ path: info.outputPath('room.png') })
    await a.getByRole('button', { name: 'Begin Battle' }).click(); for (const p of [a, b]) await p.waitForFunction(() => (window as any).ir?.battle?.world?.s.time > 1, null, { timeout: 90_000 })
    // each sees himself as his own side, and looks at his own town
    expect(await run(a, `return S.setup.me`)).toBe('crescent'); expect(await run(b, `return S.setup.me`)).toBe('bear'); for (const p of [a, b]) expect(await run(p, `const t = W.tc(0); return t.team === 0 && W.visible(t.x, t.y)`)).toBe(true)
    for (const p of [a, b]) expect(await run<number>(p, `const t = W.tc(0), was = { ...b.r.cam }; b.r.look(t.x, t.y); return Math.hypot(b.r.cam.x - was.x, b.r.cam.y - was.y)`)).toBeLessThan(300)
    // the guest trains a villager and sends his soldiers off with the mouse and keys; the host sees the same happen
    const before = await run<number>(b, `return S.units.length`); await b.keyboard.press('Home'); await b.locator('[data-a="train:villager"]').first().click(); await run(b, `const t = W.tc(0); b.input.select(S.units.filter(u => !u.team && u.t === 'militia').map(u => u.id)); W.moveGroup(b.input.units(), t.x + 14, t.y + 16, 'move', 'Box')`)
    await expect.poll(() => run<number>(a, `return S.units.filter(u => u.team === 1 && u.t === 'militia' && u.o).length`)).toBeGreaterThan(0); await expect.poll(() => run<number>(a, `return S.units.length`), { timeout: 60_000 }).toBeGreaterThan(before)
    await expect.poll(async () => await count(a, 0) === await count(b, 1), { timeout: 20_000 }).toBe(true); for (const p of [a, b]) expect(await run(p, `return b.friend.duel.split`)).toBe(-1)
    if (!live) expect(await run(b, `return b.friend.link.way`)).toBe('web'); await a.screenshot({ path: info.outputPath('host.png') }); await b.screenshot({ path: info.outputPath('guest.png') })
    // no pause, no admin; leaving gives the other the win
    await a.keyboard.press('Escape'); await expect(a.getByRole('button', { name: 'Admin' })).toHaveCount(0); const t = await run<number>(a, `return S.time`); await expect.poll(() => run<number>(a, `return S.time`)).toBeGreaterThan(t + .5)
    await a.getByRole('button', { name: 'Leave the battle' }).click(); await expect(b.getByRole('heading', { name: 'Victory' })).toBeVisible({ timeout: 15_000 }); await expect(b.getByText('Your friend has left the battle.')).toBeVisible(); await expect(b.locator('.word')).toHaveCount(0); await b.screenshot({ path: info.outputPath('left.png') }); expect(errors).toEqual([])
  } finally { R.stop() }
})
