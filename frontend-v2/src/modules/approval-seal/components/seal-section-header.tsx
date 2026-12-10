import type { ReactNode } from 'react'

import { cn } from '@/shared/utils/cn'

/**
 * Tiêu đề một KHỐI trong phiếu đóng dấu — kẻ ngang tràn mép thẻ `Card p-5`.
 *
 * Tách khỏi `seal-detail-body.tsx` (22/09/2026) vì thẻ Ghi chú dời sang cột phải
 * nhưng vẫn phải giống hệt các khối còn lại; chép lại khung thì hai nơi trôi khác
 * nhau ngay lần sửa đầu tiên.
 */
export function SealSectionHeader({
  icon: Icon,
  title,
  iconColor = 'text-primary',
  extra,
  bordered = true,
}: {
  icon: React.ElementType
  title: string
  iconColor?: string
  extra?: ReactNode
  /** Kẻ vạch dưới tiêu đề. Tắt khi thẻ đang GẬP (`SealCollapsibleCard`): còn mỗi tiêu đề thì vạch thừa. */
  bordered?: boolean
}) {
  return (
    <div
      className={cn(
        '-mx-5 -mt-1 flex items-center justify-between gap-3 px-5',
        bordered ? 'border-b border-border/50 pb-3' : '-mb-1',
      )}
    >
      <div className="flex min-w-0 items-center gap-2 font-semibold text-sm text-navy dark:text-foreground">
        <Icon className={cn('size-4.5 shrink-0', iconColor)} />
        <span>{title}</span>
      </div>
      {extra && <div className="flex shrink-0 items-center gap-2 text-xs text-muted-foreground">{extra}</div>}
    </div>
  )
}
