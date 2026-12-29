import { useState } from 'react'

import { COMPACT_PAGE_SIZE, COMPACT_PAGINATION } from '@/shared/data-table'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'

/**
 * Phân trang tại màn cho bảng mà máy chủ đã trả đủ dòng (*Số lượng ở …*, *Đơn mua hàng có mã này*). `resetKey` đổi thì về trang 1.
 * Dòng bớt đi làm trang đang đứng rỗng thì lùi về trang cuối còn dòng.
 */
export function useLocalPages<T>(rows: readonly T[], resetKey: unknown, unitLabel: string) {
  const [pageSize, setPageSize] = useState<number>(COMPACT_PAGE_SIZE)
  const [wanted, setPage] = usePageResetOnFilterChange([resetKey, pageSize])
  const page = Math.min(wanted, Math.max(1, Math.ceil(rows.length / pageSize)))
  const start = (page - 1) * pageSize
  return {
    pageRows: rows.slice(start, start + pageSize),
    /** Vị trí của dòng đầu trang trong cả danh sách. */
    start,
    pagination: {
      ...COMPACT_PAGINATION,
      page,
      pageSize,
      total: rows.length,
      onPageChange: setPage,
      onPageSizeChange: setPageSize,
      unitLabel,
    },
  }
}
