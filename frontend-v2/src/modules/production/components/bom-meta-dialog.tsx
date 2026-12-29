import { useState } from 'react'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { useBomMutations } from '../hooks/use-bom-mutations'
import type { BomSummary } from '../types/bom'

interface BomMetaDialogProps {
  bom: BomSummary
  open: boolean
  onOpenChange: (open: boolean) => void
}

/** Sửa ghi chú của bản đã hết hiệu lực, ô duy nhất máy chủ còn nhận. Hộp mở mới mỗi lần (nơi gọi dựng theo `open`) nên không dính chữ lần trước. */
export function BomMetaDialog({ bom, open, onOpenChange }: BomMetaDialogProps) {
  const once = useSingleFlight()
  const { updateHeader } = useBomMutations()
  const [note, setNote] = useState(bom.note)

  const submit = () =>
    once(async () => {
      if (note.trim() === bom.note.trim()) return void onOpenChange(false)
      try {
        await updateHeader.mutateAsync({ id: bom.id, patch: { note: note.trim() } })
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
          <DialogTitle>Sửa ghi chú</DialogTitle>
          <DialogDescription>{bom.code}. Các phần khác của bản không đổi.</DialogDescription>
        </DialogHeader>
        <div className="space-y-3">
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
