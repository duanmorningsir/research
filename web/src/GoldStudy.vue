<script setup>
import { computed } from 'vue'

const props = defineProps({
  quote: { type: Object, required: true },
  news: { type: Object, required: true },
  sample: { type: Boolean, required: true },
})

const latest = computed(() => props.quote.records[0])
const formatTime = new Intl.DateTimeFormat('zh-CN', {
  timeZone: 'UTC', year: 'numeric', month: '2-digit', day: '2-digit',
  hour: '2-digit', minute: '2-digit', hourCycle: 'h23',
})
const timestamp = value => `${formatTime.format(new Date(value))} UTC`

function state(source) {
  if (source.attempt.error) return source.evidence ? '更新失败 · 显示上次成功数据' : '更新失败 · 暂无数据'
  return props.sample ? '固定测试样本' : '采集成功'
}
</script>

<template>
  <section id="gold" class="gold-study" aria-labelledby="gold-heading">
    <div class="gold-heading">
      <h2 id="gold-heading">黄金</h2>
      <p class="subtle">XAU / USD · 贵金属</p>
    </div>
    <div class="gold-grid">
      <article class="card" aria-labelledby="gold-quote-title">
        <h3 id="gold-quote-title">现货参考价</h3>
        <p class="source-status" :class="{ warning: quote.attempt.error }">{{ state(quote) }}</p>
        <template v-if="latest">
          <p class="rate-value">{{ latest.usd_per_ounce }} <span>USD / 盎司</span></p>
          <p class="subtle">来源更新时间 {{ timestamp(latest.updated_utc) }}</p>
          <p v-if="latest.first_ingested_at_utc" class="subtle">Supabase 入库时间 {{ timestamp(latest.first_ingested_at_utc) }}</p>
        </template>
        <p v-else class="subtle">暂无可用的黄金报价。</p>
        <p class="subtle">供应商报价快照 · 日线历史待接入</p>
        <a class="text-link" href="https://gold-api.com/docs">Gold API 报价来源</a>
        <dl v-if="quote.evidence">
          <dt>最近成功采集</dt><dd>{{ timestamp(quote.evidence.collected_at_utc) }} · #{{ quote.evidence.batch_id }}</dd>
        </dl>
      </article>

      <article class="card" aria-labelledby="gold-news-title">
        <h3 id="gold-news-title">重要资讯</h3>
        <p class="source-status" :class="{ warning: news.attempt.error }">{{ state(news) }}</p>
        <ul v-if="news.records.length" class="releases gold-articles">
          <li v-for="item in news.records" :key="item.version_id">
            <div>
              <a v-if="!sample" :href="item.source_url" lang="en">{{ item.title }}</a>
              <span v-else lang="en">{{ item.title }}</span>
              <p class="subtle">世界银行 · <time :datetime="item.published_date">{{ item.published_date }}</time></p>
            </div>
          </li>
        </ul>
        <p v-else class="subtle">暂无已核验的黄金资讯。</p>
        <p class="subtle">首条来源为人工选定的月度报告。</p>
        <dl v-if="news.evidence">
          <dt>最近成功采集</dt><dd>{{ timestamp(news.evidence.collected_at_utc) }} · #{{ news.evidence.batch_id }}</dd>
        </dl>
      </article>

      <article class="card" aria-labelledby="gold-creator-title">
        <h3 id="gold-creator-title">博主观点</h3>
        <p class="source-status warning">动态采集受限</p>
        <p class="subtle">B 站要求验证码验证。暂无可核验的黄金观点。</p>
        <a class="text-link" href="https://space.bilibili.com/3493095180077757/dynamic">打开 B 站动态</a>
      </article>
    </div>
  </section>
</template>
