import { stripDiacritics } from '@/shared/utils/vn-text'
import type { ProductSupplierCode } from '../types/product-supplier-code'

/**
 * Lọc cặp mã theo ô tìm của thẻ *Mã nhà cung cấp*: mã / tên nhà cung cấp, mã / tên bên họ; không phân biệt hoa thường và dấu.
 * Lọc tại trình duyệt vì thẻ đã nạp đủ cặp của một mã (tham số `q` của máy chủ chỉ tìm theo mã của mình, ở đây mọi dòng như nhau).
 */
export function filterSupplierCodes(rows: ProductSupplierCode[] | undefined, keyword: string): ProductSupplierCode[] | undefined {
  const words = stripDiacritics(keyword).split(/\s+/).filter(Boolean)
  if (!rows || words.length === 0) return rows
  return rows.filter((row) => {
    const text = stripDiacritics([row.supplier_code, row.supplier_name, row.supplier_item_code, row.supplier_item_name].filter(Boolean).join(' '))
    return words.every((word) => text.includes(word))
  })
}
