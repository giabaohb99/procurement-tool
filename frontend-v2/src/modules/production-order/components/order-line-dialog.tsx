import { useRef, useState } from 'react'

import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Label } from '@/shared/ui/label'
import { NumberInput } from '@/shared/ui/number-input'
import { Skeleton } from '@/shared/ui/skeleton'
import { Textarea } from '@/shared/ui/textarea'
import { cn } from '@/shared/utils/cn'
import { formatUnitPrice } from '@/shared/utils/format-money'
import { canEditOrderDate, type OrderDateKey } from '../config/order-dates'
import { AutoSaveScopeContext, useAutoSave, useAutoSaveGuard } from '../hooks/use-auto-save'
import { useOrderLine } from '../hooks/use-production-orders'
import { useLineReceipts, useReceiptMutations } from '../hooks/use-production-receipts'
import type { OrderDatesPatch, OrderLinePackage, ProductionOrderDetail } from '../types/production-order'
import { formatQty } from '../utils/format-qty'
import { hasLineChecks } from '../utils/order-line-checks'
import { packText } from '../utils/order-line-draft'
import { AutoSaveError, AutoSaveMark, FieldGroup, PlainField } from './detail-fields'
import { OrderDateInput } from './order-date-input'
import { OrderLineCheckFields } from './order-line-checks'
import { LineMilestones, LineProgress, LineQtyFacts } from './order-line-progress'
import { CatalogSection, RequestInfoSection } from './order-line-sections'
import { ProductionReceiptEditor, type ProductionReceiptEditorHandle } from './production-receipt-editor'

interface OrderLineDialogProps {
  order: ProductionOrderDetail
  /** Dòng đang mở; null là đóng. */
  lineId: number | null
  onPatchDates: (patch: OrderDatesPatch) => Promise<unknown>
  onClose: () => void
}

/**
 * M8 *Popup dòng đơn* của dòng đã lưu (hợp đồng 7.1; bày theo plan điều 62, 66, 68). Thứ tự đọc: Thời gian, Tiến độ, Số
 * lượng, Nhãn và vật tư bao bì, Nhập kho nhiều lần, Ghi chú của Sản xuất, rồi hai nhóm chỉ xem.
 *
 * Bảng *Nhập kho nhiều lần* (`ProductionReceiptEditor`) là cửa đóng duy nhất: Đóng, Lưu, nút x, Esc, bấm ra ngoài đều gọi
 * `requestClose()`; có thay đổi (lần nhập, số đặt, số mẫu) thì bảng hỏi một lần rồi lưu cả lượt. Ngày mốc, bốn ô nhãn và
 * ghi chú tự lưu, không đi qua câu hỏi đó; ô nào chưa lưu được thì `useAutoSaveGuard` hỏi trước.
 */
export function OrderLineDialog({ order, lineId, onPatchDates, onClose }: OrderLineDialogProps) {
  const editorRef = useRef<ProductionReceiptEditorHandle>(null)
  const { data: loaded, isLoading } = useOrderLine(order.id, lineId)
  //  Lúc hộp đang đóng (lineId vừa về null) vẫn vẽ dòng cũ cho hết hiệu ứng, không nháy chữ Đang tải.
  const lastRef = useRef<OrderLinePackage | undefined>(undefined)
  if (loaded) lastRef.current = loaded
  const line = lineId === null ? lastRef.current : loaded
  const { scope, guard } = useAutoSaveGuard()
  /** Mọi cách đóng đều qua đây: xét ô tự lưu trước, rồi tới bảng nhập kho. */
  const requestClose = () => guard(() => (editorRef.current ? editorRef.current.requestClose() : onClose()))

  return (
    <Dialog open={lineId !== null} onOpenChange={(open) => !open && requestClose()}>
      <DialogContent
        className="sm:max-w-6xl"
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
              editorRef={editorRef}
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
  editorRef,
  onPatchDates,
  onRequestClose,
  onClose,
}: {
  line: OrderLinePackage
  order: ProductionOrderDetail
  editorRef: React.RefObject<ProductionReceiptEditorHandle | null>
  onPatchDates: (patch: OrderDatesPatch) => Promise<unknown>
  /** Nút *Đóng*, *Lưu*: đi cùng cửa với dấu x, Esc. */
  onRequestClose: () => void
  /** Đóng thật, do bảng nhập kho gọi khi đã xong. */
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
  //  Đơn giá nằm ở bảng sản phẩm, ở đây chỉ xem; máy chủ không trả ô này cho người không xem được giá.
  const price = order.lines.find((item) => item.id === line.id)?.unit_price

  return (
    <>
      <DialogHeader>
        <DialogTitle>
          Dòng {line.line_no}: {line.product_code}, {formatQty(line.qty_ordered)} {unit}
        </DialogTitle>
        <DialogDescription>
          {line.product_name} · {order.code} · {order.processor_name}
        </DialogDescription>
      </DialogHeader>

      <LineTimeline line={line} order={order} onPatchDates={onPatchDates} />

      <LineProgress line={line} sent={ordered + sample} ordered={ordered} />

      <FieldGroup title={price === undefined ? 'Số lượng' : 'Số lượng và giá'} className="lg:grid-cols-5">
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
        {price !== undefined && (
          <PlainField label="Đơn giá gia công" emptyText="Chưa có">
            {price !== null && formatUnitPrice(price)}
          </PlainField>
        )}
        <LineQtyFacts line={line} sent={qtyOrdered + qtySample} unit={unit} />
      </FieldGroup>

      {hasLineChecks(line) && (
        <FieldGroup title="Nhãn và vật tư bao bì" aside="Tự đồng bộ sang yêu cầu" className="lg:grid-cols-4">
          <OrderLineCheckFields
            orderId={order.id}
            lineId={line.id}
            values={line}
            editable={line.can_set_checks ?? []}
            idPrefix="line-check"
          />
        </FieldGroup>
      )}

      <ProductionReceiptEditor
        ref={editorRef}
        orderId={order.id}
        lineId={line.id}
        lineLabel={`dòng ${line.line_no} của ${order.code}`}
        packSize={line.pack_size}
        canEdit={line.can_edit_receipts}
        qtyOrdered={{ from: ordered, to: qtyOrdered }}
        qtySample={{ from: sample, to: qtySample }}
        onClose={onClose}
      />

      <LineNote orderId={order.id} line={line} editable={canQty} />
      <RequestInfoSection line={line} />
      <CatalogSection line={line} />

      <DialogFooter>
        <Button type="button" variant="outline" onClick={onRequestClose}>
          Đóng
        </Button>
        {(line.can_edit_receipts || canQty || canSample) && (
          <Button type="button" onClick={onRequestClose}>
            {onPageDraft ? 'Lưu lần nhập' : 'Lưu'}
          </Button>
        )}
      </DialogFooter>
    </>
  )
}

/** Timeline của dòng; ba mốc của đơn sửa ngay trên mốc khi người xem có quyền (plan điều 68). */
function LineTimeline({
  line,
  order,
  onPatchDates,
}: {
  line: OrderLinePackage
  order: ProductionOrderDetail
  onPatchDates: (patch: OrderDatesPatch) => Promise<unknown>
}) {
  const { data: receipts } = useLineReceipts(order.id, line.id)
  const lastReturn = (receipts?.receipts ?? [])
    .filter((receipt) => receipt.kind === 4 && !receipt.is_cancelled)
    .map((receipt) => receipt.doc_date)
    .sort()
    .at(-1)
  const control = (field: OrderDateKey) =>
    canEditOrderDate(order, field) ? <MilestoneDate order={order} field={field} onPatchDates={onPatchDates} /> : undefined
  const editable = (['sent_date', 'material_ready_date', 'expected_date'] as const).some((field) => canEditOrderDate(order, field))
  return (
    <div className="space-y-2">
      {/*  Ngày nhận về lấy từ các lần nhập *Nhận về kho* của chính dòng này. */}
      <LineMilestones order={order} needDate={line.need_date} lastReturn={lastReturn} receivedNote={receivedNote(line)} control={control} />
      {editable && (
        <p className="text-xs text-muted-foreground">
          Bấm vào ngày để sửa, máy tự lưu. Ba ngày này dùng chung cho cả đơn và tự đồng bộ sang yêu cầu.
        </p>
      )}
    </div>
  )
}

/** Ô ngày ngay trên mốc: không có nhãn *Tự lưu* cạnh ô nên lúc hỏng mới hiện *Chưa lưu được*. */
function MilestoneDate({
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
      <OrderDateInput size="sm" order={order} field={field} state={state} />
      {state.failed && <AutoSaveMark state={state} />}
    </>
  )
}

function receivedNote(line: OrderLinePackage): string | undefined {
  return Number(line.qty_received) > 0
    ? `${formatQty(line.qty_received)}/${formatQty(line.qty_ordered)} ${line.unit_name.toLowerCase()}`
    : undefined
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
