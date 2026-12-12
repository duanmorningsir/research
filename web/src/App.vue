<script setup>
import { computed, nextTick, onMounted, ref } from 'vue'
import RateChart from './RateChart.vue'
import GoldStudy from './GoldStudy.vue'
import snapshotUrl from '../data/snapshot.json?url&no-inline'

const snapshot = ref(null)
const loadFailed = ref(false)
const range = ref('all')
const fx = computed(() => snapshot.value?.sources.ecb)
const rss = computed(() => snapshot.value?.sources['federal-reserve'])
const goldQuote = computed(() => snapshot.value?.sources['gold-quote'])
const goldNews = computed(() => snapshot.value?.sources['gold-news'])
const referenceSources = computed(() => ({ ecb: fx.value, 'federal-reserve': rss.value }))
const rateRecords = computed(() => fx.value?.records ?? [])
const chartRecords = computed(() => range.value === 'all' ? rateRecords.value : rateRecords.value.slice(0, 30))
const latest = computed(() => rateRecords.value[0])
const sourceNames = { ecb: '欧洲中央银行', 'federal-reserve': '美联储' }
const timestampFormat = new Intl.DateTimeFormat('zh-CN', {
  timeZone: 'UTC', year: 'numeric', month: '2-digit', day: '2-digit',
  hour: '2-digit', minute: '2-digit', hourCycle: 'h23',
})

function timestamp(value) {
  return `${timestampFormat.format(new Date(value))} UTC`
}

function status(source) {
  if (!source.evidence) return '暂无可用数据'
  if (source.attempt.error) return '采集失败 · 上次成功数据'
  return '采集成功'
}

onMounted(async () => {
  try {
    const response = await fetch(snapshotUrl)
    if (!response.ok) throw new Error('Snapshot request failed')
    snapshot.value = await response.json()
    if (location.hash) {
      await nextTick()
      document.getElementById(location.hash.slice(1))?.scrollIntoView()
    }
  } catch {
    loadFailed.value = true
  }
})
</script>

<template>
  <header class="topbar">
    <div class="wrap topbar-content">
      <a class="brand" href="#top"><span class="brand-mark" aria-hidden="true"></span>MornLight Research</a>
      <nav aria-label="工作台">
        <a v-if="goldQuote && goldNews" href="#gold">黄金</a>
        <a href="#rates">参考汇率</a>
        <a href="#news">央行资讯</a>
        <a href="#sources">数据来源</a>
      </nav>
    </div>
  </header>

  <main id="top" class="wrap">
    <div class="intro">
      <h1>投研工作台</h1>
      <p v-if="snapshot">最近批次 <b>#{{ snapshot.batch.id }}</b><span aria-hidden="true"> · </span>{{ timestamp(snapshot.batch.ingested_at_utc) }}</p>
    </div>
    <p v-if="loadFailed" class="notice" role="alert">数据快照加载失败。请刷新页面重试。</p>
    <p v-else-if="!snapshot" role="status">正在加载数据快照…</p>
    <template v-else>
      <p v-if="snapshot.batch.mode === 'sample'" class="notice" role="status">当前展示固定测试样本。</p>

      <GoldStudy v-if="goldQuote && goldNews" :quote="goldQuote" :news="goldNews" :sample="snapshot.batch.mode === 'sample'" />

      <div class="overview">
        <section id="rates" class="card rates" aria-labelledby="rates-title">
          <div class="section-head">
            <div>
              <h2 id="rates-title">参考汇率</h2>
              <p class="subtle">EUR / USD · 每欧元兑美元 · ECB 日频</p>
            </div>
            <div v-if="rateRecords.length > 30" class="segmented" role="group" aria-label="走势图范围">
              <button type="button" :aria-pressed="range === '30'" @click="range = '30'">近 30 条</button>
              <button type="button" :aria-pressed="range === 'all'" @click="range = 'all'">全部</button>
            </div>
          </div>
          <template v-if="latest">
            <div class="rate-value">{{ latest.usd_per_eur }} <span>USD</span></div>
            <p class="subtle">公布日期 {{ latest.observation_date }} · {{ latest.calendar_timezone }}</p>
            <RateChart :records="chartRecords" />
            <div class="date-range subtle">
              <span>{{ chartRecords.at(-1).observation_date }}</span>
              <span>{{ chartRecords[0].observation_date }}</span>
            </div>
            <details>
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
          <p v-else>暂无有效汇率记录。</p>
          <a class="text-link" href="#source-ecb">查看 ECB 采集证据 <span aria-hidden="true">↗</span></a>
        </section>

        <section id="sources" class="card sources" aria-labelledby="sources-title">
          <h2 id="sources-title">数据来源</h2>
          <article v-for="(source, key) in referenceSources" :id="`source-${key}`" :key="key">
            <a class="source-name" :href="source.attempt.url">{{ sourceNames[key] }} <span aria-hidden="true">↗</span></a>
            <p class="source-status" :class="{ warning: source.attempt.error }">{{ status(source) }}</p>
            <dl>
              <dt>最近采集</dt>
              <dd>{{ timestamp(source.attempt.collected_at_utc) }}</dd>
              <template v-if="source.attempt.error">
                <dt>采集异常</dt><dd>{{ source.attempt.error }}<template v-if="source.attempt.http_status"> · HTTP {{ source.attempt.http_status }}</template></dd>
              </template>
              <template v-if="source.evidence">
                <dt>数据批次</dt><dd>#{{ source.evidence.batch_id }} · {{ source.evidence.records_seen }} 条</dd>
                <template v-if="source.attempt.error">
                  <dt>上次成功</dt><dd>{{ timestamp(source.evidence.collected_at_utc) }}</dd>
                </template>
              </template>
            </dl>
            <details v-if="source.evidence">
              <summary>采集证据</summary>
              <dl>
                <dt>适配器</dt><dd>{{ source.evidence.adapter_version }}</dd>
                <dt>输入 SHA-256</dt><dd class="hash">{{ source.evidence.body_sha256 }}</dd>
              </dl>
            </details>
          </article>
          <a v-if="snapshot.workflow_url" class="text-link" :href="snapshot.workflow_url">查看构建运行 <span aria-hidden="true">↗</span></a>
        </section>
      </div>

      <section id="news" class="card news" aria-labelledby="news-title">
        <div class="section-head">
          <div>
            <h2 id="news-title">央行资讯</h2>
            <p class="subtle">美联储新闻稿 · {{ rss.records.length }} 条</p>
          </div>
          <a class="text-link" href="#source-federal-reserve">查看 RSS 采集证据 <span aria-hidden="true">↗</span></a>
        </div>
        <ul v-if="rss.records.length" class="releases">
          <li v-for="record in rss.records" :key="record.version_id">
            <div>
              <time :datetime="record.published_utc">{{ timestamp(record.published_utc) }}</time>
              <span class="subtle">首次入库 #{{ record.first_batch_id }}</span>
            </div>
            <a v-if="snapshot.batch.mode === 'live'" :href="record.source_url">原文 <span aria-hidden="true">↗</span></a>
            <span v-else class="subtle">样本条目</span>
          </li>
        </ul>
        <p v-else>暂无有效资讯记录。</p>
      </section>
      <footer>
        ECB 参考汇率按公布日历归档。新闻发布时间统一显示为 UTC。
      </footer>
    </template>
  </main>
</template>
