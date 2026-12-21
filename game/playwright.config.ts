import { defineConfig } from '@playwright/test'

const baseURL = 'http://127.0.0.1:4173'
export default defineConfig({
  testDir: './tests',
  workers: 1,
  use: {
    baseURL,
    channel: 'chrome',
    screenshot: 'only-on-failure',
  },
  projects: [
    { name: 'laptop', use: { viewport: { width: 1366, height: 768 } } },
    { name: 'desktop', use: { viewport: { width: 1920, height: 1080 } } },
  ],
  webServer: { command: 'npm run preview', url: baseURL },
})
