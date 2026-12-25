import { SUB_KIND } from '../config/sub-warehouse-kind-style'
import type { StockItemKpi, SubQtyRow } from '../types/stock-matrix'
import { toNum } from './stock-matrix'

/** Hàng chờ kiểm: khối tổng của một mã không có số này nên cộng từ các ngăn chờ kiểm. */
export function sumPendingQty(rows: SubQtyRow[] = []): number {
  return rows.reduce((sum, row) => sum + (row.sub_kind === SUB_KIND.PENDING_QC ? (toNum(row.qty) ?? 0) : 0), 0)
}

/** Phần tổng tồn chưa nằm ở ô nào (hàng ở Kho cảng...): phải hiện ra để cộng các ô lại vẫn đúng tổng. */
export function getUnlistedQty(kpi: StockItemKpi | undefined, pending: number): number {
  const listed = pending + (toNum(kpi?.usable_qty) ?? 0) + (toNum(kpi?.defect_qty) ?? 0) + (toNum(kpi?.transit_qty) ?? 0)
  const rest = (toNum(kpi?.qty) ?? 0) - listed
  //  Số lượng có ba số lẻ, nhỏ hơn nữa là sai số cộng của máy.
  return rest >= 0.001 ? rest : 0
}

export interface SiteStock {
  key: string
  name: string
  qty: number
  rows: SubQtyRow[]
}

/** Gom dòng tồn (mỗi ngăn, thương hiệu, công ty một dòng) dưới từng kho; kho và dòng nhiều hàng nhất đứng trước, bỏ dòng hết hàng. */
export function groupStockBySite(rows: SubQtyRow[] = []): SiteStock[] {
  const sites = new Map<string, SiteStock>()
  for (const row of rows) {
    const qty = toNum(row.qty)
    if (!qty) continue
    const name = row.site_name || row.sub_name || 'Kho chưa đặt tên'
    const key = String(row.site_id ?? name)
    const site = sites.get(key) ?? { key, name, qty: 0, rows: [] }
    site.rows.push(row)
    site.qty += qty
    sites.set(key, site)
  }
  const list = [...sites.values()].sort((a, b) => b.qty - a.qty)
  for (const site of list) site.rows.sort((a, b) => (toNum(b.qty) ?? 0) - (toNum(a.qty) ?? 0))
  return list
}
