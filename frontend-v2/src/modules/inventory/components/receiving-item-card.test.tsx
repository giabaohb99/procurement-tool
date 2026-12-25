import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { ConfirmDialogHost } from '@/shared/ui/confirm-dialog'

import type { ReceivingDelivery, ReceivingItem, ReceivingReceipt } from '../types/receiving'
import { ReceivingItemCard } from './receiving-item-card'

const apiGet = vi.fn()
vi.mock('@/core/api', () => ({
  apiGet: (...args: unknown[]) => apiGet(...args),
  apiPost: vi.fn(),
  apiPatch: vi.fn(),
  apiDelete: vi.fn(),
  extractErrorMessage: (error: unknown) => String(error),
}))

beforeEach(() => {
  apiGet.mockReset()
})

/**
 * Bảng lần giao trong thẻ dòng hàng ở màn Nhận hàng theo ĐMH (bao-CR-810, luật D16): không còn cột Thao tác; bấm dòng mở
 * phần chi tiết, nút Ghi lần nhận / Xóa lần nhận ngoài kế hoạch nằm trong đó, vẫn theo đúng cờ `can_write` / `can_delete`.
 */
function delivery(over: Partial<ReceivingDelivery> = {}): ReceivingDelivery {
  return {
    id: 11,
    delivery_no: 1,
    created_source: 2,
    created_source_label: 'Kho',
    warehouse_code: 'GCBD',
    effective_warehouse_code: 'GCBD',
    carrier_name: null,
    ship_qty: 0,
    po_unit: 'Thùng',
    unit_plan: { po_unit: 'Thùng', stock_unit: 'Thùng', needs_factor: false, suggested_factor: null },
    promised_date: null,
    received_qty: 0,
    received_date: null,
    qc_result: null,
    receipt_count: 0,
    last_receipt_date: null,
    receipts: [],
    po_received_qty: 0,
    stock_qty: 0,
    pending_qty: 0,
    before_ledger_qty: 0,
    skipped_qty: 0,
    pending: [],
    is_mismatch: false,
    can_write: true,
    write_reasons: [],
    can_delete: true,
    ...over,
  }
}

function item(deliveries: ReceivingDelivery[], over: Partial<ReceivingItem> = {}): ReceivingItem {
  return {
    id: 7,
    product_code: 'VT001',
    product_name: 'Hộp giấy 500g',
    spec: '',
    brand_name: 'Dùng chung',
    unit: 'Thùng',
    warehouse_code: 'GCBD',
    qty_order: 100,
    qty_received: 0,
    qty_remaining: 100,
    progress_label: 'Đã đặt hàng',
    is_not_ordered: false,
    can_write: true,
    write_reasons: [],
    unit_plan: { po_unit: 'Thùng', stock_unit: 'Thùng', needs_factor: false, suggested_factor: null },
    deliveries,
    ...over,
  }
}

function renderCard(target: ReceivingItem, { canOpenDoc = false }: { canOpenDoc?: boolean } = {}) {
  const handlers = {
    onRecord: vi.fn(),
    onEditQc: vi.fn(),
    onDeleteDelivery: vi.fn(),
    onCancelReceipt: vi.fn(),
    onCorrectReceipt: vi.fn(),
    onFillStock: vi.fn(),
    onSkipPending: vi.fn(),
    onPackPending: vi.fn(),
  }
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter>
        <ReceivingItemCard item={target} canSkip={false} canOpenDoc={canOpenDoc} {...handlers} />
        <ConfirmDialogHost />
      </MemoryRouter>
    </QueryClientProvider>,
  )
  return handlers
}

function deliveryRow(no: number): HTMLElement {
  const row = screen.getByRole('button', { name: new RegExp(`lần nhận của lần giao ${no}$`) }).closest('tr')
  if (!row) throw new Error('không thấy dòng lần giao')
  return row
}

//  Demo dev 21/12 (N4): dòng đã nhận đủ vẫn ghi *Đã đặt hàng*; lần nhận ngoài kế hoạch ghi *SL giao 0 Cái*.
describe('ReceivingItemCard progress and unplanned delivery (N4)', () => {
  it('labels a fully received line Đã nhận đủ instead of the procurement step', () => {
    renderCard(item([delivery()], { qty_order: 3000, qty_received: 3000, qty_remaining: 0 }))
    expect(screen.getByText('Đã nhận đủ')).toBeInTheDocument()
    expect(screen.queryByText('Đã đặt hàng')).not.toBeInTheDocument()
  })

  it('leaves SL giao empty for an unplanned delivery the keeper added', () => {
    renderCard(item([delivery({ created_source: 2, ship_qty: 0 })]))
    const cells = deliveryRow(1).querySelectorAll('td')
    expect(cells[4].textContent).toBe('')
  })
})

describe('ReceivingItemCard delivery table (D16, no action column)', () => {
  it('has no Thao tác header and keeps the record / delete buttons out of the row', () => {
    renderCard(item([delivery()]))
    expect(screen.queryByRole('columnheader', { name: /Thao tác/ })).toBeNull()
    const row = deliveryRow(1)
    expect(within(row).queryByRole('button', { name: /Ghi lần nhận cho lần giao/ })).toBeNull()
    expect(within(row).queryByRole('button', { name: /Xóa lần nhận ngoài kế hoạch/ })).toBeNull()
  })

  it('clicking anywhere on the row opens the delivery detail with its actions, a second click closes it', async () => {
    const user = userEvent.setup()
    const handlers = renderCard(item([delivery()]))
    await user.click(within(deliveryRow(1)).getByText('GCBD'))
    expect(screen.getByRole('button', { name: 'Gập lần nhận của lần giao 1' })).toHaveAttribute('aria-expanded', 'true')
    await user.click(screen.getByRole('button', { name: 'Ghi lần nhận cho lần giao 1' }))
    expect(handlers.onRecord).toHaveBeenCalledWith(expect.objectContaining({ id: 7 }), '11')

    await user.click(within(deliveryRow(1)).getByText('GCBD'))
    expect(screen.queryByRole('button', { name: 'Ghi lần nhận cho lần giao 1' })).toBeNull()
  })

  it('opens with the keyboard through the disclosure button (Enter and Space)', async () => {
    const user = userEvent.setup()
    renderCard(item([delivery()]))
    screen.getByRole('button', { name: 'Mở lần nhận của lần giao 1' }).focus()
    await user.keyboard('{Enter}')
    expect(screen.getByRole('button', { name: 'Xóa lần nhận ngoài kế hoạch 1' })).toBeInTheDocument()
    await user.keyboard(' ')
    expect(screen.queryByRole('button', { name: 'Xóa lần nhận ngoài kế hoạch 1' })).toBeNull()
  })

  it('deletes only after the shared confirm, once even on a double click; cancel sends nothing', async () => {
    const user = userEvent.setup()
    const handlers = renderCard(item([delivery()]))
    await user.click(screen.getByRole('button', { name: 'Mở lần nhận của lần giao 1' }))

    await user.click(screen.getByRole('button', { name: 'Xóa lần nhận ngoài kế hoạch 1' }))
    const first = await screen.findByRole('alertdialog')
    expect(within(first).getByText('Xóa lần nhận ngoài kế hoạch 1?')).toBeInTheDocument()
    await user.click(within(first).getByRole('button', { name: 'Đóng' }))
    await waitFor(() => expect(screen.queryByRole('alertdialog')).toBeNull())
    expect(handlers.onDeleteDelivery).not.toHaveBeenCalled()

    const remove = screen.getByRole('button', { name: 'Xóa lần nhận ngoài kế hoạch 1' })
    fireEvent.click(remove)
    fireEvent.click(remove)
    await user.click(within(await screen.findByRole('alertdialog')).getByRole('button', { name: 'Xóa' }))
    await waitFor(() => expect(handlers.onDeleteDelivery).toHaveBeenCalledTimes(1))
    expect(handlers.onDeleteDelivery).toHaveBeenCalledWith(expect.objectContaining({ id: 11 }))
  })

  it('a planned delivery the server will not let go (can_delete false) has no delete button', async () => {
    const user = userEvent.setup()
    renderCard(item([delivery({ can_delete: false })]))
    await user.click(screen.getByRole('button', { name: 'Mở lần nhận của lần giao 1' }))
    expect(screen.getByRole('button', { name: 'Ghi lần nhận cho lần giao 1' })).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: /Xóa lần nhận ngoài kế hoạch/ })).toBeNull()
  })

  it('a locked delivery shows the reason in the detail and offers no record button; the line lock hides it too', async () => {
    const user = userEvent.setup()
    renderCard(
      item([
        delivery({ id: 11, delivery_no: 1, can_write: false, can_delete: false, write_reasons: ['Lần giao thuộc kho khác'] }),
        delivery({ id: 12, delivery_no: 2, can_delete: false }),
      ], { can_write: false, write_reasons: ['Dòng đã hoàn thành'] }),
    )
    await user.click(screen.getByRole('button', { name: 'Mở lần nhận của lần giao 1' }))
    await user.click(screen.getByRole('button', { name: 'Mở lần nhận của lần giao 2' }))
    expect(screen.getAllByText('Lần giao thuộc kho khác').length).toBeGreaterThanOrEqual(1)
    expect(screen.queryByRole('button', { name: /Ghi lần nhận cho lần giao/ })).toBeNull()
  })
})

function receipt(over: Partial<ReceivingReceipt> = {}): ReceivingReceipt {
  return {
    doc_id: 20,
    doc_no: 'PN00020',
    doc_date: '2026-12-18',
    status: 2,
    qty: 5,
    warehouse_code: 'GCBD',
    warehouse_name: 'Kho GCBD',
    is_defect: false,
    source: 1,
    source_label: 'Thủ kho ghi',
    kind: 'NHAP_MUA',
    created_by_name: 'Thủ kho A',
    can_cancel: false,
    ...over,
  }
}

describe('ReceivingItemCard receipts and delivery log (A1 việc 5, 19/12)', () => {
  it('the receipt number opens the stock doc when the user may read stock docs', async () => {
    const user = userEvent.setup()
    renderCard(item([delivery({ receipts: [receipt()] })]), { canOpenDoc: true })
    await user.click(screen.getByRole('button', { name: 'Mở lần nhận của lần giao 1' }))
    expect(screen.getByRole('link', { name: 'Mở phiếu kho PN00020' })).toHaveAttribute('href', '/inventory/docs/20')
  })

  it('lists the lots of a receipt under it, the part without a lot as Không lô (08 mục 5)', async () => {
    const user = userEvent.setup()
    const lots = [
      { line_id: 1, lot_id: 9, lot_no: 'L01', mfg_date: '2026-12-01', exp_date: '2027-05-30', qty: 3 },
      { line_id: 2, lot_id: null, lot_no: '', mfg_date: null, exp_date: null, qty: 2 },
    ]
    renderCard(item([delivery({ receipts: [receipt({ lots })] })]))
    await user.click(screen.getByRole('button', { name: 'Mở lần nhận của lần giao 1' }))
    const list = screen.getByRole('list', { name: 'Lô của PN00020' })
    expect(list).toHaveTextContent('Lô L01 · NSX 01/12/2026 · HSD 30/05/2027')
    expect(list).toHaveTextContent('Không lô')
  })

  //  Rà lượt 2 N2-1: lần nhận theo quy cách thì lô hiện số vào kho theo đơn vị tồn, không hiện 4,202 Thùng.
  it('shows the lots of a pack receipt in the stock unit', async () => {
    const user = userEvent.setup()
    const lots = [
      { line_id: 1, lot_id: 9, lot_no: 'L01', mfg_date: null, exp_date: null, qty: 4.202, stock_qty: 100 },
      { line_id: 2, lot_id: 10, lot_no: 'L02', mfg_date: null, exp_date: null, qty: 5.798, stock_qty: 138 },
    ]
    const packed = receipt({ qty: 10, entry_unit_name: 'Thùng', entry_qty: 10, entry_factor: 24, stock_unit: 'Chai', stock_qty: 238, lots })
    renderCard(item([delivery({ receipts: [packed] })]))
    await user.click(screen.getByRole('button', { name: 'Mở lần nhận của lần giao 1' }))
    const list = screen.getByRole('list', { name: 'Lô của PN00020' })
    expect(list).toHaveTextContent('100 Chai')
    expect(list).toHaveTextContent('138 Chai')
    expect(list).not.toHaveTextContent('4,202')
  })

  //  G4 (rà lô 21/12): ở 1024 bảng lần giao cuộn ngang; phần chi tiết ghim bên trái, rộng bằng khung nhìn thấy, nên lô và hai
  //  nút Sửa số nhận / Hủy lần nhận không bị đẩy ra ngoài tầm nhìn.
  it('pins the delivery details to the visible part of the scrolling table', async () => {
    const user = userEvent.setup()
    renderCard(item([delivery({ receipts: [receipt({ can_cancel: true })] })]))
    await user.click(screen.getByRole('button', { name: 'Mở lần nhận của lần giao 1' }))
    const button = screen.getByRole('button', { name: 'Sửa số nhận PN00020' })
    const pinned = button.closest('div.sticky')
    expect(pinned).not.toBeNull()
    expect(pinned).toHaveClass('left-0')
    expect(pinned?.closest('td')).toHaveAttribute('colspan', '11')
  })

  //  Quy đổi đơn vị đợt 2 (plan mục 10): câu thiếu do máy chủ ghép, hiện thẳng ở lần nhận và lần giao.
  it('shows the cartons, pack size, stock quantity and the server shortage text of a receipt by pack', async () => {
    const user = userEvent.setup()
    const packed = receipt({
      qty: 238,
      entry_unit_name: 'Thùng',
      entry_qty: 10,
      entry_factor: 24,
      stock_unit: 'Chai',
      stock_qty: 238,
      pack_diff_text: 'Thiếu 2 Chai so với 10 Thùng × 24',
    })
    renderCard(item([delivery({ receipts: [packed], pack_diff_text: 'Kho thực nhập 238 Chai, thiếu 2' })]))
    expect(screen.getByText('Kho thực nhập 238 Chai, thiếu 2')).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Mở lần nhận của lần giao 1' }))
    expect(screen.getByText('10 Thùng × 24, vào kho 238 Chai')).toBeInTheDocument()
    expect(screen.getByText('Thiếu 2 Chai so với 10 Thùng × 24')).toBeInTheDocument()
  })

  it('shows no lot list for a receipt without a lot number', async () => {
    const user = userEvent.setup()
    const lots = [{ line_id: 1, lot_id: null, lot_no: '', mfg_date: null, exp_date: null, qty: 5 }]
    renderCard(item([delivery({ receipts: [receipt({ lots })] })]))
    await user.click(screen.getByRole('button', { name: 'Mở lần nhận của lần giao 1' }))
    expect(screen.queryByRole('list', { name: 'Lô của PN00020' })).toBeNull()
  })

  //  Cụm seri (hợp đồng seri mục 2): seri của lô đọc theo lô, seri phần không lô đọc cấp lần nhận; nhiều seri thì thu gọn.
  it('shows the serials of each lot and of the part without a lot, folding a long list', async () => {
    const user = userEvent.setup()
    const lots = [
      { line_id: 1, lot_id: 9, lot_no: 'L01', qty: 3, serial_nos: ['SN-1', 'SN-2'] },
      { line_id: 2, lot_id: null, lot_no: '', qty: 2, serial_nos: [] },
    ]
    const many = Array.from({ length: 7 }, (_, i) => `SN-9${i}`)
    renderCard(item([delivery({ receipts: [receipt({ lots, serial_nos: many })] })]))
    await user.click(screen.getByRole('button', { name: 'Mở lần nhận của lần giao 1' }))
    const list = screen.getByRole('list', { name: 'Lô của PN00020' })
    expect(list).toHaveTextContent('Seri (2): SN-1, SN-2')
    expect(list).toHaveTextContent('Seri (7): SN-90, SN-91, SN-92, SN-93, SN-94 …')
    await user.click(screen.getByRole('button', { name: 'Xem hết 7 seri' }))
    expect(list).toHaveTextContent('SN-96')
  })

  it('shows the serials of a receipt without a lot number on their own line', async () => {
    const user = userEvent.setup()
    const lots = [{ line_id: 1, lot_id: null, lot_no: '', mfg_date: null, exp_date: null, qty: 5 }]
    renderCard(item([delivery({ receipts: [receipt({ lots, serial_nos: ['SN-7'] })] })]))
    await user.click(screen.getByRole('button', { name: 'Mở lần nhận của lần giao 1' }))
    expect(screen.getByLabelText('Seri của PN00020')).toHaveTextContent('Seri (1): SN-7')
  })

  it('without stock_doc.read the receipt number stays plain text', async () => {
    const user = userEvent.setup()
    renderCard(item([delivery({ receipts: [receipt()] })]))
    await user.click(screen.getByRole('button', { name: 'Mở lần nhận của lần giao 1' }))
    expect(screen.getByText('PN00020')).toBeInTheDocument()
    expect(screen.queryByRole('link', { name: /PN00020/ })).toBeNull()
  })

  it('loads the delivery log only when asked, then lists who did what and when', async () => {
    const user = userEvent.setup()
    apiGet.mockResolvedValue({
      items: [
        { id: 2, at: '2026-12-19T09:30:00', by: 'Thủ kho B', message: 'Hủy lần nhận phiếu PN00020 (lý do: nhập nhầm)' },
        { id: 1, at: '2026-12-18T08:00:00', by: 'Thủ kho A', message: 'Ghi nhận lần giao 1 mã 001: 5 Thùng' },
      ],
    })
    renderCard(item([delivery({ id: 11 })]))
    await user.click(screen.getByRole('button', { name: 'Mở lần nhận của lần giao 1' }))
    expect(apiGet).not.toHaveBeenCalled()
    await user.click(screen.getByRole('button', { name: 'Xem nhật ký lần giao 1' }))
    expect(await screen.findByText('Hủy lần nhận phiếu PN00020 (lý do: nhập nhầm)')).toBeInTheDocument()
    expect(screen.getByText('Thủ kho A')).toBeInTheDocument()
    expect(apiGet).toHaveBeenCalledTimes(1)
    expect(apiGet).toHaveBeenCalledWith('/api/goods-receipt/deliveries/11/log')
  })

  it('an empty log says so instead of showing a blank box', async () => {
    const user = userEvent.setup()
    apiGet.mockResolvedValue({ items: [] })
    renderCard(item([delivery()]))
    await user.click(screen.getByRole('button', { name: 'Mở lần nhận của lần giao 1' }))
    await user.click(screen.getByRole('button', { name: 'Xem nhật ký lần giao 1' }))
    expect(await screen.findByText('Chưa có thao tác nào được ghi.')).toBeInTheDocument()
  })
})

describe('ReceivingItemCard Sửa số nhận (A1 19/12, PO00385)', () => {
  it('offers Sửa số nhận on a receipt that may be cancelled and hands it to the page', async () => {
    const user = userEvent.setup()
    const handlers = renderCard(item([delivery({ receipts: [receipt({ can_cancel: true })] })]))
    await user.click(screen.getByRole('button', { name: 'Mở lần nhận của lần giao 1' }))
    await user.click(screen.getByRole('button', { name: 'Sửa số nhận PN00020' }))
    expect(handlers.onCorrectReceipt).toHaveBeenCalledWith(expect.objectContaining({ doc_id: 20 }))
  })

  it('no Sửa số nhận when the receipt cannot be cancelled or has no quantity in the PO unit', async () => {
    const user = userEvent.setup()
    renderCard(
      item([
        delivery({
          receipts: [receipt({ can_cancel: false }), receipt({ doc_id: 21, doc_no: 'PN00021', can_cancel: true, qty: null })],
        }),
      ]),
    )
    await user.click(screen.getByRole('button', { name: 'Mở lần nhận của lần giao 1' }))
    expect(screen.queryByRole('button', { name: /Sửa số nhận/ })).toBeNull()
  })
})

describe('ReceivingItemCard Ghi vào sổ kho (A1 19/12, phương án A)', () => {
  it('a Lệch delivery with a stock gap offers Ghi vào sổ kho with the gap and hands it to the page', async () => {
    const user = userEvent.setup()
    const handlers = renderCard(
      item([delivery({ po_received_qty: 4032, received_qty: 4032, is_mismatch: true, stock_gap_qty: 4032, po_unit: 'Kiện' })]),
    )
    await user.click(screen.getByRole('button', { name: 'Mở lần nhận của lần giao 1' }))
    const button = screen.getByRole('button', { name: 'Ghi vào sổ kho lần giao 1' })
    expect(button).toHaveTextContent('4.032 Kiện')
    await user.click(button)
    expect(handlers.onFillStock).toHaveBeenCalledWith(expect.objectContaining({ id: 11 }))
  })

  it('no button without a gap, or when the delivery is locked', async () => {
    const user = userEvent.setup()
    renderCard(
      item([
        delivery({ id: 11, delivery_no: 1, stock_gap_qty: 0 }),
        delivery({ id: 12, delivery_no: 2, stock_gap_qty: 5, can_write: false, write_reasons: ['Đơn đã hoàn thành'] }),
      ]),
    )
    await user.click(screen.getByRole('button', { name: 'Mở lần nhận của lần giao 1' }))
    await user.click(screen.getByRole('button', { name: 'Mở lần nhận của lần giao 2' }))
    expect(screen.queryByRole('button', { name: /Ghi vào sổ kho/ })).toBeNull()
  })
})

describe('ReceivingItemCard soát dev 21/12', () => {
  it('shows the warehouse name the receipts use, not the bare code', () => {
    renderCard(item([delivery({ effective_warehouse_code: 'ADU', effective_warehouse_name: 'Agama' })]))
    expect(within(deliveryRow(1)).getByText('Agama')).toBeInTheDocument()
    expect(within(deliveryRow(1)).queryByText('ADU')).toBeNull()
  })

  it('writes 0 receipts with a hint for a delivery received before the stock book, blank when nothing arrived', () => {
    renderCard(item([delivery({ receipt_count: 0, received_qty: 100 })]))
    expect(within(deliveryRow(1)).getByTitle('Đã nhận bên Thu mua, chưa có phiếu nhập kho cho lần giao này')).toHaveTextContent('0')
  })

  it('labels a not-ordered line so it does not read as not bought', () => {
    renderCard(item([delivery()], { is_not_ordered: true }))
    expect(screen.getByText('Đơn chưa tới bước Đã đặt hàng')).toBeInTheDocument()
  })
})
