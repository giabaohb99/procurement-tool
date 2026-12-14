import { describe, expect, it } from 'vitest'

import { CUSTOMER_GROUP_CODE, CUSTOMER_TYPE_CODE } from '@/shared/constants/statuses'
import type { CustomerInput } from '../types/customer'
import { markOnly, prepareCustomerInput } from './customer-form-rules'

const base: CustomerInput = {
  name: 'Đại lý Minh Phát',
  short_name: '',
  customer_type: CUSTOMER_TYPE_CODE.ORGANIZATION,
  customer_group: CUSTOMER_GROUP_CODE.AGENT,
  internal_company_id: 0,
  tax_code: '',
  address: '',
  phone: '',
  email: '',
  company_id: 0,
  brand: '',
  credit_limit: 0,
  payment_days: 0,
  note: '',
  is_active: true,
  contacts: [],
  addresses: [],
}

const contact = (name: string, phone = '') => ({ name, position: '', phone, email: '', is_primary: false, note: '' })
const address = (addr: string, receiver = '') => ({ label: '', receiver, phone: '', address: addr, is_default: false })

describe('prepareCustomerInput', () => {
  it('blocks a name made only of spaces and points at the info tab', () => {
    expect(prepareCustomerInput({ ...base, name: '   ' })).toEqual({ ok: false, tab: 'info', message: 'Nhập tên khách hàng' })
  })

  it('requires a company for an internal group customer, and clears it for every other group', () => {
    const internal = prepareCustomerInput({ ...base, customer_group: CUSTOMER_GROUP_CODE.INTERNAL })
    expect(internal.ok).toBe(false)
    if (!internal.ok) expect(internal.tab).toBe('info')

    const ok = prepareCustomerInput({ ...base, customer_group: CUSTOMER_GROUP_CODE.INTERNAL, internal_company_id: 3 })
    expect(ok.ok && ok.body.internal_company_id).toBe(3)

    //  Đổi nhóm từ Nội bộ sang Đại lý mà quên xóa công ty: không gửi công ty rơi rớt lên.
    const switched = prepareCustomerInput({ ...base, internal_company_id: 3 })
    expect(switched.ok && switched.body.internal_company_id).toBe(0)
  })

  it('drops fully empty rows instead of failing on them', () => {
    const res = prepareCustomerInput({ ...base, contacts: [contact(''), contact('Chị Lan')], addresses: [address(' ')] })
    expect(res.ok).toBe(true)
    if (res.ok) {
      expect(res.body.contacts.map((c) => c.name)).toEqual(['Chị Lan'])
      expect(res.body.addresses).toEqual([])
    }
  })

  it('stops on a contact that has a phone but no name, naming the row and the tab', () => {
    const res = prepareCustomerInput({ ...base, contacts: [contact('Chị Lan'), contact('', '0909')] })
    expect(res).toEqual({ ok: false, tab: 'contacts', message: 'Liên hệ dòng 2: nhập tên người liên hệ' })
  })

  it('stops on an address row with a receiver but no address — the server would silently drop it', () => {
    const res = prepareCustomerInput({ ...base, addresses: [address('', 'Anh Hùng')] })
    expect(res).toEqual({ ok: false, tab: 'addresses', message: 'Địa chỉ giao dòng 1: nhập địa chỉ' })
  })

  it('trims text before sending', () => {
    const res = prepareCustomerInput({ ...base, name: '  Chuỗi ABC ', tax_code: ' 0312 ', contacts: [contact(' Lan ', ' 09 ')] })
    expect(res.ok && res.body.name).toBe('Chuỗi ABC')
    expect(res.ok && res.body.tax_code).toBe('0312')
    expect(res.ok && res.body.contacts[0]).toMatchObject({ name: 'Lan', phone: '09' })
  })
})

describe('markOnly', () => {
  it('keeps exactly one primary row when ticking another one', () => {
    const rows = [
      { ...contact('A'), is_primary: true },
      { ...contact('B'), is_primary: false },
    ]
    expect(markOnly(rows, 1, 'is_primary', true).map((r) => r.is_primary)).toEqual([false, true])
  })

  it('unticking leaves the other rows alone', () => {
    const rows = [
      { ...contact('A'), is_primary: true },
      { ...contact('B'), is_primary: false },
    ]
    expect(markOnly(rows, 0, 'is_primary', false).map((r) => r.is_primary)).toEqual([false, false])
  })
})
