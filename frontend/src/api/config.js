// Công tắc Mock ↔ Live BE. Thứ tự ưu tiên: ?api=live|mock trên URL → lựa chọn đã lưu → VITE_API_MODE → mock.
const KEY = 'fe-mock:api-config'

function fromUrl() {
  const p = new URLSearchParams(window.location.search)
  const mode = p.get('api')
  const base = p.get('base')
  const out = {}
  if (mode === 'live' || mode === 'mock') out.mode = mode
  if (base !== null) out.baseUrl = base
  return out
}

function fromStorage() {
  try {
    return JSON.parse(localStorage.getItem(KEY) || '{}')
  } catch {
    return {}
  }
}

export function loadConfig() {
  // Mặc định: bản build (server.py phục vụ frontend/dist, có BE cùng origin) → live; `npm run dev` → mock.
  // Đặt VITE_API_MODE=live|mock để ép một chế độ.
  const fallback = import.meta.env.PROD ? 'live' : 'mock'
  const envMode = ['live', 'mock'].includes(import.meta.env.VITE_API_MODE) ? import.meta.env.VITE_API_MODE : fallback
  // baseUrl rỗng = cùng origin (dev: đi qua proxy /api của Vite; prod: BE phục vụ luôn frontend/dist)
  return { mode: envMode, baseUrl: '', ...fromStorage(), ...fromUrl() }
}

export function saveConfig(cfg) {
  localStorage.setItem(KEY, JSON.stringify({ mode: cfg.mode, baseUrl: cfg.baseUrl }))
}
