import { SUB_WAREHOUSE_KIND_CODE, WAREHOUSE_LEVEL_CODE } from '@/shared/constants/statuses'
import type { StockDoc } from '../types/stock-doc'
import type { Warehouse } from '../types/warehouse'
import { USABLE_BIN_LABEL } from './receipt-route'

/**
 * Tên kho con kèm kho vật lý: `Agama › Lỗi`. Sau khi xếp ba cấp, nhiều nơi cùng có kho con *Lỗi* nên tên kho con đứng một mình
 * không biết là kho nào (A1, 14/12/2026). Thiếu tên kho vật lý hoặc trùng tên kho con thì chỉ ghi một tên.
 *
 * Ngăn Dùng được (`subKind` 1) ghi **tên kho vật lý** (bao-CR-810 rút gọn kho con, plan 261216 mục 2.1): người dùng gọi đó là
 * tồn của kho *Dego Cần Thơ*, không phải *Dego Cần Thơ › Bao bì*. Cùng luật `warehouse_labels` của máy chủ. Không biết loại
 * (`subKind` vắng) thì giữ cách ghi cũ.
 */
export function siteSubLabel(
  siteName: string | null | undefined,
  subName: string | null | undefined,
  subKind?: number | null,
): string {
  const sub = subName ?? ''
  const site = siteName?.trim()
  if (site && subKind === SUB_WAREHOUSE_KIND_CODE.USABLE) return site
  return site && site !== sub ? `${site} › ${sub}` : sub
}

/**
 * Tên một kho con trong màn của chính kho vật lý đó (hộp chuyển giữa kho con, chuyển hủy, dải tiêu đề): như `siteSubLabel`, nhưng
 * kho cũ còn nhiều ngăn Dùng được (*Nguyên liệu*, *Bao bì*) thì giữ tên ngăn để các mục của ô chọn không trùng nhau.
 */
export function siteSubLabelIn(
  site: { name: string; subs: readonly { sub_kind: number; is_active: boolean }[] },
  sub: { name: string; sub_kind: number } | null | undefined,
): string {
  if (!sub) return ''
  const usableCount = site.subs.filter((item) => item.is_active && item.sub_kind === SUB_WAREHOUSE_KIND_CODE.USABLE).length
  return siteSubLabel(site.name, sub.name, usableCount > 1 ? undefined : sub.sub_kind)
}

/**
 * Tên kho vật lý ghi kèm chữ *Kho* (*Kho Dego Cần Thơ*) cho câu báo và hộp nhận hàng đi đường. Tên kho đã mở đầu bằng *Kho* thì
 * không thêm lần nữa (*Kho Lab Dego*), cùng câu của máy chủ. Ô / cột *Vào ngăn* không dùng hàm này nữa: ngăn Dùng được ghi
 * *Dùng được* như mọi ngăn (N3 demo dev 21/12).
 */
export function usableSubLabel(siteName: string | null | undefined): string {
  const name = siteName?.trim() ?? ''
  if (!name) return ''
  //  So cả chữ *Kho* chứ không so ba ký tự đầu: *Khoái Châu* không phải tên đã có chữ Kho.
  return /^kho(\s|$)/iu.test(name) ? name : `Kho ${name}`
}

/**
 * Nhãn một kho trong ô lọc: kho con thì kèm kho vật lý chứa nó (`parent_name`), ngăn Dùng được ghi tên kho vật lý. Ô chọn liệt kê
 * nhiều kho thì dùng `buildWarehouseOptionLabeler` để kho cũ còn nhiều ngăn Dùng được không ra hai mục trùng tên.
 */
export function warehouseOptionLabel(w: Pick<Warehouse, 'name' | 'level' | 'parent_name' | 'sub_kind'>): string {
  return w.level === WAREHOUSE_LEVEL_CODE.SUB ? siteSubLabel(w.parent_name, w.name, w.sub_kind) : w.name
}

type LabeledWarehouse = Pick<Warehouse, 'name' | 'level' | 'parent_name' | 'sub_kind' | 'parent_id' | 'is_active'>

/**
 * Hàm đặt nhãn cho một danh mục kho (bao-CR-810 rút gọn kho con): như `warehouseOptionLabel`, nhưng kho vật lý cũ còn từ hai ngăn
 * Dùng được đang dùng trở lên (*Nguyên liệu*, *Bao bì*) thì giữ *Kho › Ngăn* cho các ngăn đó, không thì hai mục cùng ghi
 * *Dego Cần Thơ* và người dùng không biết chọn mục nào.
 */
export function buildWarehouseOptionLabeler(list: readonly LabeledWarehouse[]): (w: LabeledWarehouse) => string {
  const usableBySite = new Map<number, number>()
  for (const w of list) {
    if (w.level !== WAREHOUSE_LEVEL_CODE.SUB || w.parent_id == null || !w.is_active) continue
    if (w.sub_kind !== SUB_WAREHOUSE_KIND_CODE.USABLE) continue
    usableBySite.set(w.parent_id, (usableBySite.get(w.parent_id) ?? 0) + 1)
  }
  return (w) => {
    if (w.level !== WAREHOUSE_LEVEL_CODE.SUB) return w.name
    const several = w.parent_id != null && (usableBySite.get(w.parent_id) ?? 0) > 1
    return siteSubLabel(w.parent_name, w.name, several ? undefined : w.sub_kind)
  }
}

/**
 * Nhãn kho ở màn nhận hàng (N4): *Kho vật lý › Kho con*. Máy chủ trả `parent_name` cho mọi kho (Agent 4, aee00385d); kho không
 * có cha trả chuỗi rỗng nên chỉ ghi tên. Kho vật lý chỉ ghi tên của nó, không kèm *Kho tổng ›* (soát dev 21/12). Kho lỗi ghi
 * thêm đuôi.
 */
export function receivingWarehouseLabel(w: {
  name: string
  parent_name?: string | null
  is_defect?: boolean
  is_site?: boolean
}): string {
  const base = w.is_site ? w.name : siteSubLabel(w.parent_name, w.name)
  return w.is_defect ? `${base} · Kho lỗi` : base
}

/**
 * Ô *Kho* của một phiếu: kho xuất, và kho nhận nếu là phiếu chuyển. Kho nhận cùng kho vật lý thì không lặp tên kho vật
 * lý (`Dego Cần Thơ › Bao bì` sang `Thành phẩm`).
 */
export function docWarehouseText(
  doc: Pick<
    StockDoc,
    'warehouse_name' | 'warehouse_site_name' | 'to_warehouse_name' | 'to_warehouse_site_name' | 'warehouse_kind' | 'to_warehouse_kind'
  >,
): { from: string; to: string } {
  const from = siteSubLabel(doc.warehouse_site_name, doc.warehouse_name, doc.warehouse_kind)
  if (!doc.to_warehouse_name) return { from, to: '' }
  const sameSite = Boolean(doc.to_warehouse_site_name) && doc.to_warehouse_site_name === doc.warehouse_site_name
  //  Ngăn Dùng được cùng kho vật lý: ghi tên kho (không lặp *›*), giống câu của máy chủ.
  if (sameSite && doc.to_warehouse_kind !== SUB_WAREHOUSE_KIND_CODE.USABLE) return { from, to: doc.to_warehouse_name }
  return { from, to: siteSubLabel(doc.to_warehouse_site_name, doc.to_warehouse_name, doc.to_warehouse_kind) }
}

/** Kho đến của phiếu chuyển theo dữ liệu máy chủ: cùng luật `siteSubLabel`. Trống khi phiếu chưa có kho đến. */
export function docDestinationLabel(
  doc: Pick<StockDoc, 'dest_warehouse_name' | 'dest_warehouse_site_name' | 'dest_warehouse_kind'>,
): string {
  return siteSubLabel(doc.dest_warehouse_site_name, doc.dest_warehouse_name, doc.dest_warehouse_kind)
}

/**
 * Tên một ngăn khi câu đã nói tên kho vật lý ở trước: ngăn Dùng được ghi *Dùng được* (N3 demo dev 21/12), vì tên lưu của nó là
 * tên riêng từng kho (*Hàng DEGO*, *Bao bì*). Không biết loại thì giữ tên lưu.
 */
export function binLabel(name: string | null | undefined, subKind?: number | null): string {
  return subKind === SUB_WAREHOUSE_KIND_CODE.USABLE ? USABLE_BIN_LABEL : (name ?? '')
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
