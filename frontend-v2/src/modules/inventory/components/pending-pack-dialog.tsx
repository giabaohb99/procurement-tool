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
import { usePackFactors } from '../hooks/use-pack-factors'
import { useReceivingMutations } from '../hooks/use-receiving'
import type { ReceivingDelivery, ReceivingItem, ReceivingPendingDelta } from '../types/receiving'
import { packFactorLabel, suggestionHint, uniqueSuggestions } from '../utils/pack-entry'

interface PendingPackDialogProps {
  open: boolean
  onOpenChange: (open: boolean) => void
  item: ReceivingItem
  delivery: ReceivingDelivery
  pending: ReceivingPendingDelta
}

/**
 * *Chọn quy cách* cho dòng chờ thiếu quy cách (máy chủ 9961460a3, hợp đồng `doc/erp/nhan-hang/tai-lieu-ky-thuat/api.md` mục 5):
 * Thu mua ghi Đã nhận theo đơn vị ĐMH mà máy chưa biết 1 đơn vị ĐMH bằng bao nhiêu đơn vị kho. Gợi ý lấy nguyên từ
 * `GET /api/stock/pack-factors` (cùng nhà cung cấp trước, nhà khác ghi tên), giao diện không tự xếp. Ghi xong máy nhớ số này làm quy
 * cách của nhà cung cấp, lần sau tự dùng.
 */
export function PendingPackDialog({ open, onOpenChange, item, delivery, pending }: PendingPackDialogProps) {
  const { packDelta } = useReceivingMutations()
  const plan = delivery.unit_plan
  const poUnit = plan.po_unit || delivery.po_unit || 'đơn vị ĐMH'
  const stockUnit = plan.stock_unit || 'đơn vị kho'
  const { suggestions, selectedFactor, isLoading } = usePackFactors(item.product_id, plan.po_unit_id ?? null, open, item.id)
  const [factor, setFactor] = useState<number | null>(null)
  const [showErrors, setShowErrors] = useState(false)
  const inFlight = useRef(false)
  //  Chưa gõ gì thì lấy số máy chọn sẵn (quy cách lần trước của nhà cung cấp này); nhà khác chỉ là gợi ý, không chọn sẵn.
  const value = factor ?? selectedFactor ?? (plan.suggested_factor && plan.suggested_factor > 0 ? plan.suggested_factor : null)
  const options = uniqueSuggestions(suggestions)
  const error = value !== null && value > 0 ? null : `Nhập 1 ${poUnit} bằng bao nhiêu ${stockUnit}, số lớn hơn 0`

  const save = async () => {
    if (inFlight.current) return
    if (error || value === null) {
      setShowErrors(true)
      return
    }
    inFlight.current = true
    try {
      const result = await packDelta.mutateAsync({ rowId: pending.id, entryFactor: value })
      if (result.errors.length) toast.warning(`Chưa ghi được vào sổ kho: ${result.errors.join('. ')}`)
      else toast.success('Đã ghi vào sổ kho')
      onOpenChange(false)
    } catch {
      //  Lỗi đã có toast chung (vd dòng không còn chờ, đơn khóa); màn đã nạp lại, hộp giữ nguyên để người dùng đọc rồi đóng.
    } finally {
      inFlight.current = false
    }
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent closeLabel="Đóng">
        <DialogHeader>
          <DialogTitle>Chọn quy cách: {item.product_code}</DialogTitle>
          <DialogDescription>
            Đơn mua hàng đã nhận {formatQuantity(pending.qty_delta)} {poUnit} ở lần giao {delivery.delivery_no} nhưng chưa vào sổ kho vì
            máy chưa biết 1 {poUnit} bằng bao nhiêu {stockUnit}. Chọn hoặc gõ số rồi bấm Ghi vào sổ kho; số đã nhận trên đơn giữ
            nguyên.
          </DialogDescription>
        </DialogHeader>
        <div className="grid gap-4">
          {options.length > 0 && (
            <div className="space-y-1.5">
              <div className="text-sm font-medium">Gợi ý</div>
              <div className="flex flex-wrap gap-2">
                {options.map((s) => {
                  const hint = suggestionHint(s, true)
                  return (
                    <Button
                      key={s.factor}
                      type="button"
                      size="sm"
                      variant={value === s.factor ? 'secondary' : 'outline'}
                      aria-pressed={value === s.factor}
                      className="h-auto flex-col items-start gap-0 py-1 text-left"
                      onClick={() => setFactor(s.factor)}
                    >
                      <span>{packFactorLabel(poUnit, s.factor, stockUnit)}</span>
                      {hint && <span className="text-xs font-normal text-muted-foreground">{hint}</span>}
                    </Button>
                  )
                })}
              </div>
            </div>
          )}
          {isLoading && (
            <p className="flex items-center gap-2 text-xs text-muted-foreground">
              <Loader2 className="size-3.5 animate-spin" />
              Đang tìm quy cách đã dùng…
            </p>
          )}
          <div className="space-y-1.5">
            <Label htmlFor="pending-pack-factor">
              1 {poUnit} = bao nhiêu {stockUnit}
            </Label>
            <div className="flex items-center gap-2">
              <span className="shrink-0 text-sm">1 {poUnit} =</span>
              <NumberInput id="pending-pack-factor" value={value ?? 0} onChange={(next) => setFactor(next)} className="max-w-40" />
              <span className="shrink-0 text-sm">{stockUnit}</span>
            </div>
            <p className="text-xs text-muted-foreground">Số này được nhớ làm quy cách của nhà cung cấp trên đơn, lần sau máy tự dùng.</p>
          </div>
          {showErrors && error && (
            <p role="alert" className="flex gap-2 rounded-md border border-destructive/40 bg-destructive/5 p-3 text-sm text-destructive">
              <CircleAlert className="mt-0.5 size-4 shrink-0" />
              <span>{error}</span>
            </p>
          )}
        </div>
        <DialogFooter>
          <Button type="button" variant="outline" onClick={() => onOpenChange(false)}>
            Đóng
          </Button>
          <Button type="button" disabled={packDelta.isPending} onClick={() => void save()}>
            {packDelta.isPending && <Loader2 className="size-4 animate-spin" />}
            Ghi vào sổ kho
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
