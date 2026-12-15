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

/**
 * Chọn bản mở sẵn: `?bom=` nếu id đó thuộc danh sách bản của mã đang xem, rồi bản hiệu lực + mặc định,
 * rồi bản số lớn nhất. Danh sách rỗng trả `null`.
 */
export function pickInitialBomId(boms: readonly BomSummary[], requested: string | null): number | null {
  if (boms.length === 0) return null
  const wanted = requested ? Number(requested) : NaN
  if (Number.isInteger(wanted) && boms.some((b) => b.id === wanted)) return wanted
  const active = boms.find((b) => b.is_default && b.status === BOM_STATUS_CODE.ACTIVE)
  if (active) return active.id
  return boms.reduce((best, b) => (b.version_no > best.version_no ? b : best)).id
}

export type BomEditActionKey = 'edit' | 'editMeta' | 'revise' | 'delete'

/** Bản còn sửa được đầu phiếu và dòng: nháp, chờ duyệt. Hiệu lực chỉ lập bản thay; hết hiệu lực chỉ xem. */
export function isBomEditable(bom: Pick<BomSummary, 'status'>): boolean {
  return bom.status === BOM_STATUS_CODE.DRAFT || bom.status === BOM_STATUS_CODE.PENDING
}

/**
 * Nút sửa của một bản (duoc-CR-824, đợt 1b), tách khỏi `getBomActions` để vòng đời không đổi:
 * `edit` (nháp, chờ duyệt, cần `bom.write`), `editMeta` (hiệu lực: ghi chú và hiệu lực đến; hết hiệu lực: chỉ ghi chú; cần `bom.write`, tách khỏi sửa dòng), `revise` (hiệu lực, cần `bom.create`), `delete` (nháp, cần `bom.delete`; chờ duyệt không xóa
 * được ở máy chủ nên không hiện). Backend vẫn chặn thật.
 */
export function getBomEditActions(bom: Pick<BomSummary, 'status'>, can: CanFn): BomEditActionKey[] {
  const out: BomEditActionKey[] = []
  if (isBomEditable(bom) && can('bom', 'write')) out.push('edit')
  const metaOnly = bom.status === BOM_STATUS_CODE.ACTIVE || bom.status === BOM_STATUS_CODE.RETIRED
  if (metaOnly && can('bom', 'write')) out.push('editMeta')
  if (bom.status === BOM_STATUS_CODE.ACTIVE && can('bom', 'create')) out.push('revise')
  if (bom.status === BOM_STATUS_CODE.DRAFT && can('bom', 'delete')) out.push('delete')
  return out
}

/** Ba ô nơi làm, mục đích, công ty bị khóa ở bản thay (máy chủ trả 400 nếu đổi). */
export function isBomScopeLocked(bom: Pick<BomSummary, 'replaces_bom_id'>): boolean {
  return bom.replaces_bom_id !== null
}
