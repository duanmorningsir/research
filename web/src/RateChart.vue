<script setup>
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import uPlot from 'uplot'
import 'uplot/dist/uPlot.min.css'

const props = defineProps({ records: { type: Array, required: true } })
const host = ref(null)
const cursor = ref(null)
let chart
let observer

const data = computed(() => {
  const records = [...props.records].reverse()
  return [
    records.map(record => Date.parse(record.observation_date) / 1000),
    records.map(record => Number(record.usd_per_eur)),
  ]
})
const selected = computed(() => props.records.at(cursor.value === null ? 0 : props.records.length - 1 - cursor.value))

onMounted(() => {
  const options = {
    width: Math.max(host.value.clientWidth, 1),
    height: host.value.clientHeight,
    tzDate: value => uPlot.tzDate(new Date(value * 1000), 'UTC'),
    legend: { show: false },
    cursor: { drag: { x: false, y: false }, points: { size: 8, fill: '#ffffff', stroke: '#16755a', width: 2 } },
    scales: { x: { time: true } },
    axes: [
      {
        stroke: '#64766d', grid: { show: false }, ticks: { show: false }, size: 31, gap: 8,
        values: (_, ticks) => ticks.map(value => new Date(value * 1000).toISOString().slice(5, 10).replace('-', '/')),
      },
      { side: 1, stroke: '#64766d', grid: { stroke: '#e4ece7' }, ticks: { show: false }, size: 53, gap: 8 },
    ],
    series: [
      {},
      {
        label: 'USD / EUR', stroke: '#16755a', width: 2.2,
        fill: 'rgba(32, 143, 109, 0.12)', points: { show: false },
      },
    ],
    hooks: { setCursor: [plot => { cursor.value = plot.cursor.idx ?? null }] },
  }
  chart = new uPlot(options, data.value, host.value)
  observer = new ResizeObserver(() => {
    if (host.value.clientWidth) {
      chart.setSize({ width: host.value.clientWidth, height: host.value.clientHeight })
    }
  })
  observer.observe(host.value)
})

watch(data, values => {
  cursor.value = null
  chart?.setData(values)
})

onBeforeUnmount(() => {
  observer?.disconnect()
  chart?.destroy()
})
</script>

<template>
  <div class="chart-area">
    <div v-if="selected" class="chart-readout">
      <time :datetime="selected.observation_date">{{ selected.observation_date }}</time>
      <strong>{{ selected.usd_per_eur }}</strong>
    </div>
    <div ref="host" class="rate-chart" role="img" aria-label="EUR/USD 日频参考汇率走势图。完整数值见下方日频记录。" @pointerleave="cursor = null"></div>
  </div>
</template>
