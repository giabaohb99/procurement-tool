import { BOM_STATUS_CODE } from '@/shared/constants/statuses'
import type { PermissionAction, PermissionEntity } from '@/core/authorization/permission-types'
import type { BomDetail, BomSummary } from '../types/bom'
import { BOM_BASE_ENTITY } from './bom-content-access'

export type BomActionKey = 'activate' | 'setDefault' | 'retire' | 'export'

type CanFn = (entity: PermissionEntity, action: PermissionAction) => boolean

/** Trần ký tự lý do *Hết hiệu lực*: backend nhận 500 nhưng ghép tiền tố vào đầu ghi chú, nên giao diện giữ 200 cho ghi chú cũ khỏi bị cắt. */
export const BOM_RETIRE_REASON_MAX = 200

/**
 * Các nút vòng đời một bản được phép hiện cho người đang xem. Hàm thuần để bài kiểm khỏi dựng giao diện.
 * Backend vẫn chặn thật (403, 400); đây chỉ để không bày nút vô nghĩa.
 *
 * Đổi trạng thái là việc riêng của người có `bom.approve`; người lập không có quyền đó thì không thấy nút nào (duoc-CR-929).
 * - Nháp (và Chờ duyệt, mã cũ không còn đường vào): đổi sang *Hiệu lực* (`activate`).
 * - Hiệu lực: đổi sang *Hết hiệu lực* (`retire`); chưa mặc định thì thêm *Đặt mặc định*.
 * - *Xuất Excel*: backend đòi cả `bom.read` lẫn `bom.export`, mọi trạng thái.
 * - Trạng thái lạ (0, 99): không nút nào.
 * - Còn phần không xem được thì không đổi sang *Hiệu lực*: không ai chịu trách nhiệm phần mình chưa thấy (duoc-CR-933).
 */
export function getBomActions(bom: Pick<BomSummary, 'status' | 'is_default' | 'content_hidden'>, can: CanFn): BomActionKey[] {
  const actions: BomActionKey[] = []
  const known = Object.values(BOM_STATUS_CODE).includes(bom.status as never)
  if (!known) return actions
  const canApprove = can('bom', 'approve')
  if (canApprove && !bom.content_hidden && (bom.status === BOM_STATUS_CODE.DRAFT || bom.status === BOM_STATUS_CODE.PENDING)) actions.push('activate')
  if (canApprove && bom.status === BOM_STATUS_CODE.ACTIVE) {
    if (!bom.is_default) actions.push('setDefault')
    actions.push('retire')
  }
  if (can('bom', 'read') && can('bom', 'export')) actions.push('export')
  return actions
}

export type BomEditActionKey = 'edit' | 'editMeta' | 'revise' | 'duplicate' | 'delete'

/** Chỉ bản nháp sửa được nội dung (duoc-CR-929). Bản hiệu lực muốn đổi thì lập bản sửa. */
export function isBomEditable(bom: Pick<BomSummary, 'status'>): boolean {
  return bom.status === BOM_STATUS_CODE.DRAFT
}

/** Khoản *Hao hụt thành phẩm* chỉ dùng để tính vật tư nên bản đang hiệu lực vẫn sửa được (duoc-CR-942). */
export function isBomWasteEditable(bom: Pick<BomSummary, 'status'>): boolean {
  return isBomEditable(bom) || bom.status === BOM_STATUS_CODE.ACTIVE
}

/**
 * Nút sửa của một bản, tách khỏi `getBomActions` để vòng đời không đổi. Backend vẫn chặn thật.
 *
 * - `edit`: nháp, cần `bom.write`.
 * - `editMeta`: hết hiệu lực, chỉ sửa ghi chú, cần `bom.write`.
 * - `revise`: bản hiệu lực, cần `bom.create`.
 * - `duplicate`: mọi trạng thái, cần `bom.create`; ra bản nháp độc lập (duoc-CR-930).
 * - `delete`: nháp, cần `bom.delete`.
 * - Còn phần không xem được (`content_hidden`) thì không `revise`, `duplicate` (bản mới sẽ thiếu dòng), không `delete` (mất cả phần chưa thấy) (duoc-CR-933).
 * - `editable_types` (chỉ có ở chi tiết) tính cả người lập: thiếu khóa nền thì không có `edit`, `editMeta`.
 */
export function getBomEditActions(bom: Pick<BomDetail, 'status' | 'content_hidden' | 'editable_types'>, can: CanFn): BomEditActionKey[] {
  const out: BomEditActionKey[] = []
  const canWrite = can('bom', 'write') && (bom.editable_types?.includes(BOM_BASE_ENTITY) ?? true)
  const canCopy = can('bom', 'create') && !bom.content_hidden
  if (isBomEditable(bom) && canWrite) out.push('edit')
  if (bom.status === BOM_STATUS_CODE.RETIRED && canWrite) out.push('editMeta')
  if (bom.status === BOM_STATUS_CODE.ACTIVE && canCopy) out.push('revise')
  if (Object.values(BOM_STATUS_CODE).includes(bom.status as never) && canCopy) out.push('duplicate')
  if (isBomEditable(bom) && can('bom', 'delete') && !bom.content_hidden) out.push('delete')
  return out
}

/** *Sửa nhãn* thẳng trên bản đang hiệu lực: cần cả quyền sửa lẫn quyền duyệt vì bản đổi ngay, không qua bản nháp (duoc-CR-937). */
export function canFixBomLabel(bom: Pick<BomDetail, 'status' | 'editable_types'>, can: CanFn): boolean {
  return bom.status === BOM_STATUS_CODE.ACTIVE && can('bom', 'approve') && can('bom', 'write') && (bom.editable_types?.includes(BOM_BASE_ENTITY) ?? true)
}

/** Ba ô nơi làm, mục đích, công ty bị khóa ở bản thay (máy chủ trả 400 nếu đổi). */
export function isBomScopeLocked(bom: Pick<BomSummary, 'replaces_bom_id'>): boolean {
  return bom.replaces_bom_id !== null
}
