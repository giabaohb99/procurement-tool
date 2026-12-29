import { useRef, useState } from 'react'

import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Label } from '@/shared/ui/label'
import { NumberInput } from '@/shared/ui/number-input'
import { Skeleton } from '@/shared/ui/skeleton'
import { formatDate } from '@/shared/utils/format-date'
import { useOrderLine } from '../hooks/use-production-orders'
import type { OrderLinePackage } from '../types/production-order'
import { formatQty } from '../utils/format-qty'
import { FieldGroup, PlainField } from './detail-fields'
import { ProductionReceiptEditor, type ProductionReceiptEditorHandle } from './production-receipt-editor'

/** Số của dòng đang gõ ở bảng sản phẩm khi đơn còn nháp: popup sửa thẳng vào đó, lưu cùng cả đơn. */
export interface LineQtyDraft {
  qty_ordered: number
  qty_sample: number
  onChange: (patch: { qty_ordered?: number; qty_sample?: number }) => void
}

interface OrderLineDialogProps {
  orderId: number
  orderCode: string
  /** Dòng đang mở; null là đóng. */
  lineId: number | null
  qtyDraft?: LineQtyDraft
  onClose: () => void
}

const PRODUCE_LABEL: Record<OrderLinePackage['produce_label'], string> = {
  under: 'Chưa SX hết',
  exact: 'SX đủ',
  over: 'SX vượt',
}

/**
 * M8 *Popup dòng đơn* (thiết kế màn hình M8, hợp đồng 7.1, plan điều 60). Nửa trên xếp nhóm có tiêu đề: ô số đặt và số
 * mẫu Lab gõ được theo `can_edit_qty`, `can_edit_sample`; số máy tính ra và số lấy từ danh mục là chữ thường. Nửa dưới:
 * bảng *Nhập kho nhiều lần* (`ProductionReceiptEditor`), cũng là cửa đóng duy nhất: Đóng, Lưu, nút x, Esc, bấm ra ngoài
 * đều gọi `requestClose()`; có thay đổi (lần nhập, số đặt, số mẫu) thì bảng hỏi một lần rồi lưu cả lượt.
 *
 * Đơn còn nháp (`qtyDraft`): số đặt, số mẫu là của bản đang gõ ở trang, lưu bằng nút Lưu của trang; lần nhập kho vẫn lưu
 * riêng tại popup vì mỗi lần nhập là một phiếu kho.
 */
export function OrderLineDialog({ orderId, orderCode, lineId, qtyDraft, onClose }: OrderLineDialogProps) {
  const editorRef = useRef<ProductionReceiptEditorHandle>(null)
  const { data: loaded, isLoading } = useOrderLine(orderId, lineId)
  //  Lúc hộp đang đóng (lineId vừa về null) vẫn vẽ dòng cũ cho hết hiệu ứng, không nháy chữ Đang tải.
  const lastRef = useRef<OrderLinePackage | undefined>(undefined)
  if (loaded) lastRef.current = loaded
  const line = lineId === null ? lastRef.current : loaded
  const requestClose = () => (editorRef.current ? editorRef.current.requestClose() : onClose())

  return (
    <Dialog open={lineId !== null} onOpenChange={(open) => !open && requestClose()}>
      <DialogContent className="sm:max-w-6xl">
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
            orderId={orderId}
            orderCode={orderCode}
            qtyDraft={qtyDraft}
            editorRef={editorRef}
            onClose={onClose}
          />
        )}
      </DialogContent>
    </Dialog>
  )
}

function LineBody({
  line,
  orderId,
  orderCode,
  qtyDraft,
  editorRef,
  onClose,
}: {
  line: OrderLinePackage
  orderId: number
  orderCode: string
  qtyDraft?: LineQtyDraft
  editorRef: React.RefObject<ProductionReceiptEditorHandle | null>
  onClose: () => void
}) {
  const ordered = Number(line.qty_ordered)
  const sample = Number(line.qty_sample)
  const [qtyOrdered, setQtyOrdered] = useState(qtyDraft?.qty_ordered ?? ordered)
  const [qtySample, setQtySample] = useState(qtyDraft?.qty_sample ?? sample)
  //  Lúc hộp đang đóng trang đã thôi truyền `qtyDraft`; giữ chế độ lúc mở để chữ không nháy.
  const [inDraft] = useState(Boolean(qtyDraft))
  const changeOrdered = (value: number) => {
    setQtyOrdered(value)
    qtyDraft?.onChange({ qty_ordered: value })
  }
  const changeSample = (value: number) => {
    setQtySample(value)
    qtyDraft?.onChange({ qty_sample: value })
  }
  //  Nút Lưu của popup chỉ lưu thứ popup giữ: đơn nháp thì còn mỗi lần nhập kho.
  const canSaveHere = line.can_edit_receipts || (!inDraft && (line.can_edit_qty || line.can_edit_sample))
  const cartons = line.pack_size > 0 ? Math.ceil(qtyOrdered / line.pack_size) : null
  const invoicedNotReceived = Math.max(0, Number(line.qty_invoiced) - Number(line.qty_received))
  const requestClose = () => (editorRef.current ? editorRef.current.requestClose() : onClose())

  return (
    <>
      <DialogHeader>
        <DialogTitle>
          Dòng {line.line_no}: {line.product_name}
        </DialogTitle>
        <DialogDescription>
          SL đặt {formatQty(line.qty_ordered)} · Đã SX {formatQty(line.qty_produced)} · Đã nhận về{' '}
          {formatQty(line.qty_received)} · Còn lại chưa SX {formatQty(line.qty_remaining)} · {orderCode}
        </DialogDescription>
      </DialogHeader>

      <FieldGroup title="Số lượng đặt" className="lg:grid-cols-4">
        {line.can_edit_qty ? (
          <div className="min-w-0">
            <Label className="mb-1.5" htmlFor="line-qty-ordered">
              SL đặt (chai, gói)
            </Label>
            <NumberInput
              id="line-qty-ordered"
              aria-label="SL đặt"
              value={qtyOrdered}
              className={qtyOrdered <= 0 ? 'border-destructive' : undefined}
              onChange={changeOrdered}
            />
            {qtyOrdered <= 0 && <p className="mt-1 text-xs text-destructive">Số đặt phải lớn hơn 0</p>}
          </div>
        ) : (
          <PlainField label="SL đặt (chai, gói)">{formatQty(line.qty_ordered)}</PlainField>
        )}
        {line.can_edit_sample ? (
          <div className="min-w-0">
            <Label className="mb-1.5" htmlFor="line-qty-sample">
              SL mẫu Lab (chai, gói)
            </Label>
            <NumberInput id="line-qty-sample" aria-label="SL mẫu Lab" value={qtySample} onChange={changeSample} />
          </div>
        ) : (
          <PlainField label="SL mẫu Lab (chai, gói)">{formatQty(line.qty_sample)}</PlainField>
        )}
        <PlainField label="Quy cách thùng" emptyText="Chưa có quy cách">
          {line.pack_size ? `${formatQty(line.pack_size)} ${line.unit_name.toLowerCase()} một thùng` : ''}
        </PlainField>
        <PlainField label="SL thành phẩm (thùng)" emptyText="Chưa có quy cách">
          {cartons === null ? '' : formatQty(cartons)}
        </PlainField>
        {(line.can_edit_qty || line.can_edit_sample) && (
          <p className="col-span-full text-xs text-muted-foreground">
            {inDraft
              ? 'Hai số này lưu cùng cả đơn khi bấm Lưu ở đầu trang.'
              : 'Sửa được kể cả sau khi đã gửi nơi gia công, không phải duyệt lại; máy ghi nhật ký.'}
          </p>
        )}
      </FieldGroup>

      <FieldGroup title="Tiến độ" className="grid-cols-2 lg:grid-cols-6">
        <PlainField label="SL gửi NCC">{formatQty(line.qty_sent)}</PlainField>
        <PlainField label="SL NCC thực sản xuất">{formatQty(line.qty_produced)}</PlainField>
        <PlainField label="SL xuất HĐ NCC">{formatQty(line.qty_invoiced)}</PlainField>
        <PlainField label="SL đã nhận về">{formatQty(line.qty_received)}</PlainField>
        <PlainField label="SL còn lại chưa sản xuất">
          {formatQty(line.qty_remaining)}
          <Badge variant="outline" className="ml-2 border-transparent bg-muted font-normal">
            {PRODUCE_LABEL[line.produce_label]}
          </Badge>
        </PlainField>
        <PlainField label="SL đã nhận HĐ, chưa nhận về">{formatQty(invoicedNotReceived)}</PlainField>
      </FieldGroup>

      <FieldGroup title="Từ yêu cầu của Kinh doanh" className="grid-cols-2 lg:grid-cols-4">
        <PlainField label="Từ yêu cầu" emptyText="Không từ yêu cầu">
          {line.request_code}
        </PlainField>
        <PlainField label="Ngày yêu cầu sẵn kho NCC">{formatDate(line.need_date)}</PlainField>
        <PlainField label="NCC Kinh doanh đề xuất">{line.wish_processor_name}</PlainField>
        <PlainField label="Yêu cầu khác" multiline>
          {line.request_note}
        </PlainField>
      </FieldGroup>

      <FieldGroup title="Lấy từ danh mục sản phẩm" className="grid-cols-2 lg:grid-cols-5">
        <PlainField label="Mã hàng">{line.product_code}</PlainField>
        <PlainField label="Tên hàng">{line.product_name}</PlainField>
        <PlainField label="Tên pháp lý">{line.legal_name}</PlainField>
        <PlainField label="Phân loại">{line.category_name}</PlainField>
        <PlainField label="ĐVT">{line.unit_name}</PlainField>
      </FieldGroup>

      <ProductionReceiptEditor
        ref={editorRef}
        orderId={orderId}
        lineId={line.id}
        lineLabel={`dòng ${line.line_no} của ${orderCode}`}
        packSize={line.pack_size}
        canEdit={line.can_edit_receipts}
        qtyOrdered={{ from: ordered, to: inDraft ? ordered : qtyOrdered }}
        qtySample={{ from: sample, to: inDraft ? sample : qtySample }}
        onClose={onClose}
      />

      <DialogFooter>
        <Button type="button" variant="outline" onClick={requestClose}>
          Đóng
        </Button>
        {canSaveHere && (
          <Button type="button" onClick={requestClose}>
            {inDraft ? 'Lưu lần nhập' : 'Lưu'}
          </Button>
        )}
      </DialogFooter>
    </>
  )
}
