import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { appRoutes } from '@/shared/constants/app-routes'
import { productionModule } from '../routes'
import { SupplierCodeListPage } from './supplier-code-list-page'

const state = vi.hoisted(() => ({
  perms: new Set<string>(),
  enabled: [] as Array<boolean | undefined>,
  params: [] as Array<Record<string, unknown>>,
  list: { items: [] as unknown[], total: 0 },
}))

vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (e: string, a: string) => state.perms.has(`${e}.${a}`) }),
}))
vi.mock('../hooks/use-product-supplier-codes', () => ({
  useProductSupplierCodes: (params: Record<string, unknown>, opts: { enabled?: boolean }) => {
    state.params.push(params)
    state.enabled.push(opts.enabled)
    return { data: state.list, isLoading: false, isError: false, refetch: vi.fn() }
  },
  useSupplierCodeMutations: () => ({ approve: { isPending: false, mutateAsync: vi.fn() } }),
}))
vi.mock('../hooks/use-supplier-code-options', () => ({ useSupplierCodeOptions: () => ({ supplierOptions: [], unitOptions: [] }) }))

const renderPage = (url: string = appRoutes.production.supplierCodes) =>
  render(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter initialEntries={[url]}>
        <SupplierCodeListPage />
      </MemoryRouter>
    </QueryClientProvider>,
  )

const pair = (id: number, status: number) => ({
  id, product_id: id, product_code: `SP${id}`, product_name: 'Nhãn', supplier_id: 1, supplier_code: 'NCC1', supplier_name: 'Công ty A',
  supplier_item_code: `X${id}`, supplier_item_name: '', supplier_unit_name: 'cái', stock_unit_name: 'cái', conversion_factor: '1',
  stock_condition: 1, stock_condition_label: 'Dùng được', status, status_label: status === 1 ? 'Chờ duyệt' : 'Hiệu lực',
  is_default: false, approved_by_name: '', updated_at: '2026-12-01T00:00:00', supplier_unit_id: null, stock_unit_id: null,
  approved_at: null, approved_by: null, note: '', created_at: '2026-12-01T00:00:00',
})

describe('SupplierCodeListPage (B13, gộp màn duyệt)', () => {
  beforeEach(() => {
    state.perms = new Set(['product_supplier_code.approve', 'supplier.read', 'product_supplier_code.read'])
    state.enabled = []
    state.params = []
    state.list = { items: [], total: 0 }
  })

  it('thiếu cả hai khóa đọc: báo thiếu quyền, không gọi API danh sách', () => {
    state.perms = new Set(['product_supplier_code.approve'])
    renderPage()
    expect(screen.getByText('Bạn chưa được cấp quyền xem danh sách cặp mã nhà cung cấp.')).toBeInTheDocument()
    expect(state.enabled.every((e) => e === false)).toBe(true)
  })

  it('opens on every status, no status filter sent', () => {
    renderPage()
    expect(state.params.at(-1)).toMatchObject({ page: 1 })
    expect(state.params.at(-1)?.status).toBeUndefined()
  })

  it('status=all bỏ lọc trạng thái; condition=2 gửi stock_condition [2]', () => {
    renderPage(`${appRoutes.production.supplierCodes}?status=all&condition=2`)
    const last = state.params.at(-1)
    expect(last?.status).toBeUndefined()
    expect(last).toMatchObject({ stock_condition: [2] })
  })

  it('giá trị lạ trên đường dẫn (status=abc, condition=x) về mặc định, không gửi NaN', () => {
    renderPage(`${appRoutes.production.supplierCodes}?status=abc&condition=x`)
    const last = state.params.at(-1)
    expect(last?.status).toBeUndefined()
    expect(last?.stock_condition).toBeUndefined()
  })

  it('an empty list with no filter says there is nothing yet', () => {
    renderPage()
    expect(screen.getByText('Chưa có cặp mã nhà cung cấp nào.')).toBeInTheDocument()
  })

  it('rỗng vì bộ lọc đọc từ đường dẫn: câu riêng và q đi lên máy chủ', () => {
    renderPage(`${appRoutes.production.supplierCodes}?q=abc`)
    expect(screen.getByText('Không có cặp mã nào khớp bộ lọc.')).toBeInTheDocument()
    expect(state.params.at(-1)).toMatchObject({ q: 'abc' })
  })

  it('có product_supplier_code.approve và dòng chờ duyệt: có ô chọn và nút Duyệt; thiếu product_supplier_code.approve: không có cả hai', () => {
    state.list = { items: [pair(1, 1)], total: 1 }
    const { unmount } = renderPage()
    expect(screen.getByRole('button', { name: /Duyệt 0 cặp đã chọn/ })).toBeInTheDocument()
    expect(screen.getAllByRole('checkbox').length).toBeGreaterThan(0)
    unmount()
    state.perms = new Set(['supplier.read', 'product_supplier_code.read'])
    renderPage()
    expect(screen.queryByRole('button', { name: /Duyệt/ })).toBeNull()
    expect(screen.queryAllByRole('checkbox')).toHaveLength(0)
  })

  it('nút Xuất Excel chỉ có khi giữ product_supplier_code.export', () => {
    renderPage()
    expect(screen.queryByRole('button', { name: /Xuất Excel/ })).toBeNull()
  })

  it('có supplier.export thì hiện nút Xuất Excel', () => {
    state.perms = new Set(['supplier.read', 'product_supplier_code.read', 'product_supplier_code.export'])
    renderPage()
    expect(screen.getByRole('button', { name: /Xuất Excel/ })).toBeInTheDocument()
  })

  it('đường cũ /pending chuyển về màn gộp với status=1', async () => {
    const route = productionModule.routes.find((r) => r.path === appRoutes.production.supplierCodeApproval)
    expect(route?.element).toBeTruthy()
    render(
      <MemoryRouter initialEntries={[appRoutes.production.supplierCodeApproval]}>
        <Routes>
          <Route path={appRoutes.production.supplierCodeApproval} element={route?.element} />
          <Route path={appRoutes.production.supplierCodes} element={<div>màn gộp</div>} />
        </Routes>
      </MemoryRouter>,
    )
    expect(await screen.findByText('màn gộp')).toBeInTheDocument()
  })
})
