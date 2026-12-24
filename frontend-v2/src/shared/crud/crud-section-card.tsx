import { ChevronDown } from 'lucide-react'
import type { ReactNode } from 'react'

import { Card } from '@/shared/ui/card'
import { cn } from '@/shared/utils/cn'
import { CrudSectionContext } from './crud-section-context'

interface CrudSectionCardProps {
  /** Mã neo của thẻ trên trang (để cuộn tới). */
  id: string
  label: string
  /** Tóm tắt trên tiêu đề, chỉ hiện khi thẻ ĐÓNG: mở ra thì thân đã nói đủ, hiện nữa là lặp. */
  summary?: ReactNode
  open: boolean
  onToggle: () => void
  /** Đóng thì chỉ giấu chứ không hủy thân (thẻ chứa biểu mẫu đang gõ dở). Mặc định hủy, để thẻ đóng không gọi API. */
  keepMounted?: boolean
  children: ReactNode
}

/** Một thẻ gập được của trang chi tiết: cả hàng tiêu đề là nút bấm, tên bên trái, số tóm tắt bên phải. */
export function CrudSectionCard({ id, label, summary, open, onToggle, keepMounted, children }: CrudSectionCardProps) {
  const bodyId = `${id}-body`
  return (
    <Card id={id} className="gap-0 p-0">
      <h2>
        <button
          type="button"
          aria-expanded={open}
          aria-controls={open || keepMounted ? bodyId : undefined}
          onClick={onToggle}
          className={cn(
            'flex min-h-12 w-full cursor-pointer items-center gap-3 rounded-xl px-4 py-2.5 text-left transition-colors hover:bg-muted/50',
            'focus-visible:ring-[3px] focus-visible:ring-ring/50 focus-visible:outline-none',
            open && 'rounded-b-none',
          )}
        >
          <ChevronDown className={cn('size-4 shrink-0 text-muted-foreground transition-transform', !open && '-rotate-90')} aria-hidden />
          <span className="shrink-0 text-[15px] font-semibold">{label}</span>
          {summary && !open && <span className="ml-auto min-w-0 truncate text-right text-sm text-muted-foreground">{summary}</span>}
        </button>
      </h2>
      {(open || keepMounted) && (
        <div id={bodyId} hidden={!open} className="border-t p-4 max-md:p-3">
          <CrudSectionContext.Provider value>{children}</CrudSectionContext.Provider>
        </div>
      )}
    </Card>
  )
}
