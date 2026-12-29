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
import { SearchSelect } from '@/shared/ui/search-select'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { Textarea } from '@/shared/ui/textarea'
import { cn } from '@/shared/utils/cn'
import { formatDate } from '@/shared/utils/format-date'
import { formatQuantity, formatUnitPrice } from '@/shared/utils/format-money'
import { REQUEST_KIND_OPTIONS, REQUEST_TEXT_FIELDS, requestKindLabel } from '../config/request-line-fields'
import type { ProductionRequestLine, RequestOption } from '../types/production-request'
import {
  cartonRemainderText,
  leadDays,
  setBottleQty,
  setCartonQty,
  setPackSize,
  type RequestLineDraft,
} from '../utils/request-line-draft'
import { DateCellInput } from './date-cell-input'
import { FieldGroup, PlainField } from './detail-fields'

interface RequestLineDialogProps {
  /** `null` là hộp đang đóng. */
  line: RequestLineDraft | null
  lineNumber: number
  requestDate: string
  onClose: () => void
  /** Có thì hộp ở chế độ sửa: *Ghi vào dòng* chỉ sửa bản đang gõ trên trang, chưa gọi máy chủ. */
  onApply?: (line: RequestLineDraft) => void
  /** Danh sách nơi gia công cho ô *NCC đề xuất*; chỉ cần ở chế độ sửa. */
  processors?: RequestOption[]
  /** Số tiến độ của dòng đã lưu; chỉ truyền ở trang chi tiết khi chỉ xem. */
  progress?: { requestCode: string; approved: boolean } & Pick<
    ProductionRequestLine,
    | 'qty_ordered'
    | 'qty_produced'
    | 'qty_received'
    | 'qty_remaining'
    | 'qty_skipped'
    | 'label_approval_text'
    | 'packaging_survey_text'
    | 'label_plan_text'
    | 'semi_plan_text'
  >
}

/**
 * Popup dòng của Yêu cầu sản xuất (M4, plan điều 60): nhóm có tiêu đề. Sửa được mọi ô gõ được ở bảng, kể cả ngày yêu cầu
 * sẵn kho và NCC đề xuất; ô lấy từ danh mục là chữ thường. Chỉ xem thì ô trống ghi *Chưa ghi*; nhóm *Tiến độ* chỉ có khi
 * yêu cầu đã duyệt.
 */
export function RequestLineDialog({
  line,
  lineNumber,
  requestDate,
  onClose,
  onApply,
  processors = [],
  progress,
}: RequestLineDialogProps) {
  const [draft, setDraft] = useState(line)
  const [dateInvalid, setDateInvalid] = useState(false)
  //  Giữ dòng cuối cùng trong lúc hộp chạy hiệu ứng đóng, kẻo thân hộp trống một nhịp.
  if (useHasChanged(line) && line) {
    setDraft(line)
    setDateInvalid(false)
  }

  if (!draft) return null

  const editable = Boolean(onApply)
  const unit = draft.unit_name.toLowerCase()
  const remainder = cartonRemainderText(draft)
  const days = leadDays(requestDate, draft.need_date)
  const patch = (values: Partial<RequestLineDraft>) => setDraft({ ...draft, ...values })

  const summary = progress
    ? `SL yêu cầu ${formatQuantity(draft.qty)} · Đã lên đơn ${formatQuantity(progress.qty_ordered)} · Đã nhận về ${formatQuantity(progress.qty_received)} · ${progress.requestCode}`
    : `${formatQuantity(draft.qty_carton)} thùng · ${formatQuantity(draft.qty)} ${unit || 'chai, gói'}`

  const textField = ({ key, label, maxLength }: (typeof REQUEST_TEXT_FIELDS)[number]) =>
    editable ? (
      <EditField key={key} id={`request-line-${key}`} label={label}>
        <Input
          id={`request-line-${key}`}
          value={draft[key]}
          maxLength={maxLength}
          onChange={(event) => patch({ [key]: event.target.value })}
        />
      </EditField>
    ) : (
      <PlainField key={key} label={label}>
        {draft[key]}
      </PlainField>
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

        <div className="-mx-6 min-h-0 flex-1 space-y-5 overflow-y-auto px-6 pb-1">
          {progress?.approved && (
            <FieldGroup title="Tiến độ">
              <PlainField label="Đã lên đơn">{formatQuantity(progress.qty_ordered)}</PlainField>
              <PlainField label="NCC đã làm">{formatQuantity(progress.qty_produced)}</PlainField>
              <PlainField label="Đã nhận về">{formatQuantity(progress.qty_received)}</PlainField>
              <PlainField label="Còn chờ lên đơn">{formatQuantity(progress.qty_remaining)}</PlainField>
              {Number(progress.qty_skipped) > 0 && (
                <PlainField label="Đã bỏ, không lên đơn">{formatQuantity(progress.qty_skipped)}</PlainField>
              )}
              {/*  Bốn ô ghi trên dòng đơn hàng, đồng bộ về (plan 0.14 điều 59, L05): chỉ chữ. */}
              <PlainField label="Trạng thái NCC duyệt nhãn" emptyText="Chưa có">
                {progress.label_approval_text}
              </PlainField>
              <PlainField label="Khảo sát VTBB" emptyText="Chưa có">
                {progress.packaging_survey_text}
              </PlainField>
              <PlainField label="Đã dự trù nhãn, mã yêu cầu">{progress.label_plan_text}</PlainField>
              <PlainField label="Đã dự trù BTP, mã yêu cầu">{progress.semi_plan_text}</PlainField>
            </FieldGroup>
          )}

          <FieldGroup title="Số lượng và ngày">
            {editable ? (
              <>
                <EditField id="request-line-pack-size" label={`Quy cách thùng (${unit || 'chai, gói'} một thùng)`}>
                  <NumberInput
                    id="request-line-pack-size"
                    value={draft.pack_size}
                    decimals={false}
                    onChange={(value) => setDraft(setPackSize(draft, value))}
                  />
                  {draft.pack_size <= 0 && <p className="text-xs text-amber-700 dark:text-amber-400">Chưa có quy cách</p>}
                </EditField>
                <EditField id="request-line-qty-carton" label="SL thành phẩm (thùng)">
                  <NumberInput
                    id="request-line-qty-carton"
                    value={draft.qty_carton}
                    maxDecimals={3}
                    onChange={(value) => setDraft(setCartonQty(draft, value))}
                  />
                  {remainder && <p className="text-xs text-muted-foreground">{remainder}</p>}
                </EditField>
                <EditField id="request-line-qty" label="SL thành phẩm (chai, gói)">
                  <NumberInput
                    id="request-line-qty"
                    value={draft.qty}
                    maxDecimals={3}
                    onChange={(value) => setDraft(setBottleQty(draft, value))}
                  />
                </EditField>
                <EditField id="request-line-need-date" label="Ngày yêu cầu sẵn kho NCC">
                  <DateCellInput
                    id="request-line-need-date"
                    value={draft.need_date}
                    onChange={(value) => patch({ need_date: value })}
                    onInvalidChange={setDateInvalid}
                  />
                  {dateInvalid && <p className="text-xs text-destructive">Ngày không hợp lệ</p>}
                </EditField>
                <EditField id="request-line-processor" label="NCC đề xuất, mong muốn">
                  <SearchSelect
                    clearable
                    value={draft.wish_processor_id ? String(draft.wish_processor_id) : ''}
                    options={processors.map((processor) => ({
                      value: String(processor.id),
                      label: processor.name,
                      hint: processor.code,
                    }))}
                    placeholder="Chọn nơi gia công"
                    ariaLabel="NCC đề xuất, mong muốn"
                    className="w-full"
                    onChange={(value) =>
                      patch({
                        wish_processor_id: value ? Number(value) : null,
                        wish_processor_name: processors.find((processor) => String(processor.id) === value)?.name ?? '',
                      })
                    }
                  />
                </EditField>
              </>
            ) : (
              <>
                <PlainField label="Quy cách thùng" emptyText="Chưa có quy cách">
                  {draft.pack_size > 0 && `${formatQuantity(draft.pack_size)} ${unit} một thùng`}
                </PlainField>
                <PlainField label="SL thành phẩm (thùng)">
                  {formatQuantity(draft.qty_carton)}
                  {remainder && <span className="ml-2 text-xs font-normal text-muted-foreground">{remainder}</span>}
                </PlainField>
                <PlainField label="SL thành phẩm (chai, gói)">{formatQuantity(draft.qty)}</PlainField>
                <PlainField label="Ngày yêu cầu sẵn kho NCC">{draft.need_date && formatDate(draft.need_date)}</PlainField>
                <PlainField label="NCC đề xuất, mong muốn">{draft.wish_processor_name}</PlainField>
              </>
            )}
            <PlainField label="Số ngày sản xuất" emptyText="Chưa có">
              {days !== null && `${days} ngày`}
            </PlainField>
          </FieldGroup>

          <FieldGroup title="Thông tin thêm">
            {editable ? (
              <EditField id="request-line-kind" label="Loại yêu cầu">
                <Select value={String(draft.request_kind)} onValueChange={(next) => patch({ request_kind: Number(next) })}>
                  <SelectTrigger id="request-line-kind" className="w-full">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    {REQUEST_KIND_OPTIONS.map((option) => (
                      <SelectItem key={option.value} value={String(option.value)}>
                        {option.label}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </EditField>
            ) : (
              <PlainField label="Loại yêu cầu">{requestKindLabel(draft.request_kind)}</PlainField>
            )}
            {REQUEST_TEXT_FIELDS.map(textField)}
            {editable ? (
              <EditField id="request-line-price" label={PRICE_LABEL}>
                <NumberInput
                  id="request-line-price"
                  value={draft.min_sale_price}
                  maxDecimals={4}
                  onChange={(value) => patch({ min_sale_price: value })}
                />
              </EditField>
            ) : (
              <PlainField label={PRICE_LABEL}>{draft.min_sale_price > 0 && formatUnitPrice(draft.min_sale_price)}</PlainField>
            )}
            {editable ? (
              <EditField id="request-line-note" label="Yêu cầu khác" full>
                <Textarea
                  id="request-line-note"
                  rows={2}
                  value={draft.note}
                  maxLength={500}
                  onChange={(event) => patch({ note: event.target.value })}
                />
              </EditField>
            ) : (
              <PlainField label="Yêu cầu khác" full multiline>
                {draft.note}
              </PlainField>
            )}
          </FieldGroup>

          <FieldGroup title="Từ danh mục sản phẩm">
            <PlainField label="Mã hàng">{draft.product_code}</PlainField>
            <PlainField label="Phân loại">{draft.category_name}</PlainField>
            <PlainField label="Tên hàng" full>
              {draft.product_name}
            </PlainField>
            <PlainField label="Tên pháp lý">{draft.legal_name}</PlainField>
            <PlainField label="ĐVT">{draft.unit_name}</PlainField>
          </FieldGroup>
        </div>

        <DialogFooter className="shrink-0">
          <Button type="button" variant="outline" onClick={onClose}>
            Đóng
          </Button>
          {onApply && (
            <Button
              type="button"
              disabled={dateInvalid}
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

function EditField({ id, label, full, children }: { id: string; label: string; full?: boolean; children: ReactNode }) {
  return (
    <div className={cn('min-w-0 space-y-1.5', full && 'col-span-full')}>
      <Label htmlFor={id}>{label}</Label>
      {children}
    </div>
  )
}
