import { WAREHOUSE_LEVEL_CODE } from '@/shared/constants/statuses'
import type { StockDoc } from '../types/stock-doc'
import type { Warehouse } from '../types/warehouse'

/**
 * Tên kho con kèm kho vật lý: `Agama › Hàng DEGO`. Sau khi xếp ba cấp, nhiều nơi cùng có kho con *Hàng DEGO* nên tên kho
 * con đứng một mình không biết là kho nào (A1, 14/12/2026). Thiếu tên kho vật lý hoặc trùng tên kho con thì chỉ ghi một tên.
 */
export function siteSubLabel(siteName: string | null | undefined, subName: string | null | undefined): string {
  const sub = subName ?? ''
  const site = siteName?.trim()
  return site && site !== sub ? `${site} › ${sub}` : sub
}

/** Nhãn một kho trong ô lọc: kho con thì kèm kho vật lý chứa nó (`parent_name`), kho cấp khác giữ tên. */
export function warehouseOptionLabel(w: Pick<Warehouse, 'name' | 'level' | 'parent_name'>): string {
  return w.level === WAREHOUSE_LEVEL_CODE.SUB ? siteSubLabel(w.parent_name, w.name) : w.name
}

/**
 * Ô *Kho* của một phiếu: kho xuất, và kho nhận nếu là phiếu chuyển. Kho nhận cùng kho vật lý thì không lặp tên kho vật
 * lý (`Dego Cần Thơ › Bao bì` sang `Thành phẩm`).
 */
export function docWarehouseText(
  doc: Pick<StockDoc, 'warehouse_name' | 'warehouse_site_name' | 'to_warehouse_name' | 'to_warehouse_site_name'>,
): { from: string; to: string } {
  const from = siteSubLabel(doc.warehouse_site_name, doc.warehouse_name)
  if (!doc.to_warehouse_name) return { from, to: '' }
  const sameSite = Boolean(doc.to_warehouse_site_name) && doc.to_warehouse_site_name === doc.warehouse_site_name
  return { from, to: sameSite ? doc.to_warehouse_name : siteSubLabel(doc.to_warehouse_site_name, doc.to_warehouse_name) }
}
