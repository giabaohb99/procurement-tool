import { render } from '@testing-library/react'
import { StrictMode } from 'react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { BOM_LINE_ROLE_CODE } from '@/shared/constants/statuses'
import { hasFormulaLines, useFormulaViewTiming } from './use-formula-view-timing'

const state = vi.hoisted(() => ({
  perms: new Set<string>(),
  flag: undefined as boolean | undefined,
  open: vi.fn(),
  beat: vi.fn(),
  end: vi.fn(),
}))

vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }),
}))
vi.mock('@/core/auth/auth-store', () => ({
  useAuthStore: (select: (s: { user: { formula_view_timing?: boolean } }) => unknown) =>
    select({ user: { formula_view_timing: state.flag } }),
}))
vi.mock('../api/formula-view-session-api', () => ({
  formulaViewSessionApi: {
    open: (...a: unknown[]) => state.open(...a),
    beat: (...a: unknown[]) => state.beat(...a),
    end: (...a: unknown[]) => state.end(...a),
  },
}))

function Probe({ bomId, hasFormula }: { bomId: number; hasFormula: boolean }) {
  const on = useFormulaViewTiming(bomId, hasFormula)
  return <span data-testid="on">{String(on)}</span>
}

const settle = () => vi.advanceTimersByTimeAsync(0)

beforeEach(() => {
  vi.useFakeTimers({ toFake: ['setInterval', 'clearInterval', 'setTimeout', 'clearTimeout', 'performance'] })
  state.perms = new Set(['bom.read'])
  state.flag = undefined
  state.open.mockReset().mockResolvedValue({ session_id: 5, beat_seconds: 30, idle_seconds: 120 })
  state.beat.mockReset().mockResolvedValue({ kind: 'ok', accepted: true, beatCount: 1, closed: false })
  state.end.mockReset().mockResolvedValue({ kind: 'ok', accepted: true, beatCount: 1, closed: false })
})
afterEach(() => vi.useRealTimers())

describe('hasFormulaLines', () => {
  it('chỉ vai nguyên liệu (9) và phụ gia (10) mới là công thức', () => {
    expect(hasFormulaLines([{ line_role: BOM_LINE_ROLE_CODE.RAW_MATERIAL }])).toBe(true)
    expect(hasFormulaLines([{ line_role: BOM_LINE_ROLE_CODE.ADDITIVE }])).toBe(true)
    expect(hasFormulaLines([{ line_role: BOM_LINE_ROLE_CODE.CAP }, { line_role: BOM_LINE_ROLE_CODE.INTERMEDIATE }])).toBe(true)
    expect(hasFormulaLines([{ line_role: BOM_LINE_ROLE_CODE.CAP }, { line_role: BOM_LINE_ROLE_CODE.LABEL }])).toBe(false)
    expect(hasFormulaLines([])).toBe(false)
  })
})

describe('useFormulaViewTiming', () => {
  it('mở một phiên khi gắn, đóng khi gỡ', async () => {
    const { unmount, getByTestId } = render(<Probe bomId={9} hasFormula />)
    await settle()
    expect(getByTestId('on').textContent).toBe('true')
    expect(state.open).toHaveBeenCalledWith(9)
    unmount()
    await settle()
    expect(state.end).toHaveBeenCalledTimes(1)
  })

  it('StrictMode (gắn, gỡ, gắn) không sinh phiên đôi: phiên đầu đóng, phiên sau còn mở', async () => {
    const ids = [11, 12]
    state.open.mockImplementation(async () => ({ session_id: ids.shift(), beat_seconds: 30, idle_seconds: 120 }))
    const { unmount } = render(
      <StrictMode>
        <Probe bomId={9} hasFormula />
      </StrictMode>,
    )
    await settle()
    expect(state.open).toHaveBeenCalledTimes(2)
    expect(state.end.mock.calls.map((c) => c[0])).toEqual([11])
    await vi.advanceTimersByTimeAsync(30_000)
    expect(state.beat.mock.calls.map((c) => c[0])).toEqual([12])
    unmount()
  })

  it('tải lại bản (render lại cùng bomId) không mở phiên thứ hai; đổi bản thì đóng phiên cũ, mở phiên mới', async () => {
    const { rerender } = render(<Probe bomId={9} hasFormula />)
    await settle()
    rerender(<Probe bomId={9} hasFormula />)
    rerender(<Probe bomId={9} hasFormula />)
    await settle()
    expect(state.open).toHaveBeenCalledTimes(1)
    rerender(<Probe bomId={10} hasFormula />)
    await settle()
    expect(state.end).toHaveBeenCalledTimes(1)
    expect(state.open.mock.calls.map((c) => c[0])).toEqual([9, 10])
  })

  it.each([
    ['cờ tắt', () => void (state.flag = false), true],
    ['thiếu quyền bom.read', () => void (state.perms = new Set()), true],
    ['bản không có công thức', () => {}, false],
  ])('%s: không gọi đường phiên nào', async (_name, setup, hasFormula) => {
    setup()
    const { getByTestId, unmount } = render(<Probe bomId={9} hasFormula={hasFormula} />)
    await vi.advanceTimersByTimeAsync(120_000)
    expect(getByTestId('on').textContent).toBe('false')
    unmount()
    await settle()
    expect(state.open).not.toHaveBeenCalled()
    expect(state.beat).not.toHaveBeenCalled()
    expect(state.end).not.toHaveBeenCalled()
  })

  it('cờ chưa có trong hồ sơ (người dùng cũ) coi như bật', async () => {
    state.flag = undefined
    render(<Probe bomId={9} hasFormula />)
    await settle()
    expect(state.open).toHaveBeenCalledTimes(1)
  })

  it('mở hỏng (429, mạng): không ném, không nhịp', async () => {
    state.open.mockRejectedValue(new Error('429'))
    const { unmount } = render(<Probe bomId={9} hasFormula />)
    await vi.advanceTimersByTimeAsync(90_000)
    expect(state.beat).not.toHaveBeenCalled()
    expect(() => unmount()).not.toThrow()
  })

  it('1000 lần gắn / gỡ liên tiếp: mỗi lần mở đều được đóng, không hẹn giờ nào sót', async () => {
    for (let i = 0; i < 1000; i++) {
      const { unmount } = render(<Probe bomId={9} hasFormula />)
      unmount()
    }
    await settle()
    expect(state.open).toHaveBeenCalledTimes(1000)
    expect(state.end).toHaveBeenCalledTimes(1000)
    expect(vi.getTimerCount()).toBe(0)
  })
})
