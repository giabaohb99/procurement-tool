import type { CrudOption } from '@/shared/crud'
import { ITEM_ROLE_CODE } from '@/shared/constants/statuses'
import { stripDiacritics } from '@/shared/utils/vn-text'
import { MATERIAL_ITEM_ROLE, PACKAGING_ITEM_ROLE } from './item-roles'

/** Nhãn thống nhất của danh mục (biên bản 21/12/2026, N5): menu, tiêu đề trang và ô cùng một tên. */
export const ITEM_GROUP_LABEL = 'Phân loại hàng'

/**
 * bao-CR-810 (biên bản 21/12/2026, N4): lọc ô Phân loại hàng theo Loại mã đang chọn.
 *
 * Bảng phân loại chưa có cột loại mã, nên lọc theo TÊN, đúng luật máy chủ dùng để gán loại mã Nguyên liệu
 * (`catalog/item_group_rules.is_material_group_name`): tên là *NL* hoặc bắt đầu *NL* rồi dấu cách là họ nguyên liệu.
 * - Nguyên liệu: chỉ họ NL. Vật tư bao bì: bỏ họ NL. Loại khác: không lọc (chưa có phân loại riêng cho thành phẩm).
 * - Luôn bỏ hai mục *Hàng sẵn kho ncc* / *Hàng ko sẵn kho ncc*: đó là cờ giao hàng, không phải nhóm hàng.
 */
export function isMaterialGroupName(name: string): boolean {
  const key = stripDiacritics(name).trim().replace(/\s+/g, ' ')
  return key === 'nl' || key.startsWith('nl ')
}

/** Mục *sẵn kho ncc* (có hay không chữ *ko*), không phải nhóm hàng. */
export function isSupplierStockFlagName(name: string): boolean {
  return stripDiacritics(name).replace(/\s+/g, ' ').includes('san kho ncc')
}

export function filterItemGroupOptions(options: CrudOption[], itemRole: unknown): CrudOption[] {
  const role = String(itemRole ?? '')
  return options.filter((option) => {
    const name = String(option.label)
    if (isSupplierStockFlagName(name)) return false
    if (role === MATERIAL_ITEM_ROLE) return isMaterialGroupName(name)
    if (role === PACKAGING_ITEM_ROLE) return !isMaterialGroupName(name)
    return true
  })
}

/** Loại mã suy từ phân loại: họ NL là nguyên liệu, phân loại khác là vật tư bao bì, không chọn thì để chưa phân loại. */
export function getItemRoleOfGroup(groupName: string): number {
  if (groupName === '') return ITEM_ROLE_CODE.UNCLASSIFIED
  return isMaterialGroupName(groupName) ? ITEM_ROLE_CODE.MATERIAL : ITEM_ROLE_CODE.PACKAGING
}
