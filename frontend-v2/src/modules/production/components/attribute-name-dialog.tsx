import { useState } from 'react'

import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'

interface AttributeNameDialogProps {
  title: string
  description: string
  label: string
  current: string
  /** Ghi tên mới; ném lỗi thì hộp giữ nguyên để sửa. */
  onSave: (name: string) => Promise<unknown>
  onClose: () => void
}

/** Hộp đổi một cái tên: dùng cho cả thuộc tính lẫn lựa chọn (duoc-CR-886). */
export function AttributeNameDialog({ title, description, label, current, onSave, onClose }: AttributeNameDialogProps) {
  const once = useSingleFlight()
  const [name, setName] = useState(current)
  const [saving, setSaving] = useState(false)
  const canSave = name.trim() !== '' && name.trim() !== current

  const submit = () =>
    once(async () => {
      if (!canSave) return
      setSaving(true)
      try {
        await onSave(name.trim())
        onClose()
      } catch {
        setSaving(false)
      }
    })

  return (
    <Dialog open onOpenChange={(open) => !open && !saving && onClose()}>
      <DialogContent className="sm:max-w-md">
        <DialogHeader>
          <DialogTitle>{title}</DialogTitle>
          <DialogDescription>{description}</DialogDescription>
        </DialogHeader>
        <form
          id="attribute-name-form"
          className="space-y-1.5"
          onSubmit={(e) => {
            e.preventDefault()
            void submit()
          }}
        >
          <Label htmlFor="attribute-new-name">{label}</Label>
          <Input id="attribute-new-name" autoFocus maxLength={100} value={name} onChange={(e) => setName(e.target.value)} />
        </form>
        <DialogFooter>
          <Button type="button" variant="outline" disabled={saving} onClick={onClose}>Hủy</Button>
          <Button type="submit" form="attribute-name-form" disabled={!canSave || saving}>Lưu</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
