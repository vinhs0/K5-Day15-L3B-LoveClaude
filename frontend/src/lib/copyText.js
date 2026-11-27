import { fmtXN, lopLabel, scopeFacts } from './format.js'

/** Bản tin dạng chữ để giảng viên TỰ dán vào kênh lớp. Hệ thống không gửi. */
export function buildDraftText(scope, items, groups) {
  const byRef = Object.fromEntries(items.map((it) => [it.ref, it]))
  const lines = []
  lines.push(`Bản tin lỗi pre-class — ${scope.day} · ${lopLabel(scope.lop)}${scope.lop_synthetic ? ' (phân lớp giả lập)' : ''}`)
  const facts = scopeFacts(scope)
  if (facts.length) lines.push(facts.join(' · '))
  lines.push('')
  groups.forEach((g, i) => {
    lines.push(`${i + 1}. ${g.title} (${g.minutes} phút)`)
    const refs = g.refs
      .map((r) => byRef[r])
      .filter(Boolean)
      .map((it) => `${it.ref} ${fmtXN(it)}${it.mau_nho ? ' — ít bài nộp' : ''}`)
    if (refs.length) lines.push(`   Câu: ${refs.join('; ')}`)
    if (g.fix) lines.push(`   Chữa: ${g.fix}`)
    if (g.quick_check) lines.push(`   Kiểm tra nhanh: ${g.quick_check}`)
    if (g.hypothesis) lines.push(`   Giả thuyết (cần hỏi lại lớp): ${g.hypothesis}`)
    lines.push('')
  })
  return lines.join('\n').trim()
}

export function buildTableText(scope, items) {
  const lines = [`Câu hay sai — ${scope.day} · ${lopLabel(scope.lop)}`]
  items.forEach((it) => lines.push(`${it.ref}  ${fmtXN(it)}${it.mau_nho ? '  (ít bài nộp)' : ''}`))
  return lines.join('\n')
}
