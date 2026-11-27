import Icon from './Icon.jsx'
import { Pill, SmallSampleBadge } from './Badges.jsx'
import { fmtXN } from '../lib/format.js'

function RefChips({ refs, byRef, locked }) {
  return (
    <div className="flex flex-wrap gap-2">
      {refs.map((r) => {
        const it = byRef[r]
        if (!it) return null
        return (
          <span
            key={r}
            className="inline-flex items-center gap-2.5 rounded-full border border-line bg-paper py-1 pl-3.5 pr-2.5 text-label"
            title={locked ? 'Số lấy từ dữ liệu, không sửa được' : undefined}
          >
            <span className="font-medium text-ink-2 break-words">{r}</span>
            <span className="font-bold tabular-nums">{fmtXN(it)}</span>
            {it.mau_nho && <SmallSampleBadge size="sm" />}
            {locked && <Icon name="lock" size={14} className="text-ink-3" />}
          </span>
        )
      })}
    </div>
  )
}

function Field({ label, icon, children, className = '' }) {
  return (
    <div className={className}>
      <p className="mb-1.5 flex items-center gap-2 text-label font-bold text-ink-2">
        {icon && <Icon name={icon} size={16} className="text-brand" />}
        {label}
      </p>
      {children}
    </div>
  )
}

export default function GroupCard({ group, index, total, byRef, open, onToggle, editing, onChange, onMove, onRemove, hypothesisFirst, onHover, change }) {
  const set = (k) => (e) => onChange({ ...group, [k]: e.target.value })
  const setMinutes = (m) => onChange({ ...group, minutes: Math.max(1, Math.min(10, m)) })

  const hypothesis = (
    <div className={`rounded-2xl border px-4 py-3.5 ${hypothesisFirst ? 'border-brand-100 bg-brand-50/70' : 'border-line/70 bg-canvas/70'}`}>
      <Field label="Giả thuyết · cần hỏi lại lớp" icon="info">
        {editing ? (
          <textarea className="textarea" rows={2} value={group.hypothesis} onChange={set('hypothesis')} />
        ) : (
          <p className="text-ink-2">{group.hypothesis}</p>
        )}
      </Field>
    </div>
  )

  return (
    <li
      className={`rounded-2xl transition-colors ${open || editing ? 'bg-paper' : ''}`}
      onMouseEnter={() => onHover?.(group.refs)}
      onMouseLeave={() => onHover?.([])}
      onFocus={() => onHover?.(group.refs)}
    >
      <div className="flex items-start gap-4 py-5">
        <span className="mt-0.5 flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-ink text-title font-bold text-paper tabular-nums">{index + 1}</span>

        <div className="min-w-0 flex-1">
          <div className="flex flex-wrap items-start justify-between gap-x-4 gap-y-3">
            {editing ? (
              <input className="input h-11 min-w-[240px] flex-1 text-title font-semibold" value={group.title} onChange={set('title')} aria-label={`Tên nhóm lỗi ${index + 1}`} />
            ) : (
              <button type="button" onClick={onToggle} className="group flex min-w-0 flex-1 items-center gap-2.5 text-left" aria-expanded={open}>
                <h3 className="text-[1.2rem] font-bold leading-snug">{group.title}</h3>
                <Icon name="chevronUp" size={20} className={`text-ink-2 transition-transform group-hover:text-brand ${open ? '' : 'rotate-180'}`} />
              </button>
            )}

            {editing ? (
              <div className="flex shrink-0 items-center gap-1">
                <div className="mr-1.5 flex h-11 items-center rounded-ctl border border-line bg-paper" role="group" aria-label="Số phút">
                  <button type="button" className="flex h-full w-9 items-center justify-center text-ink-2 hover:text-brand" onClick={() => setMinutes(group.minutes - 1)} aria-label="Bớt 1 phút">
                    <Icon name="minus" size={16} />
                  </button>
                  <span className="w-14 text-center text-label font-bold tabular-nums">{group.minutes} phút</span>
                  <button type="button" className="flex h-full w-9 items-center justify-center text-ink-2 hover:text-brand" onClick={() => setMinutes(group.minutes + 1)} aria-label="Thêm 1 phút">
                    <Icon name="plus" size={16} />
                  </button>
                </div>
                <button type="button" className="btn-ghost h-11 w-11 p-0" onClick={() => onMove(-1)} disabled={index === 0} aria-label="Đưa lên">
                  <Icon name="arrowUp" />
                </button>
                <button type="button" className="btn-ghost h-11 w-11 p-0" onClick={() => onMove(1)} disabled={index === total - 1} aria-label="Đưa xuống">
                  <Icon name="arrowDown" />
                </button>
                <button type="button" className="btn-ghost h-11 w-11 p-0 hover:text-stop-fg" onClick={onRemove} aria-label="Bỏ nhóm này">
                  <Icon name="trash" />
                </button>
              </div>
            ) : (
              <span className="mt-0.5 inline-flex shrink-0 items-center gap-2 text-body tabular-nums text-ink-3">
                <Icon name="clock" size={20} />
                {group.minutes} phút
              </span>
            )}
          </div>

          <div className="mt-3 flex flex-wrap items-center gap-2">
            <RefChips refs={group.refs} byRef={byRef} locked={editing} />
            {change === 'edited' && (
              <Pill tone="brand" size="sm" icon="pencil" title="Nội dung nhóm này đã khác bản AI đề xuất">
                Đã sửa so với bản AI
              </Pill>
            )}
          </div>

          {(open || editing) && (
            <div className="anim-fade-up mt-5 grid gap-4">
              {hypothesisFirst && hypothesis}
              <div className="grid gap-4 md:grid-cols-2">
                <Field label="Gợi ý chữa" icon="pencil">
                  {editing ? <textarea className="textarea" rows={3} value={group.fix} onChange={set('fix')} /> : <p>{group.fix}</p>}
                </Field>
                <Field label="Câu kiểm tra nhanh" icon="checkCircle">
                  {editing ? <textarea className="textarea" rows={3} value={group.quick_check} onChange={set('quick_check')} /> : <p>{group.quick_check}</p>}
                </Field>
              </div>
              {!hypothesisFirst && hypothesis}
            </div>
          )}
        </div>
      </div>
    </li>
  )
}
