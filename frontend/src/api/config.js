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
  const envMode = import.meta.env.VITE_API_MODE === 'live' ? 'live' : 'mock'
  // baseUrl rỗng = cùng origin (dev: đi qua proxy /api của Vite; prod: BE phục vụ luôn frontend/dist)
  return { mode: envMode, baseUrl: '', ...fromStorage(), ...fromUrl() }
}

export function saveConfig(cfg) {
  localStorage.setItem(KEY, JSON.stringify({ mode: cfg.mode, baseUrl: cfg.baseUrl }))
}
