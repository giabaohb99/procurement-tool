import { formatDate } from '@/shared/utils/format-date'
import { formatQuantity } from '@/shared/utils/format-money'
import type { ProductionProgressRow } from '../types/production-progress'
import { OrderStatusBadge, OrderWarningBadge } from './order-status-badge'
import { LabResultBadge, ReceiveStateBadge } from './progress-badges'

/**
 * Một dòng tiến độ ở khổ điện thoại, thay cho hàng 27 cột. Tên hàng lên đầu vì nhiều dòng liền nhau cùng
 * một mã đơn; số phiếu và ngày phiếu phân biệt các lần nhập của cùng một mặt hàng.
 */
export function ProgressCard({ row }: { row: ProductionProgressRow }) {
  return (
    <div className="space-y-1.5 text-sm">
      <div className="flex items-start justify-between gap-2">
        <span className="font-semibold">
          {row.product_code} · {row.product_name}
        </span>
        <span className="shrink-0">
          <OrderStatusBadge status={row.status} label={row.status_label} />
        </span>
      </div>
      <p className="text-xs text-muted-foreground">
        {row.order_code} · {row.processor_name} · {formatDate(row.order_date)}
      </p>
      <div className="flex flex-wrap items-center gap-2">
        <ReceiveStateBadge state={row.receive_state} />
        <span className="text-xs tabular-nums text-muted-foreground">
          Nhận {formatQuantity(row.line_qty_received) || '0'}/{formatQuantity(row.qty_ordered)} {row.unit_name}
        </span>
        <OrderWarningBadge warning={row.warning} />
      </div>
      <div className="flex flex-wrap items-center gap-2 text-xs text-muted-foreground">
        {row.stock_doc_code ? (
          <span className="tabular-nums">
            {row.stock_doc_code} · {formatDate(row.doc_date)} · {formatQuantity(row.receipt_qty)} {row.unit_name}
          </span>
        ) : (
          <span>Chưa có lần nhập kho</span>
        )}
        <LabResultBadge row={row} />
      </div>
    </div>
  )
}
