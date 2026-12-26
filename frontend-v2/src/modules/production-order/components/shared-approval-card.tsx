import { CheckCircle2, CircleDot, Clock, ShieldCheck, XCircle, type LucideIcon } from 'lucide-react'
import type { ReactNode } from 'react'

import { ApprovalTrailCard } from '@/modules/approval/components/approval-trail-card'
import { useEntityApproval } from '@/modules/approval/hooks/use-approvals'
import { formatDate } from '@/shared/utils/format-date'
import { cn } from '@/shared/utils/cn'

import { isMock } from '../api/data-source'
import { CardBodySkeleton, CardEmpty, LazyCard } from './lazy-card'
import type { SharedCardTarget } from './shared-comments-card'

export interface MockApprovalEvent {
  at: string | null
  by_name: string
  text: string
  /** ok: đã duyệt; bad: trả lại / từ chối; wait: đang chờ; info: gửi duyệt, ghi chú. */
  tone: 'ok' | 'bad' | 'wait' | 'info'
  note?: string
}

const TONE: Record<MockApprovalEvent['tone'], { icon: LucideIcon; className: string }> = {
  ok: { icon: CheckCircle2, className: 'text-success' },
  bad: { icon: XCircle, className: 'text-destructive' },
  wait: { icon: Clock, className: 'text-warning' },
  info: { icon: CircleDot, className: 'text-muted-foreground' },
}

interface SharedApprovalCardProps extends SharedCardTarget {
  mockEvents?: MockApprovalEvent[]
  /** Phần vẽ trên dòng lịch sử, ví dụ lưới bảy bộ phận của đơn (M7). */
  extra?: ReactNode
  /** Huy hiệu ở đầu thẻ, cạnh tiêu đề (ví dụ *Đủ duyệt 7/7* của đơn). */
  badge?: ReactNode
  /** Hiện cả chặng chưa tới lượt khi phiên đang chạy (tốn thêm một lượt gọi). Yêu cầu bật; đơn bảy bộ phận đã có lưới nên để tắt. */
  showUpcoming?: boolean
}

/**
 * Thẻ *Lịch sử phê duyệt* dùng chung. Nối máy chủ: tìm phiên duyệt qua `GET /api/approvals/of/{entity}/{id}`
 * (hợp đồng mục 4) rồi vẽ `ApprovalTrailCard` của hệ; chưa gửi duyệt thì báo chưa có. Dữ liệu mẫu: trang tự đưa
 * các mốc vào `mockEvents`.
 */
export function SharedApprovalCard({
  entity,
  entityId,
  area,
  mockEvents = [],
  extra,
  badge,
  showUpcoming = false,
}: SharedApprovalCardProps) {
  if (!isMock(area)) {
    return <RealApproval entity={entity} entityId={entityId} extra={extra} badge={badge} showUpcoming={showUpcoming} />
  }
  return (
    <LazyCard title="Lịch sử phê duyệt" icon={ShieldCheck} actions={badge}>
      {() => (
        <div className="space-y-3">
          {extra}
          {mockEvents.length ? <EventList events={mockEvents} /> : <CardEmpty>Chưa gửi duyệt.</CardEmpty>}
        </div>
      )}
    </LazyCard>
  )
}

function RealApproval({
  entity,
  entityId,
  extra,
  badge,
  showUpcoming,
}: {
  entity: string
  entityId: number
  extra?: ReactNode
  badge?: ReactNode
  showUpcoming: boolean
}) {
  const { data, isLoading } = useEntityApproval(entity, entityId)
  if (data?.id) {
    if (!extra) return <ApprovalTrailCard instanceId={data.id} showUpcoming={showUpcoming} />
    //  Có phần vẽ thêm (lưới bảy bộ phận, plan 6.4): đặt cả hai trong MỘT thẻ, dòng thời gian bỏ khung và đầu thẻ riêng.
    return (
      <LazyCard title="Lịch sử phê duyệt" icon={ShieldCheck} actions={badge}>
        {() => (
          <div className="space-y-3">
            {extra}
            <ApprovalTrailCard
              instanceId={data.id}
              showUpcoming={showUpcoming}
              hidePrint
              className="border-0 shadow-none [&>[data-slot=card-header]]:hidden"
            />
          </div>
        )}
      </LazyCard>
    )
  }
  return (
    <LazyCard title="Lịch sử phê duyệt" icon={ShieldCheck} actions={badge}>
      {() => (isLoading ? <CardBodySkeleton rows={2} /> : <div className="space-y-3">{extra}<CardEmpty>Chưa gửi duyệt.</CardEmpty></div>)}
    </LazyCard>
  )
}

function EventList({ events }: { events: MockApprovalEvent[] }) {
  return (
    <ol className="space-y-2 text-sm">
      {events.map((event, i) => {
        const tone = TONE[event.tone]
        const Icon = tone.icon
        return (
          <li key={i} className="flex gap-2.5">
            <Icon className={cn('mt-0.5 size-4 shrink-0', tone.className)} />
            <div className="min-w-0 flex-1">
              <div>
                <span className="font-medium">{event.text}</span>
                {event.by_name && <span className="text-muted-foreground"> · {event.by_name}</span>}
                {event.at && <span className="text-muted-foreground"> · {formatDate(event.at)}</span>}
              </div>
              {event.note && <p className="text-muted-foreground">{event.note}</p>}
            </div>
          </li>
        )
      })}
    </ol>
  )
}
