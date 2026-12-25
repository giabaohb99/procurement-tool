import { X } from 'lucide-react'
import type { ReactNode } from 'react'

import { Button } from '@/shared/ui/button'

interface CrudSelectionBarProps {
  count: number
  unitLabel: string
  onClear: () => void
  children: ReactNode
}

/** Thanh thao tác ở đáy bảng khi đã tick dòng (duoc-CR-909). Chừa mép phải cho nút Trợ lý nổi. */
export function CrudSelectionBar({ count, unitLabel, onClear, children }: CrudSelectionBarProps) {
  return (
    <div role="region" aria-label="Thao tác với dòng đã chọn" className="flex flex-wrap items-center gap-2 rounded-lg border bg-accent py-2 pl-3 pr-16 max-md:hidden">
      <span className="text-sm font-medium" aria-live="polite">Đã chọn {count} {unitLabel}</span>
      <Button type="button" variant="ghost" size="sm" onClick={onClear}><X aria-hidden />Bỏ chọn</Button>
      <div className="ml-auto flex items-center gap-2">{children}</div>
    </div>
  )
}
