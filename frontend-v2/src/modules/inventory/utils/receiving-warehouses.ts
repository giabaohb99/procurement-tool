import { SUB_WAREHOUSE_KIND_CODE, WAREHOUSE_LEVEL_CODE } from '@/shared/constants/statuses'
import type { ReceivingWarehouse } from '../types/receiving'
import type { Warehouse } from '../types/warehouse'
import { isSystemWarehouse } from './destination-warehouse'

type CatalogueWarehouse = Pick<Warehouse, 'id' | 'warehouse_type' | 'parent_id' | 'level' | 'sub_kind' | 'is_group'>

/**
 * Ô *Kho nhận* của hộp *Ghi lần nhận* (B9, bấm thử 15/12): bỏ kho hệ thống (Đang vận chuyển, Kho cảng và kho con của chúng),
 * kho con Hủy, kho tổng; rồi xếp theo tên kho vật lý, trong mỗi kho vật lý kho thường trước kho lỗi, cùng loại theo tên.
 *
 * `my_warehouses` của máy chủ không mang loại kho nên phải đối với danh mục kho (`/api/warehouses`, cần `warehouse.read`).
 * Chưa có danh mục hoặc kho không có trong danh mục thì giữ (máy chủ vẫn gác lúc ghi), chỉ xếp.
 */
export function arrangeReceivingWarehouses(
  warehouses: readonly ReceivingWarehouse[],
  catalogue: readonly CatalogueWarehouse[] | undefined,
): ReceivingWarehouse[] {
  const byId = new Map<number, CatalogueWarehouse>((catalogue ?? []).map((w) => [w.id, w]))
  const kept = warehouses.filter((w) => {
    const entry = byId.get(w.id)
    if (!entry) return true
    if (entry.is_group || entry.level === WAREHOUSE_LEVEL_CODE.TOTAL) return false
    if (entry.sub_kind === SUB_WAREHOUSE_KIND_CODE.SCRAP) return false
    return !isSystemWarehouse(entry, byId)
  })
  const siteOf = (w: ReceivingWarehouse) => w.parent_name?.trim() || w.name
  return kept.sort(
    (a, b) =>
      siteOf(a).localeCompare(siteOf(b), 'vi') ||
      Number(Boolean(a.parent_name?.trim())) - Number(Boolean(b.parent_name?.trim())) ||
      Number(a.is_defect) - Number(b.is_defect) ||
      a.name.localeCompare(b.name, 'vi') ||
      a.id - b.id,
  )
}
