/// <reference types="vitest" />
import { fileURLToPath } from "node:url";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

const designSystem = fileURLToPath(new URL("./vendor/design-system/index.tsx", import.meta.url));

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: { "@example/design-system": designSystem },
  },
  server: { port: 5173 },
  test: {
    environment: "jsdom",
    globals: true,
    setupFiles: ["./src/test/setup.ts"],
  },
});
