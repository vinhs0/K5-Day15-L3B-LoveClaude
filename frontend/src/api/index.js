// Điểm vào duy nhất UI dùng để lấy dữ liệu. UI không import mockAdapter / liveAdapter trực tiếp.
import { createMockAdapter } from './mockAdapter.js'
import { createLiveAdapter } from './liveAdapter.js'
import { assertAnonymous, assertSummaryShape } from './guard.js'

export { loadConfig, saveConfig } from './config.js'
export { GuardError } from './guard.js'
export { AuthError, NetworkError } from './liveAdapter.js'

export function createApi(config) {
  const raw = config.mode === 'live' ? createLiveAdapter(config.baseUrl) : createMockAdapter()

  return {
    mode: raw.mode,
    health: () => raw.health(),
    /** Người dùng đang đăng nhập ({username, display_name}) hoặc null. */
    me: () => raw.me(),
    /** Ném AuthError nếu sai tên / mật khẩu hoặc đang bị tạm khoá. */
    login: (username, password) => raw.login(username, password),
    logout: () => raw.logout(),
    async listDays() {
      const res = assertAnonymous(await raw.listDays())
      return Array.isArray(res) ? res : res.days || []
    },
    async listClasses(day) {
      const res = assertAnonymous(await raw.listClasses(day))
      return { classes: res.classes || [], synthetic: Boolean(res.synthetic) }
    },
    /** body: { day: "Day04" | null, lop: "H201" | null, text?: string } */
    async summarize(body) {
      const res = assertAnonymous(await raw.summarize(body))
      if (raw.mode === 'mock' && res.status === 'mock_chua_co') return res
      return assertSummaryShape(res)
    },
    /** Hỏi đáp về bản tin đang mở. body: { scope: {day, lop}, question, history: [{role, text}], groups } */
    async chat(body) {
      const res = assertAnonymous(await raw.chat(body))
      if (!res || typeof res.answer !== 'string') throw new Error('Response /api/chat thiếu trường answer.')
      return res
    },
  }
}
