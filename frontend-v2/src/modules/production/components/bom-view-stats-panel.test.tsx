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

  it('mở ra thì gọi đúng bản, kỳ 90 ngày, và hiện cột khoảng phiên dạng giờ phút', () => {
    render(<BomViewStatsPanel bomId={7} />)
    fireEvent.click(screen.getByRole('button', { name: /Ai đã xem bản này/ }))
    expect(state.calls[0]).toEqual({ bomId: 7, days: 90, enabled: true })
    expect(screen.getAllByText('1 giờ 05 phút').length).toBeGreaterThan(0)
    expect(screen.getAllByText('Nguyễn A').length).toBeGreaterThan(0)
    expect(screen.getByText(/không phải bằng chứng/)).toBeTruthy()
    expect(screen.getAllByText('Máy chủ thấy').length).toBeGreaterThan(0)
    expect(screen.getAllByText('Trình duyệt khai').length).toBeGreaterThan(0)
    expect(screen.getAllByText('Khoảng phiên').length).toBeGreaterThan(0)
  })

  it('cột Không đo được cộng phiên rỗng với lượt xem không phiên', () => {
    render(<BomViewStatsPanel bomId={7} />)
    fireEvent.click(screen.getByRole('button', { name: /Ai đã xem bản này/ }))
    expect(screen.getAllByTitle(/phiên rỗng/).some((el) => el.textContent === '3')).toBe(true)
  })

  it('403 hoặc 404: nói không có quyền, không dựng bảng', () => {
    state.result = { isLoading: false, isError: true, error: { response: { status: 403 } }, data: undefined }
    render(<BomViewStatsPanel bomId={7} />)
    fireEvent.click(screen.getByRole('button', { name: /Ai đã xem bản này/ }))
    expect(screen.getByText('Bạn không có quyền xem số liệu của bản này.')).toBeTruthy()
    expect(screen.queryByText('Số phiên')).toBeNull()
  })

  it('chưa ai xem: hiện thông báo rỗng', () => {
    state.result = { isLoading: false, isError: false, error: null, data: { items: [], period_days: 90 } }
    render(<BomViewStatsPanel bomId={7} />)
    fireEvent.click(screen.getByRole('button', { name: /Ai đã xem bản này/ }))
    expect(screen.getByText('Chưa ai mở công thức của bản này trong kỳ.')).toBeTruthy()
  })
})
