import { Skeleton } from '@/shared/ui/skeleton'
import { cn } from '@/shared/utils/cn'
import type { StockStatus } from '../utils/stock-matrix'

export interface StockKpiTile {
  /** Khóa riêng của ô (bài kiểm tìm theo `data-kpi`). */
  id: string
  value: string
  label: string
  /** `bad` số đỏ (thiếu), `warn` số cam (hàng lỗi) như bản phác. */
  tone?: 'bad' | 'warn'
}

/**
 * Dải ô số đầu màn tồn (bản phác 8: số to, nhãn xám dưới, không biểu tượng). Lưới tự chia theo bề rộng, mỗi ô tối thiểu
 * 140px như bản phác.
 */
export function StockKpiTiles({ tiles, loading = false }: { tiles: StockKpiTile[]; loading?: boolean }) {
  return (
    <div className="grid gap-2.5 [grid-template-columns:repeat(auto-fit,minmax(140px,1fr))]">
      {tiles.map((tile) => (
        <div key={tile.id} data-kpi={tile.id} className="rounded-lg border bg-card px-3 py-2.5">
          {loading ? (
            <Skeleton className="h-7 w-20" />
          ) : (
            <div
              className={cn(
                'text-xl font-bold tabular-nums',
                tile.tone === 'bad' && 'text-red-700 dark:text-red-400',
                tile.tone === 'warn' && 'text-amber-700 dark:text-amber-400',
              )}
            >
              {tile.value}
            </div>
          )}
          <div className="text-xs text-muted-foreground">{tile.label}</div>
        </div>
      ))}
    </div>
  )
}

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
