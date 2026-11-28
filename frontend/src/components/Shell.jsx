import Icon, { LogoMark } from './Icon.jsx'

// Chỉ hai mục, đúng lát cắt: làm bản tin → mở lại bản đã duyệt. Phần kỹ thuật (Mock ↔ Live, trace) nằm trong menu Demo.
export const NAV = [
  { id: 'prebrief', label: 'Bản tin', icon: 'calendar' },
  { id: 'inbox', label: 'Đã duyệt', icon: 'inbox' },
]

function NavButton({ item, active, onClick, count, compact }) {
  return (
    <button
      type="button"
      onClick={onClick}
      aria-current={active ? 'page' : undefined}
      className={`group relative flex items-center gap-3 rounded-[14px] font-semibold transition-all ${
        compact ? 'h-10 shrink-0 px-4 text-label' : 'h-12 w-full px-4 text-body'
      } ${active ? 'text-paper' : 'text-ink-2 hover:bg-brand-50 hover:text-brand'}`}
      style={active ? { background: 'linear-gradient(180deg,#b51a47,#8c1236)', boxShadow: 'var(--shadow-brand)' } : undefined}
    >
      <Icon name={item.icon} size={compact ? 18 : 21} />
      <span>{item.label}</span>
      {count > 0 && (
        <span
          className={`ml-auto inline-flex h-5 min-w-5 items-center justify-center rounded-full px-1.5 text-[0.7rem] font-bold tabular-nums ${
            active ? 'bg-paper/25 text-paper' : 'bg-brand-100 text-brand'
          }`}
        >
          {count}
        </span>
      )}
    </button>
  )
}

export function Sidebar({ page, onNavigate, inboxCount }) {
  return (
    <aside className="no-print sticky top-0 hidden h-screen w-[232px] shrink-0 flex-col overflow-hidden border-r border-line bg-paper lg:flex">
      <div className="flex flex-col items-center gap-1 px-6 pb-8 pt-8">
        <LogoMark size={40} />
        <span className="text-[1.35rem] font-extrabold tracking-tight">PreBrief</span>
      </div>
      <nav aria-label="Điều hướng chính" className="grid gap-2 px-4">
        {NAV.map((n) => (
          <NavButton key={n.id} item={n} active={page === n.id} onClick={() => onNavigate(n.id)} count={n.id === 'inbox' ? inboxCount : 0} />
        ))}
      </nav>
      <div className="relative mt-auto px-7 pb-8 pt-24">
        {/* vệt hồng trang trí góc dưới */}
        <div
          aria-hidden
          className="pointer-events-none absolute -bottom-24 -left-24 h-72 w-72 rounded-full opacity-70"
          style={{ background: 'radial-gradient(closest-side, #fbe4eb, rgba(251,228,235,0))' }}
        />
        <div className="relative">
          <p className="text-label text-brand">v0.1.0</p>
          <p className="mt-2 font-bold">PreBrief</p>
          <p className="text-label leading-snug text-ink-3">
            Chuẩn bị gọn.
            <br />
            Chữa đúng chỗ.
          </p>
        </div>
      </div>
    </aside>
  )
}

export function Header({ mode, onOpenDemo, page, onNavigate, inboxCount, user, onLogout }) {
  return (
    <header className="no-print">
      <div className="flex items-center justify-between gap-4 pb-2 pt-7">
        <div className="flex min-w-0 items-center gap-4">
          <span className="lg:hidden">
            <LogoMark size={32} />
          </span>
          <span className="text-[1.9rem] font-extrabold leading-none tracking-tight">PreBrief</span>
          <span className="hidden h-7 w-px bg-line sm:block" aria-hidden />
          <span className="hidden truncate text-body text-ink-3 sm:inline">cho Lab Coach · Key Coach</span>
        </div>
        <div className="flex items-center gap-2.5">
          {mode === 'mock' && (
            <span
              className="hidden items-center gap-2 rounded-full bg-paper px-3.5 py-2 text-label font-semibold text-ink-3 ring-1 ring-line md:inline-flex"
              title="Số liệu đang là bản mẫu trong trình duyệt, chưa nối BE"
            >
              <Icon name="database" size={16} />
              Dữ liệu mẫu
            </span>
          )}
          <button type="button" onClick={onOpenDemo} className="btn-outline btn-md" aria-keyshortcuts="D" title="Bảng demo (phím D)">
            <Icon name="play" size={18} />
            Demo
          </button>
          {user && (
            <div className="flex items-center gap-1 rounded-ctl border border-line bg-paper pl-3.5" title={`Đăng nhập: ${user.username}`}>
              <Icon name="user" size={18} className="shrink-0 text-ink-3" />
              <span className="hidden max-w-[14ch] truncate text-label font-semibold md:inline">{user.display_name || user.username}</span>
              <button type="button" onClick={onLogout} className="btn-ghost btn-md px-3.5" aria-label="Đăng xuất">
                <Icon name="logout" size={18} />
                <span className="hidden sm:inline">Đăng xuất</span>
              </button>
            </div>
          )}
        </div>
      </div>
      {/* điều hướng trên màn hẹp */}
      <nav aria-label="Điều hướng" className="-mx-1 mt-3 flex gap-2 overflow-x-auto px-1 pb-1 lg:hidden">
        {NAV.map((n) => (
          <NavButton key={n.id} item={n} compact active={page === n.id} onClick={() => onNavigate(n.id)} count={n.id === 'inbox' ? inboxCount : 0} />
        ))}
      </nav>
    </header>
  )
}
