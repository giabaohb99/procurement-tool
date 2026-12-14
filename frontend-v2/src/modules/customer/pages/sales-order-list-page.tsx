import { useMemo, useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useQueryClient } from '@tanstack/react-query'
import { Copy, Factory, FileSpreadsheet, Loader2, Plus, Search } from 'lucide-react'
import { toast } from 'sonner'

import { downloadFile } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { appConfig } from '@/core/config/app-config'
import { appRoutes } from '@/shared/constants/app-routes'
import { buildCloneRoute } from '@/shared/crud/clone-record'
import { queryKeys } from '@/shared/constants/query-keys'
import { SALES_ORDER_STATUS } from '@/shared/constants/statuses'
import { createSelectionColumn, DataTable, RowLink, type DataTableColumn } from '@/shared/data-table'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useRowSelection } from '@/shared/hooks/use-row-selection'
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
import { formatDate } from '@/shared/utils/format-date'
import { formatMoney } from '@/shared/utils/format-money'
import { SALES_ORDER_EXPORT_PATH, salesOrderApi } from '../api/sales-order-api'
import { CrmStatusPill } from '../components/crm-status-pill'
import { useSalesOrders } from '../hooks/use-sales-orders'
import type { SalesOrder } from '../types/sales-order'
import { productionRequestTone, productionStatusTone, salesOrderStatusTone } from '../utils/sales-order-rules'

const ALL = 'all'

/**
 * Danh sách đơn hàng (ảnh MISA B2). Bấm một dòng là mở trang đơn; khung xem nhanh Hàng hóa bên phải đang ẩn (12/12/2026,
 * tệp `sales-order-preview-panel.tsx` vẫn giữ) nên bảng bung hết bề ngang. Chân bảng là tổng của CẢ bộ lọc (máy chủ tính). Tick nhiều đơn
 * để gửi yêu cầu sản xuất một lượt — đơn nào không gửi được thì máy chủ báo lý do, các đơn khác vẫn gửi. Góc phải tiêu đề
 * (10/12/2026, khuôn YCMH): Xuất Excel · Nhân bản · Thêm · Gửi yêu cầu sản xuất (n) — nút gửi hiện khi có đơn được tick.
 */
export function SalesOrderListPage() {
  const navigate = useNavigate()
  const qc = useQueryClient()
  const { can } = usePermission()
  const canCreate = can('sales_order', 'create')
  const canExport = can('sales_order', 'export')
  const [cloneMode, setCloneMode] = useState(false)

  const { value: keyword, setValue: setKeyword, debouncedValue } = useUrlSearchParam('search')
  const [status, setStatus] = useUrlParamState('status', ALL)
  const { sortBy, sortDir, handleSortChange } = useUrlSort()
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)
  const [page, setPage] = usePageResetOnFilterChange([debouncedValue, status, sortBy, sortDir, pageSize])

  const params: ListParams = { page, page_size: pageSize }
  if (debouncedValue) params.search = debouncedValue
  if (status !== ALL) params.status = Number(status)
  if (sortBy) {
    params.sort_by = sortBy
    params.sort_dir = sortDir
  }
  const { data, isLoading, isError } = useSalesOrders(params)
  const rows = data?.items

  const { selectedIds, toggleRow, toggleAllOnPage, clear } = useRowSelection()
  const idsOnPage = useMemo(() => (rows ?? []).map((r) => r.id), [rows])
  const allOnPageSelected = idsOnPage.length > 0 && idsOnPage.every((rowId) => selectedIds.has(rowId))
  const someOnPageSelected = !allOnPageSelected && idsOnPage.some((rowId) => selectedIds.has(rowId))

  const busyRef = useRef(false)
  const [busy, setBusy] = useState(false)
  const sendToProduction = async () => {
    if (busyRef.current || selectedIds.size === 0) return
    busyRef.current = true
    setBusy(true)
    try {
      const res = await salesOrderApi.bulkRequestProduction([...selectedIds])
      if (res.sent.length) toast.success(`Đã gửi yêu cầu sản xuất ${res.sent.length} đơn: ${res.sent.join(', ')}`)
      if (res.errors.length) toast.error(`Không gửi được ${res.errors.length} đơn`, { description: res.errors.join('\n') })
      clear()
      void qc.invalidateQueries({ queryKey: queryKeys.crm.all })
    } catch {
      //  Câu lỗi của máy chủ đã được lớp gọi API báo; giữ lựa chọn để người dùng bỏ bớt đơn.
    } finally {
      busyRef.current = false
      setBusy(false)
    }
  }

  //  Xuất Excel: cùng bộ lọc / ô tìm / thứ tự đang áp; có tick thì chỉ các đơn đã tick. `useRef` chặn bấm đúp.
  const exportBusy = useRef(false)
  const [exporting, setExporting] = useState(false)
  const exportExcel = async () => {
    if (exportBusy.current) return
    exportBusy.current = true
    setExporting(true)
    try {
      const { page: _page, page_size: _size, ...filters } = params
      void _page
      void _size
      const ids = selectedIds.size ? { ids: [...selectedIds].join(',') } : {}
      await downloadFile(SALES_ORDER_EXPORT_PATH, 'don-hang.xlsx', { ...filters, ...ids })
    } catch {
      toast.error('Không xuất được Excel, thử lại hoặc lọc bớt dữ liệu')
    } finally {
      exportBusy.current = false
      setExporting(false)
    }
  }

  const columns = useMemo<DataTableColumn<SalesOrder>[]>(
    () => [
      createSelectionColumn<SalesOrder>({
        getRowId: (r) => r.id,
        selectedIds,
        onToggleRow: toggleRow,
        onToggleAllOnPage: () => toggleAllOnPage(idsOnPage),
        allOnPageSelected,
        someOnPageSelected,
        getRowLabel: (r) => r.code,
      }),
      {
        key: 'status',
        header: 'Tình trạng',
        width: 130,
        sortable: true,
        cell: (r) => <CrmStatusPill tone={salesOrderStatusTone(r.status)} label={r.status_label ?? ''} />,
      },
      {
        key: 'code',
        header: 'Số đơn hàng',
        width: 130,
        sortable: true,
        hideable: false,
        defaultPinned: true,
        cell: (r) => (
          <RowLink to={appRoutes.customer.orderDetail(r.id)} className="font-semibold">
            {r.code}
          </RowLink>
        ),
      },
      { key: 'description', header: 'Diễn giải', width: 220, sortable: true, cell: (r) => r.description },
      { key: 'customer_name', header: 'Khách hàng', width: 220, sortable: true, wrap: true, cell: (r) => r.customer_name },
      {
        key: 'amount',
        header: 'Giá trị đơn hàng',
        width: 150,
        align: 'right',
        sortable: true,
        sortDescFirst: true,
        cell: (r) => <span className="tabular-nums">{formatMoney(r.amount)}</span>,
      },
      {
        key: 'order_date',
        header: 'Ngày đặt hàng',
        width: 120,
        sortable: true,
        sortDescFirst: true,
        cell: (r) => formatDate(r.order_date),
      },
      { key: 'delivery_due', header: 'Hạn giao hàng', width: 120, sortable: true, cell: (r) => formatDate(r.delivery_due) },
      {
        key: 'production_request_status',
        header: 'Tình trạng xác nhận SX',
        width: 170,
        sortable: true,
        cell: (r) => (
          <CrmStatusPill
            tone={productionRequestTone(r.production_request_status)}
            label={r.production_request_status_label ?? ''}
          />
        ),
      },
      {
        key: 'production_status',
        header: 'Tình trạng SX',
        width: 140,
        sortable: true,
        cell: (r) => <CrmStatusPill tone={productionStatusTone(r.production_status)} label={r.production_status_label ?? ''} />,
      },
      { key: 'owner_name', header: 'Người phụ trách', width: 160, cell: (r) => r.owner_name || '' },
      ...(cloneMode && canCreate
        ? [
            {
              key: '__clone',
              header: 'Thao tác',
              width: 120,
              minWidth: 100,
              align: 'center' as const,
              hideable: false,
              stickyRight: true,
              cell: (r: SalesOrder) => (
                <Button
                  type="button"
                  size="sm"
                  variant="outline"
                  onClick={(e) => {
                    e.stopPropagation()
                    navigate(buildCloneRoute(appRoutes.customer.orderNew, r.id))
                  }}
                >
                  <Copy className="mr-1 size-3.5" /> Nhân bản
                </Button>
              ),
            },
          ]
        : []),
    ],
    [selectedIds, toggleRow, toggleAllOnPage, idsOnPage, allOnPageSelected, someOnPageSelected, cloneMode, canCreate, navigate],
  )

  const totals = data?.totals
  const filtered = Boolean(debouncedValue) || status !== ALL

  return (
    <PageContainer fill>
      <PageHeader
        title="Đơn hàng"
        description="Đơn bán của Kinh doanh: lập, trình Trưởng bộ phận duyệt, gửi yêu cầu sản xuất và theo dõi tiến độ."
        actions={
          canCreate || canExport ? (
            <>
              {canExport && (
                <Button
                  type="button"
                  variant="outline"
                  className="max-md:hidden"
                  title={selectedIds.size ? 'Xuất các đơn đã tick ra Excel' : 'Xuất toàn bộ kết quả đang lọc ra Excel'}
                  disabled={exporting}
                  onClick={() => void exportExcel()}
                >
                  {exporting ? <Loader2 className="animate-spin" /> : <FileSpreadsheet />}
                  Xuất Excel{selectedIds.size ? ` (${selectedIds.size})` : ''}
                </Button>
              )}
              {canCreate && (
                <Button
                  type="button"
                  variant={cloneMode ? 'default' : 'outline'}
                  aria-pressed={cloneMode}
                  className="max-md:hidden"
                  title="Bật chế độ nhân bản: hiện cột Thao tác để nhân bản từng đơn"
                  onClick={() => setCloneMode((on) => !on)}
                >
                  <Copy />
                  {cloneMode ? 'Xong' : 'Nhân bản'}
                </Button>
              )}
              {canCreate && (
                <Button type="button" onClick={() => navigate(appRoutes.customer.orderNew)}>
                  <Plus />
                  Thêm
                </Button>
              )}
              {selectedIds.size > 0 && (
                <Button type="button" variant="outline" disabled={busy} onClick={() => void sendToProduction()}>
                  <Factory />
                  Gửi yêu cầu sản xuất ({selectedIds.size})
                </Button>
              )}
            </>
          ) : undefined
        }
      />

      <div className="flex min-h-0 flex-1 gap-4">
        <Card className="flex min-h-0 min-w-0 flex-1 flex-col gap-0 p-4">
          <DataTable
            fillHeight
            columns={columns}
            rows={rows}
            getRowId={(r) => r.id}
            isLoading={isLoading}
            isError={isError}
            emptyMessage={filtered ? 'Không có đơn hàng nào khớp bộ lọc.' : 'Chưa có đơn hàng nào.'}
            storageKey="customer.sales-orders"
            onRowClick={(r) => navigate(appRoutes.customer.orderDetail(r.id))}
            getRowHref={(r) => appRoutes.customer.orderDetail(r.id)}
            sortBy={sortBy}
            sortDir={sortDir}
            onSortChange={handleSortChange}
            pagination={{
              page,
              pageSize,
              total: data?.total ?? 0,
              onPageChange: setPage,
              onPageSizeChange: setPageSize,
              unitLabel: 'đơn hàng',
            }}
            toolbar={
              <>
                <div className="relative w-full max-w-xs">
                  <Search className="absolute top-1/2 left-3 size-4 -translate-y-1/2 text-muted-foreground" />
                  <Input
                    className="pl-9"
                    placeholder="Tìm số đơn, khách hàng, diễn giải, số PO…"
                    value={keyword}
                    onChange={(e) => setKeyword(e.target.value)}
                  />
                </div>
                <Select value={status} onValueChange={setStatus}>
                  <SelectTrigger className="w-44" aria-label="Lọc theo tình trạng">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value={ALL}>Tất cả tình trạng</SelectItem>
                    {SALES_ORDER_STATUS.map((o) => (
                      <SelectItem key={o.value} value={o.value}>
                        {o.label}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </>
            }
          />
          <div className="mt-3 flex flex-wrap items-center gap-x-6 gap-y-1 border-t pt-3 text-sm tabular-nums">
            <span className="text-muted-foreground">
              Tổng <span className="font-medium text-foreground">{data?.total ?? 0}</span> đơn
            </span>
            <span className="text-muted-foreground">
              Giá trị đơn hàng <span className="font-semibold text-foreground">{formatMoney(totals?.amount ?? 0) || '0'}</span>
            </span>
            <span className="text-muted-foreground">
              Thực thu <span className="font-medium text-foreground">{formatMoney(totals?.paid ?? 0) || '0'}</span>
            </span>
            <span className="text-muted-foreground">
              Còn phải thu <span className="font-medium text-foreground">{formatMoney(totals?.remaining ?? 0) || '0'}</span>
            </span>
          </div>
        </Card>
      </div>
    </PageContainer>
  )
}
