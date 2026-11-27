import { useMemo, useState } from 'react'
import Icon from './Icon.jsx'
import { SectionTitle, SmallSampleBadge } from './Badges.jsx'
import { fmtPct, fmtXN } from '../lib/format.js'

const TOP = 5
const SORTS = {
  sai: { label: 'Sai / lượt trả lời lần đầu', fn: (a, b) => b.sai - a.sai || b.n - a.n },
  pct: { label: 'Tỉ lệ sai cao nhất', fn: (a, b) => b.sai / b.n - a.sai / a.n || b.n - a.n },
}

/** Bức tranh lỗi: bảng gốc từ công cụ (không phải chữ của model). */
export default function ErrorSnapshot({ items, totalQuestions, highlightRefs = [], title = 'Câu hay sai' }) {
  const [all, setAll] = useState(false)
  const [sort, setSort] = useState('sai')
  const sorted = useMemo(() => [...items].sort(SORTS[sort].fn), [items, sort])
  const shown = all ? sorted : sorted.slice(0, TOP)
  const hidden = sorted.length - shown.length
  const notInList = totalQuestions != null ? Math.max(0, totalQuestions - items.length) : 0

  return (
    <section aria-labelledby="snapshot-title" className="card anim-fade-up px-6 py-6 sm:px-8">
      <SectionTitle
        icon="bars"
        id="snapshot-title"
        right={
          items.length > 1 && (
            <label className="relative inline-flex items-center">
              <span className="sr-only">Sắp xếp theo</span>
              <select
                value={sort}
                onChange={(e) => setSort(e.target.value)}
                className="h-9 cursor-pointer appearance-none rounded-full border border-transparent bg-canvas pl-4 pr-9 text-label font-medium text-ink-2 hover:border-line"
              >
                {Object.entries(SORTS).map(([k, v]) => (
                  <option key={k} value={k}>
                    {v.label}
                  </option>
                ))}
              </select>
              <Icon name="chevronDown" size={16} className="pointer-events-none absolute right-3 text-ink-2" />
            </label>
          )
        }
      >
        {title}
      </SectionTitle>
      {items.length <= 1 && <p className="mt-1 text-label text-ink-3">sai / lượt trả lời lần đầu</p>}

      <ol className="mt-5 grid gap-2">
        {shown.map((it, i) => {
          const pct = it.pct ?? (100 * it.sai) / it.n
          const hl = highlightRefs.includes(it.ref)
          return (
            <li
              key={it.ref}
              className={`grid grid-cols-[2.25rem_minmax(0,1fr)_auto] items-center gap-x-3.5 sm:grid-cols-[2.75rem_minmax(0,1fr)_auto] sm:gap-x-5 rounded-2xl border px-3 py-3.5 transition-colors sm:px-4 ${
                hl ? 'border-brand-200 bg-brand-50/60' : 'border-line/70'
              }`}
            >
              <span className="flex h-9 w-9 items-center justify-center rounded-full bg-brand-50 text-title sm:h-11 sm:w-11 font-bold text-brand tabular-nums">{i + 1}</span>
              <div className="min-w-0">
                <div className="flex flex-wrap items-center gap-x-3 gap-y-1.5">
                  <span className="ref text-body sm:text-title" title={it.ref}>
                    {it.ref}
                  </span>
                  {it.mau_nho && <SmallSampleBadge />}
                </div>
                <div className="mt-2.5 h-2.5 w-full max-w-[640px] overflow-hidden rounded-full bg-track" aria-hidden>
                  <div className={`anim-grow h-full rounded-full ${it.mau_nho ? 'bar-hatch' : 'bar-fill'}`} style={{ width: `${Math.min(100, pct)}%`, animationDelay: `${i * 60}ms` }} />
                </div>
              </div>
              <div className="pr-1 text-right">
                <div className="text-[1.35rem] font-bold leading-tight tabular-nums">{fmtXN(it)}</div>
                <div className="text-body tabular-nums text-ink-3">{fmtPct(it)}</div>
              </div>
            </li>
          )
        })}
      </ol>

      {(hidden > 0 || notInList > 0) && (
        <div className="mt-4 flex items-center gap-2.5 text-body text-ink-2">
          <Icon name="info" size={19} className="text-ink-3" />
          {hidden > 0 ? (
            <button type="button" className="inline-flex items-center gap-1 font-semibold text-brand hover:underline" onClick={() => setAll(true)}>
              Xem thêm {hidden} câu
              <Icon name="chevronDown" size={16} />
            </button>
          ) : (
            <span>và {notInList} câu khác chưa hiện trong bảng này</span>
          )}
        </div>
      )}
    </section>
  )
}
