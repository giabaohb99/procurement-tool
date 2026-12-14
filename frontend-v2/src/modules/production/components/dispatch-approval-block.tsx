import { Ban, BadgeCheck, Check, Send, Undo2, UserCog } from 'lucide-react'
import { useState } from 'react'

import { usePermission } from '@/core/authorization/use-permission'
import { PRODUCTION_DISPATCH_STATUS_CODE as PD } from '@/shared/constants/statuses'
import { BlockSectionHeader } from '@/shared/ui/block-section-header'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import { ReasonConfirmDialog } from '@/shared/ui/reason-confirm-dialog'
import { cn } from '@/shared/utils/cn'
import { formatDateTime } from '@/shared/utils/format-date'
import { productionOrderApi } from '../api/production-order-api'
import { useCoordinationAction } from '../hooks/use-coordination-action'
import type { ProductionOrder } from '../types/production-order'
import { deriveDispatchActions, isApprovingOnBehalf } from '../utils/dispatch-actions'
import { CoordinationInfo } from './coordination-info'
import { DispatchAssignDialog } from './dispatch-assign-dialog'

type ReasonKind = 'return' | 'reject' | 'resubmit'

/** Câu đứng đầu thanh duyệt theo bước đang chờ. */
function describeStep(order: ProductionOrder): string {
  switch (order.dispatch_status) {
    case PD.PENDING_APPROVAL:
      return 'Chờ Trưởng bộ phận sản xuất duyệt và giao chuyên viên điều phối.'
    case PD.RETURNED:
      return 'Đơn đang trả về Kinh doanh chỉnh sửa.'
    default:
      return ''
  }
}

function joinWho(name: string, at: string | null): string {
  if (!name) return ''
  const when = formatDateTime(at)
  return when ? `${name} · ${when}` : name
}

/**
 * Khối *Thông tin phê duyệt* của đơn sản xuất (sổ `/ui` C-03 khối 2, tiêu đề theo C-09) cùng thanh duyệt điều phối (C-06) — luồng
 * MỘT vòng (11/12/2026): đơn chờ Trưởng bộ phận sản xuất duyệt; Duyệt mở popup giao chuyên viên điều phối từng dòng (máy chủ đã tự
 * gán theo bảng phân công), Admin sản xuất duyệt thay được; Yêu cầu chỉnh sửa trả về Kinh doanh; Hủy bỏ = từ chối sản xuất. Đơn trả
 * về thì Kinh doanh Gửi lại; đã duyệt thì người duyệt đổi được chuyên viên. Hai nút cần lý do bắt buộc ghi chú.
 */
export function DispatchApprovalBlock({ order }: { order: ProductionOrder }) {
  const { can } = usePermission()
  const { run, busy } = useCoordinationAction()
  const [reasonKind, setReasonKind] = useState<ReasonKind | null>(null)
  const [assignMode, setAssignMode] = useState<'approve' | 'reassign' | null>(null)

  const rights = {
    canDispatchWrite: can('production_dispatch', 'write'),
    canDispatchApprove: can('production_dispatch', 'approve'),
  }
  const actions = deriveDispatchActions({
    dispatchStatus: order.dispatch_status,
    confirmStatus: order.confirm_status,
    productionStatus: order.production_status,
    canSalesWrite: can('sales_order', 'write'),
    ...rights,
  })
  const onBehalf = isApprovingOnBehalf(rights)
  const has = (action: (typeof actions)[number]) => actions.includes(action)
  const stepText = describeStep(order)

  const reasonDialog: Record<ReasonKind, { title: string; description: string; label: string; confirm: string }> = {
    return: {
      title: 'Yêu cầu chỉnh sửa',
      description: 'Đơn trả về Kinh doanh; lý do hiện trên đơn CRM để Kinh doanh sửa rồi gửi lại.',
      label: 'Lý do yêu cầu chỉnh sửa',
      confirm: 'Yêu cầu chỉnh sửa',
    },
    reject: {
      title: 'Hủy bỏ đơn sản xuất',
      description: 'Từ chối sản xuất đơn này; lý do hiện trên đơn CRM cho Kinh doanh đọc. Không hoàn tác được.',
      label: 'Lý do hủy bỏ',
      confirm: 'Hủy bỏ',
    },
    resubmit: {
      title: 'Gửi lại đơn cho sản xuất duyệt',
      description: order.return_reason
        ? `Sản xuất yêu cầu chỉnh sửa: ${order.return_reason}`
        : 'Gửi lại đơn đã chỉnh sửa cho Trưởng bộ phận sản xuất duyệt.',
      label: 'Trả lời của Kinh doanh',
      confirm: 'Gửi lại',
    },
  }

  const confirmReason = (kind: ReasonKind, text: string) => {
    const call =
      kind === 'return'
        ? () => productionOrderApi.returnForEdit(order.id, text)
        : kind === 'reject'
          ? () => productionOrderApi.rejectInDispatch(order.id, text)
          : () => productionOrderApi.resubmit(order.id, text)
    const done =
      kind === 'return'
        ? 'Đã trả đơn về Kinh doanh chỉnh sửa'
        : kind === 'reject'
          ? 'Đã hủy bỏ đơn sản xuất'
          : 'Đã gửi lại đơn cho sản xuất duyệt'
    void run(call, done).then((saved) => {
      if (saved) setReasonKind(null)
    })
  }

  const approver = joinWho(order.manager_approved_by_name, order.manager_approved_at)
  const coordinators = order.coordinator_names ?? []
  return (
    <Card className="gap-4 p-5 pb-4">
      <BlockSectionHeader icon={BadgeCheck} title="Thông tin phê duyệt" />
      <div className="grid gap-4 sm:grid-cols-2">
        <CoordinationInfo label="Người duyệt">
          {approver && (
            <>
              {approver}
              {order.approved_on_behalf && <span className="text-muted-foreground"> (Admin SX duyệt thay)</span>}
            </>
          )}
        </CoordinationInfo>
        <CoordinationInfo label="Ghi chú duyệt" multiline={Boolean(order.manager_note)}>
          {order.manager_note}
        </CoordinationInfo>
        <CoordinationInfo label="Chuyên viên điều phối" className="sm:col-span-2">
          {coordinators.join(', ')}
        </CoordinationInfo>
        {order.return_reason && (
          <CoordinationInfo label="Yêu cầu chỉnh sửa gần nhất" className="sm:col-span-2" multiline>
            {[joinWho(order.returned_by_name, order.returned_at), order.return_reason].filter(Boolean).join('\n')}
          </CoordinationInfo>
        )}
        {order.resubmit_note && (
          <CoordinationInfo label="Kinh doanh trả lời khi gửi lại" className="sm:col-span-2" multiline>
            {order.resubmit_note}
          </CoordinationInfo>
        )}
        <CoordinationInfo label="Đủ điều kiện gửi đơn NCC">
          {order.eligible_to_send ? (
            <span className="text-success">Có</span>
          ) : (
            <span className="text-muted-foreground">Chưa</span>
          )}
        </CoordinationInfo>
      </div>

      {actions.length > 0 && (
        <div
          className={cn(
            'flex flex-wrap items-center gap-3',
            stepText ? 'justify-between rounded-md border border-warning/30 bg-warning/5 px-3 py-2' : 'justify-end border-t pt-3',
          )}
        >
          {stepText && <p className="min-w-0 text-sm">{stepText}</p>}
          <div className="flex flex-wrap items-center gap-2">
            {has('approve') && (
              <Button type="button" size="sm" disabled={busy} onClick={() => setAssignMode('approve')}>
                <Check />
                {onBehalf ? 'Duyệt thay TBP sản xuất' : 'Duyệt'}
              </Button>
            )}
            {has('resubmit') && (
              <Button type="button" size="sm" disabled={busy} onClick={() => setReasonKind('resubmit')}>
                <Send />
                Gửi lại
              </Button>
            )}
            {has('return') && (
              <Button type="button" size="sm" variant="outline" disabled={busy} onClick={() => setReasonKind('return')}>
                <Undo2 />
                Yêu cầu chỉnh sửa
              </Button>
            )}
            {has('reject') && (
              <Button type="button" size="sm" variant="destructive" disabled={busy} onClick={() => setReasonKind('reject')}>
                <Ban />
                Hủy bỏ
              </Button>
            )}
            {has('reassign') && (
              <Button type="button" size="sm" variant="outline" disabled={busy} onClick={() => setAssignMode('reassign')}>
                <UserCog />
                Đổi chuyên viên điều phối
              </Button>
            )}
          </div>
        </div>
      )}

      {reasonKind && (
        <ReasonConfirmDialog
          open
          onOpenChange={(open) => !open && setReasonKind(null)}
          title={reasonDialog[reasonKind].title}
          description={reasonDialog[reasonKind].description}
          label={reasonDialog[reasonKind].label}
          placeholder={reasonKind === 'resubmit' ? 'Tùy chọn — đã sửa gì' : undefined}
          confirmText={reasonDialog[reasonKind].confirm}
          destructive={reasonKind === 'reject'}
          optional={reasonKind === 'resubmit'}
          maxLength={500}
          pending={busy}
          onConfirm={(text) => confirmReason(reasonKind, text)}
        />
      )}
      {assignMode && (
        <DispatchAssignDialog order={order} mode={assignMode} onBehalf={onBehalf} onClose={() => setAssignMode(null)} />
      )}
    </Card>
  )
}
