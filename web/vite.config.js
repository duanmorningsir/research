import { readFileSync } from 'node:fs'
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { validatePublicCreatorUpdates } from './public-creator-updates.mjs'

export default defineConfig(({ command }) => {
  if (command === 'build') {
    const catalog = new URL('./data/public-creator-updates.json', import.meta.url)
    validatePublicCreatorUpdates(JSON.parse(readFileSync(catalog, 'utf8')))
  }
  return { base: '/research/', plugins: [vue()] }
})
