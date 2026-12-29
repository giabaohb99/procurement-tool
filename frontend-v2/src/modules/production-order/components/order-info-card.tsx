import { FileText } from 'lucide-react'
import { useState, type ReactNode } from 'react'

import { FormCard } from '@/shared/ui/form-card'
import { Label } from '@/shared/ui/label'
import { Textarea } from '@/shared/ui/textarea'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { canEditOrderDate, ORDER_DATE_LABEL, type OrderDateKey } from '../config/order-dates'
import type { OrderDatesPatch, OrderHeaderPatch, ProductionOrderDetail } from '../types/production-order'
import { dueNote } from '../utils/due-note'
import { formatQty } from '../utils/format-qty'
import { AutoSaveMark, FieldGroup, PlainField } from './detail-fields'
import { fieldError } from './order-action-dialogs'
import { OrderDateInput } from './order-date-input'
import { OrderOwnerSelect } from './order-draft-fields'

interface OrderInfoCardProps {
  order: ProductionOrderDetail
  onPatch: (patch: OrderHeaderPatch) => Promise<unknown>
  onPatchDates: (patch: OrderDatesPatch) => Promise<unknown>
}

type TextKey = 'note' | 'processor_note' | 'plan_change_note'

/** Ngày yêu cầu sẵn kho của đơn: sớm nhất trong các dòng, vì dòng đó cần hàng trước. */
function earliestNeed(order: ProductionOrderDetail): string | null {
  return order.lines.map((line) => line.need_date ?? '').filter(Boolean).sort()[0] ?? null
}

/** Tổng số đã nhận trên tổng số đặt, ghi cạnh ngày nhận gần nhất. */
function receivedText(order: ProductionOrderDetail): string {
  const sum = (key: 'qty_received' | 'qty_ordered') => order.lines.reduce((total, line) => total + Number(line[key]), 0)
  return `${formatQty(sum('qty_received'))}/${formatQty(sum('qty_ordered'))}`
}

/**
 * Thẻ *Thông tin chung* của đơn đã gửi duyệt (plan điều 63, 68): ba ô chính là chữ thường, ba ngày mốc sửa được, ba
 * ngày máy tính là chữ thường, ba ô ghi chú. Timeline chỉ ở popup dòng. Trang lúc này không còn nút Lưu nên ô nào mở thì tự lưu khi rời ô và ghi rõ *Tự lưu*. Đơn nháp dùng
 * `OrderDraftInfoCard`. Trạng thái, nguồn gốc, cảnh báo nằm ở đầu trang (`order-head.tsx`), không lặp ở đây.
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
  const need = earliestNeed(order)
  const due = dueNote(order.expected_date, need)
  const byDepts = order.material_ready_all_date

  return (
    <FormCard title="Thông tin chung" icon={FileText}>
      <div className="space-y-5">
        <div className="grid gap-x-4 gap-y-3 sm:grid-cols-2 lg:grid-cols-3">
          <PlainField label="Công ty">{order.company_name}</PlainField>
          <PlainField label="Nơi gia công">{order.processor_name}</PlainField>
          {actions.can_edit_owner ? (
            <OrderOwnerSelect
              ownerId={order.owner_id}
              ownerName={order.owner_name}
              //  Lỗi đã được hook báo; ô chọn theo số máy chủ nên tự trở về người cũ.
              onChange={(owner_id) => void onPatch({ owner_id }).catch(() => undefined)}
            />
          ) : (
            <PlainField label="Người phụ trách">{order.owner_name}</PlainField>
          )}
        </div>
        <FieldGroup title="Thời gian" className="lg:grid-cols-3">
          {dateField('sent_date', sentLocked)}
          {dateField(
            'material_ready_date',
            'Chưa có ngày',
            <>
              {afterSentReminder}
              {byDepts && byDepts !== order.material_ready_date && (
                <p className="text-muted-foreground">Bộ phận báo đủ ngày {formatDate(byDepts)}</p>
              )}
            </>,
          )}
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
          <PlainField label="Đủ duyệt" emptyText="Chưa đủ duyệt">
            {formatDate(order.approved_at)}
          </PlainField>
          {/*  Máy chủ cũ chưa trả ngày nhận về thì ẩn, không lấy nhầm ngày nhập kho cuối ở nơi gia công. */}
          {order.last_return_date !== undefined && (
            <PlainField label="Nhận hàng gần nhất" emptyText="Chưa nhận">
              {order.last_return_date && `${formatDate(order.last_return_date)}, đã nhận ${receivedText(order)}`}
            </PlainField>
          )}
          {need && <PlainField label="Yêu cầu sẵn kho">{formatDate(need)}</PlainField>}
        </FieldGroup>
        <FieldGroup title="Ghi chú" className="lg:grid-cols-3">
          <TextField field="note" order={order} onPatch={onPatch} />
          <TextField field="processor_note" order={order} onPatch={onPatch} />
          <TextField field="plan_change_note" order={order} onPatch={onPatch} />
        </FieldGroup>
      </div>
    </FormCard>
  )
}

/** Trần ký tự từng ô, khớp schema máy chủ (OrderPatchIn). */
const TEXT_MAX: Record<TextKey, number> = { note: 500, processor_note: 500, plan_change_note: 1000 }
const TEXT_LABEL: Record<TextKey, string> = {
  note: 'Ghi chú đơn',
  processor_note: 'Ghi chú NCC',
  plan_change_note: 'Biến động kế hoạch',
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
  field: TextKey
  order: ProductionOrderDetail
  onPatch: (patch: OrderHeaderPatch) => Promise<unknown>
}) {
  const label = TEXT_LABEL[field]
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
        maxLength={TEXT_MAX[field]}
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
