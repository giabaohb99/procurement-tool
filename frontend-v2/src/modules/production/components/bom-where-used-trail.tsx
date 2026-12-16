import { ChevronRight } from 'lucide-react'

import { cn } from '@/shared/utils/cn'

interface BomWhereUsedTrailProps {
  /** Mã số các mã đã tra, mã đầu là mã đang xem, mã cuối là mã đang được tra. */
  trail: number[]
  /** Chữ hiện cho từng mã; thiếu thì ghi mã số (link tải lại không mang tên). */
  labelOf: (id: number) => string
  /** Bấm một mã đã tra thì quay về tầng đó. */
  onCut: (index: number) => void
  className?: string
}

/**
 * Đường tra: `VT-NAP-01 › BTP-07 › TP-01`. Chỉ hiện khi đã tra tiếp ít nhất một tầng. Mã cuối là mã đang tra (không bấm được);
 * các mã trước bấm để quay lại tầng đó.
 */
export function BomWhereUsedTrail({ trail, labelOf, onCut, className }: BomWhereUsedTrailProps) {
  if (trail.length < 2) return null
  return (
    <nav aria-label="Đường tra" className={cn('flex flex-wrap items-center gap-x-1 gap-y-0.5 text-xs text-muted-foreground', className)}>
      <span className="mr-1">Đã tra:</span>
      {trail.map((id, index) => {
        const last = index === trail.length - 1
        return (
          <span key={id} className="inline-flex items-center gap-1">
            {last ? (
              <span className="font-medium text-foreground">{labelOf(id)}</span>
            ) : (
              <button type="button" className="font-mono text-primary underline-offset-2 hover:underline" onClick={() => onCut(index)}>
                {labelOf(id)}
              </button>
            )}
            {!last && <ChevronRight className="size-3" aria-hidden />}
          </span>
        )
      })}
    </nav>
  )
}
