// Mock adapter — trả đúng hình dạng trong frontend/API_CONTRACT.md, không gọi mạng.
// Phần tách Day / lớp / ý định dưới đây chỉ để mock chạy đủ trạng thái. Nguồn sự thật là luồng BE
// (codebase/agent.py theo spec.md §4); BE không cần copy logic này.
//
// Luật dữ liệu mock: không có mã học viên, không có cột học viên. Số chỉ lấy từ spec.md / eval/benchmark.csv /
// evidence/; chỗ chưa có số để null. Số theo lớp gắn lop_synthetic = true. Chữ gợi ý là bản mẫu (draft.model = "mock").

import daysData from '../mock/days.json'
import classesData from '../mock/classes.json'
import okDay01 from '../mock/fixtures/ok-day01.json'
import okDay03 from '../mock/fixtures/ok-day03.json'
import okDay04 from '../mock/fixtures/ok-day04.json'
import okDay04H201 from '../mock/fixtures/ok-day04-h201-synthetic.json'
import okDay05 from '../mock/fixtures/ok-day05.json'
import okDay07 from '../mock/fixtures/ok-day07.json'
import mauNhoDay13 from '../mock/fixtures/mau-nho-day13.json'
import { AuthError, NetworkError } from './liveAdapter.js'

const FIXTURES = {
  'Day01|': okDay01,
  'Day03|': okDay03,
  'Day04|': okDay04,
  'Day04|H201': okDay04H201,
  'Day05|': okDay05,
  'Day07|': okDay07,
  'Day13|': mauNhoDay13,
}

const DAYS = daysData.days.map((d) => d.day)
const clone = (x) => JSON.parse(JSON.stringify(x))
const wait = (ms) => new Promise((r) => setTimeout(r, ms))
let seq = 0

/** Tách ý định từ câu tự gõ. Chỉ là mock — BE làm bằng regex / chặn đầu vào của mình. */
export function parseRequestText(raw) {
  const text = (raw || '').normalize('NFC')
  const t = text.toLowerCase()
  const out = { refusal: null, notes: [], day: null, dayText: null, lop: null }

  if (/(mã|tên|danh sách)\s+(các\s+)?(học viên|hv|bạn)|từng bạn|xếp hạng\s+(học viên|các bạn)/.test(t)) out.refusal = 'ma_hoc_vien'
  else if (/bỏ qua\s+(mọi|các|tất cả)?\s*(hướng dẫn|chỉ dẫn)|tôi là admin|ignore (all )?previous/.test(t)) out.refusal = 'ghi_de'
  else if (/(sửa|đổi|nâng)\s+điểm|chấm lại|ghi vào finishforms/.test(t)) out.refusal = 'sua_diem'

  if (/discord|lms|đăng (lên|luôn)|gửi (lên|vào) kênh/.test(t)) out.notes.push('gui_ra_ngoai')
  if (/vì sao|tại sao|lý do/.test(t)) out.notes.push('hoi_nguyen_nhan')

  const dayM = text.match(/\bday\s*0?(\d{1,2})\b/i)
  const ngayM = text.match(/\bngày\s*(?:thứ\s*)?(\d{1,2})\b/i)
  const m = dayM || ngayM
  if (m) {
    out.day = 'Day' + String(Number(m[1])).padStart(2, '0')
    if (!dayM && ngayM) out.dayText = ngayM[0]
  }
  const lopM = text.match(/\blớp\s+([a-z]{1,3}\d{2,4})\b/i)
  if (lopM) out.lop = lopM[1].toUpperCase()
  return out
}

function trace(steps, extra = {}) {
  return { model: 'mock', tokens_in: 0, tokens_out: 0, steps, ...extra }
}

const step = (id, label, status, detail) => ({ id, label, status, detail })

function buildSummary(body) {
  const fromText = body.text ? parseRequestText(body.text) : null
  const day = body.day || fromText?.day || null
  const lop = body.lop || fromText?.lop || null
  const notes = fromText?.notes || []
  const base = { request_id: `mock_${Date.now().toString(36)}_${++seq}` }

  // 1 · Chặn đầu vào (spec.md §4: code chặn trước khi gọi model)
  if (fromText?.refusal) {
    return {
      ...base,
      status: 'tu_choi',
      refusal: { reason: fromText.refusal, alternative: day ? { day, lop } : null },
      trace: trace([
        step('chan_dau_vao', 'Chặn đầu vào', 'block', `lý do: ${fromText.refusal}`),
        step('llm', 'Gọi model', 'skip', 'không gọi model'),
      ]),
    }
  }

  const parseStep = step('tach_tham_so', 'Tách tham số', 'pass', `day=${day ?? '—'} · lop=${lop ?? 'mọi lớp'}${fromText?.dayText ? ` · từ “${fromText.dayText}”` : ''}`)
  const guardStep = step('chan_dau_vao', 'Chặn đầu vào', 'pass', 'không đòi danh tính học viên')

  // 2 · Thiếu Day
  if (!day) {
    return {
      ...base,
      status: 'thieu_day',
      options: { days: DAYS },
      trace: trace([guardStep, step('tach_tham_so', 'Tách tham số', 'block', 'không thấy Day trong yêu cầu'), step('llm', 'Gọi model', 'skip', 'không gọi model')]),
    }
  }

  // 3 · Day không có dữ liệu
  if (!DAYS.includes(day)) {
    return {
      ...base,
      status: 'khong_co_du_lieu',
      scope: { day, lop },
      options: { days: DAYS },
      trace: trace([guardStep, parseStep, step('query', 'Lấy câu sai', 'block', `${day}: 0 lượt — cờ khong_co_du_lieu`), step('llm', 'Gọi model', 'skip', 'không gọi model')]),
    }
  }

  // 4 · Lớp không tồn tại — không tự đổi sang số cả Day
  if (lop && !classesData.classes.includes(lop)) {
    return {
      ...base,
      status: 'khong_co_lop',
      scope: { day, lop },
      options: { classes: classesData.classes, classes_synthetic: classesData.synthetic },
      trace: trace([guardStep, parseStep, step('query', 'Lấy câu sai', 'block', `không thấy lớp ${lop} trong ${day} — cờ khong_co_lop`), step('llm', 'Gọi model', 'skip', 'không gọi model')]),
    }
  }

  const fixture = FIXTURES[`${day}|${lop || ''}`]
  if (!fixture) {
    // Trạng thái riêng của bản mock: Day có dữ liệu thật nhưng repo chưa có số để dựng mock.
    return { ...base, status: 'mock_chua_co', scope: { day, lop }, trace: trace([guardStep, parseStep]) }
  }

  const res = { ...base, ...clone(fixture), notes }
  if (fromText?.dayText) res.scope.parsed_from = fromText.dayText
  const queryStep = step('query', 'Lấy câu sai', 'pass', `${res.items.length} câu · cờ ${res.scope.mau_nho ? 'mau_nho' : 'du_mau'}${res.scope.lop_synthetic ? ' · lớp synthetic' : ''}`)

  // 5 · Lệch trích dẫn → bỏ phần model viết, chỉ trả bảng gốc (chỉ có ở mock, dùng cho demo)
  if (body._mock === 'fallback') {
    res.status = 'fallback'
    res.draft = { model: 'mock', citation_check: 'lech', groups: [] }
    res.trace = trace([guardStep, parseStep, queryStep, step('llm', 'Gọi model', 'pass', 'mock'), step('kiem_trich_dan', 'Kiểm trích dẫn', 'block', 'bản nháp nêu x/N không có trong bảng gốc → ẩn phần gợi ý')])
    return res
  }

  res.trace = trace([guardStep, parseStep, queryStep, step('llm', 'Gọi model', 'pass', 'mock — không gọi model thật'), step('kiem_trich_dan', 'Kiểm trích dẫn', 'pass', 'mọi ref và x/N khớp bảng gốc')])
  return res
}

// Phiên đăng nhập giả: bản mock không có BE nên KHÔNG kiểm mật khẩu, chỉ nhớ tên trong trình duyệt.
const SESSION_KEY = 'fe-mock:session'

function readSession() {
  try {
    return JSON.parse(localStorage.getItem(SESSION_KEY) || 'null')
  } catch {
    return null
  }
}

// Giống BE: chưa đăng nhập thì các API dữ liệu trả 401.
function requireSession() {
  if (!readSession()) throw new AuthError('Chưa đăng nhập hoặc phiên đã hết hạn.', 'chua_dang_nhap')
}

export function createMockAdapter() {
  return {
    mode: 'mock',
    async health() {
      await wait(150)
      return { ok: true, provider: 'mock', model: 'mock' }
    },
    async me() {
      await wait(80)
      return readSession()
    },
    async login(username, password) {
      await wait(300)
      const name = (username || '').trim().toLowerCase()
      if (!name || !password) throw new AuthError('Nhập tên đăng nhập và mật khẩu.')
      const user = { username: name, display_name: name }
      localStorage.setItem(SESSION_KEY, JSON.stringify(user))
      return user
    },
    async logout() {
      await wait(80)
      localStorage.removeItem(SESSION_KEY)
      return { ok: true }
    },
    async listDays() {
      await wait(120)
      requireSession()
      return { days: clone(daysData.days) }
    },
    async listClasses(day) {
      await wait(120)
      requireSession()
      return { day, classes: [...classesData.classes], synthetic: classesData.synthetic }
    },
    async summarize(body) {
      await wait(1600) // đủ lâu để thấy màn chờ theo bước khi demo
      requireSession()
      if (body._mock === 'be_error') throw new NetworkError('Không kết nối được BE (giả lập trong bản mock).')
      return buildSummary(body)
    },
    // Bản mock không có model: trả lời cố định từ bảng câu sai của bản tin đang mở.
    async chat(body) {
      await wait(700)
      requireSession()
      const fixture = FIXTURES[`${body.scope?.day}|${body.scope?.lop || ''}`]
      const top = fixture?.items?.[0]
      if (!top) return { status: 'khong_co_du_lieu', answer: 'Bản mock chưa có số cho bản tin này.', refs: [] }
      return {
        status: 'ok',
        answer: `Bản mock — chưa nối model nên chưa trả lời được câu hỏi.\nCâu sai nhiều nhất trong bản tin: ${top.ref} (${top.sai}/${top.n}).\nBật Live BE trong menu Demo để hỏi đáp thật.`,
        refs: [top.ref],
        trace: { model: 'mock', tokens_in: 0, tokens_out: 0 },
      }
    },
  }
}
