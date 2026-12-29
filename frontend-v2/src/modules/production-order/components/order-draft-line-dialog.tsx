import { useState } from 'react'

import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Label } from '@/shared/ui/label'
import { NumberInput } from '@/shared/ui/number-input'
import { Textarea } from '@/shared/ui/textarea'
import { useHasChanged } from '@/shared/hooks/use-has-changed'
import { formatUnitPrice } from '@/shared/utils/format-money'
import type { ProductionOrderDetail } from '../types/production-order'
import { packText, typeBottles, typeCartons, typePackSize, type OrderLineDraft } from '../utils/order-line-draft'
import { FieldGroup, PlainField } from './detail-fields'
import type { LinePriceAccess } from './order-form-lines-table'
import { DraftCheckFields } from './order-line-checks'
import { LineMilestones, LineProgress, LineQtyFacts } from './order-line-progress'
import { CatalogSection, RequestInfoSection } from './order-line-sections'

/**
 * Popup dòng của đơn nháp và trang tạo (plan điều 67, bản mẫu 2.6 ofPop): mở được cả khi dòng chưa lưu. *Ghi vào dòng* chỉ
 * sửa bản đang gõ trên trang, bấm *Lưu* của trang mới gửi máy chủ; *Đóng* thì bỏ những gì vừa gõ trong hộp. Bộ trường
 * bằng đúng popup của đơn đã gửi (`OrderLineDialog`, plan điều 74); lần nhập kho chỉ ghi được sau khi đơn đã gửi duyệt.
 */
export function OrderDraftLineDialog({
  line,
  lineNumber,
  order,
  price,
  onApply,
  onClose,
}: {
  /** Dòng đang mở; null là đóng. */
  line: OrderLineDraft | null
  lineNumber: number
  /** Đơn đã lưu; trang tạo thì chưa có. */
  order?: ProductionOrderDetail
  price: LinePriceAccess
  onApply: (line: OrderLineDraft) => void
  onClose: () => void
}) {
  const [draft, setDraft] = useState(line)
  //  Chỉ chép lúc MỞ (hoặc sang dòng khác): trang vẽ lại giữa chừng không được đè chữ đang gõ trong hộp. Lúc đóng thì giữ
  //  dòng cuối cho hết hiệu ứng.
  const [shownNumber, setShownNumber] = useState(lineNumber)
  if (useHasChanged(line?.key ?? null) && line) {
    setDraft(line)
    setShownNumber(lineNumber)
  }
  if (!draft) return null

  const unit = draft.unit_name.toLowerCase() || 'chai, gói'
  const saved = order?.lines.find((item) => item.id === draft.id)
  const sent = draft.qty_ordered + draft.qty_sample
  const number = (id: string, label: string, value: number, onChange: (value: number) => void, decimals = true, maxDecimals?: number) => (
    <div className="min-w-0">
      <Label className="mb-1.5" htmlFor={id}>
        {label}
      </Label>
      <NumberInput id={id} value={value} decimals={decimals} maxDecimals={maxDecimals} onChange={onChange} />
    </div>
  )

  return (
    <Dialog open={line !== null} onOpenChange={(open) => !open && onClose()}>
      <DialogContent
        className="sm:max-w-4xl"
        //  Đang gõ dở mà lỡ bấm ra ngoài thì hộp ở yên; bỏ thật thì bấm Đóng.
        onInteractOutside={(event) => {
          if (line && draft !== line) event.preventDefault()
        }}
        //  Không tự đặt con trỏ vào ô số đầu tiên: lỡ phím là đè mất số thùng.
        onOpenAutoFocus={(event) => {
          event.preventDefault()
          ;(event.currentTarget as HTMLElement).focus({ preventScroll: true })
        }}
      >
        <DialogHeader>
          <DialogTitle>
            Dòng {shownNumber}: {[draft.product_code, draft.product_name].filter(Boolean).join(', ') || 'chưa chọn mã hàng'}
          </DialogTitle>
          <DialogDescription>Ghi vào dòng xong vẫn phải bấm Lưu ở đầu trang.</DialogDescription>
        </DialogHeader>

        <div className="space-y-2">
          <LineMilestones
            order={order}
            needDate={draft.need_date}
            lastReturn={Number(saved?.qty_received) > 0 ? order?.last_return_date : null}
          />
          <p className="text-xs text-muted-foreground">
            {order ? 'Ba ngày của nơi gia công sửa ở Thông tin chung của đơn.' : 'Ba ngày của nơi gia công ghi được sau khi lưu đơn.'}
          </p>
        </div>
        <LineProgress line={saved} sent={sent} ordered={draft.qty_ordered} />

        <FieldGroup title={price.show ? 'Số lượng và giá' : 'Số lượng'} className="lg:grid-cols-5">
          {number('draft-line-carton', 'Thùng', draft.qty_carton, (value) => setDraft(typeCartons(draft, value)))}
          {number('draft-line-pack', `Quy cách (${unit}/thùng)`, draft.pack_size, (value) => setDraft(typePackSize(draft, value)), false)}
          <div className="min-w-0">
            {number('draft-line-qty', `Số đặt (${unit})`, draft.qty_ordered, (value) => setDraft(typeBottles(draft, value)))}
            <p className="mt-1 text-xs text-muted-foreground">{packText(draft.qty_ordered, draft.pack_size)}</p>
          </div>
          {number('draft-line-sample', `Mẫu Lab (${unit})`, draft.qty_sample, (value) => setDraft({ ...draft, qty_sample: value }))}
          {price.edit
            ? number('draft-line-price', 'Đơn giá gia công', draft.unit_price, (value) => setDraft({ ...draft, unit_price: value }), true, 4)
            : price.show && (
                <PlainField label="Đơn giá gia công" emptyText="Chưa có">
                  {draft.unit_price > 0 && formatUnitPrice(draft.unit_price)}
                </PlainField>
              )}
          <LineQtyFacts line={saved} sent={sent} unit={unit} />
        </FieldGroup>

        <FieldGroup title="Nhãn và vật tư bao bì" aside="Chưa có thì để sau, ghi được bất cứ lúc nào" className="lg:grid-cols-4">
          <DraftCheckFields values={draft.checks} editable={draft.can_set_checks} onChange={(checks) => setDraft({ ...draft, checks })} />
        </FieldGroup>

        <FieldGroup title={`Nhập kho nhiều lần (${draft.receipt_count} lần)`} className="sm:grid-cols-1">
          {/*  Đơn bị trả lại mà đã có lần nhập thì trang vẫn có thẻ Nhập kho để xem và ghi tiếp. */}
          <p className="text-sm text-muted-foreground">
            {draft.receipt_count > 0
              ? 'Xem và ghi thêm ở thẻ Nhập kho của đơn.'
              : 'Chưa có lần nhập kho nào. Ghi được sau khi đơn đã gửi duyệt.'}
          </p>
        </FieldGroup>

        <FieldGroup title="Ghi chú của Sản xuất" className="sm:grid-cols-1">
          <Textarea
            aria-label="Ghi chú của Sản xuất"
            rows={2}
            maxLength={500}
            placeholder="Ghi riêng cho sản phẩm này trong đơn"
            value={draft.note}
            onChange={(event) => setDraft({ ...draft, note: event.target.value })}
          />
        </FieldGroup>

        <RequestInfoSection line={draft} />
        <CatalogSection line={draft} />

        <DialogFooter>
          <Button type="button" variant="outline" onClick={onClose}>
            Đóng
          </Button>
          <Button
            type="button"
            onClick={() => {
              onApply(draft)
              onClose()
            }}
          >
            Ghi vào dòng
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
