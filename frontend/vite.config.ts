
import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

// Local dev and preview forward /api to Django on 8001 (8000 is another local project's port). Set API_PROXY
// to use another port, e.g. `API_PROXY=http://127.0.0.1:8100 npm run dev`. Leave it unset for
// `npx playwright test`: its backend (e2e/start-backend.sh) and CI's listen on 8001 too.
const apiProxy = process.env.API_PROXY || "http://127.0.0.1:8001";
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
