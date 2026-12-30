import type { BomListFilterValues } from '../hooks/use-bom-list-filters'
import type { BomListParams } from '../types/bom'

/** Giá trị của ô lọc chưa chọn. */
const ALL = 'all'
const toFlag = (value: string) => value === 'true'

/** Dịch các ô lọc định mức thành tham số của `GET /api/boms`, bỏ ô chưa lọc. Dùng chung cho màn *Định mức* và bảng trong trang mã. */
export function buildBomFilterParams(values: BomListFilterValues): BomListParams {
  return {
    ...(values.statuses.length ? { status: values.statuses.map(Number) } : {}),
    ...(values.processor !== ALL ? { processor_id: Number(values.processor) } : {}),
    ...(values.purpose !== ALL ? { purpose: Number(values.purpose) } : {}),
    ...(values.isDefault !== ALL ? { is_default: toFlag(values.isDefault) } : {}),
    ...(values.role !== ALL ? { item_role: Number(values.role) } : {}),
    ...(values.unnamed !== ALL ? { has_unnamed_lines: toFlag(values.unnamed) } : {}),
    ...(values.revision !== ALL ? { is_revision: toFlag(values.revision) } : {}),
    ...(values.from ? { updated_from: values.from } : {}),
    ...(values.to ? { updated_to: values.to } : {}),
    ...(values.validity !== ALL ? { validity: values.validity } : {}),
    ...(values.component !== ALL ? { component_id: Number(values.component) } : {}),
    ...(values.carton !== ALL ? { carton_qty: Number(values.carton) } : {}),
    ...(values.wasteSet !== ALL ? { waste_set_id: Number(values.wasteSet) } : {}),
    ...(values.validFrom ? { valid_from: values.validFrom } : {}),
    ...(values.validTo ? { valid_to: values.validTo } : {}),
  }
}

/** Số ô lọc đang bật ở hàng ngoài. */
export function countBasicBomFilters(values: BomListFilterValues): number {
  return (values.statuses.length ? 1 : 0) + [values.processor, values.purpose, values.isDefault, values.validity].filter((v) => v !== ALL).length
}

/** Số ô lọc nâng cao đang bật (nằm trong *Lọc thêm*); mỗi khoảng ngày tính là một. */
export function countAdvancedBomFilters(values: BomListFilterValues): number {
  return [values.role, values.unnamed, values.revision, values.component, values.carton, values.wasteSet].filter((v) => v !== ALL).length
    + (values.from || values.to ? 1 : 0) + (values.validFrom || values.validTo ? 1 : 0)
}
