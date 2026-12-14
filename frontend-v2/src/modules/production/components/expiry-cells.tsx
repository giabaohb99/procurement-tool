import { Factory } from 'lucide-react'

import { Badge } from '@/shared/ui/badge'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import { contractExpiryBadge, daysLeftClass, daysText, stateDaysClass, type ExpiryBadge } from '../utils/expiry-display'
import type { Contract } from '../types/contract'

/**
 * Ô *Còn lại*: `còn 58 ngày` / `hết hạn hôm nay` / `đã quá 13 ngày`; không có ngày thì để trống. Có `state` (mã tình trạng máy chủ)
 * thì tô theo mã đó, khỏi tự đặt ngưỡng ở giao diện.
 */
export function DaysLeftCell({
  days,
  warnDays,
  state,
}: {
  days: number | null | undefined
  warnDays?: number
  state?: number | null
}) {
  const text = daysText(days)
  if (!text) return null
  const tone = state === undefined ? daysLeftClass(days, warnDays) : stateDaysClass(days, state)
  return <span className={cn('tabular-nums', tone)}>{text}</span>
}

export function ToneBadge({ badge }: { badge: ExpiryBadge }) {
  return (
    <Badge variant="secondary" className={cn('border-0', TONE_CLASS[badge.tone])}>
      {badge.label}
    </Badge>
  )
}

/** Ô *Hiệu lực* của hợp đồng: gia công theo ngưỡng gia công, thường theo mốc 30 (xem `contractExpiryBadge`). */
export function ContractExpiryCell({ contract }: { contract: Contract }) {
  const badge = contractExpiryBadge(contract)
  if (!badge) return <span className="text-xs text-muted-foreground">Không thời hạn</span>
  return <ToneBadge badge={badge} />
}

/** Chip *Gia công* cạnh số hợp đồng gia công. */
export function ProcessingChip() {
  return (
    <Badge variant="outline" className="gap-1 border-teal-500/50 px-1.5 text-[11px] text-teal-700 dark:text-teal-300">
      <Factory className="size-3" />
      Gia công
    </Badge>
  )
}
