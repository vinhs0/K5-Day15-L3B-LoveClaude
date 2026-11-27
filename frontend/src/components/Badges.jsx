import Icon from './Icon.jsx'

const TONES = {
  warn: 'bg-warn-bg text-warn-fg border-warn-line',
  stop: 'bg-stop-bg text-stop-fg border-stop-line',
  done: 'bg-done-bg text-done-fg border-done-line',
  brand: 'bg-brand-50 text-brand border-brand-100',
  neutral: 'bg-canvas text-ink-2 border-line',
}

export function Pill({ tone = 'neutral', icon, children, title, size = 'md' }) {
  const s = size === 'sm' ? 'h-6 px-2.5 text-[0.75rem]' : 'h-8 px-3.5 text-label'
  return (
    <span title={title} className={`inline-flex items-center gap-1.5 rounded-full border font-semibold whitespace-nowrap ${s} ${TONES[tone]}`}>
      {icon && <Icon name={icon} size={size === 'sm' ? 13 : 15} />}
      {children}
    </span>
  )
}

export const SmallSampleBadge = ({ size }) => (
  <Pill tone="warn" size={size} title="Câu này có dưới 10 lượt trả lời lần đầu">
    ít bài nộp
  </Pill>
)

export const SyntheticBadge = () => (
  <Pill tone="neutral" icon="info" title="Data BTC không có cột lớp. Số theo lớp là phân lớp giả lập, chỉ để thử luồng lọc lớp.">
    Phân lớp giả lập
  </Pill>
)

/** Dải thông báo: mẫu nhỏ / fallback / ghi chú. */
export function Banner({ tone = 'neutral', icon = 'info', title, children, action }) {
  const tones = {
    warn: 'bg-warn-bg/70 text-warn-fg border-warn-line',
    brand: 'bg-brand-50 text-brand-700 border-brand-100',
    neutral: 'bg-paper text-ink-2 border-line',
  }
  return (
    <div role="status" className={`anim-fade-up flex items-start gap-3.5 rounded-card border px-5 py-4 ${tones[tone]}`}>
      <Icon name={icon} size={20} className="mt-[1px]" />
      <div className="min-w-0 flex-1">
        {title && <p className="font-bold">{title}</p>}
        {children && <div className={title ? 'mt-0.5 opacity-90' : ''}>{children}</div>}
      </div>
      {action}
    </div>
  )
}

/** Tiêu đề khối có icon brand bên trái — dùng cho các card section. */
export function SectionTitle({ icon, children, id, right }) {
  return (
    <div className="flex flex-wrap items-center justify-between gap-x-6 gap-y-3">
      <h2 id={id} className="flex items-center gap-3 text-section font-bold tracking-tight">
        <Icon name={icon} size={24} className="text-brand" />
        {children}
      </h2>
      {right}
    </div>
  )
}
