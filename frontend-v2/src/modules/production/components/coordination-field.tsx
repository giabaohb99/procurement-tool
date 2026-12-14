import type { ReactNode } from 'react'

import { Label } from '@/shared/ui/label'
import { RequiredMark } from '@/shared/ui/required-mark'
import { cn } from '@/shared/utils/cn'

interface CoordinationFieldProps {
  label: string
  /** `id` của ô nhập để bấm nhãn là vào ô. */
  htmlFor?: string
  required?: boolean
  hint?: ReactNode
  className?: string
  children: ReactNode
}

/** Một ô của biểu mẫu / hộp thao tác điều phối: nhãn (dấu sao đỏ khi bắt buộc), ô, chú thích mờ. */
export function CoordinationField({ label, htmlFor, required, hint, className, children }: CoordinationFieldProps) {
  return (
    <div className={cn('min-w-0 space-y-1.5', className)}>
      <Label htmlFor={htmlFor} className="flex items-center gap-1">
        {label}
        {required && <RequiredMark hint="Bắt buộc nhập" />}
      </Label>
      {children}
      {hint ? <p className="text-xs text-muted-foreground">{hint}</p> : null}
    </div>
  )
}
