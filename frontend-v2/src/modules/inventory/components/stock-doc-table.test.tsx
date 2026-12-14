import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes, useLocation } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { StockDocTable } from './stock-doc-table'

/** D16 (05 bản 0.6): màn Phiếu kho không có cột Thao tác; bấm dòng mở phiếu, xóa phiếu nháp làm trong màn chi tiết. */

const apiGet = vi.fn()

vi.mock('@/core/api', () => ({
  apiGet: (...args: unknown[]) => apiGet(...args),
  apiPost: vi.fn(),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
  downloadFile: vi.fn(),
  extractErrorMessage: () => 'lỗi',
  httpClient: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), delete: vi.fn() },
}))
let denied = new Set<string>()
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: (entity: string, action: string) => !denied.has(`${entity}.${action}`), canAccess: () => true }),
}))

const DRAFT = {
  id: 57,
  code: 'TMP00057',
  doc_no: null,
  doc_type: 1,
  doc_type_label: 'Nhập kho',
  status: 0,
  status_label: 'Nháp',
  doc_date: '2026-12-14',
  reason_id: null,
  company_id: null,
  warehouse_id: 1,
  warehouse_name: 'Dego CT',
  to_warehouse_id: null,
  partner_id: null,
  reverses_doc_id: null,
  source_code: '',
  invoice_no: '',
  ext_order_code: '',
  sales_order_code: '',
  is_auto: false,
}

function LocationProbe() {
  const location = useLocation()
  return <div data-testid="location">{location.pathname}</div>
}

function renderTable(path = '/inventory/docs') {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return render(
    <QueryClientProvider client={client}>
      <MemoryRouter initialEntries={[path]}>
        <Routes>
          <Route
            path="*"
            element={
              <>
                <StockDocTable />
                <LocationProbe />
              </>
            }
          />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

beforeEach(() => {
  denied = new Set()
  apiGet.mockReset()
  apiGet.mockImplementation((url: string) =>
    Promise.resolve(url === '/api/stock/docs' ? { items: [DRAFT], total: 1 } : { items: [], total: 0 }),
  )
})

describe('Stock doc list (screen 5), D16', () => {
  it('has no action column and no delete button on a draft row, even with delete permission', async () => {
    renderTable()
    expect(await screen.findByText('Dego CT')).toBeInTheDocument()
    expect(screen.queryByRole('columnheader', { name: 'Thao tác' })).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Xóa phiếu nháp/ })).not.toBeInTheDocument()
  })

  it('shows the physical site with the sub in the Kho column and in the warehouse filter (A1, 14/12)', async () => {
    const user = userEvent.setup()
    apiGet.mockImplementation((url: string) => {
      if (url === '/api/stock/docs')
        return Promise.resolve({
          items: [
            {
              ...DRAFT,
              id: 58,
              doc_type: 3,
              warehouse_name: 'Bao bì',
              warehouse_site_name: 'Dego Cần Thơ',
              to_warehouse_id: 2,
              to_warehouse_name: 'Thành phẩm',
              to_warehouse_site_name: 'Dego Cần Thơ',
            },
          ],
          total: 1,
        })
      if (url === '/api/warehouses')
        return Promise.resolve({
          items: [
            { id: 7, code: 'AGAMA', name: 'Agama', level: 1, parent_name: 'Kho tổng', uses_stock_ledger: true, is_active: true },
            { id: 8, code: 'AGAMAD', name: 'Hàng DEGO', level: 2, parent_name: 'Agama', uses_stock_ledger: true, is_active: true },
          ],
          total: 2,
        })
      return Promise.resolve({ items: [], total: 0 })
    })
    renderTable()
    expect(await screen.findByText('Dego Cần Thơ › Bao bì')).toBeInTheDocument()
    expect(screen.getByText('sang Thành phẩm', { exact: false })).toBeInTheDocument()
    await user.click(screen.getByRole('combobox', { name: 'Kho' }))
    expect(await screen.findByRole('option', { name: 'Agama › Hàng DEGO' })).toBeInTheDocument()
    expect(screen.getByRole('option', { name: 'Agama' })).toBeInTheDocument()
  })

  it('shows Tổng tiền only to someone with stock_value.read (D18)', async () => {
    const { unmount } = renderTable()
    expect(await screen.findByRole('columnheader', { name: /Tổng tiền/ })).toBeInTheDocument()
    unmount()
    denied = new Set(['stock_value.read'])
    renderTable()
    expect(await screen.findByText('Dego CT')).toBeInTheDocument()
    expect(screen.queryByRole('columnheader', { name: /Tổng tiền/ })).not.toBeInTheDocument()
  })

  it('opens the doc when the row is clicked', async () => {
    const user = userEvent.setup()
    renderTable()
    await user.click(await screen.findByText('Dego CT'))
    expect(screen.getByTestId('location')).toHaveTextContent('/inventory/docs/57')
  })
})

/** Tham số của lần gọi danh sách phiếu gần nhất. */
function lastDocParams(): Record<string, unknown> {
  const calls = apiGet.mock.calls.filter(([url]) => url === '/api/stock/docs')
  return (calls.at(-1)?.[1] as { params: Record<string, unknown> }).params
}

describe('Stock doc list (screen 5), not-assigned notice (scope_message)', () => {
  it('shows the server notice instead of the empty-list sentence', async () => {
    apiGet.mockImplementation((url: string) =>
      Promise.resolve(
        url === '/api/stock/docs'
          ? { items: [], total: 0, scope_message: 'Chưa được giao kho nào' }
          : { items: [], total: 0 },
      ),
    )
    renderTable()
    expect(await screen.findByText('Chưa được giao kho nào. Liên hệ quản lý kho để được giao.')).toBeInTheDocument()
    expect(screen.queryByText('Chưa có phiếu kho nào.')).not.toBeInTheDocument()
  })
})

describe('Stock doc list (screen 5), transfer kinds (D15)', () => {
  it('labels a transfer into Lỗi / Hủy under its doc type', async () => {
    apiGet.mockImplementation((url: string) =>
      Promise.resolve(
        url === '/api/stock/docs'
          ? {
              items: [{ ...DRAFT, id: 60, doc_type: 3, doc_type_label: 'Chuyển kho', transfer_kind: 2, transfer_kind_label: 'Chuyển lỗi / hủy' }],
              total: 1,
            }
          : { items: [], total: 0 },
      ),
    )
    renderTable()
    expect(await screen.findByText('Chuyển lỗi / hủy')).toBeInTheDocument()
    expect(screen.getByText('Chuyển kho')).toBeInTheDocument()
  })

  it('offers the kind filter only for transfers, and sends nothing by default so the server hides internal moves', async () => {
    const { unmount } = renderTable()
    expect(await screen.findByText('Dego CT')).toBeInTheDocument()
    expect(screen.queryByRole('combobox', { name: 'Kiểu chuyển' })).not.toBeInTheDocument()
    expect(lastDocParams()).not.toHaveProperty('transfer_kind')
    unmount()

    renderTable('/inventory/docs?doc_type=3')
    expect(await screen.findByRole('combobox', { name: 'Kiểu chuyển' })).toBeInTheDocument()
    await waitFor(() => expect(lastDocParams()).toMatchObject({ doc_type: 3 }))
    expect(lastDocParams()).not.toHaveProperty('transfer_kind')
  })

  it('shows internal moves when that kind is picked', async () => {
    const user = userEvent.setup()
    renderTable('/inventory/docs?doc_type=3')
    await user.click(await screen.findByRole('combobox', { name: 'Kiểu chuyển' }))
    await user.click(await screen.findByRole('option', { name: 'Ghi nhận nội bộ' }))
    await waitFor(() => expect(lastDocParams()).toMatchObject({ doc_type: 3, transfer_kind: 1 }))
  })

  it('ignores a leftover transfer_kind in the URL when the doc type is not transfer', async () => {
    renderTable('/inventory/docs?doc_type=1&transfer_kind=1')
    expect(await screen.findByText('Dego CT')).toBeInTheDocument()
    expect(lastDocParams()).not.toHaveProperty('transfer_kind')
  })
})
