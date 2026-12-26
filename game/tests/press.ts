import type { Locator } from '@playwright/test'
/** Presses something on the New Game page. It opens the section it lies in first, as a player would. */
export const press = async (l: Locator, o: { delay?: number } = {}) => { const n = await l.first().evaluate(e => e.closest<HTMLElement>('.part[hidden]')?.dataset.part); if (n) await l.page().locator(`[data-go="part:${n}"]`).click(); await l.first().click(o) }
