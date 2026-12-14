import { CUSTOMER_GROUP_CODE } from '@/shared/constants/statuses'

import type { CustomerAddress, CustomerContact, CustomerInput } from '../types/customer'

/** Tab của trang khách chứa ô sai — lưu bị chặn thì nhảy tới đó (bẫy ô sai ở tab ẩn, duoc-CR-317). */
export type CustomerFormTab = 'info' | 'contacts' | 'addresses'

export type CustomerInputCheck =
  | { ok: true; body: CustomerInput }
  | { ok: false; tab: CustomerFormTab; message: string }

const isBlankContact = (c: CustomerContact) => ![c.name, c.position, c.phone, c.email, c.note].some((v) => v.trim())
const isBlankAddress = (a: CustomerAddress) => ![a.label, a.receiver, a.phone, a.address].some((v) => v.trim())

/**
 * Kiểm và làm sạch biểu mẫu khách trước khi gửi: bỏ dòng liên hệ / địa chỉ trống hẳn (dòng trống cuối bảng không phải dữ
 * liệu), chặn dòng có chữ mà thiếu tên / địa chỉ (máy chủ âm thầm bỏ địa chỉ trống — người dùng sẽ tưởng đã lưu), khách
 * nội bộ tập đoàn phải chọn công ty (máy chủ trả 422). Trả tab chứa ô sai để màn nhảy tới.
 */
export function prepareCustomerInput(draft: CustomerInput): CustomerInputCheck {
  const name = draft.name.trim()
  if (!name) return { ok: false, tab: 'info', message: 'Nhập tên khách hàng' }
  const internal = draft.customer_group === CUSTOMER_GROUP_CODE.INTERNAL
  if (internal && !draft.internal_company_id) {
    return { ok: false, tab: 'info', message: 'Khách nội bộ tập đoàn phải chọn công ty trong danh mục Công ty' }
  }

  const contacts: CustomerContact[] = []
  for (const [index, c] of draft.contacts.entries()) {
    if (isBlankContact(c)) continue
    if (!c.name.trim()) {
      return { ok: false, tab: 'contacts', message: `Liên hệ dòng ${index + 1}: nhập tên người liên hệ` }
    }
    contacts.push({ ...c, name: c.name.trim(), phone: c.phone.trim(), email: c.email.trim() })
  }
  const addresses: CustomerAddress[] = []
  for (const [index, a] of draft.addresses.entries()) {
    if (isBlankAddress(a)) continue
    if (!a.address.trim()) {
      return { ok: false, tab: 'addresses', message: `Địa chỉ giao dòng ${index + 1}: nhập địa chỉ` }
    }
    addresses.push({ ...a, address: a.address.trim(), phone: a.phone.trim() })
  }

  return {
    ok: true,
    body: {
      ...draft,
      name,
      short_name: draft.short_name.trim(),
      tax_code: draft.tax_code.trim(),
      phone: draft.phone.trim(),
      email: draft.email.trim(),
      address: draft.address.trim(),
      brand: draft.brand.trim(),
      note: draft.note.trim(),
      internal_company_id: internal ? draft.internal_company_id : 0,
      contacts,
      addresses,
    },
  }
}

/** Đánh dấu đúng MỘT dòng (liên hệ chính / địa chỉ mặc định): bật dòng này là tắt các dòng khác. */
export function markOnly<T>(rows: T[], index: number, key: keyof T, checked: boolean): T[] {
  return rows.map((row, i) => ({ ...row, [key]: i === index ? checked : checked ? false : row[key] }))
}
