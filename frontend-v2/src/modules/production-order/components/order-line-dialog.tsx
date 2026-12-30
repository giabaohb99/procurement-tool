import { useRef, useState } from 'react'

import { Badge } from '@/shared/ui/badge'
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
import { Skeleton } from '@/shared/ui/skeleton'
import { formatDate } from '@/shared/utils/format-date'
import { useOrderLine, useOrderMutations } from '../hooks/use-production-orders'
import type {
  OrderLineCheckKey,
  OrderLineChecks,
  OrderLinePackage,
} from '../types/production-order'
import { formatQty } from '../utils/format-qty'
import {
  ProductionReceiptEditor,
  type ProductionReceiptEditorHandle,
} from './production-receipt-editor'
import { LockedInfoField } from './request-info-card'

interface OrderLineDialogProps {
  orderId: number
  orderCode: string
  /** Dòng đang mở; null là đóng. */
  lineId: number | null
  onClose: () => void
}

/** Thứ tự trong mảng là mã số máy chủ giữ (0, 1), như hai ô chọn ở popup dòng yêu cầu bản cũ. */
const LABEL_APPROVAL_OPTIONS = ['Chưa duyệt', 'Đã duyệt'] as const
const PACKAGING_SURVEY_OPTIONS = ['Chưa khảo sát', 'Đã khảo sát'] as const

const PRODUCE_LABEL: Record<OrderLinePackage['produce_label'], string> = {
  under: 'Chưa SX hết',
  exact: 'SX đủ',
  over: 'SX vượt',
}

/**
 * M8 *Popup dòng đơn* (thiết kế màn hình M8, hợp đồng 7.1). Nửa trên: ô khóa của dòng, ô số đặt và số mẫu Lab gõ được
 * theo `can_edit_qty`, `can_edit_sample`. Nửa dưới: bảng *Nhập kho nhiều lần* của Agent 6 (`ProductionReceiptEditor`),
 * cũng là cửa đóng duy nhất: Đóng, Lưu, nút x, Esc, bấm ra ngoài đều gọi `requestClose()`; có thay đổi (lần nhập, số
 * đặt, số mẫu) thì bảng hỏi một lần rồi lưu cả lượt.
 */
export function OrderLineDialog({ orderId, orderCode, lineId, onClose }: OrderLineDialogProps) {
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
  editorRef,
  onClose,
}: {
  line: OrderLinePackage
  orderId: number
  orderCode: string
  editorRef: React.RefObject<ProductionReceiptEditorHandle | null>
  onClose: () => void
}) {
  const ordered = Number(line.qty_ordered)
  const sample = Number(line.qty_sample)
  const [qtyOrdered, setQtyOrdered] = useState(ordered)
  const [qtySample, setQtySample] = useState(sample)
  //  Người chỉ có quyền bốn ô nhãn (Vật tư bao bì, Nguyên liệu) cũng thấy nút Lưu; bốn ô lưu ngay khi đổi nên Lưu chỉ đóng.
  const editable =
    line.can_edit_qty ||
    line.can_edit_sample ||
    line.can_edit_receipts ||
    Boolean(line.can_set_checks?.length)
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
          {formatQty(line.qty_received)} · Còn lại chưa SX {formatQty(line.qty_remaining)} ·{' '}
          {orderCode}
        </DialogDescription>
      </DialogHeader>

      {/*  Hai cột, thứ tự ô như bản mẫu 1.1 (M8). */}
      <div className="grid gap-x-4 gap-y-3 sm:grid-cols-2">
        <LockedInfoField label="Mã hàng">{line.product_code}</LockedInfoField>
        <LockedInfoField label="Phân loại">{line.category_name}</LockedInfoField>
        <LockedInfoField label="Tên hàng" className="min-w-0 sm:col-span-2">
          {line.product_name}
        </LockedInfoField>
        <LockedInfoField label="Tên pháp lý">{line.legal_name}</LockedInfoField>
        <LockedInfoField label="ĐVT">{line.unit_name}</LockedInfoField>
        <LockedInfoField label="Quy cách thùng">
          {line.pack_size
            ? `${formatQty(line.pack_size)} ${line.unit_name.toLowerCase()} một thùng`
            : ''}
        </LockedInfoField>
        <LockedInfoField label="SL thành phẩm (thùng)">
          {cartons === null ? '' : formatQty(cartons)}
        </LockedInfoField>
        <LockedInfoField label="Từ yêu cầu">{line.request_code || 'không'}</LockedInfoField>
        <LockedInfoField label="Ngày yêu cầu sẵn kho NCC">
          {formatDate(line.need_date)}
        </LockedInfoField>
        <LockedInfoField label="Yêu cầu khác" multiline>
          {line.request_note || <span className="text-muted-foreground">(chưa có)</span>}
        </LockedInfoField>
        <LineCheckFields line={line} orderId={orderId} />
        <div className="min-w-0">
          <Label className="mb-1.5" htmlFor="line-qty-ordered">
            SL đặt (chai, gói)
          </Label>
          {line.can_edit_qty ? (
            <>
              <NumberInput
                id="line-qty-ordered"
                aria-label="SL đặt"
                value={qtyOrdered}
                className={qtyOrdered <= 0 ? 'border-destructive' : undefined}
                onChange={setQtyOrdered}
              />
              {qtyOrdered <= 0 && (
                <p className="mt-1 text-xs text-destructive">Số đặt phải lớn hơn 0</p>
              )}
              <p className="mt-1 text-xs text-muted-foreground">
                Sửa được kể cả sau khi đã gửi nơi gia công, không phải duyệt lại; máy ghi nhật ký.
              </p>
            </>
          ) : (
            <ReadOnlyValue>{formatQty(line.qty_ordered)}</ReadOnlyValue>
          )}
        </div>
        <div className="min-w-0">
          <Label className="mb-1.5" htmlFor="line-qty-sample">
            SL mẫu Lab (chai, gói)
          </Label>
          {line.can_edit_sample ? (
            <NumberInput
              id="line-qty-sample"
              aria-label="SL mẫu Lab"
              value={qtySample}
              onChange={setQtySample}
            />
          ) : (
            <ReadOnlyValue>{formatQty(line.qty_sample)}</ReadOnlyValue>
          )}
        </div>
        <LockedInfoField label="SL gửi NCC">{formatQty(line.qty_sent)}</LockedInfoField>
        <LockedInfoField label="SL NCC thực sản xuất">
          {formatQty(line.qty_produced)}
        </LockedInfoField>
        <LockedInfoField label="SL xuất HĐ NCC">{formatQty(line.qty_invoiced)}</LockedInfoField>
        <LockedInfoField label="SL đã nhận về">{formatQty(line.qty_received)}</LockedInfoField>
        <LockedInfoField label="SL còn lại chưa sản xuất">
          {formatQty(line.qty_remaining)}
          <Badge variant="outline" className="ml-2 border-transparent bg-muted font-normal">
            {PRODUCE_LABEL[line.produce_label]}
          </Badge>
        </LockedInfoField>
        <LockedInfoField label="SL đã nhận HĐ, chưa nhận về">
          {formatQty(invoicedNotReceived)}
        </LockedInfoField>
      </div>

      <ProductionReceiptEditor
        ref={editorRef}
        orderId={orderId}
        lineId={line.id}
        lineLabel={`dòng ${line.line_no} của ${orderCode}`}
        packSize={line.pack_size}
        canEdit={line.can_edit_receipts}
        qtyOrdered={{ from: ordered, to: qtyOrdered }}
        qtySample={{ from: sample, to: qtySample }}
        onClose={onClose}
      />

      <DialogFooter>
        <Button type="button" variant="outline" onClick={requestClose}>
          Đóng
        </Button>
        {editable && (
          <Button type="button" onClick={requestClose}>
            Lưu
          </Button>
        )}
      </DialogFooter>
    </>
  )
}

/**
 * Bốn ô nhãn, khảo sát, dự trù của dòng đơn (hợp đồng 0.9 mục 6.11), cùng kiểu ô của popup dòng yêu cầu bản cũ. Ô nào
 * có trong `can_set_checks` mới đổi được; đổi ô chọn là lưu ngay, ô chữ lưu khi rời ô. Lưu riêng, không chờ nút Lưu
 * của hộp.
 */
function LineCheckFields({ line, orderId }: { line: OrderLinePackage; orderId: number }) {
  const { setChecks } = useOrderMutations(orderId)
  const allowed = new Set<OrderLineCheckKey>(line.can_set_checks ?? [])
  const save = (patch: Partial<OrderLineChecks>) => setChecks.mutateAsync({ lineId: line.id, patch })
  //  Ô chọn: lỗi đã báo bằng thông báo, ô tự về giá trị máy chủ đang giữ.
  const choose = (patch: Partial<OrderLineChecks>) => void save(patch).catch(() => undefined)
  return (
    <>
      <CheckChoice
        id="line-label-approval"
        label="Trạng thái NCC duyệt nhãn"
        options={LABEL_APPROVAL_OPTIONS}
        value={line.label_approval ?? 0}
        onChange={
          allowed.has('label_approval') ? (value) => choose({ label_approval: value }) : undefined
        }
      />
      <CheckChoice
        id="line-packaging-survey"
        label="Khảo sát VTBB"
        options={PACKAGING_SURVEY_OPTIONS}
        value={line.packaging_survey ?? 0}
        onChange={
          allowed.has('packaging_survey') ? (value) => choose({ packaging_survey: value }) : undefined
        }
      />
      <CheckText
        id="line-label-plan-ref"
        label="Đã dự trù nhãn, mã yêu cầu"
        value={line.label_plan_ref ?? ''}
        onSave={
          allowed.has('label_plan_ref') ? (value) => save({ label_plan_ref: value }) : undefined
        }
      />
      <CheckText
        id="line-semi-plan-ref"
        label="Đã dự trù BTP, mã yêu cầu"
        value={line.semi_plan_ref ?? ''}
        onSave={
          allowed.has('semi_plan_ref') ? (value) => save({ semi_plan_ref: value }) : undefined
        }
      />
    </>
  )
}

function CheckChoice({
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
  if (!onChange) return <LockedInfoField label={label}>{options[value] ?? ''}</LockedInfoField>
  return (
    <div className="min-w-0">
      <Label className="mb-1.5" htmlFor={id}>
        {label}
      </Label>
      <Select
        value={String(value)}
        onValueChange={(next) => Number(next) !== value && onChange(Number(next))}
      >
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

function CheckText({
  id,
  label,
  value,
  onSave,
}: {
  id: string
  label: string
  value: string
  onSave?: (value: string) => Promise<unknown>
}) {
  const [text, setText] = useState(value)
  //  Chỉ lưu khi người dùng đã gõ: hộp tự đặt con trỏ vào ô gõ được đầu tiên, nên rời ô không có nghĩa là có sửa.
  const [typed, setTyped] = useState(false)
  //  Popup vẽ bằng gói trong bộ đệm trước, gói mới về sau: theo giá trị mới nếu người dùng chưa gõ gì, kẻo rời ô là ghi đè
  //  mã người khác vừa lưu.
  const [base, setBase] = useState(value)
  if (value !== base) {
    if (!typed || text.trim() === base) setText(value)
    setBase(value)
  }
  if (!onSave) return <LockedInfoField label={label}>{value}</LockedInfoField>
  return (
    <div className="min-w-0">
      <Label className="mb-1.5" htmlFor={id}>
        {label}
      </Label>
      <Input
        id={id}
        value={text}
        maxLength={100}
        onChange={(event) => {
          setText(event.target.value)
          setTyped(true)
        }}
        onBlur={() => {
          if (!typed) return
          setTyped(false)
          //  Lưu không được (mất mạng, máy chủ từ chối) thì giữ chữ đang gõ, rời ô lần sau lưu lại.
          if (text.trim() !== value) onSave(text.trim()).catch(() => setTyped(true))
        }}
      />
    </div>
  )
}
