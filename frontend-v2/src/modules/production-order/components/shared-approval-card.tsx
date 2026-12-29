import { useQueryClient } from '@tanstack/react-query'
import { AlertTriangle, CheckCircle2, CircleDot, Clock, ShieldCheck, Undo2, XCircle, type LucideIcon } from 'lucide-react'
import { useState, type ReactNode } from 'react'

import { useAuthStore } from '@/core/auth/auth-store'
import { ApprovalTrailCard } from '@/modules/approval/components/approval-trail-card'
import { useApprovalAction, useApprovalTrail, useEntityApproval } from '@/modules/approval/hooks/use-approvals'
import { queryKeys } from '@/shared/constants/query-keys'
import { Button } from '@/shared/ui/button'
import { formatDate } from '@/shared/utils/format-date'
import { cn } from '@/shared/utils/cn'

import { isMock } from '../api/data-source'
import { canWithdrawApproval, isApprovalBlocked } from '../utils/approval-withdraw'
import { CardBodySkeleton, CardEmpty, LazyCard } from './lazy-card'
import { ReasonDialog } from './reason-dialog'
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
  /** Nút *Rút lại* đã nằm ở đầu trang (Yêu cầu sản xuất, plan điều 71): thẻ không vẽ dải Rút lại nữa, vẫn báo phiên kẹt. */
  withdrawInHeader?: boolean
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
  withdrawInHeader = false,
}: SharedApprovalCardProps) {
  if (!isMock(area)) {
    return (
      <RealApproval
        entity={entity}
        entityId={entityId}
        extra={extra}
        badge={badge}
        showUpcoming={showUpcoming}
        withdrawInHeader={withdrawInHeader}
      />
    )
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
  withdrawInHeader,
}: {
  entity: string
  entityId: number
  extra?: ReactNode
  badge?: ReactNode
  showUpcoming: boolean
  withdrawInHeader: boolean
}) {
  const { data, isLoading } = useEntityApproval(entity, entityId)
  //  Cùng khóa query với `ApprovalTrailCard` bên dưới nên không thêm lượt gọi.
  const { data: trail } = useApprovalTrail(data?.id ?? undefined)
  const employeeId = useAuthStore((state) => state.user?.employee_id)
  const blocked = isApprovalBlocked(trail)
  const canWithdraw = !withdrawInHeader && canWithdrawApproval(trail, employeeId)
  if (data?.id) {
    const notice =
      blocked || canWithdraw ? (
        <WithdrawStrip instanceId={data.id} entity={entity} blocked={blocked} canWithdraw={canWithdraw} />
      ) : null
    if (!extra && !notice) return <ApprovalTrailCard instanceId={data.id} showUpcoming={showUpcoming} />
    const timeline = (
      <ApprovalTrailCard
        instanceId={data.id}
        showUpcoming={showUpcoming}
        hidePrint
        className="border-0 shadow-none [&>[data-slot=card-header]]:hidden"
      />
    )
    //  Có phần vẽ thêm (lưới bảy bộ phận plan 6.4, dải Rút lại plan 54): đặt cả hai trong MỘT thẻ, dòng thời gian bỏ khung
    //  và đầu thẻ riêng.
    return (
      <LazyCard title="Lịch sử phê duyệt" icon={ShieldCheck} actions={badge}>
        {() => (
          <div className="space-y-3">
            {notice}
            {extra}
            {extra ? (
              //  Người và ngày duyệt đã có ở bảy ô nên diễn biến gập lại, bấm mới mở (plan điều 66).
              <details className="group">
                <summary className="cursor-pointer text-sm font-medium text-primary">Diễn biến duyệt</summary>
                {timeline}
              </details>
            ) : (
              timeline
            )}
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

/**
 * Dải trên thẻ duyệt (plan điều 54). Phiên kẹt vì không tìm được người duyệt thì ghi rõ *Chưa có người duyệt* kèm gợi ý,
 * không để người dùng tưởng đang chờ. Người gửi duyệt, khi chưa ai duyệt, có nút *Rút lại*: hỏi xác nhận rồi gọi
 * `POST /api/approvals/{id}/withdraw` (máy chủ bắt buộc lý do); cầu nối máy chủ đưa chứng từ về nháp. Rút xong làm mới chứng từ và thẻ duyệt.
 */
function WithdrawStrip({
  instanceId,
  entity,
  blocked,
  canWithdraw,
}: {
  instanceId: number
  entity: string
  blocked: boolean
  canWithdraw: boolean
}) {
  const [open, setOpen] = useState(false)
  const queryClient = useQueryClient()
  const action = useApprovalAction(instanceId, entity)
  const isOrder = entity === 'production_order'

  const withdraw = (reason: string) => {
    if (action.isPending) return
    action.mutate(
      { kind: 'withdraw', text: reason },
      {
        onSuccess: () => {
          setOpen(false)
          //  Hai loại chứng từ này chưa có trong bảng họ query của hệ duyệt: tự làm mới cả họ (chi tiết, danh sách, Chờ lên đơn).
          void queryClient.invalidateQueries({ queryKey: queryKeys.productionOrder.all })
          void queryClient.invalidateQueries({ queryKey: queryKeys.productionRequest.all })
        },
      },
    )
  }

  return (
    <>
      {blocked && (
        <div
          role="status"
          className="flex gap-2 rounded-md border border-amber-300 bg-amber-50 px-3 py-2 text-sm text-amber-900 dark:bg-amber-950 dark:text-amber-200"
        >
          <AlertTriangle className="mt-0.5 size-4 shrink-0" />
          <div>
            <p className="font-semibold">Chưa có người duyệt</p>
            <p>
              Máy không tìm được người duyệt cho bước tới (ví dụ phòng chưa có trưởng phòng), nên phiên không tự chạy tiếp.
              {canWithdraw
                ? ' Bấm Rút lại để đưa về nháp rồi gửi lại khi đã có người duyệt, hoặc nhờ quản trị gán người duyệt.'
                : ' Người gửi duyệt rút lại được, hoặc nhờ quản trị gán người duyệt.'}
            </p>
          </div>
        </div>
      )}
      {canWithdraw && (
        <div className="flex flex-wrap items-center gap-2 text-sm">
          <span className="text-muted-foreground">Bạn đã gửi duyệt và chưa ai duyệt, có thể rút lại để sửa.</span>
          <Button type="button" size="sm" variant="outline" className="ml-auto" onClick={() => setOpen(true)}>
            <Undo2 className="size-4" />
            Rút lại
          </Button>
        </div>
      )}
      <ReasonDialog
        open={open}
        onOpenChange={setOpen}
        title="Rút lại phiên duyệt"
        description={`${isOrder ? 'Đơn' : 'Yêu cầu'} về nháp, người duyệt không còn thấy việc này. Sửa xong bấm Gửi duyệt để gửi lại.`}
        label="Lý do rút"
        confirmText="Rút lại"
        pending={action.isPending}
        onConfirm={withdraw}
      />
    </>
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
