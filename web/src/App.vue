<script setup>
import { computed, nextTick, onMounted, onUnmounted, ref } from 'vue'
import {
  Activity, ArrowUpRight, ChartNoAxesCombined, CircleAlert, Coins, Database,
  Globe2, Inbox, LayoutDashboard, Newspaper, RefreshCw, Sunrise,
} from '@lucide/vue'
import RateChart from './RateChart.vue'
import GoldStudy from './GoldStudy.vue'
import { sourceState, timestamp } from './format.js'
import snapshotUrl from '../data/snapshot.json?url&no-inline'

const navigation = [
  { id: 'top', label: '市场总览', icon: LayoutDashboard },
  { id: 'rates', label: '参考汇率', icon: ChartNoAxesCombined },
  { id: 'gold', label: '黄金观察', icon: Coins },
  { id: 'news', label: '信息中心', icon: Newspaper },
  { id: 'sources', label: '数据来源', icon: Database },
]
const names = { ecb: '欧洲中央银行', 'federal-reserve': '美联储', 'gold-quote': 'Gold API', 'gold-news': '世界银行' }
const licensesUrl = `${import.meta.env.BASE_URL}licenses.txt`
const creatorsUrl = `${import.meta.env.BASE_URL}?view=creators`
const filters = [
  { key: 'all', label: '全部' },
  { key: 'fed', label: '央行' },
  { key: 'gold', label: '黄金' },
  { key: 'creators', label: '博主' },
]
const snapshot = ref(null)
const loadFailed = ref(false)
const active = ref('top')
const range = ref('all')
const newsFilter = ref('all')
const expandedNews = ref(false)

const sources = computed(() => snapshot.value?.sources ?? {})
const fx = computed(() => sources.value.ecb)
const goldQuote = computed(() => sources.value['gold-quote'])
const goldNews = computed(() => sources.value['gold-news'])
const sample = computed(() => snapshot.value?.batch.mode === 'sample')
const rateRecords = computed(() => fx.value?.records ?? [])
const chartRecords = computed(() => range.value === 'all' ? rateRecords.value : rateRecords.value.slice(0, 30))
const latestRate = computed(() => rateRecords.value[0])
const rateChange = computed(() => {
  const [latest, previous] = rateRecords.value
  if (!previous) return null
  return (Number(latest.usd_per_eur) / Number(previous.usd_per_eur) - 1) * 100
})
const summary = computed(() => {
  if (loadFailed.value) return '加载失败'
  if (!snapshot.value) return '加载中'
  if (sample.value) return '测试样本'
  return Object.values(sources.value).some(source => source.attempt.error) ? '部分来源更新失败' : '公开数据快照'
})
const news = computed(() => [
  ...(sources.value['federal-reserve']?.records ?? []).map(record => ({
    key: `fed-${record.version_id}`, group: 'fed', publisher: '美联储', title: '美联储新闻稿',
    published: record.published_utc, url: record.source_url,
  })),
  ...(goldNews.value?.records ?? []).map(record => ({
    key: `gold-${record.version_id}`, group: 'gold', publisher: '世界银行', title: record.title,
    published: record.published_date, url: record.source_url,
  })),
].sort((a, b) => b.published.localeCompare(a.published)))
const filteredNews = computed(() => newsFilter.value === 'all'
  ? news.value : news.value.filter(record => record.group === newsFilter.value))
const visibleNews = computed(() => expandedNews.value ? filteredNews.value : filteredNews.value.slice(0, 4))

function selectNews(key) {
  newsFilter.value = key
  expandedNews.value = false
}

function setActive() {
  const id = location.hash.slice(1)
  active.value = id.startsWith('source-') ? 'sources' : id || 'top'
  const target = document.getElementById(id)
  if (target instanceof HTMLDetailsElement) target.open = true
}

async function loadSnapshot() {
  loadFailed.value = false
  try {
    const response = await fetch(snapshotUrl)
    if (!response.ok) throw new Error('Snapshot request failed')
    snapshot.value = await response.json()
    if (location.hash) {
      await nextTick()
      setActive()
      document.getElementById(location.hash.slice(1))?.scrollIntoView()
    }
  } catch {
    loadFailed.value = true
  }
}

onMounted(() => {
  setActive()
  window.addEventListener('hashchange', setActive)
  loadSnapshot()
})
onUnmounted(() => window.removeEventListener('hashchange', setActive))
</script>

<template>
  <a href="#main-content" class="skip-link">跳至正文</a>
  <div class="workspace" id="top">
    <aside class="sidebar">
      <a href="#top" class="brand">
        <span class="brand-icon"><Sunrise :size="23" :stroke-width="1.8" aria-hidden="true" /></span>
        <span>MornLight <small>Research</small></span>
      </a>
      <nav aria-label="工作台导航">
        <a v-for="item in navigation" :key="item.id" :href="`#${item.id}`"
           :class="{ selected: active === item.id }" :aria-current="active === item.id ? 'location' : undefined">
          <component :is="item.icon" :size="18" aria-hidden="true" />
          <span>{{ item.label }}</span>
        </a>
        <a :href="creatorsUrl"><Inbox :size="18" aria-hidden="true" /> <span>博主更新</span></a>
      </nav>
      <a class="sidebar-link" href="https://github.com/duanmorningsir/research">
        项目仓库 <ArrowUpRight :size="15" aria-hidden="true" />
      </a>
    </aside>

    <main id="main-content" class="main-content">
      <header class="page-header">
        <div>
          <div class="section-label"><Globe2 :size="15" aria-hidden="true" /> 投研工作台</div>
          <h1>市场总览</h1>
        </div>
        <div class="snapshot-status">
          <span class="pill" :class="{ warning: loadFailed || sample || summary.includes('失败') }">
            <span class="status-dot"></span>{{ summary }}
          </span>
          <time v-if="snapshot" :datetime="snapshot.batch.ingested_at_utc">
            <span>{{ timestamp(snapshot.batch.ingested_at_utc) }}</span>
            <span>北京时间 · 批次 #{{ snapshot.batch.id }}</span>
          </time>
        </div>
      </header>

      <div v-if="loadFailed" class="panel empty-panel" role="alert">
        <CircleAlert :size="22" aria-hidden="true" />
        <p>数据快照加载失败。</p>
        <button type="button" class="outline-button" @click="loadSnapshot"><RefreshCw :size="15" aria-hidden="true" /> 重试</button>
      </div>
      <p v-else-if="!snapshot" class="panel empty-panel" role="status">正在加载数据快照…</p>

      <template v-else>
        <div class="market-grid">
          <section v-if="fx" id="rates" class="panel rates-panel" aria-labelledby="rates-title">
            <header class="panel-head">
              <div class="panel-identity">
                <span class="tile-icon green"><Activity :size="19" aria-hidden="true" /></span>
                <div>
                  <h2 id="rates-title">EUR/USD 参考汇率</h2>
                  <p>欧洲中央银行 · 日频参考价</p>
                </div>
              </div>
              <div v-if="rateRecords.length > 30" class="segmented" role="group" aria-label="走势图范围">
                <button type="button" :aria-pressed="range === '30'" @click="range = '30'">近 30 条</button>
                <button type="button" :aria-pressed="range === 'all'" @click="range = 'all'">全部</button>
              </div>
            </header>
            <template v-if="latestRate">
              <div class="market-value-line">
                <p class="market-value">{{ latestRate.usd_per_eur }} <small>USD / EUR</small></p>
                <span v-if="rateChange !== null" class="market-change" :class="{ down: rateChange < 0 }">
                  {{ rateChange > 0 ? '+' : '' }}{{ rateChange.toFixed(2) }}% <span>较上个公布日</span>
                </span>
              </div>
              <p class="data-meta">公布日期 {{ latestRate.observation_date }}<span v-if="fx.attempt.error" class="inline-warning"> · 上次成功数据</span></p>
              <RateChart v-if="chartRecords.length > 1" :records="chartRecords" />
              <p v-else class="chart-empty">当前只有一条汇率记录。</p>
              <details class="rate-details">
                <summary>查看 {{ rateRecords.length }} 条日频记录</summary>
                <div class="table-wrap">
                  <table>
                    <thead><tr><th scope="col">公布日期</th><th scope="col">每欧元兑美元</th><th scope="col">首次入库批次</th></tr></thead>
                    <tbody>
                      <tr v-for="record in rateRecords" :key="record.version_id">
                        <td>{{ record.observation_date }}</td><td>{{ record.usd_per_eur }}</td><td>#{{ record.first_batch_id }}</td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              </details>
            </template>
            <p v-else class="chart-empty">暂无有效汇率记录。</p>
          </section>

          <GoldStudy v-if="goldQuote" :quote="goldQuote" :sample="sample" />
        </div>

        <div class="detail-grid">
          <section id="news" class="panel news-panel" aria-labelledby="news-title">
            <header class="panel-head">
              <div class="panel-identity">
                <span class="tile-icon green"><Newspaper :size="19" aria-hidden="true" /></span>
                <div>
                  <h2 id="news-title">信息中心</h2>
                  <p>按来源发布时间排序</p>
                </div>
              </div>
              <div class="segmented" role="group" aria-label="资讯筛选">
                <button v-for="filter in filters" :key="filter.key" type="button"
                        :aria-pressed="newsFilter === filter.key" @click="selectNews(filter.key)">{{ filter.label }}</button>
              </div>
            </header>
            <ul v-if="visibleNews.length" class="news-list">
              <li v-for="item in visibleNews" :key="item.key">
                <div>
                  <div class="news-meta">
                    <span>{{ item.publisher }}</span>
                    <time :datetime="item.published">{{ item.group === 'fed' ? timestamp(item.published) : item.published }}<span v-if="item.group === 'fed'"> 北京时间</span></time>
                  </div>
                  <h3 :lang="item.group === 'gold' ? 'en' : undefined">{{ item.title }}</h3>
                </div>
                <a v-if="!sample" class="article-link" :href="item.url"
                   :aria-label="`查看${item.publisher}原文`">原文 <ArrowUpRight :size="15" aria-hidden="true" /></a>
              </li>
            </ul>
            <div v-else-if="newsFilter === 'creators'" class="empty-text creator-empty">
              <p>动态采集受限，暂无可核验的黄金观点。</p>
              <a href="https://space.bilibili.com/3493095180077757/dynamic" class="text-link">查看博主动态 <ArrowUpRight :size="14" aria-hidden="true" /></a>
            </div>
            <p v-else class="empty-text">暂无该分类资讯。</p>
            <button v-if="filteredNews.length > 4" class="outline-button more-news" type="button"
                    @click="expandedNews = !expandedNews">{{ expandedNews ? '收起资讯' : `查看全部 ${filteredNews.length} 条` }}</button>
          </section>

          <section id="sources" class="panel sources-panel" aria-labelledby="sources-title">
            <header class="panel-head">
              <div class="panel-identity">
                <span class="tile-icon amber"><Database :size="19" aria-hidden="true" /></span>
                <div>
                  <h2 id="sources-title">数据来源</h2>
                  <p>采集状态与批次证据</p>
                </div>
              </div>
            </header>
            <details v-for="(source, key) in sources" :id="`source-${key}`" :key="key" class="source-row">
              <summary>
                <span class="source-label">{{ names[key] ?? key }}</span>
                <span class="source-state" :class="{ warning: source.attempt.error }">{{ sourceState(source, sample) }}</span>
              </summary>
              <dl>
                <dt>本次采集</dt><dd>{{ timestamp(source.attempt.collected_at_utc) }} 北京时间</dd>
                <template v-if="source.attempt.error">
                  <dt>异常</dt><dd>{{ source.attempt.error }}<template v-if="source.attempt.http_status"> · HTTP {{ source.attempt.http_status }}</template></dd>
                </template>
                <template v-if="source.evidence">
                  <dt>成功批次</dt><dd>#{{ source.evidence.batch_id }} · {{ source.evidence.records_seen }} 条</dd>
                  <dt v-if="source.attempt.error">上次成功</dt><dd v-if="source.attempt.error">{{ timestamp(source.evidence.collected_at_utc) }}</dd>
                  <dt>适配器</dt><dd>{{ source.evidence.adapter_version }}</dd>
                  <dt>输入 SHA-256</dt><dd class="hash">{{ source.evidence.body_sha256 }}</dd>
                </template>
              </dl>
              <a class="text-link" :href="source.attempt.url">查看来源 <ArrowUpRight :size="14" aria-hidden="true" /></a>
            </details>
            <a v-if="snapshot.workflow_url" class="text-link source-run" :href="snapshot.workflow_url">查看本批次运行 <ArrowUpRight :size="14" aria-hidden="true" /></a>
          </section>
        </div>

        <footer class="page-footer">
          <span>参考汇率按 ECB 公布日历归档。带时间的记录以北京时间显示。</span>
          <a :href="licensesUrl" class="text-link">开源许可</a>
        </footer>
      </template>
    </main>
  </div>
</template>
