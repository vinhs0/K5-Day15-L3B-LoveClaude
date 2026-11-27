import { useState } from 'react'
import GroupCard from './GroupCard.jsx'
import TimeBudget from './TimeBudget.jsx'
import { Banner, SectionTitle } from './Badges.jsx'
import Icon from './Icon.jsx'
import { diffGroups, summarizeDiff } from '../lib/review.js'

export default function PlanSection({ groups, aiGroups = [], items, editing, onGroupsChange, notes = [], isMockText, approved, onHoverRefs }) {
  const byRef = Object.fromEntries(items.map((it) => [it.ref, it]))
  const diff = diffGroups(aiGroups, groups)
  const touched = diff.edited > 0 || diff.removed > 0 || diff.reordered
  // Khôi phục nhóm đã bỏ về đúng vị trí AI đề xuất (tính theo các nhóm còn lại)
  const restore = (g) => {
    const aiIdx = aiGroups.findIndex((x) => x.id === g.id)
    const before = new Set(aiGroups.slice(0, aiIdx).map((x) => x.id))
    let at = 0
    groups.forEach((x, i) => before.has(x.id) && (at = i + 1))
    const next = [...groups]
    next.splice(at, 0, g)
    onGroupsChange(next)
  }
  const [openIds, setOpenIds] = useState(() => new Set(groups[0] ? [groups[0].id] : []))
  const askedWhy = notes.includes('hoi_nguyen_nhan')

  const toggle = (id) =>
    setOpenIds((s) => {
      const n = new Set(s)
      n.has(id) ? n.delete(id) : n.add(id)
      return n
    })
  const allOpen = groups.length > 0 && groups.every((g) => openIds.has(g.id))

  const update = (i, g) => onGroupsChange(groups.map((x, j) => (j === i ? g : x)))
  const move = (i, d) => {
    const next = [...groups]
    const [g] = next.splice(i, 1)
    next.splice(i + d, 0, g)
    onGroupsChange(next)
  }
  const remove = (i) => onGroupsChange(groups.filter((_, j) => j !== i))

  return (
    <section aria-labelledby="plan-title" className="card anim-fade-up px-6 pb-3 pt-6 sm:px-8">
      <SectionTitle icon="bolt" id="plan-title" right={<TimeBudget groups={groups} />}>
        Kế hoạch chữa đầu giờ
      </SectionTitle>
      <div className="mt-2 flex flex-wrap items-center justify-between gap-x-4 gap-y-1">
        <p className="text-body text-ink-3">
          {approved ? 'Bản đã duyệt.' : 'Bản nháp do hệ thống gợi ý, bạn quyết.'} Nhóm xếp theo thứ tự nên chữa trước.
          {isMockText && ' Nội dung gợi ý là bản mẫu, chưa qua model.'}
        </p>
        {!editing && groups.length > 1 && (
          <button
            type="button"
            className="text-label font-semibold text-brand hover:underline"
            onClick={() => setOpenIds(allOpen ? new Set() : new Set(groups.map((g) => g.id)))}
          >
            {allOpen ? 'Thu gọn tất cả' : 'Mở tất cả'}
          </button>
        )}
      </div>

      {aiGroups.length > 0 && touched && (
        <div className="mt-4 flex flex-wrap items-center gap-x-3 gap-y-2 rounded-2xl border border-brand-100 bg-brand-50/60 px-4 py-3 text-label">
          <Icon name="pencil" size={16} className="text-brand" />
          <span className="font-semibold text-ink-2">So với bản AI: {summarizeDiff(diff)}</span>
          {editing &&
            diff.removedGroups.map((g) => (
              <button key={g.id} type="button" className="chip h-8" onClick={() => restore(g)} title="Đưa nhóm này trở lại kế hoạch">
                <Icon name="undo" size={14} />
                Khôi phục “{g.title}”
              </button>
            ))}
        </div>
      )}

      {askedWhy && (
        <div className="mt-5">
          <Banner tone="brand" icon="info" title="Dữ liệu chỉ cho biết câu nào sai, không cho biết vì sao">
            Các nguyên nhân dưới đây là giả thuyết. Nên hỏi lại lớp 1–2 phút trước khi chữa.
          </Banner>
        </div>
      )}

      {groups.length === 0 ? (
        <div className="my-6 rounded-2xl border border-dashed border-line px-6 py-10 text-center text-ink-3">
          Đã bỏ hết nhóm lỗi. Bấm <span className="font-semibold text-ink-2">Huỷ thay đổi</span> để lấy lại bản nháp.
        </div>
      ) : (
        <ol className="mt-3 divide-y divide-line border-t border-line">
          {groups.map((g, i) => (
            <GroupCard
              key={g.id}
              group={g}
              index={i}
              total={groups.length}
              byRef={byRef}
              open={openIds.has(g.id)}
              onToggle={() => toggle(g.id)}
              editing={editing}
              onChange={(ng) => update(i, ng)}
              onMove={(d) => move(i, d)}
              onRemove={() => remove(i)}
              hypothesisFirst={askedWhy}
              change={diff.perGroup[g.id]}
              onHover={onHoverRefs}
            />
          ))}
        </ol>
      )}
    </section>
  )
}
