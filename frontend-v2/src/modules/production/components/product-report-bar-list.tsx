import { cn } from '@/shared/utils/cn'

export interface ReportBar {
  key: string
  label: string
  value: number
  /** Dòng giải thích khi rê chuột. */
  title?: string
}

interface ProductReportBarListProps {
  bars: ReportBar[]
  /** Khóa đang được chọn để lọc; có chọn thì các cột còn lại mờ đi. */
  selected?: readonly string[]
  onSelect?: (key: string) => void
}

/**
 * Biểu đồ cột ngang của màn *Báo cáo sản phẩm* (duoc-CR-915). Không dùng `HorizontalBarChart` chung vì ở đây mỗi cột là một NÚT LỌC: phải bấm
 * được bằng bàn phím và đọc được bằng máy đọc màn hình. Một chuỗi số nên chỉ một màu, số ghi thẳng cuối cột.
 */
export function ProductReportBarList({ bars, selected = [], onSelect }: ProductReportBarListProps) {
  const max = Math.max(1, ...bars.map((b) => b.value))
  return (
    <ul className="-mx-2 space-y-0.5">
      {bars.map((bar) => {
        const on = selected.includes(bar.key)
        const body = (
          <>
            <span className="flex items-baseline justify-between gap-3 text-[13px] leading-5">
              <span className={cn('min-w-0 truncate', on && 'font-semibold')}>{bar.label}</span>
              <span className="shrink-0 font-medium tabular-nums">{bar.value.toLocaleString('vi-VN')}</span>
            </span>
            <span className="mt-0.5 block h-2">
              <span className={cn('block h-full min-w-1 rounded-r bg-chart-1 transition-opacity', selected.length > 0 && !on && 'opacity-35')} style={{ width: `${(bar.value / max) * 100}%` }} />
            </span>
          </>
        )
        return (
          <li key={bar.key} title={bar.title}>
            {onSelect ? (
              <button type="button" aria-pressed={on} onClick={() => onSelect(bar.key)}
                className={cn('block w-full rounded-md px-2 py-1 text-left transition-colors hover:bg-row-hover focus-visible:ring-2 focus-visible:ring-ring focus-visible:outline-none', on && 'bg-muted')}>
                {body}
              </button>
            ) : (
              <div className="px-2 py-1">{body}</div>
            )}
          </li>
        )
      })}
    </ul>
  )
}
