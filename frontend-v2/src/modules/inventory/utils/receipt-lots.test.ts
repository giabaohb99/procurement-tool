import { describe, expect, it } from 'vitest'

import {
  addDaysIso,
  buildLotsPayload,
  existingLotHint,
  fillFromLots,
  findExistingLot,
  isMultiLotReceipt,
  lotErrors,
  lotPartLabel,
  lotRowHint,
  lotSearchKeyword,
  LOT_SUGGEST_LIMIT,
  mergeLots,
  newLotRow,
  receiptSerialsPayload,
  unlotSerialError,
  suggestedExpDate,
  unassignedQty,
  withExpDate,
  withLotNo,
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

  //  G1 (rà lô 21/12): gợi ý lô cũ; trùng lô cũ thì điền sẵn hai ngày; ngày gõ khác thì nhắc máy giữ ngày cũ.
  describe('existing lots', () => {
    const lots = [
      { id: 9, lot_no: 'L01', mfg_date: '2026-12-01', exp_date: '2027-05-30' },
      { id: 8, lot_no: 'L02', mfg_date: null, exp_date: null },
    ]

    it('matches like the server: trimmed and case-insensitive', () => {
      expect(findExistingLot(' l01 ', lots)?.id).toBe(9)
      expect(findExistingLot('L0', lots)).toBeNull()
      expect(findExistingLot('', lots)).toBeNull()
    })

    it('fills both dates of an old lot, and clears them again when typing on to another number', () => {
      const filled = withLotNo(row(), 'L01', lots)
      expect([filled.mfgDate, filled.expDate, filled.expAuto]).toEqual(['2026-12-01', '2027-05-30', false])
      const moved = withLotNo(filled, 'L012', lots)
      expect([moved.mfgDate, moved.expDate, moved.expAuto, moved.filledFrom]).toEqual(['', '', true, null])
    })

    it('keeps dates the user typed, and keeps them when the user edited the filled dates', () => {
      const typed = withLotNo(row({ mfgDate: '2026-12-05' }), 'L01', lots)
      expect(typed.mfgDate).toBe('2026-12-05')
      const edited = withMfgDate(withLotNo(row(), 'L01', lots), '2026-12-03', null)
      expect(withLotNo(edited, 'L019', lots).mfgDate).toBe('2026-12-03')
      //  Lô cũ không có ngày: không điền gì.
      expect(withLotNo(row(), 'L02', lots).filledFrom).toBeUndefined()
    })

    it('warns, without blocking, when the typed dates differ from the saved ones', () => {
      const differ = row({ lotNo: 'L01', qty: 5, mfgDate: '2026-12-05' })
      expect(existingLotHint(differ, lots)).toBe('lô L01 đã có, ngày cũ là NSX 01/12/2026 · HSD 30/05/2027; máy giữ ngày cũ')
      expect(lotErrors([differ], 10, 'Thùng')).toEqual([])
      expect(existingLotHint(withLotNo(row(), 'L01', lots), lots)).toBeNull()
      //  Lô cũ chưa có ngày: máy chủ điền ngày mới vào, không nhắc.
      expect(existingLotHint(row({ lotNo: 'L02', mfgDate: '2026-12-05' }), lots)).toBeNull()
    })

    //  G1a (biên bản rà G1): mã nhiều lô, danh sách gợi ý chạm trần 50 thì hỏi thêm máy chủ theo số lô đang gõ.
    it('asks the server again by the typed number only when the suggestion list is full', () => {
      const full = Array.from({ length: LOT_SUGGEST_LIMIT }, (_, i) => ({ id: 100 + i, lot_no: `A${i}`, mfg_date: null, exp_date: null }))
      expect(lotSearchKeyword(full, ' Z77 ')).toBe('Z77')
      expect(lotSearchKeyword(full.slice(1), 'Z77')).toBe('')
      expect(lotSearchKeyword(full, '  ')).toBe('')
    })

    it('merges the extra lots without duplicates, the first list first', () => {
      const extra = [lots[0], { id: 7, lot_no: 'Z77', mfg_date: '2026-11-01', exp_date: null }]
      expect(mergeLots(lots, extra).map((lot) => lot.id)).toEqual([9, 8, 7])
      expect(mergeLots(lots, [])).toEqual(lots)
    })

    it('fills the dates of a row typed before the extra lots arrived, and only once', () => {
      const late = [{ id: 7, lot_no: 'Z77', mfg_date: '2026-11-01', exp_date: '2027-04-30' }]
      const rows = [row({ lotNo: 'z77', qty: 5 }), row({ lotNo: 'Z78' }), row({ lotNo: 'Z77', mfgDate: '2026-11-03' })]
      const filled = fillFromLots(rows, late)
      expect(filled?.map((r) => [r.mfgDate, r.expDate])).toEqual([
        ['2026-11-01', '2027-04-30'],
        ['', ''],
        ['2026-11-03', ''],
      ])
      expect(filled?.[1]).toBe(rows[1])
      expect(fillFromLots(filled ?? [], late)).toBeNull()
      expect(fillFromLots(rows, [])).toBeNull()
    })
  })

  //  Cụm seri (hợp đồng seri mục 2): seri của lô đi theo lô; seri của dòng chưa có số lô gộp vào phần không lô.
  it('sends the serials of each named lot with it, and those of an unnamed row with the part without a lot', () => {
    const rows = [
      row({ lotNo: 'L01', qty: 20, serialNos: ['SN-1', 'sn-1', 'SN-2'] }),
      row({ qty: 5, serialNos: ['SN-9'] }),
      row({ lotNo: 'L02', qty: 5 }),
    ]
    expect(buildLotsPayload(rows)).toEqual([
      { lot_no: 'L01', mfg_date: null, exp_date: null, qty: 20, serial_nos: ['SN-1', 'SN-2'] },
      { lot_no: 'L02', mfg_date: null, exp_date: null, qty: 5 },
    ])
    expect(receiptSerialsPayload(['SN-8', 'SN-9'], rows)).toEqual(['SN-8', 'SN-9'])
    expect(receiptSerialsPayload([], [row({ lotNo: 'L01', serialNos: ['SN-1'] })])).toBeUndefined()
  })

  //  S1 biên bản rà seri: hai nguồn của phần không lô, mỗi nguồn dưới trần 5.000, gộp lại thì quá.
  it('counts the 5,000 limit on the merged list of the part without a lot', () => {
    const half = (prefix: string) => Array.from({ length: 2600 }, (_, i) => `${prefix}${i}`)
    expect(unlotSerialError(10, half('A'), [row({ qty: 1, serialNos: half('B') })])).toBe(
      'Phần không lô có 5200 seri, quá 5000; đặt số lô cho một phần hoặc tách sang lần nhận khác',
    )
    //  Trùng giữa hai nguồn đếm một lần; seri của lô có số lô không tính vào phần không lô.
    expect(unlotSerialError(10, half('A'), [row({ qty: 1, serialNos: half('A') }), row({ lotNo: 'L01', qty: 2, serialNos: half('C') })])).toBeNull()
  })

  //  S2 (máy chủ cụm 6–7 trả 400): lô có số đã nhận đủ thì seri phải ghi vào từng lô.
  it('refuses serials for the part without a lot once named lots take the whole quantity', () => {
    const named = [row({ lotNo: 'L01', qty: 6 }), row({ lotNo: 'L02', qty: 4 })]
    expect(unlotSerialError(10, ['SN-1'], named)).toBe('Các lô đã nhận đủ số, không còn phần không lô: ghi seri vào từng lô')
    expect(unlotSerialError(10, [], named)).toBeNull()
    expect(unlotSerialError(12, ['SN-1'], named)).toBeNull()
    //  Chưa có lô nào: cả lần nhận là phần không lô.
    expect(unlotSerialError(10, ['SN-1'], [])).toBeNull()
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
