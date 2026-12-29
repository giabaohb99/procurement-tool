import { cn } from '@/shared/utils/cn'
import { formatQuantity } from '@/shared/utils/format-money'

/** Phần trăm làm tròn, mẫu bằng 0 thì 0 (chưa có gì để so). */
export function progressPercent(value: number | string, max: number | string): number {
  const total = Number(max) || 0
  return total > 0 ? Math.round(((Number(value) || 0) / total) * 100) : 0
}

/**
 * Một thanh tiến độ kèm số và phần trăm (plan điều 62, 68; mẫu `pgr` bản 2.6), dùng chung cho popup dòng Yêu cầu và Đơn
 * hàng sản xuất: *Đã lên đơn 3.000/5.000 · 60%*. Đủ 100% thì thanh xanh lá; vượt 100% thì thanh đầy, số vẫn ghi thật.
 * Không chỉ dựa vào màu: luôn có chữ và phần trăm.
 */
export function ProgressBar({
  label,
  value,
  max,
  showMax = true,
  className,
}: {
  label: string
  value: number | string
  max: number | string
  /** Ghi cả số mẫu (*3.000/5.000*); `false` chỉ ghi số đã có. */
  showMax?: boolean
  className?: string
}) {
  const percent = progressPercent(value, max)
  const done = percent >= 100
  return (
    <div
      className={cn(
        'grid grid-cols-[8rem_minmax(0,1fr)_auto] items-center gap-3 text-sm',
        className,
      )}
    >
      <span className="text-muted-foreground">{label}</span>
      <div
        role="progressbar"
        aria-label={label}
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={Math.min(100, percent)}
        className="h-2 overflow-hidden rounded-full bg-muted"
      >
        <div
          className={cn('h-full rounded-full', done ? 'bg-emerald-600' : 'bg-primary')}
          style={{ width: `${Math.min(100, percent)}%` }}
        />
      </div>
      <span className="text-right tabular-nums">
        {formatQuantity(value)}
        {showMax && `/${formatQuantity(max)}`} · {percent}%
      </span>
    </div>
  )
}

/** Ba ô số lớn trên bảng sản phẩm (plan điều 62): phần trăm của cả chứng từ, đủ 100% thì chữ xanh lá. */
export function ProgressTiles({ items }: { items: { label: string; percent: number }[] }) {
  return (
    <div className="mb-3 grid grid-cols-3 gap-3">
      {items.map((item) => (
        <div key={item.label} className="rounded-lg border bg-muted/40 px-3.5 py-2.5">
          <p className="text-xs text-muted-foreground">{item.label}</p>
          <p
            className={cn(
              'text-lg leading-tight font-bold tabular-nums sm:text-2xl',
              item.percent >= 100 && 'text-emerald-700 dark:text-emerald-400',
            )}
          >
            {item.percent}%
          </p>
        </div>
      ))}
    </div>
  )
}
