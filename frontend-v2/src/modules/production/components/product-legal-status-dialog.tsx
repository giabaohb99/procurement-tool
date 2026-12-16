import { useState } from 'react'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { PRODUCT_LEGAL_STATUS } from '@/shared/constants/statuses'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Label } from '@/shared/ui/label'
import { Textarea } from '@/shared/ui/textarea'
import { useLegalMutations } from '../hooks/use-legal-mutations'
import { BomOptionSelect } from './bom-option-select'

/**
 * Hộp *Đổi trạng thái pháp lý* của một mã (phase 03 mục 3.9, quyết 18): người phụ trách tự đặt (không áp dụng, thiếu giấy tờ, đủ), kèm ghi chú.
 * CHỈ gửi `legal_status` và `note` (`POST /api/products/{id}/status`): không đụng trạng thái sử dụng hay thiết kế. Chuyển sang trạng thái xấu hơn
 * thì máy chủ đòi ghi chú và trả câu lỗi rõ; hộp hiện NGUYÊN VĂN câu đó (không tự đoán luật ở giao diện). Gác `legal_name.write` ở nơi gọi.
 */
export function ProductLegalStatusDialog({ productId, current, onClose }: { productId: number; current: number; onClose: () => void }) {
  const once = useSingleFlight()
  const { changeLegalStatus } = useLegalMutations()
  const [status, setStatus] = useState(current)
  const [note, setNote] = useState('')

  const submit = () =>
    once(async () => {
      if (status === current) return onClose()
      try {
        await changeLegalStatus.mutateAsync({ productId, legalStatus: status, note: note.trim() })
        toast.success('Đã đổi trạng thái pháp lý')
        onClose()
      } catch (error) {
        toast.error(extractErrorMessage(error))
      }
    })

  return (
    <Dialog open onOpenChange={(open) => !open && onClose()}>
      <DialogContent className="sm:max-w-md">
        <DialogHeader>
          <DialogTitle>Đổi trạng thái pháp lý</DialogTitle>
          <DialogDescription>Trạng thái do người phụ trách đặt, tách khỏi tình trạng giấy tờ máy tính. Có ghi nhật ký.</DialogDescription>
        </DialogHeader>
        <div className="space-y-3">
          <div className="space-y-1">
            <Label>Trạng thái pháp lý (người phụ trách đặt)</Label>
            <BomOptionSelect ariaLabel="Trạng thái pháp lý (người phụ trách đặt)" value={status} options={PRODUCT_LEGAL_STATUS} className="h-9" onChange={setStatus} />
          </div>
          <div className="space-y-1">
            <Label htmlFor="product-legal-status-note">Ghi chú (bắt buộc khi chuyển sang trạng thái xấu hơn)</Label>
            <Textarea id="product-legal-status-note" maxLength={500} rows={3} value={note} onChange={(e) => setNote(e.target.value)} />
          </div>
        </div>
        <DialogFooter>
          <Button type="button" variant="outline" onClick={onClose}>Hủy</Button>
          <Button type="button" disabled={changeLegalStatus.isPending} onClick={() => void submit()}>Đổi trạng thái</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
