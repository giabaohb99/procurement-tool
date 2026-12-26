import { CircleAlert, CircleCheck, CircleHelp, CircleX, type LucideIcon } from 'lucide-react'

import { Skeleton } from '@/shared/ui/skeleton'
import type { StatusTone } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import { productLegalTone } from '../utils/legal-display'

const LOOK: Partial<Record<StatusTone, { icon: LucideIcon; className: string }>> = {
  done: { icon: CircleCheck, className: 'text-success' },
  pending: { icon: CircleAlert, className: 'text-warning' },
  danger: { icon: CircleX, className: 'text-destructive' },
}
const NEUTRAL = { icon: CircleHelp, className: 'text-muted-foreground' }

/** Câu trả lời ở đầu tab Pháp lý: biểu tượng, một câu to (còn hạn, sắp hết, đã hết…) và một câu nêu đúng giấy nào, ngày nào. `isMissing` = thiếu tên phải bổ sung. */
export function ProductLegalVerdict({ display, title, detail, isMissing = false }: { display: number | null; title: string; detail: string; isMissing?: boolean }) {
  const { icon: Icon, className } = LOOK[isMissing ? 'pending' : productLegalTone(display)] ?? NEUTRAL
  return (
    <div className="flex items-start gap-3">
      <Icon className={cn('mt-0.5 size-6 shrink-0', className)} aria-hidden="true" />
      <div className="min-w-0 space-y-0.5">
        <p className={cn('text-base font-semibold', className)}>{title}</p>
        {detail && <p className="text-sm [overflow-wrap:anywhere]">{detail}</p>}
      </div>
    </div>
  )
}

export function ProductLegalVerdictSkeleton() {
  return (
    <div className="space-y-2" aria-label="Đang kiểm pháp lý">
      <Skeleton className="h-6 w-48" />
      <Skeleton className="h-4 w-80 max-w-full" />
    </div>
  )
}
