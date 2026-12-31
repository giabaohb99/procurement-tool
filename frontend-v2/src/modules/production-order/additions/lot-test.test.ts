import { describe, expect, it } from 'vitest'

import type { ProductionReceipt, ReceiptSaveInput } from '../types/production-receipt'
import { heirsOfMovedTests, inheritLab, lotPeers, lotTestReceipt, NO_LAB, spreadLab, type LotReceipt } from './lot-test'

const row = (id: number, patch: Partial<LotReceipt> = {}): LotReceipt => ({ id, kind: 1, lot_no: 'A1', is_cancelled: false, order_line_id: 7, ...patch })

describe('test theo lô', () => {
  it('takes only live receipts that made this lot of this product', () => {
    const rows = [row(1), row(2, { kind: 2 }), row(3, { kind: 4 }), row(4, { is_cancelled: true }), row(5, { lot_no: 'A2' }), row(6, { order_line_id: 8 })]
    expect(lotPeers(rows, 'A1', 7).map((item) => item.id)).toEqual([1, 2])
  })
  it('never groups receipts that have no lot number', () => {
    expect(lotPeers([row(1, { lot_no: '' }), row(2, { lot_no: '' })], '', 7)).toEqual([])
  })
  it('keeps one request per lot: the receipt that owns it, else the earliest one sent', () => {
    const rows = [row(3, { lab_sent_date: '2026-12-20' }), row(1), row(2, { lab_sent_date: '2026-12-21' })]
    expect(lotTestReceipt(rows, () => false)?.id).toBe(2)
    expect(lotTestReceipt(rows, (id) => id === 3)?.id).toBe(3)
    expect(lotTestReceipt([row(1)], () => false)).toBeUndefined()
  })
  it('a later receipt of a tested lot starts with the lot result, an untested lot gives nothing', () => {
    const tested = { ...row(1), lab_request_code: 'YCT1', lab_sent_date: '2026-12-20', lab_reply_date: '2026-12-22', lab_result: 1, lab_resolved: false } as unknown as ProductionReceipt
    expect(inheritLab([tested])).toEqual({ lab_request_code: 'YCT1', lab_sent_date: '2026-12-20', lab_reply_date: '2026-12-22', lab_result: 1, lab_resolved: false })
    expect(inheritLab([{ ...tested, lab_sent_date: null, lab_result: 0 }])).toEqual({})
  })
})

describe('nhập kết quả ở phiếu hay bảng Excel khi chưa có phòng Lab', () => {
  const TODAY = '2026-12-31'
  const full = (id: number, patch: Partial<ProductionReceipt> = {}) => ({ id, kind: 1, lot_no: 'A1', is_cancelled: false, ...NO_LAB, ...patch }) as ProductionReceipt
  const input = (patch: Partial<ReceiptSaveInput>): ReceiptSaveInput => ({ qty_ordered: null, qty_sample: null, create: [], update: [], cancel: [], restore: [], ...patch })
  const added = (patch: object) => ({ kind: 1, lot_no: 'A1', qty: '5', ...NO_LAB, ...patch }) as unknown as ReceiptSaveInput['create'][number]

  it('a result typed on one receipt reaches the whole lot, dated so the lot gets its test request', () => {
    const rows = [full(1), full(2, { kind: 2 }), full(3, { kind: 4 }), full(4, { lot_no: 'B1' })]
    const saved = spreadLab(input({ update: [{ id: 2, lab_result: 1 }] }), rows, TODAY)
    expect(saved.update).toEqual([{ id: 2, lab_result: 1, lab_sent_date: TODAY }, { id: 1, lab_result: 1, lab_sent_date: TODAY }])
  })
  it('dates the request by the reply when that is known, never after it', () => {
    expect(spreadLab(input({ update: [{ id: 1, lab_result: 2, lab_reply_date: '2026-12-20' }] }), [full(1)], TODAY).update[0]).toMatchObject({ lab_sent_date: '2026-12-20' })
  })
  it('leaves the package untouched when nothing about the test changed', () => {
    const plain = input({ update: [{ id: 1, note: 'x' }], create: [added({ lot_no: 'C1' })] })
    expect(spreadLab(plain, [full(1, { lab_result: 1, lab_sent_date: TODAY }), full(2)], TODAY)).toBe(plain)
  })
  it('a new receipt of a tested lot takes the result; clearing the result clears the whole lot', () => {
    const tested = { lab_result: 1 as const, lab_sent_date: '2026-12-20' }
    expect(spreadLab(input({ create: [added({})] }), [full(1, tested)], TODAY).create[0]).toMatchObject(tested)
    expect(spreadLab(input({ update: [{ id: 1, lab_result: 0, lab_sent_date: null }] }), [full(1, tested), full(2, tested)], TODAY).update).toEqual([{ id: 1, lab_result: 0, lab_sent_date: null }, { id: 2, lab_result: 0, lab_sent_date: null }])
  })
  it('moving to another lot takes that lot result; renaming the only receipt of a lot keeps its own', () => {
    const tested = { lab_result: 1 as const, lab_sent_date: '2026-12-20' }
    const rows = [full(1, tested), full(2, tested), full(3, { lot_no: 'B1' })]
    expect(spreadLab(input({ update: [{ id: 2, lot_no: 'B1' }] }), rows, TODAY).update).toEqual([{ id: 2, lot_no: 'B1', lab_result: 0, lab_sent_date: null }])
    expect(heirsOfMovedTests(input({ update: [{ id: 1, lot_no: 'B1' }] }), rows)).toEqual([[1, 2]])
    const rename = input({ update: [{ id: 1, lot_no: 'A1-moi' }] })
    expect(spreadLab(rename, [full(1, tested)], TODAY)).toBe(rename)
    expect(heirsOfMovedTests(rename, [full(1, tested)])).toEqual([])
  })
  it('never spreads between receipts without a lot number', () => {
    const plain = input({ update: [{ id: 1, lab_result: 1 }] })
    expect(spreadLab(plain, [full(1, { lot_no: '' }), full(2, { lot_no: '' })], TODAY)).toBe(plain)
  })
})
