import { useRef, useState } from 'react'

import { useApprovalAction } from '@/modules/approval/hooks/use-approvals'
import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Label } from '@/shared/ui/label'
import { Textarea } from '@/shared/ui/textarea'

interface StockDocWithdrawDialogProps {
  /** Phiên duyệt đang chạy của phiếu kho. */
  instanceId: number
  open: boolean
  onOpenChange: (open: boolean) => void
}

/**
 * Người trình tự rút phiên duyệt của phiếu kho (phase-02 mục 12.4, G13). Khác Văn bản: phiếu kho đã xác nhận nên KHÔNG quay về
 * nháp, tồn không đổi; chỉ phiên duyệt dừng, rồi thẻ *Lịch sử duyệt* hiện nút *Gửi kiểm duyệt lại*.
 */
export function StockDocWithdrawDialog({ instanceId, open, onOpenChange }: StockDocWithdrawDialogProps) {
  const [reason, setReason] = useState('')
  const action = useApprovalAction(instanceId, 'stock_doc')
  //  `disabled={isPending}` chỉ đúng ở lần render sau, bấm đúp nhanh vẫn ra hai request: khóa bằng ref (luật bẫy biểu mẫu).
  const sending = useRef(false)

  function handleOpenChange(next: boolean) {
    if (!next) setReason('')
    onOpenChange(next)
  }

  function handleSubmit() {
    const text = reason.trim()
    if (!text || sending.current) return
    sending.current = true
    action.mutate(
      { kind: 'withdraw', text },
      {
        onSuccess: () => handleOpenChange(false),
        onSettled: () => {
          sending.current = false
        },
      },
    )
  }

  return (
    <Dialog open={open} onOpenChange={handleOpenChange}>
      <DialogContent closeLabel="Đóng" className="sm:max-w-md">
        <DialogHeader>
          <DialogTitle>Rút phiên duyệt</DialogTitle>
          <DialogDescription>
            Phiếu vẫn giữ trạng thái đã xác nhận, tồn kho không đổi. Người duyệt không còn thấy việc duyệt phiếu này. Muốn duyệt lại thì
            bấm <b>Gửi kiểm duyệt lại</b>. Chỉ rút được khi chưa ai duyệt.
          </DialogDescription>
        </DialogHeader>
        <div className="space-y-2">
          <Label htmlFor="stock-withdraw-reason">Lý do rút</Label>
          <Textarea
            id="stock-withdraw-reason"
            value={reason}
            onChange={(event) => setReason(event.target.value)}
            placeholder="Ví dụ: chọn nhầm luồng duyệt"
            rows={3}
            maxLength={500}
          />
        </div>
        <DialogFooter>
          <Button type="button" variant="outline" onClick={() => handleOpenChange(false)}>
            Đóng
          </Button>
          <Button type="button" onClick={handleSubmit} disabled={!reason.trim() || action.isPending}>
            Rút phiên
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
