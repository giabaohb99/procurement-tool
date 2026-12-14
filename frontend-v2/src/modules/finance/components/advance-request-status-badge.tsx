import { ADVANCE_STATUS_CODE } from '@/shared/constants/statuses'
import { Badge } from '@/shared/ui/badge'
import { TONE_CLASS, type StatusTone } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'

/** Màu theo dòng đời: nháp xám, chờ duyệt hổ phách, đã duyệt xanh dương, đã thanh toán xanh lá. */
const STATUS_TONE: Record<number, StatusTone> = {
  [ADVANCE_STATUS_CODE.DRAFT]: 'neutral',
  [ADVANCE_STATUS_CODE.SUBMITTED]: 'pending',
  [ADVANCE_STATUS_CODE.APPROVED]: 'progress',
  [ADVANCE_STATUS_CODE.PAID]: 'done',
}

export function AdvanceRequestStatusBadge({ status, label }: { status: number; label: string }) {
  if (!status) return <span className="text-muted-foreground">—</span>
  return (
    <Badge variant="secondary" className={cn('border-0', TONE_CLASS[STATUS_TONE[status] ?? 'neutral'])}>
      {label || status}
    </Badge>
  )
}
