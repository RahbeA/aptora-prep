
import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

// Local dev and preview forward /api to Django. Set API_PROXY to use another port, e.g.
// `API_PROXY=http://127.0.0.1:8100 npm run dev`. Leave it unset for `npx playwright test`: its backend
// (e2e/start-backend.sh) listens on 8000.
const apiProxy = process.env.API_PROXY || "http://127.0.0.1:8000";
const proxy = { "/api": apiProxy, "/actillion/f/": apiProxy };

export default defineConfig({
  plugins: [react(), tailwindcss()],

  server: { proxy },

  preview: {
    allowedHosts: ["aptora-frontend-production.up.railway.app"],
    proxy,
  },

  ssr: {
    noExternal: ["lucide-react"],
  },
});
