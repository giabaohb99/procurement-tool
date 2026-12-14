import { OUTSOURCE_ORDER_KIND_CODE } from '@/shared/constants/statuses'
import { appRoutes } from '@/shared/constants/app-routes'
import { RowLink, type DataTableColumn } from '@/shared/data-table'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import { CoordinationStatusPill } from '../components/coordination-status-pill'
import type { OutsourceOrder } from '../types/outsource-order'
import { outsourceStatusTone, toleranceTone } from '../utils/coordination-tone'
import { latenessText } from '../utils/lateness'

/**
 * Cột bảng điều phối lệnh gia công — dùng cho màn danh sách và tab *Lệnh gia công* của đơn sản xuất. `compact` bỏ các cột
 * trùng với đơn cha (Đơn SX) cho tab trong đơn.
 */
export function buildOutsourceOrderColumns({ compact = false }: { compact?: boolean } = {}): DataTableColumn<OutsourceOrder>[] {
  return [
    {
      key: 'code',
      header: 'Mã lệnh',
      width: 150,
      hideable: false,
      defaultPinned: true,
      sortable: !compact,
      cell: (r) => (
        <span className="flex min-w-0 items-center gap-1.5">
          <RowLink to={appRoutes.production.outsourceOrderDetail(r.id)}>{r.code}</RowLink>
          {r.kind === OUTSOURCE_ORDER_KIND_CODE.URGENT && (
            <span className={cn('rounded-full px-1.5 py-0.5 text-[11px] font-semibold', TONE_CLASS.danger)}>Gấp</span>
          )}
        </span>
      ),
    },
    ...(compact
      ? []
      : [
          {
            key: 'production_order_code',
            header: 'Đơn SX',
            width: 140,
            sortable: true,
            cell: (r: OutsourceOrder) =>
              r.production_order_id ? (
                <RowLink to={appRoutes.production.productionOrderDetail(r.production_order_id)}>
                  {r.production_order_code}
                </RowLink>
              ) : (
                <span className="text-muted-foreground">{r.source_label}</span>
              ),
          },
        ]),
    {
      key: 'product_code',
      header: 'Thành phẩm',
      width: 240,
      wrap: true,
      sortable: !compact,
      cell: (r) => (
        <span>
          <span className="font-medium">{r.product_code}</span>
          <span className="block text-xs text-muted-foreground">{r.product_name}</span>
        </span>
      ),
    },
    { key: 'supplier_name', header: 'NCC', width: 190, wrap: true, cell: (r) => r.supplier_name || '—' },
    {
      key: 'qty',
      header: 'SL lệnh',
      width: 120,
      align: 'right',
      sortable: !compact,
      cell: (r) => (
        <span className="tabular-nums">
          {formatQuantity(r.qty)}
          {r.qty_carton != null && <span className="block text-xs text-muted-foreground">{formatQuantity(r.qty_carton)} thùng</span>}
        </span>
      ),
    },
    {
      key: 'qty_produced',
      header: 'Đã SX',
      width: 100,
      align: 'right',
      sortable: !compact,
      cell: (r) => <span className="tabular-nums">{r.qty_produced ? formatQuantity(r.qty_produced) : ''}</span>,
    },
    {
      key: 'qty_stocked',
      header: 'Đã nhập kho',
      width: 110,
      align: 'right',
      sortable: !compact,
      cell: (r) => <span className="tabular-nums">{r.qty_stocked ? formatQuantity(r.qty_stocked) : ''}</span>,
    },
    {
      key: 'status',
      header: 'Trạng thái',
      width: 170,
      sortable: !compact,
      cell: (r) => <CoordinationStatusPill label={r.status_label} tone={outsourceStatusTone(r.status)} />,
    },
    {
      key: 'due_date',
      header: 'Hạn sẵn kho',
      width: 115,
      sortable: !compact,
      cell: (r) => <span className="tabular-nums">{formatDate(r.due_date) || '—'}</span>,
    },
    {
      key: 'expected_date',
      header: 'NCC hẹn',
      width: 110,
      sortable: !compact,
      cell: (r) => <span className="tabular-nums">{formatDate(r.expected_date) || '—'}</span>,
    },
    {
      key: 'lateness_days',
      header: 'Lệch',
      width: 90,
      align: 'right',
      cell: (r) => (
        <span className={r.is_late ? 'font-semibold text-destructive tabular-nums' : 'text-muted-foreground tabular-nums'}>
          {latenessText(r.lateness_days)}
        </span>
      ),
    },
    {
      key: 'tolerance_state',
      header: 'Dung sai',
      width: 100,
      cell: (r) => <CoordinationStatusPill label={r.tolerance_label} tone={toleranceTone(r.tolerance_state)} />,
    },
    { key: 'company_name', header: 'Công ty', width: 150, defaultHidden: true, cell: (r) => r.company_name || '—' },
  ]
}
