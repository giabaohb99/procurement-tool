import { appRoutes } from '@/shared/constants/app-routes'
import { SUPPLIER_CODE_STATUS_CODE } from '@/shared/constants/statuses'
import type { TONE_CLASS } from '@/shared/ui/status-tone'
import type { ProductSupplierCode } from '../types/product-supplier-code'

/** Màu nhãn trạng thái theo MÃ (nhãn chữ do backend trả): chờ duyệt vàng, đã duyệt xanh, ngưng xám. */
export function supplierCodeStatusTone(status: number): keyof typeof TONE_CLASS {
  if (status === SUPPLIER_CODE_STATUS_CODE.PENDING) return 'pending'
  if (status === SUPPLIER_CODE_STATUS_CODE.APPROVED) return 'done'
  return 'neutral'
}

/** Link sang tab Mã nhà cung cấp của mã tương ứng. */
export function supplierCodeProductHref(pair: Pick<ProductSupplierCode, 'product_id'>): string {
  return `${appRoutes.production.productDetail(pair.product_id)}?tab=supplier-codes`
}
