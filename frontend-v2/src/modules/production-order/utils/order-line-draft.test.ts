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
    expect(orderLineHints(copy, { ...ctx, lines: [copy] })).toContain(
      'Số đặt chép từ dòng trên, kiểm lại',
    )
    expect(toOrderLineInput({ ...copy, product_id: 1 })).not.toHaveProperty('copied_qty')
  })

  it('dòng từ yêu cầu điền sẵn số đặt bằng số còn chờ, không nhắc gì khi khớp', () => {
    const line = fromPrefillLine(prefillLine)
    expect(line).toMatchObject({
      qty_available: 1000,
      qty_ordered: 1000,
      qty_sample: 0,
      request_company_id: 1,
    })
    expect(orderLineHints(line, { ...ctx, lines: [line] })).toEqual([])
  })

  it('còn chờ âm (đã đặt vượt ở đơn khác) thì số đặt điền sẵn là 0', () => {
    expect(fromPrefillLine({ ...prefillLine, qty_remaining: '-50.000' }).qty_ordered).toBe(0)
  })

  it('nhắc vượt số theo tổng các dòng cùng một dòng yêu cầu, khác công ty, khác nơi đề xuất, mã trùng', () => {
    const a = { ...fromPrefillLine(prefillLine), qty_ordered: 700 }
    const b = { ...fromPrefillLine(prefillLine), qty_ordered: 400 }
    const hints = orderLineHints(a, {
      companyId: 2,
      companyName: 'Công ty B',
      processorName: 'Nơi gia công 3',
      lines: [a, b],
    })
    expect(hints).toEqual([
      'Đặt 1.100, yêu cầu còn chờ 1.000',
      'Yêu cầu thuộc công ty khác Công ty B',
      'Khác nơi Kinh doanh đề xuất (Nơi gia công 1)',
      'Mã này có ở hơn một dòng',
    ])
  })

  it('điều 34: công ty của dòng không nằm trong danh sách công ty được lập thì không nhắc khác công ty', () => {
    const line = fromPrefillLine(prefillLine)
    const base = {
      companyId: 2,
      companyName: 'Công ty B',
      processorName: 'Nơi gia công 1',
      lines: [line],
    }
    expect(orderLineHints(line, { ...base, allowedCompanyIds: new Set([2]) })).toEqual([])
    expect(orderLineHints(line, { ...base, allowedCompanyIds: new Set([1, 2]) })).toEqual([
      'Yêu cầu thuộc công ty khác Công ty B',
    ])
  })

  it('dòng tự do không nhắc vượt số hay khác công ty', () => {
    const line = { ...emptyFreeLine(), product_id: 3, qty_ordered: 999_999 }
    expect(orderLineHints(line, { ...ctx, companyId: 2, lines: [line] })).toEqual([])
  })

  it('dòng đang sửa: đặt được = còn chờ + số dòng đang giữ; thiếu điền sẵn thì không tính', () => {
    const detail = {
      id: 5001,
      request_line_id: 1201,
      qty_ordered: '600.000',
      qty_sample: '5.000',
      receipt_count: 2,
    } as OrderDetailLine
    expect(fromDetailLine(detail, { ...prefillLine, qty_remaining: '400.000' })).toMatchObject({
      id: 5001,
      qty_available: 1000,
      qty_ordered: 600,
      qty_sample: 5,
      receipt_count: 2,
    })
    expect(fromDetailLine(detail).qty_available).toBeNull()
    //  Đã đặt vượt: yêu cầu 600, đơn đặt 700, điền sẵn trả số thô -100 nên đặt được 600 và vẫn nhắc vượt.
    const over = fromDetailLine(
      { ...detail, qty_ordered: '700.000' },
      { ...prefillLine, qty_remaining: '-100.000' },
    )
    expect(over.qty_available).toBe(600)
    expect(orderLineHints(over, { ...ctx, lines: [over] })).toContain(
      'Đặt 700, yêu cầu còn chờ 600',
    )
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
    })
    expect(toOrderLineInput({ ...fromPrefillLine(prefillLine), id: 9 }).id).toBe(9)
  })

  it('lưu đơn giữ quy cách đã lưu của dòng; dòng mới không gửi, máy chủ tự điền', () => {
    const detail = {
      id: 5001,
      request_line_id: null,
      product_id: 3,
      qty_ordered: '120.000',
      qty_sample: '0',
      receipt_count: 0,
      pack_size: 12,
    } as OrderDetailLine
    const saved = fromDetailLine(detail)
    expect(toOrderLineInput(saved)).toMatchObject({ id: 5001, pack_size: 12 })
    //  Nhân bản giữ quy cách của dòng nguồn tới khi đổi mã.
    expect(toOrderLineInput(duplicateOrderLine(saved))).toMatchObject({ pack_size: 12 })
    expect(toOrderLineInput({ ...saved, product_id: 4, pack_size: undefined })).not.toHaveProperty(
      'pack_size',
    )
    expect(toOrderLineInput(fromPrefillLine(prefillLine))).not.toHaveProperty('pack_size')
  })

  it('đọc lỗi theo ô ở cả chỗ của máy chủ ERP lẫn của dữ liệu mẫu; dòng đếm từ 1', () => {
    const errors = [
      { field: 'lines[2].qty_ordered', message: 'Số đặt phải lớn hơn 0' },
      { field: 'processor_id', message: 'Chọn nơi gia công' },
      { field: 'lines[1].need_date', message: 'bỏ qua' },
      { field: 'lines[1].request_line_id', message: 'Dòng yêu cầu ngoài phạm vi' },
      { field: 'lines[0].qty_ordered', message: 'chỉ số 0 không có, bỏ qua' },
    ]
    expect(readFieldErrors({ response: { data: { error: { details: { errors } } } } })).toEqual(
      errors,
    )
    expect(readFieldErrors({ response: { data: { errors } } })).toEqual(errors)
    expect(readFieldErrors(new Error('x'))).toEqual([])
    expect(parseOrderErrors(errors)).toEqual({
      lines: {
        0: { product_id: 'Dòng yêu cầu ngoài phạm vi' },
        1: { qty_ordered: 'Số đặt phải lớn hơn 0' },
      },
      header: { processor_id: 'Chọn nơi gia công' },
    })
  })

  it('mã dòng trên đường dẫn: bỏ chữ lạ, số âm, mã trùng', () => {
    expect(parseLineIds('12, 13,abc,-1,0,12,')).toEqual([12, 13])
    expect(parseLineIds(null)).toEqual([])
  })
})
