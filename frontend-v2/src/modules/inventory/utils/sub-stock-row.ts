import type { SubStockRow } from '../types/warehouse-site'

/**
 * Khóa một dòng tồn của kho con: đủ các trường máy chủ tách dòng (`stock_matrix.py`, `SubStockRow`): mã, thương hiệu, tình
 * trạng, công ty, lô, chủ hàng. Thiếu công ty hay chủ hàng thì hai dòng khác công ty / khác chủ hàng trùng khóa, bảng gộp nhầm
 * hoặc chọn nhầm dòng (N5 phần B).
 */
export function getSubStockRowId(row: SubStockRow): string {
  return [
    row.product_id,
    row.brand_id ?? 0,
    row.condition,
    row.company_id ?? 0,
    row.lot_id ?? row.lot_code,
    row.owner_type,
    row.owner_id ?? 0,
  ].join('-')
}
