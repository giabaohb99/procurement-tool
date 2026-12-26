import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, within } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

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

function renderTab(tracksStock?: boolean) {
  return render(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter>
        <ProductStockTab productId={7} productCode="CPT 0075/A" tracksStock={tracksStock} />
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

  it('says the code is not stock tracked instead of showing an empty table, but still shows leftover rows', () => {
    const { unmount } = renderTab(false)
    expect(screen.queryByText(/không quản tồn kho/)).not.toBeInTheDocument()
    unmount()
    state.query = { data: { items: [], total: 0 }, isLoading: false, isError: false }
    renderTab(false)
    expect(screen.getByText(/không quản tồn kho/)).toBeInTheDocument()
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

  //  duoc-CR-854: nối với Kho của anh Bảo.
  describe('links to Kho and shows lot expiry', () => {
    afterEach(() => vi.useRealTimers())

    it('"Xem chi tiết ở Kho" opens the Kho page of THIS code, escaped, instead of the generic stock screen', () => {
      renderTab()
      const links = screen.getAllByRole('link', { name: 'Xem chi tiết ở Kho' })
      expect(links.length).toBeGreaterThan(0)
      for (const link of links) expect(link).toHaveAttribute('href', '/inventory/items/CPT%200075%2FA')
      expect(screen.queryByRole('link', { name: 'Mở màn Tồn kho' })).not.toBeInTheDocument()
    })

    it('adds a Hạn dùng column only when some row has a lot, red when expired, days left when soon, plain date when far', () => {
      vi.useFakeTimers({ toFake: ['Date'] })
      vi.setSystemTime(new Date(2026, 11, 22, 9, 0, 0))
      state.query = {
        data: {
          items: [
            row({ id: 1, lot_no: 'L-HET', exp_date: '2026-12-21' }),
            row({ id: 2, lot_no: 'L-GAN', exp_date: '2027-01-01' }),
            row({ id: 3, lot_no: 'L-XA', exp_date: '2028-06-30' }),
            row({ id: 4, lot_no: 'L-KHONG', exp_date: null }),
          ],
          total: 4,
        },
        isLoading: false,
        isError: false,
      }
      renderTab()
      expect(screen.getByText('Hạn dùng')).toBeInTheDocument()
      expect(screen.getByText('21/12/2026 (đã hết hạn)')).toHaveClass('text-destructive')
      expect(screen.getByText('01/01/2027 (còn 10 ngày)')).toHaveClass('text-amber-700')
      expect(screen.getByText('30/06/2028')).not.toHaveClass('text-amber-700')
      expect(screen.getByText('30/06/2028')).not.toHaveClass('text-destructive')
      //  Lô không ghi hạn: dấu gạch mờ, không phải ô trống.
      const noExpiryRow = screen.getByText('L-KHONG').closest('tr')
      expect(noExpiryRow).not.toBeNull()
      expect(within(noExpiryRow as HTMLElement).getAllByText('—').some((el) => el.classList.contains('text-muted-foreground'))).toBe(true)
    })

    it('a lot that expires today is still usable wording, not "đã hết hạn" (same rule as the Kho lot picker)', () => {
      vi.useFakeTimers({ toFake: ['Date'] })
      vi.setSystemTime(new Date(2026, 11, 22, 23, 30, 0))
      state.query = { data: { items: [row({ lot_no: 'L-HOM-NAY', exp_date: '2026-12-22' })], total: 1 }, isLoading: false, isError: false }
      renderTab()
      const cell = screen.getByText('22/12/2026 (hết hạn hôm nay)')
      expect(cell).not.toHaveClass('text-destructive')
      expect(cell).toHaveClass('text-amber-700')
    })

    it('no Hạn dùng column when no row has a lot', () => {
      renderTab()
      expect(screen.queryByText('Hạn dùng')).not.toBeInTheDocument()
    })
  })
})
