import { SUB_WAREHOUSE_KIND_CODE, WAREHOUSE_LEVEL_CODE } from '@/shared/constants/statuses'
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
 * Nhãn kho ở màn nhận hàng (N4): *Kho vật lý › Kho con*. Máy chủ trả `parent_name` cho mọi kho (Agent 4, aee00385d); kho không
 * có cha trả chuỗi rỗng nên chỉ ghi tên. Kho lỗi ghi thêm đuôi.
 */
export function receivingWarehouseLabel(w: { name: string; parent_name?: string | null; is_defect?: boolean }): string {
  const base = siteSubLabel(w.parent_name, w.name)
  return w.is_defect ? `${base} · Kho lỗi` : base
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

/** Thứ tự kho con trong một kho vật lý: Dùng được, Chờ kiểm, Lỗi, Giữ hộ, Hủy (A1, 15/12); loại lạ xuống cuối. */
const SUB_KIND_RANK: Readonly<Record<number, number>> = {
  [SUB_WAREHOUSE_KIND_CODE.USABLE]: 1,
  [SUB_WAREHOUSE_KIND_CODE.PENDING_QC]: 2,
  [SUB_WAREHOUSE_KIND_CODE.DEFECT]: 3,
  [SUB_WAREHOUSE_KIND_CODE.HELD]: 4,
  [SUB_WAREHOUSE_KIND_CODE.SCRAP]: 5,
}

type SortableWarehouse = Pick<Warehouse, 'id' | 'name' | 'level' | 'parent_name' | 'sub_kind'>

/**
 * Xếp kho cho ô chọn (bấm thử 15/12: danh mục trả theo id giảm dần nên *ADU › Giữ hộ*, *ADU › Hủy* đứng đầu): theo tên kho vật
 * lý, trong mỗi kho vật lý chính nó trước, rồi kho con theo `SUB_KIND_RANK`, cùng loại thì theo tên. Không đổi mảng gốc.
 */
export function sortWarehousesBySite<T extends SortableWarehouse>(warehouses: readonly T[]): T[] {
  const siteOf = (w: T) => (w.level === WAREHOUSE_LEVEL_CODE.SUB ? w.parent_name?.trim() || w.name : w.name)
  const rankOf = (w: T) => (w.level === WAREHOUSE_LEVEL_CODE.SUB ? (SUB_KIND_RANK[w.sub_kind ?? 0] ?? 9) : 0)
  return [...warehouses].sort(
    (a, b) =>
      siteOf(a).localeCompare(siteOf(b), 'vi') || rankOf(a) - rankOf(b) || a.name.localeCompare(b.name, 'vi') || a.id - b.id,
  )
}
