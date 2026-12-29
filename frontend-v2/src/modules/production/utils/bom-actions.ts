import { BOM_STATUS_CODE } from '@/shared/constants/statuses'
import type { PermissionAction, PermissionEntity } from '@/core/authorization/permission-types'
import type { BomSummary } from '../types/bom'

export type BomActionKey = 'activate' | 'setDefault' | 'retire' | 'export'

type CanFn = (entity: PermissionEntity, action: PermissionAction) => boolean

/** Trần ký tự lý do *Hết hiệu lực*: backend nhận 500 nhưng ghép tiền tố vào đầu ghi chú, nên giao diện giữ 200 cho ghi chú cũ khỏi bị cắt. */
export const BOM_RETIRE_REASON_MAX = 200

/**
 * Các nút vòng đời một bản được phép hiện cho người đang xem. Hàm thuần để bài kiểm khỏi dựng giao diện.
 * Backend vẫn chặn thật (403, 400); đây chỉ để không bày nút vô nghĩa.
 *
 * - Nháp, Chờ duyệt: *Lên hiệu lực* (cần `bom.approve`).
 * - Hiệu lực chưa mặc định: *Đặt mặc định*; Hiệu lực: *Hết hiệu lực* (cần `bom.approve`).
 * - *Xuất Excel*: backend đòi cả `bom.read` lẫn `bom.export`, mọi trạng thái.
 * - Trạng thái lạ (0, 99): không nút nào.
 */
export function getBomActions(bom: Pick<BomSummary, 'status' | 'is_default'>, can: CanFn): BomActionKey[] {
  const actions: BomActionKey[] = []
  const known = Object.values(BOM_STATUS_CODE).includes(bom.status as never)
  if (!known) return actions
  const canApprove = can('bom', 'approve')
  if (canApprove && (bom.status === BOM_STATUS_CODE.DRAFT || bom.status === BOM_STATUS_CODE.PENDING)) {
    actions.push('activate')
  }
  if (canApprove && bom.status === BOM_STATUS_CODE.ACTIVE) {
    if (!bom.is_default) actions.push('setDefault')
    actions.push('retire')
  }
  if (can('bom', 'read') && can('bom', 'export')) actions.push('export')
  return actions
}

export type BomEditActionKey = 'edit' | 'editMeta' | 'revise' | 'delete'

/** Câu cho biết vì sao bản hiệu lực không sửa thẳng được mà phải lập bản sửa. */
export const BOM_IN_PRODUCTION_REASON = 'Đang có đơn sản xuất dùng định mức này, muốn đổi thì lập bản sửa.'

/** Bản nháp, chờ duyệt: sửa tự do. Hiệu lực xem `getActiveBomEditState`; hết hiệu lực chỉ xem. */
export function isBomEditable(bom: Pick<BomSummary, 'status'>): boolean {
  return bom.status === BOM_STATUS_CODE.DRAFT || bom.status === BOM_STATUS_CODE.PENDING
}

/**
 * Sửa thẳng bản ĐANG HIỆU LỰC, cả đầu phiếu lẫn dòng (duoc-CR-921, 926): cần `bom.write` và `bom.approve`. `editable` khi không còn đơn
 * sản xuất chưa đóng dùng tới bản; `in-production` khi còn; `none` khi không phải bản hiệu lực hoặc thiếu quyền. Máy chủ vẫn chặn thật.
 */
export function getActiveBomEditState(bom: Pick<BomSummary, 'status' | 'in_production'>, can: CanFn): 'editable' | 'in-production' | 'none' {
  if (bom.status !== BOM_STATUS_CODE.ACTIVE || !can('bom', 'write') || !can('bom', 'approve')) return 'none'
  return bom.in_production === false ? 'editable' : 'in-production'
}

/**
 * Nút sửa của một bản, tách khỏi `getBomActions` để vòng đời không đổi. Backend vẫn chặn thật.
 *
 * - `edit`: nháp, chờ duyệt (cần `bom.write`); bản hiệu lực sửa thẳng được (`getActiveBomEditState`), khi đó thay cho cả `editMeta` lẫn `revise`.
 * - `editMeta`: bản hiệu lực không sửa thẳng được (ghi chú, hiệu lực đến); hết hiệu lực (chỉ ghi chú); cần `bom.write`.
 * - `revise`: bản hiệu lực không sửa thẳng được, cần `bom.create`.
 * - `delete`: nháp, cần `bom.delete`; chờ duyệt không xóa được ở máy chủ nên không hiện.
 */
export function getBomEditActions(bom: Pick<BomSummary, 'status' | 'in_production'>, can: CanFn): BomEditActionKey[] {
  if (getActiveBomEditState(bom, can) === 'editable') return ['edit']
  const out: BomEditActionKey[] = []
  if (isBomEditable(bom) && can('bom', 'write')) out.push('edit')
  const metaOnly = bom.status === BOM_STATUS_CODE.ACTIVE || bom.status === BOM_STATUS_CODE.RETIRED
  if (metaOnly && can('bom', 'write')) out.push('editMeta')
  if (bom.status === BOM_STATUS_CODE.ACTIVE && can('bom', 'create')) out.push('revise')
  if (bom.status === BOM_STATUS_CODE.DRAFT && can('bom', 'delete')) out.push('delete')
  return out
}

/** Ba ô nơi làm, mục đích, công ty bị khóa ở bản thay và bản hiệu lực (máy chủ trả 400 nếu đổi). */
export function isBomScopeLocked(bom: Pick<BomSummary, 'status' | 'replaces_bom_id'>): boolean {
  return bom.replaces_bom_id !== null || bom.status === BOM_STATUS_CODE.ACTIVE
}
