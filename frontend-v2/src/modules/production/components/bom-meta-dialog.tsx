import { useState } from 'react'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { BOM_STATUS_CODE } from '@/shared/constants/statuses'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Button } from '@/shared/ui/button'
import { DatePicker } from '@/shared/ui/date-picker'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { useBomMutations } from '../hooks/use-bom-mutations'
import type { BomHeaderPatch, BomSummary } from '../types/bom'

interface BomMetaDialogProps {
  bom: BomSummary
  open: boolean
  onOpenChange: (open: boolean) => void
}

/**
 * Sửa RIÊNG ghi chú và ngày hết hiệu lực của bản đang hiệu lực (hết hiệu lực: chỉ ghi chú), dùng khi bản không sửa thẳng được. Máy chủ chỉ nhận
 * hai cột này ở các trạng thái đó; gửi đúng ô đã đổi. Hộp mở mới mỗi lần (nơi gọi dựng theo `open`) nên không dính chữ lần trước.
 */
export function BomMetaDialog({ bom, open, onOpenChange }: BomMetaDialogProps) {
  const once = useSingleFlight()
  const { updateHeader } = useBomMutations()
  const [note, setNote] = useState(bom.note)
  const [validTo, setValidTo] = useState(bom.valid_to ?? '')
  const active = bom.status === BOM_STATUS_CODE.ACTIVE

  const submit = () =>
    once(async () => {
      const patch: BomHeaderPatch = {}
      if (note.trim() !== bom.note.trim()) patch.note = note.trim()
      if (active && (validTo || null) !== bom.valid_to) patch.valid_to = validTo || null
      if (Object.keys(patch).length === 0) return void onOpenChange(false)
      try {
        await updateHeader.mutateAsync({ id: bom.id, patch })
        toast.success('Đã cập nhật')
        onOpenChange(false)
      } catch (error) {
        toast.error(extractErrorMessage(error))
      }
    })

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-md">
        <DialogHeader>
          <DialogTitle>{active ? 'Sửa ghi chú và hiệu lực đến' : 'Sửa ghi chú'}</DialogTitle>
          <DialogDescription>{bom.code}. Dòng và các ô khác của bản không đổi.</DialogDescription>
        </DialogHeader>
        <div className="space-y-3">
          {active && (
            <div className="space-y-1">
              <Label>Hiệu lực đến</Label>
              <DatePicker value={validTo} onChange={setValidTo} />
              <p className="text-xs text-muted-foreground">Qua ngày này, máy tự chuyển mặc định sang bản kế tiếp còn hạn; bản này hết hiệu lực.</p>
            </div>
          )}
          <div className="space-y-1">
            <Label htmlFor="bom-meta-note">Ghi chú</Label>
            <Input id="bom-meta-note" value={note} maxLength={500} onChange={(e) => setNote(e.target.value)} onKeyDown={(e) => e.key === 'Enter' && e.preventDefault()} />
          </div>
        </div>
        <DialogFooter>
          <Button type="button" variant="outline" className="max-md:h-11" onClick={() => onOpenChange(false)}>Hủy</Button>
          <Button type="button" className="max-md:h-11" disabled={updateHeader.isPending} onClick={() => void submit()}>Lưu</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
