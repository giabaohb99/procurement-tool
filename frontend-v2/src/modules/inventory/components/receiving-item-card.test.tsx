import { fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'

import { ConfirmDialogHost } from '@/shared/ui/confirm-dialog'

import type { ReceivingDelivery, ReceivingItem } from '../types/receiving'
import { ReceivingItemCard } from './receiving-item-card'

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

function renderCard(target: ReceivingItem) {
  const handlers = {
    onRecord: vi.fn(),
    onEditQc: vi.fn(),
    onDeleteDelivery: vi.fn(),
    onCancelReceipt: vi.fn(),
    onSkipPending: vi.fn(),
  }
  render(
    <>
      <ReceivingItemCard item={target} canSkip={false} {...handlers} />
      <ConfirmDialogHost />
    </>,
  )
  return handlers
}

function deliveryRow(no: number): HTMLElement {
  const row = screen.getByRole('button', { name: new RegExp(`lần nhận của lần giao ${no}$`) }).closest('tr')
  if (!row) throw new Error('không thấy dòng lần giao')
  return row
}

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
    await user.click(within(first).getByRole('button', { name: 'Hủy' }))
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
