import { Search } from 'lucide-react'
import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { appConfig } from '@/core/config/app-config'
import { appRoutes } from '@/shared/constants/app-routes'
import { PRODUCTION_CONFIRM_STATUS, PRODUCTION_DISPATCH_STATUS, PRODUCTION_STATUS } from '@/shared/constants/statuses'
import { DataTable, RowLink, type DataTableColumn } from '@/shared/data-table'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { useUrlSort } from '@/shared/hooks/use-url-sort'
import type { ListParams } from '@/shared/types/api'
import { Card } from '@/shared/ui/card'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { Switch } from '@/shared/ui/switch'
import { formatDate } from '@/shared/utils/format-date'
import { CoordinationStatusPill } from '../components/coordination-status-pill'
import { ProcessingFlagBadge } from '../components/processing-flag-badge'
import { useProductionOrders } from '../hooks/use-production-orders'
import type { ProductionOrder } from '../types/production-order'
import { confirmStatusTone, dispatchStatusTone, productionStatusTone } from '../utils/coordination-tone'

const ALL = 'all'

/**
 * Hộp nhận đơn sản xuất (kế hoạch 261207 P10, *Đơn đặt hàng* của MISA). Đơn sinh ra khi Kinh doanh gửi yêu cầu sản xuất từ
 * đơn CRM — màn này không có nút Thêm. Cờ *Lưu ý* / *Trễ* đếm từ lúc nhận đơn tới lúc QLSX xác nhận. Cột *Duyệt điều phối*
 * (luồng một vòng: Chờ TBP sản xuất duyệt → Đã duyệt, đã giao điều phối; hoặc Trả Kinh doanh chỉnh sửa) xếp tại máy chủ theo
 * dòng đời bộ mã; công tắc *Đơn tôi điều phối* gửi `mine=1` (đơn có dòng giao cho chính người xem).
 */
export function ProductionOrderListPage() {
  const navigate = useNavigate()
  const { value: keyword, setValue: setKeyword, debouncedValue } = useUrlSearchParam()
  const [confirmStatus, setConfirmStatus] = useUrlParamState('confirm_status', ALL)
  const [productionStatus, setProductionStatus] = useUrlParamState('production_status', ALL)
  const [rawDispatchStatus, setDispatchStatus] = useUrlParamState('dispatch_status', ALL)
  //  Đường dẫn lưu từ trước 11/12/2026 có thể mang mã 2 (Chờ QLSX duyệt — đã bỏ): coi như không lọc, kẻo bảng rỗng không lý do.
  const dispatchStatus = PRODUCTION_DISPATCH_STATUS.some((o) => o.value === rawDispatchStatus) ? rawDispatchStatus : ALL
  const [mine, setMine] = useUrlParamState('mine', '0')
  const onlyMine = mine === '1'
  const { sortBy, sortDir, handleSortChange } = useUrlSort()
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)
  const [page, setPage] = usePageResetOnFilterChange([
    debouncedValue,
    confirmStatus,
    productionStatus,
    dispatchStatus,
    onlyMine,
    sortBy,
    sortDir,
  ])

  const params: ListParams = { page, page_size: pageSize }
  if (debouncedValue) params.search = debouncedValue
  if (confirmStatus !== ALL) params.confirm_status = confirmStatus
  if (productionStatus !== ALL) params.production_status = productionStatus
  if (dispatchStatus !== ALL) params.dispatch_status = dispatchStatus
  if (onlyMine) params.mine = 1
  if (sortBy) {
    params.sort_by = sortBy
    params.sort_dir = sortDir
  }
  const { data, isLoading, isError } = useProductionOrders(params)
  const filtering =
    Boolean(debouncedValue) || confirmStatus !== ALL || productionStatus !== ALL || dispatchStatus !== ALL || onlyMine

  const columns = useMemo<DataTableColumn<ProductionOrder>[]>(
    () => [
      {
        key: 'code',
        header: 'Mã đơn',
        width: 170,
        hideable: false,
        defaultPinned: true,
        sortable: true,
        cell: (r) => (
          <span className="flex min-w-0 items-center gap-1.5">
            <RowLink to={appRoutes.production.productionOrderDetail(r.id)}>{r.code}</RowLink>
            <ProcessingFlagBadge flag={r.processing_flag} />
          </span>
        ),
      },
      { key: 'sales_order_code', header: 'Đơn CRM', width: 130, sortable: true, cell: (r) => r.sales_order_code || '—' },
      { key: 'customer_name', header: 'Khách hàng', width: 220, wrap: true, sortable: true, cell: (r) => r.customer_name || '—' },
      {
        key: 'production_due',
        header: 'Hạn sẵn kho',
        width: 120,
        sortable: true,
        cell: (r) => <span className="tabular-nums">{formatDate(r.production_due) || '—'}</span>,
      },
      {
        key: 'dispatch_status',
        header: 'Duyệt điều phối',
        width: 170,
        sortable: true,
        cell: (r) => <CoordinationStatusPill label={r.dispatch_status_label} tone={dispatchStatusTone(r.dispatch_status)} />,
      },
      {
        key: 'confirm_status',
        header: 'Xác nhận',
        width: 140,
        sortable: true,
        cell: (r) => <CoordinationStatusPill label={r.confirm_status_label} tone={confirmStatusTone(r.confirm_status)} />,
      },
      {
        key: 'production_status',
        header: 'Sản xuất',
        width: 140,
        sortable: true,
        cell: (r) => (
          <CoordinationStatusPill label={r.production_status_label} tone={productionStatusTone(r.production_status)} />
        ),
      },
      {
        key: 'checks',
        header: 'Kiểm điều kiện',
        width: 120,
        align: 'center',
        cell: (r) => (
          <span className={r.ready ? 'font-semibold text-success tabular-nums' : 'tabular-nums'}>
            {r.checks_passed}/{r.checks_total || 7}
          </span>
        ),
      },
      {
        key: 'coordinator_names',
        header: 'CV điều phối',
        width: 180,
        wrap: true,
        //  Nhiều tên ghép từ các dòng — máy chủ không xếp được cột này nên tắt hẳn (luật xếp cột §8).
        sortable: false,
        cell: (r) => (r.coordinator_names ?? []).join(', ') || '—',
      },
      { key: 'supplier_name', header: 'NCC gia công', width: 200, wrap: true, cell: (r) => r.supplier_name || '—' },
      { key: 'product_summary', header: 'Sản phẩm', width: 280, wrap: true, cell: (r) => r.product_summary || '—' },
      { key: 'company_name', header: 'Công ty', width: 160, defaultHidden: true, cell: (r) => r.company_name || '—' },
    ],
    [],
  )

  return (
    <PageContainer fill>
      <PageHeader
        title="Đơn sản xuất"
        description="Đơn Kinh doanh gửi sản xuất: kiểm 7 nhóm điều kiện, xác nhận và chọn NCC gia công, theo dõi tới khi nhập kho."
      />
      <Card className="flex min-h-0 flex-1 flex-col p-4">
        <DataTable
          fillHeight
          columns={columns}
          rows={data?.items}
          getRowId={(r) => r.id}
          onRowClick={(r) => navigate(appRoutes.production.productionOrderDetail(r.id))}
          getRowHref={(r) => appRoutes.production.productionOrderDetail(r.id)}
          isLoading={isLoading}
          isError={isError}
          emptyMessage={
            filtering ? 'Không có đơn nào khớp bộ lọc đang chọn.' : 'Chưa có đơn sản xuất nào. Đơn sinh ra khi Kinh doanh gửi yêu cầu sản xuất.'
          }
          storageKey="production.production-orders"
          sortBy={sortBy}
          sortDir={sortDir}
          onSortChange={handleSortChange}
          pagination={{
            page,
            pageSize,
            total: data?.total ?? 0,
            onPageChange: setPage,
            onPageSizeChange: setPageSize,
            unitLabel: 'đơn',
          }}
          toolbar={
            <>
              <div className="relative w-full max-w-xs">
                <Search className="absolute top-1/2 left-3 size-4 -translate-y-1/2 text-muted-foreground" />
                <Input
                  className="h-9 pl-9 text-xs"
                  placeholder="Tìm mã đơn, đơn CRM, khách hàng…"
                  value={keyword}
                  onChange={(e) => setKeyword(e.target.value)}
                />
              </div>
              <Select value={dispatchStatus} onValueChange={setDispatchStatus}>
                <SelectTrigger className="h-9 w-48 text-xs" aria-label="Lọc theo duyệt điều phối">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value={ALL}>Tất cả bước duyệt</SelectItem>
                  {PRODUCTION_DISPATCH_STATUS.map((o) => (
                    <SelectItem key={o.value} value={o.value}>
                      {o.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
              <Select value={confirmStatus} onValueChange={setConfirmStatus}>
                <SelectTrigger className="h-9 w-44 text-xs" aria-label="Lọc theo xác nhận">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value={ALL}>Tất cả xác nhận</SelectItem>
                  {PRODUCTION_CONFIRM_STATUS.map((o) => (
                    <SelectItem key={o.value} value={o.value}>
                      {o.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
              <Select value={productionStatus} onValueChange={setProductionStatus}>
                <SelectTrigger className="h-9 w-44 text-xs" aria-label="Lọc theo tình trạng sản xuất">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value={ALL}>Tất cả tình trạng SX</SelectItem>
                  {PRODUCTION_STATUS.map((o) => (
                    <SelectItem key={o.value} value={o.value}>
                      {o.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
              <div className="flex items-center gap-2">
                <Switch id="po-only-mine" checked={onlyMine} onCheckedChange={(v) => setMine(v ? '1' : '0')} />
                <Label htmlFor="po-only-mine" className="text-xs font-normal whitespace-nowrap">
                  Đơn tôi điều phối
                </Label>
              </div>
            </>
          }
        />
      </Card>
    </PageContainer>
  )
}
