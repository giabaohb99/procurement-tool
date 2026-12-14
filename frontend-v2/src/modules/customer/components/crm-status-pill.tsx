import { TONE_CLASS, type StatusTone } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'

interface CrmStatusPillProps {
  tone: StatusTone
  label: string
  className?: string
}

/** Viên trạng thái của đơn hàng CRM (tình trạng đơn, xác nhận SX, tình trạng SX) — màu theo bảng tông dùng chung. */
export function CrmStatusPill({ tone, label, className }: CrmStatusPillProps) {
  if (!label) return null
  return (
    <span
      className={cn(
        'inline-flex w-fit shrink-0 items-center rounded-full px-2 py-0.5 text-xs font-medium whitespace-nowrap',
        TONE_CLASS[tone],
        className,
      )}
    >
      {label}
    </span>
  )
}
