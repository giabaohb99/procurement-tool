import { matchesVietnamese } from '@/shared/utils/vn-text'
import type { StockReason } from '../types/stock-doc'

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
 * Lọc danh mục Loại nhập xuất tại trình duyệt (bảng nạp đủ mọi dòng, chưa tới 50 loại).
 * Ô tìm khớp mã hoặc tên, không phân biệt dấu; `lock` tách loại *Hệ thống* (máy gọi đích danh, khóa ngăn) với loại sửa được.
 */
export function filterStockReasons(rows: StockReason[] | undefined, filters: StockReasonFilters): StockReason[] {
  const keyword = filters.q.trim()
  return (rows ?? []).filter((row) => {
    if (filters.status === REASON_STATUS_ACTIVE && !row.is_active) return false
    if (filters.status === REASON_STATUS_INACTIVE && row.is_active) return false
    if (filters.lock === REASON_LOCK_SYSTEM && !row.bins_locked) return false
    if (filters.lock === REASON_LOCK_EDITABLE && row.bins_locked) return false
    return !keyword || matchesVietnamese([row.code, row.name], keyword)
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
