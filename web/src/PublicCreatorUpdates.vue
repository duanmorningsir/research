<script setup>
import { computed, ref } from 'vue'
import { ArrowUpRight, Inbox, LayoutDashboard, Sunrise } from '@lucide/vue'
import catalog from '../data/public-creator-updates.json'

const base = import.meta.env.BASE_URL
const platforms = { bilibili: 'B 站', xueqiu: '雪球', youtube: 'YouTube' }
const sources = new Map(catalog.sources.map(source => [source.id, source]))
const timeZone = 'Asia/Shanghai'
const day = new Intl.DateTimeFormat('zh-CN', { timeZone, dateStyle: 'long' })
const time = new Intl.DateTimeFormat('zh-CN', { timeZone, timeStyle: 'short', hourCycle: 'h23' })
const storageKey = 'mornlight:creator-reviewed:public'
const platform = ref('')
const author = ref('')
const kind = ref('')
const pendingOnly = ref(false)
const reviewed = ref(new Set(readReviewed()))
const saveError = ref(false)
const availableSources = computed(() => catalog.sources.filter(source => !platform.value || source.platform === platform.value))
const matching = computed(() => catalog.items.filter(item => {
  const source = sources.get(item.sourceId)
  return (!author.value || source.id === author.value) && (!platform.value || source.platform === platform.value)
    && (!kind.value || item.kind === kind.value)
}))
const pending = computed(() => matching.value.filter(item => !reviewed.value.has(item.url)))
const groups = computed(() => {
  const byDay = new Map()
  for (const item of pendingOnly.value ? pending.value : matching.value) {
    const date = day.format(new Date(item.publishedAt))
    if (!byDay.has(date)) byDay.set(date, [])
    byDay.get(date).push(item)
  }
  return byDay
})

function readReviewed() {
  try {
    const saved = JSON.parse(localStorage.getItem(storageKey) ?? '[]')
    return Array.isArray(saved) ? saved : []
  } catch {
    return []
  }
}

function toggleReviewed(url) {
  const next = new Set(reviewed.value)
  if (!next.delete(url)) next.add(url)
  try {
    localStorage.setItem(storageKey, JSON.stringify([...next]))
    saveError.value = false
    reviewed.value = next
  } catch {
    saveError.value = true
  }
}
</script>

<template>
  <a href="#creator-main" class="skip-link">跳至正文</a>
  <div class="workspace">
    <aside class="sidebar">
      <a :href="base" class="brand">
        <span class="brand-icon"><Sunrise :size="23" aria-hidden="true" /></span>
        <span>MornLight <small>Research</small></span>
      </a>
      <nav aria-label="工作台导航">
        <a :href="base"><LayoutDashboard :size="18" aria-hidden="true" /> 市场工作台</a>
        <a href="?view=creators" class="selected" aria-current="page"><Inbox :size="18" aria-hidden="true" /> 博主更新</a>
      </nav>
    </aside>

    <main id="creator-main" class="main-content creator-page">
      <header class="page-header">
        <div><h1>博主更新</h1><p>公开原站链接 · 随站点发布更新 · 北京时间</p></div>
      </header>
      <div class="creator-controls" aria-label="筛选博主更新">
        <div class="segmented" aria-label="查看状态">
          <button type="button" :aria-pressed="!pendingOnly" @click="pendingOnly = false">全部更新 {{ matching.length }}</button>
          <button type="button" :aria-pressed="pendingOnly" @click="pendingOnly = true">待查看 {{ pending.length }}</button>
        </div>
        <select v-model="platform" aria-label="筛选平台" @change="author = ''">
          <option value="">全部平台</option>
          <option v-for="(label, id) in platforms" :key="id" :value="id">{{ label }}</option>
        </select>
        <select v-model="author" aria-label="筛选博主">
          <option value="">全部博主</option>
          <option v-for="source in availableSources" :key="source.id" :value="source.id">{{ source.author }}</option>
        </select>
        <select v-model="kind" aria-label="筛选类型">
          <option value="">全部类型</option><option value="post">帖子</option><option value="video">视频</option>
        </select>
      </div>
      <p v-if="saveError" role="alert">当前浏览器无法保存已查看状态。</p>
      <p v-if="!groups.size" class="panel" role="status">没有符合当前筛选条件的更新。</p>
      <section v-for="[date, items] in groups" :key="date" class="creator-day" :aria-label="date">
        <h2>{{ date }}</h2>
        <article v-for="item in items" :key="item.url" class="panel creator-entry">
          <time :datetime="item.publishedAt">{{ time.format(new Date(item.publishedAt)) }}</time>
          <div class="creator-byline">
            <a :href="sources.get(item.sourceId).url" target="_blank" rel="noopener noreferrer">{{ sources.get(item.sourceId).author }}</a>
            <span>{{ platforms[sources.get(item.sourceId).platform] }} · {{ item.kind === 'video' ? '视频投稿' : '帖子' }}</span>
          </div>
          <button type="button" class="creator-review" @click="toggleReviewed(item.url)">
            {{ reviewed.has(item.url) ? '恢复待查看' : '标记已查看' }}
          </button>
          <a class="text-link" :href="item.url" target="_blank" rel="noopener noreferrer">
            {{ item.kind === 'video' ? '打开视频' : '打开原文' }} <ArrowUpRight :size="15" aria-hidden="true" />
          </a>
        </article>
      </section>
    </main>
  </div>
</template>

<style scoped>
.creator-page { max-width: 1040px; padding-bottom: 36px; }
.page-header p, .creator-entry time, .creator-byline span { color: var(--muted); font-size: 13px; }
.page-header p { margin-top: 8px; }
.creator-controls { display: flex; flex-wrap: wrap; gap: 9px; margin-bottom: 22px; }
.creator-controls select, .creator-review { border: 1px solid var(--line); border-radius: 8px; background: white; color: var(--ink); padding: 7px 9px; font: inherit; font-size: 13px; }
.creator-day { display: grid; gap: 8px; margin: 0 0 20px; }
.creator-day h2 { color: var(--muted); font-size: 14px; }
.creator-entry { display: grid; grid-template-columns: 48px 1fr auto auto; align-items: center; gap: 12px; padding: 12px 15px; }
.creator-byline { display: grid; gap: 3px; overflow-wrap: anywhere; }
.creator-byline a { width: fit-content; font-weight: 650; }
.creator-byline a:hover { text-decoration: underline; }
@media (max-width: 560px) {
  .creator-entry { grid-template-columns: auto 1fr; }
  .creator-entry .text-link { justify-self: end; }
}
</style>
