import { describe, expect, it } from 'vitest'

import type { ProductionReceipt } from '../types/production-receipt'
import {
  addDays,
  addReceipt,
  buildReceiptRows,
  countReceiptChanges,
  EMPTY_RECEIPT_DRAFT,
  expiryOf,
  isInactiveRow,
  parseReceiptErrors,
  patchReceipt,
  postingOrder,
  sumReceipts,
  toggleRemoveReceipt,
  toReceiptSaveInput,
  validateReceipts,
  type ReceiptDraft,
  type ReceiptFields,
} from './production-receipt-draft'

const TODAY = '2026-12-26'
const WAREHOUSES = { processor: { id: 88, label: 'Kho NCC' }, company: { id: 91, label: 'Kho công ty' } }
const NO_QTY = { ordered: null, sample: null }

function saved(id: number, extra: Partial<ProductionReceipt> = {}): ProductionReceipt {
  return {
    id, receipt_no: id, kind: 1, doc_date: '2026-12-18', qty: '3000.000', from_warehouse_label: '', to_warehouse_label: 'Kho NCC',
    lot_no: 'L1', mfg_date: '2026-12-17', exp_date: '2028-12-17', invoice_no: '', invoice_date: null, lab_request_code: '',
    lab_sent_date: null, lab_reply_date: null, lab_result: 0, lab_resolved: false, vehicle_no: '', driver_name: '', note: '',
    is_cancelled: false, state: 2, posted_qty: '3000.000', stock_doc_code: `PN0000${id}`, sync_error: '', ...extra,
  }
}

const RECEIPTS = [saved(1), saved(2, { kind: 4, qty: '1000.000', mfg_date: null })]
const edit = (draft: ReceiptDraft, index: number, patch: Partial<ReceiptFields>) =>
  patchReceipt(draft, buildReceiptRows(RECEIPTS, draft)[index], patch)
const add = (draft: ReceiptDraft, kind: 1 | 2 | 4, key: string) =>
  addReceipt(draft, buildReceiptRows(RECEIPTS, draft), kind, key, TODAY)

describe('nháp bảng nhập kho', () => {
  it('đếm riêng sửa đụng sổ kho và sửa chỉ thông tin; sửa về như cũ thì không tính', () => {
    let draft = edit(EMPTY_RECEIPT_DRAFT, 0, { qty: 3500 })
    draft = edit(draft, 1, { note: 'xe tới muộn' })
    expect(countReceiptChanges(buildReceiptRows(RECEIPTS, draft))).toMatchObject({ updated: 1, infoOnly: 1, created: 0, cancelled: 0 })
    draft = edit(edit(draft, 0, { qty: 3000 }), 1, { note: '' })
    expect(countReceiptChanges(buildReceiptRows(RECEIPTS, draft))).toMatchObject({ updated: 0, infoOnly: 0 })
  })

  it('bỏ dòng đã lưu thì đánh dấu, bấm lại thôi bỏ; bỏ dòng mới thì xóa hẳn', () => {
    let draft = add(EMPTY_RECEIPT_DRAFT, 1, 'n1')
    let rows = buildReceiptRows(RECEIPTS, draft)
    draft = toggleRemoveReceipt(toggleRemoveReceipt(draft, rows[2]), rows[0])
    rows = buildReceiptRows(RECEIPTS, draft)
    expect(rows).toHaveLength(2)
    expect(countReceiptChanges(rows)).toMatchObject({ cancelled: 1, created: 0, blank: 0 })
    expect(buildReceiptRows(RECEIPTS, toggleRemoveReceipt(draft, rows[0]))[0].removed).toBe(false)
  })

  it('sửa rồi bỏ cùng một lần nhập: chỉ gửi bỏ, không gửi sửa', () => {
    const edited = edit(EMPTY_RECEIPT_DRAFT, 0, { qty: 0 })
    const rows = buildReceiptRows(RECEIPTS, toggleRemoveReceipt(edited, buildReceiptRows(RECEIPTS, edited)[0]))
    expect(validateReceipts(rows, TODAY)).toEqual({})
    expect(toReceiptSaveInput(rows, WAREHOUSES, NO_QTY)).toMatchObject({ create: [], update: [], cancel: [1] })
  })

  it('dòng mới điền sẵn theo loại; nhận về kho lấy lô của lần nhập gần nhất', () => {
    const draft = add(add(add(EMPTY_RECEIPT_DRAFT, 1, 'n1'), 2, 'n2'), 4, 'n3')
    const [goods, sample, transfer] = draft.added
    expect(goods).toMatchObject({ doc_date: TODAY, mfg_date: TODAY, lot_no: 'L2612-03', lab_sent_date: '' })
    expect(sample.lab_sent_date).toBe(TODAY)
    expect(transfer).toMatchObject({ lot_no: 'L2612-04', mfg_date: '' })
  })

  it('gửi: dòng mới đủ ô kèm kho theo loại, dòng cũ chỉ ô đã đổi, dòng trống bỏ qua, ngày xóa là null', () => {
    let draft = add(add(EMPTY_RECEIPT_DRAFT, 4, 'n1'), 1, 'trống')
    draft = edit(draft, 2, { qty: 500, vehicle_no: ' 65C-1 ' })
    draft = edit(draft, 0, { mfg_date: '', invoice_no: '0001' })
    const input = toReceiptSaveInput(buildReceiptRows(RECEIPTS, draft), WAREHOUSES, { ordered: '5200', sample: null })
    expect(input.qty_ordered).toBe('5200')
    expect(input.create).toHaveLength(1)
    expect(input.create[0]).toMatchObject({
      kind: 4, qty: '500', from_warehouse_id: 88, to_warehouse_id: 91, vehicle_no: '65C-1', mfg_date: null, invoice_date: null,
    })
    expect(input.create[0]).not.toHaveProperty('key')
    expect(input.update).toEqual([{ id: 1, mfg_date: null, invoice_no: '0001' }])
  })

  it('chặn ngày sau hôm nay, thiếu ngày, dòng đã lưu mà số lượng về 0', () => {
    let draft = edit(EMPTY_RECEIPT_DRAFT, 0, { doc_date: '2026-12-27' })
    draft = edit(draft, 1, { qty: 0, doc_date: '' })
    const errors = validateReceipts(buildReceiptRows(RECEIPTS, draft), TODAY)
    expect(errors['1'].doc_date).toBe('Không được sau hôm nay')
    expect(Object.keys(errors['2'])).toEqual(['qty', 'doc_date'])
  })

  it('lỗi máy chủ về đúng dòng, kể cả khi có dòng trống đứng trước', () => {
    let draft = add(add(EMPTY_RECEIPT_DRAFT, 1, 'trống'), 1, 'n2')
    draft = edit(edit(draft, 3, { qty: 10 }), 1, { qty: 900 })
    const rows = buildReceiptRows(RECEIPTS, draft)
    expect(
      parseReceiptErrors([{ field: 'create[0].lot_no', message: 'a' }, { field: 'update[0].qty', message: 'b' }, { field: 'qty_ordered', message: 'c' }], rows),
    ).toEqual({ n2: { lot_no: 'a' }, '2': { qty: 'b' } })
  })

  it('lỗi của cả dòng (không bỏ được, không còn) gắn vào dòng chứ không mất', () => {
    const edited = edit(EMPTY_RECEIPT_DRAFT, 1, { qty: 5 })
    const rows = buildReceiptRows(RECEIPTS, toggleRemoveReceipt(edited, buildReceiptRows(RECEIPTS, edited)[0]))
    expect(parseReceiptErrors([{ field: 'cancel[0]', message: 'a' }, { field: 'update[0].id', message: 'b' }], rows)).toEqual({
      '1': { row: 'a' },
      '2': { row: 'b' },
    })
  })

  it('dòng tổng lấy số trong sổ cho lần ghi sổ lỗi, đang sửa thì lấy số đang gõ', () => {
    const receipts = [saved(1, { qty: '3500.000', posted_qty: '3000.000', state: 4 })]
    expect(sumReceipts(buildReceiptRows(receipts, EMPTY_RECEIPT_DRAFT)).produced).toBe(3000)
    const draft = patchReceipt(EMPTY_RECEIPT_DRAFT, buildReceiptRows(receipts, EMPTY_RECEIPT_DRAFT)[0], { qty: 3200 })
    expect(sumReceipts(buildReceiptRows(receipts, draft)).produced).toBe(3200)
  })

  it('lần nhập đã bỏ: gỡ xong thì ẩn, hủy phiếu lỗi thì còn hiện và tính theo số còn trong sổ', () => {
    const rows = buildReceiptRows(
      [saved(1), saved(2, { is_cancelled: true, state: 3 }), saved(3, { is_cancelled: true, state: 4, posted_qty: '200.000' }), saved(4, { kind: 4, qty: '3500.000', posted_qty: '3500.000' }), saved(5, { kind: 5, qty: '100.000', posted_qty: '100.000' })],
      EMPTY_RECEIPT_DRAFT,
    )
    expect(rows.map((row) => row.key)).toEqual(['1', '3', '4', '5'])
    expect(sumReceipts(rows)).toEqual({ produced: 3200, invoiced: 0, received: 3400, atProcessor: -200 })
  })

  it('thôi bỏ lần đã bỏ mà phiếu chưa hủy được: tính lại đủ số, gửi restore, bấm lại là vẫn bỏ', () => {
    const receipts = [saved(1, { is_cancelled: true, state: 4, posted_qty: '3000.000' })]
    const draft = toggleRemoveReceipt(EMPTY_RECEIPT_DRAFT, buildReceiptRows(receipts, EMPTY_RECEIPT_DRAFT)[0])
    const rows = buildReceiptRows(receipts, draft)
    expect(isInactiveRow(rows[0])).toBe(false)
    expect(countReceiptChanges(rows)).toMatchObject({ restored: 1, cancelled: 0 })
    expect(toReceiptSaveInput(rows, WAREHOUSES, NO_QTY)).toMatchObject({ update: [], cancel: [], restore: [1] })
    expect(toggleRemoveReceipt(draft, rows[0]).restored).toEqual([])
  })

  it('thứ tự ghi sổ các lần đang chờ: bỏ nhận về, nhập, nhận về, bỏ lần nhập', () => {
    const wait = { state: 1 as const }
    const receipts = [
      saved(1, { ...wait, kind: 4 }), saved(2, { ...wait, is_cancelled: true }), saved(3, wait), saved(4),
      saved(5, { ...wait, kind: 5, is_cancelled: true }), saved(6, { ...wait, kind: 2 }),
    ]
    expect(postingOrder(receipts)).toEqual([5, 3, 6, 1, 2])
  })

  it('Lab đổi sang đạt thì bỏ dấu đã có phương án', () => {
    const draft = edit(edit(EMPTY_RECEIPT_DRAFT, 0, { lab_result: 2, lab_resolved: true }), 0, { lab_result: 1 })
    expect(buildReceiptRows(RECEIPTS, draft)[0].lab_resolved).toBe(false)
  })

  it('hạn sử dụng: giữ hạn đã lưu, đổi ngày sản xuất thì tính lại theo ngày như máy chủ', () => {
    expect(addDays('2026-12-20', 730)).toBe('2028-12-19')
    const [row] = buildReceiptRows(RECEIPTS, EMPTY_RECEIPT_DRAFT)
    expect(expiryOf(row, 365)).toBe('2028-12-17')
    expect(expiryOf({ ...row, mfg_date: '2026-01-10' }, 365)).toBe('2027-01-10')
    expect(expiryOf({ ...row, mfg_date: '2026-01-10' }, null)).toBe('')
  })
})
