const researchTime = new Intl.DateTimeFormat('zh-CN', {
  timeZone: 'Asia/Shanghai', year: 'numeric', month: '2-digit', day: '2-digit',
  hour: '2-digit', minute: '2-digit', hourCycle: 'h23',
})

export function timestamp(value) {
  return researchTime.format(new Date(value))
}

export function sourceState(source, sample) {
  if (source.attempt.error) return source.evidence ? '更新失败 · 上次成功数据' : '更新失败 · 暂无数据'
  if (!source.evidence) return '暂无可用数据'
  return sample ? '测试样本' : '采集成功'
}
