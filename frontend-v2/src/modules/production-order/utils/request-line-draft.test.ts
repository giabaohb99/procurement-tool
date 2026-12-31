import { describe, expect, it } from 'vitest'

import type { ProductionRequestLine } from '../types/production-request'

import {
  applyProduct,
  boxText,
  cartonRemainderText,
  expectedCountText,
  duplicateRequestLine,
  emptyRequestLine,
  leadDays,
  parseLineErrors,
  setBottleQty,
  setCartonQty,
  setPackSize,
  toRequestLineDraft,
  toRequestLineInput,
  validateRequestLine,
} from './request-line-draft'

const product = {
  id: 1,
  code: 'HH-A',
  name: 'Hàng mẫu A',
  legal_name: 'Tên pháp lý A',
  category_name: 'Bột',
  unit_name: 'Gói',
  pack_size: 100,
}

/** Dòng yêu cầu đã lưu như máy chủ trả, chỉ đổi vài ô. */
function savedLine(overrides: Partial<ProductionRequestLine>): ProductionRequestLine {
  return {
    ...toRequestLineInput(emptyRequestLine()),
    id: 5,
    line_no: 1,
    product_id: 1,
    product_code: 'HH-A',
    product_name: 'Hàng mẫu A',
    legal_name: '',
    category_name: '',
    unit_id: null,
    unit_name: 'Chai',
    lead_days: null,
    pack_size: 0,
    qty_carton: '0',
    qty: '0',
    need_date: null,
    wish_processor_name: '',
    qty_ordered: '0',
    qty_produced: '0',
    qty_received: '0',
    qty_skipped: '0',
    qty_remaining: '0',
    blocked_statuses: [],
    ...overrides,
  }
}

describe('dòng yêu cầu đang gõ', () => {
  it('nhân bản dòng: khóa mới, bỏ id, chép mọi ô kể cả ngày', () => {
    const source = { ...applyProduct(emptyRequestLine(), product), id: 9, qty_carton: 4, need_date: '2027-01-15', note: 'ghi chú' }
    const copy = duplicateRequestLine(source)
    expect(copy.key).not.toBe(source.key)
    expect(copy).toEqual({ ...source, key: copy.key, id: null })
  })

  describe('ba ô số lượng tính qua lại (plan điều 59)', () => {
    const pack20 = { ...emptyRequestLine(), pack_size: 20 }

    it('quy cách 20: gõ 12 thùng ra 240 chai, chia hết thì không có ghi chú lẻ', () => {
      const line = setCartonQty(pack20, 12)
      expect(line).toMatchObject({ qty_carton: 12, qty: 240, qty_source: 'carton' })
      expect(cartonRemainderText(line)).toBe('')
    })

    it('quy cách 20: gõ 250 chai ra 12,5 thùng, ghi chú 12 thùng lẻ 10', () => {
      const line = setBottleQty(pack20, 250)
      expect(line).toMatchObject({ qty: 250, qty_carton: 12.5, qty_source: 'qty' })
      expect(cartonRemainderText(line)).toBe('12 thùng lẻ 10')
    })

    it('1.000 chai quy cách 12: gửi đúng 1.000 chai, số thùng làm tròn ba số lẻ', () => {
      const input = toRequestLineInput(setBottleQty({ ...emptyRequestLine(), pack_size: 12 }, 1000))
      expect(input.qty).toBe('1000')
      expect(input.qty_carton).toBe('83.333')
    })

    it('đổi quy cách: ô gõ sau cùng giữ nguyên, ô kia tính lại', () => {
      const typedBottles = setPackSize(setBottleQty(pack20, 250), 25)
      expect(typedBottles).toMatchObject({ qty: 250, qty_carton: 10 })
      const typedCartons = setPackSize(setCartonQty(pack20, 12), 24)
      expect(typedCartons).toMatchObject({ qty_carton: 12, qty: 288 })
    })

    it('chưa có quy cách: gõ riêng được cả hai ô; có quy cách thì tính theo ô gõ sau cùng', () => {
      const noPack = setBottleQty(setCartonQty(emptyRequestLine(), 5), 90)
      expect(noPack).toMatchObject({ qty_carton: 5, qty: 90, qty_source: 'qty' })
      expect(cartonRemainderText(noPack)).toBe('')
      expect(setPackSize(noPack, 30)).toMatchObject({ qty: 90, qty_carton: 3 })
    })

    it('đổi mã hàng là đổi quy cách: gõ thùng thì số chai theo quy cách mới', () => {
      const line = applyProduct(setCartonQty(emptyRequestLine(), 3), product)
      expect(line).toMatchObject({ pack_size: 100, qty_carton: 3, qty: 300 })
    })

    it('dòng đã lưu: số chai là số gốc, đổi quy cách giữ số chai; loại yêu cầu chữ cũ đọc thành mã', () => {
      const saved = toRequestLineDraft(
        savedLine({ pack_size: 20, qty_carton: '12.500', qty: '250.000', request_kind: 'Xử lý' as unknown as number }),
      )
      expect(saved).toMatchObject({ qty: 250, qty_carton: 12.5, qty_source: 'qty', request_kind: 2 })
      expect(setPackSize(saved, 10)).toMatchObject({ qty: 250, qty_carton: 25 })
    })

    it('dòng lưu lúc chưa có quy cách, chỉ có 5 thùng: mở lại gõ quy cách 20 thì giữ 5 thùng, ra 100 chai', () => {
      const line = toRequestLineDraft(savedLine({ pack_size: 0, qty_carton: '5.000', qty: '0.000' }))
      expect(line.qty_source).toBe('carton')
      expect(setPackSize(line, 20)).toMatchObject({ qty_carton: 5, qty: 100 })
    })
  })

  it('dòng phụ theo thùng: chia hết, lẻ, chưa có quy cách; đếm đơn có ngày', () => {
    expect(boxText(240, 20)).toBe('12 thùng x 20')
    expect(boxText(250, 20)).toBe('12 thùng lẻ 10')
    expect(boxText(250, 0)).toBe('chưa có quy cách')
    expect(expectedCountText({ order_count: 2, expected_date_count: 1 })).toBe('1/2 đơn có ngày')
    expect(expectedCountText({ order_count: 2, expected_date_count: 2 })).toBe('')
    expect(expectedCountText({ order_count: 1, expected_date_count: 0 })).toBe('')
    expect(expectedCountText({})).toBe('')
  })

  it('số ngày sản xuất qua năm mới, bằng 0, âm và thiếu ngày', () => {
    expect(leadDays('2026-12-26', '2027-01-20')).toBe(25)
    expect(leadDays('2026-12-26', '2026-12-26')).toBe(0)
    expect(leadDays('2026-12-26', '2026-12-20')).toBe(-6)
    expect(leadDays('2026-12-26', '')).toBeNull()
  })

  it('đổi mã hàng không làm mất ô người dùng đã gõ', () => {
    const line = { ...emptyRequestLine(), qty_carton: 7, note: 'Giao sớm' }
    expect(applyProduct(line, product)).toMatchObject({ product_id: 1, pack_size: 100, qty_carton: 7, note: 'Giao sớm' })
  })

  it('báo đủ mọi ô thiếu trong một lượt; đủ rồi thì không còn lỗi', () => {
    const empty = emptyRequestLine()
    expect(Object.keys(validateRequestLine(empty, true)).sort()).toEqual(['customer_material_note', 'need_date', 'other_material_note', 'product_id', 'qty'])
    const filled = { ...setCartonQty(applyProduct(empty, product), 1), need_date: '2027-01-20', customer_material_note: 'Không có', other_material_note: 'Không có' }
    expect(validateRequestLine(filled, true)).toEqual({})
    expect(validateRequestLine({ ...filled, pack_size: 0 }, true)).toEqual({ pack_size: 'Chưa có quy cách thùng' })
    expect(validateRequestLine({ ...filled, pack_size: 0 }, false)).toEqual({})
  })

  it('lưu nháp được thiếu số thùng và ngày; ngày trống gửi null, không gửi chuỗi rỗng', () => {
    const draft = applyProduct(emptyRequestLine(), product)
    expect(validateRequestLine(draft, false)).toEqual({})
    expect(Object.keys(validateRequestLine(emptyRequestLine(), false))).toEqual(['product_id'])
    expect(toRequestLineInput(draft).need_date).toBeNull()
  })

  it('không ghi giá thì gửi null, không gửi 0', () => {
    expect(toRequestLineInput(emptyRequestLine()).min_sale_price).toBeNull()
    expect(toRequestLineInput({ ...emptyRequestLine(), min_sale_price: 1200 }).min_sale_price).toBe('1200')
    //  Duyệt nhãn, khảo sát, hai mã dự trù ghi trên dòng đơn hàng (plan 0.14): yêu cầu không gửi.
    for (const field of ['label_approval', 'packaging_survey', 'label_plan_ref', 'semi_plan_ref']) {
      expect(toRequestLineInput(emptyRequestLine())).not.toHaveProperty(field)
    }
  })

  it('lỗi máy chủ rơi đúng dòng, đúng ô; trường lạ thì bỏ qua', () => {
    expect(
      parseLineErrors([
        { field: 'lines[1].need_date', message: 'Chưa có ngày cần hàng' },
        { field: 'lines[2].qty', message: 'Dòng 2: chưa có số lượng' },
        { field: 'lines[1].la', message: 'x' },
        { field: 'company_id', message: 'y' },
      ]),
    ).toEqual({ 0: { need_date: 'Chưa có ngày cần hàng' }, 1: { qty: 'Dòng 2: chưa có số lượng' } })
  })
})
