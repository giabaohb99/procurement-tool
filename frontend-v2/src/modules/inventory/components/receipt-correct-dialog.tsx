import { CircleAlert, Loader2 } from 'lucide-react'
import { useRef, useState } from 'react'
import { toast } from 'sonner'

import { Button } from '@/shared/ui/button'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/shared/ui/dialog'
import { Label } from '@/shared/ui/label'
import { NumberInput } from '@/shared/ui/number-input'
import { Textarea } from '@/shared/ui/textarea'
import { formatQuantity } from '@/shared/utils/format-money'
import { RECEIVING_REASON_MAX } from '../config/receiving-options'
import { useReceivingMutations } from '../hooks/use-receiving'
import type { ReceivingReceipt } from '../types/receiving'

interface ReceiptCorrectDialogProps {
  open: boolean
  onOpenChange: (open: boolean) => void
  receipt: ReceivingReceipt
  /** Đơn vị ĐMH của lần giao. */
  unit: string
}

/**
 * *Sửa số nhận* của một lần nhận (A1 giao 19/12, bao-CR-810): người dùng chỉ nhập số mới và lý do; máy chủ hủy phiếu cũ rồi ghi
 * lần mới cùng lần giao, kho, ngày (`POST /api/goods-receipt/receipts/{id}/correct`). Vượt hay thiếu so với kế hoạch chỉ cảnh báo.
 */
export function ReceiptCorrectDialog({ open, onOpenChange, receipt, unit }: ReceiptCorrectDialogProps) {
  const { correct } = useReceivingMutations()
  const oldQty = receipt.qty ?? 0
  const [qty, setQty] = useState(oldQty)
  const [reason, setReason] = useState('')
  const [showErrors, setShowErrors] = useState(false)
  const inFlight = useRef(false)

  const errors: string[] = []
  if (!(qty > 0)) errors.push('Số nhận mới phải lớn hơn 0')
  else if (qty === oldQty) errors.push('Số mới bằng số đang ghi')
  if (!reason.trim()) errors.push('Phải ghi lý do sửa')

  const save = async () => {
    if (inFlight.current) return
    if (errors.length) {
      setShowErrors(true)
      return
    }
    inFlight.current = true
    try {
      const result = await correct.mutateAsync({ docId: receipt.doc_id, qty, reason: reason.trim() })
      const notes = [...result.warnings, ...result.sync_errors]
      if (notes.length) toast.warning(`Đã sửa số nhận. ${notes.join('. ')}`)
      else toast.success(`Đã sửa số nhận, phiếu mới ${result.doc_no}`)
      onOpenChange(false)
    } catch {
      //  Lỗi đã có toast chung (kể cả ca *đã hủy lần cũ nhưng chưa ghi được số mới*); màn đã nạp lại.
    } finally {
      inFlight.current = false
    }
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Sửa số nhận {receipt.doc_no}</DialogTitle>
          <DialogDescription>
            Đang ghi {formatQuantity(oldQty)} {unit}. Máy hủy phiếu này rồi ghi lần nhận mới cùng kho, cùng ngày với số mới; đơn mua
            hàng tự cập nhật theo.
          </DialogDescription>
        </DialogHeader>
        <div className="grid gap-4">
          <div className="space-y-1.5">
            <Label htmlFor="receipt-correct-qty">Số nhận mới ({unit || 'đơn vị ĐMH'})</Label>
            <NumberInput id="receipt-correct-qty" value={qty} onChange={setQty} />
          </div>
          <div className="space-y-1.5">
            <Label htmlFor="receipt-correct-reason">Lý do sửa</Label>
            <Textarea
              id="receipt-correct-reason"
              maxLength={RECEIVING_REASON_MAX}
              value={reason}
              onChange={(event) => setReason(event.target.value)}
            />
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
          <Button type="button" disabled={correct.isPending} onClick={() => void save()}>
            {correct.isPending && <Loader2 className="size-4 animate-spin" />}
            Sửa số nhận
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
