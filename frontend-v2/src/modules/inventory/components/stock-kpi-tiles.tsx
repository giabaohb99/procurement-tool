import { cn } from '@/shared/utils/cn'
import type { StockStatus } from '../utils/stock-matrix'

//  Dải ô số nay ở lớp dùng chung (duoc-CR-915, màn Báo cáo sản phẩm cũng dùng); giữ tên cũ cho các màn kho.
export { KpiTiles as StockKpiTiles, type KpiTile as StockKpiTile } from '@/shared/ui/kpi-tiles'

const STATUS_CLASS: Record<StockStatus['tone'], string> = {
  short: 'border-red-200 bg-red-50 text-red-800 dark:border-red-800 dark:bg-red-950 dark:text-red-200',
  ok: 'border-emerald-200 bg-emerald-50 text-emerald-800 dark:border-emerald-800 dark:bg-emerald-950 dark:text-emerald-200',
  pending: 'border-amber-200 bg-amber-50 text-amber-800 dark:border-amber-800 dark:bg-amber-950 dark:text-amber-200',
  none: '',
}

/** Cột *Tình trạng*: *Thiếu N* đỏ, *Đủ* xanh, *Chờ kiểm* vàng, *Chưa đặt mức* chữ xám không viền. */
export function StockStatusBadge({ status }: { status: StockStatus }) {
  if (status.tone === 'none') return <span className="text-muted-foreground">{status.text}</span>
  return (
    <span className={cn('inline-flex rounded-full border px-2 py-0.5 text-xs whitespace-nowrap', STATUS_CLASS[status.tone])}>
      {status.text}
    </span>
  )
}
