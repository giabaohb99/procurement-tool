import { TONE_CLASS, type StatusTone } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'

interface CoordinationStatusPillProps {
  label: string
  tone: StatusTone
  className?: string
}

/** Viên trạng thái nền nhạt chữ đậm của chuỗi điều phối sản xuất — màu theo bảng tông dùng chung. Nhãn rỗng thì không vẽ. */
export function CoordinationStatusPill({ label, tone, className }: CoordinationStatusPillProps) {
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
