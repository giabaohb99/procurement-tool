import { describe, expect, it } from 'vitest'

import type { CustomerOption } from '../types/customer'
import {
  applyCustomerDefaults,
  checkUrgentOrder,
  countProductionDays,
  EMPTY_ORDER_LINE,
  prepareOrderInput,
  toOrderDraft,
} from './sales-order-form'

const option: CustomerOption = {
  id: 9,
  code: 'KH0009',
  name: 'Đại lý Minh Phát',
  tax_code: '',
  customer_group: 1,
  customer_id: 9,
  customer_code: 'KH0009',
  customer_name: 'Đại lý Minh Phát',
  contact_id: 31,
  contact_name: 'Chị Lan',
  payment_days: 30,
  receiver_name: 'Anh Hùng',
  receiver_phone: '0909',
  delivery_address: '12 Lê Lợi',
}

describe('toOrderDraft', () => {
  it('starts a new order today, in VND at rate 1, with no customer', () => {
    const d = toOrderDraft(undefined, '2026-12-07')
    expect(d).toMatchObject({ order_date: '2026-12-07', currency: 'VND', exchange_rate: 1, customer_id: 0 })
  })
})

describe('applyCustomerDefaults', () => {
  it('fills contact, receiver, address and payment days from the picked customer', () => {
    const d = applyCustomerDefaults(toOrderDraft(undefined, '2026-12-07'), option)
    expect(d).toMatchObject({
      customer_id: 9,
      customer_name: 'Đại lý Minh Phát',
      contact_id: 31,
      receiver_name: 'Anh Hùng',
      receiver_phone: '0909',
      delivery_address: '12 Lê Lợi',
      payment_days: 30,
    })
  })

  it('switching to another customer replaces the old contact (it would not belong to the new customer)', () => {
    const first = applyCustomerDefaults(toOrderDraft(undefined, '2026-12-07'), option)
    const second = applyCustomerDefaults(first, { ...option, id: 10, contact_id: 0, contact_name: '', receiver_name: '' })
    expect(second.contact_id).toBe(0)
    expect(second.receiver_name).toBe('')
  })

  it('re-picking the same customer keeps what the user already typed', () => {
    const first = { ...applyCustomerDefaults(toOrderDraft(undefined, '2026-12-07'), option), receiver_name: 'Gõ tay' }
    expect(applyCustomerDefaults(first, option).receiver_name).toBe('Gõ tay')
  })
})

describe('prepareOrderInput', () => {
  const draft = applyCustomerDefaults(toOrderDraft(undefined, '2026-12-07'), option)

  it('refuses to save without a customer', () => {
    expect(prepareOrderInput(toOrderDraft(undefined, '2026-12-07'), [])).toEqual({
      ok: false,
      tab: null,
      message: 'Chọn khách hàng',
    })
  })

  it('drops rows without a product code, and stops on a coded row with zero quantity, pointing at the goods tab', () => {
    const lines = [
      { ...EMPTY_ORDER_LINE, product_code: 'TP001', qty: 5, unit_price: 100 },
      { ...EMPTY_ORDER_LINE },
      { ...EMPTY_ORDER_LINE, product_code: 'TP002', qty: 0 },
    ]
    expect(prepareOrderInput(draft, lines)).toEqual({
      ok: false,
      tab: 'lines',
      message: 'Dòng 3 (TP002): số lượng phải lớn hơn 0',
    })
    const ok = prepareOrderInput(draft, lines.slice(0, 2))
    expect(ok.ok && ok.body.lines.map((l) => l.product_code)).toEqual(['TP001'])
  })

  it('never sends the display-only names nor computed money, and upper-cases the currency', () => {
    const res = prepareOrderInput({ ...draft, currency: ' usd ' }, [{ ...EMPTY_ORDER_LINE, product_code: 'TP001', qty: 1, amount: 999 }])
    expect(res.ok).toBe(true)
    if (res.ok) {
      expect(res.body).not.toHaveProperty('customer_name')
      expect(res.body).not.toHaveProperty('contact_name')
      expect(res.body.lines[0]).not.toHaveProperty('amount')
      expect(res.body.currency).toBe('USD')
    }
  })

  it('blocks a zero or negative exchange rate on the detail tab', () => {
    expect(prepareOrderInput({ ...draft, exchange_rate: 0 }, [])).toMatchObject({ ok: false, tab: 'detail' })
  })

  it('sends empty due dates as null so the server can clear them', () => {
    const res = prepareOrderInput({ ...draft, delivery_due: '', production_due: null }, [])
    expect(res.ok && res.body.delivery_due).toBeNull()
    expect(res.ok && res.body.production_due).toBeNull()
  })
})

describe('checkUrgentOrder', () => {
  it('flags an order whose ready date is sooner than the standard days of the item', () => {
    expect(checkUrgentOrder(countProductionDays('2026-12-07', '2026-12-21'), 21)).toBe(true)
    expect(checkUrgentOrder(20, 21)).toBe(true)
  })

  it('is not urgent on or after the standard days, including the same day count', () => {
    expect(checkUrgentOrder(21, 21)).toBe(false)
    expect(checkUrgentOrder(40, 21)).toBe(false)
  })

  it('cannot tell without a ready date or without an item code', () => {
    expect(checkUrgentOrder(countProductionDays('2026-12-07', null), 21)).toBeNull()
    expect(checkUrgentOrder(14, undefined)).toBeNull()
    expect(checkUrgentOrder(14, null)).toBeNull()
  })

  it('a ready date before the order date is urgent, not a negative non-urgent', () => {
    expect(checkUrgentOrder(countProductionDays('2026-12-07', '2026-12-01'), 15)).toBe(true)
  })
})
