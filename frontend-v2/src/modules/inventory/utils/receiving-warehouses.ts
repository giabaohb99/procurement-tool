import { SUB_WAREHOUSE_KIND_CODE, WAREHOUSE_LEVEL_CODE, WAREHOUSE_TYPE_CODE } from '@/shared/constants/statuses'
import type { ReceivingWarehouse } from '../types/receiving'
import type { Warehouse } from '../types/warehouse'

type CatalogueWarehouse = Pick<Warehouse, 'id' | 'warehouse_type' | 'parent_id' | 'level' | 'sub_kind' | 'is_group'>

/**
 * Ô *Kho nhận* của hộp *Ghi lần nhận* (B9, bấm thử 15/12): bỏ Đang vận chuyển và kho con của nó, kho con Hủy, kho tổng; rồi
 * xếp theo tên kho vật lý, trong mỗi kho vật lý kho thường trước kho lỗi, cùng loại theo tên. Từ plan 261216 máy chủ trả kho
 * VẬT LÝ (`is_site`, kèm `subs`) thay cho từng kho con; kho vật lý giữ dù mang cờ cũ `is_group`.
 *
 * GIỮ Kho cảng và kho con của nó: hàng nhập khẩu theo ĐMH nhận ở cảng (*Kho cảng › Hàng về cảng*, thiết kế 01 dòng 238, 05 dòng
 * 54; A1 đính chính 15/12).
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
    if (entry.level === WAREHOUSE_LEVEL_CODE.TOTAL) return false
    //  Kho vật lý mang cờ cũ `is_group` (plan 261216 mục 7 điểm 4) nhưng nay là ô chọn chính: máy xếp kho con khi ghi.
    if (entry.is_group && !w.is_site && entry.level !== WAREHOUSE_LEVEL_CODE.SITE) return false
    if (entry.sub_kind === SUB_WAREHOUSE_KIND_CODE.SCRAP) return false
    const parent = entry.parent_id ? byId.get(entry.parent_id) : undefined
    return entry.warehouse_type !== WAREHOUSE_TYPE_CODE.TRANSIT && parent?.warehouse_type !== WAREHOUSE_TYPE_CODE.TRANSIT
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
