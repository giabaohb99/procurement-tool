import type { PermissionAction, PermissionEntity } from '@/core/authorization/permission-types'
import { BOM_CONTENT_TYPES, BOM_LINE_ROLE, type StatusOption } from '@/shared/constants/statuses'

/**
 * Loại nội dung của định mức (duoc-CR-933): mỗi loại một khóa quyền, khai MỘT chỗ ở `backend/app/core/bom_content.py` và sinh sang
 * `BOM_CONTENT_TYPES`. Thêm loại mới thì sửa bảng đó rồi chạy `gen_status_ts.py`, tệp này không phải đổi.
 */
interface BomContentType {
  entity: PermissionEntity
  label: string
  line_roles: readonly number[]
  item_roles: readonly number[]
  header_fields: readonly string[]
}

type CanFn = (entity: PermissionEntity, action: PermissionAction) => boolean

const CONTENT_TYPES: readonly BomContentType[] = BOM_CONTENT_TYPES

/** Khóa nền: có khóa này mới vào được phần định mức. */
export const BOM_BASE_ENTITY = CONTENT_TYPES[0].entity

/** Các khóa còn lại, mỗi khóa một loại nội dung thêm. */
export const BOM_EXTRA_ENTITIES: readonly PermissionEntity[] = CONTENT_TYPES.slice(1).map((t) => t.entity)

/** Loại mã này có định mức mà người dùng xem được không. Loại mã chưa khai ở bảng thì coi như không (khớp máy chủ). */
export function canReadProductBom(itemRole: number | null | undefined, can: CanFn): boolean {
  const type = CONTENT_TYPES.find((t) => t.item_roles.includes(itemRole ?? 0))
  if (!type) return CONTENT_TYPES.every((t) => can(t.entity, 'read'))
  return can(BOM_BASE_ENTITY, 'read') && can(type.entity, 'read')
}

/** Vai chọn được khi sửa dòng: chỉ vai thuộc các loại người đó được sửa ở bản này (máy chủ cũng chặn). */
export function listBomLineRoleOptions(editable: readonly string[]): readonly StatusOption[] {
  const allowed = new Set(CONTENT_TYPES.filter((t) => editable.includes(t.entity)).flatMap((t) => t.line_roles))
  return BOM_LINE_ROLE.filter((o) => allowed.has(Number(o.value)))
}

/** Ô đầu phiếu thuộc một loại nội dung (vd tỷ trọng) mà người đó không được sửa. */
export function isBomHeaderFieldLocked(field: string, editable: readonly string[]): boolean {
  return CONTENT_TYPES.some((t) => t.header_fields.includes(field) && !editable.includes(t.entity))
}

/** Các khóa sửa được ở một bản: lấy theo máy chủ (có tính người lập); máy chủ cũ chưa trả thì suy từ quyền vai trò. */
export function listEditableBomTypes(fromServer: readonly string[] | undefined, can: CanFn): readonly string[] {
  return fromServer ?? CONTENT_TYPES.filter((t) => can(t.entity, 'write')).map((t) => t.entity)
}
