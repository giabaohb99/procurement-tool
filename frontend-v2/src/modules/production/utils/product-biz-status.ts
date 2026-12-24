import { PRODUCT_BIZ_STATUS, PRODUCT_BIZ_STATUS_CODE } from '@/shared/constants/statuses'
import type { StatusTone } from '@/shared/ui/status-tone'
import type { Product } from '../types/product'

type StatusFields = Pick<Product, 'biz_status' | 'is_active'>

/** Mã trạng thái sử dụng. Bản ghi cũ không kèm `biz_status` thì suy từ `is_active` (cùng luật đồng bộ của máy chủ). */
export function getProductBizStatus(product: StatusFields): number {
  return product.biz_status ?? (product.is_active ? PRODUCT_BIZ_STATUS_CODE.IN_USE : PRODUCT_BIZ_STATUS_CODE.STOPPED)
}

/** Nhãn đủ ba trạng thái. Đừng suy từ `is_active`: mã *Tạm ngưng* vẫn `is_active = true` nên từng bị ghi nhầm là *Đang dùng*. */
export function getProductBizLabel(product: StatusFields): string {
  const status = String(getProductBizStatus(product))
  return PRODUCT_BIZ_STATUS.find((o) => o.value === status)?.label ?? '—'
}

export function getProductBizTone(product: StatusFields): StatusTone {
  const status = getProductBizStatus(product)
  if (status === PRODUCT_BIZ_STATUS_CODE.IN_USE) return 'done'
  return status === PRODUCT_BIZ_STATUS_CODE.SUSPENDED ? 'pending' : 'neutral'
}

/** Câu giải thích từng trạng thái ở hộp đổi: nói ĐÚNG việc hệ thống đang làm, đổi luật thì sửa câu ở đây. */
export const PRODUCT_BIZ_STATUS_MEANING: Record<number, string> = {
  [PRODUCT_BIZ_STATUS_CODE.IN_USE]: 'Dùng bình thường.',
  [PRODUCT_BIZ_STATUS_CODE.SUSPENDED]: 'Vẫn chọn được khi tạo đơn, nhưng có cảnh báo khi nhập kho và ở định mức.',
  [PRODUCT_BIZ_STATUS_CODE.STOPPED]: 'Ẩn khỏi ô chọn khi tạo đơn. Dữ liệu cũ giữ nguyên.',
}
