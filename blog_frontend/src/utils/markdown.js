import { Marked } from 'marked'
import hljs from 'highlight.js'
import DOMPurify from 'dompurify'

const marked = new Marked({
  gfm: true,
  breaks: true,
  renderer: {
    code({ text, lang }) {
      const language = lang && hljs.getLanguage(lang) ? lang : 'plaintext'
      const highlighted = hljs.highlight(text, { language }).value
      return `<pre><code class="hljs language-${language}">${highlighted}</code></pre>`
    },
  },
})

export function renderMarkdown(content) {
  if (!content) return ''
  const rawHtml = marked.parse(content)
  return DOMPurify.sanitize(rawHtml)
}

export function formatDate(isoStr) {
  if (!isoStr) return ''
  const d = new Date(isoStr)
  if (Number.isNaN(d.getTime())) return String(isoStr).slice(0, 10)
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${y}.${m}.${day}`
}

export function calcAnniversaryDays(dateStr, mode) {
  const [y, m, d] = (dateStr || '').split('-').map(Number)
  if (!y || !m || !d) return { label: '', days: 0 }

  const now = new Date()
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate())
  const target = new Date(y, m - 1, d)
  const MS_PER_DAY = 86400000

  if (mode === 'countup') {
    const diff = Math.floor((today - target) / MS_PER_DAY)
    return diff >= 0
      ? { label: '已经走过', days: diff }
      : { label: '距离开启', days: Math.abs(diff) }
  }

  if (mode === 'countdown') {
    const diff = Math.ceil((target - today) / MS_PER_DAY)
    return diff >= 0
      ? { label: '距离那天还有', days: diff }
      : { label: '已经过去', days: Math.abs(diff) }
  }

  // annual: 每年循环
  let next = new Date(today.getFullYear(), m - 1, d)
  if (next < today) {
    next = new Date(today.getFullYear() + 1, m - 1, d)
  }
  const diff = Math.ceil((next - today) / MS_PER_DAY)
  const years = next.getFullYear() - y
  if (diff === 0) {
    return { label: `今天 · 第 ${Math.max(0, years)} 周年`, days: 0 }
  }
  return {
    label: years > 0 ? `距第 ${years} 周年还有` : '距离今年还有',
    days: diff,
  }
}
