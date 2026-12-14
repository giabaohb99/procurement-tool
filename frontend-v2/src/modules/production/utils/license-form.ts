import { SUPPLIER_LICENSE_TYPE_CODE } from '@/shared/constants/statuses'

import type { SupplierLicense, SupplierLicenseInput } from '../types/processor'

/** Mã loại *Khác* (phải ghi tên giấy) và *Đăng ký doanh nghiệp* (mặc định không có hạn), lấy từ bộ mã sinh tự động. */
export const LICENSE_TYPE_OTHER = SUPPLIER_LICENSE_TYPE_CODE.OTHER
export const LICENSE_TYPE_BUSINESS_REGISTRATION = SUPPLIER_LICENSE_TYPE_CODE.BUSINESS_REGISTRATION

export type LicenseFormMode = 'create' | 'edit' | 'renew'

/**
 * Giá trị khởi tạo của hộp. Gia hạn: điền sẵn loại, tên, nơi cấp của giấy cũ; số giấy và ngày để trống (giấy mới).
 */
export function initialLicenseValues(mode: LicenseFormMode, license?: SupplierLicense | null): SupplierLicenseInput {
  if (!license || mode === 'create') {
    return {
      license_type: 0,
      license_name: '',
      license_no: '',
      issuer: '',
      issued_date: null,
      valid_to: null,
      is_perpetual: false,
      note: '',
    }
  }
  if (mode === 'renew') {
    return {
      license_type: license.license_type,
      license_name: license.license_name,
      license_no: '',
      issuer: license.issuer,
      issued_date: null,
      valid_to: null,
      is_perpetual: license.is_perpetual,
      note: '',
    }
  }
  return {
    license_type: license.license_type,
    license_name: license.license_name,
    license_no: license.license_no,
    issuer: license.issuer,
    issued_date: license.issued_date,
    valid_to: license.valid_to,
    is_perpetual: license.is_perpetual,
    note: license.note,
  }
}

/** Lỗi dưới từng ô; rỗng = hợp lệ. Máy chủ gác lại y hệt. */
export function validateLicense(v: SupplierLicenseInput): Partial<Record<keyof SupplierLicenseInput, string>> {
  const errors: Partial<Record<keyof SupplierLicenseInput, string>> = {}
  if (!v.license_type) errors.license_type = 'Chọn loại giấy'
  if (v.license_type === LICENSE_TYPE_OTHER && !v.license_name.trim()) errors.license_name = 'Loại Khác phải ghi tên giấy'
  if (v.issued_date && v.valid_to && !v.is_perpetual && v.valid_to < v.issued_date) {
    errors.valid_to = 'Ngày hết hạn phải sau ngày cấp'
  }
  return errors
}

/** Thân gửi máy chủ: giấy không thời hạn thì bỏ ngày hết hạn. */
export function toLicensePayload(v: SupplierLicenseInput): SupplierLicenseInput {
  return {
    ...v,
    license_name: v.license_name.trim(),
    license_no: v.license_no.trim(),
    issuer: v.issuer.trim(),
    note: v.note.trim(),
    issued_date: v.issued_date || null,
    valid_to: v.is_perpetual ? null : v.valid_to || null,
  }
}
