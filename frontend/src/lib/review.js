// So bản nháp AI đề xuất với bản giảng viên đã duyệt — để thấy giảng viên giữ / sửa / bỏ gì.
// Chỉ so nội dung nhóm lỗi; không có dữ liệu học viên nào ở đây.
import { lopLabel } from './format.js'

/** "2026-11-27 21:58" theo giờ máy (không phải UTC). */
const localStamp = (iso) => {
  const d = new Date(iso)
  const p = (n) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}`
}

const FIELDS = ['title', 'fix', 'quick_check', 'hypothesis', 'minutes']

/**
 * @returns {{ total, kept, edited, removed, reordered, perGroup: Record<string,'kept'|'edited'|'added'>, removedGroups: object[] }}
 */
export function diffGroups(aiGroups = [], current = []) {
  const aiById = Object.fromEntries(aiGroups.map((g) => [g.id, g]))
  const curIds = new Set(current.map((g) => g.id))
  const perGroup = {}
  let kept = 0
  let edited = 0
  for (const g of current) {
    const ai = aiById[g.id]
    if (!ai) {
      perGroup[g.id] = 'added'
      continue
    }
    const changed = FIELDS.some((f) => String(ai[f] ?? '').trim() !== String(g[f] ?? '').trim())
    perGroup[g.id] = changed ? 'edited' : 'kept'
    changed ? edited++ : kept++
  }
  const removedGroups = aiGroups.filter((g) => !curIds.has(g.id))
  const aiOrder = aiGroups.map((g) => g.id).filter((id) => curIds.has(id))
  const curOrder = current.map((g) => g.id).filter((id) => aiById[id])
  const reordered = aiOrder.join('|') !== curOrder.join('|')
  return { total: aiGroups.length, kept, edited, removed: removedGroups.length, reordered, perGroup, removedGroups }
}

/** Câu tóm tắt ngắn: "AI đề xuất 3 nhóm · giữ 1 · sửa 1 · bỏ 1 · đổi thứ tự". */
export function summarizeDiff(d) {
  const parts = [`AI đề xuất ${d.total} nhóm`, `giữ ${d.kept}`, `sửa ${d.edited}`, `bỏ ${d.removed}`]
  if (d.reordered) parts.push('đổi thứ tự')
  return parts.join(' · ')
}

/**
 * Bảng Markdown để dán vào validation/log.md. Mỗi dòng là một bản tin đã duyệt trên máy này.
 * Có cột chế độ (mock / live) và model, để không ai nhầm lượt chạy mock là bằng chứng người dùng thật.
 */
export function buildReviewMarkdown(approved) {
  const head = [
    '| Thời điểm duyệt | Phạm vi | Chế độ · model | AI đề xuất | Giữ | Sửa | Bỏ | Đổi thứ tự | Phút kế hoạch | Đã chữa trên lớp |',
    '|---|---|---|---|---|---|---|---|---|---|',
  ]
  const rows = approved.map((a) => {
    const d = diffGroups(a.aiGroups || a.groups, a.groups)
    const minutes = a.groups.reduce((s, g) => s + g.minutes, 0)
    const taught = a.taught ? `${a.taught.doneIds.length}/${a.groups.length}` : '—'
    const scope = `${a.scope.day} · ${lopLabel(a.scope.lop)}${a.scope.lop_synthetic ? ' (giả lập)' : ''}`
    return `| ${localStamp(a.decidedAt)} | ${scope} | ${a.mode || '—'} · ${a.model || '—'} | ${d.total} | ${d.kept} | ${d.edited} | ${d.removed} | ${d.reordered ? 'có' : 'không'} | ${minutes} | ${taught} |`
  })
  return [...head, ...rows].join('\n')
}
