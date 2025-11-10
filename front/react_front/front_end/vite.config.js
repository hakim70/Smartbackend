import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  esbuild: {
    loader: "jsx", // Treat .js files as JSX
  },
  base:'/app/',
  optimizeDeps: {
    esbuildOptions: {
      loader: {
        ".js": "jsx", // Explicitly set .js files to use the JSX loader
      },
    },
  },
});