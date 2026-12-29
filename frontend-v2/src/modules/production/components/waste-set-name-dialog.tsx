import { useState, type FormEvent } from 'react'

import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import type { WasteSet } from '../types/bom-waste'
import { useWasteSetMutations } from '../hooks/use-waste-sets'
import { toastOnError } from '../utils/toast-on-error'

const MAX_NAME = 100
const MAX_NOTE = 255

interface WasteSetNameDialogProps {
  /** Trống là thêm bộ mới. */
  set?: WasteSet
  onClose: () => void
  onSaved?: (id: number) => void
}

/** Hộp hỏi tên bộ hao hụt, dùng cho *Thêm bộ* và *Sửa tên*. */
export function WasteSetNameDialog({ set, onClose, onSaved }: WasteSetNameDialogProps) {
  const once = useSingleFlight()
  const { create, update } = useWasteSetMutations()
  const [name, setName] = useState(set?.name ?? '')
  const [note, setNote] = useState(set?.note ?? '')
  const isSaving = create.isPending || update.isPending

  const handleSubmit = (event: FormEvent) => {
    event.preventDefault()
    //  Hộp thoại vẽ ngoài trang nhưng sự kiện vẫn nổi về nơi mở nó.
    event.stopPropagation()
    const body = { name: name.trim(), note: note.trim() }
    if (!body.name) return
    void once(async () => {
      const isSaved = await toastOnError(async () => {
        const saved = set ? await update.mutateAsync({ id: set.id, ...body }) : await create.mutateAsync(body)
        onSaved?.(saved.id)
      })
      if (isSaved) onClose()
    })
  }
  return (
    <Dialog open onOpenChange={(open) => !open && onClose()}>
      <DialogContent className="sm:max-w-md" aria-describedby={undefined}>
        <form onSubmit={handleSubmit} className="grid gap-4">
          <DialogHeader><DialogTitle>{set ? 'Sửa tên bộ hao hụt' : 'Thêm bộ hao hụt'}</DialogTitle></DialogHeader>
          <div className="grid gap-1.5">
            <Label htmlFor="waste-set-name">Tên bộ</Label>
            <Input id="waste-set-name" autoFocus maxLength={MAX_NAME} placeholder="Ví dụ Đóng chai tại xưởng" value={name} onChange={(e) => setName(e.target.value)} />
          </div>
          <div className="grid gap-1.5">
            <Label htmlFor="waste-set-note">Ghi chú (không bắt buộc)</Label>
            <Input id="waste-set-note" maxLength={MAX_NOTE} value={note} onChange={(e) => setNote(e.target.value)} />
          </div>
          <DialogFooter>
            <Button type="button" variant="outline" onClick={onClose}>Hủy</Button>
            <Button type="submit" disabled={!name.trim() || isSaving}>{set ? 'Lưu' : 'Thêm bộ'}</Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  )
}
