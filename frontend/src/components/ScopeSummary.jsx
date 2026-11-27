import { useId } from 'react'
import Icon from './Icon.jsx'
import { SyntheticBadge } from './Badges.jsx'
import { fmtNum, lopLabel } from '../lib/format.js'

function Fact({ icon, children, muted }) {
  return (
    <span className={`inline-flex items-center gap-2.5 ${muted ? 'text-ink-3' : 'text-ink'}`}>
      <Icon name={icon} size={20} className={muted ? '' : 'text-ink'} />
      {children}
    </span>
  )
}

/** Khối phạm vi — luôn nói rõ Day nào, lớp nào, để không bao giờ nhầm số cả Day là số lớp. */
export default function ScopeSummary({ scope, citation }) {
  const waveId = useId()
  const facts = []
  if (scope.hoc_vien != null) facts.push(<Fact key="students" icon="cap">{fmtNum(scope.hoc_vien)} học viên</Fact>)
  if (scope.sai != null && scope.luot != null)
    facts.push(
      <Fact key="sai" icon="bars">
        {fmtNum(scope.sai)}/{fmtNum(scope.luot)} lượt sai lần đầu
      </Fact>,
    )
  if (scope.so_cau != null) facts.push(<Fact key="cau" icon="shield">{scope.so_cau} câu có bài nộp</Fact>)
  if (citation === 'khop')
    facts.push(
      <Fact key="ck" icon="checkCircle" muted>
        <span title="Mọi mã câu và x/N trong bản nháp đã được code đối chiếu với bảng gốc">Số đã đối chiếu với dữ liệu</span>
      </Fact>,
    )

  return (
    <section aria-label="Phạm vi" className="card anim-fade-up relative overflow-hidden px-6 py-6 sm:px-8 sm:py-7">
      {/* sóng hồng trang trí góc phải */}
      <svg aria-hidden className="pointer-events-none absolute right-0 top-0 h-full w-[46%] min-w-[260px]" viewBox="0 0 400 200" preserveAspectRatio="none">
        <defs>
          <linearGradient id={waveId} x1="0" y1="0" x2="1" y2="0">
            <stop offset="0" stopColor="#fbe4eb" stopOpacity="0" />
            <stop offset="1" stopColor="#f6c9d6" stopOpacity="0.85" />
          </linearGradient>
        </defs>
        <path d="M0 200 C120 170 170 40 400 0 L400 200 Z" fill={`url(#${CSS.escape(waveId)})`} />
        <path d="M60 200 C170 175 230 70 400 30" fill="none" stroke="#f3c4d2" strokeOpacity="0.6" />
      </svg>

      <div className="relative">
        {scope.parsed_from && (
          <span className="mb-4 inline-flex items-center gap-2 rounded-full bg-brand-50 px-3.5 py-1.5 text-label font-medium text-ink-2">
            <Icon name="checkCircle" size={18} className="text-brand" />
            Đã hiểu “{scope.parsed_from}” là <span className="font-bold text-brand">{scope.day}</span>
          </span>
        )}
        <div className="flex flex-wrap items-center gap-x-4 gap-y-2">
          <span className="h-10 w-1.5 rounded-full bg-brand" aria-hidden />
          <h1 className="text-hero font-extrabold tracking-tight">
            {scope.day} · {lopLabel(scope.lop)}
          </h1>
          {scope.lop_synthetic && <SyntheticBadge />}
        </div>
        {facts.length > 0 && (
          <div className="mt-5 flex flex-wrap items-center gap-y-3 text-body font-medium">
            {facts.map((f, i) => (
              <span key={i} className="flex items-center">
                {i > 0 && <span className="mx-5 hidden h-6 w-px bg-line sm:block" aria-hidden />}
                <span className="mr-5 sm:mr-0">{f}</span>
              </span>
            ))}
          </div>
        )}
      </div>
    </section>
  )
}
