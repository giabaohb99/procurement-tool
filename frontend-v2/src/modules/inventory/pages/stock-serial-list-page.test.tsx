import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { StockSerialRow } from '../types/stock-serial'
import { StockSerialListPage } from './stock-serial-list-page'

const apiGet = vi.fn()
let granted = new Set<string>()

vi.mock('@/core/api', () => ({
  apiGet: (...args: unknown[]) => apiGet(...args),
  apiPost: vi.fn(),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
  extractErrorMessage: () => 'Không tìm thấy seri',
  httpClient: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), delete: vi.fn() },
}))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({
    can: (entity: string, action: string) => granted.has(`${entity}.${action}`),
    canAccess: () => true,
  }),
}))

function serial(over: Partial<StockSerialRow> = {}): StockSerialRow {
  return {
    id: 5,
    serial_no: 'SN-24003',
    product_id: 7,
    product_code: 'TB0001',
    product_name: 'Thiết bị thử',
    lot_id: null,
    lot_no: null,
    status: 2,
    status_label: 'Đã ra khỏi kho',
    company_id: 1,
    warehouse_id: null,
    warehouse_name: null,
    site_name: null,
    last_doc_id: 31,
    last_doc_code: 'PX00031',
    last_doc_date: '2026-12-18',
    last_partner_name: 'Đại lý X',
    ...over,
  }
}

const HISTORY = {
  serial: serial(),
  items: [
    {
      doc_id: 31,
      doc_code: 'PX00031',
      doc_type: 2,
      doc_date: '2026-12-18',
      line_id: 1,
      from_warehouse_name: 'Kho Nhà máy',
      to_warehouse_name: null,
      partner_name: 'Đại lý X',
      created_by_name: 'Thủ kho A',
      is_reversal: false,
      cancelled: false,
    },
    {
      doc_id: 2,
      doc_code: 'PN00002',
      doc_type: 1,
      doc_date: '2026-12-01',
      line_id: 4,
      from_warehouse_name: null,
      to_warehouse_name: 'Kho Nhà máy',
      partner_name: null,
      created_by_name: 'Thủ kho A',
      is_reversal: false,
      cancelled: true,
    },
    //  S4: phiếu của công ty ngoài phạm vi người xem: máy chủ chỉ trả số phiếu, ngày, cờ `in_scope` false.
    {
      doc_id: 40,
      doc_code: 'PX00040',
      doc_type: 2,
      doc_date: '2026-11-20',
      line_id: 2,
      from_warehouse_name: null,
      to_warehouse_name: null,
      partner_name: null,
      created_by_name: null,
      is_reversal: false,
      cancelled: false,
      in_scope: false,
    },
  ],
}

function renderPage() {
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter>
        <StockSerialListPage />
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

beforeEach(() => {
  apiGet.mockReset()
  granted = new Set(['stock.read'])
  apiGet.mockImplementation((url: string) =>
    Promise.resolve(
      url.endsWith('/history')
        ? HISTORY
        : { total: 2, items: [serial(), serial({ id: 6, serial_no: 'SN-24004', status: 1, status_label: 'Trong kho', site_name: 'Kho Nhà máy', warehouse_name: 'Hàng dùng được', lot_no: 'L01', last_doc_code: 'PN00002', last_doc_date: '2026-12-01', last_partner_name: null })] },
    ),
  )
})

/** Màn Số seri (bao-CR-810 cụm seri, thiết kế 08 mục 3.6; hợp đồng seri mục 4, 5). */
describe('StockSerialListPage', () => {
  it('shows where each serial is and its last move, and searches by number or prefix', async () => {
    const user = userEvent.setup()
    renderPage()
    expect(await screen.findByText('SN-24003')).toBeInTheDocument()
    expect(screen.getByText('PX00031 ngày 18/12/2026, cho Đại lý X')).toBeInTheDocument()
    expect(screen.getByText('Kho Nhà máy · Hàng dùng được')).toBeInTheDocument()
    await user.type(screen.getByRole('textbox', { name: 'Tìm số seri' }), 'SN-240')
    await waitFor(() =>
      expect(apiGet).toHaveBeenCalledWith(
        '/api/stock/serials',
        expect.objectContaining({ params: expect.objectContaining({ q: 'SN-240', page: 1 }) }),
      ),
    )
  })

  it('opens the history of a serial on row click, with links to the docs and the cancelled doc marked', async () => {
    const user = userEvent.setup()
    granted = new Set(['stock.read', 'stock_doc.read'])
    renderPage()
    await user.click(await screen.findByText('SN-24003'))
    const table = await screen.findByRole('table', { name: 'Lịch sử seri SN-24003' })
    expect(apiGet).toHaveBeenCalledWith('/api/stock/serials/5/history')
    expect(within(table).getByRole('link', { name: 'PX00031' })).toHaveAttribute('href', '/inventory/docs/31')
    //  S4: phiếu ngoài phạm vi ghi số trơn, không link dẫn tới trang không có quyền.
    expect(within(table).queryByRole('link', { name: 'PX00040' })).toBeNull()
    expect(within(table).getByText('PX00040')).toBeInTheDocument()
    expect(within(table).getByText('Từ Kho Nhà máy')).toBeInTheDocument()
    expect(within(table).getByText('Phiếu nhập · Đã hủy')).toBeInTheDocument()
  })

  it('keeps the doc number as plain text without stock_doc.read', async () => {
    const user = userEvent.setup()
    renderPage()
    await user.click(await screen.findByText('SN-24003'))
    const table = await screen.findByRole('table', { name: 'Lịch sử seri SN-24003' })
    expect(within(table).queryByRole('link')).toBeNull()
    expect(within(table).getByText('PX00031')).toBeInTheDocument()
  })
})
