import { CircleAlert, CircleCheck, Info, TriangleAlert, type LucideIcon } from 'lucide-react'
import type { ReactNode } from 'react'

import { cn } from '@/shared/utils/cn'

const TONE = {
  info: { icon: Info, className: 'border-sky-300 bg-sky-50 text-sky-900 dark:border-sky-800 dark:bg-sky-950/40 dark:text-sky-200' },
  success: { icon: CircleCheck, className: 'border-emerald-300 bg-emerald-50 text-emerald-900 dark:border-emerald-800 dark:bg-emerald-950/40 dark:text-emerald-200' },
  warning: { icon: TriangleAlert, className: 'border-amber-300 bg-amber-50 text-amber-900 dark:border-amber-700 dark:bg-amber-950/40 dark:text-amber-200' },
  danger: { icon: CircleAlert, className: 'border-red-300 bg-red-50 text-red-900 dark:border-red-800 dark:bg-red-950/40 dark:text-red-200' },
} as const

interface NoticeProps {
  tone?: keyof typeof TONE
  /** Icon riêng của việc (ổ khóa, đồng hồ); không truyền thì theo tông. */
  icon?: LucideIcon
  role?: 'note' | 'status' | 'alert'
  /** Nút ở mép phải, ví dụ *Tải lại*. */
  action?: ReactNode
  className?: string
  children: ReactNode
}

/** Dải nhắc dùng chung của Yêu cầu và Đơn hàng sản xuất: một bo góc, một khoảng đệm, luôn có icon. */
export function Notice({ tone = 'info', icon, role, action, className, children }: NoticeProps) {
  const Icon = icon ?? TONE[tone].icon
  return (
    <div role={role} className={cn('flex items-start gap-2 rounded-md border px-3 py-2 text-sm', TONE[tone].className, className)}>
      <Icon className="mt-0.5 size-4 shrink-0" aria-hidden />
      <div className="min-w-0 flex-1">{children}</div>
      {action && <div className="shrink-0">{action}</div>}
    </div>
  )
}
