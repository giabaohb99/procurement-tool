import { describe, expect, it } from 'vitest'

import type { OrderDetailLine, OrderPrefillLine } from '../types/production-order'
import {
  duplicateOrderLine,
  emptyFreeLine,
  fromDetailLine,
  fromPrefillLine,
  orderLineHints,
  parseOrderErrors,
  readFieldErrors,
  toOrderLineInput,
  validateOrderLine,
} from './order-line-draft'
import { daysLeft, packText, pickProduct, typeBottles, typeCartons, typePackSize, wishMismatch } from './order-line-draft'
import { parseLineIds } from './parse-line-ids'

const prefillLine: OrderPrefillLine = {
  request_line_id: 1201,
  request_code: 'YCSX00012',
  company_id: 1,
  product_id: 1,
  product_code: 'HH-A',
  product_name: 'Hàng A',
  legal_name: '',
  unit_name: 'Chai',
  pack_size: 24,
  brand_name: 'TH',
  wish_processor_name: 'Nơi gia công 1',
  qty_remaining: '1000.000',
}

const ctx = { companyId: 1, companyName: 'Công ty A', processorName: 'Nơi gia công 1' }

describe('order-line-draft', () => {
  it('nhân bản dòng: khóa mới, bỏ id và liên kết yêu cầu, giữ mã và số', () => {
    const source = { ...fromPrefillLine(prefillLine), id: 7, receipt_count: 2, qty_sample: 3 }
    const copy = duplicateOrderLine(source)
    expect(copy.key).not.toBe(source.key)
    expect(copy).toMatchObject({
      id: null,
      request_line_id: null,
      request_code: '',
      request_company_id: null,
      qty_available: null,
      receipt_count: 0,
      product_id: 1,
      qty_ordered: 1000,
      qty_sample: 3,
    })
    expect(toOrderLineInput({ ...copy, product_id: 1 })).not.toHaveProperty('id')
    expect(copy.copied_qty).toBe(true)
    expect(orderLineHints(copy, { ...ctx, lines: [copy] })).toContain('Số đặt chép từ dòng trên, kiểm lại')
    expect(toOrderLineInput({ ...copy, product_id: 1 })).not.toHaveProperty('copied_qty')
  })

  it('dòng từ yêu cầu điền sẵn số đặt bằng số còn chờ, không nhắc gì khi khớp', () => {
    const line = fromPrefillLine(prefillLine)
    expect(line).toMatchObject({ qty_available: 1000, qty_ordered: 1000, qty_sample: 0, request_company_id: 1 })
    expect(orderLineHints(line, { ...ctx, lines: [line] })).toEqual([])
  })

  it('còn chờ âm (đã đặt vượt ở đơn khác) thì số đặt điền sẵn là 0', () => {
    expect(fromPrefillLine({ ...prefillLine, qty_remaining: '-50.000' }).qty_ordered).toBe(0)
  })

  it('nhắc vượt số theo tổng các dòng cùng một dòng yêu cầu, khác công ty, mã trùng', () => {
    const a = { ...fromPrefillLine(prefillLine), qty_ordered: 700 }
    const b = { ...fromPrefillLine(prefillLine), qty_ordered: 400 }
    const hints = orderLineHints(a, { companyId: 2, companyName: 'Công ty B', processorName: 'Nơi gia công 3', lines: [a, b] })
    expect(hints).toEqual([
      'Đặt 1.100, yêu cầu còn chờ 1.000',
      'Yêu cầu thuộc công ty khác Công ty B',
      'Mã này có ở hơn một dòng',
    ])
  })

  it('điều 34: công ty của dòng không nằm trong danh sách công ty được lập thì không nhắc khác công ty', () => {
    const line = fromPrefillLine(prefillLine)
    const base = { companyId: 2, companyName: 'Công ty B', processorName: 'Nơi gia công 1', lines: [line] }
    expect(orderLineHints(line, { ...base, allowedCompanyIds: new Set([2]) })).toEqual([])
    expect(orderLineHints(line, { ...base, allowedCompanyIds: new Set([1, 2]) })).toEqual(['Yêu cầu thuộc công ty khác Công ty B'])
  })

  it('dòng tự do không nhắc vượt số hay khác công ty', () => {
    const line = { ...emptyFreeLine(), product_id: 3, qty_ordered: 999_999 }
    expect(orderLineHints(line, { ...ctx, companyId: 2, lines: [line] })).toEqual([])
  })

  it('dòng đang sửa: đặt được = còn chờ + số dòng đang giữ; thiếu điền sẵn thì không tính', () => {
    const detail = { id: 5001, request_line_id: 1201, qty_ordered: '600.000', qty_sample: '5.000', receipt_count: 2 } as OrderDetailLine
    expect(fromDetailLine(detail, { ...prefillLine, qty_remaining: '400.000' })).toMatchObject({
      id: 5001,
      qty_available: 1000,
      qty_ordered: 600,
      qty_sample: 5,
      receipt_count: 2,
    })
    expect(fromDetailLine(detail).qty_available).toBeNull()
    //  Đã đặt vượt: yêu cầu 600, đơn đặt 700, điền sẵn trả số thô -100 nên đặt được 600 và vẫn nhắc vượt.
    const over = fromDetailLine({ ...detail, qty_ordered: '700.000' }, { ...prefillLine, qty_remaining: '-100.000' })
    expect(over.qty_available).toBe(600)
    expect(orderLineHints(over, { ...ctx, lines: [over] })).toContain('Đặt 700, yêu cầu còn chờ 600')
  })

  it('kiểm ô bắt buộc: mã hàng, số đặt lớn hơn 0, số mẫu không âm', () => {
    expect(validateOrderLine({ ...emptyFreeLine(), qty_sample: -1 })).toEqual({
      product_id: 'Chọn mã hàng',
      qty_ordered: 'Số đặt phải lớn hơn 0',
      qty_sample: 'Số mẫu không được âm',
    })
    expect(validateOrderLine(fromPrefillLine(prefillLine))).toEqual({})
  })

  it('gửi lên: dòng mới không có id, số dạng chuỗi', () => {
    expect(toOrderLineInput(fromPrefillLine(prefillLine))).toEqual({
      request_line_id: 1201,
      product_id: 1,
      qty_ordered: '1000',
      qty_sample: '0',
      pack_size: 24,
      note: '',
      label_approval: 0,
      packaging_survey: 0,
      label_plan_ref: '',
      semi_plan_ref: '',
    })
    expect(toOrderLineInput({ ...fromPrefillLine(prefillLine), id: 9 }).id).toBe(9)
  })

  it('đọc lỗi theo ô ở cả chỗ của máy chủ ERP lẫn của dữ liệu mẫu; dòng đếm từ 1', () => {
    const errors = [
      { field: 'lines[2].qty_ordered', message: 'Số đặt phải lớn hơn 0' },
      { field: 'processor_id', message: 'Chọn nơi gia công' },
      { field: 'lines[1].need_date', message: 'bỏ qua' },
      { field: 'lines[1].request_line_id', message: 'Dòng yêu cầu ngoài phạm vi' },
      { field: 'lines[0].qty_ordered', message: 'chỉ số 0 không có, bỏ qua' },
    ]
    expect(readFieldErrors({ response: { data: { error: { details: { errors } } } } })).toEqual(errors)
    expect(readFieldErrors({ response: { data: { errors } } })).toEqual(errors)
    expect(readFieldErrors(new Error('x'))).toEqual([])
    expect(parseOrderErrors(errors)).toEqual({
      lines: { 0: { product_id: 'Dòng yêu cầu ngoài phạm vi' }, 1: { qty_ordered: 'Số đặt phải lớn hơn 0' } },
      header: { processor_id: 'Chọn nơi gia công' },
    })
  })

  it('mã dòng trên đường dẫn: bỏ chữ lạ, số âm, mã trùng', () => {
    expect(parseLineIds('12, 13,abc,-1,0,12,')).toEqual([12, 13])
    expect(parseLineIds(null)).toEqual([])
  })

  it('ba ô số lượng tính qua lại, đổi quy cách giữ ô gõ sau cùng (điều 61, L11, L12)', () => {
    const line = { ...emptyFreeLine(), product_id: 1, pack_size: 20 }
    expect(typeCartons(line, 12)).toMatchObject({ qty_ordered: 240, qty_carton: 12 })
    const bottles = typeBottles(line, 250)
    expect(bottles).toMatchObject({ qty_ordered: 250, qty_carton: 12.5 })
    expect(typePackSize(bottles, 25)).toMatchObject({ qty_ordered: 250, qty_carton: 10 })
    expect(typePackSize(typeCartons(line, 12), 25)).toMatchObject({ qty_ordered: 300, qty_carton: 12 })
  })

  it('số chai gửi lên đúng số người dùng gõ, không nhân ngược từ số thùng đã làm tròn', () => {
    const line = typeBottles({ ...emptyFreeLine(), product_id: 1, pack_size: 12 }, 1000)
    expect(toOrderLineInput(line)).toMatchObject({ qty_ordered: '1000', pack_size: 12 })
  })

  it('chọn mã hàng: quy cách điền theo mã, số thùng đang có tính lại ra số chai', () => {
    const line = typeCartons(emptyFreeLine(), 5)
    const picked = pickProduct(line, {
      id: 9, code: 'HH-Z', name: 'Hàng Z', legal_name: '', category_name: 'Thành phẩm', unit_name: 'Chai', pack_size: 24,
    })
    expect(picked).toMatchObject({ product_code: 'HH-Z', pack_size: 24, qty_carton: 5, qty_ordered: 120 })
  })

  it('ô nhãn không có quyền thì không gửi; đơn giá trống thì không gửi để máy chủ giữ giá cũ', () => {
    const detail = {
      id: 1, request_line_id: null, product_id: 1, qty_ordered: '40', qty_sample: '0', pack_size: 20, receipt_count: 0,
      label_approval: 1, semi_plan_ref: 'BTP-1', can_set_checks: ['semi_plan_ref'],
    } as unknown as OrderDetailLine
    const input = toOrderLineInput(fromDetailLine(detail))
    expect(input).toHaveProperty('semi_plan_ref', 'BTP-1')
    expect(input).not.toHaveProperty('label_approval')
    expect(input).not.toHaveProperty('unit_price')
  })

  it('thiếu quy cách thì báo tại ô quy cách', () => {
    expect(validateOrderLine({ ...emptyFreeLine(), product_id: 1, qty_ordered: 5 })).toEqual({ pack_size: 'Nhập quy cách thùng' })
  })

  it('dòng đã lưu: ghi chú và quy cách đi kèm khi lưu, không bị mất', () => {
    const detail = { id: 1, request_line_id: null, product_id: 1, qty_ordered: '40.000', qty_sample: '0', pack_size: 20, note: 'giao sáng', receipt_count: 0 } as OrderDetailLine
    expect(toOrderLineInput(fromDetailLine(detail))).toMatchObject({ note: 'giao sáng', pack_size: 20, qty_ordered: '40' })
  })

  it('câu chữ phụ: thùng lẻ, còn mấy ngày, khác nơi đề xuất', () => {
    expect(packText(240, 20)).toBe('12 thùng x 20')
    expect(packText(250, 20)).toBe('12 thùng lẻ 10')
    expect(packText(5, 0)).toBe('Chưa có quy cách')
    expect(daysLeft('2026-12-31', '2026-12-29')).toEqual({ text: 'còn 2 ngày', late: false })
    expect(daysLeft('2026-12-29', '2026-12-29')).toEqual({ text: 'hôm nay', late: false })
    expect(daysLeft('2026-12-26', '2026-12-29')).toEqual({ text: 'đã quá 3 ngày', late: true })
    expect(daysLeft(null, '2026-12-29')).toBeNull()
    expect(wishMismatch({ wish_processor_name: 'A' }, 'B')).toBe(true)
    expect(wishMismatch({ wish_processor_name: 'A' }, 'A')).toBe(false)
    expect(wishMismatch({ wish_processor_name: '' }, 'B')).toBe(false)
  })
})
