import { Search } from 'lucide-react'
import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { appConfig } from '@/core/config/app-config'
import { appRoutes } from '@/shared/constants/app-routes'
import { QC_KIND, QC_STATUS } from '@/shared/constants/statuses'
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
import { formatDate } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import { CoordinationStatusPill } from '../components/coordination-status-pill'
import { useQcRequests } from '../hooks/use-qc-requests'
import type { QcRequest } from '../types/qc-request'
import { qcStatusTone } from '../utils/coordination-tone'

const ALL = 'all'

/**
 * Danh sách yêu cầu kiểm tra chất lượng (kế hoạch 261207 P15, *Kiểm tra chất lượng* của MISA): KCS kho nhận hàng và kiểm mẫu
 * Lab, mỗi yêu cầu gắn một lần NCC báo có hàng. Yêu cầu lập từ trang lệnh gia công — màn này không có nút Thêm.
 */
export function QcRequestListPage() {
  const navigate = useNavigate()
  const { value: keyword, setValue: setKeyword, debouncedValue } = useUrlSearchParam()
  const [kind, setKind] = useUrlParamState('kind', ALL)
  const [status, setStatus] = useUrlParamState('status', ALL)
  const { sortBy, sortDir, handleSortChange } = useUrlSort()
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)
  const [page, setPage] = usePageResetOnFilterChange([debouncedValue, kind, status, sortBy, sortDir])

  const params: ListParams = { page, page_size: pageSize }
  if (debouncedValue) params.search = debouncedValue
  if (kind !== ALL) params.kind = kind
  if (status !== ALL) params.status = status
  if (sortBy) {
    params.sort_by = sortBy
    params.sort_dir = sortDir
  }
  const { data, isLoading, isError } = useQcRequests(params)
  const filtering = Boolean(debouncedValue) || kind !== ALL || status !== ALL

  const columns = useMemo<DataTableColumn<QcRequest>[]>(
    () => [
      {
        key: 'code',
        header: 'Mã yêu cầu',
        width: 150,
        hideable: false,
        defaultPinned: true,
        sortable: true,
        cell: (r) => <RowLink to={appRoutes.production.qcRequestDetail(r.id)}>{r.code}</RowLink>,
      },
      { key: 'kind', header: 'Loại', width: 160, sortable: true, cell: (r) => r.kind_label },
      {
        key: 'outsource_order_code',
        header: 'Lệnh gia công',
        width: 150,
        cell: (r) =>
          r.outsource_order_id ? (
            <RowLink to={appRoutes.production.outsourceOrderDetail(r.outsource_order_id)}>{r.outsource_order_code}</RowLink>
          ) : (
            '—'
          ),
      },
      { key: 'receipt_code', header: 'Lần báo', width: 130, cell: (r) => r.receipt_code || '—' },
      {
        key: 'product_code',
        header: 'Thành phẩm',
        width: 240,
        wrap: true,
        sortable: true,
        cell: (r) => (
          <span>
            <span className="font-medium">{r.product_code}</span>
            <span className="block text-xs text-muted-foreground">{r.product_name}</span>
          </span>
        ),
      },
      {
        key: 'qty_requested',
        header: 'SL yêu cầu',
        width: 110,
        align: 'right',
        sortable: true,
        cell: (r) => <span className="tabular-nums">{formatQuantity(r.qty_requested)}</span>,
      },
      {
        key: 'due_date',
        header: 'Hạn',
        width: 110,
        sortable: true,
        cell: (r) => <span className="tabular-nums">{formatDate(r.due_date) || '—'}</span>,
      },
      {
        key: 'status',
        header: 'Trạng thái',
        width: 150,
        sortable: true,
        cell: (r) => <CoordinationStatusPill label={r.status_label} tone={qcStatusTone(r.status)} />,
      },
      { key: 'assignee_name', header: 'Người nhận', width: 160, defaultHidden: true, cell: (r) => r.assignee_name || '—' },
    ],
    [],
  )

  return (
    <PageContainer fill>
      <PageHeader
        title="Kiểm tra chất lượng"
        description="Yêu cầu KCS kho nhận hàng và kiểm mẫu Lab cho từng lần NCC báo có hàng; chốt phiếu kiểm rồi nhập kho thành phẩm."
      />
      <Card className="flex min-h-0 flex-1 flex-col p-4">
        <DataTable
          fillHeight
          columns={columns}
          rows={data?.items}
          getRowId={(r) => r.id}
          onRowClick={(r) => navigate(appRoutes.production.qcRequestDetail(r.id))}
          getRowHref={(r) => appRoutes.production.qcRequestDetail(r.id)}
          isLoading={isLoading}
          isError={isError}
          emptyMessage={
            filtering
              ? 'Không có yêu cầu nào khớp bộ lọc đang chọn.'
              : 'Chưa có yêu cầu kiểm tra chất lượng nào. Lập yêu cầu từ lần NCC báo có hàng trên lệnh gia công.'
          }
          storageKey="production.qc-requests"
          sortBy={sortBy}
          sortDir={sortDir}
          onSortChange={handleSortChange}
          pagination={{
            page,
            pageSize,
            total: data?.total ?? 0,
            onPageChange: setPage,
            onPageSizeChange: setPageSize,
            unitLabel: 'yêu cầu',
          }}
          toolbar={
            <>
              <div className="relative w-full max-w-xs">
                <Search className="absolute top-1/2 left-3 size-4 -translate-y-1/2 text-muted-foreground" />
                <Input
                  className="h-9 pl-9 text-xs"
                  placeholder="Tìm mã yêu cầu, thành phẩm…"
                  value={keyword}
                  onChange={(e) => setKeyword(e.target.value)}
                />
              </div>
              <Select value={kind} onValueChange={setKind}>
                <SelectTrigger className="h-9 w-44 text-xs" aria-label="Lọc theo loại kiểm">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value={ALL}>Tất cả loại</SelectItem>
                  {QC_KIND.map((o) => (
                    <SelectItem key={o.value} value={o.value}>
                      {o.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
              <Select value={status} onValueChange={setStatus}>
                <SelectTrigger className="h-9 w-44 text-xs" aria-label="Lọc theo trạng thái">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value={ALL}>Tất cả trạng thái</SelectItem>
                  {QC_STATUS.map((o) => (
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
