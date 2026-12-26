import { formatDate } from '@/shared/utils/format-date'
import type { ProductionRequestListItem } from '../types/production-request'
import { BlockedBadges, RequestStatusBadge } from './request-status-badge'

/** Một yêu cầu ở khổ điện thoại, thay cho hàng của bảng. */
export function RequestListCard({ request }: { request: ProductionRequestListItem }) {
  return (
    <div className="space-y-1.5 text-sm">
      <div className="flex items-start justify-between gap-2">
        <span className="font-semibold">{request.code}</span>
        <RequestStatusBadge status={request.status} label={request.status_label} />
      </div>
      <p>
        {[request.company_name, request.brand_name].filter(Boolean).join(' · ')}
      </p>
      <p>{request.product_codes.join(', ')}</p>
      <p className="text-xs text-muted-foreground">
        {formatDate(request.request_date)} · {request.requester_name}
        {request.received_pct !== null && ` · Đã nhận về ${request.received_pct}%`}
      </p>
      <BlockedBadges statuses={request.blocked_statuses} />
    </div>
  )
}
