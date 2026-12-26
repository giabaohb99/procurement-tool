import { Skeleton } from '@/shared/ui/skeleton'
import { cn } from '@/shared/utils/cn'

export interface KpiTile {
  /** Khóa riêng của ô (bài kiểm tìm theo `data-kpi`). */
  id: string
  value: string
  label: string
  /** `bad` số đỏ (thiếu), `warn` số cam (hàng lỗi) như bản phác. */
  tone?: 'bad' | 'warn'
  /** Dòng gợi ý xám nhỏ dưới nhãn (bản phác 16/12: *Bấm để xem riêng hàng lỗi*). */
  hint?: string
  /** Có thì ô là nút bấm (màn kho vật lý: bấm ô ngăn để xem riêng ngăn đó). */
  onClick?: () => void
  /** Ô đang được chọn: viền đậm, `aria-pressed`. */
  active?: boolean
}

/**
 * Dải ô số đầu màn, dùng chung cho màn tồn kho và báo cáo (bản phác 8 của kho: số to, nhãn xám dưới, không biểu tượng). Lưới tự chia theo bề rộng, mỗi ô tối thiểu
 * 140px như bản phác.
 */
export function KpiTiles({ tiles, loading = false }: { tiles: KpiTile[]; loading?: boolean }) {
  return (
    <div className="grid gap-2.5 [grid-template-columns:repeat(auto-fit,minmax(140px,1fr))]">
      {tiles.map((tile) => {
        const body = (
          <>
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
            {tile.hint && <div className="mt-0.5 text-[11px] text-muted-foreground/80">{tile.hint}</div>}
          </>
        )
        const boxClass = cn('rounded-lg border bg-card px-3 py-2.5 text-left', tile.active && 'border-primary ring-1 ring-primary')
        return tile.onClick ? (
          <button
            key={tile.id}
            type="button"
            data-kpi={tile.id}
            aria-pressed={tile.active ?? false}
            className={cn(boxClass, 'transition-colors hover:bg-accent')}
            onClick={tile.onClick}
          >
            {body}
          </button>
        ) : (
          <div key={tile.id} data-kpi={tile.id} className={boxClass}>
            {body}
          </div>
        )
      })}
    </div>
  )
}
