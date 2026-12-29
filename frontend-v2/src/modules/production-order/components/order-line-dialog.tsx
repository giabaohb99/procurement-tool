import { useRef, useState } from 'react'

import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Label } from '@/shared/ui/label'
import { NumberInput } from '@/shared/ui/number-input'
import { Progress } from '@/shared/ui/progress'
import { Skeleton } from '@/shared/ui/skeleton'
import { Textarea } from '@/shared/ui/textarea'
import { cn } from '@/shared/utils/cn'
import { canEditOrderDate, type OrderDateKey } from '../config/order-dates'
import { useOrderLine } from '../hooks/use-production-orders'
import { useLineReceipts, useReceiptMutations } from '../hooks/use-production-receipts'
import type { OrderDatesPatch, OrderLinePackage, ProductionOrderDetail } from '../types/production-order'
import { formatQty } from '../utils/format-qty'
import { hasLineChecks } from '../utils/order-line-checks'
import { packText } from '../utils/order-line-draft'
import { percentOf } from '../utils/progress-percent'
import { AutoSaveMark, FieldGroup, PlainField } from './detail-fields'
import { MilestoneTimeline, type Milestone } from './milestone-timeline'
import { OrderDateInput } from './order-date-input'
import { OrderLineCheckFields } from './order-line-checks'
import { CatalogSection, RequestInfoSection } from './order-line-sections'
import { ProductionReceiptEditor, type ProductionReceiptEditorHandle } from './production-receipt-editor'

interface OrderLineDialogProps {
  order: ProductionOrderDetail
  /** Dòng đang mở; null là đóng. */
  lineId: number | null
  onPatchDates: (patch: OrderDatesPatch) => Promise<unknown>
  onClose: () => void
}

const PRODUCE_LABEL: Record<OrderLinePackage['produce_label'], string> = {
  under: 'Chưa SX hết',
  exact: 'SX đủ',
  over: 'SX vượt',
}

/**
 * M8 *Popup dòng đơn* của dòng đã lưu (hợp đồng 7.1; bày theo plan điều 62, 66, 68). Thứ tự đọc: Thời gian, Tiến độ, Số
 * lượng, Nhãn và vật tư bao bì, Nhập kho nhiều lần, Ghi chú của Sản xuất, rồi hai nhóm chỉ xem.
 *
 * Bảng *Nhập kho nhiều lần* (`ProductionReceiptEditor`) là cửa đóng duy nhất: Đóng, Lưu, nút x, Esc, bấm ra ngoài đều gọi
 * `requestClose()`; có thay đổi (lần nhập, số đặt, số mẫu) thì bảng hỏi một lần rồi lưu cả lượt. Ngày mốc, bốn ô nhãn và
 * ghi chú tự lưu, không đi qua câu hỏi đó.
 */
export function OrderLineDialog({ order, lineId, onPatchDates, onClose }: OrderLineDialogProps) {
  const editorRef = useRef<ProductionReceiptEditorHandle>(null)
  const { data: loaded, isLoading } = useOrderLine(order.id, lineId)
  //  Lúc hộp đang đóng (lineId vừa về null) vẫn vẽ dòng cũ cho hết hiệu ứng, không nháy chữ Đang tải.
  const lastRef = useRef<OrderLinePackage | undefined>(undefined)
  if (loaded) lastRef.current = loaded
  const line = lineId === null ? lastRef.current : loaded
  const requestClose = () => (editorRef.current ? editorRef.current.requestClose() : onClose())

  return (
    <Dialog open={lineId !== null} onOpenChange={(open) => !open && requestClose()}>
      <DialogContent
        className="sm:max-w-6xl"
        //  Ô gõ được đầu tiên là ô ngày: để hộp tự đặt con trỏ vào đó thì vừa mở popup đã sổ lịch.
        onOpenAutoFocus={(event) => {
          event.preventDefault()
          ;(event.currentTarget as HTMLElement).focus()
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
          <LineBody
            key={line.id}
            line={line}
            order={order}
            editorRef={editorRef}
            onPatchDates={onPatchDates}
            onClose={onClose}
          />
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
  onClose,
}: {
  line: OrderLinePackage
  order: ProductionOrderDetail
  editorRef: React.RefObject<ProductionReceiptEditorHandle | null>
  onPatchDates: (patch: OrderDatesPatch) => Promise<unknown>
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
  const requestClose = () => (editorRef.current ? editorRef.current.requestClose() : onClose())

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

      <FieldGroup
        title="Tiến độ"
        aside={Number(line.qty_produced) > 0 && <Badge variant="outline">{PRODUCE_LABEL[line.produce_label]}</Badge>}
        className="sm:grid-cols-1"
      >
        <ProgressLine label="Đã sản xuất" value={line.qty_produced} total={line.qty_sent} />
        <ProgressLine label="Có hóa đơn" value={line.qty_invoiced} total={line.qty_sent} />
        <ProgressLine label="Đã nhận về" value={line.qty_received} total={line.qty_ordered} />
      </FieldGroup>

      <FieldGroup title="Số lượng" className="lg:grid-cols-3">
        {canQty ? (
          <div className="min-w-0">
            <Label className="mb-1.5" htmlFor="line-qty-ordered">
              SL đặt ({unit})
            </Label>
            <NumberInput
              id="line-qty-ordered"
              aria-label="SL đặt"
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
          <PlainField label={`SL đặt (${unit})`}>
            {formatQty(line.qty_ordered)}
            <span className="ml-2 text-xs font-normal text-muted-foreground">{packText(ordered, line.pack_size)}</span>
          </PlainField>
        )}
        {canSample ? (
          <div className="min-w-0">
            <Label className="mb-1.5" htmlFor="line-qty-sample">
              SL mẫu Lab ({unit})
            </Label>
            <NumberInput id="line-qty-sample" aria-label="SL mẫu Lab" value={qtySample} onChange={setQtySample} />
          </div>
        ) : (
          <PlainField label={`SL mẫu Lab (${unit})`}>{formatQty(line.qty_sample)}</PlainField>
        )}
        <PlainField label="Gửi NCC">
          {formatQty(qtyOrdered + qtySample)} {unit}
          <span className="ml-2 text-xs font-normal text-muted-foreground">đặt cộng mẫu</span>
        </PlainField>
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
        <Button type="button" variant="outline" onClick={requestClose}>
          Đóng
        </Button>
        {(line.can_edit_receipts || canQty || canSample) && (
          <Button type="button" onClick={requestClose}>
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
    canEditOrderDate(order, field) ? <OrderDateInput size="sm" order={order} field={field} onPatchDates={onPatchDates} /> : undefined
  const items: Milestone[] = [
    { key: 'sent', label: 'Gửi NCC', date: order.sent_date, kind: 'done', control: control('sent_date') },
    { key: 'material', label: 'NCC đủ NVL', date: order.material_ready_date, kind: 'done', control: control('material_ready_date') },
    //  Ngày nhận về lấy từ các lần nhập *Nhận về kho* của chính dòng này.
    { key: 'received', label: 'Nhận gần nhất', date: lastReturn, kind: 'done', note: receivedNote(line) },
    { key: 'expected', label: 'Dự kiến có hàng', date: order.expected_date, kind: 'plan', control: control('expected_date') },
    ...(line.need_date ? [{ key: 'need', label: 'Yêu cầu sẵn kho', date: line.need_date, kind: 'target' as const }] : []),
  ]
  const editable = (['sent_date', 'material_ready_date', 'expected_date'] as const).some((field) => canEditOrderDate(order, field))
  return (
    <div className="space-y-2">
      <MilestoneTimeline items={items} />
      {editable && (
        <p className="text-xs text-muted-foreground">
          Bấm vào ngày để sửa, máy tự lưu. Ba ngày này dùng chung cho cả đơn và tự đồng bộ sang yêu cầu.
        </p>
      )}
    </div>
  )
}

function receivedNote(line: OrderLinePackage): string | undefined {
  return Number(line.qty_received) > 0
    ? `${formatQty(line.qty_received)}/${formatQty(line.qty_ordered)} ${line.unit_name.toLowerCase()}`
    : undefined
}

/** Một dòng tiến độ: tên, thanh, số trên số và phần trăm; đủ 100% thì thanh xanh lá. */
function ProgressLine({ label, value, total }: { label: string; value: string; total: string }) {
  const percent = percentOf(value, total)
  return (
    <div className="grid grid-cols-[7rem_1fr_auto] items-center gap-3 text-sm">
      <span className="text-muted-foreground">{label}</span>
      <Progress
        value={Math.min(100, percent)}
        aria-label={label}
        className={cn('h-2', percent >= 100 && '[&_[data-slot=progress-indicator]]:bg-emerald-600')}
      />
      <span className="min-w-36 text-right tabular-nums">
        {formatQty(value)}/{formatQty(total)} · {percent}%
      </span>
    </div>
  )
}

/** *Ghi chú của Sản xuất* cho riêng dòng này (điều 61, L23): tự lưu khi rời ô. */
function LineNote({ orderId, line, editable }: { orderId: number; line: OrderLinePackage; editable: boolean }) {
  const saved = line.note ?? ''
  const { saveQty } = useReceiptMutations(orderId, line.id)
  const [text, setText] = useState(saved)
  const [error, setError] = useState('')
  return (
    <FieldGroup title="Ghi chú của Sản xuất" aside={editable && <AutoSaveMark />} className="sm:grid-cols-1">
      {editable ? (
        <div>
          <Textarea
            aria-label="Ghi chú của Sản xuất"
            rows={2}
            maxLength={500}
            placeholder="Ghi riêng cho sản phẩm này trong đơn"
            value={text}
            aria-invalid={Boolean(error)}
            className={cn(error && 'border-destructive')}
            onChange={(event) => {
              setText(event.target.value)
              setError('')
            }}
            onBlur={() => {
              const next = text.trim()
              if (next === saved.trim()) return
              void saveQty.mutateAsync({ note: next }).catch(() => setError('Chưa lưu được. Chữ vẫn giữ trong ô, rời ô lần nữa để lưu lại.'))
            }}
          />
          {error && <p className="mt-1 text-xs text-destructive">{error}</p>}
        </div>
      ) : (
        <PlainField label="Ghi riêng cho sản phẩm này" multiline>
          {saved}
        </PlainField>
      )}
    </FieldGroup>
  )
}
