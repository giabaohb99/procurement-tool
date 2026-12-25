import { CircleAlert, Loader2 } from 'lucide-react'
import { useRef, useState } from 'react'
import { toast } from 'sonner'

import { Button } from '@/shared/ui/button'
import { DatePicker } from '@/shared/ui/date-picker'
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
import { QC_FIELD_HINT, QC_RESULT_MAX, QC_RESULT_SUGGESTIONS } from '../config/receiving-options'
import { useReceivingMutations } from '../hooks/use-receiving'
import type { DeliveryPatchInput, ReceivingDelivery } from '../types/receiving'
import { todayIso } from '../utils/receipt-form'

interface DeliveryQcDialogProps {
  open: boolean
  onOpenChange: (open: boolean) => void
  delivery: ReceivingDelivery
  /** Kho hiệu lực CHƯA bật sổ: cho sửa cả số nhận, ngày nhận (mục 7.4). Nơi gọi tính bằng `canEditReceivedQty`. */
  editQuantity?: boolean
  /** Hôm nay, dạng `yyyy-mm-dd` — bài kiểm truyền ngày cố định. */
  today?: string
}

/**
 * Sửa lần giao ở màn thủ kho (tài liệu Kho 03 mục 5.2, 7.3, 7.4): *Kết quả kiểm*; kho chưa bật sổ thì cả *Số nhận* và *Ngày
 * nhận*. Gửi kèm số gốc lúc tải màn (`base`): người khác vừa sửa thì máy chủ cộng phần người này đổi và trả cảnh báo.
 * Chỉ gửi ô đã đổi, để không đè số người khác vừa lưu bằng số cũ của màn này.
 */
export function DeliveryQcDialog({ open, onOpenChange, delivery, editQuantity = false, today = todayIso() }: DeliveryQcDialogProps) {
  const { updateDelivery } = useReceivingMutations()
  const originalQc = delivery.qc_result ?? ''
  const originalQty = delivery.received_qty ?? 0
  const originalDate = delivery.received_date ?? ''
  const [qc, setQc] = useState(originalQc)
  const [qty, setQty] = useState(originalQty)
  const [date, setDate] = useState(originalDate)
  const [showErrors, setShowErrors] = useState(false)
  const inFlight = useRef(false)

  const errors: string[] = []
  if (editQuantity) {
    if (!(qty >= 0)) errors.push('Số nhận không được âm')
    //  Máy chủ nhận đúng dạng YYYY-MM-DD (chữ sai trả 422, ngày tương lai trả 400) — chặn sẵn ở đây.
    if (date && !/^\d{4}-\d{2}-\d{2}$/.test(date)) errors.push('Ngày nhận phải theo dạng năm-tháng-ngày')
    else if (date && date > today) errors.push('Ngày nhận không được ở tương lai')
  }

  const buildPayload = (): DeliveryPatchInput => {
    const payload: DeliveryPatchInput = { base: { qc_result: originalQc } }
    const trimmed = qc.trim()
    if (trimmed !== originalQc) payload.qc_result = trimmed
    if (editQuantity) {
      payload.base = { ...payload.base, received_qty: originalQty, received_date: originalDate }
      if (qty !== originalQty) payload.received_qty = qty
      if (date !== originalDate && date) payload.received_date = date
    }
    return payload
  }

  const save = async () => {
    setShowErrors(true)
    if (errors.length || inFlight.current) return
    const payload = buildPayload()
    if (!('qc_result' in payload) && !('received_qty' in payload) && !('received_date' in payload)) {
      onOpenChange(false)
      return
    }
    inFlight.current = true
    try {
      const result = await updateDelivery.mutateAsync({ deliveryId: delivery.id, payload })
      if (result.warnings?.length) toast.warning(result.warnings.join('. '))
      else toast.success('Đã lưu lần giao')
      onOpenChange(false)
    } catch {
      //  Lỗi đã có toast chung của `httpClient`; hộp giữ nguyên để người dùng sửa rồi lưu lại.
    } finally {
      inFlight.current = false
    }
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent closeLabel="Đóng">
        <DialogHeader>
          <DialogTitle>
            {editQuantity ? 'Sửa lần giao' : 'Kiểm lúc giao, lần giao'} {delivery.delivery_no}
          </DialogTitle>
          <DialogDescription>
            {editQuantity
              ? 'Kho này chưa dùng sổ kho sản xuất nên sửa thẳng số nhận, ngày nhận của lần giao.'
              : `Ghi ngắn hàng có đủ số, bao bì có nguyên không, tối đa ${QC_RESULT_MAX} ký tự. Số nhận đi theo phiếu kho: ghi sai thì hủy lần nhận rồi ghi lại.`}
          </DialogDescription>
        </DialogHeader>
        <div className="grid gap-4">
          {editQuantity && (
            <div className="grid gap-4 sm:grid-cols-2">
              <div className="space-y-1.5">
                <Label htmlFor="delivery-received-qty">Số nhận ({delivery.po_unit || 'đơn vị ĐMH'})</Label>
                <NumberInput id="delivery-received-qty" value={qty} onChange={setQty} />
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="delivery-received-date">Ngày nhận</Label>
                <DatePicker id="delivery-received-date" value={date} onChange={setDate} />
              </div>
            </div>
          )}
          <div className="space-y-1.5">
            <Label htmlFor="delivery-qc">Kiểm lúc giao</Label>
            <div className="flex flex-wrap items-center gap-2">
              {QC_RESULT_SUGGESTIONS.map((text) => (
                <Button
                  key={text}
                  type="button"
                  size="sm"
                  variant={qc === text ? 'default' : 'outline'}
                  onClick={() => setQc(text)}
                >
                  {text}
                </Button>
              ))}
              <Input
                id="delivery-qc"
                className="min-w-40 flex-1"
                maxLength={QC_RESULT_MAX}
                value={qc}
                onChange={(event) => setQc(event.target.value)}
              />
            </div>
            <p className="text-xs text-muted-foreground">{QC_FIELD_HINT}</p>
          </div>
          {showErrors && errors.length > 0 && (
            <ul
              role="alert"
              className="space-y-1.5 rounded-md border border-destructive/40 bg-destructive/5 p-3 text-sm text-destructive"
            >
              {errors.map((text) => (
                <li key={text} className="flex gap-2">
                  <CircleAlert className="mt-0.5 size-4 shrink-0" />
                  <span>{text}</span>
                </li>
              ))}
            </ul>
          )}
        </div>
        <DialogFooter>
          <Button type="button" variant="outline" onClick={() => onOpenChange(false)}>
            Đóng
          </Button>
          <Button type="button" disabled={updateDelivery.isPending} onClick={() => void save()}>
            {updateDelivery.isPending && <Loader2 className="size-4 animate-spin" />}
            Lưu
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
