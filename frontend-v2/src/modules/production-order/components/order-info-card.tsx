import { FileText, Hand, TriangleAlert } from 'lucide-react'
import { useState } from 'react'
import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { FormCard } from '@/shared/ui/form-card'
import { Label } from '@/shared/ui/label'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { Textarea } from '@/shared/ui/textarea'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { PRODUCTION_ENTITY } from '../config/permission-keys'
import type { OrderDraftController } from '../hooks/use-order-draft'
import type { OrderDatesPatch, OrderHeaderPatch, ProductionOrderDetail } from '../types/production-order'
import { formatQty } from '../utils/format-qty'
import { DateCellInput } from './date-cell-input'
import { ValueOrEmpty } from './detail-fields'
import { fieldError } from './order-action-dialogs'
import {
  ApprovalResetNotice,
  DraftTextField,
  OrderCompanyField,
  OrderNoteField,
  OrderProcessorField,
} from './order-draft-fields'
import { OrderStatusBadge, OrderWarningBadge } from './order-status-badge'
import { LockedInfoField } from './request-info-card'

interface OrderInfoCardProps {
  order: ProductionOrderDetail
  /** Bản đang gõ của đơn nháp hoặc bị trả lại. Có thì mọi ô chờ nút Lưu của trang; không có thì ô mở tự lưu khi rời ô. */
  draft?: OrderDraftController
  onPatch: (patch: OrderHeaderPatch) => Promise<unknown>
  onPatchDates: (patch: OrderDatesPatch) => Promise<unknown>
  /** Nút *Trả về tự động* ngay trong dải đặt tay (M7-05). */
  onStatusAuto?: () => Promise<unknown>
}

type DateKey = keyof OrderDatesPatch
type TextKey = 'plan_change_note' | 'processor_note'

/** Câu cảnh báo kèm số ngày: đã gửi thì *gửi sau n ngày*, chưa gửi thì *đã n ngày chưa gửi*. */
function warningDays(order: ProductionOrderDetail): string {
  if (order.status === 180 || order.closed) return ''
  return order.sent_date ? `gửi sau ${order.delay_days} ngày` : `đã ${order.delay_days} ngày chưa gửi`
}

/**
 * Thẻ 1 *Thông tin chung* của chi tiết đơn (M7). Đơn còn nháp, bị trả lại: sửa thẳng tại đây, chung một nút Lưu với
 * bảng sản phẩm (plan điều 60). Đơn đã gửi duyệt: chỉ ba ngày mốc và hai ô chữ còn mở, lưu ngay khi rời ô. Ô nào máy
 * chủ không cho sửa (`actions`) thì khóa, kèm câu giải thích khi nào mở.
 */
export function OrderInfoCard({ order, draft, onPatch, onPatchDates, onStatusAuto }: OrderInfoCardProps) {
  const { can } = usePermission()
  const { actions } = order
  const canOpenRequest = can(PRODUCTION_ENTITY.request, 'read')

  //  Lưu ngày hỏng hay người dùng bấm Thôi ở hộp hỏi: dựng lại ô để chữ vừa gõ trở về ngày đang lưu.
  const [resetKey, setResetKey] = useState(0)
  const revert = () => setResetKey((value) => value + 1)

  //  Plan điều 26 (bản c408081e7): xóa ngày gửi khi còn ngày dự kiến thì hỏi BA lựa chọn, không chặn.
  const [askClearSent, setAskClearSent] = useState(false)

  const saveDate = async (key: DateKey, value: string) => {
    const next = value || null
    if (key === 'sent_date' && !next && order.expected_date) {
      setAskClearSent(true)
      return
    }
    await onPatchDates({ [key]: next })
  }

  const answerClearSent = (choice: 'both' | 'sent' | null) => {
    setAskClearSent(false)
    if (!choice) return revert()
    const patch: OrderDatesPatch = choice === 'both' ? { sent_date: null, expected_date: null } : { sent_date: null }
    void onPatchDates(patch).catch(revert)
  }

  /** Ô ngày của đơn nháp: ghi vào bản đang gõ, chờ nút Lưu. */
  const draftDateField = (key: 'material_ready_date' | 'expected_date', label: string, form: OrderDraftController) => {
    const field = key === 'material_ready_date' ? 'materialReadyDate' : 'expectedDate'
    const error = form.headerErrors[key]
    return (
      <div className="min-w-0">
        <Label className="mb-1.5" htmlFor={`order-${key}`}>
          {label}
        </Label>
        <DateCellInput
          id={`order-${key}`}
          aria-label={label}
          value={form.values[field]}
          onChange={(value) => form.patch({ [field]: value })}
          onInvalidChange={(invalid) => form.markDateInvalid(key, invalid)}
        />
        {error && <p className="mt-1 text-xs text-destructive">{error}</p>}
      </div>
    )
  }

  const [dateErrors, setDateErrors] = useState<Partial<Record<DateKey, string>>>({})
  /** Lưu hỏng thì GIỮ ngày vừa gõ và báo tại ô (A1 chốt L30); rời ô lần nữa là lưu lại. */
  const autoSaveDate = (key: DateKey, value: string) => {
    setDateErrors(({ [key]: _old, ...rest }) => rest)
    void saveDate(key, value).catch((failure: unknown) =>
      setDateErrors((now) => ({
        ...now,
        [key]: fieldError(failure, key) || 'Chưa lưu được. Ngày vẫn giữ trong ô, sửa rồi rời ô để lưu lại.',
      })),
    )
  }

  const dateField = (key: DateKey, label: string, editable: boolean, lockedHint: string, reminder = '') => (
    <div className="min-w-0">
      <div className="mb-1.5 flex items-center gap-2">
        <Label htmlFor={`order-${key}`}>{label}</Label>
        {editable && <AutoSaveMark />}
      </div>
      {editable ? (
        <>
          <DateCellInput
            key={`${key}-${resetKey}`}
            id={`order-${key}`}
            aria-label={label}
            value={order[key] ?? ''}
            onChange={(value) => autoSaveDate(key, value)}
          />
          {dateErrors[key] && <p className="mt-1 text-xs text-destructive">{dateErrors[key]}</p>}
          {reminder && <p className="mt-1 text-xs text-amber-700 dark:text-amber-400">{reminder}</p>}
        </>
      ) : (
        <>
          <ReadOnlyValue>
            <ValueOrEmpty>{formatDate(order[key])}</ValueOrEmpty>
          </ReadOnlyValue>
          {lockedHint && <p className="mt-1 text-xs text-muted-foreground">{lockedHint}</p>}
        </>
      )}
    </div>
  )

  //  Gợi ý khi nào ô mở chỉ có nghĩa với người sửa được ngày (máy chủ đã xét quyền, đơn đóng, đơn hủy).
  const canDates = Boolean(actions.can_edit_dates)
  const sentHint = canDates && !actions.can_edit_sent_date ? 'Mở khi đơn đủ duyệt' : ''
  //  Plan điều 38: hai ngày sau ghi được cả khi chưa có ngày gửi, màn chỉ nhắc.
  const afterSentReminder = order.sent_date ? '' : 'Chưa có ngày gửi đơn'

  return (
    <FormCard title="Thông tin chung" icon={FileText}>
      <OrderBanners order={order} onStatusAuto={order.actions.can_change_status ? onStatusAuto : undefined} />
      {draft && <ApprovalResetNotice draft={draft} />}
      <ClearSentDialog open={askClearSent} onAnswer={answerClearSent} />
      {/*  Hai cột như bản mẫu 1.1 (M7 thẻ 1). */}
      <div className="grid gap-x-4 gap-y-3 sm:grid-cols-2">
        <LockedInfoField label="Mã đơn hàng sản xuất">{order.code}</LockedInfoField>
        <LockedInfoField label="Từ yêu cầu">
          {order.requests.length === 0
            ? 'Không từ yêu cầu'
            : order.requests.map((request, index) => (
                <span key={request.id}>
                  {index > 0 && ', '}
                  {canOpenRequest ? (
                    <Link className="text-primary hover:underline" to={appRoutes.production.requestDetail(request.id)}>
                      {request.code}
                    </Link>
                  ) : (
                    request.code
                  )}
                </span>
              ))}
        </LockedInfoField>
        {order.split_from && (
          <LockedInfoField label="Tách từ đơn">
            <Link className="text-primary hover:underline" to={appRoutes.production.orderDetail(order.split_from.id)}>
              {order.split_from.code}
            </Link>
          </LockedInfoField>
        )}
        {draft ? (
          <OrderCompanyField draft={draft} />
        ) : (
          <LockedInfoField label="Công ty">{order.company_name}</LockedInfoField>
        )}
        {draft ? (
          <OrderProcessorField draft={draft} />
        ) : (
          <LockedInfoField label="Nơi gia công">{order.processor_name}</LockedInfoField>
        )}
        <LockedInfoField label="Người phụ trách">{order.owner_name}</LockedInfoField>
        <LockedInfoField label="Ngày đơn">{formatDate(order.order_date)}</LockedInfoField>
        {dateField('sent_date', 'Ngày gửi đơn NCC', Boolean(actions.can_edit_sent_date), sentHint)}
        {draft
          ? draftDateField('material_ready_date', 'Ngày NCC xác nhận đủ NVL', draft)
          : dateField('material_ready_date', 'Ngày NCC xác nhận đủ NVL', canDates, '', afterSentReminder)}
        {draft
          ? draftDateField('expected_date', 'Ngày dự kiến NCC có hàng', draft)
          : dateField('expected_date', 'Ngày dự kiến NCC có hàng', canDates, '', afterSentReminder)}
        <LockedInfoField label="Trạng thái">
          <OrderStatusBadge
            status={order.status}
            label={order.status_label}
            isManual={order.status_mode === 2}
            approval={order}
          />
          <span className="ml-1.5 text-xs text-muted-foreground">· {order.status_mode === 2 ? 'đặt tay' : 'tự động'}</span>
        </LockedInfoField>
        <LockedInfoField label="Cảnh báo">
          {order.warning ? (
            <span className="inline-flex items-center gap-2">
              <OrderWarningBadge warning={order.warning} />
              <span className="text-xs text-muted-foreground">{warningDays(order)}</span>
            </span>
          ) : (
            'Không'
          )}
        </LockedInfoField>
        <LockedInfoField label="Số ngày gửi đơn hàng NCC">
          <ValueOrEmpty emptyText="Chưa gửi">{order.sent_date && `${order.delay_days} ngày`}</ValueOrEmpty>
        </LockedInfoField>
        <LockedInfoField label="Kiểm tra NCC">
          <ValueOrEmpty emptyText="Chưa có">
            {order.processor_check === 'match' ? 'Đúng NCC' : order.processor_check === 'mismatch' ? 'Sai NCC' : ''}
          </ValueOrEmpty>
        </LockedInfoField>
        <LockedInfoField label="Ngày nội bộ duyệt đủ điều kiện (7 bộ phận)">
          <ValueOrEmpty emptyText="Chưa đủ duyệt">{formatDate(order.approved_at)}</ValueOrEmpty>
        </LockedInfoField>
        <LockedInfoField label="Ngày đủ NVL (NL, VTBB) của NCC">
          {order.material_ready_all_date ? formatDate(order.material_ready_all_date) : 'Chưa đủ'}
        </LockedInfoField>
        <LockedInfoField label="Ngày NCC sản xuất (nhập kho ngày cuối)">
          <ValueOrEmpty emptyText="Chưa nhập kho">{formatDate(order.last_receipt_date)}</ValueOrEmpty>
        </LockedInfoField>
        <LockedInfoField label="SL đã nhận hóa đơn, chưa nhận về">
          {formatQty(order.qty_invoiced_not_received_total)}
        </LockedInfoField>
        {draft ? (
          <>
            <DraftTextField
              id="order-plan_change_note"
              label={TEXT_LABEL.plan_change_note}
              maxLength={TEXT_MAX.plan_change_note}
              value={draft.values.planChangeNote}
              error={draft.headerErrors.plan_change_note}
              onChange={(planChangeNote) => draft.patch({ planChangeNote })}
            />
            <DraftTextField
              id="order-processor_note"
              label={TEXT_LABEL.processor_note}
              maxLength={TEXT_MAX.processor_note}
              value={draft.values.processorNote}
              error={draft.headerErrors.processor_note}
              onChange={(processorNote) => draft.patch({ processorNote })}
            />
            <OrderNoteField draft={draft} />
          </>
        ) : (
          <>
            <TextField field="plan_change_note" order={order} onPatch={onPatch} />
            <TextField field="processor_note" order={order} onPatch={onPatch} />
            {/*  Ghi chú của đơn khóa từ lúc gửi duyệt (M7-06 chỉ mở hai ô trên). */}
            <LockedInfoField label="Ghi chú" className="min-w-0 sm:col-span-2" multiline>
              <ValueOrEmpty>{order.note}</ValueOrEmpty>
            </LockedInfoField>
          </>
        )}
      </div>
    </FormCard>
  )
}

/**
 * Hộp hỏi khi xóa Ngày gửi đơn NCC còn Ngày dự kiến (plan điều 26): Xóa cả hai, Chỉ xóa ngày gửi (ngày dự kiến giữ,
 * màn nhắc chưa có ngày gửi đơn theo điều 38), Thôi. Esc hay bấm ra ngoài như Thôi.
 */
function ClearSentDialog({ open, onAnswer }: { open: boolean; onAnswer: (choice: 'both' | 'sent' | null) => void }) {
  return (
    <Dialog open={open} onOpenChange={(next) => !next && onAnswer(null)}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Xóa ngày gửi đơn NCC</DialogTitle>
          <DialogDescription>
            Đơn còn Ngày dự kiến NCC có hàng. Nên xóa ngày dự kiến trước; muốn giữ thì chọn Chỉ xóa ngày gửi.
          </DialogDescription>
        </DialogHeader>
        <DialogFooter>
          <Button type="button" variant="outline" onClick={() => onAnswer(null)}>
            Thôi
          </Button>
          <Button type="button" variant="outline" onClick={() => onAnswer('sent')}>
            Chỉ xóa ngày gửi
          </Button>
          <Button type="button" onClick={() => onAnswer('both')}>
            Xóa cả hai
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}

/** Dải *đặt tay* và dải *đóng khi chưa nhận đủ* ở đầu thẻ. */
function OrderBanners({ order, onStatusAuto }: { order: ProductionOrderDetail; onStatusAuto?: () => Promise<unknown> }) {
  return (
    <>
      {order.status_mode === 2 && !order.closed && (
        <div className="mb-3 flex items-start gap-2 rounded-md border border-warning/40 bg-warning/10 px-3 py-2 text-sm">
          <Hand className="mt-0.5 size-4 shrink-0" />
          <span>
            Trạng thái đang đặt tay: <span className="font-medium">{order.status_label}</span>
            {order.manual_reason && `. Lý do: ${order.manual_reason}`}
            {order.manual_by_name && ` (${order.manual_by_name}${order.manual_at ? `, ${formatDate(order.manual_at)}` : ''})`}.
            Luật tự động lúc này cho ra: {order.auto_status_label}.
          </span>
          {onStatusAuto && (
            <Button type="button" size="sm" variant="outline" className="ml-auto h-7 shrink-0" onClick={() => void onStatusAuto()}>
              Trả về tự động
            </Button>
          )}
        </div>
      )}
      {order.closed && !order.fully_received && (
        <div className="mb-3 flex items-start gap-2 rounded-md border border-warning/40 bg-warning/10 px-3 py-2 text-sm">
          <TriangleAlert className="mt-0.5 size-4 shrink-0" />
          <span>
            Đóng đơn khi nhận thiếu.{order.close_reason && ` Lý do: ${order.close_reason}`}
          </span>
        </div>
      )}
    </>
  )
}

/** Đơn đã gửi thì trang không còn nút Lưu; ô nào sửa được phải nói rõ là tự lưu khi rời ô (A1 chốt L30). */
function AutoSaveMark() {
  return <span className="text-xs font-normal text-muted-foreground">Tự lưu</span>
}

/** Trần ký tự từng ô, khớp schema máy chủ (OrderPatchIn). */
const TEXT_MAX: Record<TextKey, number> = { plan_change_note: 1000, processor_note: 500 }
const TEXT_LABEL: Record<TextKey, string> = {
  plan_change_note: 'Diễn giải biến động kế hoạch sản xuất',
  processor_note: 'Ghi chú NCC',
}

/**
 * Ô chữ lưu khi rời ô, chỉ khi chữ đã đổi. Lưu hỏng thì GIỮ chữ đang gõ và báo tại ô (Agent 6 ráp thử: trả về giá trị
 * cũ là mất cả đoạn). Máy chủ không cho sửa thì là ô khóa.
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
      <LockedInfoField label={label} className="min-w-0" multiline>
        <ValueOrEmpty>{saved}</ValueOrEmpty>
      </LockedInfoField>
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
