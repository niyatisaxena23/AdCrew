export const humanize = (k) => k.replace(/_/g, ' ').replace(/^\w/, (c) => c.toUpperCase())
export const getIn = (o, path) => path.reduce((a, k) => (a == null ? a : a[k]), o)
export function setIn(o, path, v) {
  if (!path.length) return v
  const [h, ...rest] = path
  const copy = Array.isArray(o) ? [...o] : { ...(o || {}) }
  copy[h] = setIn(o?.[h], rest, v)
  return copy
}
// Plain-text rendering used by "Copy" and "Download".
export function toText(v, indent = 0) {
  const pad = '  '.repeat(indent)
  if (v == null || v === '') return ''
  if (typeof v !== 'object') return String(v)
  if (Array.isArray(v)) {
    return v.map((x) => (typeof x === 'object' ? `${pad}-\n${toText(x, indent + 1)}` : `${pad}- ${x}`)).join('\n')
  }
  return Object.entries(v).filter(([, x]) => x !== '' && x != null && !(Array.isArray(x) && !x.length))
    .map(([k, x]) => (typeof x === 'object' ? `${pad}${humanize(k)}:\n${toText(x, indent + 1)}` : `${pad}${humanize(k)}: ${x}`)).join('\n')
}
export async function copyText(text) {
  try { await navigator.clipboard.writeText(text) } catch {
    const ta = Object.assign(document.createElement('textarea'), { value: text })
    document.body.appendChild(ta); ta.select(); document.execCommand('copy'); ta.remove()
  }
}
export const toast = (message, kind = 'ok') => window.dispatchEvent(new CustomEvent('toast', { detail: { message, kind } }))
export function download(filename, text, type = 'text/plain') {
  const url = URL.createObjectURL(new Blob([text], { type }))
  Object.assign(document.createElement('a'), { href: url, download: filename }).click()
  URL.revokeObjectURL(url)
}
export const fmtDate = (iso) => new Date(iso).toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: 'numeric' })
