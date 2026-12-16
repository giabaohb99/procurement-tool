import { ChevronDown, CircleHelp, Eye, RotateCw } from 'lucide-react'
import { useMemo, useState } from 'react'

import { Button } from '@/shared/ui/button'
import { Popover, PopoverContent, PopoverTrigger } from '@/shared/ui/popover'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { cn } from '@/shared/utils/cn'
import { formatDateTime } from '@/shared/utils/format-date'
import { useFormulaViewStats } from '../hooks/use-formula-view-stats'
import type { FormulaViewStatsRow } from '../types/formula-view-session'
import { formatViewDuration } from '../utils/format-view-duration'
import { BomViewStatsPerson } from './bom-view-stats-person'

const PERIODS = [30, 90, 365] as const

/** Ô số tóm tắt. */
function Tile({ label, value }: { label: string; value: string }) {
  return (
    <div className="min-w-0 rounded-md border bg-muted/30 px-3 py-2">
      <dt className="text-xs font-medium text-foreground/80">{label}</dt>
      <dd className="text-sm font-semibold tabular-nums [overflow-wrap:anywhere]">{value}</dd>
    </div>
  )
}

function summarize(items: FormulaViewStatsRow[]) {
  const last = items.map((r) => r.last_viewed_at).filter((v): v is string => Boolean(v)).sort().pop() ?? null
  return {
    views: items.reduce((a, r) => a + r.sessions, 0),
    people: items.length,
    seconds: items.reduce((a, r) => a + r.span_seconds, 0),
    last,
  }
}

function Body({ bomId }: { bomId: number }) {
  const [days, setDays] = useState<number>(90)
  const stats = useFormulaViewStats(bomId, days, true)
  const status = (stats.error as { response?: { status?: number } } | null)?.response?.status
  const denied = status === 403 || status === 404
  //  Xếp người có tổng thời gian máy chủ thấy nhiều nhất lên đầu (như mặc định của bảng cũ).
  const items = useMemo(() => [...(stats.data?.items ?? [])].sort((a, b) => b.span_seconds - a.span_seconds), [stats.data])
  const sum = summarize(items)

  return (
    <div className="space-y-3">
      <div className="flex items-center gap-2">
        <Select value={String(days)} onValueChange={(v) => setDays(Number(v))}>
          <SelectTrigger className="h-8 w-44 text-[13px]" aria-label="Kỳ thống kê">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            {PERIODS.map((p) => (
              <SelectItem key={p} value={String(p)}>{p} ngày gần nhất</SelectItem>
            ))}
          </SelectContent>
        </Select>
        <Button type="button" size="icon-sm" variant="outline" className="ml-auto" title="Tải lại dữ liệu" aria-label="Tải lại dữ liệu" disabled={stats.isFetching} onClick={() => void stats.refetch()}>
          <RotateCw className={cn('size-3.5', stats.isFetching && 'animate-spin')} />
        </Button>
      </div>

      {denied ? (
        <p className="py-4 text-center text-sm text-foreground/70">Bạn không có quyền xem số liệu của bản này.</p>
      ) : stats.isLoading ? (
        <p className="py-6 text-center text-sm text-foreground/70">Đang tải số liệu…</p>
      ) : stats.isError ? (
        <p className="py-6 text-center text-sm text-destructive">Không tải được số liệu. Thử tải lại.</p>
      ) : items.length === 0 ? (
        <p className="rounded-md border border-dashed py-6 text-center text-sm text-foreground/70">Chưa có ai xem bản này trong {days} ngày gần nhất.</p>
      ) : (
        <>
          <dl className="grid grid-cols-2 gap-2 lg:grid-cols-4">
            <Tile label="Số lượt xem" value={String(sum.views)} />
            <Tile label="Số người xem" value={String(sum.people)} />
            <Tile label="Tổng thời gian xem (ước tính)" value={formatViewDuration(sum.seconds)} />
            <Tile label="Lần xem gần nhất" value={sum.last ? formatDateTime(sum.last) : '—'} />
          </dl>
          <ul className="divide-y rounded-md border px-3">
            {items.map((r) => (
              <BomViewStatsPerson key={r.user_id} row={r} />
            ))}
          </ul>
        </>
      )}

      <p className="flex items-center gap-1 text-xs text-foreground/80">
        Số liệu tham khảo, không phải bằng chứng.
        <Popover>
          <PopoverTrigger asChild>
            <button type="button" aria-label="Giải thích số liệu" className="-m-1 inline-flex rounded-full p-1 text-foreground/60 hover:text-foreground">
              <CircleHelp className="size-3.5" aria-hidden />
            </button>
          </PopoverTrigger>
          <PopoverContent align="start" className="w-72 p-3 text-xs leading-relaxed">
            Số đo là cận trên của thời gian hoạt động máy chủ chấp nhận, không phải cận dưới của thời gian đọc thật: 0 phút không có nghĩa là
            không đọc. Lượt không đo được thường do nhìn qua vai, chụp màn hình, chép tay.
          </PopoverContent>
        </Popover>
      </p>
    </div>
  )
}

/**
 * Khối *Ai đã xem bản này* (duoc-CR-818; làm lại gọn và dễ hiểu ở duoc-CR-836: ô tóm tắt, danh sách theo người, số kỹ thuật vào *Chi tiết đo*).
 * Chỉ dựng ở nơi gọi khi người xem có `bom.approve`; thân chỉ dựng khi mở lần đầu nên chưa mở thì không có lượt gọi API nào.
 */
export function BomViewStatsPanel({ bomId, className }: { bomId: number; className?: string }) {
  const [open, setOpen] = useState(false)
  return (
    <section className={cn('rounded-lg border bg-card', className)}>
      <button
        type="button"
        aria-expanded={open}
        onClick={() => setOpen((v) => !v)}
        className="flex w-full cursor-pointer items-center gap-2 px-3 py-2.5 text-left text-sm font-semibold hover:bg-muted/50 sm:px-4"
      >
        <ChevronDown className={cn('size-4 transition-transform', !open && '-rotate-90')} aria-hidden />
        <Eye className="size-4 text-foreground/60" aria-hidden />
        Ai đã xem bản này
      </button>
      {open && (
        <div className="border-t p-3 sm:p-4">
          <Body bomId={bomId} />
        </div>
      )}
    </section>
  )
}
