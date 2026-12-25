import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type * as ResponseEnvelope from '@/core/api/response-envelope'
import { useAuthStore } from '@/core/auth/auth-store'
import type { AuthUser } from '@/core/auth/auth-types'
import type { ReceivingDelivery, ReceivingItem, ReceivingWarehouse } from '../types/receiving'
import { ReceiptRecordDialog } from './receipt-record-dialog'

const apiPost = vi.fn()
const apiGet = vi.fn()

//  Đọc câu lỗi bằng hàm thật: ca lỗi thường của hộp ghi dùng đúng câu của toast chung.
vi.mock('@/core/api', async () => ({
  apiGet: (...args: unknown[]) => apiGet(...args),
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

function renderDialog(
  target: ReceivingItem,
  onOpenChange = vi.fn(),
  warehouses: ReceivingWarehouse[] = WAREHOUSES,
  companyId: number | null = null,
  poLastWarehouseCode: string | null = null,
) {
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false }, mutations: { retry: false } } })
  render(
    <QueryClientProvider client={queryClient}>
      <ReceiptRecordDialog
        open
        onOpenChange={onOpenChange}
        poId={45}
        item={target}
        warehouses={warehouses}
        companyId={companyId}
        supplierCode="NCC01"
        today="2026-12-12"
        poLastWarehouseCode={poLastWarehouseCode}
      />
    </QueryClientProvider>,
  )
  return onOpenChange
}

beforeEach(() => {
  apiPost.mockReset()
  apiGet.mockReset()
  apiGet.mockResolvedValue([])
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

  //  Demo dev 21/12: ĐMH ghi *Kho nhà máy Dego Organic* (không phải kho vật lý), ô Kho nhận tự chọn kho đầu danh sách.
  it('leaves Kho nhận empty with a hint when the PO warehouse cannot be picked, and refuses to send until one is chosen', async () => {
    const factory = item({
      warehouse_code: 'NM-DEGO',
      deliveries: [delivery({ warehouse_code: 'NM-DEGO', effective_warehouse_code: 'NM-DEGO', effective_warehouse_name: 'Kho nhà máy Dego Organic' })],
    })
    renderDialog(factory)
    expect(screen.getByText('ĐMH ghi kho Kho nhà máy Dego Organic, chưa phải kho vật lý; chọn kho nhận thật.')).toBeInTheDocument()
    expect(screen.getByRole('combobox', { name: 'Kho nhận' })).toHaveTextContent('Chọn kho nhận')

    await userEvent.click(screen.getByRole('button', { name: 'Xác nhận' }))
    expect(apiPost).not.toHaveBeenCalled()
    expect(screen.getByText(/Chọn kho nhận trong các kho bạn được giao/)).toBeInTheDocument()
  })

  it('fills the warehouse chosen last time for the same PO when the PO warehouse cannot be picked', () => {
    const factory = item({ warehouse_code: 'NM-DEGO', deliveries: [delivery({ warehouse_code: 'NM-DEGO', effective_warehouse_code: 'NM-DEGO' })] })
    renderDialog(factory, vi.fn(), WAREHOUSES, null, 'GCBD')
    expect(screen.queryByText(/chưa phải kho vật lý/)).not.toBeInTheDocument()
    expect(screen.getByRole('combobox', { name: 'Kho nhận' })).toHaveTextContent('GC Bình Dương')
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

  it('receives by the line unit when the delivery is shipped by bale, showing the bales only as a reference', async () => {
    apiPost.mockResolvedValue({ delivery_id: 11, doc_id: 3, doc_no: 'PN00103', posted: true, warnings: [], sync_errors: [] })
    renderDialog(item({ deliveries: [delivery({ ship_qty: 3, ship_unit: 'Kiện', received_qty: 0, remaining_qty: 300 })] }))
    expect(screen.getByLabelText(/^Số lượng \(Thùng\)/)).toHaveValue('300')
    expect(screen.getByText('Lần giao ghi 3 Kiện. Nhập số nhận theo Thùng.')).toBeInTheDocument()
    expect(screen.queryByLabelText(/Hệ số quy đổi/)).not.toBeInTheDocument()
    await userEvent.click(screen.getByRole('button', { name: 'Xác nhận' }))
    await waitFor(() => expect(apiPost).toHaveBeenCalledTimes(1))
    expect(apiPost.mock.calls[0][1]).toMatchObject({ qty: 300 })
    expect(apiPost.mock.calls[0][1]).not.toHaveProperty('entry_factor')
  })

  it('tells what the ledger records when Kg converts to Gram by itself', () => {
    const plan = { po_unit: 'Kg', stock_unit: 'Gram', needs_factor: false, auto_factor: 1000, suggested_factor: null }
    renderDialog(item({ unit: 'Kg', unit_plan: plan, deliveries: [delivery({ po_unit: 'Kg', unit_plan: plan, remaining_qty: 5 })] }))
    expect(screen.getByText('Sổ kho ghi 5.000 Gram.')).toBeInTheDocument()
    expect(screen.queryByLabelText(/Hệ số quy đổi/)).not.toBeInTheDocument()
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

  //  Thiết kế 08 mục 5: lô KHÔNG bắt buộc; mặc định hộp như cũ, bấm *Thêm lô* mới có bảng nhỏ.
  it('records as before without lots, and splits by lot only after Thêm lô', async () => {
    const user = userEvent.setup()
    apiPost.mockResolvedValue({ delivery_id: 11, doc_id: 3, doc_no: 'PN00101', posted: true, warnings: [], sync_errors: [] })
    renderDialog(item())
    expect(screen.queryByLabelText('Số lô dòng 1')).toBeNull()
    await user.click(screen.getByRole('button', { name: 'Thêm lô' }))
    //  Dòng đầu điền sẵn cả số nhận: ca thường là cả lần nhận một lô.
    expect(screen.getByLabelText('Số lượng lô dòng 1')).toHaveValue('40')
    await user.type(screen.getByLabelText('Số lô dòng 1'), 'L01')
    const qty = screen.getByLabelText('Số lượng lô dòng 1')
    await user.clear(qty)
    await user.type(qty, '25')
    expect(screen.getByText(/Còn 15 Thùng chưa gán lô/)).toBeInTheDocument()
    //  Dòng sau điền sẵn phần còn chưa gán.
    await user.click(screen.getByRole('button', { name: 'Thêm lô' }))
    expect(screen.getByLabelText('Số lượng lô dòng 2')).toHaveValue('15')
    expect(screen.getByText('Dòng 2: chưa có số lô; phần này máy ghi thành hàng không lô.')).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Bỏ dòng lô 2' }))
    await user.click(screen.getByRole('button', { name: 'Xác nhận' }))
    await waitFor(() => expect(apiPost).toHaveBeenCalledTimes(1))
    expect(apiPost.mock.calls[0][1]).toMatchObject({
      qty: 40,
      lots: [{ lot_no: 'L01', mfg_date: null, exp_date: null, qty: 25 }],
    })
  })

  //  G1 (rà lô 21/12, thiết kế 08 mục 3.1): gợi ý lô cũ của mã theo NCC của đơn; trùng lô cũ thì điền sẵn hai ngày.
  it('suggests the lots of the PO supplier, fills their dates, and warns when typed dates differ', async () => {
    const user = userEvent.setup()
    apiGet.mockResolvedValue([{ id: 9, lot_no: 'L01', supplier_id: 4, mfg_date: '2026-12-01', exp_date: '2027-05-30' }])
    renderDialog(item({ product_id: 7 }))
    expect(apiGet).not.toHaveBeenCalled()
    await user.click(screen.getByRole('button', { name: 'Thêm lô' }))
    await waitFor(() =>
      expect(apiGet).toHaveBeenCalledWith('/api/stock/lots', expect.objectContaining({ params: { product_id: 7, supplier_code: 'NCC01' } })),
    )
    const lotNo = screen.getByLabelText('Số lô dòng 1')
    await waitFor(() => expect(lotNo).toHaveAttribute('list'))
    await user.type(lotNo, 'l01')
    expect(screen.getByLabelText('Ngày sản xuất dòng 1')).toHaveTextContent('01/12/2026')
    expect(screen.getByLabelText('Hạn dùng dòng 1')).toHaveTextContent('30/05/2027')
    //  Gõ tiếp thành lô khác: hai ngày vừa điền bị xóa, lô mới không mang ngày của lô cũ.
    await user.type(lotNo, '9')
    expect(screen.getByLabelText('Ngày sản xuất dòng 1')).toHaveTextContent('Ngày sản xuất')
    expect(screen.queryByText(/đã có, ngày cũ là/)).toBeNull()
  })

  it('blocks lots that add up to more than the received quantity', async () => {
    const user = userEvent.setup()
    renderDialog(item())
    await user.click(screen.getByRole('button', { name: 'Thêm lô' }))
    await user.type(screen.getByLabelText('Số lô dòng 1'), 'L01')
    const qty = screen.getByLabelText('Số lượng lô dòng 1')
    await user.clear(qty)
    await user.type(qty, '50')
    await user.click(screen.getByRole('button', { name: 'Xác nhận' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('Tổng các lô 50 Thùng vượt số nhận 40 Thùng')
    expect(apiPost).not.toHaveBeenCalled()
  })

  it('offers no lot table for a warehouse that does not use the stock ledger', () => {
    renderDialog(item(), vi.fn(), WAREHOUSES.map((w) => ({ ...w, uses_stock_ledger: false })))
    expect(screen.queryByRole('button', { name: 'Thêm lô' })).toBeNull()
    expect(screen.queryByRole('button', { name: 'Số seri' })).toBeNull()
  })

  //  Cụm seri (hợp đồng seri mục 2, thiết kế 08 mục 3.6): tùy chọn; phần không lô gửi `serial_nos`, lô gửi `lots[].serial_nos`.
  //  Trùng và seri đang ở kho khác chỉ nhắc, không chặn; gửi máy chủ thì bỏ lặp.
  it('sends the serials of the part without a lot and of each lot, marking duplicates without blocking', async () => {
    const user = userEvent.setup()
    const RECEIPT = { delivery_id: 11, doc_id: 3, doc_no: 'PN00101', posted: true, warnings: [], sync_errors: [] }
    apiPost.mockImplementation((url: string, body: { range_from?: string }) => {
      if (url !== '/api/stock/serials/parse') return Promise.resolve(RECEIPT)
      if (body.range_from) {
        return Promise.resolve({
          serial_nos: ['SN-3', 'SN-4'],
          items: [
            { serial_no: 'SN-3', duplicate: false, location: null, status: null },
            { serial_no: 'SN-4', duplicate: false, location: null, status: null },
          ],
          errors: [],
        })
      }
      return Promise.resolve({
        serial_nos: ['SN-1', 'SN-2', 'sn-1'],
        items: [
          { serial_no: 'SN-1', duplicate: false, location: 'Kho cảng', status: 1 },
          { serial_no: 'SN-2', duplicate: false, location: null, status: null },
          { serial_no: 'sn-1', duplicate: true, location: 'Kho cảng', status: 1 },
        ],
        errors: [],
      })
    })
    renderDialog(item({ product_id: 7 }))
    await user.click(screen.getByRole('button', { name: 'Số seri' }))
    await user.type(screen.getByLabelText('Dán danh sách'), 'SN-1{enter}SN-2{enter}sn-1')
    await user.click(screen.getByRole('button', { name: 'Thêm từ danh sách dán' }))
    expect(await screen.findByText('Đã có 3 seri, 1 số trùng')).toBeInTheDocument()
    expect(screen.getAllByText('trùng · đang ở Kho cảng')).toHaveLength(2)
    expect(apiPost).toHaveBeenCalledWith(
      '/api/stock/serials/parse',
      { product_id: 7, text: 'SN-1\nSN-2\nsn-1' },
      expect.anything(),
    )
    await user.click(screen.getByRole('button', { name: 'Lưu seri' }))
    expect(screen.getByText('Đã có 3 seri, 1 số trùng')).toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: 'Thêm lô' }))
    await user.type(screen.getByLabelText('Số lô dòng 1'), 'L01')
    const qty = screen.getByLabelText('Số lượng lô dòng 1')
    await user.clear(qty)
    await user.type(qty, '25')
    await user.click(screen.getByRole('button', { name: 'Số seri dòng 1' }))
    expect(screen.getByRole('heading', { name: 'Số seri của lô L01' })).toBeInTheDocument()
    await user.type(screen.getByLabelText('Số đầu của dải'), 'SN-3')
    await user.type(screen.getByLabelText('Số cuối của dải'), 'SN-4')
    await user.click(screen.getByRole('button', { name: 'Sinh dải' }))
    expect(await screen.findByText('Đã có 2 seri')).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Lưu seri' }))
    expect(screen.getByRole('button', { name: 'Số seri dòng 1' })).toHaveTextContent('2')

    await user.click(screen.getByRole('button', { name: 'Xác nhận' }))
    await waitFor(() => expect(apiPost).toHaveBeenCalledWith('/api/goods-receipt/purchase-orders/45/receipts', expect.anything(), expect.anything()))
    const sent = apiPost.mock.calls.find(([url]) => url === '/api/goods-receipt/purchase-orders/45/receipts')?.[1]
    expect(sent).toMatchObject({
      serial_nos: ['SN-1', 'SN-2'],
      lots: [{ lot_no: 'L01', qty: 25, serial_nos: ['SN-3', 'SN-4'] }],
    })
  })

  it('still takes scanned and pasted serials when the serial book cannot be asked', async () => {
    const user = userEvent.setup()
    apiPost.mockImplementation((url: string) =>
      url === '/api/stock/serials/parse'
        ? Promise.reject(new Error('mạng'))
        : Promise.resolve({ delivery_id: 11, doc_id: 3, doc_no: 'PN00101', posted: true, warnings: [], sync_errors: [] }),
    )
    renderDialog(item())
    await user.click(screen.getByRole('button', { name: 'Số seri' }))
    await user.type(screen.getByLabelText('Quét mã vạch'), 'SN-9{enter}')
    expect(screen.getByText('Đã có 1 seri')).toBeInTheDocument()
    expect(screen.getByLabelText('Quét mã vạch')).toHaveValue('')
    await user.type(screen.getByLabelText('Dán danh sách'), 'A1, A2;')
    await user.click(screen.getByRole('button', { name: 'Thêm từ danh sách dán' }))
    expect(await screen.findByText('Đã có 3 seri')).toBeInTheDocument()
    expect(screen.getByText('Chưa kiểm được sổ seri, đã thêm theo chữ dán')).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Bỏ seri A1' }))
    await user.click(screen.getByRole('button', { name: 'Lưu seri' }))
    await user.click(screen.getByRole('button', { name: 'Xác nhận' }))
    await waitFor(() => expect(apiPost).toHaveBeenCalledTimes(2))
    expect(apiPost.mock.calls[1][1]).toMatchObject({ serial_nos: ['SN-9', 'A2'] })
  })

  it('shows no price anywhere in the dialog', () => {
    renderDialog(item())
    expect(screen.queryByText(/giá|thành tiền|đ$/i)).toBeNull()
  })
})

// ── Quy đổi đơn vị đợt 2: nhập theo quy cách (plan 261223 mục 5.2, hợp đồng mục 2, 6) ─────────────────────────────────

describe('ReceiptRecordDialog entering by pack', () => {
  const PACK_URL = '/api/stock/pack-factors'
  const CARTON = { id: 3, name: 'Thùng', category: 6, auto_factor: null }
  const BALE = { id: 4, name: 'Kiện', category: 6, auto_factor: null }
  const bottlePlan = { po_unit: 'Chai', stock_unit: 'Chai', needs_factor: false, suggested_factor: null }
  const bottles = (over: Partial<ReceivingItem> = {}) =>
    item({
      product_id: 7,
      unit: 'Chai',
      qty_order: 480,
      qty_received: 0,
      qty_remaining: 480,
      unit_plan: bottlePlan,
      deliveries: [delivery({ po_unit: 'Chai', unit_plan: bottlePlan, received_qty: 0, remaining_qty: 480 })],
      ...over,
    })
  const OK = { delivery_id: 11, doc_id: 3, doc_no: 'PN00103', posted: true, warnings: [], sync_errors: [] }

  beforeEach(() => {
    apiGet.mockImplementation((url: string, config?: { params?: { unit_id?: number } }) => {
      if (url !== PACK_URL) return Promise.resolve([])
      const unitId = config?.params?.unit_id
      return Promise.resolve({
        stock_unit: 'Chai',
        units: [CARTON, BALE],
        items: unitId === 3 ? [{ factor: 24, source: 'product', used_count: 3 }] : [],
        selected_factor: unitId === 3 ? 24 : null,
      })
    })
  })

  it('opens straight by the stock unit; Nhập theo quy cách counts 10 cartons of 24, and a hand fix is sent with its flag', async () => {
    apiPost.mockResolvedValue(OK)
    renderDialog(bottles())
    expect(screen.getByLabelText(/^Số lượng \(Chai\)/)).toHaveValue('480')
    expect(apiGet).not.toHaveBeenCalledWith(PACK_URL, expect.anything())

    await userEvent.click(screen.getByRole('button', { name: /Nhập theo quy cách/ }))
    expect(await screen.findByRole('combobox', { name: 'Đơn vị đóng gói' })).toHaveTextContent('Thùng')
    const packQty = screen.getByLabelText('Số kiện hàng')
    await userEvent.clear(packQty)
    await userEvent.type(packQty, '10')
    await userEvent.tab()
    const stockQty = screen.getByLabelText(/^Số vào kho \(Chai\)/)
    await waitFor(() => expect(stockQty).toHaveValue('240'))

    await userEvent.clear(stockQty)
    await userEvent.type(stockQty, '238')
    await userEvent.tab()
    expect(screen.getByText('Thiếu 2 Chai so với 10 Thùng × 24 = 240')).toHaveClass('text-warning')
    expect(screen.getByRole('button', { name: /Tính lại/ })).toBeInTheDocument()

    await userEvent.click(screen.getByRole('button', { name: 'Xác nhận' }))
    await waitFor(() => expect(apiPost).toHaveBeenCalledTimes(1))
    expect(apiPost.mock.calls[0][1]).toMatchObject({
      qty: 238,
      entry_unit_id: 3,
      entry_qty: 10,
      entry_factor: 24,
      stock_qty: 238,
      qty_overridden: true,
    })
  })

  it('goes back to the straight box with the computed number kept', async () => {
    renderDialog(bottles())
    await userEvent.click(screen.getByRole('button', { name: /Nhập theo quy cách/ }))
    const packQty = await screen.findByLabelText('Số kiện hàng')
    await userEvent.type(packQty, '10')
    await userEvent.tab()
    await waitFor(() => expect(screen.getByLabelText(/^Số vào kho/)).toHaveValue('240'))
    await userEvent.click(screen.getByRole('button', { name: 'Nhập thẳng số Chai' }))
    expect(screen.getByLabelText(/^Số lượng \(Chai\)/)).toHaveValue('240')
    expect(screen.queryByLabelText('Số kiện hàng')).toBeNull()
  })

  //  c473d1f53: quy cách của nhà cung cấp khác chỉ là gợi ý, không chọn sẵn cho lần nhận của nhà này.
  it('sends the PO line, does not prefill a pack size used with another supplier, and names that supplier', async () => {
    apiGet.mockImplementation((url: string) =>
      Promise.resolve(
        url === PACK_URL
          ? {
              stock_unit: 'Chai',
              units: [CARTON, BALE],
              items: [
                { factor: 24, source: 'supplier_other', supplier_name: 'NCC A' },
                { factor: 12, source: 'supplier_other', supplier_name: null },
              ],
              selected_factor: null,
            }
          : [],
      ),
    )
    const line = bottles()
    renderDialog(line)
    await userEvent.click(screen.getByRole('button', { name: /Nhập theo quy cách/ }))
    expect(await screen.findByText('Chọn quy cách, hoặc chọn Không có quy cách để gõ tổng.')).toBeInTheDocument()
    expect(apiGet).toHaveBeenCalledWith(PACK_URL, expect.objectContaining({ params: expect.objectContaining({ po_item_id: line.id }) }))
    await userEvent.click(screen.getByRole('combobox', { name: 'Quy cách' }))
    expect(await screen.findByText('của NCC A')).toBeInTheDocument()
    expect(screen.getByText('của nhà cung cấp khác')).toBeInTheDocument()
    expect(screen.getByText('1 Thùng = 24 Chai')).toBeInTheDocument()
  })

  it('names the last pack size of this supplier when receiving by PO', async () => {
    renderDialog(bottles())
    await userEvent.click(screen.getByRole('button', { name: /Nhập theo quy cách/ }))
    await userEvent.click(await screen.findByRole('combobox', { name: 'Quy cách' }))
    expect(await screen.findByText('lần trước của nhà cung cấp này')).toBeInTheDocument()
    expect(screen.queryByText('lần trước của mã này')).toBeNull()
  })

  //  Rà lượt 2 điểm nhỏ 4: chưa chọn gì thì không nói như đã chọn Không có quy cách.
  it('asks to pick a pack size before one is chosen, and says Không có quy cách only once it is picked', async () => {
    renderDialog(bottles())
    await userEvent.click(screen.getByRole('button', { name: /Nhập theo quy cách/ }))
    await userEvent.click(await screen.findByRole('combobox', { name: 'Đơn vị đóng gói' }))
    await userEvent.click(await screen.findByRole('option', { name: 'Kiện' }))
    expect(await screen.findByText('Chọn quy cách, hoặc chọn Không có quy cách để gõ tổng.')).toBeInTheDocument()
    expect(screen.queryByText(/^Không có quy cách: gõ tổng/)).toBeNull()
    await userEvent.click(screen.getByRole('combobox', { name: 'Quy cách' }))
    await userEvent.click(await screen.findByText('Không có quy cách'))
    expect(await screen.findByText('Không có quy cách: gõ tổng số vào kho.')).toBeInTheDocument()
  })

  //  Rà lượt 2 điểm nhỏ 3: Esc lúc danh sách Quy cách đang mở chỉ đóng danh sách, số đã gõ còn nguyên.
  it('closes only the pack size list on Escape, not the whole box', async () => {
    const onOpenChange = vi.fn()
    renderDialog(bottles(), onOpenChange)
    await userEvent.click(screen.getByRole('button', { name: /Nhập theo quy cách/ }))
    await userEvent.type(await screen.findByLabelText('Số kiện hàng'), '10')
    const factor = screen.getByRole('combobox', { name: 'Quy cách' })
    await userEvent.click(factor)
    await waitFor(() => expect(factor).toHaveAttribute('aria-expanded', 'true'))
    await userEvent.keyboard('{Escape}')
    await waitFor(() => expect(factor).toHaveAttribute('aria-expanded', 'false'))
    expect(onOpenChange).not.toHaveBeenCalledWith(false)
    expect(screen.getByLabelText('Số kiện hàng')).toHaveValue('10')
    //  Esc lần nữa (danh sách đã đóng) thì đóng hộp như thường.
    await userEvent.keyboard('{Escape}')
    await waitFor(() => expect(onOpenChange).toHaveBeenCalledWith(false))
  })

  it('takes a bale count without a pack size: the total typed goes in and the server gets a null factor', async () => {
    apiPost.mockResolvedValue(OK)
    renderDialog(bottles())
    await userEvent.click(screen.getByRole('button', { name: /Nhập theo quy cách/ }))
    await userEvent.click(await screen.findByRole('combobox', { name: 'Đơn vị đóng gói' }))
    await userEvent.click(await screen.findByRole('option', { name: 'Kiện' }))
    await userEvent.type(screen.getByLabelText('Số kiện hàng'), '3')
    const factor = screen.getByRole('combobox', { name: 'Quy cách' })
    await userEvent.click(factor)
    await userEvent.click(await screen.findByText('Không có quy cách'))
    const stockQty = screen.getByLabelText(/^Số vào kho/)
    await userEvent.clear(stockQty)
    await userEvent.type(stockQty, '2150')
    await userEvent.tab()
    await userEvent.click(screen.getByRole('button', { name: 'Xác nhận' }))
    await waitFor(() => expect(apiPost).toHaveBeenCalledTimes(1))
    expect(apiPost.mock.calls[0][1]).toMatchObject({
      qty: 2150,
      entry_unit_id: 4,
      entry_qty: 3,
      entry_factor: null,
      stock_qty: 2150,
      qty_overridden: true,
    })
  })

  it('opens the pack part for a carton order, locked to the carton, with last time pack size picked', async () => {
    const plan = { po_unit: 'Thùng', stock_unit: 'Chai', needs_factor: true, suggested_factor: 24 }
    apiPost.mockResolvedValue(OK)
    renderDialog(
      bottles({
        unit: 'Thùng',
        qty_order: 20,
        qty_remaining: 10,
        unit_plan: plan,
        deliveries: [delivery({ po_unit: 'Thùng', unit_plan: plan, received_qty: 0, remaining_qty: 10 })],
      }),
    )
    expect(screen.queryByLabelText(/Hệ số quy đổi/)).toBeNull()
    expect(screen.queryByLabelText(/^Số lượng/)).toBeNull()
    expect(screen.queryByRole('button', { name: /Nhập thẳng/ })).toBeNull()
    expect(screen.getByLabelText('Số kiện hàng')).toHaveValue('10')
    await waitFor(() => expect(screen.getByLabelText(/^Số vào kho/)).toHaveValue('240'))
    expect(screen.getByRole('combobox', { name: 'Đơn vị đóng gói' })).toBeDisabled()

    await userEvent.click(screen.getByRole('button', { name: 'Xác nhận' }))
    await waitFor(() => expect(apiPost).toHaveBeenCalledTimes(1))
    expect(apiPost.mock.calls[0][1]).toMatchObject({
      qty: 10,
      entry_unit_id: 3,
      entry_qty: 10,
      entry_factor: 24,
      stock_qty: 240,
      qty_overridden: false,
    })
  })

  it('splits lots by the stock quantity when entering by pack', async () => {
    renderDialog(bottles())
    await userEvent.click(screen.getByRole('button', { name: /Nhập theo quy cách/ }))
    await userEvent.type(await screen.findByLabelText('Số kiện hàng'), '10')
    await userEvent.tab()
    await waitFor(() => expect(screen.getByLabelText(/^Số vào kho/)).toHaveValue('240'))
    await userEvent.click(screen.getByRole('button', { name: /Thêm lô/ }))
    expect(await screen.findByText(/240 Chai/)).toBeInTheDocument()
  })

  it('offers no pack entry for a warehouse without the ledger, nor for Kg to Gram', () => {
    const offLedger = WAREHOUSES.map((w) => ({ ...w, uses_stock_ledger: false }))
    renderDialog(bottles(), vi.fn(), offLedger)
    expect(screen.queryByRole('button', { name: /Nhập theo quy cách/ })).toBeNull()
  })

  it('offers no pack entry when Kg converts to Gram by itself', () => {
    const plan = { po_unit: 'Kg', stock_unit: 'Gram', needs_factor: false, auto_factor: 1000, suggested_factor: null }
    renderDialog(bottles({ unit: 'Kg', unit_plan: plan, deliveries: [delivery({ po_unit: 'Kg', unit_plan: plan, remaining_qty: 5 })] }))
    expect(screen.queryByRole('button', { name: /Nhập theo quy cách/ })).toBeNull()
  })
})

// ── Plan 261216: Kho nhận là kho vật lý, ô Tình trạng thay nút Nhận vào kho lỗi ─────────────────────────────────────────

function sub(over: Partial<ReceivingWarehouse>): ReceivingWarehouse {
  return { id: 0, code: '', name: '', is_defect: false, parent_id: 50, parent_name: 'Dego Cần Thơ', uses_stock_ledger: true, ...over }
}

const SITE: ReceivingWarehouse = {
  id: 50,
  code: 'DCT',
  name: 'Dego Cần Thơ',
  is_defect: false,
  parent_id: 9,
  parent_name: '',
  uses_stock_ledger: true,
  is_site: true,
  sub_kind: 0,
  subs: [
    sub({ id: 52, code: 'DCT-BB', name: 'Bao bì', sub_kind: 1 }),
    sub({ id: 53, code: 'DCT-CK', name: 'Chờ kiểm', sub_kind: 2 }),
    sub({ id: 54, code: 'DCT-LOI', name: 'Lỗi', sub_kind: 3, is_defect: true }),
  ],
}

describe('ReceiptRecordDialog at a physical site', () => {
  const atSite = () => item({ warehouse_code: 'DCT-BB', deliveries: [delivery({ warehouse_code: 'DCT-BB', effective_warehouse_code: 'DCT-BB' })] })

  it('picks the site for a delivery that points at one of its subs, shows the target sub, and sends the condition', async () => {
    apiPost.mockResolvedValue({ delivery_id: 11, doc_id: 3, doc_no: 'PN00110', posted: true, warnings: [], sync_errors: [] })
    renderDialog(atSite(), vi.fn(), [SITE])
    expect(screen.getByRole('combobox', { name: 'Kho nhận' })).toHaveTextContent('Dego Cần Thơ')
    expect(screen.getByRole('combobox', { name: 'Tình trạng hàng' })).toHaveTextContent('Dùng được')
    //  Demo dev 21/12 (N3): ô Vào ngăn ghi *Dùng được* như mọi ngăn, không ghi tên kho.
    expect(screen.queryByText('Kho Dego Cần Thơ')).not.toBeInTheDocument()
    expect(screen.getAllByText('Dùng được').length).toBeGreaterThan(1)
    //  Ô Tình trạng thay nút cũ: kho vật lý không có nút *Nhận vào kho lỗi*.
    expect(screen.queryByRole('button', { name: /Nhận vào kho lỗi/ })).toBeNull()

    await userEvent.click(screen.getByRole('combobox', { name: 'Tình trạng hàng' }))
    await userEvent.click(await screen.findByRole('option', { name: 'Lỗi' }))
    expect(screen.getByText('Lỗi', { selector: '[data-slot="badge"]' })).toBeInTheDocument()

    await userEvent.click(screen.getByRole('button', { name: 'Xác nhận' }))
    await waitFor(() => expect(apiPost).toHaveBeenCalledTimes(1))
    expect(apiPost.mock.calls[0][1]).toMatchObject({ warehouse_code: 'DCT', condition: 2 })
  })

  it('blocks sending when the site has no sub for the chosen condition, with the reason at the field', async () => {
    const noDefect = { ...SITE, subs: SITE.subs?.filter((w) => w.sub_kind !== 3) }
    renderDialog(atSite(), vi.fn(), [noDefect])
    await userEvent.click(screen.getByRole('combobox', { name: 'Tình trạng hàng' }))
    await userEvent.click(await screen.findByRole('option', { name: 'Lỗi' }))
    expect(screen.getAllByText(/Dego Cần Thơ chưa có ngăn Lỗi/).length).toBeGreaterThan(0)
    await userEvent.click(screen.getByRole('button', { name: 'Xác nhận' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('chưa có ngăn Lỗi')
    expect(apiPost).not.toHaveBeenCalled()
  })

  //  bao-CR-810 rút gọn kho con: ô Tình trạng chỉ còn Dùng được và Lỗi.
  it('offers only Dùng được and Lỗi in the condition select', async () => {
    renderDialog(atSite(), vi.fn(), [SITE])
    await userEvent.click(screen.getByRole('combobox', { name: 'Tình trạng hàng' }))
    const options = (await screen.findAllByRole('option')).map((option) => option.textContent)
    expect(options).toEqual(['Dùng được', 'Lỗi'])
  })

  it('asks the factor by the ledger flag of the target sub, not by the old flag of the site', () => {
    const plan = { po_unit: 'Thùng', stock_unit: 'Cái', needs_factor: true, suggested_factor: null }
    //  Kho vật lý báo có sổ (một kho con bật sổ) nhưng kho con Dùng được duy nhất chưa bật sổ: không hỏi hệ số.
    const offLedger = { ...SITE, subs: [sub({ id: 52, code: 'DCT-BB', name: 'Bao bì', sub_kind: 1, uses_stock_ledger: false })] }
    renderDialog(item({ unit_plan: plan, deliveries: [delivery({ unit_plan: plan, effective_warehouse_code: 'DCT-BB' })] }), vi.fn(), [offLedger])
    expect(screen.queryByLabelText(/Hệ số quy đổi/)).toBeNull()
    expect(screen.getByText(/chưa dùng sổ kho sản xuất/)).toBeInTheDocument()
  })

  it('names every usable sub when the server will pick by product group', () => {
    const twoUsable = { ...SITE, subs: [sub({ id: 51, code: 'DCT-NL', name: 'Nguyên liệu', sub_kind: 1 }), ...(SITE.subs ?? [])] }
    renderDialog(atSite(), vi.fn(), [twoUsable])
    expect(screen.getByText('Máy chọn theo loại hàng: Nguyên liệu hoặc Bao bì')).toBeInTheDocument()
  })

  it('sends no condition for a legacy warehouse', async () => {
    apiPost.mockResolvedValue({ delivery_id: 11, doc_id: 3, doc_no: 'PN00111', posted: true, warnings: [], sync_errors: [] })
    renderDialog(item())
    expect(screen.queryByRole('combobox', { name: 'Tình trạng hàng' })).toBeNull()
    await userEvent.click(screen.getByRole('button', { name: 'Xác nhận' }))
    await waitFor(() => expect(apiPost).toHaveBeenCalledTimes(1))
    expect(apiPost.mock.calls[0][1]).not.toHaveProperty('condition')
  })
})

describe('ReceiptRecordDialog asking the server which sub (receipt-route)', () => {
  const ROUTE_URL = '/api/stock/receipt-route'
  const twoUsable = (): ReceivingWarehouse => ({
    ...SITE,
    subs: [sub({ id: 51, code: 'DCT-NL', name: 'Nguyên liệu', sub_kind: 1 }), ...(SITE.subs ?? [])],
  })
  const atSite = (over: Partial<ReceivingItem> = {}) =>
    item({ product_id: 7, warehouse_code: 'DCT-BB', deliveries: [delivery({ warehouse_code: 'DCT-BB', effective_warehouse_code: 'DCT-BB' })], ...over })
  const routeOf = (over: Record<string, unknown> = {}) => ({
    index: 0,
    product_id: 7,
    warehouse_id: 51,
    warehouse_code: 'DCT-NL',
    warehouse_name: 'Nguyên liệu',
    sub_kind: 1,
    uses_stock_ledger: true,
    error: '',
    ...over,
  })
  const routeCalls = () => apiPost.mock.calls.filter(([url]) => url === ROUTE_URL)

  beforeEach(() => {
    useAuthStore.setState({ user: { employee_id: 2, permissions: { stock_doc: { create: true } } } as unknown as AuthUser })
    return () => useAuthStore.setState({ user: null })
  })

  it('names the exact sub the server picked (no more A hoặc B), sending the site, the PO company and the condition', async () => {
    apiPost.mockImplementation((url: string) => Promise.resolve(url === ROUTE_URL ? [routeOf()] : {}))
    renderDialog(atSite(), vi.fn(), [twoUsable()], 3)
    expect(await screen.findByText('Nguyên liệu')).toBeInTheDocument()
    expect(screen.queryByText(/Máy chọn theo loại hàng/)).toBeNull()
    expect(routeCalls()[0]).toEqual([
      ROUTE_URL,
      { site_id: 50, company_id: 3, lines: [{ product_id: 7, condition: 1, owner_type: 1 }] },
      expect.anything(),
    ])

    await userEvent.click(screen.getByRole('combobox', { name: 'Tình trạng hàng' }))
    await userEvent.click(await screen.findByRole('option', { name: 'Lỗi' }))
    await waitFor(() => expect(routeCalls().at(-1)?.[1]).toMatchObject({ lines: [{ product_id: 7, condition: 2, owner_type: 1 }] }))
  })

  it('asks the factor by the ledger flag the server sent for the picked sub', async () => {
    const plan = { po_unit: 'Thùng', stock_unit: 'Cái', needs_factor: true, suggested_factor: null }
    apiPost.mockImplementation((url: string) => Promise.resolve(url === ROUTE_URL ? [routeOf({ uses_stock_ledger: false })] : {}))
    renderDialog(atSite({ unit_plan: plan, deliveries: [delivery({ unit_plan: plan, effective_warehouse_code: 'DCT-BB' })] }), vi.fn(), [twoUsable()])
    expect(await screen.findByText(/chưa dùng sổ kho sản xuất/)).toBeInTheDocument()
    expect(screen.queryByLabelText(/Hệ số quy đổi/)).toBeNull()
  })

  it('falls back to the guess and shows the 403 in red without blocking the record button', async () => {
    apiPost.mockImplementation((url: string) =>
      url === ROUTE_URL
        ? Promise.reject({ response: { status: 403, data: { success: false, error: { code: 'forbidden', message: 'Kho nhận không thuộc kho bạn được giao' } } } })
        : Promise.resolve({ delivery_id: 11, doc_id: 3, doc_no: 'PN00120', posted: true, warnings: [], sync_errors: [] }),
    )
    renderDialog(atSite(), vi.fn(), [twoUsable()])
    expect(await screen.findByText('Kho nhận không thuộc kho bạn được giao')).toBeInTheDocument()
    expect(screen.getByText('Máy chọn theo loại hàng: Nguyên liệu hoặc Bao bì')).toBeInTheDocument()
    await userEvent.click(screen.getByRole('button', { name: 'Xác nhận' }))
    await waitFor(() => expect(apiPost.mock.calls.some(([url]) => url !== ROUTE_URL)).toBe(true))
    expect(apiPost.mock.calls.find(([url]) => url !== ROUTE_URL)?.[1]).toMatchObject({ warehouse_code: 'DCT', condition: 1 })
  })

  it('does not ask for a product outside the catalogue, for a legacy warehouse, or without stock_doc.create', () => {
    renderDialog(atSite({ product_id: null }), vi.fn(), [twoUsable()])
    expect(screen.getByText('Máy chọn theo loại hàng: Nguyên liệu hoặc Bao bì')).toBeInTheDocument()
    renderDialog(item({ product_id: 7 }))
    useAuthStore.setState({ user: { employee_id: 2, permissions: {} } as unknown as AuthUser })
    renderDialog(atSite(), vi.fn(), [twoUsable()])
    expect(routeCalls()).toHaveLength(0)
  })
})
