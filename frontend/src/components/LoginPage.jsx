import { useState } from 'react'
import Icon, { LogoMark } from './Icon.jsx'

const NOTICE_TONE = {
  info: 'border-line bg-paper text-ink-2',
  warn: 'border-warn-line bg-warn-bg text-warn-fg',
  error: 'border-stop-line bg-stop-bg text-stop-fg',
}

/** Màn đăng nhập. Tài khoản do người phụ trách tạo (`python server.py adduser`), không có tự đăng ký. */
export default function LoginPage({ mode, onLogin, onOpenDemo, notice }) {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [showPw, setShowPw] = useState(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState(null)

  const submit = async (e) => {
    e.preventDefault()
    if (busy) return
    setBusy(true)
    setError(null)
    try {
      await onLogin(username.trim(), password)
    } catch (err) {
      setError(err.message || 'Không đăng nhập được.')
      setPassword('')
      setBusy(false)
    }
  }

  return (
    <div className="relative flex min-h-screen items-center justify-center px-5 py-10">
      <div
        aria-hidden
        className="pointer-events-none absolute -bottom-32 -left-32 h-96 w-96 rounded-full opacity-70"
        style={{ background: 'radial-gradient(closest-side, #fbe4eb, rgba(251,228,235,0))' }}
      />
      <button type="button" onClick={onOpenDemo} className="btn-ghost btn-sm absolute right-5 top-5" aria-keyshortcuts="D" title="Bảng demo (phím D)">
        <Icon name="play" size={16} />
        Demo
      </button>

      <main className="card anim-fade-up relative w-full max-w-[420px] px-7 py-9 sm:px-9">
        <div className="flex flex-col items-center gap-2 text-center">
          <LogoMark size={44} />
          <h1 className="text-[1.75rem] font-extrabold tracking-tight">Đăng nhập PreBrief</h1>
          <p className="text-ink-3">Bản tin lỗi pre-class cho Lab Coach · Key Coach</p>
        </div>

        {notice && !error && (
          <p role="status" className={`mt-6 rounded-ctl border px-4 py-3 text-label ${NOTICE_TONE[notice.tone] || NOTICE_TONE.info}`}>
            {notice.text}
          </p>
        )}
        {error && (
          <p role="alert" className={`mt-6 flex items-start gap-2 rounded-ctl border px-4 py-3 text-label ${NOTICE_TONE.error}`}>
            <Icon name="alert" size={16} className="mt-0.5 shrink-0" />
            {error}
          </p>
        )}

        <form className="mt-6 grid gap-5" onSubmit={submit} noValidate>
          <div>
            <label htmlFor="login-user" className="field-label">
              Tên đăng nhập
            </label>
            <input
              id="login-user"
              className="input"
              autoComplete="username"
              autoCapitalize="none"
              spellCheck={false}
              autoFocus
              required
              value={username}
              onChange={(e) => setUsername(e.target.value)}
            />
          </div>
          <div>
            <label htmlFor="login-pw" className="field-label">
              Mật khẩu
            </label>
            <div className="relative">
              <input
                id="login-pw"
                className="input pr-20"
                type={showPw ? 'text' : 'password'}
                autoComplete="current-password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
              />
              <button
                type="button"
                className="btn-ghost btn-sm absolute right-1.5 top-1.5"
                onClick={() => setShowPw((s) => !s)}
                aria-pressed={showPw}
                aria-controls="login-pw"
              >
                {showPw ? 'Ẩn' : 'Hiện'}
              </button>
            </div>
          </div>
          <button type="submit" className="btn-primary btn-lg w-full" disabled={busy || !username.trim() || !password}>
            <Icon name="lock" size={18} />
            {busy ? 'Đang đăng nhập…' : 'Đăng nhập'}
          </button>
        </form>

        <p className="mt-6 text-center text-label text-ink-3">
          {mode === 'mock'
            ? 'Bản mock: không kiểm mật khẩu, nhập tên bất kỳ để vào thử.'
            : 'Chưa có tài khoản? Nhờ người phụ trách tạo cho bạn.'}
        </p>
      </main>
    </div>
  )
}
