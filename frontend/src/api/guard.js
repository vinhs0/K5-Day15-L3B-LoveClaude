// Lớp chặn cuối ở FE: dù BE trả gì, không bao giờ hiển thị mã học viên hay cột học viên.
// spec.md §4 "Ẩn danh từ thiết kế dữ liệu" — FE chỉ là lớp phòng thủ thêm, BE vẫn phải tự gộp theo câu.

const STUDENT_CODE = /\bL0\d{3}\b/
const FORBIDDEN_KEYS = new Set(['hv', 'hoc_vien_id', 'learner_id'])

export const STATUSES = ['ok', 'fallback', 'khong_co_du_lieu', 'khong_co_lop', 'thieu_day', 'tu_choi']

export class GuardError extends Error {
  constructor(message) {
    super(message)
    this.name = 'GuardError'
  }
}

function findForbiddenKey(value, path = '$') {
  if (Array.isArray(value)) {
    for (let i = 0; i < value.length; i++) {
      const hit = findForbiddenKey(value[i], `${path}[${i}]`)
      if (hit) return hit
    }
  } else if (value && typeof value === 'object') {
    for (const [k, v] of Object.entries(value)) {
      if (FORBIDDEN_KEYS.has(k)) return `${path}.${k}`
      const hit = findForbiddenKey(v, `${path}.${k}`)
      if (hit) return hit
    }
  }
  return null
}

/** Ném GuardError nếu payload có dấu hiệu lộ danh tính học viên. */
export function assertAnonymous(payload) {
  const text = JSON.stringify(payload)
  if (STUDENT_CODE.test(text)) {
    throw new GuardError('Dữ liệu trả về có chuỗi giống mã học viên nên đã chặn hiển thị.')
  }
  const key = findForbiddenKey(payload)
  if (key) {
    throw new GuardError(`Dữ liệu trả về có trường học viên (${key}) nên đã chặn hiển thị.`)
  }
  return payload
}

/** Kiểm hình dạng tối thiểu của response /api/summary. */
export function assertSummaryShape(res) {
  if (!res || typeof res !== 'object') throw new Error('Response rỗng hoặc không phải JSON object.')
  if (!STATUSES.includes(res.status)) {
    throw new Error(`Trường status không hợp lệ: ${JSON.stringify(res.status)}. Xem frontend/API_CONTRACT.md.`)
  }
  if (res.status === 'ok' || res.status === 'fallback') {
    if (!res.scope || !Array.isArray(res.items)) {
      throw new Error('status ok/fallback cần có scope và items[]. Xem frontend/API_CONTRACT.md.')
    }
  }
  return res
}
