import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// The dashboard calls the Python engine through /api.
const engine = process.env.STUDIO_ENGINE_URL ?? "http://127.0.0.1:8000";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: { "/api": engine },
  },
});
