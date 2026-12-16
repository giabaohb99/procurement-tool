import { CircleHelp, TriangleAlert } from 'lucide-react'
import { useState } from 'react'

import { Popover, PopoverContent, PopoverTrigger } from '@/shared/ui/popover'
import { cn } from '@/shared/utils/cn'
import { formatDateTime } from '@/shared/utils/format-date'
import type { FormulaViewStatsRow } from '../types/formula-view-session'
import { formatViewDuration } from '../utils/format-view-duration'
import { SILENT_HINT, silentOf } from './bom-view-stats-silent'

/** Chữ cái đầu của tên (từ cuối, vì tên Việt) cho vòng avatar. */
const initialOf = (name: string) => (name.trim().split(/\s+/).pop() ?? '?').charAt(0).toUpperCase()

/** Nút (i) mở lời giải thích một thuật ngữ. */
function Hint({ label, text }: { label: string; text: string }) {
  return (
    <Popover>
      <PopoverTrigger asChild>
        <button type="button" aria-label={`Giải thích: ${label}`} className="-m-1 inline-flex rounded-full p-1 text-foreground/60 hover:text-foreground">
          <CircleHelp className="size-3.5" aria-hidden />
        </button>
      </PopoverTrigger>
      <PopoverContent align="start" className="w-64 p-3 text-xs leading-relaxed">{text}</PopoverContent>
    </Popover>
  )
}

function Metric({ label, hint, value }: { label: string; hint: string; value: string }) {
  return (
    <div className="min-w-0">
      <dt className="flex items-center gap-1 text-xs font-medium text-foreground/80">{label}<Hint label={label} text={hint} /></dt>
      <dd className="text-sm font-medium tabular-nums">{value}</dd>
    </div>
  )
}

/**
 * Một người xem (duoc-CR-836): avatar chữ cái, tên đậm, dòng phụ "N lượt · khoảng X · xem cuối ...", huy hiệu cảnh báo khi có lượt không đo được;
 * bốn số kỹ thuật gom vào *Chi tiết đo*, bấm mới mở, nhãn đời thường kèm nút (i).
 */
export function BomViewStatsPerson({ row }: { row: FormulaViewStatsRow }) {
  const [open, setOpen] = useState(false)
  const silent = silentOf(row)
  return (
    <li className="space-y-2 py-2.5">
      <div className="flex items-start gap-2.5">
        <span className="flex size-8 shrink-0 items-center justify-center rounded-full bg-primary/10 text-[13px] font-semibold text-primary" aria-hidden>
          {initialOf(row.user_name)}
        </span>
        <div className="min-w-0 flex-1">
          <p className="text-sm font-semibold [overflow-wrap:anywhere]">{row.user_name}</p>
          <p className="text-xs text-foreground/80">
            {row.sessions} lượt · khoảng {formatViewDuration(row.span_seconds)} · xem cuối {formatDateTime(row.last_viewed_at)}
          </p>
          {silent > 0 && (
            <p title={SILENT_HINT} className="mt-1 inline-flex items-center gap-1 rounded-full bg-warning/15 px-2 py-0.5 text-[11px] font-medium text-foreground">
              <TriangleAlert className="size-3 text-warning" aria-hidden />
              {silent} lượt không đo được
            </p>
          )}
        </div>
        <button
          type="button"
          aria-expanded={open}
          onClick={() => setOpen((v) => !v)}
          className="h-8 shrink-0 rounded-md border px-2.5 text-[13px] hover:bg-muted/60"
        >
          {open ? 'Thu gọn' : 'Chi tiết đo'}
        </button>
      </div>
      {open && (
        <dl className={cn('grid grid-cols-2 gap-x-4 gap-y-2 rounded-md bg-muted/40 p-3 sm:grid-cols-4')}>
          <Metric label="Máy chủ ghi nhận" hint="Từ lúc mở tới nhịp cuối, do máy chủ tự thấy; số duy nhất không do trình duyệt báo." value={formatViewDuration(row.span_seconds)} />
          <Metric label="Đang mở màn" hint="Thời gian bản hiện trên màn hình, do trình duyệt báo. Lớn hơn số máy chủ ghi nhận nghĩa là nhiều tab cùng hiện." value={formatViewDuration(row.visible_seconds)} />
          <Metric label="Thao tác thật" hint="Thời gian người dùng có cuộn, bấm, gõ, do trình duyệt báo." value={formatViewDuration(row.active_seconds)} />
          <Metric label="Phiên dài nhất" hint="Một lần xem liên tục dài nhất có thao tác thật." value={formatViewDuration(row.longest_active_seconds)} />
        </dl>
      )}
    </li>
  )
}
