import type { SortValue } from '@/shared/utils/compare-sort-values'

/**
 * Giá trị để `LinesTable` xếp một ô theo trường trùng tên khóa cột — bản sao luật mặc định của bảng (`readRowField`, không
 * export). Cần vì khai `getSortValue` là THAY HẲN luật mặc định: chỉ trả giá trị cho vài cột đặc biệt rồi bỏ `undefined` cho
 * phần còn lại là mọi cột khác mất nút xếp.
 */
export function sortFieldOf(row: object, key: string): SortValue {
  const value = (row as Record<string, unknown>)[key]
  if (typeof value === 'string' || typeof value === 'number' || typeof value === 'boolean') return value
  return value === null ? null : undefined
}
