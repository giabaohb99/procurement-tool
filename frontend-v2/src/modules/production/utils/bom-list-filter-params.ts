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
  }
}

/** Số ô lọc nâng cao đang bật (nằm trong *Lọc thêm*); khoảng ngày tính là một. */
export function countAdvancedBomFilters(values: BomListFilterValues): number {
  return [values.role, values.unnamed, values.revision].filter((v) => v !== ALL).length + (values.from || values.to ? 1 : 0)
}
