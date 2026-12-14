import { useMemo } from 'react'
import { useNavigate } from 'react-router-dom'

import { DataTable, RowLink, type DataTableColumn } from '@/shared/data-table'
import { Card } from '@/shared/ui/card'
import { DatePicker } from '@/shared/ui/date-picker'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { formatDate } from '@/shared/utils/format-date'
import { formatMoney, formatQuantity, formatUnitPrice } from '@/shared/utils/format-money'
import { BoardFilterBar } from '../components/board-filter-bar'
import { CoordinationStatusPill } from '../components/coordination-status-pill'
import { useBoardFilters } from '../hooks/use-board-filters'
import { useProductionBatches } from '../hooks/use-production-board'
import type { ProductionBatchRow } from '../types/production-board'
import { lineStageTone } from '../utils/coordination-tone'
import { ALL, BATCH_SORT_KEYS, formatLateDays, getOrderDispatchHref } from '../utils/production-board'

const BATCH_STATES = ['pending', 'received'] as const

const qty = (n: number) => <span className="tabular-nums">{formatQuantity(n) || 0}</span>
const day = (d: string | null) => <span className="tabular-nums">{formatDate(d)}</span>
const money = (n: number) => <span className="tabular-nums">{formatMoney(n) || 0}</span>

/**
 * **Tiến độ gia công** (người chủ chốt 11/12/2026, mục menu riêng): mỗi dòng là MỘT lần sản xuất / nhận hàng của dòng đơn hàng đã
 * sang sản xuất. CHỈ ĐỌC — ghi ở màn Quản lý nhập kho. Lọc thêm trạng thái lần (chờ nhận / đã nhận) và khoảng ngày sẵn kho NCC;
 * xếp tại máy chủ theo năm cột ngày / mã. Lần quá ngày cam kết giao tô đỏ nhạt.
 */
export function ProductionBatchProgressPage() {
  const navigate = useNavigate()
  const filters = useBoardFilters({ sortKeys: BATCH_SORT_KEYS, states: BATCH_STATES, withDateRange: true })
  const { data, isLoading, isError } = useProductionBatches(filters.params)
  const stateValue = (BATCH_STATES as readonly string[]).includes(filters.state) ? filters.state : ALL

  const columns = useMemo<DataTableColumn<ProductionBatchRow>[]>(
    () => [
      {
        key: 'order_code',
        header: 'Mã đơn',
        width: 150,
        hideable: false,
        defaultPinned: true,
        sortable: true,
        cell: (r) => <RowLink to={getOrderDispatchHref(r.production_order_id)}>{r.order_code}</RowLink>,
      },
      { key: 'batch_no', header: 'Lần', width: 60, align: 'center', sortable: false, cell: (r) => qty(r.batch_no) },
      { key: 'product_code', header: 'Mã hàng', width: 120, sortable: true, cell: (r) => r.product_code },
      { key: 'product_name', header: 'Tên hàng', width: 220, wrap: true, sortable: false, cell: (r) => r.product_name },
      { key: 'customer_name', header: 'Khách hàng', width: 180, wrap: true, sortable: false, defaultHidden: true, cell: (r) => r.customer_name },
      { key: 'actual_supplier_name', header: 'NCC', width: 110, sortable: false, cell: (r) => r.actual_supplier_name },
      { key: 'coordinator_name', header: 'CV điều phối', width: 150, wrap: true, sortable: false, cell: (r) => r.coordinator_name },
      {
        key: 'stage',
        header: 'Trạng thái dòng',
        width: 145,
        sortable: false,
        defaultHidden: true,
        cell: (r) => <CoordinationStatusPill label={r.stage_label} tone={lineStageTone(r.stage)} />,
      },
      { key: 'ready_date', header: 'Ngày sẵn kho NCC', width: 130, sortable: true, cell: (r) => day(r.ready_date) },
      { key: 'ready_qty', header: 'SL sẵn kho', width: 95, align: 'right', sortable: false, cell: (r) => qty(r.ready_qty) },
      { key: 'received_date', header: 'Ngày nhận', width: 110, sortable: true, cell: (r) => day(r.received_date) },
      { key: 'received_qty', header: 'SL nhận', width: 90, align: 'right', sortable: false, cell: (r) => qty(r.received_qty) },
      {
        key: 'qty_waiting',
        header: 'Chờ nhận',
        width: 90,
        align: 'right',
        sortable: false,
        cell: (r) => (
          <span className={r.qty_waiting > 0 ? 'font-semibold text-warning tabular-nums' : 'tabular-nums'}>
            {formatQuantity(r.qty_waiting) || 0}
          </span>
        ),
      },
      { key: 'committed_date', header: 'Cam kết giao', width: 115, sortable: true, cell: (r) => day(r.committed_date) },
      {
        key: 'late_committed_days',
        header: 'Trễ CK',
        width: 110,
        align: 'center',
        sortable: false,
        cell: (r) =>
          r.late_committed_days > 0 ? (
            <span className="font-semibold text-destructive">{formatLateDays(r.late_committed_days)}</span>
          ) : null,
      },
      { key: 'std_days', header: 'Số ngày QĐ', width: 90, align: 'right', sortable: false, defaultHidden: true, cell: (r) => qty(r.std_days) },
      { key: 'warehouse_code', header: 'Kho nhận', width: 110, sortable: false, cell: (r) => r.warehouse_code },
      { key: 'carrier_name', header: 'Đơn vị vận chuyển', width: 170, wrap: true, sortable: false, cell: (r) => r.carrier_name },
      { key: 'ship_qty', header: 'SL gửi', width: 80, align: 'right', sortable: false, defaultHidden: true, cell: (r) => qty(r.ship_qty) },
      { key: 'ship_unit', header: 'ĐVT VC', width: 80, sortable: false, defaultHidden: true, cell: (r) => r.ship_unit },
      {
        key: 'shipping_unit_price',
        header: 'Đơn giá VC',
        width: 110,
        align: 'right',
        sortable: false,
        defaultHidden: true,
        cell: (r) => <span className="tabular-nums">{formatUnitPrice(r.shipping_unit_price) || 0}</span>,
      },
      { key: 'shipping_amount', header: 'Thành tiền VC', width: 120, align: 'right', sortable: false, cell: (r) => money(r.shipping_amount) },
      { key: 'other_cost', header: 'Chi phí khác', width: 110, align: 'right', sortable: false, cell: (r) => money(r.other_cost) },
      { key: 'invoice_no', header: 'Số hóa đơn', width: 120, sortable: false, cell: (r) => r.invoice_no },
      { key: 'invoice_date', header: 'Ngày hóa đơn', width: 115, sortable: false, cell: (r) => day(r.invoice_date) },
      { key: 'note', header: 'Yêu cầu khác', width: 200, wrap: true, sortable: false, cell: (r) => r.note },
      {
        key: 'updated',
        header: 'Ghi nhận',
        width: 170,
        sortable: false,
        cell: (r) =>
          r.updated_at ? (
            <span className="text-xs text-muted-foreground">
              {formatDate(r.updated_at)} {r.updated_at.slice(11, 16)}
              {r.updated_by_name ? ` · ${r.updated_by_name}` : ''}
            </span>
          ) : null,
      },
    ],
    [],
  )

  return (
    <PageContainer fill>
      <PageHeader
        title="Tiến độ gia công"
        description="Từng lần NCC sản xuất xong và lần nhận hàng: ngày sẵn kho, ngày nhận, cam kết giao, vận chuyển và hóa đơn."
      />
      <Card className="flex min-h-0 flex-1 flex-col p-4">
        <DataTable
          fillHeight
          columns={columns}
          rows={data?.items}
          getRowId={(r) => r.batch_id}
          onRowClick={(r) => navigate(getOrderDispatchHref(r.production_order_id))}
          getRowHref={(r) => getOrderDispatchHref(r.production_order_id)}
          rowClassName={(r) => (r.late_committed_days > 0 ? 'bg-destructive/5' : undefined)}
          isLoading={isLoading}
          isError={isError}
          emptyMessage={
            filters.filtering
              ? 'Không có lần nào khớp bộ lọc đang chọn.'
              : 'Chưa có lần sản xuất nào. Lần hiện ở đây khi chuyên viên ghi ngày sẵn kho NCC ở màn Quản lý nhập kho.'
          }
          storageKey="production.batch-progress"
          sortBy={filters.sortBy}
          sortDir={filters.sortDir}
          onSortChange={filters.handleSortChange}
          pagination={{
            page: filters.page,
            pageSize: filters.pageSize,
            total: data?.total ?? 0,
            onPageChange: filters.setPage,
            onPageSizeChange: filters.setPageSize,
            unitLabel: 'lần',
          }}
          toolbar={
            <BoardFilterBar filters={filters} mineId="batch-progress-mine" searchPlaceholder="Tìm mã đơn, khách hàng, mã / tên hàng…">
              <Select value={stateValue} onValueChange={filters.setState}>
                <SelectTrigger className="h-9 w-36 text-xs" aria-label="Lọc theo tình trạng nhận">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value={ALL}>Tất cả các lần</SelectItem>
                  <SelectItem value="pending">Chờ nhận</SelectItem>
                  <SelectItem value="received">Đã nhận</SelectItem>
                </SelectContent>
              </Select>
              <div className="flex items-center gap-1.5">
                <DatePicker
                  size="sm"
                  className="w-36"
                  clearable
                  placeholder="Sẵn kho từ ngày"
                  value={filters.from}
                  onChange={filters.setFrom}
                />
                <span className="text-xs text-muted-foreground">–</span>
                <DatePicker size="sm" className="w-36" clearable placeholder="đến ngày" value={filters.to} onChange={filters.setTo} />
              </div>
            </BoardFilterBar>
          }
        />
      </Card>
    </PageContainer>
  )
}
