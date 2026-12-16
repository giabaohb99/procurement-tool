import type { BomLine } from '../types/bom'

/** Bản ghim của thành phần và mã cùng ruột (tên do máy chủ trả, BE-10); máy chủ cũ chưa trả tên thì hiện số id. */
export function pinText(line: BomLine): string {
  return line.component_bom_id ? `Ghim bản ${line.component_bom_code || `#${line.component_bom_id}`}` : ''
}
export function sameText(line: BomLine): string {
  if (!line.same_as_product_id) return ''
  return `Cùng ruột ${line.same_as_product_code || `#${line.same_as_product_id}`}${line.same_as_product_name ? ` · ${line.same_as_product_name}` : ''}`
}
