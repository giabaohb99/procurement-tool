import { FileText } from 'lucide-react'
import { useState, type ReactNode } from 'react'

import { FormCard } from '@/shared/ui/form-card'
import { Label } from '@/shared/ui/label'
import { Textarea } from '@/shared/ui/textarea'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { ORDER_NOTE_KEYS, ORDER_NOTE_LABEL, ORDER_NOTE_MAX, type OrderNoteKey } from '../config/order-notes'
import { canEditOrderDate, ORDER_DATE_LABEL, type OrderDateKey } from '../config/order-dates'
import type { OrderDatesPatch, OrderHeaderPatch, ProductionOrderDetail } from '../types/production-order'
import { dueNote, earliestNeed } from '../utils/due-note'
import { AutoSaveMark, FieldGroup, PlainField } from './detail-fields'
import { fieldError } from './order-action-dialogs'
import { OrderDateInput } from './order-date-input'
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
  const { actions } = order

  const dateField = (field: OrderDateKey, lockedText: string, below?: ReactNode) => (
    <div className="min-w-0">
      {canEditOrderDate(order, field) ? (
        <>
          <div className="mb-1.5 flex items-center gap-2">
            <Label htmlFor={`order-${field}`}>{ORDER_DATE_LABEL[field]}</Label>
            <AutoSaveMark />
          </div>
          <OrderDateInput id={`order-${field}`} order={order} field={field} onPatchDates={onPatchDates} />
        </>
      ) : (
        <PlainField label={ORDER_DATE_LABEL[field]} emptyText={lockedText}>
          {formatDate(order[field])}
        </PlainField>
      )}
      {below && <div className="mt-1 text-xs">{below}</div>}
    </div>
  )

  //  Gợi ý khi nào ô mở chỉ có nghĩa với người sửa được ngày (máy chủ đã xét quyền, đơn đóng, đơn hủy).
  const canDates = Boolean(actions.can_edit_dates)
  const sentLocked = canDates && !actions.can_edit_sent_date ? 'Mở khi đơn đủ duyệt' : 'Chưa có ngày'
  //  Plan điều 38: hai ngày sau ghi được cả khi chưa có ngày gửi, màn chỉ nhắc.
  const afterSentReminder = canDates && !order.sent_date && (
    <p className="text-amber-700 dark:text-amber-400">Chưa có ngày gửi đơn</p>
  )
  const due = dueNote(order.expected_date, earliestNeed(order.lines))

  return (
    <FormCard title="Thông tin chung" icon={FileText}>
      <div className="space-y-5">
        <div className="grid gap-x-4 gap-y-3 sm:grid-cols-2 lg:grid-cols-3">
          <PlainField label="Công ty">{order.company_name}</PlainField>
          <PlainField label="Nơi gia công">{order.processor_name}</PlainField>
          {/*  Lỗi đã được hook báo; ô chọn theo số máy chủ nên tự trở về người cũ. */}
          <OrderOwnerField order={order} onChange={(owner_id) => void onPatch({ owner_id }).catch(() => undefined)} />
        </div>
        <FieldGroup title="Thời gian" className="lg:grid-cols-3">
          {dateField('sent_date', sentLocked)}
          {dateField('material_ready_date', 'Chưa có ngày', afterSentReminder)}
          {dateField(
            'expected_date',
            'Chưa có ngày',
            <>
              {afterSentReminder}
              {due && (
                <p className={due.late ? 'text-destructive' : 'text-emerald-700 dark:text-emerald-400'}>
                  <b>{due.text}</b> so với yêu cầu
                </p>
              )}
            </>,
          )}
        </FieldGroup>
        <FieldGroup title="Ghi chú" className="lg:grid-cols-3">
          {ORDER_NOTE_KEYS.map((field) => (
            <TextField key={field} field={field} order={order} onPatch={onPatch} />
          ))}
        </FieldGroup>
        <OrderFacts lines={order.lines} processorName={order.processor_name} order={order} />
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
  //  Gói chính đổi từ máy chủ (người khác sửa, hoặc vừa lưu) thì ô theo giá trị mới.
  if (saved !== base) {
    setBase(saved)
    setDraft(saved)
  }
  const id = `order-${field}`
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
        onBlur={() => {
          const next = draft.trim()
          if (next === saved.trim()) return
          void onPatch({ [field]: next }).catch((failure: unknown) =>
            setError(fieldError(failure, field) || 'Chưa lưu được. Chữ vẫn giữ trong ô, sửa rồi rời ô để lưu lại.'),
          )
        }}
      />
      {error && <p className="mt-1 text-xs text-destructive">{error}</p>}
    </div>
  )
}
