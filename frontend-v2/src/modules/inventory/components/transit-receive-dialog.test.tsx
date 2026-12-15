import { fireEvent, render, screen, within } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'

import { SUB_WAREHOUSE_KIND_CODE, TRANSIT_SHORTAGE_ACTION_CODE } from '@/shared/constants/statuses'
import type { StockDoc, TransitBlock, TransitReceivePayload } from '../types/stock-doc'
import type { Warehouse } from '../types/warehouse'
import { TransitReceiveDialog } from './transit-receive-dialog'

//  Dữ liệu giả theo phase-02 mục 3.3: phiếu gửi hai dòng DEGOCT sang AGRI, dòng 2 đã nhận 30 trên 100.
const warehouses: Warehouse[] = [
  { id: 70, code: 'AGRI', name: 'AGRI', is_active: true, level: 1 },
  { id: 71, code: 'AGRI-BB', name: 'Bao bì', is_active: true, level: 2, parent_id: 70, sub_kind: SUB_WAREHOUSE_KIND_CODE.USABLE },
  { id: 72, code: 'AGRI-NL', name: 'Nguyên liệu', is_active: true, level: 2, parent_id: 70, sub_kind: SUB_WAREHOUSE_KIND_CODE.USABLE },
  { id: 73, code: 'AGRI-LOI', name: 'Lỗi', is_active: true, level: 2, parent_id: 70, sub_kind: SUB_WAREHOUSE_KIND_CODE.DEFECT },
  { id: 74, code: 'AGRI-HUY', name: 'Hủy', is_active: true, level: 2, parent_id: 70, sub_kind: SUB_WAREHOUSE_KIND_CODE.SCRAP },
]

const trip: TransitBlock = {
  state: 1,
  days: 2,
  dest_site_id: 70,
  dest_site_name: 'AGRI',
  default_sub_id: 72,
  lines: [
    { line_id: 85, sent_qty: '10', received_qty: '0', defect_qty: '0', lost_qty: '0', remaining_qty: '10' },
    { line_id: 86, sent_qty: '100', received_qty: '30', defect_qty: '0', lost_qty: '0', remaining_qty: '70' },
  ],
  followups: [],
  can_receive: true,
}

function sendDoc(over: Partial<StockDoc> = {}): StockDoc {
  return {
    id: 5,
    code: 'PC20140',
    doc_no: 'PC20140',
    doc_type: 3,
    status: 2,
    doc_date: '2026-12-15',
    reason_id: 7,
    company_id: 2,
    warehouse_id: 32,
    to_warehouse_id: 90,
    transfer_kind: 3,
    lines: [
      { id: 85, line_no: 1, product_id: 1, product_code: 'NHG4680', product_name: 'Nhãn', unit_name: 'Cái', brand_id: 6, condition: 1, lot_id: null, to_brand_id: null, to_condition: null, qty: 10, note: '' },
      { id: 86, line_no: 2, product_id: 2, product_code: 'CHAI500', product_name: 'Chai', unit_name: 'Cái', brand_id: 6, condition: 1, lot_id: null, to_brand_id: null, to_condition: null, qty: 100, note: '' },
    ],
    transit: trip,
    ...over,
  } as StockDoc
}

function renderDialog(doc: StockDoc = sendDoc(), list: Warehouse[] = warehouses) {
  const onSubmit = vi.fn<(payload: TransitReceivePayload) => void>()
  render(
    <TransitReceiveDialog open onOpenChange={() => {}} doc={doc} warehouses={list} pending={false} errors={[]} onSubmit={onSubmit} />,
  )
  return { onSubmit, submit: () => screen.getByRole('button', { name: 'Xác nhận nhận hàng' }) }
}

describe('TransitReceiveDialog', () => {
  it('opens with empty quantities and cannot be submitted before anything is typed', () => {
    const { submit } = renderDialog()
    expect(screen.getByRole('dialog', { name: 'Nhận hàng tại AGRI' })).toBeInTheDocument()
    expect(screen.getByLabelText('Nhận dùng được dòng 1')).toHaveValue('')
    expect(submit()).toBeDisabled()
  })

  it('fills every open line with what is still due on Đủ như phiếu and sends it to the trip default sub (G8)', () => {
    const { onSubmit, submit } = renderDialog()
    fireEvent.click(screen.getByRole('button', { name: 'Đủ như phiếu' }))
    expect(screen.getByLabelText('Nhận dùng được dòng 2')).toHaveValue('70')
    fireEvent.click(submit())
    const payload = onSubmit.mock.calls[0][0]
    expect(payload.to_sub_id).toBe(72)
    expect(payload.lines).toEqual([
      { line_id: 85, usable_qty: 10, defect_qty: 0, shortage_action: null },
      { line_id: 86, usable_qty: 70, defect_qty: 0, shortage_action: null },
    ])
  })

  it('blocks a short receipt until the keeper picks what happens to the shortage', () => {
    const { onSubmit, submit } = renderDialog()
    fireEvent.change(screen.getByLabelText('Nhận dùng được dòng 2'), { target: { value: '60' } })
    expect(screen.getByText('Chọn cách xử lý phần còn thiếu')).toBeInTheDocument()
    expect(submit()).toBeDisabled()
    const choice = screen.getByRole('radiogroup', { name: 'Phần còn thiếu dòng 2' })
    fireEvent.click(within(choice).getByRole('radio', { name: 'Hao hụt' }))
    fireEvent.click(submit())
    expect(onSubmit.mock.calls[0][0].lines).toEqual([
      { line_id: 86, usable_qty: 60, defect_qty: 0, shortage_action: TRANSIT_SHORTAGE_ACTION_CODE.LOSS },
    ])
  })

  it('reports an over-receipt at the row, counting the defect cell too', () => {
    const { submit } = renderDialog()
    fireEvent.change(screen.getByLabelText('Nhận dùng được dòng 1'), { target: { value: '8' } })
    fireEvent.change(screen.getByLabelText('Nhận lỗi dòng 1'), { target: { value: '3' } })
    expect(screen.getByText(/Nhận vượt số còn phải nhận/)).toBeInTheDocument()
    expect(submit()).toBeDisabled()
  })

  it('refuses defect quantities when the destination site has no Lỗi sub-warehouse', () => {
    const { submit } = renderDialog(
      sendDoc(),
      warehouses.filter((w) => w.sub_kind !== SUB_WAREHOUSE_KIND_CODE.DEFECT),
    )
    fireEvent.change(screen.getByLabelText('Nhận lỗi dòng 1'), { target: { value: '10' } })
    expect(screen.getByText(/AGRI chưa có kho con Lỗi/)).toBeInTheDocument()
    expect(submit()).toBeDisabled()
  })

  it('ignores a default sub the keeper may not receive into, such as Hủy', () => {
    const { onSubmit, submit } = renderDialog(sendDoc({ transit: { ...trip, default_sub_id: 74 } }))
    fireEvent.click(screen.getByRole('button', { name: 'Đủ như phiếu' }))
    fireEvent.click(submit())
    //  Hủy không nằm trong danh sách nhận được: lùi về kho con Dùng được đầu tiên.
    expect(onSubmit.mock.calls[0][0].to_sub_id).toBe(71)
  })

  it('says the trip is complete and offers nothing to submit when nothing is left', () => {
    const done = sendDoc({ transit: { ...trip, state: 2, lines: trip.lines.map((line) => ({ ...line, remaining_qty: '0' })) } })
    const { submit } = renderDialog(done)
    expect(submit()).toBeDisabled()
  })
})
