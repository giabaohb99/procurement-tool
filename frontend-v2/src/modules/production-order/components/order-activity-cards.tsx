import { useState } from 'react'

import { Badge } from '@/shared/ui/badge'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import { orderMockAuditEntries } from '../api/production-order-api'
import { APPROVAL_STATE } from '../config/order-status'
import { useDeptMutations, useOrderBranches } from '../hooks/use-production-orders'
import type { OrderApprovalBranch, ProductionOrderDetail } from '../types/production-order'
import { ApprovalBranchesGrid } from './approval-branches-grid'
import { DeptInfoDialog } from './dept-info-dialog'
import { fieldError } from './order-action-dialogs'
import { ReasonDialog } from './reason-dialog'
import { SharedApprovalCard, type MockApprovalEvent } from './shared-approval-card'
import { SharedAttachmentsCard } from './shared-attachments-card'
import { SharedAuditCard } from './shared-audit-card'
import { SharedCommentsCard } from './shared-comments-card'

/** Tên loại chứng từ ở các khối dùng chung của ERP (duyệt, tệp, trao đổi, nhật ký). */
export const ORDER_ENTITY = 'production_order'

/** Huy hiệu tình trạng duyệt cả đơn ở đầu lưới: chữ n/7 ghép từ approval_done và approval_total. */
export function approvalStateBadge(order: Pick<ProductionOrderDetail, 'approval_state' | 'approval_done' | 'approval_total'>) {
  const { approval_state: state, approval_done: done, approval_total: total } = order
  if (state === APPROVAL_STATE.APPROVED) return { label: `Đủ duyệt ${done}/${total}`, tone: TONE_CLASS.done }
  if (state === APPROVAL_STATE.IN_REVIEW) return { label: `Đang duyệt ${done}/${total}`, tone: TONE_CLASS.pending }
  if (state === APPROVAL_STATE.RETURNED) return { label: 'Bị trả lại', tone: TONE_CLASS.returned }
  if (state === APPROVAL_STATE.REJECTED) return { label: 'Bị từ chối', tone: TONE_CLASS.danger }
  return { label: 'Chưa gửi duyệt', tone: TONE_CLASS.neutral }
}

/** Huy hiệu tình trạng duyệt ở đầu thẻ Lịch sử phê duyệt, cạnh tiêu đề như bản mẫu. */
function ApprovalStateBadge({ order }: { order: ProductionOrderDetail }) {
  const badge = approvalStateBadge(order)
  return (
    <Badge variant="outline" className={cn('border-transparent font-medium', badge.tone)}>
      {badge.label}
    </Badge>
  )
}

/** Mốc duyệt của dữ liệu mẫu, dựng từ các nhánh vì kho mẫu không giữ dòng thời gian duyệt. */
function mockEvents(branches: OrderApprovalBranch[] | null | undefined): MockApprovalEvent[] {
  return (branches ?? [])
    .filter((branch) => branch.state >= 3 && branch.state <= 5)
    .map((branch) => ({
      at: branch.at,
      by_name: branch.by_name,
      text: `${branch.dept_name}: ${branch.state === 3 ? 'đã duyệt' : branch.state === 4 ? 'trả lại' : 'từ chối'}`,
      tone: branch.state === 3 ? 'ok' : 'bad',
      note: branch.comment || undefined,
    }))
}

const DECIDE_TEXT = {
  return: { title: 'Trả lại đơn', confirm: 'Trả lại', description: 'Đơn về người lập để sửa rồi gửi duyệt lại.' },
  reject: { title: 'Từ chối đơn', confirm: 'Từ chối', description: 'Từ chối cả đơn; đơn về người lập.' },
} as const

function BranchesSection({ order }: { order: ProductionOrderDetail }) {
  const { data: branches } = useOrderBranches(order.id)
  const { decide } = useDeptMutations(order.id)
  const [info, setInfo] = useState<{ code: string; approving: boolean } | null>(null)
  const [deciding, setDeciding] = useState<{ code: string; kind: 'return' | 'reject' } | null>(null)
  const [reasonError, setReasonError] = useState('')
  const decideText = deciding ? DECIDE_TEXT[deciding.kind] : null
  return (
    <div className="space-y-2">
      {branches && branches.length > 0 && (
        <ApprovalBranchesGrid
          title="Bảy bộ phận"
          hint="Chặng 1 Pháp lý; chặng 2 sáu bộ phận nhận việc cùng lúc. Mỗi bộ phận là một người đích danh hoặc một nhóm, ai trong nhóm ký cũng xong. Phần mỗi bộ phận ghi cho đơn mở ở dòng chữ xanh dưới từng ô."
          branches={branches.map((branch) => ({ ...branch, key: branch.dept_code, name: branch.dept_name }))}
          onOpenInfo={(code, approving) => setInfo({ code, approving })}
          onDecide={(code, kind) => setDeciding({ code, kind })}
        />
      )}
      <DeptInfoDialog
        orderId={order.id}
        orderCode={order.code}
        deptCode={info?.code ?? null}
        approving={info?.approving ?? false}
        onClose={() => setInfo(null)}
      />
      <ReasonDialog
        open={deciding !== null}
        onOpenChange={(open) => {
          if (!open) {
            setDeciding(null)
            setReasonError('')
          }
        }}
        title={decideText?.title ?? ''}
        description={decideText?.description}
        confirmText={decideText?.confirm ?? ''}
        cancelText="Bỏ qua"
        destructive={deciding?.kind === 'reject'}
        pending={decide.isPending}
        error={reasonError}
        onConfirm={(reason) => {
          if (!deciding) return
          decide.mutate(
            { code: deciding.code, kind: deciding.kind, reason },
            {
              onSuccess: () => setDeciding(null),
              onError: (error) => setReasonError(fieldError(error, 'reason')),
            },
          )
        }}
      />
    </div>
  )
}

/** Thẻ 3, 7, 8, 9 của chi tiết đơn: Lịch sử phê duyệt (kèm lưới bảy bộ phận), Tệp, Trao đổi, Lịch sử thao tác. */
export function OrderApprovalCard({ order }: { order: ProductionOrderDetail }) {
  const { data: branches } = useOrderBranches(order.id)
  return (
    <SharedApprovalCard
      entity={ORDER_ENTITY}
      entityId={order.id}
      area="order"
      badge={<ApprovalStateBadge order={order} />}
      mockEvents={mockEvents(branches)}
      extra={<BranchesSection order={order} />}
    />
  )
}

export function OrderTrailingCards({ order }: { order: ProductionOrderDetail }) {
  const target = { entity: ORDER_ENTITY, entityId: order.id, area: 'order' } as const
  return (
    <>
      <SharedAttachmentsCard {...target} canManage={Boolean(order.actions.can_upload)} />
      <SharedCommentsCard {...target} />
      <SharedAuditCard {...target} mockEntries={orderMockAuditEntries(order.id)} />
    </>
  )
}
