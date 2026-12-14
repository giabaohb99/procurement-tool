import { Package } from 'lucide-react'

import { formatMoney, formatQuantity, formatUnitPrice } from '@/shared/utils/format-money'
import type { SalesOrder, SalesOrderPreviewLine } from '../types/sales-order'
import { sumPreviewLines } from '../utils/sales-order-rules'

interface SalesOrderPreviewPanelProps {
  /** Đơn đang chọn trên bảng; không có = trang rỗng. */
  order?: SalesOrder
  lines: SalesOrderPreviewLine[]
}

/**
 * Khung "Hàng hóa" bên phải danh sách đơn (ảnh MISA B2): dòng hàng của đơn đang chọn — `mã - tên`, `SL ĐVT × đơn giá =
 * thành tiền`, số đã giao — và tổng số lượng / thành tiền ở chân. Dữ liệu lấy từ `preview` của chính lời gọi danh sách
 * (không gọi thêm API khi bấm dòng).
 */
export function SalesOrderPreviewPanel({ order, lines }: SalesOrderPreviewPanelProps) {
  const total = sumPreviewLines(lines)
  return (
    <div className="flex min-h-0 flex-1 flex-col">
      <div className="flex items-center gap-2 border-b px-4 py-3 font-medium">
        <Package className="size-4 text-primary" />
        Hàng hóa
        {order && <span className="ml-auto truncate text-xs font-normal text-muted-foreground">{order.code}</span>}
      </div>
      <div className="min-h-0 flex-1 overflow-y-auto">
        {!order ? (
          <p className="p-4 text-sm text-muted-foreground">Chọn một đơn hàng để xem hàng hóa.</p>
        ) : lines.length === 0 ? (
          <p className="p-4 text-sm text-muted-foreground">Đơn chưa có dòng hàng hóa.</p>
        ) : (
          <ul className="divide-y">
            {lines.map((ln, i) => (
              <li key={`${ln.product_code}-${i}`} className="space-y-0.5 px-4 py-2.5 text-sm">
                <div className="font-medium break-words">
                  {ln.product_code}
                  {ln.product_name ? ` - ${ln.product_name}` : ''}
                </div>
                <div className="text-muted-foreground tabular-nums">
                  {formatQuantity(ln.qty)} {ln.unit} × {formatUnitPrice(ln.unit_price)} ={' '}
                  <span className="font-medium text-foreground">{formatMoney(ln.amount)}</span>
                </div>
                <div className="text-xs text-muted-foreground tabular-nums">Đã giao: {formatQuantity(ln.qty_delivered) || '0'}</div>
              </li>
            ))}
          </ul>
        )}
      </div>
      {order && (
        <div className="space-y-1 border-t px-4 py-3 text-sm tabular-nums">
          <div className="flex justify-between">
            <span className="text-muted-foreground">Tổng số lượng</span>
            <span className="font-medium">{formatQuantity(total.qty) || '0'}</span>
          </div>
          <div className="flex justify-between">
            <span className="text-muted-foreground">Tổng thành tiền</span>
            <span className="font-semibold">{formatMoney(total.amount) || '0'}</span>
          </div>
        </div>
      )}
    </div>
  )
}
