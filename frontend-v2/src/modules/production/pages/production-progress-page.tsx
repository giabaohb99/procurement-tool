import { useMemo } from 'react'
import { useNavigate } from 'react-router-dom'

import { DataTable, RowLink, type DataTableColumn } from '@/shared/data-table'
import { Card } from '@/shared/ui/card'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { formatDate } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import { BoardFilterBar } from '../components/board-filter-bar'
import { CoordinationStatusPill } from '../components/coordination-status-pill'
import { useBoardFilters } from '../hooks/use-board-filters'
import { useProductionProgress } from '../hooks/use-production-board'
import type { ProductionProgressRow } from '../types/production-board'
import { lineStageTone } from '../utils/coordination-tone'
import { PROGRESS_SORT_KEYS, formatLateDays, getOrderDispatchHref } from '../utils/production-board'

const qty = (n: number) => <span className="tabular-nums">{formatQuantity(n) || 0}</span>
const day = (d: string | null) => <span className="tabular-nums">{formatDate(d)}</span>

/**
 * **Tiến độ sản xuất** (người chủ chốt 11/12/2026, mục menu riêng): các dòng sản phẩm đang sản xuất — dòng của đơn sản xuất đã
 * xác nhận, đơn chưa hoàn thành, dòng chưa Hoàn thành / Hủy đơn. Phân trang và xếp tại máy chủ (năm cột xếp được, cột khác tắt
 * — luật xếp cột §8). Mã đơn mở trang đơn sản xuất ở tab Sổ điều phối; dòng quá hẹn sẵn kho mà chưa sản xuất đủ tô đỏ nhạt.
 */
export function ProductionProgressPage() {
  const navigate = useNavigate()
  const filters = useBoardFilters({ sortKeys: PROGRESS_SORT_KEYS })
  const { data, isLoading, isError } = useProductionProgress(filters.params)

  const columns = useMemo<DataTableColumn<ProductionProgressRow>[]>(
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
      { key: 'customer_name', header: 'Khách hàng', width: 200, wrap: true, sortable: true, cell: (r) => r.customer_name },
      { key: 'production_due', header: 'Hạn sẵn kho KD', width: 120, sortable: true, cell: (r) => day(r.production_due) },
      { key: 'product_code', header: 'Mã hàng', width: 120, sortable: true, cell: (r) => r.product_code },
      { key: 'product_name', header: 'Tên hàng', width: 240, wrap: true, sortable: false, cell: (r) => r.product_name },
      { key: 'unit', header: 'ĐVT', width: 70, sortable: false, cell: (r) => r.unit },
      { key: 'actual_supplier_name', header: 'NCC', width: 110, sortable: false, cell: (r) => r.actual_supplier_name },
      { key: 'coordinator_name', header: 'CV điều phối', width: 160, wrap: true, sortable: false, cell: (r) => r.coordinator_name },
      {
        key: 'stage',
        header: 'Trạng thái dòng',
        width: 150,
        sortable: false,
        cell: (r) => <CoordinationStatusPill label={r.stage_label} tone={lineStageTone(r.stage)} />,
      },
      { key: 'qty_needed', header: 'SL cần', width: 90, align: 'right', sortable: false, cell: (r) => qty(r.qty_needed) },
      {
        key: 'qty_sent_to_supplier',
        header: 'SL gửi NCC',
        width: 100,
        align: 'right',
        sortable: false,
        defaultHidden: true,
        cell: (r) => qty(r.qty_sent_to_supplier),
      },
      {
        key: 'qty_planned',
        header: 'Đã lập lệnh',
        width: 100,
        align: 'right',
        sortable: false,
        defaultHidden: true,
        cell: (r) => qty(r.qty_planned),
      },
      {
        key: 'qty_ready_total',
        header: 'Đã sẵn kho NCC',
        width: 120,
        align: 'right',
        sortable: false,
        cell: (r) => qty(r.qty_ready_total),
      },
      { key: 'qty_received_total', header: 'Đã nhận', width: 100, align: 'right', sortable: false, cell: (r) => qty(r.qty_received_total) },
      {
        key: 'qty_not_produced',
        header: 'Chưa SX',
        width: 100,
        align: 'right',
        sortable: false,
        cell: (r) => <span className="font-semibold tabular-nums">{formatQuantity(r.qty_not_produced) || 0}</span>,
      },
      { key: 'materials_ready_date', header: 'Ngày đủ NVL', width: 115, sortable: false, cell: (r) => day(r.materials_ready_date) },
      {
        key: 'supplier_ready_date',
        header: 'Hẹn sẵn kho NCC',
        width: 125,
        sortable: true,
        cell: (r) => day(r.supplier_ready_date),
      },
      { key: 'batch_count', header: 'Số lần', width: 75, align: 'center', sortable: false, cell: (r) => qty(r.batch_count) },
      {
        key: 'late_days',
        header: 'Trễ',
        width: 110,
        align: 'center',
        sortable: false,
        cell: (r) =>
          r.late_days > 0 ? <span className="font-semibold text-destructive">{formatLateDays(r.late_days)}</span> : null,
      },
      { key: 'plan_note', header: 'Ghi chú kế hoạch', width: 220, wrap: true, sortable: false, cell: (r) => r.plan_note },
    ],
    [],
  )

  return (
    <PageContainer fill>
      <PageHeader
        title="Tiến độ sản xuất"
        description="Các dòng sản phẩm đang sản xuất: đã sẵn kho NCC, đã nhận, còn chưa sản xuất và số ngày trễ hẹn."
      />
      <Card className="flex min-h-0 flex-1 flex-col p-4">
        <DataTable
          fillHeight
          columns={columns}
          rows={data?.items}
          getRowId={(r) => r.line_id}
          onRowClick={(r) => navigate(getOrderDispatchHref(r.production_order_id))}
          getRowHref={(r) => getOrderDispatchHref(r.production_order_id)}
          rowClassName={(r) => (r.late_days > 0 ? 'bg-destructive/5' : undefined)}
          isLoading={isLoading}
          isError={isError}
          emptyMessage={
            filters.filtering
              ? 'Không có dòng nào khớp bộ lọc đang chọn.'
              : 'Chưa có dòng nào đang sản xuất. Dòng hiện ở đây khi đơn sản xuất đã được xác nhận.'
          }
          storageKey="production.production-progress"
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
          toolbar={<BoardFilterBar filters={filters} mineId="progress-mine" searchPlaceholder="Tìm mã đơn, khách hàng, mã / tên hàng…" />}
        />
      </Card>
    </PageContainer>
  )
}
