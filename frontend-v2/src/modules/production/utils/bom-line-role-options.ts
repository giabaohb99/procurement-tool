import { BOM_LINE_ROLE, BOM_LINE_ROLE_CODE, type StatusOption } from '@/shared/constants/statuses'

/** Vai của dòng công thức, khớp `FORMULA_LINE_ROLES` ở `bom/formula_access.py`. */
const FORMULA_LINE_ROLES: readonly string[] = [
  BOM_LINE_ROLE_CODE.INTERMEDIATE,
  BOM_LINE_ROLE_CODE.RAW_MATERIAL,
  BOM_LINE_ROLE_CODE.ADDITIVE,
].map(String)

/** Vai chọn được khi sửa dòng: người chưa có quyền xem bán thành phẩm không thêm được dòng ruột, nguyên liệu, phụ gia (máy chủ cũng chặn). */
export function listBomLineRoleOptions(canFormula: boolean): readonly StatusOption[] {
  return canFormula ? BOM_LINE_ROLE : BOM_LINE_ROLE.filter((o) => !FORMULA_LINE_ROLES.includes(String(o.value)))
}
