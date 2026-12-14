import { useState } from 'react'

import { OUTSOURCE_ORDER_STATUS_CODE as S } from '@/shared/constants/statuses'
import { Checkbox } from '@/shared/ui/checkbox'
import { Label } from '@/shared/ui/label'
import { Textarea } from '@/shared/ui/textarea'
import { outsourceOrderApi } from '../api/outsource-order-api'
import { useCoordinationAction } from '../hooks/use-coordination-action'
import type { OutsourceOrder } from '../types/outsource-order'
import { CoordinationDialog } from './coordination-dialog'
import { CoordinationField } from './coordination-field'

/**
 * Hủy lệnh gia công (QT04 phần B): lý do bắt buộc. Lệnh đã gửi NCC chỉ hủy được khi NCC chấp nhận hủy — ô tick chỉ hiện ở ca
 * đó; NCC không chấp nhận thì giữ lệnh, chờ Kinh doanh quyết nhận hàng hay chuyển sự cố (máy chủ trả 409).
 */
export function OutsourceCancelDialog({ order, onClose }: { order: OutsourceOrder; onClose: () => void }) {
  const { run, busy } = useCoordinationAction()
  const [reason, setReason] = useState('')
  const [accepted, setAccepted] = useState(false)
  const sent = order.status !== S.NOT_SENT

  const submit = async () => {
    const saved = await run(() => outsourceOrderApi.cancel(order.id, reason.trim(), accepted), `Đã hủy lệnh ${order.code}`)
    if (saved) onClose()
  }

  return (
    <CoordinationDialog
      open
      onOpenChange={(open) => !open && onClose()}
      title="Hủy lệnh gia công"
      description={
        sent
          ? 'Lệnh đã gửi NCC: chỉ hủy khi NCC chấp nhận hủy. NCC đã báo có hàng thì không hủy cả lệnh được.'
          : 'Lệnh chưa gửi NCC nên hủy thẳng. Số đã lập lệnh của đơn sản xuất được trả lại.'
      }
      dirty={!!reason}
      pending={busy}
      destructive
      confirmText="Hủy lệnh"
      confirmDisabled={!reason.trim() || (sent && !accepted)}
      onConfirm={() => void submit()}
    >
      <CoordinationField label="Lý do hủy" htmlFor="ocd-reason" required>
        <Textarea id="ocd-reason" rows={3} maxLength={500} value={reason} onChange={(e) => setReason(e.target.value)} />
      </CoordinationField>
      {sent && (
        <div className="flex items-center gap-2">
          <Checkbox id="ocd-accepted" checked={accepted} onCheckedChange={(v) => setAccepted(v === true)} />
          <Label htmlFor="ocd-accepted" className="font-normal">
            NCC đã chấp nhận hủy
          </Label>
        </div>
      )}
    </CoordinationDialog>
  )
}
