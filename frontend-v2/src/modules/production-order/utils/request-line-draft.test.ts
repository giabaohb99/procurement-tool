import { describe, expect, it } from 'vitest'

import {
  applyProduct,
  duplicateRequestLine,
  emptyRequestLine,
  leadDays,
  parseLineErrors,
  requestLineQty,
  toRequestKind,
  toRequestLineDraft,
  toRequestLineInput,
  validateRequestLine,
} from './request-line-draft'
import type { ProductionRequestLine } from '../types/production-request'

const product = {
  id: 1,
  code: 'HH-A',
  name: 'Hàng mẫu A',
  legal_name: 'Tên pháp lý A',
  category_name: 'Bột',
  unit_name: 'Gói',
  pack_size: 100,
}

describe('dòng yêu cầu đang gõ', () => {
  it('nhân bản dòng: khóa mới, bỏ id, chép mọi ô kể cả ngày', () => {
    const source = { ...applyProduct(emptyRequestLine(), product), id: 9, qty_carton: 4, need_date: '2027-01-15', note: 'ghi chú' }
    const copy = duplicateRequestLine(source)
    expect(copy.key).not.toBe(source.key)
    expect(copy).toEqual({ ...source, key: copy.key, id: null })
  })

  it('số chai, gói bằng số thùng nhân quy cách; chưa có quy cách thì bằng 0', () => {
    expect(requestLineQty({ qty_carton: 50, pack_size: 100 })).toBe(5000)
    expect(requestLineQty({ qty_carton: 50, pack_size: 0 })).toBe(0)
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
    expect(Object.keys(validateRequestLine(empty, true)).sort()).toEqual(['need_date', 'product_id', 'qty_carton'])
    const filled = { ...applyProduct(empty, product), qty_carton: 1, need_date: '2027-01-20' }
    expect(validateRequestLine(filled, true)).toEqual({})
    expect(validateRequestLine({ ...filled, pack_size: 0 }, true)).toHaveProperty('pack_size')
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
  })

  it('lỗi máy chủ rơi đúng dòng, đúng ô; trường lạ thì bỏ qua', () => {
    expect(
      parseLineErrors([
        { field: 'lines[1].need_date', message: 'Chưa có ngày cần hàng' },
        { field: 'lines[1].la', message: 'x' },
        { field: 'company_id', message: 'y' },
      ]),
    ).toEqual({ 0: { need_date: 'Chưa có ngày cần hàng' } })
  })
  it('yêu cầu cũ 1.000 chai quy cách 12: mở rồi lưu không đổi gì thì gửi lại đúng 1.000, không thành 999,996', () => {
    //  Phiếu cũ thiếu các ô chữ: đọc vẫn không văng lỗi.
    const saved = { id: 7, product_id: 1, qty: '1000.000', qty_carton: '83.333', pack_size: 12, request_kind: 2 } as unknown as ProductionRequestLine
    const draft = toRequestLineDraft(saved)
    expect(requestLineQty(draft)).toBe(1000)
    expect(toRequestLineInput(draft)).toMatchObject({ qty: '1000.000', pack_size: 12, request_kind: 2, note: '' })
    //  Đổi số thùng hay quy cách thì không gửi số chai, để máy chủ tính lại.
    expect(toRequestLineInput({ ...draft, qty_carton: 84 })).not.toHaveProperty('qty')
    expect(toRequestLineInput({ ...draft, pack_size: 24 })).not.toHaveProperty('qty')
    expect(toRequestLineInput(emptyRequestLine())).not.toHaveProperty('qty')
  })

  it('Loại yêu cầu gửi số 1 hoặc 2; dữ liệu cũ ghi chữ vẫn đọc được', () => {
    expect([1, 2, '2', 'Xử lý', 'Mới', null, undefined, ''].map(toRequestKind)).toEqual([1, 2, 2, 2, 1, 1, 1, 1])
    expect(toRequestLineInput(emptyRequestLine()).request_kind).toBe(1)
  })

  it('máy chủ báo thiếu số lượng ở lines[n].qty thì tô ô số thùng của dòng đó', () => {
    expect(parseLineErrors([{ field: 'lines[2].qty', message: 'Thiếu số lượng' }])).toEqual({ 1: { qty_carton: 'Thiếu số lượng' } })
  })
})
