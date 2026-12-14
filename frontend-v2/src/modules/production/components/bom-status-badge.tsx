import { Badge } from '@/shared/ui/badge'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import { bomStatusTone } from '../utils/bom-explode-rows'

/** Nhãn trạng thái bản định mức; nhãn chữ do backend trả, màu theo MÃ trạng thái. */
export function BomStatusBadge({ status, label }: { status: number; label: string }) {
  return (
    <Badge variant="outline" className={cn('border-transparent', TONE_CLASS[bomStatusTone(status)])}>
      {label}
    </Badge>
  )
}
