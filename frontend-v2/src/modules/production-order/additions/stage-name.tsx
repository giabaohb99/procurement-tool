import type { ReactNode } from 'react'

import { cn } from '@/shared/utils/cn'
import { STAGE_DOT } from './use-goods'

/** Tên chặng hoặc tên kho, có chấm màu nhỏ đứng trước. */
export function StageName({ stage, className, children }: { stage: keyof typeof STAGE_DOT; className?: string; children: ReactNode }) {
  return (
    <span className={cn('inline-flex items-center gap-1.5', className)}>
      <span aria-hidden className={cn('size-2 shrink-0 rounded-full', STAGE_DOT[stage])} />
      <span>{children}</span>
    </span>
  )
}
