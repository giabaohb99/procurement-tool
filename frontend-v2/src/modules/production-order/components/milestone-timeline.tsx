import { CalendarClock, Check, Circle, Flag, type LucideIcon } from 'lucide-react'
import type { ReactNode } from 'react'

import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { dueNote } from '../utils/due-note'

/**
 * `done` mốc đã xảy ra (gửi NCC, nhận gần nhất); `plan` dự kiến có hàng; `target` ngày yêu cầu sẵn kho.
 */
export type MilestoneKind = 'done' | 'plan' | 'target'

export interface Milestone {
  key: string
  label: string
  /** `yyyy-mm-dd`; trống là chưa có ngày. */
  date: string | null | undefined
  kind: MilestoneKind
  /** Chữ thay ngày khi chưa có; mặc định *Chưa có ngày*. */
  emptyText?: string
  /** Chữ phụ dưới ngày, ví dụ *3.000 / 5.000*, *1/2 đơn có ngày*. */
  note?: ReactNode
  /** Ô sửa ngày đặt ngay trên mốc, thay cho chữ ngày (popup dòng đơn, plan điều 68). */
  control?: ReactNode
}

const ICON: Record<MilestoneKind, LucideIcon> = { done: Check, plan: CalendarClock, target: Flag }

const DOT: Record<MilestoneKind, string> = {
  done: 'border-emerald-600 bg-emerald-600 text-white',
  plan: 'border-sky-600 bg-sky-600 text-white',
  target: 'border-foreground bg-background text-foreground',
}

/** Mốc có ngày xếp theo ngày (cùng ngày thì giữ thứ tự truyền vào); chưa có ngày đứng cuối. */
function sortMilestones(items: Milestone[]): Milestone[] {
  const dated = items.filter((item) => item.date)
  return [
    ...dated.sort((a, b) => String(a.date).slice(0, 10).localeCompare(String(b.date).slice(0, 10))),
    ...items.filter((item) => !item.date),
  ]
}

/**
 * Nhóm *Thời gian* dạng timeline ngang (plan điều 62, 63), dùng chung cho Yêu cầu và Đơn hàng sản xuất. Các mốc cách đều,
 * không theo tỉ lệ ngày để hai mốc sát nhau không đè chữ. Màn hẹp thì xếp dọc. Dự kiến sau ngày yêu cầu thì mốc và đoạn
 * nối tới nó màu đỏ; luôn kèm hình và chữ, không chỉ dựa vào màu.
 */
export function MilestoneTimeline({ items, title = 'Thời gian' }: { items: Milestone[]; title?: string }) {
  const sorted = sortMilestones(items)
  const due = dueNote(
    items.find((item) => item.kind === 'plan')?.date,
    items.find((item) => item.kind === 'target')?.date,
  )
  return (
    <section aria-label={title} className="space-y-3">
      <div className="flex flex-wrap items-baseline justify-between gap-x-3 border-b pb-1">
        <h3 className="text-sm font-semibold">{title}</h3>
        {due && (
          <p className={cn('text-sm font-medium', due.late ? 'text-destructive' : 'text-emerald-700 dark:text-emerald-400')}>
            {due.days === 0 ? due.text : `${due.text} so với yêu cầu`}
          </p>
        )}
      </div>
      <ol className="flex flex-col md:flex-row">
        {sorted.map((item, index) => {
          const late = item.kind === 'plan' && Boolean(due?.late)
          const Icon = item.date ? ICON[item.kind] : Circle
          return (
            <li key={item.key} className="relative flex min-w-0 flex-1 gap-3 pb-4 last:pb-0 md:flex-col md:items-center md:gap-1.5 md:pb-0 md:text-center">
              {/*  Đoạn nối từ mốc trước tới mốc này. */}
              {index > 0 && (
                <span
                  aria-hidden
                  className={cn(
                    'absolute -top-4 left-[13px] h-4 border-l-2 md:top-[13px] md:right-1/2 md:left-auto md:h-0 md:w-full md:border-t-2 md:border-l-0',
                    late ? 'border-destructive' : item.date ? 'border-border' : 'border-dashed border-border',
                  )}
                />
              )}
              <span
                className={cn(
                  'relative z-10 flex size-7 shrink-0 items-center justify-center rounded-full border-2',
                  item.date ? DOT[item.kind] : 'border-dashed border-muted-foreground/50 bg-background text-muted-foreground/50',
                  late && 'border-destructive bg-destructive',
                )}
              >
                <Icon className="size-3.5" aria-hidden />
              </span>
              <div className="min-w-0 md:px-1">
                <p className={cn('text-xs', item.date ? 'text-foreground' : 'text-muted-foreground')}>{item.label}</p>
                {item.control ? (
                  <div className="mt-1 w-36 text-left md:mx-auto">{item.control}</div>
                ) : (
                <p
                  className={cn(
                    'text-sm tabular-nums',
                    item.date ? 'font-medium' : 'text-muted-foreground',
                    item.date && item.kind === 'plan' && 'font-bold',
                    late && 'text-destructive',
                  )}
                >
                  {item.date ? formatDate(item.date) : (item.emptyText ?? 'Chưa có ngày')}
                </p>
                )}
                {item.note && <p className="text-xs text-muted-foreground">{item.note}</p>}
              </div>
            </li>
          )
        })}
      </ol>
    </section>
  )
}
