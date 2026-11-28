// Gọi BE thật theo frontend/API_CONTRACT.md. UI không biết đang chạy Mock hay Live.

export class NetworkError extends Error {
  constructor(message) {
    super(message)
    this.name = 'NetworkError'
  }
}

/** Chưa đăng nhập, hết phiên, hoặc sai tên / mật khẩu (HTTP 401, 429 ở /api/auth/login). */
export class AuthError extends Error {
  constructor(message, code) {
    super(message)
    this.name = 'AuthError'
    this.code = code
  }
}

export function createLiveAdapter(baseUrl = '') {
  const root = baseUrl.replace(/\/+$/, '')

  async function request(path, init) {
    let res
    try {
      res = await fetch(root + path, {
        ...init,
        credentials: 'include', // cookie phiên (HttpOnly) — cùng origin hoặc BE bật CORS kèm credentials
        headers: { 'Content-Type': 'application/json', Accept: 'application/json', ...(init?.headers || {}) },
      })
    } catch (e) {
      throw new NetworkError(`Không kết nối được BE (${root || 'cùng origin'}): ${e.message}`)
    }
    if (res.status === 401 || (res.status === 429 && path.startsWith('/api/auth/'))) {
      const body = await res.json().catch(() => ({}))
      throw new AuthError(body.error || 'Chưa đăng nhập hoặc phiên đã hết hạn.', body.code)
    }
    if (!res.ok) {
      const body = await res.text().catch(() => '')
      throw new NetworkError(`BE trả HTTP ${res.status}${body ? ': ' + body.slice(0, 200) : ''}`)
    }
    try {
      return await res.json()
    } catch {
      throw new NetworkError('BE không trả JSON hợp lệ.')
    }
  }

  const post = (path, body) => request(path, { method: 'POST', body: JSON.stringify(body || {}) })

  return {
    mode: 'live',
    health: () => request('/api/health'),
    me: async () => {
      try {
        return (await request('/api/auth/me')).user
      } catch (e) {
        if (e instanceof AuthError) return null
        throw e
      }
    },
    login: async (username, password) => (await post('/api/auth/login', { username, password })).user,
    logout: () => post('/api/auth/logout'),
    listDays: () => request('/api/days'),
    listClasses: (day) => request(`/api/classes?day=${encodeURIComponent(day)}`),
    summarize: (body) => post('/api/summary', body),
    chat: (body) => post('/api/chat', body),
  }
}
