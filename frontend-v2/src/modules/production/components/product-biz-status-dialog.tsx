import { useMutation, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { queryKeys } from '@/shared/constants/query-keys'
import { PRODUCT_BIZ_STATUS, PRODUCT_BIZ_STATUS_CODE } from '@/shared/constants/statuses'
import { getCrudRootKey } from '@/shared/crud'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Label } from '@/shared/ui/label'
import { RadioGroup, RadioGroupItem } from '@/shared/ui/radio-group'
import { RequiredMark } from '@/shared/ui/required-mark'
import { Textarea } from '@/shared/ui/textarea'
import { PRODUCT_BIZ_STATUS_MEANING } from '../utils/product-biz-status'

interface ProductBizStatusDialogProps {
  /** Đang đổi mã nào, vd *Mã SP9* hay *3 sản phẩm đã chọn*. */
  subject: string
  /** Trạng thái hiện tại; đổi nhiều mã cùng lúc thì bỏ trống và người dùng phải tự chọn. */
  current?: number
  /** Gửi lên máy chủ, trả câu báo thành công. */
  change: (status: number, note: string) => Promise<string>
  onClose: () => void
}

/**
 * Hộp *Đổi trạng thái* của một mã (duoc-CR-881) hoặc nhiều mã đã tick (duoc-CR-909), thay công tắc bật / tắt ở biểu mẫu vốn không chọn được *Tạm ngưng*. Gửi qua đường
 * đổi trạng thái riêng nên có ghi chú trong nhật ký; máy chủ cũng đòi lý do khi rời khỏi *Đang dùng*.
 */
export function ProductBizStatusDialog({ subject, current, change: sendChange, onClose }: ProductBizStatusDialogProps) {
  const once = useSingleFlight()
  const queryClient = useQueryClient()
  const [status, setStatus] = useState<number | undefined>(current)
  const [note, setNote] = useState('')
  const change = useMutation({
    mutationFn: (next: number) => sendChange(next, note.trim()),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: getCrudRootKey('/api/products') })
      void queryClient.invalidateQueries({ queryKey: queryKeys.production.allProductHistory })
    },
  })
  const needsNote = status !== PRODUCT_BIZ_STATUS_CODE.IN_USE
  const canSubmit = status !== undefined && status !== current && (!needsNote || note.trim() !== '')

  const submit = () =>
    once(async () => {
      if (status === undefined || !canSubmit) return
      try {
        toast.success(await change.mutateAsync(status))
        onClose()
      } catch (error) {
        toast.error(extractErrorMessage(error))
      }
    })

  return (
    <Dialog open onOpenChange={(open) => !open && !change.isPending && onClose()}>
      <DialogContent className="sm:max-w-md">
        <DialogHeader>
          <DialogTitle>Đổi trạng thái</DialogTitle>
          <DialogDescription>{subject}. Lần đổi được ghi vào lịch sử.</DialogDescription>
        </DialogHeader>
        <RadioGroup value={status === undefined ? '' : String(status)} onValueChange={(value) => setStatus(Number(value))} aria-label="Trạng thái" className="gap-2">
          {PRODUCT_BIZ_STATUS.map((option) => (
            <Label
              key={option.value}
              htmlFor={`product-biz-status-${option.value}`}
              className="flex w-full cursor-pointer items-start gap-3 rounded-md border p-3 leading-snug has-[[data-state=checked]]:border-primary has-[[data-state=checked]]:bg-primary/5"
            >
              <RadioGroupItem id={`product-biz-status-${option.value}`} value={option.value} aria-label={option.label} className="mt-0.5" />
              <span className="min-w-0 space-y-0.5">
                <span className="block font-medium">
                  {option.label}
                  {Number(option.value) === current && <span className="font-normal text-muted-foreground"> (hiện tại)</span>}
                </span>
                <span className="block text-xs font-normal text-muted-foreground">{PRODUCT_BIZ_STATUS_MEANING[Number(option.value)]}</span>
              </span>
            </Label>
          ))}
        </RadioGroup>
        {status !== current && (
          <div className="space-y-1.5">
            <Label htmlFor="product-biz-status-note">Lý do{needsNote && <RequiredMark />}</Label>
            <Textarea id="product-biz-status-note" maxLength={500} rows={3} value={note} onChange={(e) => setNote(e.target.value)} />
          </div>
        )}
        <DialogFooter>
          <Button type="button" variant="outline" disabled={change.isPending} onClick={onClose}>Hủy</Button>
          <Button type="button" disabled={!canSubmit || change.isPending} onClick={() => void submit()}>Đổi trạng thái</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
