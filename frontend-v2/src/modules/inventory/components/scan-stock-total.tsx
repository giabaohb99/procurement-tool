import { Badge } from '@/shared/ui/badge'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import type { StockItemDetail, StockItemKpi } from '../types/stock-matrix'
import { getUnlistedQty, sumPendingQty } from '../utils/scan-stock-breakdown'
import { qtyText, toNum, unconvertedText } from '../utils/stock-matrix'

function LevelBadge({ kpi }: { kpi?: StockItemKpi }) {
  if (toNum(kpi?.min_qty) === null) return null
  const short = toNum(kpi?.short_qty) ?? 0
  return short > 0
    ? <Badge variant="outline" className={TONE_CLASS.danger}>Thiếu {qtyText(short)}</Badge>
    : <Badge variant="outline" className={TONE_CLASS.done}>Đủ mức</Badge>
}

/** Tổng tồn kèm từng phần. Số 0 vẫn hiện (người kiểm kho cần biết là không có hàng lỗi) nhưng chữ mờ để số có thật nổi lên. */
export function ScanStockTotal({ stock }: { stock: StockItemDetail }) {
  const { kpi } = stock
  const pending = sumPendingQty(stock.subs)
  const unlisted = getUnlistedQty(kpi, pending)
  const waiting = unconvertedText(kpi?.incoming_unconverted)
  const cells = [
    { label: 'Dùng được', value: qtyText(kpi?.usable_qty), className: 'text-emerald-700 dark:text-emerald-400' },
    { label: 'Chờ kiểm', value: qtyText(pending), className: 'text-amber-700 dark:text-amber-400' },
    { label: 'Lỗi', value: qtyText(kpi?.defect_qty), className: 'text-destructive' },
    { label: 'Đang vận chuyển', value: qtyText(kpi?.transit_qty) },
    //  Thiếu quyền xem đơn mua hàng: ghi gạch, không ghi 0 kẻo tưởng là không có hàng về.
    { label: 'Đơn mua đang về', value: stock.can_see_incoming === false ? '—' : [toNum(kpi?.incoming_qty) ? qtyText(kpi?.incoming_qty) : '', waiting].filter(Boolean).join(' và ') },
    { label: 'Mức tối thiểu', value: toNum(kpi?.min_qty) === null ? 'Chưa đặt' : qtyText(kpi?.min_qty), isMuted: toNum(kpi?.min_qty) === null },
    ...(unlisted > 0 ? [{ label: 'Kho cảng, khác', value: qtyText(unlisted) }] : []),
  ]

  return (
    <div className="p-4">
      <div className="flex items-end justify-between gap-3">
        <div className="min-w-0">
          <p className="text-xs text-muted-foreground">Tổng tồn</p>
          <p className="text-3xl leading-9 font-bold wrap-anywhere tabular-nums">
            {qtyText(kpi?.qty) || '0'} <span className="text-base font-medium text-muted-foreground">{stock.product.unit_name}</span>
          </p>
        </div>
        <LevelBadge kpi={kpi} />
      </div>
      <dl className="mt-3 grid grid-cols-3 gap-x-3 gap-y-3 border-t pt-3">
        {cells.map((cell) => {
          const isEmpty = !cell.value || cell.value === '0'
          return (
            <div key={cell.label} className="min-w-0">
              <dt className="text-xs text-muted-foreground">{cell.label}</dt>
              <dd className={cn('font-semibold wrap-anywhere tabular-nums', cell.className, (isEmpty || cell.isMuted) && 'font-normal text-muted-foreground dark:text-muted-foreground')}>{cell.value || '0'}</dd>
            </div>
          )
        })}
      </dl>
    </div>
  )
}
