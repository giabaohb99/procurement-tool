import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import type { FormulaViewBeatOutcome, FormulaViewOpenResult } from '../types/formula-view-session'
import { createFormulaViewTimer, type FormulaViewTimerApi } from './formula-view-timer'

const OPEN: FormulaViewOpenResult = { session_id: 5, beat_seconds: 30, idle_seconds: 120 }
const OK: FormulaViewBeatOutcome = { kind: 'ok', accepted: true, beatCount: 1, closed: false }

let visibility: 'visible' | 'hidden' = 'visible'

function makeApi(open: () => Promise<FormulaViewOpenResult> = () => Promise.resolve(OPEN)) {
  return {
    open: vi.fn<FormulaViewTimerApi['open']>(open),
    beat: vi.fn<FormulaViewTimerApi['beat']>(async () => OK),
    end: vi.fn<FormulaViewTimerApi['end']>(async () => OK),
  }
}

const make = (api: FormulaViewTimerApi) =>
  createFormulaViewTimer(9, api, { doc: document, win: window, now: () => performance.now() })

const settle = () => vi.advanceTimersByTimeAsync(0)
const advance = (ms: number) => vi.advanceTimersByTimeAsync(ms)
const setVisibility = (v: 'visible' | 'hidden') => {
  visibility = v
  document.dispatchEvent(new Event('visibilitychange'))
}

beforeEach(() => {
  visibility = 'visible'
  vi.useFakeTimers({ toFake: ['setInterval', 'clearInterval', 'setTimeout', 'clearTimeout', 'performance'] })
  vi.spyOn(document, 'visibilityState', 'get').mockImplementation(() => visibility)
  vi.spyOn(document, 'hasFocus').mockReturnValue(true)
})
afterEach(() => {
  vi.useRealTimers()
  vi.restoreAllMocks()
})

describe('formula-view-timer: nhịp', () => {
  it('mở phiên, nhịp mỗi 30 giây với seq tăng dần và số đo đúng', async () => {
    const api = makeApi()
    const timer = make(api)
    timer.start()
    await settle()
    expect(api.open).toHaveBeenCalledWith(9)
    expect(api.beat).not.toHaveBeenCalled()
    await advance(30_000)
    await advance(30_000)
    expect(api.beat).toHaveBeenCalledTimes(2)
    expect(api.beat.mock.calls[0]).toEqual([5, { seq: 1, active_ms: 30_000, visible_ms: 30_000 }, false])
    expect(api.beat.mock.calls[1]).toEqual([5, { seq: 2, active_ms: 30_000, visible_ms: 30_000 }, false])
    timer.stop()
  })

  it('im 120 giây: chủ động dừng ở 120 giây, hiện trên màn vẫn chạy; thao tác bằng phím tính lại', async () => {
    const api = makeApi()
    const timer = make(api)
    timer.start()
    await settle()
    for (let i = 0; i < 6; i++) await advance(30_000)
    const sum = (k: 'active_ms' | 'visible_ms') => api.beat.mock.calls.reduce((s, c) => s + c[1][k], 0)
    expect(sum('visible_ms')).toBe(180_000)
    expect(sum('active_ms')).toBe(120_000)
    document.dispatchEvent(new Event('keydown'))
    await advance(30_000)
    const last = api.beat.mock.calls.at(-1)
    expect(last?.[1].active_ms).toBe(30_000)
    timer.stop()
  })

  it('mất tiêu điểm: hiện trên màn vẫn tính, chủ động thì không', async () => {
    const api = makeApi()
    const timer = make(api)
    timer.start()
    await settle()
    window.dispatchEvent(new Event('blur'))
    await advance(30_000)
    expect(api.beat.mock.calls[0]).toEqual([5, { seq: 1, active_ms: 0, visible_ms: 30_000 }, false])
    window.dispatchEvent(new Event('focus'))
    timer.stop()
  })

  it('tab ẩn: gửi ngay một nhịp keepalive, không nhịp trong lúc ẩn; hiện lại thì gửi nhịp thường và chạy tiếp', async () => {
    const api = makeApi()
    const timer = make(api)
    timer.start()
    await settle()
    await advance(10_000)
    setVisibility('hidden')
    await settle()
    expect(api.beat).toHaveBeenCalledTimes(1)
    expect(api.beat.mock.calls[0]).toEqual([5, { seq: 1, active_ms: 10_000, visible_ms: 10_000 }, true])
    await advance(120_000)
    expect(api.beat).toHaveBeenCalledTimes(1)
    setVisibility('visible')
    await settle()
    expect(api.beat).toHaveBeenCalledTimes(2)
    expect(api.beat.mock.calls[1][2]).toBe(false)
    await advance(30_000)
    expect(api.beat).toHaveBeenCalledTimes(3)
    timer.stop()
  })

  it('mở khi tab đang ẩn: không hẹn nhịp tới khi hiện', async () => {
    visibility = 'hidden'
    const api = makeApi()
    const timer = make(api)
    timer.start()
    await settle()
    await advance(90_000)
    expect(api.beat).not.toHaveBeenCalled()
    timer.stop()
  })
})

describe('formula-view-timer: đóng phiên', () => {
  it('stop gửi end một lần kèm phần đo còn dư; gọi lần hai không gửi thêm', async () => {
    const api = makeApi()
    const timer = make(api)
    timer.start()
    await settle()
    await advance(30_000)
    await advance(5_000)
    timer.stop()
    timer.stop()
    await settle()
    expect(api.end).toHaveBeenCalledTimes(1)
    expect(api.end).toHaveBeenCalledWith(5, { seq: 2, active_ms: 5_000, visible_ms: 5_000 })
    await advance(120_000)
    expect(api.beat).toHaveBeenCalledTimes(1)
  })

  it('pagehide đóng; stop sau đó không đóng hai lần', async () => {
    const api = makeApi()
    const timer = make(api)
    timer.start()
    await settle()
    window.dispatchEvent(new Event('pagehide'))
    timer.stop()
    await settle()
    expect(api.end).toHaveBeenCalledTimes(1)
  })

  it('pageshow có persisted mở phiên mới; không persisted thì thôi', async () => {
    const api = makeApi()
    const timer = make(api)
    timer.start()
    await settle()
    window.dispatchEvent(new Event('pagehide'))
    window.dispatchEvent(new Event('pageshow'))
    await settle()
    expect(api.open).toHaveBeenCalledTimes(1)
    window.dispatchEvent(Object.assign(new Event('pageshow'), { persisted: true }))
    await settle()
    expect(api.open).toHaveBeenCalledTimes(2)
    await advance(30_000)
    expect(api.beat).toHaveBeenCalledTimes(1)
    expect(api.beat.mock.calls[0][1].seq).toBe(1)
    timer.stop()
  })

  it('gỡ trước khi mở xong: phiên mồ côi bị đóng ngay, không hẹn nhịp nào', async () => {
    let resolveOpen: (r: FormulaViewOpenResult) => void = () => {}
    const api = makeApi(() => new Promise((r) => (resolveOpen = r)))
    const timer = make(api)
    timer.start()
    timer.stop()
    expect(api.end).not.toHaveBeenCalled()
    resolveOpen(OPEN)
    await settle()
    expect(api.end).toHaveBeenCalledTimes(1)
    expect(api.end.mock.calls[0][0]).toBe(5)
    await advance(120_000)
    expect(api.beat).not.toHaveBeenCalled()
  })

  it('StrictMode (gắn, gỡ, gắn): phiên đầu bị đóng, phiên sau đo bình thường', async () => {
    const ids = [11, 12]
    const api = makeApi(() => Promise.resolve({ ...OPEN, session_id: ids.shift() as number }))
    const first = make(api)
    first.start()
    first.stop()
    const second = make(api)
    second.start()
    await settle()
    expect(api.end.mock.calls.map((c) => c[0])).toEqual([11])
    await advance(30_000)
    expect(api.beat).toHaveBeenCalledTimes(1)
    expect(api.beat.mock.calls[0][0]).toBe(12)
    second.stop()
  })

  it('end bị lệch seq: thử lại đúng một lần theo số máy chủ báo', async () => {
    const api = makeApi()
    api.end.mockResolvedValueOnce({ kind: 'conflict', code: 'seq_gap', beatCount: 4 })
    const timer = make(api)
    timer.start()
    await settle()
    timer.stop()
    await settle()
    expect(api.end).toHaveBeenCalledTimes(2)
    expect(api.end.mock.calls[1][1].seq).toBe(5)
  })
})

describe('formula-view-timer: lỗi và trả lời của máy chủ', () => {
  it('công tắc tắt (session_id null): không nhịp, không end, gỡ trình nghe', async () => {
    const api = makeApi(() => Promise.resolve({ ...OPEN, session_id: null }))
    const timer = make(api)
    timer.start()
    await settle()
    await advance(120_000)
    setVisibility('hidden')
    timer.stop()
    await settle()
    expect(api.beat).not.toHaveBeenCalled()
    expect(api.end).not.toHaveBeenCalled()
  })

  it('mở hỏng: im lặng, không đo', async () => {
    const api = makeApi(() => Promise.reject(new Error('mạng')))
    const timer = make(api)
    expect(() => timer.start()).not.toThrow()
    await settle()
    await advance(60_000)
    expect(api.beat).not.toHaveBeenCalled()
    expect(() => timer.stop()).not.toThrow()
  })

  it('nhịp ném lỗi hay trả error: không ném ra ngoài, phần đo trả lại, seq giữ nguyên', async () => {
    const api = makeApi()
    api.beat.mockRejectedValueOnce(new Error('đứt')).mockResolvedValueOnce({ kind: 'error' })
    const timer = make(api)
    timer.start()
    await settle()
    await advance(30_000)
    await advance(30_000)
    await advance(30_000)
    expect(api.beat.mock.calls.map((c) => c[1].seq)).toEqual([1, 1, 1])
    expect(api.beat.mock.calls[2][1].visible_ms).toBe(90_000)
    timer.stop()
  })

  it('accepted=false: trả phần đo, seq = beat_count + 1', async () => {
    const api = makeApi()
    api.beat.mockResolvedValueOnce({ kind: 'ok', accepted: false, beatCount: 3, closed: false })
    const timer = make(api)
    timer.start()
    await settle()
    await advance(30_000)
    await advance(30_000)
    expect(api.beat.mock.calls[1][1]).toEqual({ seq: 4, active_ms: 60_000, visible_ms: 60_000 })
    timer.stop()
  })

  it('409 seq_gap hoặc conflict: seq theo máy chủ, trả phần đo', async () => {
    const api = makeApi()
    api.beat.mockResolvedValueOnce({ kind: 'conflict', code: 'seq_gap', beatCount: 7 })
    const timer = make(api)
    timer.start()
    await settle()
    await advance(30_000)
    await advance(30_000)
    expect(api.beat.mock.calls[1][1]).toEqual({ seq: 8, active_ms: 60_000, visible_ms: 60_000 })
    timer.stop()
  })

  it('409 closed: mở phiên mới, seq về 1, bỏ phần dư', async () => {
    const ids = [5, 6]
    const api = makeApi(() => Promise.resolve({ ...OPEN, session_id: ids.shift() as number }))
    api.beat.mockResolvedValueOnce({ kind: 'conflict', code: 'closed', beatCount: 2 })
    const timer = make(api)
    timer.start()
    await settle()
    await advance(30_000)
    expect(api.open).toHaveBeenCalledTimes(2)
    await advance(30_000)
    expect(api.beat.mock.calls[1]).toEqual([6, { seq: 1, active_ms: 30_000, visible_ms: 30_000 }, false])
    timer.stop()
  })

  it('404 (phiên lạ hoặc của người khác): dừng đo, không end', async () => {
    const api = makeApi()
    api.beat.mockResolvedValueOnce({ kind: 'gone' })
    const timer = make(api)
    timer.start()
    await settle()
    await advance(30_000)
    await advance(120_000)
    expect(api.beat).toHaveBeenCalledTimes(1)
    timer.stop()
    await settle()
    expect(api.end).not.toHaveBeenCalled()
  })

  it('chạm trần 4 giờ (accepted + closed): mở phiên mới, đo tiếp, seq về 1 (rà mã N-3)', async () => {
    const ids = [5, 6]
    const api = makeApi(() => Promise.resolve({ ...OPEN, session_id: ids.shift() as number }))
    api.beat.mockResolvedValueOnce({ kind: 'ok', accepted: true, beatCount: 480, closed: true })
    const timer = make(api)
    timer.start()
    await settle()
    await advance(30_000)
    expect(api.open).toHaveBeenCalledTimes(2)
    await advance(30_000)
    expect(api.beat.mock.calls[1]).toEqual([6, { seq: 1, active_ms: 30_000, visible_ms: 30_000 }, false])
    timer.stop()
  })

  it('mở bị 429 lúc chạm trần: im lặng, không thử lại dồn', async () => {
    const api = makeApi()
    api.beat.mockResolvedValueOnce({ kind: 'ok', accepted: true, beatCount: 480, closed: true })
    api.open.mockResolvedValueOnce(OPEN).mockRejectedValue(new Error('429'))
    const timer = make(api)
    timer.start()
    await settle()
    await advance(30_000)
    await advance(300_000)
    expect(api.open).toHaveBeenCalledTimes(2)
    expect(api.beat).toHaveBeenCalledTimes(1)
    timer.stop()
  })

  it('mở bị 429: không thử lại dù có tab ẩn / hiện', async () => {
    const api = makeApi(() => Promise.reject(new Error('429')))
    const timer = make(api)
    timer.start()
    await settle()
    setVisibility('hidden')
    setVisibility('visible')
    await advance(120_000)
    expect(api.open).toHaveBeenCalledTimes(1)
    timer.stop()
  })

  it('phiên mồ côi đóng bằng 0 và không rút phần đo của phiên mới (rà mã N-4)', async () => {
    const resolvers: Array<(r: FormulaViewOpenResult) => void> = []
    const api = makeApi(() => new Promise((r) => resolvers.push(r)))
    const first = make(api)
    first.start()
    first.stop()
    const second = make(api)
    second.start()
    resolvers[1]({ ...OPEN, session_id: 12 })
    await settle()
    await advance(20_000)
    resolvers[0]({ ...OPEN, session_id: 11 })
    await settle()
    expect(api.end).toHaveBeenCalledWith(11, { seq: 1, active_ms: 0, visible_ms: 0 })
    await advance(10_000)
    expect(api.beat.mock.calls[0]).toEqual([12, { seq: 1, active_ms: 30_000, visible_ms: 30_000 }, false])
    second.stop()
  })

  it('công tắc vừa tắt (closed, không accepted): dừng đo', async () => {
    const api = makeApi()
    api.beat.mockResolvedValueOnce({ kind: 'ok', accepted: false, beatCount: 1, closed: true })
    const timer = make(api)
    timer.start()
    await settle()
    await advance(30_000)
    await advance(90_000)
    expect(api.beat).toHaveBeenCalledTimes(1)
    timer.stop()
  })
})

describe('formula-view-timer: kẻ phá', () => {
  it('1000 lần gắn / gỡ: mọi phiên được đóng, không sót trình nghe hay hẹn giờ', async () => {
    const add = vi.spyOn(document, 'addEventListener')
    const remove = vi.spyOn(document, 'removeEventListener')
    const api = makeApi()
    for (let i = 0; i < 1000; i++) {
      const t = make(api)
      t.start()
      if (i % 2 === 0) await settle() // một nửa gỡ khi đã mở xong, một nửa gỡ khi còn đang mở
      t.stop()
    }
    await settle()
    expect(api.open).toHaveBeenCalledTimes(1000)
    expect(api.end).toHaveBeenCalledTimes(1000)
    expect(add.mock.calls.length).toBe(remove.mock.calls.length)
    expect(vi.getTimerCount()).toBe(0)
    await advance(120_000)
    expect(api.beat).not.toHaveBeenCalled()
  })

  it('start hai lần chỉ mở một phiên', async () => {
    const api = makeApi()
    const timer = make(api)
    timer.start()
    timer.start()
    await settle()
    expect(api.open).toHaveBeenCalledTimes(1)
    timer.stop()
  })

  it('sau stop, sự kiện tab ẩn / pagehide / pageshow không làm gì', async () => {
    const api = makeApi()
    const timer = make(api)
    timer.start()
    await settle()
    timer.stop()
    await settle()
    const ends = api.end.mock.calls.length
    setVisibility('hidden')
    window.dispatchEvent(new Event('pagehide'))
    window.dispatchEvent(Object.assign(new Event('pageshow'), { persisted: true }))
    await settle()
    expect(api.open).toHaveBeenCalledTimes(1)
    expect(api.end).toHaveBeenCalledTimes(ends)
    expect(api.beat).not.toHaveBeenCalled()
  })
})
