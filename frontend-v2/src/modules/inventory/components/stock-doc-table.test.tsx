import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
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
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({ can: () => true, canAccess: () => true }),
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

function renderTable() {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return render(
    <QueryClientProvider client={client}>
      <MemoryRouter initialEntries={['/inventory/docs']}>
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

  it('opens the doc when the row is clicked', async () => {
    const user = userEvent.setup()
    renderTable()
    await user.click(await screen.findByText('Dego CT'))
    expect(screen.getByTestId('location')).toHaveTextContent('/inventory/docs/57')
  })
})
