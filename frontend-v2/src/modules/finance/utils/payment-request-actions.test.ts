import { describe, expect, it, vi } from 'vitest'

import { canPayRequest, canRefundRequest, prefillInvoiceDate, saveThenSubmit } from './payment-request-actions'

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

describe('Gửi duyệt: lưu rồi gửi, lỗi máy chủ không để lời hứa bị bỏ rơi', () => {
  it('máy chủ từ chối gửi duyệt (400): trả false, không ném lỗi ra ngoài', async () => {
    const save = vi.fn(async () => undefined)
    const submit = vi.fn(async () => {
      throw new Error('400')
    })
    await expect(saveThenSubmit(true, save, submit)).resolves.toBe(false)
    expect(save).toHaveBeenCalledOnce()
  })

  it('lưu hỏng thì không gửi', async () => {
    const submit = vi.fn(async () => undefined)
    await expect(saveThenSubmit(true, async () => Promise.reject(new Error('422')), submit)).resolves.toBe(false)
    expect(submit).not.toHaveBeenCalled()
  })

  it('phiếu không sửa được thì gửi thẳng, gửi được trả true', async () => {
    const save = vi.fn(async () => undefined)
    await expect(saveThenSubmit(false, save, async () => undefined)).resolves.toBe(true)
    expect(save).not.toHaveBeenCalled()
  })
})
