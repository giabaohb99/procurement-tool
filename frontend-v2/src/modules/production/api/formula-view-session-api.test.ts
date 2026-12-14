import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

const state = vi.hoisted(() => ({ post: vi.fn(), token: 'tok' as string | null }))

vi.mock('@/core/api', () => ({
  apiPost: (...a: unknown[]) => state.post(...a),
  apiGet: vi.fn(),
  tokenStorage: { getAccessToken: () => state.token },
}))

import { formulaViewSessionApi } from './formula-view-session-api'

const fetchMock = vi.fn()
const body = { seq: 2, active_ms: 100, visible_ms: 200 }
const reply = (status: number, json: unknown) => ({ status, json: async () => json })

beforeEach(() => {
  state.token = 'tok'
  state.post.mockReset()
  fetchMock.mockReset()
  vi.stubGlobal('fetch', fetchMock)
})
afterEach(() => vi.unstubAllGlobals())

describe('formulaViewSessionApi', () => {
  it('nhịp thường đi qua httpClient, im lặng (không toast)', async () => {
    state.post.mockResolvedValue({ accepted: true, beat_count: 2, closed: false })
    const out = await formulaViewSessionApi.beat(5, body, false)
    expect(out).toEqual({ kind: 'ok', accepted: true, beatCount: 2, closed: false })
    expect(state.post).toHaveBeenCalledWith('/api/formula-view-sessions/5/beat', body, { _silent: true })
  })

  it.each([
    [404, undefined, { kind: 'gone' }],
    [409, { error: { details: { code: 'closed', beat_count: 3 } } }, { kind: 'conflict', code: 'closed', beatCount: 3 }],
    [409, { error: { details: { code: 'seq_gap', beat_count: 6 } } }, { kind: 'conflict', code: 'seq_gap', beatCount: 6 }],
    [409, { error: { details: { code: 'la' } } }, { kind: 'error' }],
    [403, undefined, { kind: 'error' }],
    [429, undefined, { kind: 'error' }],
    [500, undefined, { kind: 'error' }],
  ])('lỗi %s được gộp thành kết quả, không ném', async (status, data, expected) => {
    state.post.mockRejectedValue(Object.assign(new Error('x'), { isAxiosError: true, response: { status, data } }))
    expect(await formulaViewSessionApi.beat(5, body, false)).toEqual(expected)
  })

  it('mất mạng (không có response): error, không ném', async () => {
    state.post.mockRejectedValue(new Error('Network Error'))
    expect(await formulaViewSessionApi.beat(5, body, false)).toEqual({ kind: 'error' })
  })

  it('đóng và nhịp keepalive dùng fetch keepalive kèm Bearer, không sendBeacon', async () => {
    fetchMock.mockResolvedValue(reply(200, { data: { beat_count: 3 } }))
    const out = await formulaViewSessionApi.end(5, body)
    expect(out).toMatchObject({ kind: 'ok', beatCount: 3 })
    const [url, init] = fetchMock.mock.calls[0]
    expect(url).toBe('/api/formula-view-sessions/5/end')
    expect(init).toMatchObject({ method: 'POST', keepalive: true })
    expect(init.headers.Authorization).toBe('Bearer tok')
    expect(JSON.parse(init.body)).toEqual(body)
    await formulaViewSessionApi.beat(5, body, true)
    expect(fetchMock.mock.calls[1][0]).toBe('/api/formula-view-sessions/5/beat')
  })

  it('keepalive không có token hoặc fetch ném: error, không gửi, không ném', async () => {
    state.token = null
    expect(await formulaViewSessionApi.end(5, body)).toEqual({ kind: 'error' })
    expect(fetchMock).not.toHaveBeenCalled()
    state.token = 'tok'
    fetchMock.mockRejectedValue(new TypeError('failed'))
    expect(await formulaViewSessionApi.end(5, body)).toEqual({ kind: 'error' })
  })

  it('thân trả về hỏng (không phải JSON) vẫn không ném', async () => {
    fetchMock.mockResolvedValue({ status: 200, json: async () => { throw new Error('bad') } })
    expect(await formulaViewSessionApi.end(5, body)).toMatchObject({ kind: 'ok' })
  })

  it('mở phiên gửi bom_id là số và im lặng', async () => {
    state.post.mockResolvedValue({ session_id: 1, beat_seconds: 30, idle_seconds: 120 })
    await formulaViewSessionApi.open(9)
    expect(state.post).toHaveBeenCalledWith('/api/formula-view-sessions', { bom_id: 9 }, { _silent: true })
  })
})
