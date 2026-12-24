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
import { formatQuantity } from '@/shared/utils/format-money'
import { useReceivingMutations } from '../hooks/use-receiving'
import type { ReceivingDelivery } from '../types/receiving'

interface StockFillDialogProps {
  open: boolean
  onOpenChange: (open: boolean) => void
  delivery: ReceivingDelivery
}

/**
 * *Ghi vào sổ kho* (A1 chốt 19/12, phương án A): lần giao Lệch có Đã nhận trên ĐMH mà sổ kho chưa có. Số điền sẵn là phần lệch,
 * sửa được nhưng không vượt; máy chủ sinh phiếu *Từ ĐMH*, Đã nhận trên ĐMH giữ nguyên
 * (`POST /api/goods-receipt/deliveries/{id}/stock-fill`). Muốn số khác Đã nhận thì Thu mua sửa ĐMH trước.
 */
export function StockFillDialog({ open, onOpenChange, delivery }: StockFillDialogProps) {
  const { fillStock } = useReceivingMutations()
  const gap = delivery.stock_gap_qty ?? 0
  const unit = delivery.po_unit || 'đơn vị ĐMH'
  const [qty, setQty] = useState(gap)
  const [showErrors, setShowErrors] = useState(false)
  const inFlight = useRef(false)

  const errors: string[] = []
  if (!(qty > 0)) errors.push('Số ghi phải lớn hơn 0')
  else if (qty > gap) errors.push(`Không vượt phần đang lệch ${formatQuantity(gap)} ${unit}`)

  const save = async () => {
    if (inFlight.current) return
    if (errors.length) {
      setShowErrors(true)
      return
    }
    inFlight.current = true
    try {
      const result = await fillStock.mutateAsync({ deliveryId: delivery.id, qty })
      if (result.sync_errors.length) toast.warning(`Chưa ghi được vào sổ kho: ${result.sync_errors.join('. ')}`)
      else toast.success('Đã ghi vào sổ kho')
      onOpenChange(false)
    } catch {
      //  Lỗi đã có toast chung; hộp giữ nguyên để sửa số rồi ghi lại.
    } finally {
      inFlight.current = false
    }
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent closeLabel="Đóng">
        <DialogHeader>
          <DialogTitle>Ghi vào sổ kho lần giao {delivery.delivery_no}</DialogTitle>
          <DialogDescription>
            Đơn mua hàng ghi đã nhận {formatQuantity(delivery.po_received_qty)} {unit}, sổ kho mới có{' '}
            {formatQuantity(delivery.stock_qty)}. Máy lập phiếu nhập cho phần còn thiếu, số đã nhận trên đơn giữ nguyên.
          </DialogDescription>
        </DialogHeader>
        <div className="grid gap-4">
          <div className="space-y-1.5">
            <Label htmlFor="stock-fill-qty">Số ghi vào sổ kho ({unit})</Label>
            <NumberInput id="stock-fill-qty" value={qty} onChange={setQty} />
            <p className="text-xs text-muted-foreground">
              Tối đa {formatQuantity(gap)} {unit}. Số đã nhận trên đơn sai thì nhờ Thu mua sửa đơn trước.
            </p>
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
          <Button type="button" disabled={fillStock.isPending} onClick={() => void save()}>
            {fillStock.isPending && <Loader2 className="size-4 animate-spin" />}
            Ghi vào sổ kho
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
