import { Plus, Search } from 'lucide-react'
import { useMemo, useRef, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appConfig } from '@/core/config/app-config'
import { appRoutes } from '@/shared/constants/app-routes'
import { ADVANCE_STATUS } from '@/shared/constants/statuses'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useScrolled } from '@/shared/hooks/use-scrolled'
import { useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { useUrlSort } from '@/shared/hooks/use-url-sort'
import type { ListParams } from '@/shared/types/api'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { Input } from '@/shared/ui/input'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { STICKY_TOOLBAR_TOP } from '@/shared/ui/sticky-toolbar'
import { formatDate } from '@/shared/utils/format-date'
import { formatMoney } from '@/shared/utils/format-money'
import { AdvanceRequestStatusBadge } from '../components/advance-request-status-badge'
import { useAdvanceRequests } from '../hooks/use-advance-requests'
import type { AdvanceRequestSummary } from '../types/advance-request'

const ALL = 'all'

/**
 * Danh sách phiếu đề nghị tạm ứng thu mua (PĐNTU).
 *
 * Lối lập phiếu chính là nút *Tạo đề nghị tạm ứng* trên chi tiết đơn mua hàng (đơn được điền sẵn); nút ở đây mở trang lập
 * phiếu và để người dùng tự chọn đơn.
 */
export function AdvanceRequestListPage() {
  const navigate = useNavigate()
  const { can } = usePermission()
  const { value: keyword, setValue: setKeyword, debouncedValue } = useUrlSearchParam()
  const {
    value: poKeyword,
    setValue: setPoKeyword,
    debouncedValue: debouncedPo,
  } = useUrlSearchParam('po_code')
  const [status, setStatus] = useUrlParamState('status', ALL)
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)
  const { sortBy, sortDir, handleSortChange } = useUrlSort()
  const stickyRef = useRef<HTMLDivElement>(null)
  const scrolled = useScrolled(stickyRef)
  const [page, setPage] = usePageResetOnFilterChange([debouncedValue, debouncedPo, status, sortBy, sortDir])

  const params: ListParams = { page, page_size: pageSize }
  if (debouncedValue) params.code = debouncedValue
  if (debouncedPo) params.po_code = debouncedPo
  if (status !== ALL) params.status = status
  if (sortBy) {
    params.sort_by = sortBy
    params.sort_dir = sortDir
  }
  const { data, isLoading, isError } = useAdvanceRequests(params)

  const columns = useMemo<DataTableColumn<AdvanceRequestSummary>[]>(
    () => [
      {
        key: 'code',
        header: 'Mã phiếu',
        width: 140,
        sortable: true,
        hideable: false,
        defaultPinned: true,
        cell: (row) => <span className="font-medium">{row.code}</span>,
      },
      {
        key: 'request_date',
        header: 'Ngày đề nghị',
        width: 130,
        sortable: true,
        cell: (row) => formatDate(row.request_date),
      },
      { key: 'po_code', header: 'Đơn mua hàng', width: 140, sortable: true, cell: (row) => row.po_code },
      {
        key: 'supplier_name',
        header: 'Nhà cung cấp',
        width: 240,
        sortable: true,
        cell: (row) => (
          <span className="truncate" title={row.supplier_name}>
            {row.supplier_name || row.supplier_code}
          </span>
        ),
      },
      { key: 'created_by_name', header: 'Người đề nghị', width: 180, cell: (row) => row.created_by_name },
      {
        key: 'total',
        header: 'Số tiền tạm ứng',
        width: 150,
        align: 'right',
        sortable: true,
        cell: (row) => <span className="tabular-nums">{formatMoney(row.total)}</span>,
      },
      {
        key: 'settled_amount',
        header: 'Đã cấn trừ',
        width: 140,
        align: 'right',
        cell: (row) => <span className="tabular-nums">{formatMoney(row.settled_amount)}</span>,
      },
      {
        key: 'available_amount',
        header: 'Còn cấn trừ được',
        width: 150,
        align: 'right',
        cell: (row) => <span className="tabular-nums">{formatMoney(row.available_amount)}</span>,
      },
      {
        key: 'payment_method',
        header: 'Hình thức',
        width: 130,
        sortable: true,
        cell: (row) => row.payment_method_label,
      },
      {
        key: 'status',
        header: 'Trạng thái',
        width: 140,
        sortable: true,
        cell: (row) => <AdvanceRequestStatusBadge status={row.status} label={row.status_label} />,
      },
    ],
    [],
  )

  return (
    <PageContainer fill>
      <PageHeader
        title="Đề nghị tạm ứng"
        description="Tạm ứng chi phí cho đơn mua hàng; tiền đã ứng được cấn trừ lại trên phiếu đề nghị thanh toán của đơn."
        actions={
          can('advance_request', 'create') ? (
            <Button asChild>
              <Link to={appRoutes.finance.advanceRequestNew}>
                <Plus />
                Tạo đề nghị tạm ứng
              </Link>
            </Button>
          ) : undefined
        }
      />

      <Card
        ref={stickyRef}
        className="group flex min-h-0 flex-1 flex-col p-4"
        data-scrolled={scrolled ? '' : undefined}
      >
        <DataTable
          fillHeight
          columns={columns}
          rows={data?.items}
          getRowId={(row) => row.id}
          onRowClick={(row) => navigate(appRoutes.finance.advanceRequestDetail(row.id))}
          isLoading={isLoading}
          isError={isError}
          emptyMessage="Chưa có phiếu đề nghị tạm ứng nào khớp bộ lọc."
          toolbarClassName={STICKY_TOOLBAR_TOP}
          storageKey="finance.advance-requests"
          sortBy={sortBy}
          sortDir={sortDir}
          onSortChange={handleSortChange}
          pagination={{
            page,
            pageSize,
            total: data?.total ?? 0,
            onPageChange: setPage,
            onPageSizeChange: setPageSize,
            unitLabel: 'phiếu',
          }}
          toolbar={
            <>
              <div className="relative min-w-56 flex-1 max-md:min-w-0 md:max-w-xs">
                <Search className="absolute left-3 top-1/2 size-4 -translate-y-1/2 text-muted-foreground" />
                <Input
                  className="pl-9"
                  placeholder="Tìm theo mã phiếu"
                  value={keyword}
                  onChange={(event) => setKeyword(event.target.value)}
                />
              </div>
              <Input
                className="w-48 max-md:w-full"
                placeholder="Mã đơn mua hàng"
                value={poKeyword}
                onChange={(event) => setPoKeyword(event.target.value)}
              />
              <Select value={status} onValueChange={setStatus}>
                <SelectTrigger className="w-44 max-md:w-full">
                  <SelectValue placeholder="Trạng thái" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value={ALL}>Mọi trạng thái</SelectItem>
                  {ADVANCE_STATUS.map((option) => (
                    <SelectItem key={option.value} value={option.value}>
                      {option.label}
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
