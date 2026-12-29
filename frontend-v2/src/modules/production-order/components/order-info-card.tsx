import { FileText } from 'lucide-react'
import { useState } from 'react'

import { FormCard } from '@/shared/ui/form-card'
import { Label } from '@/shared/ui/label'
import { Textarea } from '@/shared/ui/textarea'
import { cn } from '@/shared/utils/cn'
import { ORDER_NOTE_KEYS, ORDER_NOTE_LABEL, ORDER_NOTE_MAX, type OrderNoteKey } from '../config/order-notes'
import type { OrderDatesPatch, OrderHeaderPatch, ProductionOrderDetail } from '../types/production-order'
import { AutoSaveMark, FieldGroup, PlainField, SaveError } from './detail-fields'
import { fieldError } from './order-action-dialogs'
import { OrderDatesGroup } from './order-dates-group'
import { OrderOwnerField } from './order-draft-fields'
import { OrderFacts } from './order-facts'

interface OrderInfoCardProps {
  order: ProductionOrderDetail
  onPatch: (patch: OrderHeaderPatch) => Promise<unknown>
  onPatchDates: (patch: OrderDatesPatch) => Promise<unknown>
}

/**
 * Thẻ *Thông tin chung* của đơn đã gửi duyệt (plan điều 63, 72): ba ô chính là chữ thường, ba ngày mốc và ba ô ghi chú
 * sửa được, dưới cùng là các số chỉ xem. Trang lúc này không còn nút Lưu nên ô nào mở thì tự lưu khi rời ô và ghi rõ
 * *Tự lưu*. Đơn nháp dùng `OrderDraftInfoCard`. Mã, trạng thái, cảnh báo nằm ở đầu trang (`order-head.tsx`).
 */
export function OrderInfoCard({ order, onPatch, onPatchDates }: OrderInfoCardProps) {
  return (
    <FormCard title="Thông tin chung" icon={FileText}>
      <div className="space-y-5">
        <div className="grid gap-x-4 gap-y-3 sm:grid-cols-2 lg:grid-cols-3">
          <PlainField label="Công ty">{order.company_name}</PlainField>
          <PlainField label="Nơi gia công">{order.processor_name}</PlainField>
          {/*  Lỗi đã được hook báo; ô chọn theo số máy chủ nên tự trở về người cũ. */}
          <OrderOwnerField order={order} onChange={(owner_id) => void onPatch({ owner_id }).catch(() => undefined)} />
        </div>
        <OrderDatesGroup order={order} onPatchDates={onPatchDates} />
        <FieldGroup title="Ghi chú" className="lg:grid-cols-3">
          {ORDER_NOTE_KEYS.map((field) => (
            <TextField key={field} field={field} order={order} onPatch={onPatch} />
          ))}
        </FieldGroup>
        <OrderFacts
          lines={order.lines}
          processorName={order.processor_name}
          processorVat={order.processor_vat_rate}
          order={order}
        />
      </div>
    </FormCard>
  )
}

/**
 * Ô chữ lưu khi rời ô, chỉ khi chữ đã đổi. Lưu hỏng thì GIỮ chữ đang gõ và báo tại ô (Agent 6 ráp thử: trả về giá trị
 * cũ là mất cả đoạn). Máy chủ không cho sửa thì là chữ thường.
 */
function TextField({
  field,
  order,
  onPatch,
}: {
  field: OrderNoteKey
  order: ProductionOrderDetail
  onPatch: (patch: OrderHeaderPatch) => Promise<unknown>
}) {
  const label = ORDER_NOTE_LABEL[field]
  const saved = order[field] ?? ''
  const [draft, setDraft] = useState(saved)
  const [base, setBase] = useState(saved)
  const [error, setError] = useState('')
  const [failed, setFailed] = useState(false)
  //  Gói chính đổi từ máy chủ (người khác sửa, hoặc vừa lưu) thì ô theo giá trị mới.
  if (saved !== base) {
    setBase(saved)
    setDraft(saved)
  }
  const id = `order-${field}`
  const save = () => {
    const next = draft.trim()
    if (next === saved.trim()) return
    setError('')
    setFailed(false)
    void onPatch({ [field]: next }).catch((failure: unknown) => {
      const reason = fieldError(failure, field)
      setError(reason || 'Chưa lưu được. Chữ vẫn giữ trong ô.')
      setFailed(!reason)
    })
  }
  if (!order.actions.can_edit_texts) {
    return (
      <PlainField label={label} multiline>
        {saved}
      </PlainField>
    )
  }
  return (
    <div className="min-w-0">
      <div className="mb-1.5 flex items-center gap-2">
        <Label htmlFor={id}>{label}</Label>
        <AutoSaveMark />
      </div>
      <Textarea
        id={id}
        rows={2}
        maxLength={ORDER_NOTE_MAX[field]}
        value={draft}
        aria-invalid={Boolean(error)}
        className={cn(error && 'border-destructive')}
        onChange={(event) => {
          setDraft(event.target.value)
          setError('')
        }}
        onBlur={save}
      />
      <SaveError text={error} onRetry={failed ? save : undefined} />
    </div>
  )
}
