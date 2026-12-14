import type { ReactNode } from 'react'

import { Label } from '@/shared/ui/label'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'

interface CoordinationInfoProps {
  label: string
  children: ReactNode
  className?: string
  multiline?: boolean
}

/** Một ô CHỈ XEM của thẻ thông tin chứng từ điều phối (nhãn mờ + `ReadOnlyValue`, bôi đen / copy được). */
export function CoordinationInfo({ label, children, className, multiline }: CoordinationInfoProps) {
  return (
    <div className={className}>
      <Label className="mb-1.5 block text-xs text-muted-foreground">{label}</Label>
      <ReadOnlyValue multiline={multiline}>{children}</ReadOnlyValue>
    </div>
  )
}
