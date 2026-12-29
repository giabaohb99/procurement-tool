import { useState } from 'react'

import type { DataTablePagination } from '@/shared/data-table'
import { useHasChanged } from '@/shared/hooks/use-has-changed'

const DEFAULT_PAGE_SIZE = 10

/**
 * Phân trang tại trình duyệt cho bảng đã nạp ĐỦ mọi dòng (giấy tờ của một hồ sơ, pháp lý của một mã). `focusIndex` là dòng cần thấy ngay khi mở
 * (giấy được tô nổi): chưa bấm trang nào thì đứng ở trang chứa nó. Xóa hay lọc bớt làm trang đang xem không còn thì lùi về trang cuối; `filterKey` đổi thì về trang 1.
 */
export function useClientPagination<T>(rows: T[], unitLabel: string, { focusIndex = -1, filterKey = '' }: { focusIndex?: number; filterKey?: string } = {}) {
  const [picked, setPage] = useState<number | null>(null)
  const [pageSize, setPageSize] = useState(DEFAULT_PAGE_SIZE)
  if (useHasChanged(filterKey)) setPage(1)
  const pageCount = Math.max(1, Math.ceil(rows.length / pageSize))
  const page = Math.min(picked ?? Math.floor(Math.max(focusIndex, 0) / pageSize) + 1, pageCount)
  const pagination: DataTablePagination = { page, pageSize, total: rows.length, onPageChange: setPage, onPageSizeChange: setPageSize, unitLabel, alwaysVisible: true }
  return { pageRows: rows.slice((page - 1) * pageSize, page * pageSize), pagination }
}
