import { BOM_LINE_ROLE, BOM_LINE_ROLE_CODE, labelOf } from '@/shared/constants/statuses'
import type { MaterialNeedLine } from '../types/bom-waste'

const FEE_ROLES: readonly number[] = [BOM_LINE_ROLE_CODE.MIXING_FEE, BOM_LINE_ROLE_CODE.PACKING_FEE, BOM_LINE_ROLE_CODE.OTHER_COST]

/** Vai vật tư đầu tiên của dòng; dòng chỉ có vai phí thì không có. */
export const readMainRole = (line: MaterialNeedLine) => line.line_roles.find((role) => !FEE_ROLES.includes(role))

/** Một loại hàng của bảng tính: một dòng, xổ ra mới thấy từng vật tư. */
export interface MaterialGroup {
  key: string
  label: string
  lines: MaterialNeedLine[]
}

/** Gom dòng trực tiếp theo loại hàng, giữ thứ tự loại xuất hiện lần đầu; dòng phí không phải vật tư nên bỏ; `showInner` thì thêm mỗi ruột một nhóm nguyên liệu bên trong. */
export function groupMaterialLines(lines: MaterialNeedLine[], showInner: boolean): MaterialGroup[] {
  const groups = new Map<string, MaterialGroup>()
  const put = (key: string, label: string, line: MaterialNeedLine) => {
    const group = groups.get(key)
    if (group) group.lines.push(line)
    else groups.set(key, { key, label, lines: [line] })
  }
  const goods = lines.filter((l) => readMainRole(l) !== undefined)
  for (const line of goods.filter((l) => l.level === 1)) {
    const role = readMainRole(line)
    put(`role-${role}`, labelOf(BOM_LINE_ROLE, String(role)) || 'Vật tư', line)
  }
  if (showInner) for (const line of goods.filter((l) => l.level > 1)) put(`in-${line.parent_product_code}`, `Trong ${line.parent_product_code}`, line)

  return [...groups.values()]
}
