import { Fragment, useEffect, useRef, useState } from 'react'
import Icon from './Icon.jsx'
import { AuthError } from '../api/index.js'
import { fmtXN, lopLabel } from '../lib/format.js'

const SUGGESTIONS = ['Nên chữa câu nào trước, vì sao?', 'Cho mình thêm một ví dụ để giảng lại nhóm 1', 'Câu nào ít bài nộp, cần lưu ý gì?']
const MAX_HISTORY = 8

// Hiện chữ của chatbot: chỉ hỗ trợ **đậm**, `mã` và dòng "- " — dựng bằng phần tử React, không chèn HTML thô.
function Inline({ text }) {
  return text.split(/(\*\*[^*]+\*\*|`[^`]+`)/g).map((part, i) => {
    if (part.length > 4 && part.startsWith('**') && part.endsWith('**')) return <strong key={i}>{part.slice(2, -2)}</strong>
    if (part.length > 2 && part.startsWith('`') && part.endsWith('`'))
      return (
        <code key={i} className="break-all rounded bg-canvas px-1 font-mono text-[0.85em]">
          {part.slice(1, -1)}
        </code>
      )
    return <Fragment key={i}>{part}</Fragment>
  })
}

function RichText({ text }) {
  const blocks = []
  for (const line of text.split('\n')) {
    const m = line.match(/^\s*[-*•]\s+(.*)$/)
    const last = blocks[blocks.length - 1]
    if (m) {
      if (last?.type === 'ul') last.items.push(m[1])
      else blocks.push({ type: 'ul', items: [m[1]] })
    } else if (line.trim()) blocks.push({ type: 'p', text: line })
  }
  return blocks.map((b, i) =>
    b.type === 'ul' ? (
      <ul key={i} className="ml-4 list-disc space-y-1">
        {b.items.map((t, j) => (
          <li key={j}>
            <Inline text={t} />
          </li>
        ))}
      </ul>
    ) : (
      <p key={i}>
        <Inline text={b.text} />
      </p>
    ),
  )
}

function Message({ m, itemsByRef, onHighlight }) {
  if (m.role === 'user') {
    return (
      <li className="flex justify-end">
        <p className="max-w-[85%] whitespace-pre-wrap rounded-2xl rounded-br-md bg-brand px-4 py-2.5 text-paper">{m.text}</p>
      </li>
    )
  }
  const tone =
    m.status === 'error' || m.status === 'lech'
      ? 'border-stop-line bg-stop-bg text-stop-fg'
      : m.status === 'tu_choi'
        ? 'border-warn-line bg-warn-bg text-warn-fg'
        : 'border-line bg-paper text-ink'
  const refs = (m.refs || []).filter((r) => itemsByRef[r])
  return (
    <li className="flex">
      <div className={`max-w-[92%] rounded-2xl rounded-bl-md border px-4 py-3 ${tone}`}>
        <div className="grid gap-2 break-words">
          <RichText text={m.text} />
        </div>
        {refs.length > 0 && (
          <div className="mt-3 flex flex-wrap gap-1.5" aria-label="Câu được nhắc tới">
            {refs.map((r) => (
              <button
                key={r}
                type="button"
                className="inline-flex max-w-full items-center gap-1.5 rounded-full border border-brand-200 bg-brand-50 px-2.5 py-1 text-[0.72rem] font-semibold text-brand"
                onMouseEnter={() => onHighlight([r])}
                onMouseLeave={() => onHighlight([])}
                onFocus={() => onHighlight([r])}
                onBlur={() => onHighlight([])}
                title="Tô sáng câu này trong bảng câu hay sai"
              >
                <span className="truncate">{r}</span>
                <span className="tabular-nums text-ink-2">{fmtXN(itemsByRef[r])}</span>
              </button>
            ))}
          </div>
        )}
        {m.status === 'error' && m.retry && (
          <button type="button" className="btn-outline btn-sm mt-3" onClick={m.retry}>
            <Icon name="refresh" size={14} />
            Thử lại
          </button>
        )}
      </div>
    </li>
  )
}

/**
 * Cửa sổ hỏi đáp về bản tin đang mở (tab Bản tin). Chatbot chỉ dựa trên bản tin này: BE tự lấy lại số theo scope,
 * chỉ nhận thêm kế hoạch chữa đang hiện (có thể đã sửa). Lịch sử chỉ nằm trong bộ nhớ trang — đổi bản tin hay
 * đăng xuất là mất. Không gửi đi đâu.
 */
export default function ChatPanel({ api, scope, items, groups, raised, onHighlight, onAuthLost }) {
  const [open, setOpen] = useState(false)
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [busy, setBusy] = useState(false)
  const listRef = useRef(null)
  const inputRef = useRef(null)
  const seq = useRef(0)
  const itemsByRef = Object.fromEntries((items || []).map((i) => [i.ref, i]))

  useEffect(() => {
    if (open) inputRef.current?.focus()
  }, [open])
  useEffect(() => {
    listRef.current?.scrollTo({ top: listRef.current.scrollHeight, behavior: 'smooth' })
  }, [messages, busy])
  useEffect(() => {
    if (!open) return
    const onKey = (e) => e.key === 'Escape' && setOpen(false)
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [open])

  const ask = async (question, base = messages) => {
    const q = question.trim()
    if (!q || busy) return
    const userMsg = { id: ++seq.current, role: 'user', text: q }
    const history = base
      .filter((m) => m.status !== 'error')
      .slice(-MAX_HISTORY)
      .map((m) => ({ role: m.role, text: m.text }))
    const next = [...base, userMsg]
    setMessages(next)
    setInput('')
    setBusy(true)
    try {
      const res = await api.chat({ scope: { day: scope.day, lop: scope.lop || null }, question: q, history, groups })
      setMessages((ms) => [...ms, { id: ++seq.current, role: 'assistant', text: res.answer, refs: res.refs, status: res.status }])
    } catch (e) {
      if (e instanceof AuthError) return onAuthLost()
      setMessages((ms) => [
        ...ms,
        { id: ++seq.current, role: 'assistant', status: 'error', text: `Chưa trả lời được: ${e.message}`, retry: () => ask(q, base) },
      ])
    } finally {
      setBusy(false)
    }
  }

  // Đặt trên thanh Duyệt (khi có), chiều cao trừ đúng phần đáy để đầu cửa sổ không lọt khỏi mép trên màn hình
  const bottom = raised ? 'bottom-48 sm:bottom-28' : 'bottom-5'
  const height = raised
    ? 'h-[min(640px,calc(100dvh-13rem))] sm:h-[min(640px,calc(100dvh-8.5rem))]'
    : 'h-[min(640px,calc(100dvh-2.5rem))]'

  if (!open) {
    return (
      <button
        type="button"
        onClick={() => setOpen(true)}
        className={`no-print btn-primary btn-lg fixed right-5 z-30 rounded-full px-5 ${bottom}`}
        aria-haspopup="dialog"
      >
        <Icon name="chat" size={20} />
        Hỏi về bản tin
        {messages.length > 0 && <span className="rounded-full bg-paper/25 px-2 text-label tabular-nums">{messages.filter((m) => m.role === 'user').length}</span>}
      </button>
    )
  }

  return (
    <section
      role="dialog"
      aria-label="Hỏi đáp về bản tin"
      className={`no-print card anim-slide-in fixed left-4 right-4 z-30 flex min-h-[280px] flex-col overflow-hidden sm:left-auto sm:right-5 sm:w-[420px] ${bottom} ${height}`}
    >
      <header className="flex items-start justify-between gap-3 border-b border-line px-5 py-4">
        <div className="min-w-0">
          <h2 className="flex items-center gap-2 text-title font-bold">
            <Icon name="chat" size={20} className="text-brand" />
            Hỏi về bản tin
          </h2>
          <p className="truncate text-label text-ink-3">
            {scope.day} · {lopLabel(scope.lop)} · chỉ dựa trên bản tin đang mở
          </p>
        </div>
        <button type="button" className="btn-ghost btn-sm px-2" onClick={() => setOpen(false)} aria-label="Thu nhỏ cửa sổ hỏi đáp">
          <Icon name="x" size={18} />
        </button>
      </header>

      <ol ref={listRef} className="flex-1 space-y-3 overflow-y-auto bg-canvas px-4 py-4 text-body" aria-live="polite">
        {messages.length === 0 && (
          <li className="rounded-2xl border border-line bg-paper px-4 py-4">
            <p className="text-ink-2">
              Hỏi về các câu sai và kế hoạch chữa của bản tin này. Số lấy từ dữ liệu; nguyên nhân chỉ là giả thuyết. Chatbot không biết tên học viên và không gửi gì đi đâu.
            </p>
            <div className="mt-3 flex flex-wrap gap-2">
              {SUGGESTIONS.map((s) => (
                <button key={s} type="button" className="chip h-auto py-1.5 text-left" onClick={() => ask(s)}>
                  {s}
                </button>
              ))}
            </div>
          </li>
        )}
        {messages.map((m) => (
          <Message key={m.id} m={m} itemsByRef={itemsByRef} onHighlight={onHighlight} />
        ))}
        {busy && (
          <li className="flex" role="status">
            <span className="rounded-2xl rounded-bl-md border border-line bg-paper px-4 py-2.5 text-ink-3">Đang trả lời…</span>
          </li>
        )}
      </ol>

      <form
        className="flex items-end gap-2 border-t border-line bg-paper px-3 py-3"
        onSubmit={(e) => {
          e.preventDefault()
          ask(input)
        }}
      >
        <label htmlFor="chat-input" className="sr-only">
          Câu hỏi về bản tin
        </label>
        <textarea
          id="chat-input"
          ref={inputRef}
          rows={2}
          maxLength={1000}
          data-gramm="false"
          data-gramm_editor="false"
          data-enable-grammarly="false"
          className="textarea max-h-32 min-h-11 flex-1 resize-none"
          placeholder="Hỏi về bản tin… (Enter để gửi)"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter' && !e.shiftKey && !e.nativeEvent.isComposing) {
              e.preventDefault()
              ask(input)
            }
          }}
        />
        <button type="submit" className="btn-primary btn-md h-11 w-11 shrink-0 px-0" disabled={busy || !input.trim()} aria-label="Gửi câu hỏi">
          <Icon name="send" size={18} />
        </button>
      </form>
    </section>
  )
}
