import { CircleAlert, Loader2 } from 'lucide-react'
import { useState } from 'react'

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
import { RadioGroup, RadioGroupItem } from '@/shared/ui/radio-group'
import { Textarea } from '@/shared/ui/textarea'
import { formatDate } from '@/shared/utils/format-date'
import type { StockRuleIssue } from '../types/stock-doc'

/** Trần lý do hủy — khớp `StockDocCancel.reason` (Str255) ở `stock/schema.py`. */
const REASON_MAX = 255

interface StockCancelDialogProps {
  open: boolean
  onOpenChange: (open: boolean) => void
  docNo: string
  docDate: string
  pending: boolean
  /** Lỗi chặn máy chủ trả ở lần hủy trước (tồn sẽ âm, tháng đã chốt...). */
  errors: StockRuleIssue[]
  onConfirm: (reason: string, useOriginalDate: boolean) => void
  /** Dòng đỏ hậu quả riêng, ví dụ phiếu đã đưa hàng vào kho Hủy (phase-02 mục 11.5): *Hàng sẽ ra khỏi kho Hủy về lại ...*. */
  warning?: string
}

/**
 * Hộp thoại HỦY phiếu đã xác nhận (mục 5 tệp 05): bắt gõ lý do, chọn ngày của phiếu hủy là hôm nay hay ngày phiếu gốc.
 * Hủy là lập một phiếu hủy ngược lại và xác nhận ngay, phiếu gốc thành *đã hủy* — không xóa gì.
 *
 * Hộp được dựng lại mỗi lần mở (nơi gọi gắn `key`), nên lý do gõ dở của lần trước không còn sót lại.
 */
export function StockCancelDialog({
  open,
  onOpenChange,
  docNo,
  docDate,
  pending,
  errors,
  onConfirm,
  warning,
}: StockCancelDialogProps) {
  const [reason, setReason] = useState('')
  const [dateChoice, setDateChoice] = useState<'today' | 'original'>('today')
  const trimmed = reason.trim()

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent closeLabel="Đóng">
        <DialogHeader>
          <DialogTitle>Hủy phiếu {docNo}</DialogTitle>
          <DialogDescription>
            Hệ thống lập một phiếu hủy ngược lại và xác nhận ngay; tồn về như trước khi có phiếu này. Phiếu gốc giữ lại với
            trạng thái đã hủy.
          </DialogDescription>
        </DialogHeader>

        <div className="space-y-4">
          {warning && (
            <p role="alert" className="rounded-md border border-destructive/40 bg-red-50 p-3 text-sm text-destructive dark:bg-red-950">
              {warning}
            </p>
          )}
          <div className="space-y-1.5">
            <Label htmlFor="stock-cancel-reason">Lý do hủy</Label>
            <Textarea
              id="stock-cancel-reason"
              value={reason}
              maxLength={REASON_MAX}
              rows={3}
              placeholder="Vì sao hủy phiếu này"
              onChange={(event) => setReason(event.target.value)}
            />
          </div>
          <div className="space-y-1.5">
            <Label>Ngày của phiếu hủy</Label>
            <RadioGroup value={dateChoice} onValueChange={(v) => setDateChoice(v === 'original' ? 'original' : 'today')}>
              <div className="flex items-center gap-2">
                <RadioGroupItem id="stock-cancel-today" value="today" />
                <Label htmlFor="stock-cancel-today" className="font-normal">
                  Hôm nay
                </Label>
              </div>
              <div className="flex items-center gap-2">
                <RadioGroupItem id="stock-cancel-original" value="original" />
                <Label htmlFor="stock-cancel-original" className="font-normal">
                  Ngày phiếu gốc ({formatDate(docDate)}), nếu tháng đó còn mở
                </Label>
              </div>
            </RadioGroup>
          </div>
          {errors.length > 0 && (
            <ul className="space-y-1.5 rounded-md border border-destructive/40 bg-red-50 p-3 text-sm text-destructive dark:bg-red-950">
              {errors.map((issue, index) => (
                <li key={`${issue.rule}-${index}`} className="flex gap-2">
                  <CircleAlert className="mt-0.5 size-4 shrink-0" />
                  <span>{issue.message}</span>
                </li>
              ))}
            </ul>
          )}
        </div>

        <DialogFooter>
          <Button type="button" variant="outline" onClick={() => onOpenChange(false)}>
            Đóng
          </Button>
          <Button
            type="button"
            variant="destructive"
            disabled={!trimmed || pending}
            onClick={() => onConfirm(trimmed, dateChoice === 'original')}
          >
            {pending && <Loader2 className="size-4 animate-spin" />}
            Hủy phiếu
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
