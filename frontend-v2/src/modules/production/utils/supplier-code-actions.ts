import type { PermissionAction, PermissionEntity } from '@/core/authorization/permission-types'
import { SUPPLIER_CODE_STATUS_CODE } from '@/shared/constants/statuses'
import type { ProductSupplierCode } from '../types/product-supplier-code'

export type SupplierCodeAction = 'edit' | 'setDefault' | 'stop' | 'reopen' | 'approve' | 'delete'

type CanFn = (entity: PermissionEntity, action: PermissionAction) => boolean

/** Trần ghi chú ngưng (khớp `PairStop.note` ở backend). */
export const SUPPLIER_CODE_STOP_NOTE_MAX = 200

/**
 * Thao tác được phép trên MỘT cặp mã nhà cung cấp theo trạng thái và quyền (duoc-CR-817 phase 03).
 *
 * - Chờ duyệt (chỉ còn ở cặp thêm trước duoc-CR-922): sửa, đặt mặc định (khi chưa mặc định), ngưng, xóa; thêm *Duyệt* khi có `product_supplier_code.approve`.
 * - Hiệu lực: như trên trừ duyệt.
 * - Ngưng dùng: chỉ sửa (tên bên họ, ghi chú), mở lại, xóa; không đặt mặc định, không ngưng, không duyệt.
 *
 * Mọi mục trừ *Duyệt* cần `product_supplier_code.write`. Chỉ để ẩn / hiện nút, backend vẫn là chốt chặn.
 */
export function getSupplierCodeActions(
  pair: Pick<ProductSupplierCode, 'status' | 'is_default'>,
  can: CanFn,
): SupplierCodeAction[] {
  const actions: SupplierCodeAction[] = []
  const canWrite = can('product_supplier_code', 'write')
  const stopped = pair.status === SUPPLIER_CODE_STATUS_CODE.STOPPED
  if (canWrite) {
    actions.push('edit')
    if (!stopped && !pair.is_default) actions.push('setDefault')
    if (!stopped) actions.push('stop')
    if (stopped) actions.push('reopen')
  }
  if (pair.status === SUPPLIER_CODE_STATUS_CODE.PENDING && can('product_supplier_code', 'approve')) actions.push('approve')
  if (canWrite) actions.push('delete')
  return actions
}

/** Cặp chờ duyệt và người xem có quyền duyệt thì dòng có ô tick. */
export function isSupplierCodeSelectable(pair: Pick<ProductSupplierCode, 'status'>, can: CanFn): boolean {
  return pair.status === SUPPLIER_CODE_STATUS_CODE.PENDING && can('product_supplier_code', 'approve')
}
