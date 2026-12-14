import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, within } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { useAuthStore } from '@/core/auth/auth-store'
import type { AuthUser } from '@/core/auth/auth-types'
import type { StockInDetail } from '../types/production-board'
import { StockInLineDialog } from './stock-in-line-dialog'

const apiGet = vi.fn()
const apiPut = vi.fn()
vi.mock('@/core/api', () => ({
  apiGet: (...args: unknown[]) => apiGet(...args),
  apiPost: vi.fn(),
  apiPut: (...args: unknown[]) => apiPut(...args),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
  extractErrorMessage: () => '',
}))

const detail: StockInDetail = {
  line_id: 11,
  production_order_id: 5,
  order_code: 'ITP07122601',
  sales_order_id: 9,
  sales_order_line_id: 21,
  customer_name: 'Đại lý Minh An',
  production_due: '2026-12-30',
  line_no: 1,
  product_code: 'TP01',
  product_name: 'Thuốc thành phẩm 01',
  unit: 'Chai',
  actual_supplier_id: 3,
  actual_supplier_name: 'NCC003',
  coordinator_employee_id: 7,
  coordinator_name: 'Nguyễn Điều Phối',
  stage: 5,
  stage_label: 'Hàng sẵn kho',
  qty_needed: 100,
  qty_ready_total: 60,
  qty_received_total: 0,
  qty_at_supplier: 60,
  qty_stocked: 0,
  qty_remaining: 100,
  batch_count: 1,
  last_received_date: null,
  warehouses: ['KTP'],
  shipping_total: 0,
  invoiced_count: 1,
  stock_receipt_count: 0,
  batches: [
    {
      id: 31,
      batch_no: 1,
      ready_date: '2026-12-10',
      ready_qty: 60,
      received_date: null,
      received_qty: 0,
      note: '',
      committed_date: '2026-12-12',
      std_days: 5,
      warehouse_code: 'KTP',
      carrier_code: 'VC01',
      carrier_name: 'Vận chuyển A',
      invoice_no: 'HD01',
      invoice_date: '2026-12-11',
    },
  ],
  receipts: [
    {
      receipt_id: 1,
      receipt_code: 'BC0001',
      outsource_order_code: 'LGC001',
      report_date: '2026-12-10',
      qty: 60,
      qty_passed: 58,
      qty_failed: 2,
      qty_stocked: 0,
      stock_warehouse_code: '',
      stocked_at: null,
      lot_no: 'L01',
      qc_status: 1,
      qc_status_label: 'Chờ kiểm',
    },
  ],
  carriers: [{ code: 'VC01', name: 'Vận chuyển A' }],
  sales_qty: 100,
  sales_unit_price: null,
  sales_vat_pct: 8,
  order_date: '2026-12-01',
}

function renderDialog(perms: Record<string, Record<string, boolean>>, data: StockInDetail = detail) {
  apiGet.mockImplementation((url: string) => {
    if (url === '/api/production/stock-in/11') return Promise.resolve(data)
    if (url.includes('attachment')) return Promise.resolve([])
    return Promise.resolve({ total: 0, items: [] })
  })
  useAuthStore.setState({ user: { id: 1, permissions: perms } as unknown as AuthUser })
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <StockInLineDialog lineId={11} onClose={() => {}} />
    </QueryClientProvider>,
  )
}

const WRITER = { production_order: { read: true, write: true } }

beforeEach(() => {
  apiGet.mockReset()
  apiPut.mockReset()
  apiPut.mockResolvedValue({ id: 9 })
})
afterEach(() => useAuthStore.setState({ user: null }))

describe('StockInLineDialog', () => {
  it('bày số tổng của dòng và bảng nhập kho thành phẩm chỉ đọc', async () => {
    renderDialog(WRITER)
    const dialog = await screen.findByRole('dialog', { name: 'Ghi nhận hàng · ITP07122601' })
    expect(within(dialog).getByText('BC0001')).toBeInTheDocument()
    expect(within(dialog).getByText('LGC001')).toBeInTheDocument()
    //  SL cần + Còn lại cần nhập = 100 Chai; Đã sẵn kho NCC + Còn tại NCC = 60 Chai; Đã nhận + Đã nhập kho = 0 Chai.
    expect(within(dialog).getAllByText('100 Chai')).toHaveLength(2)
    expect(within(dialog).getAllByText('60 Chai')).toHaveLength(2)
    expect(within(dialog).getAllByText('0 Chai')).toHaveLength(2)
  })

  it('lưu gửi cả bộ các lần qua đường đơn hàng, lần cũ giữ id và mọi cột không sửa', async () => {
    renderDialog(WRITER)
    const dialog = await screen.findByRole('dialog', { name: 'Ghi nhận hàng · ITP07122601' })
    const save = within(dialog).getByRole('button', { name: 'Lưu các lần' })
    expect(save).toBeDisabled()
    fireEvent.change(within(dialog).getByRole('textbox', { name: 'received_qty lần 1' }), { target: { value: '40' } })
    fireEvent.click(save)
    await vi.waitFor(() => expect(apiPut).toHaveBeenCalled())
    const [url, body] = apiPut.mock.calls[0] as [string, { batches: Record<string, unknown>[] }]
    expect(url).toBe('/api/sales-orders/9/lines/21/batches')
    expect(body.batches).toEqual([
      expect.objectContaining({
        id: 31,
        received_qty: 40,
        ready_qty: 60,
        warehouse_code: 'KTP',
        carrier_code: 'VC01',
        invoice_no: 'HD01',
        committed_date: '2026-12-12',
        std_days: 5,
      }),
    ])
  })

  it('tổng nhận vượt tổng sẵn kho thì chặn, không gọi máy chủ', async () => {
    renderDialog(WRITER)
    const dialog = await screen.findByRole('dialog', { name: 'Ghi nhận hàng · ITP07122601' })
    fireEvent.change(within(dialog).getByRole('textbox', { name: 'received_qty lần 1' }), { target: { value: '61' } })
    fireEvent.click(within(dialog).getByRole('button', { name: 'Lưu các lần' }))
    expect(apiPut).not.toHaveBeenCalled()
  })

  it('lần mới thêm mà để trống thì chặn lưu (không gửi một lần rác)', async () => {
    renderDialog(WRITER)
    const dialog = await screen.findByRole('dialog', { name: 'Ghi nhận hàng · ITP07122601' })
    fireEvent.click(within(dialog).getByRole('button', { name: /Thêm lần/ }))
    fireEvent.click(within(dialog).getByRole('button', { name: 'Lưu các lần' }))
    expect(apiPut).not.toHaveBeenCalled()
  })

  it('chỉ có quyền đọc thì không có Thêm lần, không có Lưu', async () => {
    renderDialog({ production_order: { read: true } })
    const dialog = await screen.findByRole('dialog', { name: 'Ghi nhận hàng · ITP07122601' })
    expect(within(dialog).queryByRole('button', { name: /Thêm lần/ })).not.toBeInTheDocument()
    expect(within(dialog).queryByRole('button', { name: 'Lưu các lần' })).not.toBeInTheDocument()
  })

  it('dòng chưa nối dòng đơn CRM thì không ghi được dù có quyền', async () => {
    renderDialog(WRITER, { ...detail, sales_order_line_id: 0 })
    const dialog = await screen.findByRole('dialog', { name: 'Ghi nhận hàng · ITP07122601' })
    expect(within(dialog).getByText(/chưa nối với dòng đơn CRM/)).toBeInTheDocument()
    expect(within(dialog).queryByRole('button', { name: 'Lưu các lần' })).not.toBeInTheDocument()
  })
})
