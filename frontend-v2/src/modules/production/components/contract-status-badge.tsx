import { Badge } from '@/shared/ui/badge'
import { TONE_CLASS, type StatusTone } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import type { Contract } from '../types/contract'

/** Màu theo trạng thái người dùng đặt tay (khác nhãn *Hiệu lực* tính từ ngày hết hạn). Mã lạ rơi về xám. */
const STATUS_TONE: Record<string, StatusTone> = { active: 'done', liquidated: 'progress' }

/** Nhãn trạng thái hợp đồng, nền nhạt cùng kiểu với nhãn hạn (duoc-CR-870). */
export function ContractStatusBadge({ contract }: { contract: Contract }) {
  if (!contract.status) return <span className="text-muted-foreground">—</span>
  return (
    <Badge variant="secondary" className={cn('border-0', TONE_CLASS[STATUS_TONE[contract.status] ?? 'neutral'])}>
      {contract.status_label || contract.status}
    </Badge>
  )
}
