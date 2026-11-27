// Quyết định Duyệt / Sửa / Bỏ qua CHỈ lưu trên trình duyệt này — không gửi đi đâu (spec.md §4 Chỗ người duyệt).
// Bản đã duyệt lưu kèm scope + items để mục Đã duyệt mở lại / sao chép được mà không cần gọi lại BE.
const KEY = 'fe-mock:decisions'

function readAll() {
  try {
    return JSON.parse(localStorage.getItem(KEY) || '{}')
  } catch {
    return {}
  }
}

function writeAll(all) {
  localStorage.setItem(KEY, JSON.stringify(all))
  window.dispatchEvent(new Event('prebrief:decisions'))
}

export function getDecision(key) {
  return readAll()[key] || null
}

export function saveDecision(key, decision) {
  const all = readAll()
  all[key] = decision
  writeAll(all)
}

export function clearDecision(key) {
  const all = readAll()
  delete all[key]
  writeAll(all)
}

export function clearAllDecisions() {
  writeAll({})
}

/** Bản đã duyệt, mới nhất trước. */
export function listApproved() {
  return Object.entries(readAll())
    .filter(([, d]) => d.state === 'approved' && d.scope)
    .map(([key, d]) => ({ key, ...d }))
    .sort((a, b) => (b.decidedAt || '').localeCompare(a.decidedAt || ''))
}

/** Ghi thêm vào một bản đã lưu (vd kết quả buổi trình chiếu). */
export function patchDecision(key, patch) {
  const all = readAll()
  if (!all[key]) return
  all[key] = { ...all[key], ...patch }
  writeAll(all)
}
