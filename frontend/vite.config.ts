
import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [react(), tailwindcss()],

  // Local dev: /api is forwarded to Django on port 8000.
  server: {
    proxy: {
      "/api": "http://127.0.0.1:8000",
      "/actillion/f/": "http://127.0.0.1:8000",
    },
  },

  preview: {
    allowedHosts: ["aptora-frontend-production.up.railway.app"],
    proxy: {
      "/api": "http://127.0.0.1:8000",
      "/actillion/f/": "http://127.0.0.1:8000",
    },
  },

  ssr: {
    noExternal: ["lucide-react"],
  },
});
