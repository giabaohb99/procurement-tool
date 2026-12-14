import { PackageCheck } from 'lucide-react'
import { useMemo, useState } from 'react'

import { usePermission } from '@/core/authorization/use-permission'
import { DataTable, RowLink, type DataTableColumn } from '@/shared/data-table'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { formatDate } from '@/shared/utils/format-date'
import { formatMoney, formatQuantity } from '@/shared/utils/format-money'
import { BoardFilterBar } from '../components/board-filter-bar'
import { CoordinationStatusPill } from '../components/coordination-status-pill'
import { StockInLineDialog } from '../components/stock-in-line-dialog'
import { useBoardFilters } from '../hooks/use-board-filters'
import { useStockInLines } from '../hooks/use-production-board'
import type { StockInRow } from '../types/production-board'
import { lineStageTone } from '../utils/coordination-tone'
import { ALL, PROGRESS_SORT_KEYS, getOrderDispatchHref } from '../utils/production-board'

const STOCK_IN_STATES = ['open', 'done'] as const

const qty = (n: number) => <span className="tabular-nums">{formatQuantity(n) || 0}</span>

/**
 * **Quản lý nhập kho** (người chủ chốt 11/12/2026, mục menu riêng): mỗi dòng đơn sản xuất đã xác nhận một dòng — SL cần, đã sẵn
 * kho NCC, đã nhận, còn tại NCC, đã nhập kho thành phẩm, kho nhận, đơn vị vận chuyển, chi phí vận chuyển, số lần có hóa đơn. Bấm
 * dòng hoặc nút *Ghi nhận hàng* mở popup ghi các lần sản xuất / nhận hàng (ghi được khi có `production_order.write`).
 */
export function ProductionStockInPage() {
  const { can } = usePermission()
  const canWrite = can('production_order', 'write')
  const [openLineId, setOpenLineId] = useState(0)
  const filters = useBoardFilters({ sortKeys: PROGRESS_SORT_KEYS, states: STOCK_IN_STATES })
  const { data, isLoading, isError } = useStockInLines(filters.params)
  const stateValue = (STOCK_IN_STATES as readonly string[]).includes(filters.state) ? filters.state : ALL

  const columns = useMemo<DataTableColumn<StockInRow>[]>(
    () => [
      {
        key: 'order_code',
        header: 'Mã đơn',
        width: 150,
        hideable: false,
        defaultPinned: true,
        sortable: true,
        //  Link sang đơn — `RowLink` tự chặn nổi bọt nên bấm mã đơn không mở luôn popup của dòng.
        cell: (r) => <RowLink to={getOrderDispatchHref(r.production_order_id)}>{r.order_code}</RowLink>,
      },
      { key: 'product_code', header: 'Mã hàng', width: 120, sortable: true, cell: (r) => r.product_code },
      { key: 'product_name', header: 'Tên hàng', width: 220, wrap: true, sortable: false, cell: (r) => r.product_name },
      { key: 'customer_name', header: 'Khách hàng', width: 180, wrap: true, sortable: true, cell: (r) => r.customer_name },
      {
        key: 'production_due',
        header: 'Hạn sẵn kho KD',
        width: 120,
        sortable: true,
        cell: (r) => <span className="tabular-nums">{formatDate(r.production_due)}</span>,
      },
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
      { key: 'qty_needed', header: 'SL cần', width: 90, align: 'right', sortable: false, cell: (r) => qty(r.qty_needed) },
      { key: 'qty_ready_total', header: 'Đã sẵn kho NCC', width: 120, align: 'right', sortable: false, cell: (r) => qty(r.qty_ready_total) },
      { key: 'qty_received_total', header: 'Đã nhận', width: 90, align: 'right', sortable: false, cell: (r) => qty(r.qty_received_total) },
      {
        key: 'qty_at_supplier',
        header: 'Còn tại NCC',
        width: 100,
        align: 'right',
        sortable: false,
        cell: (r) => (
          <span className={r.qty_at_supplier > 0 ? 'font-semibold text-warning tabular-nums' : 'tabular-nums'}>
            {formatQuantity(r.qty_at_supplier) || 0}
          </span>
        ),
      },
      { key: 'qty_stocked', header: 'Đã nhập kho TP', width: 120, align: 'right', sortable: false, cell: (r) => qty(r.qty_stocked) },
      {
        key: 'qty_remaining',
        header: 'Còn lại',
        width: 90,
        align: 'right',
        sortable: false,
        cell: (r) => (
          <span className={r.qty_remaining > 0 ? 'font-semibold tabular-nums' : 'text-success tabular-nums'}>
            {formatQuantity(r.qty_remaining) || 0}
          </span>
        ),
      },
      { key: 'batch_count', header: 'Số lần', width: 75, align: 'center', sortable: false, cell: (r) => qty(r.batch_count) },
      {
        key: 'last_received_date',
        header: 'Nhận gần nhất',
        width: 120,
        sortable: false,
        cell: (r) => <span className="tabular-nums">{formatDate(r.last_received_date)}</span>,
      },
      { key: 'warehouses', header: 'Kho nhận', width: 130, wrap: true, sortable: false, cell: (r) => (r.warehouses ?? []).join(', ') },
      { key: 'carriers', header: 'Đơn vị vận chuyển', width: 170, wrap: true, sortable: false, cell: (r) => (r.carriers ?? []).join(', ') },
      {
        key: 'shipping_total',
        header: 'Chi phí VC',
        width: 120,
        align: 'right',
        sortable: false,
        cell: (r) => <span className="tabular-nums">{formatMoney(r.shipping_total) || 0}</span>,
      },
      { key: 'invoiced_count', header: 'Lần có HĐ', width: 90, align: 'center', sortable: false, cell: (r) => qty(r.invoiced_count) },
      {
        key: 'stock_receipt_count',
        header: 'Lần nhập kho TP',
        width: 120,
        align: 'center',
        sortable: false,
        defaultHidden: true,
        cell: (r) => qty(r.stock_receipt_count),
      },
      {
        key: 'actions',
        header: 'Thao tác',
        width: 140,
        hideable: false,
        sortable: false,
        stickyRight: true,
        cell: (r) => (
          <Button
            type="button"
            size="sm"
            variant="outline"
            onClick={(e) => {
              e.stopPropagation()
              setOpenLineId(r.line_id)
            }}
          >
            <PackageCheck />
            {canWrite ? 'Ghi nhận hàng' : 'Xem các lần'}
          </Button>
        ),
      },
    ],
    [canWrite],
  )

  return (
    <PageContainer fill>
      <PageHeader
        title="Quản lý nhập kho"
        description="Theo dõi hàng NCC đã sẵn kho, đã nhận, đã nhập kho thành phẩm; ghi từng lần nhận kèm kho, vận chuyển, chi phí và hóa đơn."
      />
      <Card className="flex min-h-0 flex-1 flex-col p-4">
        <DataTable
          fillHeight
          columns={columns}
          rows={data?.items}
          getRowId={(r) => r.line_id}
          onRowClick={(r) => setOpenLineId(r.line_id)}
          isLoading={isLoading}
          isError={isError}
          emptyMessage={
            filters.filtering
              ? 'Không có dòng nào khớp bộ lọc đang chọn.'
              : 'Chưa có dòng nào. Dòng hiện ở đây khi đơn sản xuất đã được xác nhận.'
          }
          storageKey="production.stock-in"
          sortBy={filters.sortBy}
          sortDir={filters.sortDir}
          onSortChange={filters.handleSortChange}
          pagination={{
            page: filters.page,
            pageSize: filters.pageSize,
            total: data?.total ?? 0,
            onPageChange: filters.setPage,
            onPageSizeChange: filters.setPageSize,
            unitLabel: 'dòng',
          }}
          toolbar={
            <BoardFilterBar filters={filters} mineId="stock-in-mine" searchPlaceholder="Tìm mã đơn, khách hàng, mã / tên hàng…">
              <Select value={stateValue} onValueChange={filters.setState}>
                <SelectTrigger className="h-9 w-44 text-xs" aria-label="Lọc theo tình trạng nhập kho">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value={ALL}>Tất cả tình trạng</SelectItem>
                  <SelectItem value="open">Chưa nhập kho đủ</SelectItem>
                  <SelectItem value="done">Đã nhập kho đủ</SelectItem>
                </SelectContent>
              </Select>
            </BoardFilterBar>
          }
        />
      </Card>
      {openLineId > 0 && <StockInLineDialog lineId={openLineId} onClose={() => setOpenLineId(0)} />}
    </PageContainer>
  )
}
