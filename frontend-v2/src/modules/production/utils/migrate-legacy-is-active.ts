import { PRODUCT_BIZ_STATUS_CODE } from '@/shared/constants/statuses'

/**
 * Đổi liên kết cũ `?is_active=true|false` (ô Trạng thái từng lọc `is_active`) sang `biz_status` (duoc-CR-823): `true` thành
 * Đang dùng, `false` thành Ngưng. Giá trị lạ thì bỏ. Không đè lên `biz_status` người dùng đã chọn.
 */
export function migrateLegacyIsActive(params: URLSearchParams): URLSearchParams | null {
  const legacy = params.get('is_active')
  if (legacy === null) return null
  const next = new URLSearchParams(params)
  next.delete('is_active')
  if (!next.has('biz_status')) {
    const value = legacy.toLowerCase()
    if (value === 'true' || value === '1') next.set('biz_status', String(PRODUCT_BIZ_STATUS_CODE.IN_USE))
    else if (value === 'false' || value === '0') next.set('biz_status', String(PRODUCT_BIZ_STATUS_CODE.STOPPED))
  }
  return next
}
