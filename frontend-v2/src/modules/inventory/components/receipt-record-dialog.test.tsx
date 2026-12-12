import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type * as ResponseEnvelope from '@/core/api/response-envelope'
import type { ReceivingDelivery, ReceivingItem, ReceivingWarehouse } from '../types/receiving'
import { ReceiptRecordDialog } from './receipt-record-dialog'

const apiPost = vi.fn()

//  Đọc câu lỗi bằng hàm thật: ca lỗi thường của hộp ghi dùng đúng câu của toast chung.
vi.mock('@/core/api', async () => ({
  apiGet: vi.fn(),
  apiPost: (...args: unknown[]) => apiPost(...args),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
  extractErrorMessage: (await vi.importActual<typeof ResponseEnvelope>('@/core/api/response-envelope'))
    .extractErrorMessage,
  httpClient: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), delete: vi.fn() },
}))
vi.mock('sonner', () => ({ toast: { success: vi.fn(), warning: vi.fn(), error: vi.fn() } }))

function delivery(over: Partial<ReceivingDelivery> = {}): ReceivingDelivery {
  return {
    id: 11,
    delivery_no: 1,
    created_source: 1,
    created_source_label: 'Kế hoạch',
    warehouse_code: 'GCBD',
    effective_warehouse_code: 'GCBD',
    ship_qty: 100,
    po_unit: 'Thùng',
    unit_plan: { po_unit: 'Thùng', stock_unit: 'Thùng', needs_factor: false, suggested_factor: null },
    received_qty: 60,
    receipt_count: 1,
    receipts: [],
    po_received_qty: 60,
    stock_qty: 60,
    pending_qty: 0,
    before_ledger_qty: 0,
    skipped_qty: 0,
    pending: [],
    is_mismatch: false,
    can_write: true,
    write_reasons: [],
    can_delete: false,
    ...over,
  }
}

function item(over: Partial<ReceivingItem> = {}): ReceivingItem {
  return {
    id: 7,
    product_code: 'VT001',
    product_name: 'Hộp giấy',
    brand_name: 'Dùng chung',
    unit: 'Thùng',
    warehouse_code: 'GCBD',
    qty_order: 100,
    qty_received: 60,
    qty_remaining: 40,
    is_not_ordered: false,
    can_write: true,
    write_reasons: [],
    unit_plan: { po_unit: 'Thùng', stock_unit: 'Thùng', needs_factor: false, suggested_factor: null },
    deliveries: [delivery()],
    ...over,
  }
}

const WAREHOUSES: ReceivingWarehouse[] = [
  { id: 2, code: 'GCBD', name: 'GC Bình Dương', is_defect: false, parent_id: 9, uses_stock_ledger: true },
  { id: 1, code: 'GCBD-LOI', name: 'GC Bình Dương lỗi', is_defect: true, parent_id: 9, uses_stock_ledger: true },
]

function renderDialog(target: ReceivingItem, onOpenChange = vi.fn()) {
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false }, mutations: { retry: false } } })
  render(
    <QueryClientProvider client={queryClient}>
      <ReceiptRecordDialog open onOpenChange={onOpenChange} poId={45} item={target} warehouses={WAREHOUSES} today="2026-12-12" />
    </QueryClientProvider>,
  )
  return onOpenChange
}

beforeEach(() => {
  apiPost.mockReset()
})

describe('ReceiptRecordDialog', () => {
  it('prefills the missing quantity of the first open planned delivery, the normal warehouse and today', async () => {
    const onOpenChange = vi.fn()
    apiPost.mockResolvedValue({ delivery_id: 11, doc_id: 3, doc_no: 'PN00101', posted: true, warnings: [], sync_errors: [] })
    renderDialog(item(), onOpenChange)

    expect(screen.getByLabelText(/Số lượng/)).toHaveValue('40')
    expect(screen.queryByLabelText(/Hệ số quy đổi/)).toBeNull()

    await userEvent.click(screen.getByRole('button', { name: 'Xác nhận' }))
    await waitFor(() => expect(apiPost).toHaveBeenCalledTimes(1))
    expect(apiPost.mock.calls[0][0]).toBe('/api/goods-receipt/purchase-orders/45/receipts')
    expect(apiPost.mock.calls[0][1]).toEqual({
      delivery_id: 11,
      po_item_id: 7,
      warehouse_code: 'GCBD',
      qty: 40,
      receipt_date: '2026-12-12',
    })
    await waitFor(() => expect(onOpenChange).toHaveBeenCalledWith(false))
  })

  it('offers the defect warehouse of the same group in one click', async () => {
    apiPost.mockResolvedValue({ delivery_id: 11, doc_id: 3, doc_no: 'PN00102', posted: true, warnings: [], sync_errors: [] })
    renderDialog(item())
    await userEvent.click(screen.getByRole('button', { name: 'Nhận vào kho lỗi GCBD-LOI' }))
    expect(screen.getByText('Kho lỗi', { selector: '[data-slot="badge"]' })).toBeInTheDocument()

    await userEvent.click(screen.getByRole('button', { name: 'Xác nhận' }))
    await waitFor(() => expect(apiPost).toHaveBeenCalled())
    expect(apiPost.mock.calls[0][1]).toMatchObject({ warehouse_code: 'GCBD-LOI' })
  })

  it('asks for the conversion factor when the PO unit differs from the stock unit, and refuses to send without it', async () => {
    const plan = { po_unit: 'Thùng', stock_unit: 'Cái', needs_factor: true, suggested_factor: null }
    const carton = item({ unit_plan: plan, deliveries: [delivery({ unit_plan: plan })] })
    apiPost.mockResolvedValue({ delivery_id: 11, doc_id: 3, doc_no: 'PN00103', posted: true, warnings: [], sync_errors: [] })
    renderDialog(carton)

    const factor = screen.getByLabelText(/Hệ số quy đổi: 1 Thùng = \? Cái/)
    await userEvent.click(screen.getByRole('button', { name: 'Xác nhận' }))
    expect(await screen.findByText('Nhập hệ số: 1 Thùng bằng bao nhiêu Cái')).toBeInTheDocument()
    expect(apiPost).not.toHaveBeenCalled()

    await userEvent.type(factor, '24')
    await userEvent.tab()
    expect(screen.getByText(/Sổ kho ghi 960 Cái/)).toBeInTheDocument()
    await userEvent.click(screen.getByRole('button', { name: 'Xác nhận' }))
    await waitFor(() => expect(apiPost).toHaveBeenCalledTimes(1))
    expect(apiPost.mock.calls[0][1]).toMatchObject({ qty: 40, entry_factor: 24 })
  })

  it('prefills the factor used last time for the unit of the chosen delivery, not of the line', () => {
    const linePlan = { po_unit: 'Thùng', stock_unit: 'Cái', needs_factor: true, suggested_factor: 24 }
    const bale = delivery({
      po_unit: 'Kiện',
      unit_plan: { po_unit: 'Kiện', stock_unit: 'Cái', needs_factor: true, suggested_factor: 12 },
    })
    renderDialog(item({ unit_plan: linePlan, deliveries: [bale] }))
    expect(screen.getByLabelText(/Hệ số quy đổi: 1 Kiện = \? Cái/)).toHaveValue('12')
  })

  it('falls back to the line unit plan for an unplanned receipt', () => {
    const linePlan = { po_unit: 'Thùng', stock_unit: 'Cái', needs_factor: true, suggested_factor: 24 }
    renderDialog(item({ unit_plan: linePlan, deliveries: [] }))
    expect(screen.getByLabelText(/Hệ số quy đổi: 1 Thùng = \? Cái/)).toHaveValue('24')
  })

  it('sends nothing when the quantity is zero', async () => {
    renderDialog(item({ deliveries: [delivery({ received_qty: 100 })], qty_remaining: 0, qty_received: 100 }))
    await userEvent.click(screen.getByRole('button', { name: 'Xác nhận' }))
    expect(await screen.findByText('Số lượng nhận phải lớn hơn 0')).toBeInTheDocument()
    expect(apiPost).not.toHaveBeenCalled()
  })

  it('sends one request only when the button is hit twice in a row', async () => {
    let resolve: (value: unknown) => void = () => {}
    apiPost.mockReturnValue(new Promise((r) => (resolve = r)))
    renderDialog(item())
    const button = screen.getByRole('button', { name: 'Xác nhận' })
    await userEvent.dblClick(button)
    resolve({ delivery_id: 11, doc_id: 3, doc_no: 'PN1', posted: true, warnings: [], sync_errors: [] })
    await waitFor(() => expect(apiPost).toHaveBeenCalledTimes(1))
  })

  it('keeps the dialog open, lists every blocking reason, names the draft and locks the confirm button', async () => {
    const onOpenChange = vi.fn()
    apiPost.mockRejectedValue({
      response: {
        data: {
          success: false,
          error: {
            code: 'receipt_blocked',
            message: 'Phiếu PN00104 chưa xác nhận được: Tháng 12 đã chốt',
            details: {
              doc_no: 'PN00104',
              errors: ['Tháng 12 đã chốt', 'Kho GCBD đang kiểm kê'],
              warnings: ['Tổng nhận 120 vượt SL đặt 100'],
              sync_errors: [],
            },
          },
        },
      },
    })
    renderDialog(item(), onOpenChange)
    await userEvent.click(screen.getByRole('button', { name: 'Xác nhận' }))
    const alert = await screen.findByRole('alert')
    expect(alert).toHaveTextContent('Phiếu PN00104 chưa xác nhận được: Tháng 12 đã chốt')
    expect(alert).toHaveTextContent('Kho GCBD đang kiểm kê')
    expect(alert).toHaveTextContent(/Phiếu nháp PN00104 nằm lại/)
    //  Lý do đầu đã nằm trong câu lỗi: không lặp lại thành dòng riêng.
    expect(screen.getAllByText(/Tháng 12 đã chốt/)).toHaveLength(1)
    expect(screen.getByText('Tổng nhận 120 vượt SL đặt 100')).toBeInTheDocument()
    expect(onOpenChange).not.toHaveBeenCalledWith(false)
    //  Ghi lần nữa sẽ đẻ thêm một phiếu nháp: nút khóa, người dùng đi đường Thử ghi lại.
    expect(screen.getByRole('button', { name: 'Xác nhận' })).toBeDisabled()
  })

  it('shows the plain server message for an ordinary error and lets the user try again', async () => {
    apiPost.mockRejectedValue({
      response: { data: { success: false, error: { code: 'bad_request', message: 'Kho GCBD không thuộc kho bạn được giao' } } },
    })
    renderDialog(item())
    await userEvent.click(screen.getByRole('button', { name: 'Xác nhận' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('Kho GCBD không thuộc kho bạn được giao')
    expect(screen.queryByText(/Phiếu nháp/)).toBeNull()
    expect(screen.getByRole('button', { name: 'Xác nhận' })).toBeEnabled()
  })

  it('shows no price anywhere in the dialog', () => {
    renderDialog(item())
    expect(screen.queryByText(/giá|thành tiền|đ$/i)).toBeNull()
  })
})
