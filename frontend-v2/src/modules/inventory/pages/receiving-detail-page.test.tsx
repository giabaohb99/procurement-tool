import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { toast } from 'sonner'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { ConfirmDialogHost } from '@/shared/ui/confirm-dialog'

import type { ReceivingDelivery, ReceivingPoDetail } from '../types/receiving'
import { ReceivingDetailPage } from './receiving-detail-page'

const apiGet = vi.fn()
const apiPost = vi.fn()
const apiPatch = vi.fn()
const apiDelete = vi.fn()
let granted = new Set<string>()

vi.mock('@/core/api', () => ({
  apiGet: (...args: unknown[]) => apiGet(...args),
  apiPost: (...args: unknown[]) => apiPost(...args),
  apiPatch: (...args: unknown[]) => apiPatch(...args),
  apiDelete: (...args: unknown[]) => apiDelete(...args),
  extractErrorMessage: () => 'lỗi',
  httpClient: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), delete: vi.fn() },
}))
vi.mock('@/core/authorization/use-permission', () => ({
  usePermission: () => ({
    can: (entity: string, action: string) => granted.has(`${entity}.${action}`),
    canAccess: () => true,
  }),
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
    carrier_name: 'Xe nhà cung cấp',
    ship_qty: 100,
    po_unit: 'Thùng',
    unit_plan: { po_unit: 'Thùng', stock_unit: 'Thùng', needs_factor: false, suggested_factor: null },
    promised_date: '2026-12-10',
    received_qty: 60,
    received_date: '2026-12-10',
    qc_result: 'Đạt',
    receipt_count: 1,
    last_receipt_date: '2026-12-10',
    receipts: [
      {
        doc_id: 301,
        doc_no: 'PN00101',
        doc_date: '2026-12-10',
        status: 2,
        qty: 60,
        warehouse_code: 'GCBD',
        warehouse_name: 'GC Bình Dương',
        is_defect: false,
        source: 2,
        source_label: 'Kho',
        kind: 'NHAP_MUA',
        created_by_name: 'Thủ kho A',
        can_cancel: true,
      },
    ],
    po_received_qty: 70,
    stock_qty: 60,
    pending_qty: 10,
    before_ledger_qty: 0,
    skipped_qty: 0,
    pending: [
      { id: 900, direction: 1, cause: 1, qty_delta: 10, warehouse_code: 'GCBD', error: 'Chưa có hệ số thùng sang cái', stock_doc_id: null },
    ],
    is_mismatch: false,
    can_write: true,
    write_reasons: [],
    can_delete: false,
    ...over,
  }
}

function detail(over: Partial<ReceivingPoDetail> = {}): ReceivingPoDetail {
  return {
    id: 45,
    code: 'PO00045',
    misa_code: 'DH-778',
    supplier_name: 'Công ty Bao bì Phương Nam',
    company_name: 'Dego Organic',
    order_date: '2026-12-01',
    nspt: 'Nguyễn Văn B',
    status: 'approved',
    can_write: true,
    write_reasons: [],
    show_retry: true,
    items: [
      {
        id: 7,
        product_code: 'VT001',
        product_name: 'Hộp giấy 500g',
        spec: '20x10x5',
        brand_name: 'Dùng chung',
        unit: 'Thùng',
        warehouse_code: 'GCBD',
        qty_order: 100,
        qty_received: 70,
        qty_remaining: 30,
        progress_label: 'Đã đặt hàng',
        is_not_ordered: false,
        can_write: true,
        write_reasons: [],
        unit_plan: { po_unit: 'Thùng', stock_unit: 'Thùng', needs_factor: false, suggested_factor: null },
        deliveries: [delivery()],
      },
    ],
    my_warehouses: [{ id: 2, code: 'GCBD', name: 'GC Bình Dương', is_defect: false, parent_id: 9, uses_stock_ledger: true }],
    ...over,
  }
}

const FILTER_OPTIONS = {
  my_warehouses: [],
  //  Kho chưa bật sổ không nằm trong kho chọn được của đơn: màn phải tra được nó ở đây.
  warehouses: [{ id: 5, code: 'KHOHN', name: 'Kho Hà Nội', is_defect: false, parent_id: null, uses_stock_ledger: false }],
  companies: [],
  brands: [],
}

function renderPage(data: ReceivingPoDetail = detail()) {
  apiGet.mockImplementation((url: string) => {
    if (url === '/api/goods-receipt/purchase-orders/45') return Promise.resolve(data)
    if (url === '/api/goods-receipt/filter-options') return Promise.resolve(FILTER_OPTIONS)
    return Promise.resolve({ items: [], total: 0 })
  })
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false }, mutations: { retry: false } } })
  return render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={['/inventory/receiving/45']}>
        <Routes>
          <Route path="/inventory/receiving/:poId" element={<ReceivingDetailPage />} />
        </Routes>
      </MemoryRouter>
      <ConfirmDialogHost />
    </QueryClientProvider>,
  )
}

async function openDeliveryRow() {
  await userEvent.click(await screen.findByRole('button', { name: 'Mở lần nhận của lần giao 1' }))
}

beforeEach(() => {
  apiGet.mockReset()
  apiPost.mockReset()
  apiPatch.mockReset()
  apiDelete.mockReset()
  granted = new Set(['goods_receipt.read', 'goods_receipt.write'])
})

describe('ReceivingDetailPage', () => {
  it('shows the order header, the line quantities and each delivery with its reconcile figures', async () => {
    renderPage()
    expect(await screen.findByText('Nhận hàng PO00045')).toBeInTheDocument()
    expect(screen.getByText('Công ty Bao bì Phương Nam')).toBeInTheDocument()
    expect(screen.getByText('Nguyễn Văn B')).toBeInTheDocument()
    const line = screen.getByRole('region', { name: 'Dòng hàng VT001' })
    expect(within(line).getByText('Hộp giấy 500g')).toBeInTheDocument()
    expect(within(line).getByText('Kế hoạch')).toBeInTheDocument()
    expect(within(line).getByText('Sổ kho 60')).toBeInTheDocument()
    expect(within(line).getByText('Chờ ghi 10')).toBeInTheDocument()
  })

  it('never shows a price: no money header, no money text', async () => {
    renderPage()
    await screen.findByText('Nhận hàng PO00045')
    await openDeliveryRow()
    const headers = screen.getAllByRole('columnheader').map((cell) => cell.textContent ?? '')
    expect(headers.some((text) => /giá|tiền|thuế/i.test(text))).toBe(false)
    expect(screen.queryByText(/đơn giá|thành tiền|tỷ giá/i)).toBeNull()
  })

  it('lists receipts under a delivery and lets the keeper cancel one with a mandatory reason', async () => {
    apiPost.mockResolvedValue({ doc_id: 301, reversal_no: 'PN00102' })
    renderPage()
    await openDeliveryRow()
    expect(screen.getByText('PN00101')).toBeInTheDocument()
    await userEvent.click(screen.getByRole('button', { name: 'Hủy lần nhận' }))
    const dialog = await screen.findByRole('dialog')
    const confirm = within(dialog).getByRole('button', { name: 'Hủy lần nhận' })
    //  Nút đóng hộp không được mang chữ Hủy, kẻo đứng cạnh nút Hủy lần nhận là bấm nhầm.
    expect(within(dialog).getByRole('button', { name: 'Đóng' })).toBeInTheDocument()
    expect(within(dialog).queryByRole('button', { name: 'Hủy' })).not.toBeInTheDocument()
    expect(confirm).toBeDisabled()
    await userEvent.type(within(dialog).getByLabelText('Lý do hủy'), '   ')
    expect(confirm).toBeDisabled()
    await userEvent.type(within(dialog).getByLabelText('Lý do hủy'), 'Ghi nhầm kho')
    await userEvent.click(confirm)
    await waitFor(() =>
      expect(apiPost).toHaveBeenCalledWith('/api/goods-receipt/receipts/301/cancel', { reason: 'Ghi nhầm kho' }),
    )
  })

  it('shows what the server warns about after a receipt is cancelled (V5)', async () => {
    const note = 'SN-1 đã đi tiếp bằng PX00035, sổ seri giữ chỗ mới'
    apiPost.mockResolvedValue({ doc_id: 301, reversal_no: 'PN00102', warnings: [note] })
    renderPage()
    await openDeliveryRow()
    await userEvent.click(screen.getByRole('button', { name: 'Hủy lần nhận' }))
    const dialog = await screen.findByRole('dialog')
    await userEvent.type(within(dialog).getByLabelText('Lý do hủy'), 'Ghi nhầm kho')
    await userEvent.click(within(dialog).getByRole('button', { name: 'Hủy lần nhận' }))
    await waitFor(() => expect(toast.warning).toHaveBeenCalledWith(note, expect.anything()))
    expect(toast.success).toHaveBeenCalledWith('Đã hủy lần nhận')
  })

  it('hides the Skip button on pending rows from someone without stock_doc.approve', async () => {
    renderPage()
    await openDeliveryRow()
    expect(screen.getByText('Chưa có hệ số thùng sang cái')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Bỏ qua' })).toBeNull()
  })

  it('lets someone with stock_doc.approve skip a pending row, only with a reason', async () => {
    granted.add('stock_doc.approve')
    apiPost.mockResolvedValue({ id: 900, state: 3 })
    renderPage()
    await openDeliveryRow()
    await userEvent.click(screen.getByRole('button', { name: 'Bỏ qua' }))
    const dialog = await screen.findByRole('dialog')
    expect(within(dialog).getByRole('button', { name: 'Bỏ qua' })).toBeDisabled()
    await userEvent.type(within(dialog).getByLabelText('Lý do bỏ qua'), 'Đã lập phiếu tay')
    await userEvent.click(within(dialog).getByRole('button', { name: 'Bỏ qua' }))
    await waitFor(() =>
      expect(apiPost).toHaveBeenCalledWith('/api/goods-receipt/receipt-deltas/900/skip', { reason: 'Đã lập phiếu tay' }),
    )
  })

  it('offers Retry stock sync when the order has leftovers, and calls it once', async () => {
    apiPost.mockResolvedValue({ posted_drafts: 1, errors: [], pending_count: 0 })
    renderPage()
    const retry = await screen.findByRole('button', { name: 'Thử ghi lại sổ kho' })
    await userEvent.click(retry)
    await waitFor(() => expect(apiPost).toHaveBeenCalledWith('/api/goods-receipt/purchase-orders/45/stock-sync'))
    expect(apiPost).toHaveBeenCalledTimes(1)
  })

  it('has no Retry button when nothing is pending', async () => {
    renderPage(detail({ show_retry: false }))
    await screen.findByText('Nhận hàng PO00045')
    expect(screen.queryByRole('button', { name: 'Thử ghi lại sổ kho' })).toBeNull()
  })

  it('disables Record receipt and says why on a line the user cannot write', async () => {
    const data = detail()
    data.items[0] = { ...data.items[0], can_write: false, write_reasons: ['Dòng đã hoàn thành'] }
    renderPage(data)
    expect(await screen.findByRole('button', { name: 'Ghi lần nhận' })).toBeDisabled()
    expect(screen.getByText('Dòng đã hoàn thành')).toBeInTheDocument()
  })

  it('opens the receipt dialog from the line', async () => {
    renderPage()
    await userEvent.click(await screen.findByRole('button', { name: 'Ghi lần nhận' }))
    expect(await screen.findByRole('dialog', { name: 'Ghi lần nhận' })).toBeInTheDocument()
  })

  it('edits only the QC result on a delivery whose warehouse posts to the stock ledger', async () => {
    apiPatch.mockResolvedValue({ delivery_id: 11, warnings: [] })
    renderPage()
    await userEvent.click(await screen.findByRole('button', { name: 'Sửa kiểm lúc giao lần giao 1' }))
    const dialog = await screen.findByRole('dialog')
    expect(within(dialog).queryByLabelText(/Số nhận/)).toBeNull()
    await userEvent.click(within(dialog).getByRole('button', { name: 'Lỗi' }))
    await userEvent.click(within(dialog).getByRole('button', { name: 'Lưu' }))
    await waitFor(() =>
      expect(apiPatch).toHaveBeenCalledWith('/api/goods-receipt/deliveries/11', {
        qc_result: 'Lỗi',
        base: { qc_result: 'Đạt' },
      }),
    )
  })

  it('lets the keeper fix received quantity and date on a warehouse without ledger, sending the original as base', async () => {
    apiPatch.mockResolvedValue({ delivery_id: 11, warnings: [] })
    const data = detail()
    data.items[0] = {
      ...data.items[0],
      deliveries: [delivery({ warehouse_code: 'KHOHN', effective_warehouse_code: 'KHOHN', receipts: [], pending: [] })],
    }
    renderPage(data)
    await userEvent.click(await screen.findByRole('button', { name: 'Sửa kiểm lúc giao lần giao 1' }))
    const dialog = await screen.findByRole('dialog', { name: 'Sửa lần giao 1' })
    const qty = within(dialog).getByLabelText(/Số nhận/)
    await userEvent.clear(qty)
    await userEvent.type(qty, '55')
    await userEvent.tab()
    await userEvent.click(within(dialog).getByRole('button', { name: 'Lưu' }))
    await waitFor(() => expect(apiPatch).toHaveBeenCalledTimes(1))
    expect(apiPatch.mock.calls[0][1]).toEqual({
      received_qty: 55,
      base: { qc_result: 'Đạt', received_qty: 60, received_date: '2026-12-10' },
    })
  })

  it('says why a delivery is locked instead of silently dropping its buttons', async () => {
    const data = detail()
    data.items[0] = {
      ...data.items[0],
      deliveries: [delivery({ can_write: false, write_reasons: ['Lần giao thuộc kho khác'] })],
    }
    renderPage(data)
    const line = await screen.findByRole('region', { name: 'Dòng hàng VT001' })
    expect(within(line).getByText('Lần giao thuộc kho khác')).toBeInTheDocument()
    expect(within(line).queryByRole('button', { name: 'Sửa kiểm lúc giao lần giao 1' })).toBeNull()
    expect(within(line).queryByRole('button', { name: 'Ghi lần nhận cho lần giao 1' })).toBeNull()
  })

  it('deletes an unplanned delivery from the opened row, after the shared confirm, on the same route', async () => {
    apiDelete.mockResolvedValue(null)
    const data = detail()
    data.items[0] = {
      ...data.items[0],
      deliveries: [delivery({ created_source: 2, created_source_label: 'Kho', receipts: [], pending: [], can_delete: true })],
    }
    renderPage(data)
    expect(await screen.findByRole('region', { name: 'Dòng hàng VT001' })).toBeInTheDocument()
    expect(screen.queryByRole('columnheader', { name: /Thao tác/ })).toBeNull()
    await openDeliveryRow()
    await userEvent.click(screen.getByRole('button', { name: 'Xóa lần nhận ngoài kế hoạch 1' }))
    await userEvent.click(within(await screen.findByRole('alertdialog')).getByRole('button', { name: 'Xóa' }))
    await waitFor(() => expect(apiDelete).toHaveBeenCalledWith('/api/goods-receipt/deliveries/11'))
    expect(apiDelete).toHaveBeenCalledTimes(1)
  })

  it('shows a not-found state for an order outside my warehouses', async () => {
    apiGet.mockRejectedValue({ response: { status: 404 } })
    const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } })
    render(
      <QueryClientProvider client={queryClient}>
        <MemoryRouter initialEntries={['/inventory/receiving/46']}>
          <Routes>
            <Route path="/inventory/receiving/:poId" element={<ReceivingDetailPage />} />
          </Routes>
        </MemoryRouter>
      </QueryClientProvider>,
    )
    expect(await screen.findByText('Không mở được đơn')).toBeInTheDocument()
  })

  it('rejects a non-numeric id without calling the API', async () => {
    const queryClient = new QueryClient()
    render(
      <QueryClientProvider client={queryClient}>
        <MemoryRouter initialEntries={['/inventory/receiving/abc']}>
          <Routes>
            <Route path="/inventory/receiving/:poId" element={<ReceivingDetailPage />} />
          </Routes>
        </MemoryRouter>
      </QueryClientProvider>,
    )
    expect(await screen.findByText('Đường dẫn không hợp lệ')).toBeInTheDocument()
    expect(apiGet).not.toHaveBeenCalled()
  })
})

//  Máy chủ 9961460a3: dòng chờ thiếu quy cách (`needs_pack`) có nút *Chọn quy cách*; gợi ý lấy từ `GET /api/stock/pack-factors`.
describe('ReceivingDetailPage, Chọn quy cách on a pending row', () => {
  const packPlan = { po_unit: 'Thùng', po_unit_id: 3, stock_unit: 'Cái', needs_factor: true, suggested_factor: null }
  function packDetail(deliveryOver: Partial<ReceivingDelivery> = {}): ReceivingPoDetail {
    const base = detail()
    const pendingRow = { ...delivery().pending[0], needs_pack: true }
    return {
      ...base,
      items: [
        {
          ...base.items[0],
          product_id: 6356,
          unit_plan: packPlan,
          deliveries: [delivery({ unit_plan: packPlan, pending: [pendingRow], ...deliveryOver })],
        },
      ],
    }
  }
  function renderWithFactors(data: ReceivingPoDetail) {
    renderPage(data)
    const detailMock = apiGet.getMockImplementation()
    apiGet.mockImplementation((url: string, config?: unknown) => {
      if (url === '/api/stock/pack-factors') {
        return Promise.resolve({
          stock_unit: { id: 1, name: 'Cái', category: 1 },
          units: [],
          items: [
            { factor: 24, source: 'product', used_count: 3 },
            { factor: 12, source: 'supplier_other', supplier_name: 'Nhà cung cấp B' },
          ],
          selected_factor: 24,
        })
      }
      return detailMock ? detailMock(url, config) : Promise.resolve({ items: [], total: 0 })
    })
  }

  it('asks the server for suggestions, prefills the supplier factor and sends it once on a double click', async () => {
    let resolve: (value: unknown) => void = () => {}
    apiPost.mockReturnValue(new Promise((r) => (resolve = r)))
    renderWithFactors(packDetail())
    await openDeliveryRow()
    await userEvent.click(screen.getByRole('button', { name: 'Chọn quy cách' }))
    const dialog = await screen.findByRole('dialog')
    expect(await within(dialog).findByRole('button', { name: /1 Thùng = 24 Cái/ })).toHaveAttribute('aria-pressed', 'true')
    expect(within(dialog).getByText('lần trước của nhà cung cấp này')).toBeInTheDocument()
    expect(within(dialog).getByText('của Nhà cung cấp B')).toBeInTheDocument()
    expect(apiGet).toHaveBeenCalledWith('/api/stock/pack-factors', expect.objectContaining({ params: { product_id: 6356, unit_id: 3, po_item_id: 7 } }))
    await userEvent.dblClick(within(dialog).getByRole('button', { name: 'Ghi vào sổ kho' }))
    expect(apiPost).toHaveBeenCalledTimes(1)
    expect(apiPost).toHaveBeenCalledWith('/api/goods-receipt/receipt-deltas/900/pack', { entry_factor: 24 })
    resolve({ doc_id: 120, pending_count: 0, errors: [] })
    await waitFor(() => expect(toast.success).toHaveBeenCalledWith('Đã ghi vào sổ kho'))
  })

  it('takes another supplier factor only when the keeper picks it, and warns when the stock book still refuses', async () => {
    apiPost.mockResolvedValue({ doc_id: null, pending_count: 1, errors: ['Kho chưa bật sổ'] })
    renderWithFactors(packDetail())
    await openDeliveryRow()
    await userEvent.click(screen.getByRole('button', { name: 'Chọn quy cách' }))
    const dialog = await screen.findByRole('dialog')
    await userEvent.click(await within(dialog).findByRole('button', { name: /1 Thùng = 12 Cái/ }))
    await userEvent.click(within(dialog).getByRole('button', { name: 'Ghi vào sổ kho' }))
    await waitFor(() => expect(apiPost).toHaveBeenCalledWith('/api/goods-receipt/receipt-deltas/900/pack', { entry_factor: 12 }))
    await waitFor(() => expect(toast.warning).toHaveBeenCalledWith('Chưa ghi được vào sổ kho: Kho chưa bật sổ'))
  })

  it('offers no button when the row does not need a pack size or the delivery is locked', async () => {
    const plain = packDetail()
    plain.items[0].deliveries[0].pending[0].needs_pack = false
    renderPage(plain)
    await openDeliveryRow()
    expect(screen.queryByRole('button', { name: 'Chọn quy cách' })).toBeNull()
  })

  it('offers no button on a delivery the user cannot write', async () => {
    renderPage(packDetail({ can_write: false, write_reasons: ['Đơn đã khóa'] }))
    await openDeliveryRow()
    expect(screen.queryByRole('button', { name: 'Chọn quy cách' })).toBeNull()
  })
})
