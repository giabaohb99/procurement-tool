import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import type { ReceivingItem, ReceivingReceipt } from '../types/receiving'
import { ReceiptCorrectDialog } from './receipt-correct-dialog'

const apiPost = vi.fn()
const apiGet = vi.fn()

vi.mock('@/core/api', () => ({
  apiGet: (...args: unknown[]) => apiGet(...args),
  apiPost: (...args: unknown[]) => apiPost(...args),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
  extractErrorMessage: () => 'lỗi',
  httpClient: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), delete: vi.fn() },
}))
vi.mock('sonner', () => ({ toast: { success: vi.fn(), warning: vi.fn(), error: vi.fn() } }))

/** Hộp *Sửa số nhận* (A1 19/12, PO00385): chỉ nhập số mới và lý do; máy chủ hủy lần cũ rồi ghi lần mới. */
function receipt(over: Partial<ReceivingReceipt> = {}): ReceivingReceipt {
  return {
    doc_id: 20,
    doc_no: 'PN00020',
    doc_date: '2026-12-18',
    status: 2,
    qty: 60,
    warehouse_code: 'GCBD',
    warehouse_name: 'Kho GCBD',
    is_defect: false,
    source: 2,
    source_label: 'Thủ kho ghi',
    kind: 'NHAP_MUA',
    created_by_name: 'Thủ kho A',
    can_cancel: true,
    ...over,
  }
}

function renderDialog(target: ReceivingReceipt = receipt(), unit = 'Kiện', item?: ReceivingItem) {
  const onOpenChange = vi.fn()
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false }, mutations: { retry: false } } })
  render(
    <QueryClientProvider client={queryClient}>
      <ReceiptCorrectDialog open onOpenChange={onOpenChange} receipt={target} unit={unit} item={item} />
    </QueryClientProvider>,
  )
  return onOpenChange
}

beforeEach(() => {
  apiPost.mockReset()
  apiGet.mockReset()
  apiGet.mockImplementation((url: string, config?: { params?: { unit_id?: number } }) =>
    Promise.resolve(
      url === '/api/stock/pack-factors'
        ? {
            stock_unit: 'Chai',
            units: [{ id: 3, name: 'Thùng', category: 6, auto_factor: null }],
            items: config?.params?.unit_id === 3 ? [{ factor: 24, source: 'product' }] : [],
            selected_factor: config?.params?.unit_id === 3 ? 24 : null,
          }
        : [],
    ),
  )
})

//  N5 (quy đổi đơn vị đợt 2): lần nhận theo quy cách sửa được số kiện, quy cách và số vào kho.
describe('ReceiptCorrectDialog for a receipt entered by pack', () => {
  const plan = { po_unit: 'Chai', stock_unit: 'Chai', needs_factor: false, suggested_factor: null }
  const bottles = { id: 7, product_id: 7, unit: 'Chai', unit_plan: plan, deliveries: [] } as unknown as ReceivingItem
  const packed = receipt({ qty: 238, entry_unit_name: 'Thùng', entry_qty: 10, entry_factor: 24, stock_unit: 'Chai', stock_qty: 238, pack_diff_qty: -2 })
  const OK = { doc_id: 30, doc_no: 'PN00030', posted: true, warnings: [], sync_errors: [], delivery_id: 11 }

  it('opens with the old cartons, pack size and hand-fixed stock, and sends the whole set', async () => {
    const user = userEvent.setup()
    apiPost.mockResolvedValue(OK)
    renderDialog(packed, 'Chai', bottles)
    expect(screen.getByLabelText('Số kiện hàng')).toHaveValue('10')
    await waitFor(() => expect(screen.getByLabelText(/^Số vào kho/)).toHaveValue('238'))
    const stock = screen.getByLabelText(/^Số vào kho/)
    await user.clear(stock)
    await user.type(stock, '239')
    await user.type(screen.getByLabelText('Lý do sửa'), 'đếm lại')
    await user.click(screen.getByRole('button', { name: 'Sửa số nhận' }))
    await waitFor(() => expect(apiPost).toHaveBeenCalledTimes(1))
    expect(apiPost.mock.calls[0][1]).toMatchObject({
      qty: 239,
      entry_unit_id: 3,
      entry_qty: 10,
      entry_factor: 24,
      stock_qty: 239,
      qty_overridden: true,
      reason: 'đếm lại',
    })
  })

  it('drops the pack size when going back to the straight box, sending entry_unit_id null', async () => {
    const user = userEvent.setup()
    apiPost.mockResolvedValue(OK)
    renderDialog(packed, 'Chai', bottles)
    await waitFor(() => expect(screen.getByLabelText(/^Số vào kho/)).toHaveValue('238'))
    await user.click(screen.getByRole('button', { name: 'Nhập thẳng số Chai' }))
    expect(screen.getByLabelText('Số nhận mới (Chai)')).toHaveValue('238')
    await user.type(screen.getByLabelText('Lý do sửa'), 'bỏ quy cách')
    await user.click(screen.getByRole('button', { name: 'Sửa số nhận' }))
    await waitFor(() => expect(apiPost).toHaveBeenCalledTimes(1))
    expect(apiPost.mock.calls[0][1]).toEqual({ qty: 238, reason: 'bỏ quy cách', entry_unit_id: null })
  })

  //  Soát A1 23/12: đơn Chai đếm 10 Thùng chia hai lô; không gửi đơn vị đếm thì máy ghi lại kiểu nhập thẳng, mất quy cách.
  it('keeps the pack size of a multi-lot receipt on a stock-unit order, lots in the stock unit', async () => {
    const user = userEvent.setup()
    apiPost.mockResolvedValue(OK)
    const lots = [
      { line_id: 101, lot_id: 9, lot_no: 'L01', mfg_date: '2026-12-01', exp_date: null, qty: 100, stock_qty: 100 },
      { line_id: 102, lot_id: 10, lot_no: 'L02', mfg_date: '2026-12-01', exp_date: null, qty: 138, stock_qty: 138 },
    ]
    renderDialog({ ...packed, lots }, 'Chai', bottles)
    expect(screen.getByText(/Số mới từng lô \(Chai\)/)).toBeInTheDocument()
    expect(screen.getByLabelText('Số Thùng')).toHaveValue('10')
    const second = screen.getByLabelText(/Lô L02/)
    await user.clear(second)
    await user.type(second, '139')
    await user.type(screen.getByLabelText('Lý do sửa'), 'đếm lại')
    await waitFor(() => expect(apiGet).toHaveBeenCalledWith('/api/stock/pack-factors', expect.anything()))
    await user.click(screen.getByRole('button', { name: 'Sửa số nhận' }))
    await waitFor(() => expect(apiPost).toHaveBeenCalledTimes(1))
    expect(apiPost.mock.calls[0][1]).toEqual({
      lots: [{ line_id: 102, qty: 139 }],
      reason: 'đếm lại',
      entry_unit_id: 3,
      entry_qty: 10,
      entry_factor: 24,
      stock_qty: 239,
    })
  })

  //  Rà lượt 2 N2-1: đơn Thùng chia hai lô. Ô lô theo Chai (đếm được), không theo 5,798 Thùng; đơn ghi số Thùng nguyên.
  describe('on a carton order', () => {
    const cartonPlan = { po_unit: 'Thùng', stock_unit: 'Chai', needs_factor: true, suggested_factor: 24 }
    const cartons = { ...bottles, unit: 'Thùng', unit_plan: cartonPlan } as ReceivingItem
    const lots = [
      { line_id: 101, lot_id: 9, lot_no: 'L01', mfg_date: null, exp_date: null, qty: 4.202, stock_qty: 100 },
      { line_id: 102, lot_id: 10, lot_no: 'L02', mfg_date: null, exp_date: null, qty: 5.798, stock_qty: 138 },
    ]

    it('edits the lots in the stock unit and sends whole cartons with the pack size', async () => {
      const user = userEvent.setup()
      apiPost.mockResolvedValue(OK)
      renderDialog({ ...packed, qty: 10, lots }, 'Thùng', cartons)
      expect(screen.getByText(/Số mới từng lô \(Chai\)/)).toBeInTheDocument()
      const second = screen.getByLabelText(/Lô L02/)
      expect(second).toHaveValue('138')
      expect(screen.getByText(/Tổng vào kho mới 238 Chai/)).toBeInTheDocument()
      await user.clear(second)
      await user.type(second, '137')
      await user.type(screen.getByLabelText('Lý do sửa'), 'đếm lại')
      await waitFor(() => expect(apiGet).toHaveBeenCalledWith('/api/stock/pack-factors', expect.anything()))
      await user.click(screen.getByRole('button', { name: 'Sửa số nhận' }))
      await waitFor(() => expect(apiPost).toHaveBeenCalledTimes(1))
      expect(apiPost.mock.calls[0][1]).toEqual({
        lots: [{ line_id: 102, qty: 137 }],
        reason: 'đếm lại',
        entry_unit_id: 3,
        entry_qty: 10,
        entry_factor: 24,
        stock_qty: 237,
      })
    })

    it('lets the carton count change too (one carton sent back) and shows the gap in the warning colour', async () => {
      const user = userEvent.setup()
      apiPost.mockResolvedValue(OK)
      renderDialog({ ...packed, qty: 10, lots }, 'Thùng', cartons)
      const count = screen.getByLabelText('Số Thùng')
      await user.clear(count)
      await user.type(count, '9')
      const second = screen.getByLabelText(/Lô L02/)
      await user.clear(second)
      await user.type(second, '114')
      expect(screen.getByText('Thiếu 2 Chai so với 9 Thùng × 24 = 216')).toHaveClass('text-warning')
      await user.type(screen.getByLabelText('Lý do sửa'), 'trả 1 thùng')
      await waitFor(() => expect(apiGet).toHaveBeenCalledWith('/api/stock/pack-factors', expect.anything()))
      await user.click(screen.getByRole('button', { name: 'Sửa số nhận' }))
      await waitFor(() => expect(apiPost).toHaveBeenCalledTimes(1))
      expect(apiPost.mock.calls[0][1]).toMatchObject({ entry_qty: 9, stock_qty: 214, lots: [{ line_id: 102, qty: 114 }] })
    })

    it('works out each lot in the stock unit when an older server sends lots only in cartons', () => {
      const old = lots.map((part) => ({ ...part, stock_qty: undefined }))
      renderDialog({ ...packed, qty: 10, lots: old }, 'Thùng', cartons)
      expect(screen.getByLabelText(/Lô L01/)).toHaveValue('100')
      expect(screen.getByLabelText(/Lô L02/)).toHaveValue('138')
    })

    it('blocks saving when neither a lot nor the carton count changed', async () => {
      const user = userEvent.setup()
      renderDialog({ ...packed, qty: 10, lots }, 'Thùng', cartons)
      await user.type(screen.getByLabelText('Lý do sửa'), 'x')
      await user.click(screen.getByRole('button', { name: 'Sửa số nhận' }))
      expect(await screen.findByRole('alert')).toHaveTextContent('Số mới bằng số đang ghi')
      expect(apiPost).not.toHaveBeenCalled()
    })
  })

  it('blocks resending the same pack numbers', async () => {
    const user = userEvent.setup()
    renderDialog(packed, 'Chai', bottles)
    await waitFor(() => expect(screen.getByLabelText(/^Số vào kho/)).toHaveValue('238'))
    await user.type(screen.getByLabelText('Lý do sửa'), 'x')
    await user.click(screen.getByRole('button', { name: 'Sửa số nhận' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('Số mới bằng số đang ghi')
    expect(apiPost).not.toHaveBeenCalled()
  })
})

describe('ReceiptCorrectDialog', () => {
  it('sends the new quantity and reason once, even on a double click, then closes', async () => {
    const user = userEvent.setup()
    let resolve: (value: unknown) => void = () => {}
    apiPost.mockReturnValue(new Promise((r) => (resolve = r)))
    const onOpenChange = renderDialog()
    const input = screen.getByLabelText('Số nhận mới (Kiện)')
    await user.clear(input)
    await user.type(input, '45')
    await user.type(screen.getByLabelText('Lý do sửa'), 'đếm lại')
    const button = screen.getByRole('button', { name: 'Sửa số nhận' })
    await user.dblClick(button)
    expect(apiPost).toHaveBeenCalledTimes(1)
    expect(apiPost).toHaveBeenCalledWith('/api/goods-receipt/receipts/20/correct', { qty: 45, reason: 'đếm lại' })
    resolve({ doc_id: 30, doc_no: 'PN00030', posted: true, warnings: [], sync_errors: [], delivery_id: 11 })
    await waitFor(() => expect(onOpenChange).toHaveBeenCalledWith(false))
  })

  it('blocks an unchanged quantity or a missing reason without calling the server', async () => {
    const user = userEvent.setup()
    renderDialog()
    await user.click(screen.getByRole('button', { name: 'Sửa số nhận' }))
    const alert = await screen.findByRole('alert')
    expect(alert).toHaveTextContent('Số mới bằng số đang ghi')
    expect(alert).toHaveTextContent('Phải ghi lý do sửa')
    expect(apiPost).not.toHaveBeenCalled()
  })

  //  Thiết kế 08 mục 5: phiếu nhiều lô là một lần nhận; sửa số từng lô, 0 là bỏ lô đó.
  it('edits a multi-lot receipt lot by lot and sends only the changed lines', async () => {
    const user = userEvent.setup()
    apiPost.mockResolvedValue({ doc_id: 30, doc_no: 'PN00030', posted: true, warnings: [], sync_errors: [], delivery_id: 11 })
    const lots = [
      { line_id: 101, lot_id: 9, lot_no: 'L01', mfg_date: '2026-12-01', exp_date: null, qty: 40 },
      { line_id: 102, lot_id: null, lot_no: '', mfg_date: null, exp_date: null, qty: 20 },
    ]
    renderDialog(receipt({ lots }))
    expect(screen.queryByLabelText('Số nhận mới (Kiện)')).toBeNull()
    const first = screen.getByLabelText(/Lô L01 · NSX 01\/12\/2026/)
    await user.clear(first)
    await user.type(first, '35')
    const rest = screen.getByLabelText(/Không lô/)
    await user.clear(rest)
    await user.type(rest, '0')
    expect(screen.getByText(/Tổng mới 35 Kiện/)).toBeInTheDocument()
    await user.type(screen.getByLabelText('Lý do sửa'), 'đếm lại')
    await user.click(screen.getByRole('button', { name: 'Sửa số nhận' }))
    expect(apiPost).toHaveBeenCalledWith('/api/goods-receipt/receipts/20/correct', {
      lots: [
        { line_id: 101, qty: 35 },
        { line_id: 102, qty: 0 },
      ],
      reason: 'đếm lại',
    })
  })

  it('refuses to zero every lot: that is Hủy lần nhận', async () => {
    const user = userEvent.setup()
    const lots = [
      { line_id: 101, lot_id: 9, lot_no: 'L01', mfg_date: null, exp_date: null, qty: 40 },
      { line_id: 102, lot_id: 8, lot_no: 'L02', mfg_date: null, exp_date: null, qty: 20 },
    ]
    renderDialog(receipt({ lots }))
    for (const label of [/^Lô L01/, /^Lô L02/]) {
      const input = screen.getByLabelText(label)
      await user.clear(input)
      await user.type(input, '0')
    }
    await user.type(screen.getByLabelText('Lý do sửa'), 'nhầm')
    await user.click(screen.getByRole('button', { name: 'Sửa số nhận' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('muốn bỏ cả lần nhận thì bấm Hủy lần nhận')
    expect(apiPost).not.toHaveBeenCalled()
  })

  it('names the lot of a single-lot receipt and still sends one quantity', () => {
    const lots = [{ line_id: 101, lot_id: 9, lot_no: 'L01', mfg_date: null, exp_date: null, qty: 60 }]
    renderDialog(receipt({ lots }))
    expect(screen.getByText(/Đang ghi 60 Kiện, Lô L01\./)).toBeInTheDocument()
    expect(screen.getByLabelText('Số nhận mới (Kiện)')).toBeInTheDocument()
  })
})
