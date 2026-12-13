import { defineConfig } from "@playwright/test";

// npx playwright test  (starts Django on :8000 with a fresh database, and Vite on :5173)
// Set PYTHON to the Python that has backend/requirements.txt installed.
export default defineConfig({
  testDir: "e2e",
  timeout: 180_000,
  workers: 1,
  reporter: "list",
  use: { baseURL: "http://localhost:5173", trace: "off" },
  projects: [
    { name: "phone", use: { viewport: { width: 390, height: 844 } } },
    { name: "desktop", use: { viewport: { width: 1280, height: 800 } } },
  ],
  webServer: [
    { command: "./e2e/start-backend.sh", url: "http://127.0.0.1:8000/healthz", reuseExistingServer: true, timeout: 60_000 },
    { command: "npx vite --port 5173 --strictPort", url: "http://localhost:5173/actillion", reuseExistingServer: true, timeout: 60_000 },
  ],
});
