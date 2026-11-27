import { useEffect, useState } from 'react'
import Icon from './Icon.jsx'

// Các bước giống luồng spec.md §4. FE không nhận tiến độ thật từ BE (một request duy nhất),
// nên 2 bước đầu (code, nhanh) chuyển theo nhịp ước lượng; bước gọi model đứng chờ đến khi có kết quả.
const STEPS = [
  { label: 'Kiểm yêu cầu', hint: 'không nhận yêu cầu đòi tên hay mã học viên', at: 0 },
  { label: 'Lấy câu sai từ dữ liệu', hint: 'gộp theo câu, chỉ lần trả lời đầu', at: 450 },
  { label: 'Gom nhóm lỗi và viết gợi ý chữa', hint: null, at: 1000 },
  { label: 'Kiểm trích dẫn', hint: 'mọi mã câu và x/N phải khớp bảng gốc', at: Infinity },
]

export default function ProgressSteps({ mode }) {
  const [ms, setMs] = useState(0)
  useEffect(() => {
    const start = performance.now()
    const t = setInterval(() => setMs(performance.now() - start), 200)
    return () => clearInterval(t)
  }, [])

  const active = STEPS.reduce((a, s, i) => (ms >= s.at ? i : a), 0)
  const secs = Math.floor(ms / 1000)

  return (
    <div className="grid gap-5" aria-busy="true" aria-live="polite">
      <section className="card anim-fade-up px-6 py-6 sm:px-8">
        <p className="flex items-center gap-2.5 text-title font-bold">
          <Icon name="refresh" size={20} className="animate-spin text-brand" />
          Đang chuẩn bị bản tin
          {secs >= 3 && <span className="text-body font-medium tabular-nums text-ink-3">· {secs} giây</span>}
        </p>
        <ol className="mt-5 grid gap-3 sm:grid-cols-4">
          {STEPS.map((s, i) => {
            const state = i < active ? 'done' : i === active ? 'active' : 'todo'
            const hint = s.hint ?? (mode === 'mock' ? 'bản mẫu, chưa gọi model' : 'model đang viết bản nháp')
            return (
              <li
                key={s.label}
                className={`rounded-2xl border px-4 py-3.5 transition-colors duration-300 ${
                  state === 'active' ? 'border-brand-200 bg-brand-50/70' : 'border-line/80'
                }`}
              >
                <span className="flex items-center gap-2.5">
                  <span
                    className={`flex h-6 w-6 shrink-0 items-center justify-center rounded-full text-[0.72rem] font-bold transition-colors ${
                      state === 'done' ? 'bg-brand text-paper' : state === 'active' ? 'bg-paper text-brand ring-2 ring-brand' : 'bg-canvas text-ink-3'
                    }`}
                  >
                    {state === 'done' ? <Icon name="check" size={13} strokeWidth={3} /> : i + 1}
                  </span>
                  <span className={`font-semibold leading-snug ${state === 'todo' ? 'text-ink-3' : ''}`}>{s.label}</span>
                </span>
                <span className="mt-1.5 block pl-[2.125rem] text-label text-ink-3">{hint}</span>
              </li>
            )
          })}
        </ol>
        {secs >= 15 && <p className="mt-4 text-label text-ink-3">Model có thể mất đến khoảng 30 giây cho một bản tin. Bạn vẫn có thể chờ thêm.</p>}
      </section>
      <div className="card grid gap-3 px-8 py-7" aria-hidden>
        <div className="skeleton h-7 w-40" />
        {[0, 1, 2].map((i) => (
          <div key={i} className="skeleton h-14 w-full" />
        ))}
      </div>
    </div>
  )
}
