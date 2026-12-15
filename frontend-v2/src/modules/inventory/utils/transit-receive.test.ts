import { describe, expect, it } from 'vitest'

import { STOCK_DOC_STATUS_CODE, TRANSIT_SHORTAGE_ACTION_CODE } from '@/shared/constants/statuses'
import type { StockDocLine, TransitLine } from '../types/stock-doc'
import {
  buildReceivePayload,
  buildReceiveRows,
  fillAllUsable,
  lastUsableSubId,
  receiveFormError,
  receiveRowError,
  shortageOf,
  summarizeReceive,
  type ReceiveRow,
  type ReceiveRowInput,
} from './transit-receive'

const { IN_TRANSIT, LOSS } = TRANSIT_SHORTAGE_ACTION_CODE

function transitLine(patch: Partial<TransitLine>): TransitLine {
  return { line_id: 1, sent_qty: '1000', received_qty: '0', defect_qty: '0', lost_qty: '0', remaining_qty: '1000', ...patch }
}

function docLine(id: number, code: string): StockDocLine {
  return {
    id,
    line_no: id,
    product_id: id,
    product_code: code,
    product_name: `Hàng ${code}`,
    unit_name: 'Cái',
    brand_id: null,
    condition: 1,
    lot_id: null,
    to_brand_id: null,
    to_condition: null,
    qty: '0',
    note: '',
  }
}

const bottle: ReceiveRow = { lineId: 1, lineNo: 1, productCode: 'CHT0151', productName: 'Vỏ chai', unitName: 'Cái', sent: 1000, done: 0, remaining: 1000 }
const cap: ReceiveRow = { ...bottle, lineId: 2, lineNo: 2, productCode: 'NAP0043' }
const closed: ReceiveRow = { ...bottle, lineId: 3, lineNo: 3, remaining: 0, done: 1000 }
const input = (usable: number | null, defect: number | null = null, shortageAction: number | null = null): ReceiveRowInput => ({
  usable,
  defect,
  shortageAction,
})

describe('buildReceiveRows', () => {
  it('joins product names and derives what was already received', () => {
    const rows = buildReceiveRows([transitLine({ line_id: 1, remaining_qty: '20' })], [docLine(1, 'CHT0151')])
    expect(rows[0]).toMatchObject({ productCode: 'CHT0151', sent: 1000, done: 980, remaining: 20 })
  })

  it('never shows a negative remaining quantity from bad server data', () => {
    const rows = buildReceiveRows([transitLine({ remaining_qty: '-5' })], [])
    expect(rows[0].remaining).toBe(0)
    expect(rows[0].productCode).toBe('')
  })
})

describe('receiveRowError', () => {
  it('blocks receiving more than what is left, at the line', () => {
    expect(receiveRowError(bottle, input(990, 20))).toMatch(/Nhận vượt/)
  })

  it('requires a choice for the shortage and accepts either choice', () => {
    expect(receiveRowError(bottle, input(980))).toMatch(/Chọn cách/)
    expect(receiveRowError(bottle, input(980, null, IN_TRANSIT))).toBeNull()
    expect(receiveRowError(bottle, input(980, null, LOSS))).toBeNull()
  })

  it('needs no choice when usable plus defect covers the line', () => {
    expect(receiveRowError(bottle, input(990, 10))).toBeNull()
  })

  it('ignores lines already fully received', () => {
    expect(receiveRowError(closed, input(5))).toBeNull()
  })

  it('leaves an untouched line alone: it simply stays in transit this time', () => {
    expect(receiveRowError(bottle, input(null))).toBeNull()
  })

  it('treats a typed zero as touched, so the shortage still needs a choice', () => {
    expect(receiveRowError(bottle, input(0))).toMatch(/Chọn cách/)
  })
})

describe('receiveFormError', () => {
  it('refuses a submission with no number at all (accidental confirm)', () => {
    expect(receiveFormError([bottle, cap], new Map())).toMatch(/Chưa nhập số/)
  })

  it('refuses when every line is merely marked still in transit', () => {
    const inputs = new Map([[1, input(null, null, IN_TRANSIT)]])
    expect(receiveFormError([bottle], inputs)).toMatch(/Chưa nhập số/)
  })

  it('allows writing the whole line off as loss without any received quantity', () => {
    const inputs = new Map([[1, input(null, null, LOSS)]])
    expect(receiveFormError([bottle], inputs)).toBeNull()
  })

  it('reports red lines and a trip that is already fully received', () => {
    expect(receiveFormError([bottle], new Map([[1, input(1001)]]))).toMatch(/báo đỏ/)
    expect(receiveFormError([closed], new Map())).toMatch(/đã nhận đủ/)
  })
})

describe('fillAllUsable', () => {
  it('fills usable with the remaining quantity on every open line and clears defects', () => {
    const filled = fillAllUsable([bottle, closed])
    expect(filled.get(1)).toEqual(input(1000))
    expect(filled.has(3)).toBe(false)
    expect(receiveFormError([bottle, closed], filled)).toBeNull()
  })
})

describe('buildReceivePayload', () => {
  it('sends open lines only, and the shortage action only when something is short', () => {
    const inputs = new Map([
      [1, input(980, null, LOSS)],
      [2, input(990, 10, LOSS)], //  đủ rồi: cách xử lý chọn thừa không gửi
    ])
    const payload = buildReceivePayload([bottle, cap, closed], inputs, { docDate: '2026-12-16', toSubId: 77, note: '  vỡ 20  ' })
    expect(payload).toEqual({
      doc_date: '2026-12-16',
      to_sub_id: 77,
      note: 'vỡ 20',
      lines: [
        { line_id: 1, usable_qty: 980, defect_qty: 0, shortage_action: LOSS },
        { line_id: 2, usable_qty: 990, defect_qty: 10, shortage_action: null },
      ],
    })
  })

  it('does not send lines the keeper did not touch', () => {
    const payload = buildReceivePayload([bottle, cap], new Map([[2, input(1000)]]), { docDate: '', toSubId: 1, note: '' })
    expect(payload.lines.map((line) => line.line_id)).toEqual([2])
  })

  it('omits an empty date so the server uses today', () => {
    expect(buildReceivePayload([bottle], new Map([[1, input(1000)]]), { docDate: '', toSubId: 1, note: '' }).doc_date).toBeUndefined()
  })
})

describe('summarizeReceive', () => {
  it('splits the trip into usable, defect, loss and still in transit', () => {
    const inputs = new Map([
      [1, input(980, null, LOSS)],
      [2, input(985, 10, IN_TRANSIT)],
    ])
    expect(summarizeReceive([bottle, cap], inputs)).toEqual({ usable: 1965, defect: 10, loss: 20, inTransit: 5, undecided: 0 })
    expect(shortageOf(cap, input(985, 10))).toBe(5)
  })

  //  Bấm thử 15/12: gõ số còn thiếu mà chưa chọn cách, tóm tắt không được ghi là *vẫn đang đi*.
  it('keeps a typed shortage without a choice apart from still in transit, untouched lines stay in transit', () => {
    const inputs = new Map([[1, input(980, null, null)]])
    expect(summarizeReceive([bottle, cap], inputs)).toMatchObject({ usable: 980, inTransit: 1000, undecided: 20 })
  })
})

describe('lastUsableSubId (bấm thử 15/12)', () => {
  const subs = [
    { id: 71, name: 'Bao bì' },
    { id: 72, name: 'Nguyên liệu' },
  ]
  const posted = STOCK_DOC_STATUS_CODE.POSTED
  const cancelled = STOCK_DOC_STATUS_CODE.CANCELLED

  it('takes the usable sub of the newest posted receive, skipping the defect doc of the same receive', () => {
    const followups = [
      { id: 1, to_warehouse_name: 'Nguyên liệu', posted_at: '2026-12-15T07:00:00', status: posted },
      { id: 2, to_warehouse_name: 'Bao bì', posted_at: '2026-12-15T08:00:00', status: posted },
      { id: 3, to_warehouse_name: 'Lỗi', posted_at: '2026-12-15T08:00:00', status: posted },
    ]
    expect(lastUsableSubId(followups, subs)).toBe(71)
  })

  it('ignores cancelled receives', () => {
    const followups = [
      { id: 1, to_warehouse_name: 'Nguyên liệu', posted_at: '2026-12-15T07:00:00', status: posted },
      { id: 2, to_warehouse_name: 'Bao bì', posted_at: '2026-12-15T08:00:00', status: cancelled },
    ]
    expect(lastUsableSubId(followups, subs)).toBe(72)
  })

  it('does not guess when the name matches two subs or none', () => {
    const twins = [...subs, { id: 73, name: 'Bao bì' }]
    expect(lastUsableSubId([{ id: 1, to_warehouse_name: 'Bao bì', posted_at: null, status: posted }], twins)).toBeNull()
    expect(lastUsableSubId([{ id: 1, to_warehouse_name: 'Thành phẩm', posted_at: null, status: posted }], subs)).toBeNull()
    expect(lastUsableSubId([], subs)).toBeNull()
  })

  //  K5: máy chủ đã trả `to_warehouse_id`; so theo id thì hai kho con trùng tên vẫn chọn đúng.
  it('matches by to_warehouse_id first, even when two subs share the name', () => {
    const twins = [
      { id: 81, name: 'Bao bì' },
      { id: 82, name: 'Bao bì' },
    ]
    const followups = [{ id: 1, to_warehouse_id: 82, to_warehouse_name: 'Bao bì', posted_at: '2026-12-15T08:00:00', status: posted }]
    expect(lastUsableSubId(followups, twins)).toBe(82)
  })

  it('skips a receive whose id is not a usable sub (the defect doc) and does not fall back to its name', () => {
    const followups = [
      { id: 1, to_warehouse_id: 71, to_warehouse_name: 'Bao bì', posted_at: '2026-12-15T07:00:00', status: posted },
      //  Id 99 là kho con Lỗi (không trong `subs`) dù tên trùng một kho con dùng được: không được lấy theo tên.
      { id: 2, to_warehouse_id: 99, to_warehouse_name: 'Nguyên liệu', posted_at: '2026-12-15T08:00:00', status: posted },
    ]
    expect(lastUsableSubId(followups, subs)).toBe(71)
  })

  it('falls back to the name when the server sends no id (null or 0)', () => {
    expect(lastUsableSubId([{ id: 1, to_warehouse_id: null, to_warehouse_name: 'Nguyên liệu', posted_at: null, status: posted }], subs)).toBe(72)
    expect(lastUsableSubId([{ id: 1, to_warehouse_id: 0, to_warehouse_name: 'Bao bì', posted_at: null, status: posted }], subs)).toBe(71)
  })
})
