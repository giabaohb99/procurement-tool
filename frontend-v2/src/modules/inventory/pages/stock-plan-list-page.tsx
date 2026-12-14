import { useMemo, useState } from 'react'
import { Search } from 'lucide-react'
import { useNavigate } from 'react-router-dom'

import { appConfig } from '@/core/config/app-config'
import { appRoutes } from '@/shared/constants/app-routes'
import { STOCK_PLAN_STATUS } from '@/shared/constants/statuses'
import { DataTable, RowLink, type DataTableColumn } from '@/shared/data-table'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { useUrlSort } from '@/shared/hooks/use-url-sort'
import type { ListParams } from '@/shared/types/api'
import { Card } from '@/shared/ui/card'
import { Input } from '@/shared/ui/input'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { formatDateTime } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import { StockStatusPill } from '../components/stock-status-pill'
import { useStockPlans } from '../hooks/use-finished-stock'
import type { StockPlan } from '../types/finished-stock'
import { stockPlanTone } from '../utils/finished-stock-rules'

const ALL = 'all'

/** Danh sách phương án dùng tồn kho của các đơn hàng (14/12/2026) — phương án chờ Điều phối sản xuất duyệt xếp trên cùng. */
export function StockPlanListPage() {
  const navigate = useNavigate()
  const { value: keyword, setValue: setKeyword, debouncedValue } = useUrlSearchParam()
  const [status, setStatus] = useUrlParamState('status', ALL)
  const { sortBy, sortDir, handleSortChange } = useUrlSort()
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)
  const [page, setPage] = usePageResetOnFilterChange([debouncedValue, status, sortBy, sortDir])

  const params: ListParams = { page, page_size: pageSize }
  if (debouncedValue) params.search = debouncedValue
  if (status !== ALL) params.status = status
  if (sortBy) {
    params.sort_by = sortBy
    params.sort_dir = sortDir
  }
  const { data, isLoading, isError } = useStockPlans(params)

  const columns = useMemo<DataTableColumn<StockPlan>[]>(
    () => [
      {
        key: 'code',
        header: 'Mã phương án',
        width: 150,
        hideable: false,
        defaultPinned: true,
        sortable: true,
        cell: (r) => <RowLink to={appRoutes.inventory.stockPlanDetail(r.id)}>{r.code}</RowLink>,
      },
      { key: 'sales_order_code', header: 'Đơn hàng', width: 140, sortable: true, cell: (r) => r.sales_order_code },
      { key: 'customer_name', header: 'Khách hàng', width: 220, wrap: true, sortable: true, cell: (r) => r.customer_name },
      {
        key: 'status',
        header: 'Trạng thái',
        width: 190,
        sortable: true,
        cell: (r) => <StockStatusPill label={r.status_label} tone={stockPlanTone(r.status)} />,
      },
      { key: 'product_codes', header: 'Mã hàng', width: 180, wrap: true, cell: (r) => r.product_codes.join(', ') },
      {
        key: 'total_qty',
        header: 'SL lấy từ tồn',
        width: 120,
        align: 'right',
        cell: (r) => <span className="tabular-nums">{formatQuantity(r.total_qty)}</span>,
      },
      { key: 'warehouse_codes', header: 'Kho đang chứa', width: 180, wrap: true, cell: (r) => r.warehouse_codes.join(', ') },
      { key: 'requested_by_name', header: 'Người gửi', width: 180, cell: (r) => r.requested_by_name },
      { key: 'requested_at', header: 'Gửi lúc', width: 150, sortable: true, cell: (r) => formatDateTime(r.requested_at) },
      { key: 'decided_by_name', header: 'Người duyệt', width: 180, cell: (r) => r.decided_by_name },
    ],
    [],
  )

  return (
    <PageContainer fill>
      <PageHeader
        title="Phương án dùng tồn kho"
        description="Đơn hàng Kinh doanh muốn lấy từ hàng tồn. Điều phối sản xuất duyệt, đổi lô hoặc trả lại, rồi luân chuyển và xuất kho."
      />
      <Card className="flex min-h-0 flex-1 flex-col p-4">
        <DataTable
          fillHeight
          columns={columns}
          rows={data?.items}
          getRowId={(r) => r.id}
          onRowClick={(r) => navigate(appRoutes.inventory.stockPlanDetail(r.id))}
          getRowHref={(r) => appRoutes.inventory.stockPlanDetail(r.id)}
          isLoading={isLoading}
          isError={isError}
          emptyMessage={
            debouncedValue || status !== ALL
              ? 'Không có phương án nào khớp bộ lọc đang chọn.'
              : 'Chưa có phương án nào. Phương án sinh ra khi Kinh doanh chọn Dùng tồn kho trên đơn hàng rồi gửi đi.'
          }
          storageKey="inventory.stock-plans"
          sortBy={sortBy}
          sortDir={sortDir}
          onSortChange={handleSortChange}
          pagination={{
            page,
            pageSize,
            total: data?.total ?? 0,
            onPageChange: setPage,
            onPageSizeChange: setPageSize,
            unitLabel: 'phương án',
          }}
          toolbar={
            <>
              <div className="relative w-full max-w-xs">
                <Search className="absolute top-1/2 left-3 size-4 -translate-y-1/2 text-muted-foreground" />
                <Input
                  className="h-9 pl-9 text-xs"
                  placeholder="Tìm mã phương án, đơn hàng, khách, mã hàng…"
                  value={keyword}
                  onChange={(e) => setKeyword(e.target.value)}
                />
              </div>
              <Select value={status} onValueChange={setStatus}>
                <SelectTrigger className="h-9 w-52 text-xs" aria-label="Lọc theo trạng thái">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value={ALL}>Tất cả trạng thái</SelectItem>
                  {STOCK_PLAN_STATUS.map((o) => (
                    <SelectItem key={o.value} value={o.value}>
                      {o.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </>
          }
        />
      </Card>
    </PageContainer>
  )
}
