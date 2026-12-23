import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { labelOf, RECEIPT_DELTA_CAUSE, STOCK_DOC_STATUS } from '@/shared/constants/statuses'
import { Badge } from '@/shared/ui/badge'
import { formatQuantity } from '@/shared/utils/format-money'
import type { PurchaseOrderDeliveryStockSync } from '../types/purchase-order-detail'

interface PurchaseOrderDeliveryStockCellProps {
  sync: PurchaseOrderDeliveryStockSync | undefined
}

/**
 * bao-CR-810 (tài liệu Kho 03 mục 5.3): đối chiếu một lần giao với sổ kho — số lần nhận, số ĐMH ghi nhận / sổ kho đã
 * vào / phần chờ (kèm lý do), và danh sách phiếu kho trỏ lần giao. Số theo đơn vị ĐMH, không có giá. Mã phiếu thành liên
 * kết khi người xem có quyền đọc phiếu kho.
 */
export function PurchaseOrderDeliveryStockCell({ sync }: PurchaseOrderDeliveryStockCellProps) {
  const { can } = usePermission()
  if (!sync) return <span className="text-muted-foreground">Chưa vào sổ</span>
  const canOpen = can('stock_doc', 'read')

  return (
    <div className="space-y-1 text-xs">
      <div className="flex flex-wrap items-center gap-x-2 gap-y-0.5">
        <span>{sync.receipt_count} lần nhận</span>
        <span className="tabular-nums">ĐMH {formatQuantity(sync.po_received_qty)}</span>
        <span className="tabular-nums">Sổ kho {formatQuantity(sync.stock_qty)}</span>
        {sync.pending_qty !== 0 && (
          <span className="tabular-nums text-warning">Chờ ghi {formatQuantity(sync.pending_qty)}</span>
        )}
        {sync.is_mismatch && (
          <Badge variant="secondary" className="border-0 bg-destructive/10 text-destructive">
            Lệch
          </Badge>
        )}
      </div>
      {/*  Plan Kho 261223 mục 10: Thu mua thấy kho thực nhập lệch quy cách; câu máy chủ ghép, hiện thẳng. */}
      {sync.pack_diff_text && <div className="text-amber-700 dark:text-amber-400">{sync.pack_diff_text}</div>}
      {sync.pending.map((row) => (
        <div key={row.id} className="text-warning">
          {labelOf(RECEIPT_DELTA_CAUSE, String(row.cause)) || 'Chờ ghi'}{' '}
          <span className="tabular-nums">{formatQuantity(row.qty_delta)}</span>
          {row.warehouse_code ? ` (${row.warehouse_code})` : ''}
          {row.error ? `: ${row.error}` : ''}
        </div>
      ))}
      {sync.receipts.length > 0 && (
        <div className="flex flex-wrap gap-x-2 gap-y-0.5">
          {sync.receipts.map((receipt) => {
            const status = labelOf(STOCK_DOC_STATUS, String(receipt.status))
            const title = `${receipt.doc_no} · ${receipt.warehouse_code} · ${status}`
            return canOpen ? (
              <Link
                key={receipt.doc_id}
                to={appRoutes.inventory.stockDocDetail(receipt.doc_id)}
                className="text-primary hover:underline"
                title={title}
              >
                {receipt.doc_no}
              </Link>
            ) : (
              <span key={receipt.doc_id} title={title}>
                {receipt.doc_no}
              </span>
            )
          })}
        </div>
      )}
    </div>
  )
}
