import { createApp } from 'vue'
import App from './App.vue'
import './style.css'

if (new URLSearchParams(location.search).get('view') === 'creators') {
  const { default: PublicCreatorUpdates } = await import('./PublicCreatorUpdates.vue')
  document.title = '博主更新 · MornLight Research'
  createApp(PublicCreatorUpdates).mount('#app')
} else {
  createApp(App).mount('#app')
}
