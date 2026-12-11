import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Starter template (prepared before the event, no features).
// Prepared media lives in /assets at the repo root and is served by the dev server as /assets/...
// The backend runs on :8000; everything under /api is proxied there, so no CORS setup is needed.
export default defineConfig({
  plugins: [react()],
  publicDir: false,
  server: {
    port: 5173,
    proxy: { "/api": "http://127.0.0.1:8000" },
  },
});
