import type { ReactNode } from 'react'

import { Label } from '@/shared/ui/label'
import { formatDate } from '@/shared/utils/format-date'
import { canEditOrderDate, ORDER_DATE_KEYS, ORDER_DATE_LABEL, type OrderDateKey } from '../config/order-dates'
import { useAutoSave } from '../hooks/use-auto-save'
import { SharedDateInput, SharedDateSummary } from '../additions/line-dates'
import type { OrderDatesPatch, ProductionOrderDetail } from '../types/production-order'
import { dueNote, earliestNeed } from '../utils/due-note'
import { AutoSaveMark, FieldGroup, PlainField } from './detail-fields'
import { DateCellInput } from './date-cell-input'
import { OrderDateInput } from './order-date-input'

/**
 * Ba ngày mốc của đơn, cùng một bộ ở đơn nháp và đơn đã gửi (plan điều 63, 72): *Ngày gửi NCC* chỉ mở khi đơn đủ duyệt,
 * hai ngày kia ghi được bất cứ lúc nào đơn chưa đóng. Ba ngày đi đường riêng của máy chủ nên luôn tự lưu. Trang tạo chưa
 * có đơn để ghi vào thì chỉ hiện nhãn và nói khi nào ghi được.
 */
export function OrderDatesGroup({
  order,
  onPatchDates,
  typing,
  onType,
}: {
  order?: ProductionOrderDetail
  onPatchDates?: (patch: OrderDatesPatch) => Promise<unknown>
  /** Trang tạo: hai ngày đang gõ, ghi xuống ngay sau khi lưu đơn. */
  typing?: Partial<Record<OrderDateKey, string>>
  onType?: (field: OrderDateKey, value: string) => void
}) {
  return (
    <FieldGroup title="Thời gian" className="lg:grid-cols-3">
      {ORDER_DATE_KEYS.map((field) => {
        const hint = order && dateHint(order, field)
        return (
          <div key={field} className="min-w-0">
            {order && !order.actions.can_edit && field !== 'sent_date' ? (
              <PlainField label={ORDER_DATE_LABEL[field]}>
                <SharedDateSummary order={order} field={field === 'expected_date' ? 'expected' : 'ready'} />
              </PlainField>
            ) : typing && field !== 'sent_date' ? (
              <>
                <Label htmlFor={`order-${field}`} className="mb-1.5">{ORDER_DATE_LABEL[field]}</Label>
                <DateCellInput id={`order-${field}`} aria-label={ORDER_DATE_LABEL[field]} value={typing[field] ?? ''} onChange={(value) => onType?.(field, value)} />
                <p className="mt-1 text-xs text-muted-foreground">Chung cho mọi sản phẩm, lưu xong sửa riêng từng sản phẩm được</p>
              </>
            ) : order && onPatchDates && field !== 'sent_date' && canEditOrderDate(order, field) ? (
              <SharedDateInput order={order} field={field === 'expected_date' ? 'expected' : 'ready'} label={ORDER_DATE_LABEL[field]} onPatchDates={onPatchDates} />
            ) : order && onPatchDates && canEditOrderDate(order, field) ? (
              <EditableDate order={order} field={field} onPatchDates={onPatchDates} />
            ) : (
              <PlainField label={ORDER_DATE_LABEL[field]} emptyText={lockedText(order, field)}>
                {formatDate(order?.[field])}
              </PlainField>
            )}
            {hint && <div className="mt-1 text-xs">{hint}</div>}
          </div>
        )
      })}
    </FieldGroup>
  )
}

function EditableDate({
  order,
  field,
  onPatchDates,
}: {
  order: ProductionOrderDetail
  field: OrderDateKey
  onPatchDates: (patch: OrderDatesPatch) => Promise<unknown>
}) {
  const state = useAutoSave(onPatchDates, field)
  return (
    <>
      <div className="mb-1.5 flex items-center gap-2">
        <Label htmlFor={`order-${field}`}>{ORDER_DATE_LABEL[field]}</Label>
        <AutoSaveMark state={state} />
      </div>
      <OrderDateInput id={`order-${field}`} order={order} field={field} state={state} />
    </>
  )
}

/** Vì sao ô đang trống mà chưa ghi được; người chỉ xem thì chỉ cần biết là chưa có. */
function lockedText(order: ProductionOrderDetail | undefined, field: OrderDateKey): string {
  if (!order) return field === 'sent_date' ? 'Mở khi đơn đủ duyệt' : 'Ghi được sau khi lưu đơn'
  return field === 'sent_date' && order.actions.can_edit_dates ? 'Mở khi đơn đủ duyệt' : 'Chưa có'
}

function dateHint(order: ProductionOrderDetail, field: OrderDateKey): ReactNode {
  if (field === 'sent_date') return null
  //  Plan điều 38: đơn đã đủ duyệt mà chưa ghi ngày gửi thì nhắc, không chặn. Đơn chưa duyệt thì chưa gửi là lẽ thường.
  const notSent = order.actions.can_edit_sent_date && !order.sent_date && (
    <p className="text-amber-700 dark:text-amber-400">Chưa có ngày gửi đơn</p>
  )
  const byDepts = order.material_ready_all_date
  const due = field === 'expected_date' ? dueNote(order.expected_date, earliestNeed(order.lines)) : null
  const showDepts = field === 'material_ready_date' && byDepts && byDepts !== order.material_ready_date
  if (!notSent && !due && !showDepts) return null
  return (
    <>
      {notSent}
      {showDepts && <p className="text-muted-foreground">Bộ phận báo đủ ngày {formatDate(byDepts)}</p>}
      {due && (
        <p className={due.late ? 'text-destructive' : 'text-emerald-700 dark:text-emerald-400'}>
          <b>{due.text}</b>
          {due.days !== 0 && ' so với yêu cầu'}
        </p>
      )}
    </>
  )
}
