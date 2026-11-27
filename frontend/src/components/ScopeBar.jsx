import Icon from './Icon.jsx'

export default function ScopeBar({ days, classes, classesSynthetic, day, lop, onDay, onLop, onRun, loading, text, onText, onRunText, dayRef, textRef }) {
  return (
    <section aria-label="Chọn phạm vi" className="no-print card px-6 py-6 sm:px-7">
      <form
        className="flex flex-wrap items-end gap-x-5 gap-y-4"
        onSubmit={(e) => {
          e.preventDefault()
          onRun()
        }}
      >
        <div className="min-w-[200px] flex-1 sm:flex-none">
          <label htmlFor="day" className="field-label">
            <Icon name="calendar" size={19} className="text-brand" />
            Ngày học
          </label>
          <select id="day" ref={dayRef} className="select w-full sm:w-[220px]" value={day} onChange={(e) => onDay(e.target.value)}>
            <option value="" disabled>
              Chọn ngày
            </option>
            {days.map((d) => (
              <option key={d.day} value={d.day}>
                {d.day}
                {d.mau_nho ? ' · ít bài nộp' : ''}
              </option>
            ))}
          </select>
        </div>
        <div className="min-w-[200px] flex-1 sm:flex-none">
          <label htmlFor="lop" className="field-label">
            <Icon name="users" size={19} className="text-brand" />
            Lớp
          </label>
          <select id="lop" className="select w-full sm:w-[200px]" value={lop} onChange={(e) => onLop(e.target.value)} disabled={!day}>
            <option value="">Mọi lớp</option>
            {classes.map((c) => (
              <option key={c} value={c}>
                {c}
                {classesSynthetic ? ' · giả lập' : ''}
              </option>
            ))}
          </select>
        </div>
        <button type="submit" className="btn-primary btn-lg w-full sm:w-auto" disabled={!day || loading}>
          <Icon name="refresh" size={20} className={loading ? 'animate-spin' : ''} />
          {loading ? 'Đang tổng hợp…' : 'Tổng hợp'}
        </button>
      </form>

      <form
        className="mt-5 flex items-center gap-2.5"
        onSubmit={(e) => {
          e.preventDefault()
          if (text.trim()) onRunText()
        }}
      >
        <div className="relative flex-1">
          <Icon name="search" size={20} className="pointer-events-none absolute left-4 top-1/2 -translate-y-1/2 text-ink-2" />
          <label htmlFor="free-text" className="sr-only">
            Hoặc gõ yêu cầu
          </label>
          <input
            id="free-text"
            ref={textRef}
            className="input pl-12"
            placeholder="Hoặc gõ yêu cầu, ví dụ: tổng hợp câu hay sai ngày 4, lớp H201"
            value={text}
            onChange={(e) => onText(e.target.value)}
            onKeyDown={(e) => e.key === 'Escape' && onText('')}
            autoComplete="off"
          />
        </div>
        <button type="submit" className="btn-primary btn-md h-12 shrink-0" disabled={!text.trim() || loading}>
          Gửi
        </button>
        <button
          type="button"
          className="btn-outline h-12 w-12 shrink-0 p-0"
          onClick={() => onText('')}
          disabled={!text}
          aria-label="Xoá yêu cầu đã gõ"
        >
          <Icon name="x" size={20} />
        </button>
      </form>
    </section>
  )
}
