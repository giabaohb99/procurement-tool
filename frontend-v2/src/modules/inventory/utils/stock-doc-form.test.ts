import { describe, expect, it } from 'vitest'

import { STOCK_CONDITION_CODE, STOCK_DOC_TYPE_CODE } from '@/shared/constants/statuses'
import type { StockDocLine, StockDocLineDraft } from '../types/stock-doc'
import {
  POSTED_EDITABLE_FIELDS,
  AUTO_PO_RECEIPT_EDITABLE_FIELDS,
  isAutoPoReceipt,
  buildDocPayload,
  countDiff,
  displayDocNo,
  droppedSerialsNote,
  formatCountedQty,
  emptyHeader,
  effectiveQty,
  emptyLine,
  hasBlockingErrors,
  lineFromDoc,
  formatStockQty,
  hidesBookQty,
  mapPreviewByLine,
  parseCountedQty,
  parseDocType,
  reversalLabel,
  toNumber,
  todayIso,
  withoutSerials,
} from './stock-doc-form'

const { RECEIPT, ISSUE, TRANSFER, ADJUSTMENT } = STOCK_DOC_TYPE_CODE

function line(patch: Partial<StockDocLineDraft>): StockDocLineDraft {
  return emptyLine({ product_id: 7, product_code: 'VT01', ...patch })
}

describe('toNumber', () => {
  it('reads decimal strings and numbers, returns null for blanks and garbage', () => {
    expect(toNumber('12.500')).toBe(12.5)
    expect(toNumber(0)).toBe(0)
    expect(toNumber('-3')).toBe(-3)
    expect(toNumber('')).toBeNull()
    expect(toNumber(null)).toBeNull()
    expect(toNumber(undefined)).toBeNull()
    expect(toNumber('abc')).toBeNull()
  })
})

describe('parseDocType', () => {
  it('accepts only the four doc type codes', () => {
    expect(parseDocType('1')).toBe(RECEIPT)
    expect(parseDocType('4')).toBe(ADJUSTMENT)
    for (const bad of ['0', '5', '-1', '1.5', '', null, undefined, 'abc']) {
      expect(parseDocType(bad)).toBeNull()
    }
  })
})

describe('doc labels', () => {
  it('shows the official number once posted, the draft code before', () => {
    expect(displayDocNo({ doc_no: null, code: 'PN2612-00001' })).toBe('PN2612-00001')
    expect(displayDocNo({ doc_no: 'PN-001', code: 'PN2612-00001' })).toBe('PN-001')
  })

  it('labels a reversal doc with the original number, falls back to the id when the server omits it', () => {
    expect(reversalLabel({ reverses_doc_id: null })).toBe('')
    expect(reversalLabel({ reverses_doc_id: 9, reverses_doc_no: 'PX-005' })).toBe('Phiếu hủy của PX-005')
    expect(reversalLabel({ reverses_doc_id: 9 })).toBe('Phiếu hủy của phiếu #9')
  })
})

describe('buildDocPayload', () => {
  const header = { ...emptyHeader(RECEIPT, '2026-12-11'), company_id: 1, warehouse_id: 2, note: 'ghi', partner_id: 5 }

  it('sends only the text fields allowed after posting, never lines', () => {
    //  Gửi thêm ô khác cho phiếu đã xác nhận là máy chủ trả 400 cả lần lưu.
    const payload = buildDocPayload(header, [line({ qty: 3 })], true)
    expect(Object.keys(payload).sort()).toEqual([...POSTED_EDITABLE_FIELDS].sort())
    expect(payload).not.toHaveProperty('lines')
    expect(payload.note).toBe('ghi')
  })

  it('sends the invoice date after posting, and null (not an empty string) once it is cleared (đối chiếu vòng 2 mục B5)', () => {
    expect(buildDocPayload({ ...header, invoice_date: '2026-12-20' }, [], true).invoice_date).toBe('2026-12-20')
    //  Chuỗi rỗng là 422 ở máy chủ; null là xóa trắng.
    expect(buildDocPayload({ ...header, invoice_date: '' }, [], true).invoice_date).toBeNull()
    expect(buildDocPayload({ ...header, invoice_date: '' }, [line({ qty: 1 })], false).invoice_date).toBeNull()
    expect(buildDocPayload({ ...header, invoice_date: '2026-12-20' }, [line({ qty: 1 })], false).invoice_date).toBe('2026-12-20')
  })

  it('sends only the invoice fields for an auto receipt from a purchase order (máy chủ ad2602470)', () => {
    const payload = buildDocPayload({ ...header, invoice_no: 'HD-1', invoice_date: '' }, [line({ qty: 1 })], true, true, AUTO_PO_RECEIPT_EDITABLE_FIELDS)
    expect(payload).toEqual({ invoice_no: 'HD-1', invoice_date: null })
  })

  it('starts a new doc with an empty invoice date box', () => {
    expect(emptyHeader(RECEIPT, '2026-12-11').invoice_date).toBe('')
  })

  it('drops blank lines the user added but never filled', () => {
    const payload = buildDocPayload(header, [line({ qty: 2 }), emptyLine()], false)
    expect(payload.lines).toHaveLength(1)
  })

  it('sends brand_id null for a receipt line left blank, so the server fills the product brand or DEGO', () => {
    const payload = buildDocPayload(header, [line({ qty: 1, brand_id: null }), line({ qty: 1, brand_id: 4 })], false)
    const lines = payload.lines as Record<string, unknown>[]
    expect(lines[0].brand_id).toBeNull()
    expect(lines[1].brand_id).toBe(4)
  })

  it('keeps the line id so the server edits instead of re-creating the line', () => {
    const payload = buildDocPayload(header, [line({ id: 44, qty: 1 }), line({ qty: 1 })], false)
    const lines = payload.lines as Record<string, unknown>[]
    expect(lines[0].id).toBe(44)
    expect(lines[1]).not.toHaveProperty('id')
  })

  it('sends the typed unit cost only on receipts', () => {
    const receipt = buildDocPayload(header, [line({ qty: 1, unit_cost: 1500 })], false)
    expect((receipt.lines as Record<string, unknown>[])[0].unit_cost).toBe(1500)
    const issue = buildDocPayload({ ...header, doc_type: ISSUE }, [line({ qty: 1, unit_cost: 1500 })], false)
    expect((issue.lines as Record<string, unknown>[])[0].unit_cost).toBeNull()
  })

  it('sends no money field at all for someone who may not see prices (D18)', () => {
    const payload = buildDocPayload(
      header,
      [line({ qty: 1, unit_cost: 1500, vat_rate: 8, sale_price: 2000, entry_unit_id: 3, entry_qty: 1, entry_factor: 12, entry_unit_cost: 18000 })],
      false,
      false,
    )
    const sent = (payload.lines as Record<string, unknown>[])[0]
    for (const key of ['unit_cost', 'vat_rate', 'sale_price', 'entry_unit_cost']) expect(sent).not.toHaveProperty(key)
    expect(sent.qty).toBe(1)
  })

  it('never sends the purchase extra cost, so the server keeps the stored value (D17)', () => {
    const receipt = buildDocPayload(header, [line({ qty: 1, unit_cost: 1500 })], false)
    expect(receipt).not.toHaveProperty('extra_cost')
    expect(receipt).not.toHaveProperty('extra_cost_in_stock')
  })

  it('never sends a negative quantity outside adjustment docs', () => {
    const issue = buildDocPayload({ ...header, doc_type: ISSUE }, [line({ qty: -5 })], false)
    expect((issue.lines as Record<string, unknown>[])[0].qty).toBe(5)
    const adjust = buildDocPayload({ ...header, doc_type: ADJUSTMENT }, [line({ qty: -5 })], false)
    expect((adjust.lines as Record<string, unknown>[])[0].qty).toBe(-5)
  })

  it('fills the receiving brand and condition of a transfer from the sending side when left blank', () => {
    const transfer = { ...header, doc_type: TRANSFER, to_warehouse_id: 3, partner_id: 5 }
    const payload = buildDocPayload(
      transfer,
      [
        line({ brand_id: 4, condition: STOCK_CONDITION_CODE.PENDING_QC, qty: 2 }),
        line({ brand_id: 4, to_brand_id: 6, condition: STOCK_CONDITION_CODE.PENDING_QC, to_condition: STOCK_CONDITION_CODE.NORMAL, qty: 1 }),
      ],
      false,
    )
    const [same, changed] = payload.lines as Record<string, unknown>[]
    expect(same).toMatchObject({ to_brand_id: 4, to_condition: STOCK_CONDITION_CODE.PENDING_QC })
    expect(changed).toMatchObject({ to_brand_id: 6, to_condition: STOCK_CONDITION_CODE.NORMAL })
    //  Phiếu chuyển không có nhà cung cấp: ô bị ẩn nhưng giá trị cũ không được lọt lên.
    expect(payload.partner_id).toBeNull()
    expect(payload.to_warehouse_id).toBe(3)
  })

  it('does not leak a receiving warehouse into non-transfer docs', () => {
    const payload = buildDocPayload({ ...header, to_warehouse_id: 3 }, [], false)
    expect(payload.to_warehouse_id).toBeNull()
    expect(payload.lines).toEqual([])
  })
})

/** Seri của dòng phiếu (hợp đồng seri mục 1, P4): không đụng thì không gửi, xóa hết gửi `[]`. */
describe('serial numbers on doc lines', () => {
  const header = { ...emptyHeader(ISSUE, '2026-12-22'), company_id: 1, warehouse_id: 2 }
  const sent = (lines: StockDocLineDraft[], h = header) =>
    buildDocPayload(h, lines, false).lines as Record<string, unknown>[]
  const savedLine = (patch: Partial<StockDocLine>): StockDocLine => ({
    id: 1,
    line_no: 1,
    product_id: 7,
    product_code: 'VT01',
    brand_id: 1,
    condition: 1,
    lot_id: null,
    to_brand_id: null,
    to_condition: null,
    qty: '1',
    note: '',
    ...patch,
  })

  it('reads the saved serials and does not send them back untouched, so the server keeps them', () => {
    const draft = lineFromDoc(savedLine({ id: 5, serial_nos: ['SN-1', 'SN-2'] }))
    expect(draft.serial_nos).toEqual(['SN-1', 'SN-2'])
    expect(draft.serials_changed).toBe(false)
    expect(sent([draft])[0]).not.toHaveProperty('serial_nos')
  })

  it('reads an old server line without serials as an empty list', () => {
    const draft = lineFromDoc(savedLine({ id: 6 }))
    expect(draft.serial_nos).toEqual([])
  })

  it('sends the edited list once, blanks and repeats dropped as the server does', () => {
    const lines = sent([line({ qty: 2, serial_nos: ['SN-1', ' sn-1 ', '', 'SN-2'], serials_changed: true })])
    expect(lines[0].serial_nos).toEqual(['SN-1', 'SN-2'])
  })

  it('sends an empty list when the user cleared every serial', () => {
    expect(sent([line({ id: 9, qty: 1, serial_nos: [], serials_changed: true })])[0].serial_nos).toEqual([])
  })

  it('clears saved serials when the doc turns into a two-step transfer (T1)', () => {
    const lines = withoutSerials([line({ id: 9, qty: 1, serial_nos: ['SN-1'] }), line({ id: 10, qty: 1 })])
    const out = sent(lines)
    expect(out[0].serial_nos).toEqual([])
    expect(out[1]).not.toHaveProperty('serial_nos')
  })

  it('counts the serials a two-step transfer will drop, and stays quiet when there is none (T4)', () => {
    expect(droppedSerialsNote([line({ serial_nos: ['SN-1', 'SN-2'] }), line({ serial_nos: ['SN-3'] })])).toContain('bỏ 3 seri')
    expect(droppedSerialsNote([line({}), line({})])).toBeNull()
  })

  it('never sends serials on a count line (the server answers 400)', () => {
    const adjust = { ...header, doc_type: ADJUSTMENT }
    const lines = sent([line({ is_count_line: true, serial_nos: ['SN-1'], serials_changed: true })], adjust)
    expect(lines[0]).not.toHaveProperty('serial_nos')
  })
})

describe('round trip of a saved line', () => {
  const serverLine = {
    id: 85,
    line_no: 1,
    product_id: 6356,
    product_code: 'NHG4680',
    brand_id: 6,
    condition: 1,
    lot_id: 12,
    lot_no: 'L-01',
    owner_type: 2,
    owner_id: 40,
    to_brand_id: null,
    to_condition: null,
    to_lot_id: null,
    qty: 4179.0,
    qty_requested: '4200',
    unit_cost: null,
    amount: null,
    entry_unit_id: null,
    entry_qty: null,
    entry_factor: 1.0,
    pack_qty: 10,
    pack_size: 420,
    source_line_id: 0,
    ref_line_id: null,
    aged_from: '2026-05-05',
    note: 'Nạp từ TỒN KHO dòng 2125',
  }

  it('keeps fields the screen does not edit (arrival date, lot, owner) instead of blanking them', () => {
    //  Lỗi thật lượt rà 11/12/2026: lưu lại phiếu tồn ban đầu làm mất `aged_from`, lô, chủ hàng của dòng.
    const header = { ...emptyHeader(RECEIPT, '2026-12-11'), company_id: 2, warehouse_id: 32 }
    const [sent] = buildDocPayload(header, [lineFromDoc(serverLine)], false).lines as Record<string, unknown>[]
    expect(sent).toMatchObject({
      id: 85,
      aged_from: '2026-05-05',
      lot_id: 12,
      owner_type: 2,
      owner_id: 40,
      qty: 4179,
      qty_requested: 4200,
      pack_qty: 10,
      pack_size: 420,
      note: 'Nạp từ TỒN KHO dòng 2125',
    })
    //  Ô trống ở máy chủ thì không gửi giá trị trống đè lên.
    expect(sent).not.toHaveProperty('to_lot_id')
    expect(sent).not.toHaveProperty('ref_line_id')
    expect(sent).not.toHaveProperty('source_line_id')
  })

  it('sends the entry unit block only when both unit and entry quantity are set', () => {
    const header = { ...emptyHeader(RECEIPT, '2026-12-11'), company_id: 2, warehouse_id: 32 }
    const half = line({ entry_unit_id: 3, entry_qty: null, qty: 7 })
    const full = line({ entry_unit_id: 3, entry_qty: 20, entry_factor: 5000, entry_unit_cost: 1500000, qty: 0 })
    const [a, b] = buildDocPayload(header, [half, full], false).lines as Record<string, unknown>[]
    expect(a).toMatchObject({ entry_unit_id: null, entry_qty: null, entry_factor: 1, qty: 7 })
    expect(a).not.toHaveProperty('entry_unit_cost')
    expect(b).toMatchObject({ entry_unit_id: 3, entry_qty: 20, entry_factor: 5000, entry_unit_cost: 1500000 })
    expect(effectiveQty(full)).toBe(100000)
  })

  it('rebuilds the per-entry-unit price from the stored unit cost', () => {
    const restored = lineFromDoc({ ...serverLine, entry_unit_id: 3, entry_qty: '20', entry_factor: '5000', unit_cost: '300' })
    expect(restored.entry_unit_cost).toBe(1500000)
    expect(effectiveQty(restored)).toBe(100000)
  })

  //  Rà lần hai 11/12/2026: 1.000.000 một thùng, hệ số 12 → máy chủ lưu đơn giá 83333.3333; nhân lại ra 999999.9996
  //  (4 số lẻ) là máy chủ trả 422 và phiếu nháp không lưu được nữa, kể cả khi chỉ sửa ghi chú.
  it('rebuilds a non-divisible per-entry-unit price with at most two decimals, preferring the stored amount', () => {
    const fromAmount = lineFromDoc({
      ...serverLine, entry_unit_id: 3, entry_qty: '10', entry_factor: '12', unit_cost: '83333.3333', amount: '10000000',
    })
    expect(fromAmount.entry_unit_cost).toBe(1000000)
    const fromCost = lineFromDoc({
      ...serverLine, entry_unit_id: 3, entry_qty: '7', entry_factor: '3', unit_cost: '33333.3333', amount: null,
    })
    expect(fromCost.entry_unit_cost).toBe(100000)
    expect(Number.isInteger(Math.round((fromCost.entry_unit_cost ?? 0) * 100))).toBe(true)
    expect(String(fromCost.entry_unit_cost).split('.')[1]?.length ?? 0).toBeLessThanOrEqual(2)
  })
})

describe('hidesBookQty', () => {
  it('is true only for a saved count line whose book quantity came back null', () => {
    expect(hidesBookQty({ id: 4, is_count_line: true, book_qty: null })).toBe(true)
    expect(hidesBookQty({ id: 4, is_count_line: true, book_qty: 0 })).toBe(false)
    //  Dòng đếm mới thêm, chưa lưu: chờ máy chủ tính, không phải bị giấu.
    expect(hidesBookQty({ is_count_line: true, book_qty: null })).toBe(false)
    expect(hidesBookQty({ id: 4, is_count_line: false, book_qty: null })).toBe(false)
  })
})

describe('mapPreviewByLine', () => {
  it('returns an empty map when there is no preview yet', () => {
    expect(mapPreviewByLine(null, 1).size).toBe(0)
    expect(mapPreviewByLine({ lines: [] }, 1).size).toBe(0)
  })

  it('reports the shortage when stock after goes negative', () => {
    const map = mapPreviewByLine(
      {
        lines: [
          { line_id: 1, line_no: 1, product_id: 7, warehouse_id: 2, brand_id: null, condition: 1, qty_before: '3', qty_change: '-5', qty_after: '-2' },
          { line_id: 2, line_no: 2, product_id: 8, warehouse_id: 2, brand_id: null, condition: 1, qty_before: 0, qty_change: 4, qty_after: 4 },
        ],
      },
      2,
    )
    expect(map.get(1)).toEqual({ before: 3, after: -2, shortage: 2 })
    expect(map.get(2)).toEqual({ before: 0, after: 4, shortage: 0 })
  })

  it('reads the sending warehouse leg of a transfer, whatever order the legs come in', () => {
    const legs = [
      { line_id: 5, line_no: 1, product_id: 7, warehouse_id: 9, brand_id: null, condition: 1, qty_before: 0, qty_change: 2, qty_after: 2 },
      { line_id: 5, line_no: 1, product_id: 7, warehouse_id: 2, brand_id: null, condition: 1, qty_before: 1, qty_change: -2, qty_after: -1 },
    ]
    expect(mapPreviewByLine({ lines: legs }, 2).get(5)).toEqual({ before: 1, after: -1, shortage: 1 })
    //  Không biết kho giao (null) thì lấy lần đổi đầu tiên, không nổ.
    expect(mapPreviewByLine({ lines: legs }, null).get(5)?.after).toBe(2)
  })

  it('keeps hidden stock (null, viewer without stock rights or out of scope) as null: a dash, never 0 or a shortage', () => {
    const map = mapPreviewByLine(
      {
        lines: [
          { line_id: 3, line_no: 1, product_id: 7, warehouse_id: 2, brand_id: null, condition: 1, qty_before: null, qty_change: '-5', qty_after: null },
        ],
      },
      2,
    )
    expect(map.get(3)).toEqual({ before: null, after: null, shortage: 0 })
    expect(formatStockQty(null)).toBe('—')
    expect(formatStockQty(0)).toBe('0')
  })
})

describe('hasBlockingErrors', () => {
  it('only errors block, warnings do not', () => {
    expect(hasBlockingErrors(null)).toBe(false)
    expect(hasBlockingErrors({ errors: [] })).toBe(false)
    expect(hasBlockingErrors({ errors: [{ rule: 'r1', level: 'error', message: 'x' }] })).toBe(true)
  })
})

describe('todayIso', () => {
  it('pads month and day', () => {
    expect(todayIso(new Date(2026, 0, 5))).toBe('2026-01-05')
  })
})

describe('count lines (kiểm kê bản nhẹ)', () => {
  const header = { ...emptyHeader(STOCK_DOC_TYPE_CODE.ADJUSTMENT, '2026-12-12'), company_id: 2, warehouse_id: 32 }

  it('tells an empty count box (not counted) apart from a count of zero', () => {
    expect(parseCountedQty('')).toBeNull()
    expect(parseCountedQty('   ')).toBeNull()
    expect(parseCountedQty('0')).toBe(0)
    expect(formatCountedQty(null)).toBe('')
    expect(formatCountedQty(0)).toBe('0')
    expect(parseCountedQty('1.250,5')).toBe(1250.5)
  })

  it('drops a typed minus sign: a count is never negative', () => {
    expect(parseCountedQty('-5')).toBe(5)
  })

  it('computes the difference only for count lines that have both a count and a book quantity', () => {
    expect(countDiff({ is_count_line: true, book_qty: 100, counted_qty: 95 })).toBe(-5)
    expect(countDiff({ is_count_line: true, book_qty: 100, counted_qty: 0 })).toBe(-100)
    expect(countDiff({ is_count_line: true, book_qty: 0.1, counted_qty: 0.3 })).toBe(0.2)   // không để lẻ số thực rò ra
    expect(countDiff({ is_count_line: true, book_qty: 100, counted_qty: null })).toBeNull()
    expect(countDiff({ is_count_line: true, book_qty: null, counted_qty: 4 })).toBeNull()
    expect(countDiff({ is_count_line: false, book_qty: 100, counted_qty: 95 })).toBeNull()
  })

  it('round-trips a saved count line and sends the flag plus the count, keeping null as not counted', () => {
    const line = lineFromDoc({
      id: 9, line_no: 1, product_id: 3, product_code: 'NHD', brand_id: null, condition: 1, lot_id: null, to_brand_id: null,
      to_condition: null, qty: '-5.000', note: '', book_qty: '100.000', counted_qty: null, is_count_line: true,
    })
    expect(line).toMatchObject({ is_count_line: true, book_qty: 100, counted_qty: null })
    const sent = buildDocPayload(header, [line], false).lines as Record<string, unknown>[]
    expect(sent[0]).toMatchObject({ id: 9, is_count_line: true, counted_qty: null })
    const counted = buildDocPayload(header, [{ ...line, counted_qty: 0 }], false).lines as Record<string, unknown>[]
    expect(counted[0].counted_qty).toBe(0)
  })

  it('reads a count line whose qty and book quantity the server hides (null) without crashing, as hidden', () => {
    //  Máy chủ lượt 4 (924319b28): kho ngoài phạm vi xem tồn thì dòng đếm về `qty` null và `book_qty` null.
    const line = lineFromDoc({
      id: 9, line_no: 1, product_id: 3, product_code: 'NHD', brand_id: null, condition: 1, lot_id: null, to_brand_id: null,
      to_condition: null, qty: null, note: '', book_qty: null, counted_qty: '7', is_count_line: true,
    })
    expect(line).toMatchObject({ is_count_line: true, book_qty: null, counted_qty: 7 })
    expect(hidesBookQty(line)).toBe(true)
    expect(countDiff(line)).toBeNull()
  })

  it('never sends a count for a manual line, nor count keys on other doc types', () => {
    const manual = emptyLine({ product_id: 3, qty: -2, counted_qty: 7 })
    const sent = buildDocPayload(header, [manual], false).lines as Record<string, unknown>[]
    expect(sent[0]).toMatchObject({ is_count_line: false, counted_qty: null, qty: -2 })
    const issue = { ...header, doc_type: STOCK_DOC_TYPE_CODE.ISSUE }
    const issued = buildDocPayload(issue, [emptyLine({ product_id: 3, qty: 2, is_count_line: true, counted_qty: 4 })], false)
      .lines as Record<string, unknown>[]
    expect(issued[0]).not.toHaveProperty('counted_qty')
    expect(issued[0]).not.toHaveProperty('is_count_line')
  })
})

//  Quy đổi đơn vị đợt 2 (hợp đồng mục 4): dòng phiếu lập tay nhập theo Thùng sửa tay số vào kho, hay không có quy cách.
describe('lines entered by pack size', () => {
  const header = { ...emptyHeader(RECEIPT, '2026-12-23'), company_id: 1, warehouse_id: 2 }
  const carton = (patch: Partial<StockDocLineDraft>) =>
    line({ unit_name: 'Chai', entry_unit_id: 3, entry_unit_name: 'Thùng', entry_qty: 10, entry_factor: 24, qty: 240, ...patch })
  const sent = (draft: StockDocLineDraft) => (buildDocPayload(header, [draft], false).lines as Record<string, unknown>[])[0]

  it('shows 10 × 24 until hand-fixed, then the typed number', () => {
    expect(effectiveQty(carton({ qty: 0 }))).toBe(240)
    expect(effectiveQty(carton({ qty: 238, qty_overridden: true }))).toBe(238)
    expect(effectiveQty(carton({ entry_unit_name: 'Kiện', entry_qty: 3, entry_factor: null, qty: 2150 }))).toBe(2150)
  })

  it('sends the hand-fixed number with its flag, and no flag when the machine computes', () => {
    expect(sent(carton({ qty: 238, qty_overridden: true }))).toMatchObject({ qty: 238, entry_qty: 10, entry_factor: 24, qty_overridden: true })
    expect(sent(carton({}))).toMatchObject({ entry_factor: 24, qty_overridden: false })
  })

  it('sends a null pack size with the typed total for a bale without one, and null when none was picked yet', () => {
    expect(sent(carton({ entry_qty: 3, entry_factor: null, qty: 2150 }))).toMatchObject({ qty: 2150, entry_factor: null, qty_overridden: true })
    expect(sent(carton({ entry_factor: 0 }))).toMatchObject({ entry_factor: null, qty_overridden: false })
  })

  it('sends no flag for a line typed straight in the stock unit', () => {
    expect(sent(line({ qty: 5 }))).not.toHaveProperty('qty_overridden')
  })

  it('reads the flag, a missing pack size and the shortage text back from the server', () => {
    const base = { id: 9, line_no: 1, product_id: 7, product_code: 'VT01', brand_id: null, condition: 1, lot_id: null, to_brand_id: null, to_condition: null, note: '' }
    const fixed = lineFromDoc({
      ...base,
      qty: '238',
      entry_unit_id: 3,
      entry_qty: '10',
      entry_factor: '24',
      qty_overridden: true,
      pack_diff_text: 'Thiếu 2 Chai so với 10 Thùng × 24',
    } as StockDocLine)
    expect(fixed).toMatchObject({ entry_factor: 24, qty_overridden: true, pack_diff_text: 'Thiếu 2 Chai so với 10 Thùng × 24' })
    const bale = lineFromDoc({ ...base, qty: '2150', entry_unit_id: 4, entry_qty: '3', entry_factor: null, qty_overridden: true } as StockDocLine)
    expect(bale.entry_factor).toBeNull()
    expect(effectiveQty(bale)).toBe(2150)
    expect(lineFromDoc({ ...base, qty: '5' } as StockDocLine).entry_factor).toBe(1)
  })
})

describe('isAutoPoReceipt', () => {
  const doc = { is_auto: true, source_type: 1, doc_type: 1, status: 2, reverses_doc_id: null }
  it('is true only for a posted auto receipt from a purchase order that is not a reversal', () => {
    expect(isAutoPoReceipt(doc)).toBe(true)
    expect(isAutoPoReceipt({ ...doc, is_auto: false })).toBe(false)
    expect(isAutoPoReceipt({ ...doc, source_type: 5 })).toBe(false)
    expect(isAutoPoReceipt({ ...doc, doc_type: 4 })).toBe(false)
    expect(isAutoPoReceipt({ ...doc, status: 1 })).toBe(false)
    expect(isAutoPoReceipt({ ...doc, status: 3 })).toBe(false)
    expect(isAutoPoReceipt({ ...doc, reverses_doc_id: 9 })).toBe(false)
    expect(isAutoPoReceipt(null)).toBe(false)
  })
})
