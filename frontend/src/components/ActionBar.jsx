import Icon from './Icon.jsx'
import { fmtTime } from '../lib/format.js'

/** Thanh thao tác dính đáy cột nội dung. Không nút nào gửi ra ngoài: Duyệt = khoá bản nháp trên máy này. */
export default function ActionBar({ state, decidedAt, canSave, onDismiss, onEdit, onApprove, onCancelEdit, onSaveEdit, onCopy, onPresent, onReopen }) {
  return (
    <div className="no-print sticky bottom-4 z-20 mt-6">
      <div className="card flex flex-col gap-3 bg-paper/95 px-3 py-3 backdrop-blur sm:flex-row sm:items-center sm:justify-between sm:px-6">
        <p className="hidden items-center gap-3 text-body text-ink-3 sm:flex">
          {state === 'approved' ? (
            <>
              <span className="inline-flex h-7 w-7 items-center justify-center rounded-full bg-done-bg text-done-fg">
                <Icon name="check" size={16} />
              </span>
              <span>
                <span className="font-bold text-done-fg">Đã duyệt</span> · {fmtTime(decidedAt)} · chỉ lưu trên máy này
              </span>
            </>
          ) : state === 'editing' ? (
            <>
              <Icon name="pencil" size={22} className="text-brand" />
              Đang sửa · số x/N được khoá theo dữ liệu
            </>
          ) : (
            <>
              <Icon name="shield" size={24} className="text-brand" />
              Bản nháp · hệ thống không tự gửi đi đâu
            </>
          )}
        </p>

        <div className="flex items-center justify-end gap-2 sm:gap-2.5">
          {state === 'draft' && (
            <>
              <button type="button" className="btn-outline btn-md px-3.5 sm:px-5 sm:min-w-[104px]" onClick={onDismiss}>
                Bỏ qua
              </button>
              <button type="button" className="btn-outline btn-md px-3.5 sm:px-5 sm:min-w-[92px]" onClick={onEdit}>
                Sửa
              </button>
              <button type="button" className="btn-primary btn-md px-3.5 sm:px-5 flex-1 sm:flex-none sm:min-w-[132px]" onClick={onApprove}>
                <Icon name="check" size={20} />
                Duyệt
              </button>
            </>
          )}
          {state === 'editing' && (
            <>
              <button type="button" className="btn-outline btn-md px-3.5 sm:px-5" onClick={onCancelEdit}>
                Huỷ thay đổi
              </button>
              <button type="button" className="btn-primary btn-md px-3.5 sm:px-5 flex-1 sm:flex-none sm:min-w-[120px]" onClick={onSaveEdit} disabled={!canSave}>
                <Icon name="check" size={20} />
                Xong
              </button>
            </>
          )}
          {state === 'approved' && (
            <>
              <button type="button" className="btn-ghost btn-md px-3.5 sm:px-5" onClick={onReopen}>
                Sửa lại
              </button>
              <button type="button" className="btn-outline btn-md px-3.5 sm:px-5" onClick={onPresent}>
                <Icon name="present" />
                Trình chiếu<span className="hidden sm:inline"> câu hỏi</span>
              </button>
              <button type="button" className="btn-primary btn-md px-3.5 sm:px-5" onClick={onCopy}>
                <Icon name="copy" />
                Sao chép
              </button>
            </>
          )}
        </div>
      </div>
    </div>
  )
}
