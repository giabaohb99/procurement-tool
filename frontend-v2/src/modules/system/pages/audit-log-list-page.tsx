import { RotateCw, Search } from 'lucide-react'
import { useState } from 'react'

import { appConfig } from '@/core/config/app-config'
import {
  ConditionalFilter,
  FilterProvider,
  useFilterQuery,
} from '@/shared/conditional-filter'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { Input } from '@/shared/ui/input'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'

import { AuditLogTable } from '../components/audit-log-table'
import { AUDIT_LOG_FILTER_FIELDS } from '../config/audit-log-filter-fields'
import { useAuditLogs } from '../hooks/use-audit-logs'

export function AuditLogListPage() {
  return (
    <FilterProvider config={{ fields: AUDIT_LOG_FILTER_FIELDS }}>
      <AuditLogListContent />
    </FilterProvider>
  )
}

function AuditLogListContent() {
  const { value: keyword, setValue: setKeyword, debouncedValue } = useUrlSearchParam()
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)

  const { queryParams, queryKey } = useFilterQuery()
  const [page, setPage] = usePageResetOnFilterChange([queryKey, debouncedValue])

  // Trích xuất tham số từ ngày / đến ngày từ ConditionalFilter (hỗ trợ nhiều operator)
  const fromDate =
    (queryParams.from_date as string) ||
    (queryParams.from_date__gte as string) ||
    (queryParams.from_date__is as string) ||
    (queryParams.from_date__gte as string)

  const toDate =
    (queryParams.to_date as string) ||
    (queryParams.to_date__lte as string) ||
    (queryParams.to_date__is as string) ||
    (queryParams.to_date__lte as string)

  const params = {
    page,
    page_size: pageSize,
    search: debouncedValue || (queryParams.search as string),
    entity: queryParams.entity as string,
    action: queryParams.action as string,
    from_date: fromDate,
    to_date: toDate,
  }

  const { data, isLoading, isError, refetch } = useAuditLogs(params)

  return (
    <PageContainer fill className="max-md:h-auto">
      <PageHeader
        title="Nhật ký hệ thống"
        description="Theo dõi toàn bộ lịch sử thao tác (thêm, sửa, xóa, duyệt...) trên toàn hệ thống"
        actions={
          <Button
            variant="outline"
            size="sm"
            onClick={() => refetch()}
            title="Làm mới danh sách nhật ký"
          >
            <RotateCw className="size-4 mr-1.5" /> Làm mới
          </Button>
        }
      />

      <Card className="flex min-h-0 flex-1 flex-col p-4">
        <AuditLogTable
          data={data}
          isLoading={isLoading}
          isError={isError}
          onRefresh={() => void refetch()}
          page={page}
          pageSize={pageSize}
          onPageChange={setPage}
          onPageSizeChange={setPageSize}
          storageKey="system.audit_logs"
          toolbar={
            <div className="flex flex-wrap items-center gap-2">
              <div className="relative w-64 max-w-sm">
                <Search className="absolute left-2.5 top-1/2 size-4 -translate-y-1/2 text-muted-foreground" />
                <Input
                  placeholder="Tìm theo nội dung ghi chú…"
                  value={keyword}
                  onChange={(e) => setKeyword(e.target.value)}
                  className="pl-8"
                />
              </div>

              <ConditionalFilter />
            </div>
          }
        />
      </Card>
    </PageContainer>
  )
}
