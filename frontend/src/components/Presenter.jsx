import { useCallback, useEffect, useRef, useState } from 'react'
import Icon from './Icon.jsx'
import { lopLabel } from '../lib/format.js'

const fmt = (ms) => {
  const s = Math.max(0, Math.round(ms / 1000))
  return `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`
}

/**
 * Trình chiếu đầu giờ: chiếu câu kiểm tra nhanh lên màn lớp, kèm đồng hồ theo kế hoạch và danh sách tick "đã chữa".
 * Phím: Space chạy / dừng · Enter đánh dấu đã chữa rồi sang nhóm sau · ← → chuyển nhóm · Esc thoát.
 * Khi thoát, trả { doneIds, elapsedMs } để lưu vào bản đã duyệt (chỉ trên máy này).
 */
export default function Presenter({ groups, scope, initialDone = [], onClose }) {
  const [idx, setIdx] = useState(0)
  const [running, setRunning] = useState(false)
  const [elapsed, setElapsed] = useState({}) // id → ms đã dùng
  const [done, setDone] = useState(() => new Set(initialDone))
  const last = useRef(null)

  const g = groups[idx]
  const plannedMs = groups.reduce((s, x) => s + x.minutes, 0) * 60000
  const usedMs = Object.values(elapsed).reduce((s, x) => s + x, 0)
  const groupUsed = g ? elapsed[g.id] || 0 : 0
  const groupPlanned = g ? g.minutes * 60000 : 0

  // Đồng hồ: cộng thời gian vào nhóm đang chiếu khi đang chạy
  useEffect(() => {
    if (!running || !g) return
    last.current = performance.now()
    const t = setInterval(() => {
      const now = performance.now()
      const dt = now - last.current
      last.current = now
      setElapsed((e) => ({ ...e, [g.id]: (e[g.id] || 0) + dt }))
    }, 250)
    return () => clearInterval(t)
  }, [running, g])

  const go = useCallback((d) => setIdx((x) => Math.max(0, Math.min(groups.length - 1, x + d))), [groups.length])
  const toggleDone = useCallback(
    (id) =>
      setDone((s) => {
        const n = new Set(s)
        n.has(id) ? n.delete(id) : n.add(id)
        return n
      }),
    [],
  )
  const markAndNext = useCallback(() => {
    if (!g) return
    setDone((s) => new Set(s).add(g.id))
    if (idx < groups.length - 1) go(1)
    else setRunning(false)
  }, [g, idx, groups.length, go])
  const close = useCallback(() => onClose({ doneIds: [...done], elapsedMs: usedMs }), [onClose, done, usedMs])

  useEffect(() => {
    const onKey = (e) => {
      if (e.key === 'Escape') close()
      else if (e.key === ' ') {
        e.preventDefault()
        setRunning((r) => !r)
      } else if (e.key === 'Enter') {
        e.preventDefault()
        markAndNext()
      } else if (e.key === 'ArrowRight') go(1)
      else if (e.key === 'ArrowLeft') go(-1)
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [close, markAndNext, go])

  const overTotal = usedMs - plannedMs
  const overGroup = groupUsed - groupPlanned
  const allDone = groups.length > 0 && groups.every((x) => done.has(x.id))

  return (
    <div role="dialog" aria-modal="true" aria-label="Trình chiếu đầu giờ" className="fixed inset-0 z-50 flex flex-col border-t-4 border-brand bg-paper">
      {/* thanh trên: phạm vi · đồng hồ · thoát */}
      <div className="flex flex-wrap items-center justify-between gap-4 border-b border-line px-6 py-4 sm:px-10">
        <p className="text-label font-semibold text-ink-3">
          {scope.day} · {lopLabel(scope.lop)} · Chữa đầu giờ
        </p>

        <div className="flex items-center gap-3">
          <span className={`flex items-center gap-2 rounded-full px-4 py-2 font-mono text-title font-semibold tabular-nums ${overTotal > 0 ? 'bg-warn-bg text-warn-fg' : 'bg-canvas text-ink'}`}>
            <Icon name="timer" size={20} className={overTotal > 0 ? '' : 'text-brand'} />
            {fmt(usedMs)}
            <span className="text-ink-3">/ {fmt(plannedMs)}</span>
          </span>
          <button
            type="button"
            className={running ? 'btn-outline btn-md' : 'btn-primary btn-md'}
            onClick={() => setRunning((r) => !r)}
            aria-keyshortcuts="Space"
          >
            <Icon name={running ? 'pause' : 'play'} size={18} />
            {running ? 'Dừng' : usedMs > 0 ? 'Chạy tiếp' : 'Bắt đầu'}
          </button>
          <button
            type="button"
            className="btn-ghost h-11 w-11 p-0"
            onClick={() => {
              setRunning(false)
              setElapsed({})
            }}
            disabled={usedMs === 0}
            aria-label="Đặt lại đồng hồ"
            title="Đặt lại đồng hồ"
          >
            <Icon name="refresh" size={18} />
          </button>
        </div>

        <button type="button" className="btn-ghost btn-sm" onClick={close}>
          Thoát <kbd className="font-mono text-[0.7rem] text-ink-3">Esc</kbd>
        </button>
      </div>

      <div className="flex min-h-0 flex-1">
        {/* cột trái: danh sách nhóm + tick đã chữa */}
        <aside className="hidden w-[300px] shrink-0 flex-col gap-1.5 overflow-y-auto border-r border-line bg-canvas/60 p-4 md:flex">
          <p className="eyebrow px-2 pb-1">
            Đã chữa {done.size}/{groups.length}
          </p>
          {groups.map((x, i) => {
            const used = elapsed[x.id] || 0
            const over = used > x.minutes * 60000
            const isDone = done.has(x.id)
            return (
              <div
                key={x.id}
                className={`flex items-start gap-3 rounded-2xl border px-3 py-3 transition-colors ${
                  i === idx ? 'border-brand-200 bg-paper shadow-sm' : 'border-transparent hover:bg-paper'
                }`}
              >
                <button
                  type="button"
                  onClick={() => toggleDone(x.id)}
                  className={`mt-0.5 flex h-6 w-6 shrink-0 items-center justify-center rounded-full border-2 transition-colors ${
                    isDone ? 'border-brand bg-brand text-paper' : 'border-line bg-paper text-transparent hover:border-brand-200'
                  }`}
                  aria-pressed={isDone}
                  aria-label={`${isDone ? 'Bỏ đánh dấu' : 'Đánh dấu đã chữa'}: ${x.title}`}
                >
                  <Icon name="check" size={14} strokeWidth={3} />
                </button>
                <button type="button" onClick={() => setIdx(i)} className="min-w-0 flex-1 text-left">
                  <span className={`block font-semibold leading-snug ${isDone ? 'text-ink-3 line-through decoration-ink-3/50' : ''}`}>
                    {i + 1}. {x.title}
                  </span>
                  <span className={`mt-0.5 block font-mono text-[0.75rem] tabular-nums ${over ? 'text-warn-fg' : 'text-ink-3'}`}>
                    {fmt(used)} / {String(x.minutes).padStart(2, '0')}:00
                  </span>
                </button>
              </div>
            )
          })}
        </aside>

        {/* giữa: câu kiểm tra nhanh, chữ to cho màn chiếu */}
        <main className="flex min-w-0 flex-1 flex-col px-6 sm:px-12">
          <div className="flex flex-1 items-center justify-center py-8">
            {g ? (
              <div key={g.id} className="anim-fade-up w-full max-w-4xl text-center">
                <p className="eyebrow mb-3">
                  Nhóm {idx + 1}/{groups.length} · Câu kiểm tra nhanh
                </p>
                <p className="mb-8 text-title font-semibold text-brand">{g.title}</p>
                <p className="text-balance text-[clamp(1.75rem,4vw,3rem)] font-semibold leading-tight tracking-tight">{g.quick_check || '—'}</p>
              </div>
            ) : (
              <p className="text-ink-3">Kế hoạch chưa có nhóm nào.</p>
            )}
          </div>

          {g && (
            <div className="mx-auto w-full max-w-3xl pb-8">
              {/* thời gian của nhóm đang chiếu */}
              <div className="mb-2 flex justify-between text-label tabular-nums text-ink-3">
                <span>Thời gian nhóm này</span>
                <span className={overGroup > 0 ? 'font-semibold text-warn-fg' : ''}>
                  {overGroup > 0 ? `Quá ${fmt(overGroup)} so với ${g.minutes} phút` : `${fmt(groupUsed)} / ${g.minutes} phút`}
                </span>
              </div>
              <div className="h-2 overflow-hidden rounded-full bg-track" aria-hidden>
                <div
                  className={`h-full rounded-full transition-[width] duration-300 ${overGroup > 0 ? 'bg-[#e8a26f]' : 'bar-fill'}`}
                  style={{ width: `${Math.min(100, (100 * groupUsed) / Math.max(1, groupPlanned))}%` }}
                />
              </div>

              <div className="mt-6 flex items-center justify-center gap-3">
                <button type="button" className="btn-outline h-12 w-12 p-0" onClick={() => go(-1)} disabled={idx === 0} aria-label="Nhóm trước">
                  <Icon name="chevronLeft" />
                </button>
                {done.has(g.id) ? (
                  <button type="button" className="btn-outline btn-lg" onClick={() => toggleDone(g.id)}>
                    <Icon name="check" size={18} className="text-brand" />
                    Đã chữa · bỏ đánh dấu
                  </button>
                ) : (
                  <button type="button" className="btn-primary btn-lg" onClick={markAndNext} aria-keyshortcuts="Enter">
                    <Icon name="check" size={18} />
                    {idx < groups.length - 1 ? 'Đã chữa · sang nhóm sau' : 'Đã chữa nhóm cuối'}
                  </button>
                )}
                <button type="button" className="btn-outline h-12 w-12 p-0" onClick={() => go(1)} disabled={idx >= groups.length - 1} aria-label="Nhóm sau">
                  <Icon name="chevronRight" />
                </button>
              </div>
              <p className="mt-4 text-center text-label text-ink-3">
                {allDone ? 'Đã chữa hết các nhóm trong kế hoạch. Bấm Esc để quay lại.' : 'Space chạy / dừng · Enter đã chữa · ← → chuyển nhóm · Esc thoát'}
              </p>
            </div>
          )}
        </main>
      </div>
    </div>
  )
}
