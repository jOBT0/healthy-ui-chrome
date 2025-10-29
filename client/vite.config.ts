import { dirname, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react-swc'
import tsconfigPaths from 'vite-tsconfig-paths'

export default defineConfig(({ mode }) => {
  const isExtensionBuild = mode === 'extension'
  const rootDir = dirname(fileURLToPath(import.meta.url))

  return {
    base: isExtensionBuild ? './' : '/',
    plugins: [react(), tsconfigPaths()],
    build: {
      outDir: isExtensionBuild ? resolve(rootDir, '../extension/dist') : 'dist',
      emptyOutDir: true
    }
  }
})
