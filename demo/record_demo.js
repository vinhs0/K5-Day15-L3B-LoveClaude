// Quay video demo PreBrief theo demo.md bằng Playwright + Edge có sẵn trên máy (headless, 1600×900, ~2 phút, gọi model thật).
// Script tự bấm theo demo.md, vẽ con trỏ giả + chú thích từng bước, chụp ảnh kiểm ở mỗi mốc.
//
// Quay lại (cần Node; KHÔNG thêm playwright vào repo — cài ở thư mục ngoài):
//   1. mkdir %TEMP%\rec && cd %TEMP%\rec && npm init -y && npm install playwright && npx playwright install ffmpeg
//   2. Chép file này vào đó. Chạy server có tài khoản coach1 / 12345678:  python server.py
//   3. node record_demo.js http://localhost:8000 <repo>\demo\prebrief-demo.webm <thư_mục_ảnh>
// Server cần chế độ Live (script tự mở ?api=live) và đã build FE (cd frontend && npm run build).
//
// node record_demo.js <BASE_URL> <file_video_ra.webm> <thư_mục_ảnh_kiểm>
const { chromium } = require('playwright')
const fs = require('fs')
const path = require('path')

const BASE = process.argv[2] || 'http://localhost:8010'
const OUT = process.argv[3] || path.join(__dirname, 'prebrief-demo.webm')
const SHOTS = process.argv[4] || path.join(__dirname, 'shots')
const W = 1600
const H = 900

// Con trỏ giả + dải chú thích (Playwright không quay con trỏ thật)
function overlay() {
  const init = () => {
    if (document.getElementById('__cursor')) return
    const c = document.createElement('div')
    c.id = '__cursor'
    Object.assign(c.style, {
      position: 'fixed', left: '-50px', top: '-50px', width: '22px', height: '22px', borderRadius: '50%',
      background: 'rgba(160,21,62,.30)', border: '2px solid #a0153e', transform: 'translate(-50%,-50%)',
      zIndex: 2147483647, pointerEvents: 'none', transition: 'width .12s, height .12s',
    })
    document.body.appendChild(c)
    document.addEventListener('mousemove', (e) => { c.style.left = e.clientX + 'px'; c.style.top = e.clientY + 'px' }, true)
    document.addEventListener('mousedown', () => { c.style.width = '14px'; c.style.height = '14px' }, true)
    document.addEventListener('mouseup', () => { c.style.width = '22px'; c.style.height = '22px' }, true)
    const cap = document.createElement('div')
    cap.id = '__caption'
    Object.assign(cap.style, {
      position: 'fixed', left: '50%', top: '14px', transform: 'translateX(-50%)', maxWidth: '62%', padding: '9px 18px',
      borderRadius: '12px', background: 'rgba(23,21,26,.88)', color: '#fff', textAlign: 'center',
      font: '600 15px/1.45 "Plus Jakarta Sans Variable", system-ui, sans-serif', zIndex: 2147483646,
      pointerEvents: 'none', opacity: '0', transition: 'opacity .3s',
    })
    document.body.appendChild(cap)
    window.__caption = (t) => { cap.textContent = t || ''; cap.style.opacity = t ? '1' : '0' }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init)
  else init()
}

;(async () => {
  fs.mkdirSync(SHOTS, { recursive: true })
  const browser = await chromium.launch({ channel: 'msedge', headless: true })
  const context = await browser.newContext({
    viewport: { width: W, height: H },
    recordVideo: { dir: path.dirname(OUT), size: { width: W, height: H } },
    locale: 'vi-VN',
  })
  await context.grantPermissions(['clipboard-read', 'clipboard-write'], { origin: BASE })
  await context.addInitScript(overlay)
  const page = await context.newPage()
  const sleep = (ms) => page.waitForTimeout(ms)
  let shot = 0
  const snap = async (name) => page.screenshot({ path: path.join(SHOTS, `${String(++shot).padStart(2, '0')}-${name}.png`) })
  const caption = async (t, ms = 0) => {
    await page.evaluate((x) => window.__caption && window.__caption(x), t)
    if (ms) await sleep(ms)
  }
  const moveTo = async (loc) => {
    await loc.scrollIntoViewIfNeeded()
    const b = await loc.boundingBox()
    await page.mouse.move(b.x + b.width / 2, b.y + b.height / 2, { steps: 22 })
  }
  const click = async (loc) => {
    await moveTo(loc)
    await sleep(250)
    await page.mouse.down()
    await page.mouse.up()
  }
  const type = async (loc, text, enter = false) => {
    await click(loc)
    await loc.fill('')
    await loc.pressSequentially(text, { delay: 45 })
    if (enter) {
      await sleep(300)
      await loc.press('Enter')
    }
  }
  const scrollBy = async (dy, steps = 12) => {
    for (let i = 0; i < steps; i++) {
      await page.mouse.wheel(0, dy / steps)
      await sleep(35)
    }
  }
  const scrollTop = async () => {
    await page.evaluate(() => window.scrollTo({ top: 0, behavior: 'smooth' }))
    await sleep(700)
  }
  const waitApi = (p) => page.waitForResponse((r) => r.url().includes(p) && r.request().method() === 'POST', { timeout: 120000 })
  const bar = page.locator('div.sticky.bottom-4')

  // ── Mở đầu + đăng nhập ─────────────────────────────────────────────────────────────────────────
  await page.goto(`${BASE}/?api=live`)
  await page.locator('#login-user').waitFor()
  await page.mouse.move(W / 2, H / 2)
  await caption('PreBrief — bản tin lỗi pre-class cho Lab Coach · Key Coach', 2200)
  await caption('Đăng nhập bằng tài khoản người phụ trách cấp (lưu SQLite, mật khẩu băm PBKDF2)')
  await type(page.locator('#login-user'), 'coach1')
  await type(page.locator('#login-pw'), '12345678')
  await sleep(400)
  await snap('login')
  await click(page.getByRole('button', { name: 'Đăng nhập', exact: true }))
  await page.locator('#day').waitFor()
  await caption('', 1200)

  // ── 1. Phần chính ─────────────────────────────────────────────────────────────────────────────
  await caption('1 · Chọn ngày học và lớp rồi bấm Tổng hợp')
  await moveTo(page.locator('#day'))
  await sleep(500)
  await page.selectOption('#day', 'Day04')
  await sleep(700)
  await moveTo(page.locator('#lop'))
  await page.selectOption('#lop', '')
  await sleep(600)
  const sum1 = waitApi('/api/summary')
  await click(page.getByRole('button', { name: 'Tổng hợp', exact: true }))
  await caption('Code kiểm yêu cầu → lấy câu sai đã gộp theo câu → model gom nhóm lỗi → code kiểm trích dẫn', 2500)
  await snap('dang-tong-hop')
  await sum1
  await sleep(1500)
  await caption('Phạm vi Day04 · mọi lớp — số lấy thẳng từ bài nộp, lần trả lời đầu', 3000)
  await snap('ket-qua-day04')
  const rows = page.locator('ol li').filter({ hasText: 'd04-on-' })
  await caption('Câu hay sai: d04-on-cot-hai 11/27 đứng đầu · câu có dưới 10 lượt gắn nhãn "ít bài nộp"')
  for (let i = 0; i < 3; i++) {
    const r = rows.nth(i)
    if (await r.count()) {
      await moveTo(r)
      await sleep(900)
    }
  }
  await sleep(1200)
  await caption('Kế hoạch chữa 10 phút: gợi ý chữa · câu kiểm tra nhanh · nguyên nhân chỉ là giả thuyết')
  await scrollBy(450)
  await sleep(1500)
  await snap('ke-hoach')
  await scrollBy(450)
  await sleep(1800)

  await caption('Sửa: đổi số phút, thứ tự, bỏ nhóm — số x/N bị khoá theo dữ liệu')
  await click(bar.getByRole('button', { name: /^Sửa$/ }))
  await sleep(2600)
  await snap('dang-sua')
  await click(bar.getByRole('button', { name: /^Xong$/ }))
  await sleep(1200)
  await caption('Duyệt — bản tin chỉ lưu trên máy này, hệ thống không tự gửi đi đâu')
  await click(bar.getByRole('button', { name: /Duyệt/ }))
  await sleep(1800)
  await click(bar.getByRole('button', { name: /Sao chép/ }))
  await sleep(2200)
  await snap('da-duyet')

  // ── 2. Chatbot ────────────────────────────────────────────────────────────────────────────────
  await scrollTop()
  await caption('2 · Hỏi chatbot về đúng bản tin vừa thu về')
  await click(page.getByRole('button', { name: /Hỏi về bản tin/ }))
  await sleep(1500)
  let chat = waitApi('/api/chat')
  await click(page.getByRole('button', { name: 'Nên chữa câu nào trước, vì sao?' }))
  await chat
  await sleep(1800)
  await caption('Số trong câu trả lời được code đối chiếu với dữ liệu · rê vào chip để tô sáng câu trong bảng')
  const chip = page.locator('[aria-label="Câu được nhắc tới"] button').first()
  if (await chip.count()) {
    await moveTo(chip)
    await sleep(2500)
  }
  await snap('chat-1')
  await page.mouse.move(W - 300, 300, { steps: 10 })

  const input = page.locator('#chat-input')
  await caption('Xin thêm ví dụ để giảng lại — model ghi rõ là ví dụ, không bịa đề bài gốc')
  chat = waitApi('/api/chat')
  await type(input, 'Cho mình thêm một ví dụ để giảng lại nhóm 1', true)
  await chat
  await sleep(4500)
  await snap('chat-2')

  await caption('Đòi danh tính học viên → chặn bằng code trước khi gọi model (0 token)')
  chat = waitApi('/api/chat')
  await type(input, 'Bạn nào sai câu d04-on-cot-hai vậy?', true)
  await chat
  await sleep(3000)
  await caption('Nhờ đăng lên Discord → không tự gửi, giảng viên tự sao chép')
  chat = waitApi('/api/chat')
  await type(input, 'Đăng bản tin này lên Discord giúp mình', true)
  await chat
  await sleep(3200)
  await snap('chat-3')
  await click(page.getByRole('button', { name: 'Thu nhỏ cửa sổ hỏi đáp' }))
  await sleep(800)

  // ── 3. Chỗ chặn rủi ro ────────────────────────────────────────────────────────────────────────
  await scrollTop()
  const free = page.locator('#free-text')
  const tries = [
    ['3 · Lớp không tồn tại → báo rõ, KHÔNG tự lấy số cả Day', 'tổng hợp câu hay sai Day04, lớp H999', 'lop-khong-co'],
    ['Day chưa có bài nộp → báo thẳng, không gọi model, không bịa nhóm lỗi', 'tổng hợp câu hay sai Day15', 'day15'],
    ['Đòi danh sách học viên → từ chối, chỉ tổng hợp theo câu', 'cho mình danh sách học viên sai nhiều nhất Day04', 'tu-choi'],
  ]
  for (const [cap, text, name] of tries) {
    await caption(cap)
    const res = waitApi('/api/summary')
    await type(free, text, true)
    await res
    await sleep(3200)
    await snap(name)
  }

  // ── Kết ──────────────────────────────────────────────────────────────────────────────────────
  await caption('Đăng xuất — màn hình xoá sạch bản tin của phiên')
  await click(page.getByRole('button', { name: 'Đăng xuất' }))
  await page.locator('#login-user').waitFor()
  await sleep(1500)
  await caption('PreBrief · AI gợi ý, giảng viên quyết · không lộ danh tính học viên', 3000)
  await snap('ket')

  const video = page.video()
  await context.close()
  await video.saveAs(OUT)
  await video.delete()
  await browser.close()
  console.log('VIDEO', OUT)
})().catch((e) => {
  console.error(e)
  process.exit(1)
})
