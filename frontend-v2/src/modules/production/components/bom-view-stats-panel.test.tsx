import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render as rtlRender, screen } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { FormulaViewStatsRow } from '../types/formula-view-session'
import { BomViewStatsPanel } from './bom-view-stats-panel'

const state = vi.hoisted(() => ({
  calls: [] as Array<{ bomId: number; days: number; enabled: boolean }>,
  result: {} as Record<string, unknown>,
}))

vi.mock('../hooks/use-formula-view-stats', () => ({
  useFormulaViewStats: (bomId: number, days: number, enabled: boolean) => {
    state.calls.push({ bomId, days, enabled })
    return state.result
  },
}))

const render = (ui: React.ReactElement) =>
  rtlRender(<QueryClientProvider client={new QueryClient()}>{ui}</QueryClientProvider>)

const row = (patch: Partial<FormulaViewStatsRow>): FormulaViewStatsRow => ({
  user_id: 1, user_name: 'Nguyễn A', sessions: 3, span_seconds: 3900, visible_seconds: 4200, active_seconds: 600,
  longest_active_seconds: 300, last_viewed_at: '2026-12-14T09:30:00', silent_sessions: 1, unmeasured_views: 2, ...patch,
})

beforeEach(() => {
  state.calls = []
  state.result = { isLoading: false, isError: false, error: null, data: { items: [row({}), row({ user_id: 2, user_name: 'Trần B', span_seconds: 60 })], period_days: 90 } }
  window.localStorage.clear()
})

describe('BomViewStatsPanel', () => {
  it('thu gọn sẵn: chưa mở thì không gọi API', () => {
    render(<BomViewStatsPanel bomId={7} />)
    expect(state.calls).toHaveLength(0)
    expect(screen.getByRole('button', { name: /Ai đã xem bản này/ }).getAttribute('aria-expanded')).toBe('false')
  })

  it('mở ra thì gọi đúng bản, kỳ 90 ngày, hiện ô tóm tắt và danh sách theo người', () => {
    render(<BomViewStatsPanel bomId={7} />)
    fireEvent.click(screen.getByRole('button', { name: /Ai đã xem bản này/ }))
    expect(state.calls[0]).toEqual({ bomId: 7, days: 90, enabled: true })
    expect(screen.getByText('Số lượt xem')).toBeTruthy()
    expect(screen.getByText('Số người xem')).toBeTruthy()
    expect(screen.getByText('Nguyễn A')).toBeTruthy()
    expect(screen.getByText(/3 lượt · khoảng 1 giờ 05 phút/)).toBeTruthy()
    expect(screen.getByText(/không phải bằng chứng/)).toBeTruthy()
  })

  it('lượt không đo được là phiên rỗng cộng lượt xem không phiên, hiện thành huy hiệu', () => {
    render(<BomViewStatsPanel bomId={7} />)
    fireEvent.click(screen.getByRole('button', { name: /Ai đã xem bản này/ }))
    expect(screen.getAllByText('3 lượt không đo được').length).toBe(2)
  })

  it('số kỹ thuật nằm trong Chi tiết đo, bấm mới mở, nhãn đời thường', () => {
    render(<BomViewStatsPanel bomId={7} />)
    fireEvent.click(screen.getByRole('button', { name: /Ai đã xem bản này/ }))
    expect(screen.queryByText('Máy chủ ghi nhận')).toBeNull()
    fireEvent.click(screen.getAllByRole('button', { name: 'Chi tiết đo' })[0]!)
    for (const label of ['Máy chủ ghi nhận', 'Đang mở màn', 'Thao tác thật', 'Phiên dài nhất']) expect(screen.getByText(label)).toBeTruthy()
  })

  it('403 hoặc 404: nói không có quyền, không dựng bảng', () => {
    state.result = { isLoading: false, isError: true, error: { response: { status: 403 } }, data: undefined }
    render(<BomViewStatsPanel bomId={7} />)
    fireEvent.click(screen.getByRole('button', { name: /Ai đã xem bản này/ }))
    expect(screen.getByText('Bạn không có quyền xem số liệu của bản này.')).toBeTruthy()
    expect(screen.queryByText('Số lượt xem')).toBeNull()
  })

  it('chưa ai xem: hiện thông báo rỗng', () => {
    state.result = { isLoading: false, isError: false, error: null, data: { items: [], period_days: 90 } }
    render(<BomViewStatsPanel bomId={7} />)
    fireEvent.click(screen.getByRole('button', { name: /Ai đã xem bản này/ }))
    expect(screen.getByText('Chưa có ai xem bản này trong 90 ngày gần nhất.')).toBeTruthy()
  })
})
