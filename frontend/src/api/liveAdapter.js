// Gọi BE thật theo frontend/API_CONTRACT.md. UI không biết đang chạy Mock hay Live.

export class NetworkError extends Error {
  constructor(message) {
    super(message)
    this.name = 'NetworkError'
  }
}

export function createLiveAdapter(baseUrl = '') {
  const root = baseUrl.replace(/\/+$/, '')

  async function request(path, init) {
    let res
    try {
      res = await fetch(root + path, {
        ...init,
        headers: { 'Content-Type': 'application/json', Accept: 'application/json', ...(init?.headers || {}) },
      })
    } catch (e) {
      throw new NetworkError(`Không kết nối được BE (${root || 'cùng origin'}): ${e.message}`)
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

  return {
    mode: 'live',
    health: () => request('/api/health'),
    listDays: () => request('/api/days'),
    listClasses: (day) => request(`/api/classes?day=${encodeURIComponent(day)}`),
    summarize: (body) => request('/api/summary', { method: 'POST', body: JSON.stringify(body) }),
  }
}
