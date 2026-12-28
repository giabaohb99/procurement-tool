import { describe, expect, it } from 'vitest'

import { canPayRequest, canRefundRequest, prefillInvoiceDate } from './payment-request-actions'

describe('nút Ghi nhận đã chi, Hoàn tiền theo cờ máy chủ (plan Sản xuất điều 56)', () => {
  it('máy chủ trả cờ thì theo cờ, bất kể quyền phía giao diện', () => {
    expect(canPayRequest({ status: 'approved', can_pay: false }, true)).toBe(false)
    expect(canPayRequest({ status: 'approved', can_pay: true }, false)).toBe(true)
    expect(canRefundRequest({ can_refund: false }, true, 500, true)).toBe(false)
    expect(canRefundRequest({ can_refund: true }, true, 0, false)).toBe(true)
  })

  it('máy chủ cũ chưa trả cờ: luật cũ, vai Thu mua / Kế toán thấy nút như trước', () => {
    expect(canPayRequest({ status: 'approved' }, true)).toBe(true)
    expect(canPayRequest({ status: 'submitted' }, true)).toBe(false)
    expect(canPayRequest({ status: 'approved' }, false)).toBe(false)
    expect(canRefundRequest({}, true, 500, true)).toBe(true)
    expect(canRefundRequest({}, true, 0, true)).toBe(false)
  })

  it('không có thẻ trả trước thì không có nút Hoàn tiền dù cờ true', () => {
    expect(canRefundRequest({ can_refund: true }, false, 500, true)).toBe(false)
  })
})

describe('Ngày hóa đơn điền sẵn khi lập phiếu từ khoản công nợ', () => {
  it('khoản Gia công: lấy ngày hóa đơn máy chủ trả (ngày ghi ở lần nhập)', () => {
    expect(prefillInvoiceDate({ source_type: 'production', invoice_date: '2026-12-20' })).toBe('2026-12-20')
    expect(prefillInvoiceDate({ source_type: 'production', invoice_date: '' })).toBe('')
  })

  it('hàng mua: giữ trống như cũ', () => {
    expect(prefillInvoiceDate({ source_type: 'goods', invoice_date: '2026-12-20' })).toBe('')
  })
})
