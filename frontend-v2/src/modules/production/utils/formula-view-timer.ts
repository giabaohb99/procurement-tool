import type {
  FormulaViewBeatBody,
  FormulaViewBeatOutcome,
  FormulaViewOpenResult,
} from '../types/formula-view-session'
import { createFormulaViewMeter, type FormulaViewMeter } from './formula-view-meter'
import { bindTimerListeners } from './formula-view-timer-listeners'

/** Lớp mạng bộ điều khiển cần; bài kiểm thay bằng bản giả. Mọi hàm trả kết quả, không ném (trừ `open`). */
export interface FormulaViewTimerApi {
  open(bomId: number): Promise<FormulaViewOpenResult>
  beat(sessionId: number, body: FormulaViewBeatBody, keepalive: boolean): Promise<FormulaViewBeatOutcome>
  end(sessionId: number, body: FormulaViewBeatBody): Promise<FormulaViewBeatOutcome>
}

export interface FormulaViewTimerEnv {
  doc: Document
  win: Window
  /** Đồng hồ đơn điệu (mili giây): `performance.now()`. */
  now: () => number
}

/**
 * Vòng đời đo thời lượng xem công thức của MỘT bản (duoc-CR-818 phase 02): mở phiên, nhịp mỗi `beat_seconds` khi tab hiện,
 * gửi nhịp ngay khi tab ẩn, đóng khi gỡ / `pagehide`, mở phiên mới khi quay lại từ bộ nhớ đệm trang (`pageshow` có `persisted`).
 * Không React: hook chỉ gọi `start()` lúc gắn và `stop()` lúc gỡ. KHÔNG BAO GIỜ ném lỗi hay hiện toast; đo hỏng thì im.
 *
 * Mỗi lần mở / đóng tăng `gen`; kết quả mở về trễ mà `gen` đã đổi (hoặc đã `stop`) là phiên mồ côi, đóng ngay bằng `end`.
 * Các nhịp đi nối đuôi nhau (`chain`) nên không có hai nhịp cùng `seq` bay song song.
 */
export function createFormulaViewTimer(
  bomId: number,
  api: FormulaViewTimerApi,
  env: FormulaViewTimerEnv = { doc: document, win: window, now: () => performance.now() },
) {
  const { doc, win, now } = env
  let running = false
  let gen = 0
  let sessionId: number | null = null
  let seq = 1
  let beatMs = 30_000
  let inFlight = false
  let timer: ReturnType<typeof setInterval> | null = null
  let chain: Promise<void> = Promise.resolve()

  const makeMeter = () =>
    createFormulaViewMeter(now, { visible: doc.visibilityState === 'visible', focused: doc.hasFocus() })
  let meter: FormulaViewMeter = makeMeter()

  const isVisible = () => doc.visibilityState === 'visible'
  const stopTimer = () => {
    if (timer !== null) clearInterval(timer)
    timer = null
  }
  const startTimer = () => {
    stopTimer()
    if (sessionId !== null && isVisible()) timer = setInterval(() => queueBeat(false), beatMs)
  }

  function openSession() {
    const mine = ++gen
    sessionId = null
    seq = 1
    stopTimer()
    api
      .open(bomId)
      .then((res) => {
        if (res.session_id === null) {
          if (mine === gen) detach() // công tắc tắt hoặc bản không có công thức: không đo nữa
          return
        }
        if (mine !== gen || !running) {
          // Phiên mồ côi: đã gỡ / đổi bản / pagehide trong lúc chờ mở. Đóng ngay để khỏi treo.
          // Phần đo 0: bộ đo hiện tại là của phiên MỚI, rút từ đó là làm phiên mới bị hụt (rà mã N-4).
          void api.end(res.session_id, { seq: 1, active_ms: 0, visible_ms: 0 })
          return
        }
        sessionId = res.session_id
        beatMs = Math.max(1, res.beat_seconds) * 1000
        meter.setIdleMs(Math.max(1, res.idle_seconds) * 1000)
        startTimer()
      })
      .catch(() => {}) // mở hỏng (mạng, 403, 429): không đo, không báo
  }

  /** Đóng phiên đang có bằng một lần gửi keepalive; gọi lần hai không làm gì. */
  function closeSession() {
    gen++
    stopTimer()
    const sid = sessionId
    if (sid === null) return
    sessionId = null
    const body = { seq: inFlight ? seq + 1 : seq, ...meter.takeDelta() }
    void api
      .end(sid, body)
      .then((out) => {
        // Lệch số thứ tự (nhịp bay song song chưa về): thử lại đúng một lần theo số máy chủ báo.
        if (out.kind === 'conflict' && out.code !== 'closed') void api.end(sid, { ...body, seq: out.beatCount + 1 })
      })
      .catch(() => {})
  }

  function queueBeat(keepalive: boolean) {
    chain = chain.then(() => doBeat(keepalive)).catch(() => {})
  }

  async function doBeat(keepalive: boolean) {
    const sid = sessionId
    if (sid === null) return
    const delta = meter.takeDelta()
    inFlight = true
    let out: FormulaViewBeatOutcome
    try {
      out = await api.beat(sid, { seq, ...delta }, keepalive)
    } catch {
      out = { kind: 'error' }
    }
    inFlight = false
    if (sessionId !== sid) return // đã đóng hoặc mở lại trong lúc chờ: bỏ kết quả
    if (out.kind === 'ok') {
      if (out.closed && out.accepted) {
        openSession() // chạm trần 4 giờ (CAP): nhịp này đã được nhận, đo tiếp bằng phiên mới (rà mã N-3)
      } else if (out.closed) {
        sessionId = null // công tắc vừa tắt (không nhận nhịp): dừng đo
        stopTimer()
      } else if (out.accepted) seq += 1
      else {
        meter.restore(delta)
        seq = out.beatCount + 1
      }
    } else if (out.kind === 'conflict' && out.code === 'closed') {
      openSession() // máy chủ đã đóng (im quá 10 phút): phiên mới, bỏ phần dư
    } else if (out.kind === 'conflict') {
      meter.restore(delta)
      seq = out.beatCount + 1
    } else if (out.kind === 'gone') {
      sessionId = null
      stopTimer()
    } else meter.restore(delta)
  }

  const onInput = () => meter.markInput()
  const onVisibility = () => {
    meter.setVisible(isVisible())
    if (sessionId === null) return
    if (isVisible()) {
      queueBeat(false) // nhịp thường: làm mới token trước khi lần sau phải dựa vào keepalive
      startTimer()
    } else {
      stopTimer()
      queueBeat(true)
    }
  }
  const onFocus = () => meter.setFocused(true)
  const onBlur = () => meter.setFocused(false)
  const onPageHide = () => closeSession()
  const onPageShow = (e: Event) => {
    if (!running || !(e as PageTransitionEvent).persisted) return
    meter = makeMeter()
    openSession()
  }

  const listeners = { onInput, onVisibility, onFocus, onBlur, onPageHide, onPageShow }
  let unbind: () => void = () => {}
  const attach = () => void (unbind = bindTimerListeners(doc, win, listeners))
  const detach = () => unbind()

  return {
    start() {
      if (running) return
      running = true
      meter = makeMeter()
      attach()
      openSession()
    },
    stop() {
      if (!running) return
      running = false
      closeSession()
      detach()
    },
  }
}
