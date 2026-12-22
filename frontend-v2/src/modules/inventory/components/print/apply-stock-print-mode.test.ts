import { describe, expect, it } from 'vitest'

import { resolveCommonPrintMode } from '@/shared/print/print-modes'
import {
  applyCellsMode,
  buildColumnTotals,
  buildDateLine,
  buildInfoGroups,
  buildNumberLine,
  buildSheetColumns,
  buildSignDateLine,
  buildSourceLine,
  buildSubtitle,
  isDenseTable,
  lotExpiryNote,
  readLineValue,
} from './apply-stock-print-mode'
import { makeLine, makePrint, makeSheet, makeTransitPair, PAIR_CELLS } from './stock-print-fixture'

const SIGNED = resolveCommonPrintMode('normal-signed')
const UNSIGNED = resolveCommonPrintMode('normal-unsigned')
const TAX = resolveCommonPrintMode('tax')

function rowsOf(groups: ReturnType<typeof buildInfoGroups>) {
  return Object.fromEntries(groups.flatMap((group) => group.rows).map((row) => [row.label, row.value]))
}

describe('applyCellsMode (mục 13.3, ô ký)', () => {
  it('signed mode keeps name, image and time, but never the creator time', () => {
    const cells = applyCellsMode(
      [{ ...PAIR_CELLS[0], signed_at: '2026-12-15T07:55:00' }, PAIR_CELLS[1]],
      SIGNED,
    )
    expect(cells[0]).toMatchObject({ name: 'Phạm Thu Hà', signature: '/sig/ha.png', signed_at: null })
    expect(cells[1]).toMatchObject({ name: 'Nguyễn Văn An', signed_at: '2026-12-15T08:40:00+07:00' })
  })

  it.each([
    ['unsigned', UNSIGNED],
    ['tax', TAX],
  ])('%s mode blanks name, image and time but keeps every cell label', (_name, mode) => {
    const cells = applyCellsMode(PAIR_CELLS, mode)
    expect(cells.map((cell) => cell.role)).toEqual([
      'Người lập',
      'Thủ kho xuất',
      'Thủ kho nhập',
      'Kế toán',
      'Trưởng bộ phận',
    ])
    expect(cells.every((cell) => !cell.name && !cell.signature && cell.signed_at === null)).toBe(true)
  })
})

describe('buildSheetColumns', () => {
  const pair = makeTransitPair()
  const receipt = pair.sheets[1]

  it('tax mode drops line notes and the shortage column; normal modes keep them', () => {
    const options = { template: 6, showValue: true, hasBrandChange: true }
    const normal = buildSheetColumns(receipt, { ...options, mode: UNSIGNED }).map((c) => c.key)
    const tax = buildSheetColumns(receipt, { ...options, mode: TAX }).map((c) => c.key)
    expect(normal).toEqual(expect.arrayContaining(['note', 'shortage_action_label']))
    expect(tax).not.toContain('note')
    expect(tax).not.toContain('shortage_action_label')
    expect(tax).toContain('usable_qty')
  })

  it('drops money columns when prices are off, and the brand column when no line changes brand', () => {
    const keys = buildSheetColumns(receipt, { template: 6, mode: SIGNED, showValue: false, hasBrandChange: false })
      .map((c) => c.key)
    expect(keys).not.toContain('unit_cost')
    expect(keys).not.toContain('amount')
    expect(keys).not.toContain('brand_label')
  })

  it('labels the quantity column per template', () => {
    const sheet = makeSheet()
    const label = (template: number) =>
      buildSheetColumns(sheet, { template, mode: SIGNED, showValue: true, hasBrandChange: false }).find(
        (c) => c.key === 'qty',
      )?.label
    expect(label(1)).toBe('SL thực xuất')
    expect(label(2)).toBe('SL thực nhập')
    expect(label(8)).toBe('Số lượng')
  })

  it('totals use the server totals and leave an all-empty column blank (draft actual qty)', () => {
    const sheet = makeSheet({ lines: [makeSheet().lines[0], { ...makeSheet().lines[0], no: 2, qty: null }] })
    const columns = buildSheetColumns({ ...sheet, total_qty: null }, {
      template: 8,
      mode: SIGNED,
      showValue: true,
      hasBrandChange: false,
    })
    const totals = buildColumnTotals({ ...sheet, total_qty: null }, columns)
    expect(totals[columns.findIndex((c) => c.key === 'qty')]).toBe(1000)
    const draft = { ...sheet, total_qty: null, lines: sheet.lines.map((line) => ({ ...line, qty: null })) }
    expect(buildColumnTotals(draft, columns)[columns.findIndex((c) => c.key === 'qty')]).toBeNull()
  })
})

describe('đầu tờ theo chế độ', () => {
  const pair = makeTransitPair()

  it('tax mode keeps number_line, drops related_line, the receive note and the trip subtitle', () => {
    expect(buildNumberLine(pair, pair.sheets[1], SIGNED)).toBe('PC20140 · nhận: PC20151, PC20152 · hao hụt: PX20153')
    expect(buildNumberLine(pair, pair.sheets[1], TAX)).toBe('PC20140')
    expect(buildSubtitle(pair.sheets[1], UNSIGNED)).toContain('chuyến PC20140')
    expect(buildSubtitle(pair.sheets[1], TAX)).toBe('')
    expect(rowsOf(buildInfoGroups(pair, pair.sheets[1], SIGNED))['Lý do']).toContain('Lúc nhận: 20 vỏ chai vỡ')
    expect(rowsOf(buildInfoGroups(pair, pair.sheets[1], TAX))['Lý do']).toBe('Chuyển kho')
  })

  it('real server data: bare date gets *Ngày*, inbound warehouse from to_label, receive note not repeated', () => {
    const plain = makePrint()
    expect(buildDateLine(plain, makeSheet({ date_line: '15/12/2026' }))).toBe('Ngày 15/12/2026')
    expect(buildDateLine(plain, makeSheet({ date_line: 'Ngày nhận 16/12/2026' }))).toBe('Ngày nhận 16/12/2026')
    expect(buildDateLine(plain, makeSheet({ key: 'receipt', date_line: '16/12/2026' }))).toBe('Ngày nhận 16/12/2026')
    //  Máy chủ (334f4bd3f) gửi kho nhận của phiếu nhập ở `to_label`.
    const inbound = makePrint({ template: 2, from_label: 'ADU › Hàng DEGO', to_label: 'ADU › Hàng DEGO' })
    expect(rowsOf(buildInfoGroups(inbound, makeSheet(), SIGNED))['Nhập tại kho']).toBe('ADU › Hàng DEGO')
    const receipt = { ...pair, doc: { ...pair.doc, note: 'TT1512C nhan lan 1' } }
    const sheet = { ...pair.sheets[1], receive_note: 'TT1512C nhan lan 1' }
    expect(rowsOf(buildInfoGroups(receipt, sheet, SIGNED))['Lý do']).toBe('Chuyển kho · TT1512C nhan lan 1')
    //  Ghi chú gửi chỉ CHỨA ghi chú nhận (bộ hai tờ in từ phiếu gửi): vẫn in dòng lúc nhận.
    const send = { ...pair, doc: { ...pair.doc, note: 'Giao 20 thùng, vỡ 2' } }
    expect(rowsOf(buildInfoGroups(send, { ...sheet, receive_note: 'vỡ 2' }, SIGNED))['Lý do']).toBe(
      'Chuyển kho · Giao 20 thùng, vỡ 2 · Lúc nhận: vỡ 2',
    )
  })

  it('template 7 joins the two condition fields in one column; template 5 sale price is a money column', () => {
    const sheet = makeSheet({
      columns: ['no', 'condition_label', 'to_condition_label', 'qty', 'sale_price', 'sale_amount'],
      lines: [{ ...makeSheet().lines[0], condition_label: 'Dùng được', to_condition_label: 'Lỗi' }],
    })
    const columns = buildSheetColumns(sheet, { template: 7, mode: SIGNED, showValue: true, hasBrandChange: false })
    expect(columns.map((c) => c.label)).toEqual(['STT', 'Tình trạng hàng trước → sau', 'Số lượng', 'Đơn giá bán', 'Thành tiền bán'])
    expect(readLineValue(sheet.lines[0], 'condition_label')).toBe('Dùng được → Lỗi')
    const noPrice = buildSheetColumns(sheet, { template: 5, mode: SIGNED, showValue: false, hasBrandChange: false })
    expect(noPrice.map((c) => c.key)).toEqual(['no', 'condition_label', 'qty'])
  })

  it('a draft prints (nháp) once after the number and the date, and a handwritten sign date', () => {
    const draft = makePrint({ doc: { ...makePrint().doc, is_draft: true } })
    const sheet = makeSheet({ number_line: 'Số: PC20140 (nháp)' })
    expect(buildNumberLine(draft, sheet, SIGNED)).toBe('PC20140 (nháp)')
    expect(buildDateLine(draft, sheet)).toBe('Ngày 15/12/2026 (nháp)')
    expect(buildSignDateLine(draft, sheet)).toBe('Ngày ..... tháng ..... năm 20.....')
    expect(buildSignDateLine(makePrint(), sheet)).toBe('Ngày 15 tháng 12 năm 2026')
  })

  it('tax mode empties the people lines (labels kept) and cuts the reason to the type name', () => {
    const signed = rowsOf(buildInfoGroups(pair, pair.sheets[0], SIGNED))
    const tax = rowsOf(buildInfoGroups(pair, pair.sheets[0], TAX))
    expect(signed['Người lập']).toBe('Phạm Thu Hà')
    expect(signed['Lý do']).toBe('Chuyển kho · Chuẩn bị bao bì cho đơn IDA làm tại AGRI')
    expect(tax).toMatchObject({ 'Người lập': '', 'Bộ phận': '', 'Chức vụ': '', 'Lý do': 'Chuyển kho' })
    expect(tax['Kho xuất']).toBe('DEGOCT › Bao bì')
    expect(tax['Tài xế']).toBe('Lê Văn Sáu')
  })

  it('the receipt sheet shows the real receiving subs as Kho nhập', () => {
    expect(rowsOf(buildInfoGroups(pair, pair.sheets[1], SIGNED))['Kho nhập']).toBe('AGRI › Hàng DEGO; AGRI › Lỗi')
  })

  it('source line joins source code and invoice, dots when empty', () => {
    expect(buildSourceLine(makePrint())).toMatch(/^\.+$/)
    const doc = { ...makePrint().doc, source_code: 'DMH00530', invoice_no: '0001234' }
    expect(buildSourceLine(makePrint({ doc }))).toBe('DMH00530 · HĐ 0001234')
  })
})

describe('group receipt print (bao-CR-810, plan 261216 mục 2.3)', () => {
  //  In phiếu gốc của nhóm phiếu nhập tách theo kho con: máy chủ chèn cột `target_sub_name` sau ĐVT, dòng *gồm: PN..*.
  const sheet = makeSheet({
    columns: ['no', 'product_code', 'product_name', 'unit_name', 'target_sub_name', 'qty'],
    related_line: 'gồm: PN00101, PN00102',
    lines: [],
  })

  it('labels the sub column Ngăn nhận in normal mode and reads the line value', () => {
    const columns = buildSheetColumns(sheet, { template: 1, mode: SIGNED, showValue: false, hasBrandChange: false })
    expect(columns.find((column) => column.key === 'target_sub_name')?.label).toBe('Ngăn nhận')
    expect(readLineValue(makeLine({ target_sub_name: 'Bao bì' }), 'target_sub_name')).toBe('Bao bì')
  })

  it('drops the sub column and the group number line in tax mode', () => {
    const columns = buildSheetColumns(sheet, { template: 1, mode: TAX, showValue: false, hasBrandChange: false })
    expect(columns.map((column) => column.key)).not.toContain('target_sub_name')
    expect(buildNumberLine(makePrint({ sheets: [sheet] }), sheet, TAX)).not.toContain('gồm')
    expect(buildNumberLine(makePrint({ sheets: [sheet] }), sheet, SIGNED)).toContain('gồm: PN00101, PN00102')
  })
})

/** Plan lô bước 11: cột *Số lô*, *Hạn dùng* trên bản in; mẫu 6, 7 giữ cột *Số lô* kể cả khi trống để ghi tay. */
describe('lot columns', () => {
  const REQUEST = ['no', 'product_name', 'product_code', 'unit_name', 'qty', 'unit_cost', 'amount', 'note']
  const DEFECT = ['no', 'product_code', 'product_name', 'unit_name', 'qty', 'lot_no', 'unit_cost', 'amount', 'note']
  const withLot = makeLine({ no: 1, lot_no: 'L2610-01', exp_date: '2028-10-05' })
  const lotOnly = makeLine({ no: 1, lot_no: 'L2610-01', exp_date: null })
  const noLot = makeLine({ no: 2, lot_no: '', exp_date: null })
  const keys = (template: number, columns: string[], lines: ReturnType<typeof makeLine>[], over = {}) =>
    buildSheetColumns(makeSheet({ columns, lines }), { template, mode: UNSIGNED, showValue: true, hasBrandChange: false, ...over }).map((c) => c.key)

  it.each([1, 2, 3, 4, 5, 8])('template %i gets both columns before the money ones, only when a line has a lot', (template) => {
    expect(keys(template, REQUEST, [noLot, withLot])).toEqual(['no', 'product_name', 'product_code', 'unit_name', 'qty', 'lot_no', 'exp_date', 'unit_cost', 'amount', 'note'])
    expect(keys(template, REQUEST, [noLot])).toEqual(REQUEST)
  })

  it('puts them last when the sheet has no money or note column, and before the note when prices are off', () => {
    expect(keys(1, ['no', 'qty'], [withLot])).toEqual(['no', 'qty', 'lot_no', 'exp_date'])
    expect(keys(1, REQUEST, [withLot], { showValue: false }).slice(-3)).toEqual(['lot_no', 'exp_date', 'note'])
  })

  it('leaves the expiry column out when no line has a date, or the server does not send it', () => {
    expect(keys(1, REQUEST, [lotOnly])).not.toContain('exp_date')
    expect(keys(1, REQUEST, [makeLine({ no: 1, lot_no: 'L1', exp_date: undefined })])).toContain('lot_no')
    expect(keys(1, REQUEST, [makeLine({ no: 1, lot_no: 'L1', exp_date: undefined })])).not.toContain('exp_date')
  })

  it('template 7 keeps an empty lot column for handwriting, and adds the expiry column only with a date', () => {
    expect(keys(7, DEFECT, [noLot])).toEqual(DEFECT)
    expect(keys(7, DEFECT, [withLot])).toEqual(['no', 'product_code', 'product_name', 'unit_name', 'qty', 'lot_no', 'exp_date', 'unit_cost', 'amount', 'note'])
  })

  it('template 6 keeps its columns and writes the expiry date under the lot number', () => {
    const [issue] = makeTransitPair().sheets
    expect(keys(6, issue.columns, [noLot], { hasBrandChange: true })).toEqual(issue.columns)
    expect(keys(6, issue.columns, [withLot], { hasBrandChange: true })).toEqual(issue.columns)
    expect(lotExpiryNote(withLot, 6)).toBe('HSD 05/10/2028')
    expect(lotExpiryNote(noLot, 6)).toBe('')
    expect(lotExpiryNote(withLot, 7)).toBe('')
  })

  it('shrinks only a wide table that has a lot; sheets without lots keep their size', () => {
    const wide = Array.from({ length: 13 }, (_, i) => ({ key: `c${i}`, label: '', kind: 'text' as const }))
    expect(isDenseTable(makeSheet({ lines: [noLot, withLot] }), wide)).toBe(true)
    expect(isDenseTable(makeSheet({ lines: [noLot] }), wide)).toBe(false)
    expect(isDenseTable(makeSheet({ lines: [withLot] }), wide.slice(1))).toBe(false)
  })
})
