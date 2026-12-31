import { fireEvent, render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { ProductHistoryPage } from '../types/product-history'
import { ProductHistoryTimeline } from './product-history-timeline'

const state = vi.hoisted(() => ({
  perms: new Set<string>(),
  query: {} as Record<string, unknown>,
  calls: [] as Array<{ object: string; id: number; views: string; enabled: boolean | undefined }>,
  fetchNext: vi.fn(),
  refetch: vi.fn(),
}))

vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }),
}))
vi.mock('../hooks/use-product-history', () => ({
  useProductHistory: (object: string, id: number, views: string, opts: { enabled?: boolean }) => {
    state.calls.push({ object, id, views, enabled: opts.enabled })
    return state.query
  },
}))

const page = (patch: Partial<ProductHistoryPage> = {}): ProductHistoryPage => ({
  items: [
    {
      id: 9,
      at: '2026-12-12T14:05:00',
      by_id: 3,
      by: 'Nguyễn A',
      action: 'bom_lines',
      action_label: 'Sửa định mức',
      message: 'BDM_SP001_02: lưu dòng (1 thêm, 1 sửa)',
      changes: [
        {
          id: 1, at: '', table_name: 'tab_bom_line', row_id: 45, op: 2, op_label: 'Sửa', field: 'qty',
          before_value: null, after_value: null, snapshot_json: null, is_masked: true, mask_reason: 'no_permission',
        },
      ],
    },
  ],
  next_before_id: null,
  truncated: false,
  ...patch,
})

function ok(p: ProductHistoryPage, extra: Record<string, unknown> = {}) {
  return {
    isLoading: false, isError: false, isSuccess: true, error: null, data: { pages: [p] },
    hasNextPage: false, isFetchingNextPage: false, fetchNextPage: state.fetchNext, refetch: state.refetch, ...extra,
  }
}

const renderTimeline = () =>
  render(
    <MemoryRouter>
      <ProductHistoryTimeline object="product" id={7} />
    </MemoryRouter>,
  )

describe('ProductHistoryTimeline', () => {
  beforeEach(() => {
    state.perms = new Set()
    state.calls = []
    state.query = ok(page())
    vi.clearAllMocks()
  })

  it('asks for product 7 without formula views by default', () => {
    renderTimeline()
    expect(state.calls[0]).toMatchObject({ object: 'product', id: 7, views: 'none' })
  })

  it('switches to views=all when the formula-view toggle is turned on', () => {
    renderTimeline()
    fireEvent.click(screen.getByRole('switch'))
    expect(state.calls.at(-1)?.views).toBe('all')
  })

  it('collapses the changes and opens them per entry, showing the reason for a masked cell', () => {
    renderTimeline()
    expect(screen.queryByText('Không đủ quyền xem')).toBeNull()
    fireEvent.click(screen.getByText('Xem 1 ô đổi'))
    expect(screen.getByText('Không đủ quyền xem')).toBeTruthy()
    expect(screen.getByText(/Dòng định mức #45 · Lượng cần/)).toBeTruthy()
  })

  it('shows the truncated notice and the audit link only with audit.read', () => {
    state.query = ok(page({ truncated: true }))
    const { unmount } = renderTimeline()
    expect(screen.getByText(/Còn thay đổi chưa hiện, xem ở Nhật ký hệ thống/)).toBeTruthy()
    expect(screen.queryByRole('link')).toBeNull()
    unmount()
    state.perms = new Set(['audit.read'])
    renderTimeline()
    expect(screen.getByRole('link').getAttribute('href')).toBe('/system/audit-logs')
  })

  it('offers "Xem thêm" only while there is a next page', () => {
    state.query = ok(page(), { hasNextPage: true })
    renderTimeline()
    fireEvent.click(screen.getByText('Xem thêm'))
    expect(state.fetchNext).toHaveBeenCalled()
  })

  it('explains a 404 without a retry button', () => {
    state.query = { isLoading: false, isError: true, isSuccess: false, error: { response: { status: 404 } }, data: undefined }
    renderTimeline()
    expect(screen.getByText('Bản ghi không còn, không có lịch sử để xem.')).toBeTruthy()
    expect(screen.queryByText('Thử lại')).toBeNull()
  })

  it('shows a retry button for other errors', () => {
    state.query = { isLoading: false, isError: true, isSuccess: false, error: { response: { status: 500 } }, data: undefined, refetch: state.refetch }
    renderTimeline()
    fireEvent.click(screen.getByText('Thử lại'))
    expect(state.refetch).toHaveBeenCalled()
  })

  it('dạng thu gọn: chưa mở thì không gọi API, mở ra mới tải', () => {
    render(
      <MemoryRouter>
        <ProductHistoryTimeline object="bom" id={11} collapsible />
      </MemoryRouter>,
    )
    expect(state.calls).toHaveLength(0)
    fireEvent.click(screen.getByRole('button', { name: /Lịch sử thay đổi của bản/ }))
    expect(state.calls.length).toBeGreaterThan(0)
    expect(state.calls[0]).toMatchObject({ object: 'bom', id: 11 })
  })
  describe('thời lượng của dòng Xem công thức (duoc-CR-818)', () => {
    const viewEntry = (patch: Record<string, unknown>) => {
      const base = page().items[0]
      return ok(page({ items: [{ ...base, id: 20, action: 'formula_view', action_label: 'Xem công thức', changes: [], ...patch }] }))
    }

    it('có ba khóa thì ghi rõ do trình duyệt khai', () => {
      state.query = viewEntry({ view_visible_seconds: 720, view_active_seconds: 480, view_sessions: 2 })
      renderTimeline()
      expect(screen.getByText('(trình duyệt khai: hiện 12 phút, chủ động 8 phút, 2 phiên)')).toBeTruthy()
    })

    it('không có phiên nào thì ghi không đo được', () => {
      state.query = viewEntry({ view_visible_seconds: 0, view_active_seconds: 0, view_sessions: 0 })
      renderTimeline()
      expect(screen.getByText('(không đo được: không có phiên đo)')).toBeTruthy()
    })

    it('thiếu ba khóa (người không có quyền duyệt) thì không hiện gì thêm', () => {
      state.query = viewEntry({})
      renderTimeline()
      expect(screen.getByText('Xem công thức')).toBeTruthy()
      expect(screen.queryByText(/trình duyệt khai/)).toBeNull()
      expect(screen.queryByText(/không đo được/)).toBeNull()
    })

    it('marks a view without permission in red', () => {
      state.query = viewEntry({ action: 'formula_view_denied', action_label: 'Xem khi không có quyền' })
      renderTimeline()
      expect(screen.getByText('Xem khi không có quyền')).toHaveClass('text-destructive')
    })

    it('dòng khác không phải xem công thức thì không hiện dù có khóa', () => {
      state.query = viewEntry({ action: 'bom_lines', view_sessions: 3, view_visible_seconds: 5, view_active_seconds: 5 })
      renderTimeline()
      expect(screen.queryByText(/trình duyệt khai/)).toBeNull()
    })
  })
})
