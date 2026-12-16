import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { ProductStockTab } from './product-stock-tab'

const state = vi.hoisted(() => ({
  perms: new Set<string>(),
  query: { data: undefined as unknown, isLoading: false, isError: false },
  calls: [] as Array<{ params: Record<string, unknown>; enabled: boolean | undefined }>,
}))

vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({
    can: (entity: string, action: string) => state.perms.has(`${entity}.${action}`),
  }),
}))
vi.mock('@/modules/inventory/hooks/use-stock-balances', () => ({
  useStockBalances: (params: Record<string, unknown>, opts: { enabled?: boolean }) => {
    state.calls.push({ params, enabled: opts.enabled })
    return state.query
  },
}))

const row = (patch: Record<string, unknown> = {}) => ({
  id: 1,
  warehouse_name: 'Kho A',
  brand_name: '',
  condition: 1,
  condition_label: 'Dùng được',
  lot_no: '',
  qty: '1500.5',
  unit_name: 'cái',
  value: '3000000',
  can_see_value: true,
  ...patch,
})

function renderTab() {
  return render(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter>
        <ProductStockTab productId={7} />
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

describe('ProductStockTab', () => {
  beforeEach(() => {
    state.perms = new Set(['stock.read'])
    state.query = { data: { items: [row()], total: 1 }, isLoading: false, isError: false }
    state.calls = []
  })

  it('asks the server for this product only and only rows that still have stock', () => {
    renderTab()
    expect(state.calls[0].params).toMatchObject({ product_id: 7, has_stock: 1 })
    expect(state.calls[0].enabled).toBe(true)
  })

  it('does not call the API and explains why when the user lacks stock.read', () => {
    state.perms = new Set()
    renderTab()
    expect(screen.getByText('Bạn chưa được cấp quyền xem tồn kho.')).toBeInTheDocument()
    expect(state.calls[0].enabled).toBe(false)
  })

  it('shows rows, shared brand wording and the total; hides the value column without stock_value.read', () => {
    state.query = {
      data: {
        items: [
          row(),
          row({ id: 2, warehouse_name: 'Kho B', qty: '10', condition: 2, condition_label: 'Lỗi' }),
        ],
        total: 2,
      },
      isLoading: false,
      isError: false,
    }
    renderTab()
    expect(screen.getAllByText('Chưa có thương hiệu')).toHaveLength(2)
    expect(screen.getByText(/1\.510,5 cái|1,510\.5 cái|1510,5 cái/)).toBeInTheDocument()
    expect(screen.queryByText('Giá trị (VNĐ)')).not.toBeInTheDocument()
  })

  it('shows the value column only for people who may see value', () => {
    state.perms = new Set(['stock.read', 'stock_value.read'])
    renderTab()
    expect(screen.getByText('Giá trị (VNĐ)')).toBeInTheDocument()
  })

  it('shows the not-assigned notice from the server (scope_message) instead of "no stock"', () => {
    state.query = {
      data: { items: [], total: 0, scope_message: 'Chưa được giao kho nào' },
      isLoading: false,
      isError: false,
    }
    renderTab()
    expect(
      screen.getByText('Chưa được giao kho nào. Liên hệ quản lý kho để được giao.'),
    ).toBeInTheDocument()
    expect(screen.queryByText('Mã này hiện không còn tồn ở kho nào.')).not.toBeInTheDocument()
  })

  it('says there is no stock for an empty list, and reports load errors', () => {
    state.query = { data: { items: [], total: 0 }, isLoading: false, isError: false }
    const { unmount } = renderTab()
    expect(screen.getByText('Mã này hiện không còn tồn ở kho nào.')).toBeInTheDocument()
    unmount()
    state.query = { data: undefined, isLoading: false, isError: true }
    renderTab()
    expect(screen.getByText(/Không tải được tồn kho/)).toBeInTheDocument()
  })

  it('warns when the page cap hides further rows', () => {
    state.query = { data: { items: [row()], total: 250 }, isLoading: false, isError: false }
    renderTab()
    expect(screen.getByText(/hiện 1 \/ 250 dòng đầu/)).toBeInTheDocument()
  })

  it('names the warehouse column Kho, shows site › sub, and hides the lot column when no row has a lot', () => {
    state.query = { data: { items: [row({ site_name: 'Nhà máy', site_kind: 'site', bucket: 'usable' })], total: 1 }, isLoading: false, isError: false }
    const { unmount } = renderTab()
    expect(screen.getByText('Kho')).toBeInTheDocument()
    expect(screen.getAllByText('Nhà máy').length).toBeGreaterThan(0)
    unmount()
    state.query = { data: { items: [row()], total: 1 }, isLoading: false, isError: false }
    renderTab()
    expect(screen.queryByText('Lô')).not.toBeInTheDocument()
    state.query = { data: { items: [row({ lot_no: 'L-01' })], total: 1 }, isLoading: false, isError: false }
    renderTab()
    expect(screen.getByText('Lô')).toBeInTheDocument()
    expect(screen.getByText('L-01')).toBeInTheDocument()
  })

  it('shows a dash with a "no price" hint instead of 0 for stock that has no value yet', () => {
    state.perms = new Set(['stock.read', 'stock_value.read'])
    state.query = { data: { items: [row({ value: '0' })], total: 1 }, isLoading: false, isError: false }
    renderTab()
    expect(screen.getByTitle('Chưa có giá')).toHaveTextContent('—')
    expect(screen.queryByText('0')).not.toBeInTheDocument()
  })

  it('says the total counts unusable stock too and gives the usable part, only when such rows exist', () => {
    state.query = {
      data: { items: [row({ qty: '10' }), row({ id: 2, qty: '5', condition: 2, condition_label: 'Lỗi' })], total: 2 },
      isLoading: false,
      isError: false,
    }
    const { unmount } = renderTab()
    expect(screen.getByText(/gồm cả hàng chưa dùng được; dùng được 10 cái/)).toBeInTheDocument()
    unmount()
    state.query = { data: { items: [row()], total: 1 }, isLoading: false, isError: false }
    renderTab()
    expect(screen.queryByText(/gồm cả hàng chưa dùng được/)).not.toBeInTheDocument()
  })

  it('does not count held stock, stock on the road or at the port as usable even when its condition is normal (N3)', () => {
    state.query = {
      data: {
        items: [
          row({ qty: '10', site_name: 'Nhà máy', site_kind: 'site', bucket: 'usable' }),
          row({ id: 2, qty: '4', site_name: 'Nhà máy', site_kind: 'site', bucket: 'held' }),
          row({ id: 3, qty: '6', site_name: 'Đang vận chuyển', site_kind: 'transit', bucket: 'usable' }),
          row({ id: 4, qty: '3', site_name: 'Kho cảng', site_kind: 'port', bucket: 'usable' }),
        ],
        total: 4,
      },
      isLoading: false,
      isError: false,
    }
    renderTab()
    expect(screen.getByText(/gồm cả hàng chưa dùng được; dùng được 10 cái/)).toBeInTheDocument()
  })
})
