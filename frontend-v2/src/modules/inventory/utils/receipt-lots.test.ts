import { describe, expect, it } from 'vitest'

import {
  addDaysIso,
  buildLotsPayload,
  isMultiLotReceipt,
  lotErrors,
  lotPartLabel,
  lotRowHint,
  newLotRow,
  suggestedExpDate,
  unassignedQty,
  withExpDate,
  withMfgDate,
  type ReceiptLotRow,
} from './receipt-lots'

function row(over: Partial<ReceiptLotRow> = {}): ReceiptLotRow {
  return { ...newLotRow(), ...over }
}

/** Lô của lần nhận ĐMH (bao-CR-810, thiết kế 08 mục 5): tùy chọn, phần chưa gán lô máy chủ ghi thành dòng không lô. */
describe('receipt lots', () => {
  it('computes the expiry from the production date and the shelf life, by calendar day', () => {
    expect(addDaysIso('2026-12-01', 180)).toBe('2027-05-30')
    expect(addDaysIso('2028-02-28', 1)).toBe('2028-02-29')
    expect(suggestedExpDate('2026-12-01', 30)).toBe('2026-12-31')
    expect(suggestedExpDate('2026-12-01', null)).toBe('')
    expect(suggestedExpDate('', 30)).toBe('')
  })

  it('refills an automatic expiry when the production date changes, but keeps one the user picked', () => {
    const auto = withMfgDate(row(), '2026-12-01', 30)
    expect(auto.expDate).toBe('2026-12-31')
    expect(withMfgDate(auto, '2026-12-10', 30).expDate).toBe('2027-01-09')
    const manual = withExpDate(auto, '2027-03-01')
    expect(withMfgDate(manual, '2026-12-10', 30).expDate).toBe('2027-03-01')
    //  Xóa trắng hạn thì máy lại tự điền.
    expect(withMfgDate(withExpDate(manual, ''), '2026-12-10', 30).expDate).toBe('2027-01-09')
  })

  it('counts only named lots and rounds the unassigned part', () => {
    const rows = [row({ lotNo: 'L01', qty: 0.1 }), row({ lotNo: 'L02', qty: 0.2 }), row({ qty: 5 })]
    expect(unassignedQty(1, rows)).toBe(0.7)
  })

  it('explains every problem in plain words and ignores a blank row', () => {
    const rows = [
      row({ lotNo: 'L01', qty: 30 }),
      row({ lotNo: 'l01', qty: 5 }),
      row({ lotNo: 'L02' }),
      row({ qty: 3 }),
      row({ lotNo: 'L03', qty: 10, mfgDate: '2026-12-10', expDate: '2026-12-01' }),
      row(),
    ]
    expect(lotErrors(rows, 40, 'Thùng')).toEqual([
      'Số lô l01 ghi hai lần; gộp số lượng vào một dòng',
      'Lô L02 chưa có số lượng',
      'Tổng các lô 45 Thùng vượt số nhận 40 Thùng',
    ])
    expect(lotErrors([row(), row()], 40, 'Thùng')).toEqual([])
  })

  //  G2 (rà lô 21/12): hạn trước ngày sản xuất chỉ nhắc, không chặn ghi.
  it('only hints, never blocks, when the expiry is before the production date', () => {
    const swapped = row({ lotNo: 'L03', qty: 10, mfgDate: '2026-12-10', expDate: '2026-12-01' })
    expect(lotErrors([swapped], 40, 'Thùng')).toEqual([])
    expect(lotRowHint(swapped)).toBe('hạn dùng trước ngày sản xuất, xem lại hai ngày')
    expect(lotRowHint(row({ mfgDate: '2026-12-01', expDate: '2026-12-10' }))).toBeNull()
  })

  //  A1 soát dev 21/12: dòng có số mà chưa có số lô không chặn; nói rõ phần đó thành hàng không lô.
  it('tells a row with a quantity but no lot number that it becomes the part without a lot', () => {
    const unnamed = row({ qty: 15 })
    expect(lotErrors([row({ lotNo: 'L01', qty: 25 }), unnamed], 40, 'Thùng')).toEqual([])
    expect(lotRowHint(unnamed)).toBe('chưa có số lô; phần này máy ghi thành hàng không lô')
    expect(lotRowHint(row())).toBeNull()
  })

  it('sends only named lots with a quantity, and nothing when there is none', () => {
    expect(buildLotsPayload([row({ lotNo: ' L01 ', qty: 25, mfgDate: '2026-12-01' }), row()])).toEqual([
      { lot_no: 'L01', mfg_date: '2026-12-01', exp_date: null, qty: 25 },
    ])
    expect(buildLotsPayload([row()])).toBeUndefined()
  })

  it('labels a lot part and tells a multi-line receipt apart', () => {
    expect(lotPartLabel({ lot_no: 'L01', mfg_date: '2026-12-01', exp_date: '2027-05-30' })).toBe(
      'Lô L01 · NSX 01/12/2026 · HSD 30/05/2027',
    )
    expect(lotPartLabel({ lot_no: '', mfg_date: null, exp_date: null })).toBe('Không lô')
    const part = { line_id: 1, lot_id: null, lot_no: '', qty: 5 }
    expect(isMultiLotReceipt({ lots: [part] })).toBe(false)
    expect(isMultiLotReceipt({ lots: [part, { ...part, line_id: 2 }] })).toBe(true)
    expect(isMultiLotReceipt({})).toBe(false)
  })
})
