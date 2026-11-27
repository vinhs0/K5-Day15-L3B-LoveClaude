export const fmtXN = (item) => `${item.sai}/${item.n}`
export const fmtPct = (item) => `${Math.round(item.pct ?? (100 * item.sai) / item.n)}%`
export const scopeKey = (scope) => `${scope.day}|${scope.lop || 'all'}`
export const lopLabel = (lop) => (lop ? `Lớp ${lop}` : 'Mọi lớp')
export const fmtNum = (n) => (n == null ? null : n.toLocaleString('vi-VN'))
export const fmtTime = (iso) =>
  new Date(iso).toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' }) +
  ' · ' +
  new Date(iso).toLocaleDateString('vi-VN', { day: '2-digit', month: '2-digit' })

/** Các mẩu thông tin phạm vi — chỉ hiện mẩu nào có số. */
export function scopeFacts(scope) {
  const facts = []
  if (scope.hoc_vien != null) facts.push(`${fmtNum(scope.hoc_vien)} học viên`)
  if (scope.sai != null && scope.luot != null) facts.push(`${fmtNum(scope.sai)}/${fmtNum(scope.luot)} lượt sai lần đầu`)
  if (scope.so_cau != null) facts.push(`${scope.so_cau} câu có bài nộp`)
  return facts
}
