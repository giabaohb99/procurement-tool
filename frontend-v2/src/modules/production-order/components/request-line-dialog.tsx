import { useState, type ReactNode } from 'react'

import { useHasChanged } from '@/shared/hooks/use-has-changed'
import { Button } from '@/shared/ui/button'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { NumberInput } from '@/shared/ui/number-input'
import { ReadOnlyValue } from '@/shared/ui/read-only-value'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { Textarea } from '@/shared/ui/textarea'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { formatQuantity, formatUnitPrice } from '@/shared/utils/format-money'
import { REQUEST_KIND_OPTIONS, REQUEST_TEXT_FIELDS } from '../config/request-line-fields'
import type { ProductionRequestLine } from '../types/production-request'
import { leadDays, requestLineQty, toRequestKind, type RequestLineDraft } from '../utils/request-line-draft'

interface RequestLineDialogProps {
  /** `null` là hộp đang đóng. */
  line: RequestLineDraft | null
  lineNumber: number
  requestDate: string
  onClose: () => void
  /** Có thì hộp ở chế độ sửa: *Ghi vào dòng* chỉ sửa nháp trên trang, chưa gọi máy chủ. */
  onApply?: (line: RequestLineDraft) => void
  /** Số tiến độ của dòng đã lưu; chỉ truyền ở trang chi tiết. */
  progress?: { requestCode: string } & Pick<
    ProductionRequestLine,
    'qty_ordered' | 'qty_produced' | 'qty_received' | 'qty_remaining' | 'qty_skipped'
  >
}

/** Popup dòng của Yêu cầu sản xuất (M4): đủ mọi ô của dòng. Chỉ xem ở trang chi tiết, gõ được ở trang tạo và sửa. */
export function RequestLineDialog({
  line,
  lineNumber,
  requestDate,
  onClose,
  onApply,
  progress,
}: RequestLineDialogProps) {
  const [draft, setDraft] = useState(line)
  //  Giữ dòng cuối cùng trong lúc hộp chạy hiệu ứng đóng, kẻo thân hộp trống một nhịp.
  if (useHasChanged(line) && line) setDraft(line)

  if (!draft) return null

  const editable = Boolean(onApply)
  const qty = requestLineQty(draft)
  const unit = draft.unit_name.toLowerCase()
  const days = leadDays(requestDate, draft.need_date)
  const patch = (values: Partial<RequestLineDraft>) => setDraft({ ...draft, ...values })

  const summary = progress
    ? `SL yêu cầu ${formatQuantity(qty)} · Đã lên đơn ${formatQuantity(progress.qty_ordered)} · NCC đã làm ${formatQuantity(progress.qty_produced)} · Đã nhận về ${formatQuantity(progress.qty_received)} · ${progress.requestCode}`
    : `SL ${formatQuantity(draft.qty_carton)} thùng · ${formatQuantity(qty)} ${unit} · Các ô xám lấy từ bảng và danh mục Sản phẩm`

  const renderTextField = ({ key, label, maxLength }: (typeof REQUEST_TEXT_FIELDS)[number]) =>
    editable ? (
      <div key={key} className="space-y-1.5">
        <Label htmlFor={`request-line-${key}`}>{label}</Label>
        <Input
          id={`request-line-${key}`}
          value={draft[key]}
          maxLength={maxLength}
          onChange={(event) => patch({ [key]: event.target.value })}
        />
      </div>
    ) : (
      <LockedField key={key} label={label}>
        {draft[key]}
      </LockedField>
    )

  return (
    <Dialog open={line !== null} onOpenChange={(open) => !open && onClose()}>
      <DialogContent
        className="flex max-h-[92dvh] flex-col overflow-hidden sm:max-w-4xl"
        //  Ô gõ được đầu tiên là Quy cách thùng: để hộp tự đặt con trỏ vào đó thì lỡ phím là đè mất quy cách.
        onOpenAutoFocus={(event) => {
          event.preventDefault()
          ;(event.currentTarget as HTMLElement).focus()
        }}
      >
        <DialogHeader className="shrink-0 pr-8 text-left">
          <DialogTitle>
            Dòng {lineNumber}: {draft.product_name || 'chưa chọn mã hàng'}
          </DialogTitle>
          <DialogDescription>{summary}</DialogDescription>
        </DialogHeader>

        <div className="-mx-6 min-h-0 flex-1 overflow-y-auto px-6">
          <div className="grid gap-x-4 gap-y-3 pb-1 md:grid-cols-2">
            <LockedField label="Mã hàng">{draft.product_code}</LockedField>
            <LockedField label="Phân loại">{draft.category_name}</LockedField>
            <LockedField label="Tên hàng" full>
              {draft.product_name}
            </LockedField>
            <LockedField label="Tên pháp lý">{draft.legal_name}</LockedField>
            <LockedField label="ĐVT">{draft.unit_name}</LockedField>
            {editable ? (
              <div className="space-y-1.5">
                <Label htmlFor="request-line-pack-size">Quy cách thùng ({unit || 'chai, gói'} một thùng)</Label>
                <NumberInput
                  id="request-line-pack-size"
                  value={draft.pack_size}
                  decimals={false}
                  onChange={(value) => patch({ pack_size: value })}
                />
              </div>
            ) : (
              <LockedField label="Quy cách thùng">
                {draft.pack_size > 0 ? `${formatQuantity(draft.pack_size)} ${unit} một thùng` : 'Chưa có quy cách'}
              </LockedField>
            )}
            <LockedField label="Số ngày sản xuất">{days === null ? '' : `${days} ngày`}</LockedField>
            <LockedField label="SL thành phẩm (thùng)">{formatQuantity(draft.qty_carton)}</LockedField>
            <LockedField label="SL thành phẩm (chai, gói)">{formatQuantity(qty)}</LockedField>
            <LockedField label="Ngày yêu cầu sẵn kho NCC">
              {draft.need_date ? formatDate(draft.need_date) : <span className="font-medium text-destructive">Chưa nhập</span>}
            </LockedField>
            <LockedField label="NCC đề xuất, mong muốn">{draft.wish_processor_name}</LockedField>

            <ChoiceField
              id="request-line-request_kind"
              label="Loại yêu cầu"
              options={REQUEST_KIND_OPTIONS}
              value={toRequestKind(draft.request_kind) - 1}
              onChange={editable ? (value) => patch({ request_kind: value + 1 }) : undefined}
            />
            {REQUEST_TEXT_FIELDS.slice(0, 1).map(renderTextField)}
            {/*  Bốn ô này ghi ở đơn hàng rồi máy chủ gom về, yêu cầu chỉ xem. */}
            <LockedField label="Trạng thái NCC duyệt nhãn">{draft.label_approval_text ?? 'Chưa lên đơn'}</LockedField>
            <LockedField label="Khảo sát VTBB">{draft.packaging_survey_text ?? 'Chưa lên đơn'}</LockedField>
            <LockedField label="Đã dự trù nhãn, mã yêu cầu">{draft.label_plan_text ?? 'Chưa lên đơn'}</LockedField>
            <LockedField label="Đã dự trù BTP, mã yêu cầu">{draft.semi_plan_text ?? 'Chưa lên đơn'}</LockedField>
            {REQUEST_TEXT_FIELDS.slice(1).map(renderTextField)}
            {editable ? (
              <div className="space-y-1.5">
                <Label htmlFor="request-line-price">{PRICE_LABEL}</Label>
                <NumberInput
                  id="request-line-price"
                  value={draft.min_sale_price}
                  maxDecimals={4}
                  onChange={(value) => patch({ min_sale_price: value })}
                />
              </div>
            ) : (
              <LockedField label={PRICE_LABEL}>
                {draft.min_sale_price > 0 ? formatUnitPrice(draft.min_sale_price) : ''}
              </LockedField>
            )}
            {editable ? (
              <div className="space-y-1.5 md:col-span-2">
                <Label htmlFor="request-line-note">Yêu cầu khác</Label>
                <Textarea
                  id="request-line-note"
                  rows={2}
                  value={draft.note}
                  maxLength={500}
                  onChange={(event) => patch({ note: event.target.value })}
                />
              </div>
            ) : (
              <LockedField label="Yêu cầu khác" full multiline>
                {draft.note}
              </LockedField>
            )}
            {progress && (
              <>
                <LockedField label="Đã lên đơn">{formatQuantity(progress.qty_ordered)}</LockedField>
                <LockedField label="NCC đã làm">{formatQuantity(progress.qty_produced)}</LockedField>
                <LockedField label="Đã nhận về">{formatQuantity(progress.qty_received)}</LockedField>
                <LockedField label="Còn chờ lên đơn">{formatQuantity(progress.qty_remaining)}</LockedField>
                {Number(progress.qty_skipped) > 0 && (
                  <LockedField label="Đã bỏ, không lên đơn">{formatQuantity(progress.qty_skipped)}</LockedField>
                )}
              </>
            )}
          </div>
        </div>

        <DialogFooter className="shrink-0">
          <Button type="button" variant="outline" onClick={onClose}>
            Đóng
          </Button>
          {onApply && (
            <Button
              type="button"
              onClick={() => {
                onApply(draft)
                onClose()
              }}
            >
              Ghi vào dòng
            </Button>
          )}
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}

const PRICE_LABEL = 'Giá bán chai/gói, giá thấp nhất theo CSBH (chỉ ghi nhận)'

function LockedField({
  label,
  children,
  full,
  multiline,
}: {
  label: string
  children?: ReactNode
  full?: boolean
  multiline?: boolean
}) {
  return (
    <div className={cn('min-w-0 space-y-1.5', full && 'md:col-span-2')}>
      <Label>{label}</Label>
      <ReadOnlyValue multiline={multiline}>{children}</ReadOnlyValue>
    </div>
  )
}

/** Ô chọn hai mức. Không có `onChange` thì hiện dạng khóa. */
function ChoiceField({
  id,
  label,
  options,
  value,
  onChange,
}: {
  id: string
  label: string
  options: readonly string[]
  value: number
  onChange?: (value: number) => void
}) {
  if (!onChange) return <LockedField label={label}>{options[value] ?? ''}</LockedField>
  return (
    <div className="space-y-1.5">
      <Label htmlFor={id}>{label}</Label>
      <Select value={String(value)} onValueChange={(next) => onChange(Number(next))}>
        <SelectTrigger id={id} className="w-full">
          <SelectValue />
        </SelectTrigger>
        <SelectContent>
          {options.map((option, index) => (
            <SelectItem key={option} value={String(index)}>
              {option}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
    </div>
  )
}
