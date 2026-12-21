import { expect, test as base } from '@playwright/test'

const prototype = new URL('../../prototype/Iron-Renaissance.html', import.meta.url).href
const test = base.extend({
  page: async ({ page }, use) => {
    const errors: string[] = []
    page.on('pageerror', error => errors.push(error.message))
    page.on('console', message => {
      if (message.type() === 'error') errors.push(message.text())
    })
    await use(page)
    expect(errors).toEqual([])
  },
})

test('empty Pixi canvas fits the viewport and resizes', async ({ page, viewport }) => {
  await page.goto('/')
  const canvas = page.locator('canvas')
  await expect(canvas).toBeVisible()
  const dimensions = () => canvas.evaluate((c: HTMLCanvasElement) => ({ width: c.width, height: c.height }))
  await expect.poll(dimensions).toEqual(viewport)
  expect(await canvas.evaluate((c: HTMLCanvasElement) => {
    const gl = c.getContext('webgl2') ?? c.getContext('webgl')
    return gl !== null && !gl.isContextLost()
  })).toBe(true)
  await page.setViewportSize({ width: 1024, height: 640 })
  await expect.poll(dimensions).toEqual({ width: 1024, height: 640 })
})

test('home menu, keyboard controls and empty Continue', async ({ page }, info) => {
  await page.goto(prototype)
  for (const name of ['Continue', 'New Game', 'Load Game', 'War Academy', 'Codex', 'Leaderboards', 'Settings']) {
    await expect(page.getByRole('button', { name, exact: true })).toBeInViewport()
  }
  await page.screenshot({ path: info.outputPath('home.png'), animations: 'disabled' })
  await page.keyboard.press('ArrowDown')
  await expect(page.getByRole('button', { name: 'Continue' })).toBeFocused()
  await page.keyboard.press('Enter')
  await expect(page.getByText(/No saved setups yet/)).toBeVisible()
  await page.keyboard.press('Escape')
  await page.keyboard.press('ArrowDown')
  await page.keyboard.press('ArrowDown')
  await expect(page.getByRole('button', { name: 'New Game' })).toBeFocused()
  await page.keyboard.press('Enter')
  await expect(page.getByRole('heading', { name: /New Game/ })).toBeVisible()
  await page.keyboard.press('Escape')
  await expect(page.getByRole('button', { name: 'Settings' })).toBeVisible()
})

for (const [mode, map] of [['Survival', 'Twin Lakes'], ['Conquest', 'Stone Pass']]) {
  test(mode + ' preview, Save Setup, Continue and Load Game', async ({ page }, info) => {
    const click = (name: string) => page.locator('[data-go="' + name + '"]').click()
    const terrain = page.getByLabel('Terrain')
    const difficulty = page.getByLabel('Difficulty')
    await page.goto(prototype)
    await click('New Game')
    await click(mode)
    await expect(page.getByRole('heading', { name: mode })).toBeVisible()
    await terrain.selectOption(map)
    await difficulty.selectOption('Hard')
    await click('Save Setup')
    await expect(page.getByText(/Setup saved · 1 of 3/)).toBeVisible()
    await click('Preview Battle')
    const preview = page.locator('.loading')
    await expect(preview).toBeVisible()
    await preview.evaluate(async element => {
      const image = new Image()
      image.src = getComputedStyle(element).backgroundImage.slice(5, -2)
      await image.decode()
    })
    await page.screenshot({ path: info.outputPath(mode + '.png'), animations: 'disabled' })
    await page.getByRole('button', { name: 'Main Menu' }).click()
    await page.reload()
    await click('Continue')
    await expect(page.getByRole('heading', { name: mode })).toBeVisible()
    await expect(terrain).toHaveValue(map)
    await expect(difficulty).toHaveValue('Hard')
    await terrain.selectOption('Arno Valley')
    await click('back')
    await click('back')
    await click('Load Game')
    await page.getByRole('button', { name: new RegExp(mode + ' · ' + map) }).click()
    await expect(terrain).toHaveValue(map)
  })
}
