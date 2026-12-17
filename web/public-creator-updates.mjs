const profile = {
  bilibili: /^https:\/\/space\.bilibili\.com\/\d+\/dynamic$/,
  xueqiu: /^https:\/\/xueqiu\.com\/u\/\d+$/,
  youtube: /^https:\/\/www\.youtube\.com\/channel\/UC[\w-]{22}$/,
}
const original = {
  bilibili: { video: /^https:\/\/www\.bilibili\.com\/video\/BV[\w]{10}$/, post: /^https:\/\/www\.bilibili\.com\/opus\/\d+$/ },
  xueqiu: { post: /^https:\/\/xueqiu\.com\/\d+\/\d+$/ },
  youtube: { video: /^https:\/\/www\.youtube\.com\/watch\?v=[\w-]{11}$/ },
}

function hasFields(value, fields) {
  return value && typeof value === 'object' && Object.keys(value).length === fields.length
    && fields.every(field => Object.hasOwn(value, field))
}

function shortText(value, limit) {
  return typeof value === 'string' && value.trim().length > 0 && value.length <= limit && !/[\r\n]/.test(value)
}

export function validatePublicCreatorUpdates(catalog) {
  if (!hasFields(catalog, ['sources', 'items']) || !Array.isArray(catalog.sources) || !Array.isArray(catalog.items)) {
    throw new Error('Invalid public creator catalog')
  }
  const sources = new Map()
  for (const [index, source] of catalog.sources.entries()) {
    if (!hasFields(source, ['id', 'platform', 'author', 'url']) || !shortText(source.id, 80)
      || sources.has(source.id) || !shortText(source.author, 100)
      || !Object.hasOwn(profile, source.platform) || typeof source.url !== 'string'
      || !profile[source.platform].test(source.url)) {
      throw new Error(`Invalid public creator source at row ${index + 1}`)
    }
    sources.set(source.id, source)
  }
  const urls = new Set()
  for (const [index, item] of catalog.items.entries()) {
    const source = sources.get(item?.sourceId)
    if (!hasFields(item, ['sourceId', 'kind', 'url', 'publishedAt']) || !source
      || typeof item.url !== 'string' || urls.has(item.url)
      || !Object.hasOwn(original[source.platform], item.kind) || !original[source.platform][item.kind].test(item.url)
      || typeof item.publishedAt !== 'string' || !/T\d\d:\d\d:\d\d(?:Z|[+-]\d\d:\d\d)$/.test(item.publishedAt)
      || !Number.isFinite(Date.parse(item.publishedAt))) {
      throw new Error(`Invalid public creator update at row ${index + 1}`)
    }
    urls.add(item.url)
  }
}
