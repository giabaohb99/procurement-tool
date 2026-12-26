import { formatDate } from '@/shared/utils/format-date'
import type { LegalRecordListItem } from '../types/legal'
import { describeScopes, partyNameOf } from '../utils/legal-record-summary'
import { CardShell } from './legal-list-cards'
import { ExpiryStateBadge, LegalActiveBadge, LegalBizStatusBadge } from './legal-state-badge'

/** Một HỒ SƠ ở khổ điện thoại (duoc-CR-915): tên và tình trạng hạn, các bên, phạm vi, rồi hiện trạng, ngày hết hạn và số mã. */
export function LegalRecordListCard({ item }: { item: LegalRecordListItem }) {
  return (
    <CardShell title={item.legal_name} badge={<ExpiryStateBadge state={item.state} label={item.state_label} />}>
      {item.parties.length > 0 && <p className="line-clamp-2 text-[13px] leading-snug text-muted-foreground">{item.parties.map(partyNameOf).join(' · ')}</p>}
      <p className="line-clamp-2 text-xs text-muted-foreground">{describeScopes(item.scopes).join(' · ')}</p>
      <div className="flex flex-wrap items-center gap-x-2 gap-y-1 text-xs text-muted-foreground">
        <span>Hồ sơ số {item.record_no}</span>
        <LegalBizStatusBadge status={item.biz_status} label={item.biz_status_label} />
        {!item.is_active && <LegalActiveBadge active={false} />}
        {item.nearest_valid_to && <span className="tabular-nums">Hết hạn {formatDate(item.nearest_valid_to)}</span>}
        {item.product_count > 0 && <span>{item.product_count} mã</span>}
      </div>
    </CardShell>
  )
}
