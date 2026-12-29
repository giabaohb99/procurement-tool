import { Badge } from '@/shared/ui/badge'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import type { BomSummary } from '../types/bom'
import { getBomValidityState } from '../utils/bom-validity'

/** Nhãn *Quá hạn* / *Chưa tới ngày* đứng cạnh trạng thái; bản còn hạn hay không khai ngày thì không hiện gì. */
export function BomValidityBadge({ bom }: { bom: Pick<BomSummary, 'status' | 'valid_from' | 'valid_to'> }) {
  const state = getBomValidityState(bom)
  if (!state) return null
  return (
    <Badge variant="outline" className={cn('border-transparent', TONE_CLASS[state === 'expired' ? 'danger' : 'progress'])}>
      {state === 'expired' ? 'Quá hạn' : 'Chưa tới ngày'}
    </Badge>
  )
}
