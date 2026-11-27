import { useEffect, useState } from 'react'

/** Công tắc Mock ↔ Live BE + địa chỉ BE + kiểm kết nối. Dùng trong menu Demo (phần kỹ thuật, không hiện với giảng viên). */
export default function DataSourceForm({ config, onConfig, api }) {
  const [base, setBase] = useState(config.baseUrl)
  const [health, setHealth] = useState(null)
  useEffect(() => setBase(config.baseUrl), [config.baseUrl])

  const checkHealth = async () => {
    setHealth({ state: 'loading' })
    try {
      const h = await api.health()
      setHealth({ state: 'ok', detail: `${h.provider || '—'} · ${h.model || '—'}` })
    } catch (e) {
      setHealth({ state: 'error', detail: e.message })
    }
  }

  return (
    <div className="grid gap-6">
      <fieldset>
        <legend className="field-label">Lấy dữ liệu từ</legend>
        <div className="grid grid-cols-2 gap-3">
          {[
            { id: 'mock', label: 'Mock', hint: 'dữ liệu mẫu trong trình duyệt' },
            { id: 'live', label: 'Live BE', hint: 'gọi /api theo API_CONTRACT' },
          ].map((m) => (
            <label
              key={m.id}
              className={`cursor-pointer rounded-2xl border px-4 py-3 transition-colors ${
                config.mode === m.id ? 'border-brand bg-brand-50 ring-1 ring-brand' : 'border-line hover:border-brand-200'
              }`}
            >
              <input
                type="radio"
                name="mode"
                className="sr-only"
                checked={config.mode === m.id}
                onChange={() => {
                  setHealth(null)
                  onConfig({ ...config, mode: m.id })
                }}
              />
              <span className={`block font-bold ${config.mode === m.id ? 'text-brand' : ''}`}>{m.label}</span>
              <span className="block text-label text-ink-3">{m.hint}</span>
            </label>
          ))}
        </div>
      </fieldset>

      <div>
        <label htmlFor="base-url" className="field-label">
          Địa chỉ BE
        </label>
        <div className="flex gap-2">
          <input
            id="base-url"
            className="input font-mono text-label"
            placeholder="để trống = cùng origin (proxy /api)"
            value={base}
            onChange={(e) => setBase(e.target.value)}
            onBlur={() => base !== config.baseUrl && onConfig({ ...config, baseUrl: base.trim() })}
          />
          <button type="button" className="btn-outline btn-md h-12 shrink-0" onClick={checkHealth}>
            Kiểm tra
          </button>
        </div>
        {health && (
          <p className={`mt-2 text-label ${health.state === 'ok' ? 'text-done-fg' : health.state === 'error' ? 'text-stop-fg' : 'text-ink-3'}`}>
            {health.state === 'loading' ? 'Đang kiểm…' : health.state === 'ok' ? `Kết nối được · ${health.detail}` : health.detail}
          </p>
        )}
        <p className="mt-3 text-label text-ink-3">
          Cũng bật được bằng URL: <span className="font-mono">?api=live&amp;base=http://localhost:8000</span>
        </p>
      </div>
    </div>
  )
}
