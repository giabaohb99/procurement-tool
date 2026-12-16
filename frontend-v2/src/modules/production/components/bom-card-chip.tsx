import type { LucideIcon } from 'lucide-react'
import type { ReactNode } from 'react'

import { cn } from '@/shared/utils/cn'

interface BomCardChipProps {
  icon?: LucideIcon
  /** Nhãn nhỏ đứng trước giá trị (vd "Lượng"); bỏ trống thì chip chỉ có giá trị. */
  label?: string
  /** Màu nhấn: `warn` cho cảnh báo (amber), mặc định là chip trung tính. */
  tone?: 'plain' | 'warn'
  children: ReactNode
}

/** Chip nhỏ của thẻ định mức ở khổ điện thoại: biểu tượng + một cụm chữ, không xuống dòng giữa chừng, tương phản đủ đọc. */
export function BomCardChip({ icon: Icon, label, tone = 'plain', children }: BomCardChipProps) {
  return (
    <span
      className={cn(
        'inline-flex max-w-full items-center gap-1 rounded-md px-1.5 py-0.5 text-xs font-medium',
        tone === 'warn' ? 'bg-amber-100 text-amber-900 dark:bg-amber-500/15 dark:text-amber-300' : 'bg-muted text-foreground/80',
      )}
    >
      {Icon && <Icon className="size-3.5 shrink-0" aria-hidden />}
      {label && <span className="font-normal opacity-75">{label}</span>}
      <span className="min-w-0 break-words [overflow-wrap:anywhere]">{children}</span>
    </span>
  )
}
