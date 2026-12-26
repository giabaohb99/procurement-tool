import { useMemo, useState, type ReactNode } from 'react'

import { DataTable, type DataTableColumn } from '@/shared/data-table'
import type { PaginatedResult } from '@/shared/types/api'
import type { SystemAuditLogItem } from '../api/audit-log-api'
import { buildAuditLogColumns } from '../config/audit-log-columns'
import { AuditLogCard } from './audit-log-card'
import { AuditLogDetailDialog } from './audit-log-detail-dialog'

interface AuditLogTableProps {
  data: PaginatedResult<SystemAuditLogItem> | undefined
  isLoading: boolean
  isError: boolean
  onRefresh: () => void
  page: number
  pageSize: number
  onPageChange: (page: number) => void
  onPageSizeChange: (size: number) => void
  storageKey: string
  /** Bộ cột riêng của màn; bỏ trống = bộ cột của màn *Nhật ký hệ thống* (có số nhật ký và nút xem chi tiết). */
  columns?: DataTableColumn<SystemAuditLogItem>[]
  toolbar: ReactNode
  emptyMessage?: string
  filtersActive?: boolean
  onResetFilters?: () => void
}

/**
 * Bảng nhật ký nghiệp vụ kèm hộp chi tiết (tách khỏi màn *Nhật ký nghiệp vụ* ở duoc-CR-915): màn dùng nó tự lo bộ lọc và lượt gọi API,
 * ở đây lo cột, thẻ điện thoại và hộp chi tiết khi bấm một dòng.
 */
export function AuditLogTable({
  data,
  page,
  pageSize,
  onPageChange,
  onPageSizeChange,
  columns: ownColumns,
  emptyMessage = 'Không tìm thấy nhật ký thao tác nào.',
  ...table
}: AuditLogTableProps) {
  const [selected, setSelected] = useState<SystemAuditLogItem | null>(null)
  const defaultColumns = useMemo(() => buildAuditLogColumns(setSelected), [])
  return (
    <>
      <DataTable
        fillHeight
        columns={ownColumns ?? defaultColumns}
        idColumn={ownColumns ? false : undefined}
        rows={data?.items}
        getRowId={(r) => String(r.id)}
        onRowClick={setSelected}
        emptyMessage={emptyMessage}
        pagination={{ page, pageSize, total: data?.total ?? 0, onPageChange, onPageSizeChange, unitLabel: 'nhật ký' }}
        mobileCard={(log) => <AuditLogCard log={log} />}
        {...table}
      />
      <AuditLogDetailDialog log={selected} onClose={() => setSelected(null)} />
    </>
  )
}
