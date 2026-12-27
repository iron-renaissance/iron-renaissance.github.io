import { defineConfig } from '@playwright/test'

/** GAME_URL=http://localhost:5326 tests a copy that is already being served. Without it the built game is served on 4173. */
const own = process.env.GAME_URL, baseURL = own || 'http://127.0.0.1:4173'
export default defineConfig({
  testDir: './tests',
  workers: 1,
  use: {
    baseURL,
    // a player who has been here before: the first visit starts the tutorial by itself, which has a test of its own
    storageState: { cookies: [], origins: [{ origin: new URL(baseURL).origin, localStorage: [{ name: 'irMet', value: '1' }] }] },
    channel: 'chrome',
    screenshot: 'only-on-failure',
  },
  projects: [
    { name: 'laptop', use: { viewport: { width: 1366, height: 768 } } },
    { name: 'desktop', use: { viewport: { width: 1920, height: 1080 } } },
  ],
  webServer: own ? undefined : { command: 'npm run preview', url: baseURL },
})
