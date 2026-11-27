export const BUDGET = 10
const SHADES = ['#a0153e', '#c93a63', '#de7b98', '#eba9bc', '#f3c4d2']

/** Ngân sách 10 phút đầu giờ: mỗi nhóm lỗi một đoạn màu, báo đủ / còn / lố. */
export default function TimeBudget({ groups }) {
  const total = groups.reduce((s, g) => s + (Number(g.minutes) || 0), 0)
  const over = total - BUDGET
  const cells = []
  groups.forEach((g, gi) => {
    for (let m = 0; m < g.minutes; m++) cells.push(gi)
  })

  let note
  if (over > 0) note = <span className="font-semibold text-warn-fg">Lố {over} phút so với 10 phút đầu giờ</span>
  else if (over < 0) note = <span>Còn {-over} phút để hỏi nhanh lớp</span>
  else note = <span>Vừa đủ 10 phút</span>

  return (
    <div className="flex flex-wrap items-center gap-x-4 gap-y-2" aria-label={`Đã dùng ${total} trên ${BUDGET} phút`}>
      <div className="flex gap-1" aria-hidden>
        {Array.from({ length: Math.max(BUDGET, total) }).map((_, i) => {
          const gi = cells[i]
          const overCell = i >= BUDGET
          return (
            <span
              key={i}
              className="h-3 w-5 rounded-full transition-colors duration-200"
              style={{ background: gi === undefined ? 'var(--color-track)' : overCell ? '#e8a26f' : SHADES[gi % SHADES.length] }}
            />
          )
        })}
      </div>
      <span className="text-body tabular-nums text-ink-3">
        <span className="font-semibold text-ink-2">
          {total}/{BUDGET} phút
        </span>{' '}
        · {note}
      </span>
    </div>
  )
}
