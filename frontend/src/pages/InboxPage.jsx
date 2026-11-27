import Icon from '../components/Icon.jsx'
import { Pill, SectionTitle } from '../components/Badges.jsx'
import { fmtTime, lopLabel } from '../lib/format.js'
import { diffGroups, summarizeDiff } from '../lib/review.js'

/** Đã duyệt: các bản tin đã duyệt trên máy này — mở lại, sao chép, hoặc trình chiếu trước giờ lên lớp. */
export default function InboxPage({ approved, onOpen, onCopy, onRemove, onClearAll, onExportLog, onGoBrief }) {
  return (
    <section className="card anim-fade-up px-6 py-6 sm:px-8">
      <SectionTitle
        icon="inbox"
        right={
          approved.length > 0 && (
            <div className="flex items-center gap-2">
              <button
                type="button"
                className="btn-outline btn-sm"
                onClick={onExportLog}
                title="Sao chép bảng Markdown: AI đề xuất bao nhiêu nhóm, giảng viên giữ / sửa / bỏ bao nhiêu — dán vào validation/log.md"
              >
                <Icon name="download" size={16} />
                Xuất nhật ký duyệt
              </button>
              <button type="button" className="btn-ghost btn-sm hover:bg-stop-bg hover:text-stop-fg" onClick={onClearAll}>
                <Icon name="trash" size={16} />
                Xoá tất cả
              </button>
            </div>
          )
        }
      >
        Bản tin đã duyệt
      </SectionTitle>
      <p className="mt-2 text-body text-ink-3">Chỉ lưu trên trình duyệt này, không gửi đi đâu và không có tên hay mã học viên. Mở lại để trình chiếu hoặc sao chép trước giờ lên lớp.</p>

      {approved.length === 0 ? (
        <div className="mt-6 flex flex-col items-center rounded-2xl border border-dashed border-line px-6 py-14 text-center">
          <span className="flex h-14 w-14 items-center justify-center rounded-full bg-brand-50 text-brand">
            <Icon name="inbox" size={26} />
          </span>
          <p className="mt-4 text-title font-bold">Chưa có bản tin nào được duyệt</p>
          <p className="mt-1 max-w-[46ch] text-ink-3">Tổng hợp một ngày học, xem kế hoạch chữa, rồi bấm Duyệt. Bản đã duyệt sẽ nằm ở đây.</p>
          <button type="button" className="btn-primary btn-md mt-6" onClick={onGoBrief}>
            Tạo bản tin
            <Icon name="arrowRight" />
          </button>
        </div>
      ) : (
        <ul className="mt-6 grid gap-3">
          {approved.map((d) => {
            const minutes = d.groups.reduce((s, g) => s + g.minutes, 0)
            const diff = diffGroups(d.aiGroups || d.groups, d.groups)
            const taught = d.taught?.doneIds?.length
            return (
              <li key={d.key} className="flex flex-wrap items-center gap-x-5 gap-y-3 rounded-2xl border border-line/80 px-4 py-4 sm:px-5">
                <span className="flex h-12 w-12 shrink-0 items-center justify-center rounded-full bg-brand-50 text-brand">
                  <Icon name="calendar" size={22} />
                </span>
                <div className="min-w-0 flex-1">
                  <p className="flex flex-wrap items-center gap-2 text-title font-bold">
                    {d.scope.day} · {lopLabel(d.scope.lop)}
                    {d.scope.lop_synthetic && <Pill size="sm">giả lập</Pill>}
                  </p>
                  <p className="text-label text-ink-3">
                    {d.groups.length} nhóm lỗi · {minutes} phút · duyệt {fmtTime(d.decidedAt)}
                  </p>
                  <p className="mt-1.5 flex flex-wrap items-center gap-2">
                    <Pill size="sm" tone={diff.edited || diff.removed || diff.reordered ? 'brand' : 'neutral'} icon="pencil">
                      {summarizeDiff(diff)}
                    </Pill>
                    {taught > 0 && (
                      <Pill size="sm" tone="done" icon="check">
                        Đã chữa trên lớp {taught}/{d.groups.length}
                      </Pill>
                    )}
                  </p>
                </div>
                <div className="flex items-center gap-2">
                  <button type="button" className="btn-ghost h-10 w-10 p-0" onClick={() => onRemove(d.key)} aria-label={`Xoá bản tin ${d.scope.day}`} title="Xoá khỏi máy này">
                    <Icon name="trash" />
                  </button>
                  <button type="button" className="btn-outline btn-sm h-10" onClick={() => onCopy(d)}>
                    <Icon name="copy" size={16} />
                    Sao chép
                  </button>
                  <button type="button" className="btn-primary btn-sm h-10" onClick={() => onOpen(d)}>
                    Mở
                    <Icon name="arrowRight" size={16} />
                  </button>
                </div>
              </li>
            )
          })}
        </ul>
      )}
    </section>
  )
}
