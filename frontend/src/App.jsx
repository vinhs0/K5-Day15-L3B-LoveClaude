import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { AuthError, createApi, loadConfig, saveConfig } from './api/index.js'
import LoginPage from './components/LoginPage.jsx'
import ChatPanel from './components/ChatPanel.jsx'
import { Header, NAV, Sidebar } from './components/Shell.jsx'
import Icon from './components/Icon.jsx'
import ScopeBar from './components/ScopeBar.jsx'
import ScopeSummary from './components/ScopeSummary.jsx'
import ErrorSnapshot from './components/ErrorSnapshot.jsx'
import PlanSection from './components/PlanSection.jsx'
import ActionBar from './components/ActionBar.jsx'
import StateNotice from './components/StateNotice.jsx'
import DemoDrawer from './components/DemoDrawer.jsx'
import Presenter from './components/Presenter.jsx'
import ProgressSteps from './components/ProgressSteps.jsx'
import Toast from './components/Toast.jsx'
import { Banner } from './components/Badges.jsx'
import { BUDGET } from './components/TimeBudget.jsx'
import InboxPage from './pages/InboxPage.jsx'
import { scopeKey } from './lib/format.js'
import { clearAllDecisions, clearDecision, getDecision, listApproved, patchDecision, saveDecision, setStorageUser } from './lib/storage.js'
import { buildDraftText, buildTableText } from './lib/copyText.js'
import { buildReviewMarkdown } from './lib/review.js'

const PAGES = NAV.map((n) => n.id)
const pageFromHash = () => {
  const p = window.location.hash.replace(/^#\/?/, '')
  return PAGES.includes(p) ? p : 'prebrief'
}

function EmptyState() {
  const steps = [
    { icon: 'calendar', title: 'Chọn ngày học và lớp', body: 'Hoặc gõ yêu cầu ở ô tìm kiếm.' },
    { icon: 'bars', title: 'Xem câu hay sai', body: 'Số lấy thẳng từ bài nộp, gộp theo câu.' },
    { icon: 'bolt', title: 'Duyệt kế hoạch 10 phút', body: 'Sửa, duyệt rồi tự sao chép hoặc trình chiếu.' },
  ]
  return (
    <section className="card anim-fade-up relative overflow-hidden px-6 py-8 sm:px-8">
      <h1 className="text-hero font-extrabold tracking-tight">Lớp đang vướng ở đâu?</h1>
      <p className="mt-3 max-w-[60ch] text-ink-2">
        PreBrief gom các câu pre-class học viên hay sai thành vài nhóm lỗi, xếp thứ tự nên chữa, kèm gợi ý cho 10 phút đầu giờ. Bạn duyệt trước khi dùng — hệ thống
        không tự gửi đi đâu.
      </p>
      <ol className="mt-7 grid gap-4 md:grid-cols-3">
        {steps.map((s, i) => (
          <li key={s.title} className="flex gap-3.5 rounded-2xl border border-line/80 px-4 py-4">
            <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-brand-50 text-brand">
              <Icon name={s.icon} size={20} />
            </span>
            <div>
              <p className="font-bold">
                {i + 1}. {s.title}
              </p>
              <p className="text-label text-ink-3">{s.body}</p>
            </div>
          </li>
        ))}
      </ol>
    </section>
  )
}

async function copy(text) {
  try {
    await navigator.clipboard.writeText(text)
    return true
  } catch {
    return false
  }
}

export default function App() {
  const [config, setConfig] = useState(loadConfig)
  const api = useMemo(() => createApi(config), [config])
  const [page, setPage] = useState(pageFromHash)

  // Đăng nhập: undefined = đang kiểm phiên · null = chưa đăng nhập · {username, display_name}
  const [user, setUser] = useState(undefined)
  const [authNotice, setAuthNotice] = useState(null)
  const userRef = useRef(null)
  userRef.current = user

  const [days, setDays] = useState([])
  const [classes, setClasses] = useState({ classes: [], synthetic: false })
  const [day, setDay] = useState('')
  const [lop, setLop] = useState('')
  const [text, setText] = useState('')

  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)
  const [lastReq, setLastReq] = useState(null)
  const [lastExchange, setLastExchange] = useState(null)

  // Bản nháp: draft → editing → draft | approved; dismissed khi Bỏ qua
  const [draftState, setDraftState] = useState('draft')
  const [groups, setGroups] = useState([])
  const [beforeEdit, setBeforeEdit] = useState(null)
  const [decidedAt, setDecidedAt] = useState(null)
  const [approved, setApproved] = useState(listApproved)

  const [highlight, setHighlight] = useState([])
  const [drawerOpen, setDrawerOpen] = useState(false)
  const [presenting, setPresenting] = useState(false)
  const [toast, setToast] = useState(null)
  const dayRef = useRef(null)
  const textRef = useRef(null)
  const clearToast = useCallback(() => setToast(null), [])
  const closeDrawer = useCallback(() => setDrawerOpen(false), [])

  // Điều hướng bằng hash (#/inbox) để Back / F5 vẫn đúng trang
  const navigate = useCallback((p) => {
    window.location.hash = p === 'prebrief' ? '' : `/${p}`
    setPage(p)
    window.scrollTo({ top: 0 })
  }, [])
  useEffect(() => {
    const onHash = () => setPage(pageFromHash())
    const onDecisions = () => setApproved(listApproved())
    window.addEventListener('hashchange', onHash)
    window.addEventListener('prebrief:decisions', onDecisions)
    return () => {
      window.removeEventListener('hashchange', onHash)
      window.removeEventListener('prebrief:decisions', onDecisions)
    }
  }, [])

  // Xoá mọi thứ đang hiện trên màn (dùng khi đăng xuất / hết phiên), để người sau không thấy bản tin của người trước
  const resetWorkspace = useCallback(() => {
    setResult(null)
    setError(null)
    setLastReq(null)
    setLastExchange(null)
    setText('')
    setDay('')
    setLop('')
    setDays([])
    setClasses({ classes: [], synthetic: false })
    setGroups([])
    setBeforeEdit(null)
    setDecidedAt(null)
    setDraftState('draft')
    setHighlight([])
    setPresenting(false)
  }, [])

  const signOutLocally = useCallback(
    (notice) => {
      resetWorkspace()
      setStorageUser('')
      setUser(null)
      setAuthNotice(notice)
    },
    [resetWorkspace],
  )

  // BE trả 401 giữa chừng (hết phiên, bị đổi mật khẩu) → về màn đăng nhập
  const onAuthLost = useCallback(
    () =>
      signOutLocally(
        userRef.current
          ? { tone: 'warn', text: 'Phiên đăng nhập đã hết hạn. Đăng nhập lại để tiếp tục.' }
          : { tone: 'info', text: 'Cần đăng nhập trước khi xem bản tin.' },
      ),
    [signOutLocally],
  )

  // Kiểm phiên mỗi khi đổi nguồn dữ liệu (Mock ↔ Live, địa chỉ BE)
  useEffect(() => {
    let alive = true
    setUser(undefined)
    api
      .me()
      .then((u) => {
        if (!alive) return
        setStorageUser(u?.username)
        setUser(u || null)
      })
      .catch((e) => {
        if (!alive) return
        setStorageUser('')
        setUser(null)
        setAuthNotice({ tone: 'error', text: `${e.message} Mở menu Demo để đổi nguồn dữ liệu.` })
      })
    return () => {
      alive = false
    }
  }, [api])

  const login = async (username, password) => {
    const u = await api.login(username, password)
    resetWorkspace()
    setStorageUser(u.username)
    setAuthNotice(null)
    setUser(u)
  }

  const logout = async () => {
    try {
      await api.logout()
    } catch {
      // vẫn đăng xuất ở trình duyệt dù BE không trả lời; phiên trên BE tự hết hạn
    }
    signOutLocally({ tone: 'info', text: 'Đã đăng xuất.' })
  }

  useEffect(() => {
    if (!user) return
    let alive = true
    api
      .listDays()
      .then((d) => alive && setDays(d.filter((x) => x.has_data !== false)))
      .catch((e) => {
        if (!alive) return
        if (e instanceof AuthError) return onAuthLost()
        setDays([])
        setError(e)
      })
    return () => {
      alive = false
    }
  }, [api, user, onAuthLost])

  useEffect(() => {
    if (!day || !user) return
    let alive = true
    api
      .listClasses(day)
      .then((c) => alive && setClasses(c))
      .catch((e) => {
        if (!alive) return
        if (e instanceof AuthError) return onAuthLost()
        setClasses({ classes: [], synthetic: false })
      })
    return () => {
      alive = false
    }
  }, [api, day, user, onAuthLost])

  const run = useCallback(
    async (req) => {
      setLoading(true)
      setError(null)
      setLastReq(req)
      setHighlight([])
      setPresenting(false)
      try {
        const res = await api.summarize(req)
        setResult(res)
        setLastExchange({ request: req, response: res })
        if (res.status === 'ok' || res.status === 'fallback') {
          if (res.scope?.day) setDay(res.scope.day)
          setLop(res.scope?.lop || '')
        }
        if (res.status === 'ok') {
          const saved = getDecision(scopeKey(res.scope))
          if (saved?.state === 'approved') {
            setGroups(saved.groups)
            setDecidedAt(saved.decidedAt)
            setDraftState('approved')
          } else {
            setGroups(res.draft?.groups || [])
            setDecidedAt(null)
            setDraftState('draft')
          }
        }
      } catch (e) {
        if (e instanceof AuthError) return onAuthLost()
        setResult(null)
        setError(e)
        setLastExchange({ request: req, error: e.message })
      } finally {
        setLoading(false)
      }
    },
    [api, onAuthLost],
  )

  const runPicker = (d = day, l = lop) => d && run({ day: d, lop: l || null })
  const runText = () => run({ day: null, lop: null, text: text.trim() })

  // Phím tắt: D mở bảng demo, / nhảy vào ô gõ yêu cầu
  useEffect(() => {
    const onKey = (e) => {
      const typing = ['INPUT', 'TEXTAREA', 'SELECT'].includes(e.target.tagName)
      if (typing || e.metaKey || e.ctrlKey || e.altKey || presenting) return
      if (e.key.toLowerCase() === 'd') setDrawerOpen((o) => !o)
      if (e.key === '/' && page === 'prebrief') {
        e.preventDefault()
        textRef.current?.focus()
      }
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [presenting, page])

  const changeConfig = (cfg) => {
    saveConfig(cfg)
    setConfig(cfg)
    setResult(null)
    setError(null)
  }

  const isOk = result?.status === 'ok'
  const key = isOk ? scopeKey(result.scope) : null
  const totalMinutes = groups.reduce((s, g) => s + g.minutes, 0)

  const actions = {
    onApprove: () => {
      const at = new Date().toISOString()
      saveDecision(key, {
        state: 'approved',
        groups,
        aiGroups: result.draft?.groups || groups, // bản AI gốc, để biết giảng viên đã sửa gì
        decidedAt: at,
        scope: result.scope,
        items: result.items,
        model: result.draft?.model,
        mode: config.mode,
      })
      setDecidedAt(at)
      setDraftState('approved')
      setToast({ message: 'Đã duyệt và lưu vào mục Đã duyệt. Bấm Sao chép khi muốn đăng vào kênh lớp.' })
    },
    onEdit: () => {
      setBeforeEdit({ groups, state: draftState })
      setDraftState('editing')
    },
    onReopen: () => {
      setBeforeEdit({ groups, state: 'approved' })
      setDraftState('editing')
    },
    onCancelEdit: () => {
      setGroups(beforeEdit.groups)
      setDraftState(beforeEdit.state)
      setBeforeEdit(null)
    },
    onSaveEdit: () => {
      clearDecision(key)
      setDecidedAt(null)
      setDraftState('draft')
      setBeforeEdit(null)
      setToast({ message: totalMinutes > BUDGET ? `Đã lưu bản sửa · đang lố ${totalMinutes - BUDGET} phút` : 'Đã lưu bản sửa. Duyệt khi bạn thấy ổn.' })
    },
    onDismiss: () => {
      const prev = { groups, state: draftState }
      clearDecision(key)
      setDraftState('dismissed')
      setToast({
        message: 'Đã bỏ bản nháp.',
        action: {
          label: 'Hoàn tác',
          run: () => {
            setGroups(prev.groups)
            setDraftState(prev.state)
          },
        },
      })
    },
    onCopy: async () => {
      const ok = await copy(buildDraftText(result.scope, result.items, groups))
      setToast({ message: ok ? 'Đã sao chép bản tin — dán vào kênh lớp khi bạn sẵn sàng.' : 'Trình duyệt chặn sao chép. Thử lại hoặc bôi đen để chép tay.' })
    },
    onPresent: () => setPresenting(true),
  }

  // Mở lại bản đã duyệt từ mục Đã duyệt — không gọi lại BE
  const openApproved = (d) => {
    setResult({ request_id: `inbox_${d.key}_${d.decidedAt}`, status: 'ok', scope: d.scope, items: d.items, draft: { citation_check: 'khop', model: d.model, groups: d.aiGroups || d.groups } })
    setError(null)
    setDay(d.scope.day)
    setLop(d.scope.lop || '')
    setGroups(d.groups)
    setDecidedAt(d.decidedAt)
    setDraftState('approved')
    navigate('prebrief')
  }

  const scope = result?.scope
  const notes = result?.notes || []
  const showBar = page === 'prebrief' && isOk && !loading && !error && draftState !== 'dismissed'

  // Menu Demo dùng được cả ở màn đăng nhập (để đổi Mock ↔ Live khi BE chưa chạy)
  const drawer = (
    <DemoDrawer
      open={drawerOpen}
      onClose={closeDrawer}
      config={config}
      onConfig={changeConfig}
      api={api}
      lastExchange={lastExchange}
      onRunScenario={(req) => {
        setDrawerOpen(false)
        if (!user) return setAuthNotice({ tone: 'info', text: 'Đăng nhập trước rồi chạy kịch bản.' })
        navigate('prebrief')
        if (req.text) setText(req.text)
        else {
          setText('')
          if (req.day) {
            setDay(req.day)
            setLop(req.lop || '')
          }
        }
        run(req)
      }}
    />
  )

  if (user === undefined) {
    return (
      <div className="flex min-h-screen items-center justify-center text-ink-3" role="status">
        Đang kiểm phiên đăng nhập…
      </div>
    )
  }

  if (user === null) {
    return (
      <>
        <LoginPage mode={config.mode} notice={authNotice} onLogin={login} onOpenDemo={() => setDrawerOpen(true)} />
        {drawer}
      </>
    )
  }

  return (
    <div className="flex min-h-screen">
      <Sidebar page={page} onNavigate={navigate} inboxCount={approved.length} />

      <div className="min-w-0 flex-1">
        <div className="mx-auto max-w-[1560px] px-5 pb-10 sm:px-8 2xl:px-12">
          <Header
            mode={config.mode}
            onOpenDemo={() => setDrawerOpen(true)}
            page={page}
            onNavigate={navigate}
            inboxCount={approved.length}
            user={user}
            onLogout={logout}
          />

          <main className="mt-6 grid gap-5">
            {page === 'inbox' && (
              <InboxPage
                approved={approved}
                onOpen={openApproved}
                onGoBrief={() => navigate('prebrief')}
                onExportLog={async () => {
                  const ok = await copy(buildReviewMarkdown(approved))
                  setToast({ message: ok ? 'Đã sao chép nhật ký duyệt (bảng Markdown) — dán vào validation/log.md.' : 'Trình duyệt chặn sao chép.' })
                }}
                onClearAll={() => {
                  clearAllDecisions()
                  if (draftState === 'approved') setDraftState('draft')
                  setToast({ message: 'Đã xoá mọi bản tin lưu trên máy này.' })
                }}
                onRemove={(k) => {
                  clearDecision(k)
                  if (k === key) setDraftState('draft')
                  setToast({ message: 'Đã xoá bản tin khỏi máy này.' })
                }}
                onCopy={async (d) => {
                  const ok = await copy(buildDraftText(d.scope, d.items, d.groups))
                  setToast({ message: ok ? 'Đã sao chép bản tin.' : 'Trình duyệt chặn sao chép.' })
                }}
              />
            )}

            {page === 'prebrief' && (
              <>
                <ScopeBar
                  days={days}
                  classes={classes.classes}
                  classesSynthetic={classes.synthetic}
                  day={day}
                  lop={lop}
                  onDay={(d) => {
                    setDay(d)
                    setLop('')
                  }}
                  onLop={setLop}
                  onRun={() => runPicker()}
                  loading={loading}
                  text={text}
                  onText={setText}
                  onRunText={runText}
                  dayRef={dayRef}
                  textRef={textRef}
                />

                {loading ? (
                  <ProgressSteps mode={config.mode} />
                ) : error || (result && !['ok', 'fallback'].includes(result.status)) ? (
                  <StateNotice
                    result={result}
                    error={error}
                    mode={config.mode}
                    onPickDay={(d) => {
                      setDay(d)
                      setLop('')
                      runPicker(d, '')
                    }}
                    onPickLop={(l) => runPicker(result?.scope?.day || day, l)}
                    onAllClasses={() => runPicker(result?.scope?.day || day, '')}
                    onAlternative={(alt) => runPicker(alt.day, alt.lop || '')}
                    onFocusDay={() => dayRef.current?.focus()}
                    onSwitchMock={() => changeConfig({ ...config, mode: 'mock' })}
                    onRetry={() => (lastReq ? run(lastReq) : changeConfig({ ...config }))}
                  />
                ) : !result ? (
                  <EmptyState />
                ) : (
                  <>
                    <ScopeSummary scope={scope} citation={result.draft?.citation_check} />

                    {result.status === 'fallback' && (
                      <Banner
                        icon="alert"
                        title="Đã ẩn phần gợi ý vì số trong bản nháp không khớp dữ liệu"
                        action={
                          <button
                            type="button"
                            className="btn-outline btn-sm shrink-0"
                            onClick={async () => setToast({ message: (await copy(buildTableText(scope, result.items))) ? 'Đã sao chép bảng gốc.' : 'Trình duyệt chặn sao chép.' })}
                          >
                            <Icon name="copy" size={16} />
                            Sao chép bảng
                          </button>
                        }
                      >
                        Dưới đây chỉ còn bảng câu sai gốc, số lấy thẳng từ dữ liệu. Bạn tự chọn chỗ chữa, hoặc thử tổng hợp lại.
                      </Banner>
                    )}

                    {isOk && scope.mau_nho && (
                      <Banner tone="warn" icon="alert" title="Ít bài nộp — nên hỏi nhanh lớp 2 phút trước khi chữa">
                        Các câu của ngày này có dưới 10 lượt trả lời lần đầu. Chưa đủ để coi là lỗi chung của cả lớp.
                      </Banner>
                    )}

                    {scope?.skipped_days?.length > 0 && (
                      <Banner tone="warn" icon="alert" title={`Bản này chỉ tổng hợp ${scope.day}`}>
                        {scope.skipped_days.join(', ')} chưa được tổng hợp — hệ thống không trộn số nhiều Day vào một bảng. Chọn từng Day để xem tiếp.
                      </Banner>
                    )}

                    {isOk && notes.includes('gui_ra_ngoai') && (
                      <Banner tone="brand" icon="shield" title="Hệ thống không tự đăng lên kênh nào">
                        Duyệt xong, bấm Sao chép rồi tự dán vào Discord / LMS của lớp.
                      </Banner>
                    )}

                    {/* Màn rộng (≥1536px): bảng câu sai bên trái (dính khi cuộn) · kế hoạch chữa bên phải. Màn hẹp: 1 cột. */}
                    <div className={isOk ? 'grid gap-5 2xl:grid-cols-[minmax(0,5fr)_minmax(0,7fr)] 2xl:items-start' : 'grid gap-5'}>
                    <div className={isOk ? '2xl:sticky 2xl:top-6' : ''}>
                    <ErrorSnapshot
                      key={`snap-${result.request_id}`}
                      items={result.items}
                      totalQuestions={scope.so_cau}
                      highlightRefs={highlight}
                      title={result.status === 'fallback' ? 'Bảng câu sai gốc' : 'Câu hay sai'}
                    />
                    </div>

                    {isOk &&
                      (draftState === 'dismissed' ? (
                        <div className="card anim-fade-up flex flex-wrap items-center justify-between gap-3 px-6 py-5 text-ink-3 sm:px-8">
                          <span>Đã bỏ bản nháp kế hoạch chữa. Bảng câu sai vẫn còn để bạn tự chọn chỗ chữa.</span>
                          <button type="button" className="btn-outline btn-sm" onClick={() => (lastReq ? run(lastReq) : setDraftState('draft'))}>
                            <Icon name="refresh" size={16} />
                            Tạo lại bản nháp
                          </button>
                        </div>
                      ) : (
                        <PlanSection
                          key={`plan-${result.request_id}`}
                          groups={groups}
                          aiGroups={result.draft?.groups || []}
                          items={result.items}
                          editing={draftState === 'editing'}
                          approved={draftState === 'approved'}
                          onGroupsChange={setGroups}
                          notes={notes}
                          isMockText={result.draft?.model === 'mock'}
                          onHoverRefs={setHighlight}
                        />
                      ))}
                    </div>
                  </>
                )}
              </>
            )}
          </main>

          {showBar && <ActionBar state={draftState} decidedAt={decidedAt} canSave={groups.length > 0} {...actions} />}
        </div>
      </div>

      {page === 'prebrief' && result && ['ok', 'fallback'].includes(result.status) && !loading && !error && !presenting && (
        <ChatPanel
          key={`chat-${result.request_id}`}
          api={api}
          scope={result.scope}
          items={result.items}
          groups={isOk && draftState !== 'dismissed' ? groups : []}
          raised={showBar}
          onHighlight={setHighlight}
          onAuthLost={onAuthLost}
        />
      )}

      {drawer}

      {presenting && isOk && (
        <Presenter
          groups={groups}
          scope={scope}
          initialDone={getDecision(key)?.taught?.doneIds || []}
          onClose={({ doneIds, elapsedMs }) => {
            setPresenting(false)
            if (doneIds.length || elapsedMs > 0) {
              patchDecision(key, { taught: { doneIds, elapsedMs, at: new Date().toISOString() } })
              setToast({ message: `Đã chữa ${doneIds.length}/${groups.length} nhóm · đã lưu vào mục Đã duyệt.` })
            }
          }}
        />
      )}
      <Toast toast={toast} onDone={clearToast} />
    </div>
  )
}
