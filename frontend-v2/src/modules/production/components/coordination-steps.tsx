import { Ban, Check } from 'lucide-react'

import { Card } from '@/shared/ui/card'
import { cn } from '@/shared/utils/cn'
import type { ProgressStepState } from '../utils/production-progress'

interface CoordinationStepsProps {
  steps: { key: string | number; label: string; state: ProgressStepState; detail?: string }[]
  /** Tên đọc cho trình đọc màn hình (dải không có tiêu đề nhìn thấy được). */
  ariaLabel: string
  className?: string
}

const DOT: Record<ProgressStepState, string> = {
  done: 'border-success bg-success text-white',
  current: 'border-primary bg-primary/10 text-primary',
  pending: 'border-border bg-background text-muted-foreground',
  blocked: 'border-destructive bg-destructive/10 text-destructive',
}

const STATE_TEXT: Record<ProgressStepState, string> = {
  done: 'đã xong',
  current: 'đang làm',
  pending: 'chưa tới',
  blocked: 'dừng',
}

/**
 * Dải bước ngang kiểu MISA cho đơn sản xuất và lệnh gia công. Mỗi bước rộng tối thiểu 80px để đủ 8 bước ở khổ 1440 khi có
 * cột phải; khổ hẹp hơn tự cuộn ngang trong thẻ thay vì bẻ dòng — dải bước bẻ thành hai hàng thì đọc ra hai chuỗi khác nhau.
 */
export function CoordinationSteps({ steps, ariaLabel, className }: CoordinationStepsProps) {
  return (
    <Card className={cn('p-4', className)}>
      <ol aria-label={ariaLabel} className="flex min-w-0 items-start overflow-x-auto pb-1">
        {steps.map((step, i) => (
          <li key={step.key} className="flex min-w-20 flex-1 flex-col items-center gap-1 text-center">
            <div className="flex w-full items-center">
              <span className={cn('h-px flex-1', i === 0 ? 'bg-transparent' : 'bg-border')} />
              <span
                className={cn(
                  'flex size-7 shrink-0 items-center justify-center rounded-full border-2 text-xs font-semibold',
                  DOT[step.state],
                )}
                aria-hidden
              >
                {step.state === 'done' ? (
                  <Check className="size-4" />
                ) : step.state === 'blocked' ? (
                  <Ban className="size-4" />
                ) : (
                  i + 1
                )}
              </span>
              <span className={cn('h-px flex-1', i === steps.length - 1 ? 'bg-transparent' : 'bg-border')} />
            </div>
            <span
              className={cn(
                'px-1 text-xs leading-tight',
                step.state === 'current' ? 'font-semibold text-primary' : 'text-foreground',
                step.state === 'pending' && 'text-muted-foreground',
                step.state === 'blocked' && 'font-semibold text-destructive',
              )}
            >
              {step.label}
              <span className="sr-only">: {STATE_TEXT[step.state]}</span>
            </span>
            {step.detail ? <span className="text-[11px] text-muted-foreground tabular-nums">{step.detail}</span> : null}
          </li>
        ))}
      </ol>
    </Card>
  )
}
