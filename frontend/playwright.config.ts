import { defineConfig, devices } from "@playwright/test";

// npx playwright test
// Starts Django on :8001 (fresh SQLite, Actillion sample puzzle) and Vite on :5173, or reuses servers
// already running there. Set PYTHON to the Python that has backend/requirements.txt installed.
// The app specs (act-dx, course-ui) expect a backend with content loaded and DEBUG on; run them
// against your own dev servers, e.g. `npx playwright test --project=chromium`.
const actillion = /actillion\.spec\.ts/;
const chromebook = /(act-dx|act-runner|sat-runner|chromebook)\.spec\.ts/;
// chromebook.spec.ts checks a 1366x768 screen, so it runs only in the chromebook projects.
const chromebookOnly = /chromebook\.spec\.ts/;

export default defineConfig({
  testDir: "./e2e",
  testMatch: /.*\.spec\.ts/,
  timeout: 300_000,
  expect: { timeout: 15_000 },
  fullyParallel: false,
  workers: 1,
  reporter: [["list"]],
  use: {
    baseURL: "http://localhost:5173",
    trace: "off",
  },
  projects: [
    { name: "chromium", testIgnore: [actillion, chromebookOnly], use: { ...devices["Desktop Chrome"] } },
    // Uses the Google Chrome already installed on this machine, for when Playwright's own browsers aren't.
    { name: "chrome", testIgnore: [actillion, chromebookOnly], use: { ...devices["Desktop Chrome"], channel: "chrome" } },
    // Actillion, keyboard-only, on a phone and a laptop.
    { name: "phone", testMatch: actillion, use: { viewport: { width: 390, height: 844 } } },
    { name: "desktop", testMatch: actillion, use: { viewport: { width: 1280, height: 800 } } },
    // T8: the test runner and ACT-DX1 on a 1366x768 Chromebook screen (Kentucky's school laptops).
    { name: "chromebook", testMatch: chromebook, use: { ...devices["Desktop Chrome"], viewport: { width: 1366, height: 768 } } },
    { name: "chromebook-chrome", testMatch: chromebook, use: { ...devices["Desktop Chrome"], channel: "chrome", viewport: { width: 1366, height: 768 } } },
  ],
  webServer: [
    { command: "./e2e/start-backend.sh", url: "http://127.0.0.1:8001/healthz", reuseExistingServer: true, timeout: 60_000 },
    { command: "npx vite --port 5173 --strictPort", url: "http://localhost:5173/actillion", reuseExistingServer: true, timeout: 60_000 },
  ],
});
