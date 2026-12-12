<script setup>
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'

const props = defineProps({ records: { type: Array, required: true } })
const canvas = ref(null)
let observer

function draw() {
  const element = canvas.value
  if (!element) return
  const { width, height } = element.getBoundingClientRect()
  if (!width || !height || props.records.length < 2) return
  const ratio = window.devicePixelRatio || 1
  element.width = Math.round(width * ratio)
  element.height = Math.round(height * ratio)
  const ctx = element.getContext('2d')
  ctx.scale(ratio, ratio)
  const values = props.records.map(record => Number(record.usd_per_eur)).reverse()
  const min = Math.min(...values)
  const max = Math.max(...values)
  const padding = Math.max((max - min) * 0.16, 0.0001)
  const lowest = min - padding
  const span = max - min + 2 * padding
  const right = width - 52
  const bottom = height - 12
  const x = index => 2 + index * (right - 2) / (values.length - 1)
  const y = value => 12 + (bottom - 12) * (1 - (value - lowest) / span)

  ctx.font = '11px ui-monospace, monospace'
  ctx.textBaseline = 'middle'
  for (let index = 0; index < 4; index++) {
    const value = lowest + index * span / 3
    const row = y(value)
    ctx.fillStyle = '#63706b'
    ctx.fillText(value.toFixed(4), right + 8, row)
    ctx.strokeStyle = '#e0e8e4'
    ctx.beginPath()
    ctx.moveTo(2, row)
    ctx.lineTo(right, row)
    ctx.stroke()
  }

  const line = new Path2D()
  values.forEach((value, index) => {
    if (index === 0) line.moveTo(x(index), y(value))
    else line.lineTo(x(index), y(value))
  })
  const area = new Path2D(line)
  area.lineTo(right, bottom)
  area.lineTo(2, bottom)
  area.closePath()
  const gradient = ctx.createLinearGradient(0, 8, 0, bottom)
  gradient.addColorStop(0, '#26815a38')
  gradient.addColorStop(1, '#26815a03')
  ctx.fillStyle = gradient
  ctx.fill(area)
  ctx.strokeStyle = '#1b7350'
  ctx.lineWidth = 2
  ctx.lineJoin = 'round'
  ctx.stroke(line)
  ctx.beginPath()
  ctx.arc(right, y(values.at(-1)), 3.5, 0, Math.PI * 2)
  ctx.fillStyle = '#1b7350'
  ctx.fill()
}

onMounted(() => {
  observer = new ResizeObserver(draw)
  observer.observe(canvas.value)
})
onBeforeUnmount(() => observer?.disconnect())
watch(() => props.records, draw, { flush: 'post' })
</script>

<template>
  <canvas ref="canvas" class="rate-chart" role="img" aria-label="欧元兑美元日频参考汇率走势图。逐日数值可在下方表格中查看。" />
</template>
