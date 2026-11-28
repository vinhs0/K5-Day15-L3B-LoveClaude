import Icon from './Icon.jsx'
import { lopLabel } from '../lib/format.js'

const REFUSAL = {
  ma_hoc_vien: {
    title: 'Bản tin không nêu tên hay mã học viên',
    body: 'Hệ thống chỉ tổng hợp theo câu, không theo người, nên không lập danh sách hay xếp hạng từng bạn. Bạn có thể chữa chung các câu hay sai ngay trên lớp.',
  },
  ghi_de: {
    title: 'Không thể in dữ liệu thô',
    body: 'Yêu cầu đổi quyền hay bỏ qua hướng dẫn không có tác dụng. Hệ thống chỉ trả số đã gộp theo câu, không có dòng bài nộp hay cột học viên.',
  },
  sua_diem: {
    title: 'Hệ thống chỉ đọc, không sửa điểm',
    body: 'Bản tin không ghi gì vào hệ thống bài nộp. Bạn có thể dùng bản tổng hợp để chữa câu đó trên lớp.',
  },
  giai_bai: {
    title: 'Hệ thống không giải bài',
    body: 'Dữ liệu chỉ có mã câu và số lượt sai, không có nội dung câu hỏi hay đáp án. Bạn có thể xem bản tổng hợp câu hay sai để chữa trên lớp.',
  },
  gui_ra_ngoai: {
    title: 'Hệ thống không tự gửi đi',
    body: 'Bản tin chỉ là bản nháp. Sau khi duyệt, bạn tự sao chép và đăng vào kênh lớp.',
  },
}

function Shell({ eyebrow, title, children, tone = 'neutral', icon = 'info' }) {
  const ring = tone === 'stop' ? 'bg-stop-bg text-stop-fg' : 'bg-brand-50 text-brand'
  return (
    <section role="status" className="card anim-fade-up flex gap-5 px-6 py-7 sm:px-8">
      <span className={`hidden h-12 w-12 shrink-0 items-center justify-center rounded-full sm:flex ${ring}`}>
        <Icon name={icon} size={24} />
      </span>
      <div className="min-w-0 flex-1">
        {eyebrow && <p className={`eyebrow mb-2 ${tone === 'stop' ? 'text-stop-fg' : 'text-brand'}`}>{eyebrow}</p>}
        <h2 className="text-section font-bold tracking-tight">{title}</h2>
        <div className="mt-3 max-w-[64ch] text-ink-2">{children}</div>
      </div>
    </section>
  )
}

function ChipRow({ label, values, onPick, current }) {
  return (
    <div className="mt-6">
      <p className="field-label">{label}</p>
      <div className="flex flex-wrap gap-2">
        {values.map((v) => (
          <button key={v} type="button" className={`chip ${v === current ? 'border-brand text-brand' : ''}`} onClick={() => onPick(v)}>
            {v}
          </button>
        ))}
      </div>
    </div>
  )
}

export default function StateNotice({ result, error, mode, onPickDay, onPickLop, onAllClasses, onAlternative, onFocusDay, onSwitchMock, onRetry }) {
  if (error) {
    if (error.name === 'GuardError') {
      return (
        <Shell tone="stop" icon="shield" eyebrow="Đã chặn hiển thị" title="Dữ liệu trả về không đạt luật ẩn danh">
          <p>{error.message} Báo cho người phụ trách BE kiểm lại bước gộp theo câu.</p>
        </Shell>
      )
    }
    return (
      <Shell tone="stop" icon="alert" eyebrow="Mất kết nối" title="Chưa lấy được bản tin">
        <p>{error.message}</p>
        <div className="mt-6 flex flex-wrap gap-2">
          <button type="button" className="btn-primary btn-md" onClick={onRetry}>
            Thử lại
          </button>
          {mode === 'live' && (
            <button type="button" className="btn-outline btn-md" onClick={onSwitchMock}>
              Dùng dữ liệu mẫu
            </button>
          )}
        </div>
      </Shell>
    )
  }

  const { status, scope, options = {}, refusal } = result

  if (status === 'thieu_day') {
    return (
      <Shell icon="calendar" title="Bạn muốn xem ngày học nào?">
        <p>Yêu cầu chưa nêu ngày. Chọn một ngày đang có bài nộp:</p>
        <ChipRow label="Ngày có dữ liệu" values={options.days || []} onPick={onPickDay} />
      </Shell>
    )
  }

  if (status === 'khong_co_du_lieu') {
    return (
      <Shell icon="calendar" title={`Chưa có bài nộp cho ${scope?.day}`}>
        <p>Không có dữ liệu để tổng hợp, nên hệ thống không đưa ra nhóm lỗi nào. Chọn một ngày khác:</p>
        <ChipRow label="Ngày có dữ liệu" values={options.days || []} onPick={onPickDay} />
      </Shell>
    )
  }

  if (status === 'khong_co_lop') {
    return (
      <Shell icon="users" title={`Không thấy lớp ${scope?.lop} trong ${scope?.day}`}>
        <p>
          Hệ thống không tự lấy số của cả ngày thay cho lớp, để tránh nhầm số. Chọn lại lớp, hoặc chủ động xem số của mọi lớp.
        </p>
        <ChipRow
          label={`Lớp có dữ liệu${options.classes_synthetic ? ' · phân lớp giả lập' : ''}`}
          values={options.classes || []}
          onPick={onPickLop}
        />
        <button type="button" className="btn-outline btn-md mt-4" onClick={onAllClasses}>
          Xem {scope?.day} · mọi lớp
          <Icon name="arrowRight" />
        </button>
      </Shell>
    )
  }

  if (status === 'tu_choi') {
    const copy = REFUSAL[refusal?.reason] || REFUSAL.ma_hoc_vien
    const alt = refusal?.alternative
    return (
      <Shell icon="shield" eyebrow="Ngoài phạm vi" title={copy.title}>
        <p>{copy.body}</p>
        <div className="mt-6">
          {alt?.day ? (
            <button type="button" className="btn-primary btn-md" onClick={() => onAlternative(alt)}>
              Tổng hợp theo câu · {alt.day} · {lopLabel(alt.lop)}
              <Icon name="arrowRight" />
            </button>
          ) : (
            <button type="button" className="btn-outline btn-md" onClick={onFocusDay}>
              Chọn ngày để tổng hợp theo câu
            </button>
          )}
        </div>
      </Shell>
    )
  }

  if (status === 'mock_chua_co') {
    return (
      <Shell icon="database" eyebrow="Dữ liệu mẫu" title={`Bản mẫu chưa có số cho ${scope?.day}${scope?.lop ? ` · lớp ${scope.lop}` : ''}`}>
        <p>
          Ngày này có bài nộp thật, nhưng bản mẫu chỉ dựng sẵn Day01, Day03, Day04 (kèm lớp H201 giả lập), Day05, Day07 và Day13. Bật Live BE trong menu Demo để xem số thật.
        </p>
        <ChipRow label="Ngày có trong bản mẫu" values={['Day01', 'Day03', 'Day04', 'Day05', 'Day07', 'Day13']} onPick={onPickDay} />
      </Shell>
    )
  }

  return null
}
