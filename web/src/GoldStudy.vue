<script setup>
import { computed } from 'vue'
import { ArrowUpRight, Coins } from '@lucide/vue'
import { sourceState, timestamp } from './format.js'

const props = defineProps({
  quote: { type: Object, required: true },
  sample: { type: Boolean, required: true },
})

const latest = computed(() => props.quote.records[0])
</script>

<template>
  <section id="gold" class="gold-panel" aria-labelledby="gold-title">
    <div class="gold-hero">
      <header class="panel-head">
        <div class="panel-identity">
          <span class="tile-icon gold-icon"><Coins :size="20" aria-hidden="true" /></span>
          <div><h2 id="gold-title">黄金现货参考价</h2><p>XAU / USD · 贵金属</p></div>
        </div>
      </header>
      <p v-if="latest" class="gold-price">{{ latest.usd_per_ounce }} <small>USD / 金衡盎司</small></p>
      <p v-else class="gold-empty">暂无可用报价</p>
      <p class="gold-state" :class="{ warning: quote.attempt.error }"><span class="status-dot"></span>{{ sourceState(quote, sample) }}</p>
    </div>
    <div class="gold-details">
      <dl v-if="latest">
        <dt>来源更新时间</dt><dd><time :datetime="latest.updated_utc">{{ timestamp(latest.updated_utc) }}</time></dd>
        <template v-if="latest.first_ingested_at_utc">
          <dt>Supabase 入库时间</dt><dd><time :datetime="latest.first_ingested_at_utc">{{ timestamp(latest.first_ingested_at_utc) }}</time></dd>
        </template>
        <template v-if="quote.attempt.error && quote.evidence">
          <dt>上次成功采集</dt><dd>{{ timestamp(quote.evidence.collected_at_utc) }}</dd>
        </template>
      </dl>
      <p class="data-meta">北京时间 · 黄金日线待接入</p>
      <div class="gold-links">
        <a href="#source-gold-quote" class="text-link">采集证据</a>
        <a href="https://gold-api.com/docs" class="text-link">Gold API <ArrowUpRight :size="14" aria-hidden="true" /></a>
      </div>
    </div>
  </section>
</template>
