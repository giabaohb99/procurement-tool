import { useRef, useState } from 'react'

import { Button } from '@/shared/ui/button'
import { confirm } from '@/shared/ui/confirm-dialog'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Label } from '@/shared/ui/label'
import { NumberInput } from '@/shared/ui/number-input'
import { Skeleton } from '@/shared/ui/skeleton'
import { Textarea } from '@/shared/ui/textarea'
import { cn } from '@/shared/utils/cn'
import { formatUnitPrice } from '@/shared/utils/format-money'
import { AutoSaveScopeContext, useAutoSave, useAutoSaveGuard } from '../hooks/use-auto-save'
import { useOrderLine } from '../hooks/use-production-orders'
import { useReceiptMutations } from '../hooks/use-production-receipts'
import type { OrderDatesPatch, OrderLinePackage, ProductionOrderDetail } from '../types/production-order'
import { formatQty } from '../utils/format-qty'
import { hasLineChecks } from '../utils/order-line-checks'
import { packText } from '../utils/order-line-draft'
import { AutoSaveError, AutoSaveMark, FieldGroup, PlainField } from './detail-fields'
import { LinePriceInput } from './line-price-input'
import { OrderLineCheckFields } from './order-line-checks'
import { BomField, FigureField, LineDatesGroup, LineProgressGroup, SubtotalField } from './order-line-figures'
import { CatalogSection, RequestInfoSection } from './order-line-sections'

interface OrderLineDialogProps {
  order: ProductionOrderDetail
  /** Dòng đang mở; null là đóng. */
  lineId: number | null
  canEditPrice?: boolean
  onPatchDates: (patch: OrderDatesPatch) => Promise<unknown>
  onClose: () => void
}

/**
 * Popup chi tiết của một sản phẩm trong đơn: ĐỦ mọi cột của bảng Sản phẩm cộng phần bảng không chứa hết (chủ dự án 31/12). Các bảng
 * con (nhập kho, định mức, lịch sử đổi ngày) nằm ngoài trang, không lặp trong hộp.
 */
export function OrderLineDialog({ order, lineId, canEditPrice = false, onPatchDates, onClose }: OrderLineDialogProps) {
  /** Số đặt, số mẫu đang gõ mà chưa lưu; đóng thì hỏi. */
  const dirtyRef = useRef(false)
  const { data: loaded, isLoading } = useOrderLine(order.id, lineId)
  //  Lúc hộp đang đóng (lineId vừa về null) vẫn vẽ dòng cũ cho hết hiệu ứng, không nháy chữ Đang tải.
  const lastRef = useRef<OrderLinePackage | undefined>(undefined)
  if (loaded) lastRef.current = loaded
  const line = lineId === null ? lastRef.current : loaded
  const { scope, guard } = useAutoSaveGuard()
  /** Mọi cách đóng đều qua đây: xét ô tự lưu trước, rồi tới số lượng chưa lưu. */
  const requestClose = () =>
    guard(async () => {
      if (dirtyRef.current && !(await confirm({ title: 'Bỏ số vừa sửa?', message: 'Số đặt hoặc số mẫu vừa sửa chưa được lưu.', confirmLabel: 'Bỏ', cancelLabel: 'Quay lại lưu' }))) return
      dirtyRef.current = false
      onClose()
    })

  return (
    <Dialog open={lineId !== null} onOpenChange={(open) => !open && requestClose()}>
      <DialogContent
        className="sm:max-w-4xl"
        //  Ô gõ được đầu tiên là ô ngày: để hộp tự đặt con trỏ vào đó thì vừa mở popup đã sổ lịch.
        onOpenAutoFocus={(event) => {
          event.preventDefault()
          ;(event.currentTarget as HTMLElement).focus({ preventScroll: true })
        }}
      >
        {(lineId !== null && isLoading) || !line ? (
          <>
            <DialogHeader>
              <DialogTitle>Chi tiết dòng</DialogTitle>
              <DialogDescription>Đang tải...</DialogDescription>
            </DialogHeader>
            <Skeleton className="h-64 w-full" />
          </>
        ) : (
          <AutoSaveScopeContext value={scope}>
            <LineBody
              key={line.id}
              line={line}
              order={order}
              dirtyRef={dirtyRef}
              canEditPrice={canEditPrice}
              onPatchDates={onPatchDates}
              onRequestClose={requestClose}
              onClose={onClose}
            />
          </AutoSaveScopeContext>
        )}
      </DialogContent>
    </Dialog>
  )
}

function LineBody({
  line,
  order,
  dirtyRef,
  canEditPrice,
  onPatchDates,
  onRequestClose,
  onClose,
}: {
  line: OrderLinePackage
  order: ProductionOrderDetail
  dirtyRef: React.RefObject<boolean>
  canEditPrice: boolean
  onPatchDates: (patch: OrderDatesPatch) => Promise<unknown>
  /** Nút *Đóng*, *Lưu*: đi cùng cửa với dấu x, Esc. */
  onRequestClose: () => void
  /** Đóng thật, sau khi đã lưu. */
  onClose: () => void
}) {
  const ordered = Number(line.qty_ordered)
  const sample = Number(line.qty_sample)
  const [qtyOrdered, setQtyOrdered] = useState(ordered)
  const [qtySample, setQtySample] = useState(sample)
  //  Đơn còn nháp thì số lượng, ghi chú là của bản đang gõ ở bảng sản phẩm: ở đây chỉ xem số đã lưu, kẻo hai nơi giữ hai số.
  const onPageDraft = Boolean(order.actions.can_edit)
  const canQty = line.can_edit_qty && !onPageDraft
  const canSample = line.can_edit_sample && !onPageDraft
  const unit = line.unit_name.toLowerCase()
  const row = order.lines.find((item) => item.id === line.id)
  //  Máy chủ không trả đơn giá cho người không xem được giá.
  const price = row?.unit_price
  const { saveQty } = useReceiptMutations(order.id, line.id)
  const changed = qtyOrdered !== ordered || qtySample !== sample
  dirtyRef.current = changed
  const submit = async () => {
    if (qtyOrdered <= 0) return
    try {
      if (changed) await saveQty.mutateAsync({ ...(qtyOrdered !== ordered && { qty_ordered: String(qtyOrdered) }), ...(qtySample !== sample && { qty_sample: String(qtySample) }) })
      dirtyRef.current = false
      onClose()
    } catch {
      // Lỗi máy chủ đã được báo, giữ hộp để sửa.
    }
  }

  return (
    <>
      <DialogHeader>
        <DialogTitle>
          {line.product_code} · {line.product_name}
        </DialogTitle>
        <DialogDescription>
          {`${order.code} · ${order.processor_name}`}
        </DialogDescription>
      </DialogHeader>

      <CatalogSection line={line} />
      <FieldGroup title={price === undefined ? 'Số lượng' : 'Số lượng và giá'} className="lg:grid-cols-3">
        <PlainField label="Thùng">{line.pack_size > 0 && formatQty(Math.round((qtyOrdered / line.pack_size) * 1000) / 1000)}</PlainField>
        <PlainField label={`Quy cách (${unit}/thùng)`}>{line.pack_size > 0 && line.pack_size}</PlainField>
        {canQty ? (
          <div className="min-w-0">
            <Label className="mb-1.5" htmlFor="line-qty-ordered">
              Số đặt ({unit})
            </Label>
            <NumberInput
              id="line-qty-ordered"
              aria-label="Số đặt"
              value={qtyOrdered}
              className={qtyOrdered <= 0 ? 'border-destructive' : undefined}
              onChange={setQtyOrdered}
            />
            {qtyOrdered <= 0 && <p className="mt-1 text-xs text-destructive">Số đặt phải lớn hơn 0</p>}
            {/*  Hạ số đặt dưới số đã nhận về thì nhắc, không chặn (điều 61, L13). */}
            {qtyOrdered > 0 && qtyOrdered < Number(line.qty_received) && (
              <p className="mt-1 text-xs text-amber-700 dark:text-amber-400">
                Thấp hơn số đã nhận về ({formatQty(line.qty_received)}), vẫn lưu được
              </p>
            )}
            <p className="mt-1 text-xs text-muted-foreground">
              {packText(qtyOrdered, line.pack_size)}. Sửa được kể cả sau khi đã gửi nơi gia công, không phải duyệt lại; máy ghi
              nhật ký.
            </p>
          </div>
        ) : (
          <PlainField label={`Số đặt (${unit})`}>
            {formatQty(line.qty_ordered)}
            <span className="ml-2 text-xs font-normal text-muted-foreground">{packText(ordered, line.pack_size)}</span>
          </PlainField>
        )}
        {canSample ? (
          <div className="min-w-0">
            <Label className="mb-1.5" htmlFor="line-qty-sample">
              Mẫu Lab ({unit})
            </Label>
            <NumberInput id="line-qty-sample" aria-label="Mẫu Lab" value={qtySample} onChange={setQtySample} />
          </div>
        ) : (
          <PlainField label={`Mẫu Lab (${unit})`}>{formatQty(line.qty_sample)}</PlainField>
        )}
        <BomField line={{ kind: 'order', id: line.id, requestLineId: line.request_line_id, productId: line.product_id }} readOnly label="Định mức trong chi tiết" />
        <PlainField label="Gửi nơi gia công (đặt cộng mẫu)">
          {formatQty(qtyOrdered + qtySample)} {unit}
        </PlainField>
        {price !== undefined && (
          <>
            {canEditPrice ? (
              <FigureField label="Đơn giá gia công">
                <LinePriceInput orderId={order.id} lineId={line.id} label="Đơn giá gia công trong chi tiết" price={price} />
              </FigureField>
            ) : (
              <PlainField label="Đơn giá gia công" emptyText="Chưa có">
                {price !== null && formatUnitPrice(price)}
              </PlainField>
            )}
            <SubtotalField price={price} qty={qtyOrdered} />
          </>
        )}
      </FieldGroup>

      <LineDatesGroup order={order} lineId={line.id} needDate={line.need_date} onPatchDates={onPatchDates} />
      <LineProgressGroup line={row ?? line} ordered={ordered} sample={sample} unit={unit} />

      {hasLineChecks(line) && (
        <FieldGroup title="Nhãn và vật tư bao bì" aside="Tự đồng bộ sang yêu cầu" className="lg:grid-cols-3">
          <OrderLineCheckFields
            orderId={order.id}
            lineId={line.id}
            values={line}
            editable={line.can_set_checks ?? []}
            idPrefix="line-check"
          />
        </FieldGroup>
      )}

      <LineNote orderId={order.id} line={line} editable={canQty} />
      <RequestInfoSection line={line} />

      <DialogFooter>
        <Button type="button" variant="outline" onClick={onRequestClose}>
          Đóng
        </Button>
        {(canQty || canSample) && (
          <Button type="button" disabled={!changed || qtyOrdered <= 0 || saveQty.isPending} onClick={() => void submit()}>
            Lưu số lượng
          </Button>
        )}
      </DialogFooter>
    </>
  )
}

/** *Ghi chú của Sản xuất* cho riêng dòng này (điều 61, L23): tự lưu khi rời ô. */
function LineNote({ orderId, line, editable }: { orderId: number; line: OrderLinePackage; editable: boolean }) {
  const saved = line.note ?? ''
  const { saveQty } = useReceiptMutations(orderId, line.id)
  const [text, setText] = useState(saved)
  const state = useAutoSave((note: string) => saveQty.mutateAsync({ note }), 'note')
  return (
    <FieldGroup title="Ghi chú của Sản xuất" aside={editable && <AutoSaveMark state={state} />} className="sm:grid-cols-1">
      {editable ? (
        <div>
          <Textarea
            aria-label="Ghi chú của Sản xuất"
            rows={2}
            maxLength={500}
            placeholder="Ghi riêng cho sản phẩm này trong đơn"
            value={text}
            aria-invalid={Boolean(state.failed)}
            className={cn(state.failed && 'border-destructive')}
            onChange={(event) => setText(event.target.value)}
            onBlur={() => {
              const next = text.trim()
              if (next !== saved.trim()) state.save(next)
              else if (state.failed) state.clear()
            }}
          />
          <AutoSaveError state={state} />
        </div>
      ) : (
        <PlainField label="Ghi riêng cho sản phẩm này" multiline>
          {saved}
        </PlainField>
      )}
    </FieldGroup>
  )
}
