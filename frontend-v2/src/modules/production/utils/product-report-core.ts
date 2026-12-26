import type { SameCoreRow } from '../types/product-report'

/** Lượng ruột cho một đơn vị thành phẩm, vd *0,9 Kg / Chai*; định mức chưa đủ số để tính thì trống. */
export function formatCoreQty(row: Pick<SameCoreRow, 'qty_per_unit' | 'unit_name' | 'base_unit_name'>): string {
  if (row.qty_per_unit === null) return ''
  const qty = [row.qty_per_unit.toLocaleString('vi-VN', { maximumFractionDigits: 6 }), row.unit_name].filter(Boolean).join(' ')
  return row.base_unit_name ? `${qty} / ${row.base_unit_name}` : qty
}
