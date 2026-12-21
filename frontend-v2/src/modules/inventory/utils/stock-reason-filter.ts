import { stripDiacritics } from '@/shared/utils/vn-text'
import type { StockReason } from '../types/stock-doc'
import { canHaveFromBin, canHaveToBin } from './stock-reason-bins'

/** Giá trị "không lọc" của các ô chọn trên màn Loại nhập xuất. */
export const REASON_FILTER_ALL = 'all'
export const REASON_STATUS_ACTIVE = 'active'
export const REASON_STATUS_INACTIVE = 'inactive'
export const REASON_LOCK_SYSTEM = 'system'
export const REASON_LOCK_EDITABLE = 'editable'

export interface StockReasonFilters {
  q: string
  status: string
  lock: string
}

/**
 * Gõ không dấu thì so bỏ dấu (*xuat huy* ra *Xuất hủy*); gõ CÓ dấu thì so đúng dấu, để *hủy* không ra *Chuyển kho*
 * (bỏ dấu thì c-huy-en chứa *huy*, Agent 3 soát dev 21/12).
 */
function matchesKeyword(fields: string[], keyword: string): boolean {
  const plain = stripDiacritics(keyword)
  const typedAccents = plain !== keyword.toLowerCase()
  const needle = typedAccents ? keyword.normalize('NFC').toLowerCase() : plain
  return fields.some((field) =>
    (typedAccents ? (field || '').normalize('NFC').toLowerCase() : stripDiacritics(field)).includes(needle),
  )
}

/** Loại có ô ngăn nào người dùng sửa được không: loại hệ thống thì không; loại phiếu nhập không có ngăn đi lẫn ngăn đến. */
export function hasEditableBins(row: Pick<StockReason, 'bins_locked' | 'doc_type'>): boolean {
  return !row.bins_locked && (canHaveFromBin(row.doc_type) || canHaveToBin(row.doc_type))
}

/**
 * Lọc danh mục Loại nhập xuất tại trình duyệt (bảng nạp đủ mọi dòng, chưa tới 50 loại).
 * Ô tìm khớp mã hoặc tên; `lock` tách loại *Hệ thống* (máy gọi đích danh, khóa ngăn) với loại có ô ngăn sửa được.
 */
export function filterStockReasons(rows: StockReason[] | undefined, filters: StockReasonFilters): StockReason[] {
  const keyword = filters.q.trim()
  return (rows ?? []).filter((row) => {
    if (filters.status === REASON_STATUS_ACTIVE && !row.is_active) return false
    if (filters.status === REASON_STATUS_INACTIVE && row.is_active) return false
    if (filters.lock === REASON_LOCK_SYSTEM && !row.bins_locked) return false
    //  Loại phiếu nhập không có ô ngăn nào sửa được, nên không lọt vào nhóm *Sửa được ngăn* (Agent 3 soát dev 21/12, lỗi 8-1).
    if (filters.lock === REASON_LOCK_EDITABLE && !hasEditableBins(row)) return false
    return !keyword || matchesKeyword([row.code, row.name], keyword)
  })
}

/** Có ô lọc nào đang bật không (để câu bảng rỗng nói *không khớp bộ lọc* thay vì *chưa có*). */
export function isFilteringStockReasons(filters: StockReasonFilters, docType: string): boolean {
  return (
    Boolean(filters.q.trim()) ||
    docType !== REASON_FILTER_ALL ||
    filters.status !== REASON_FILTER_ALL ||
    filters.lock !== REASON_FILTER_ALL
  )
}
