import { useState } from 'react'

import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { useAssignAttributeGroups } from '../hooks/use-assign-attribute-groups'
import type { AttributeDetail } from '../types/attribute'
import { AttributeGroupPicker } from './attribute-group-picker'

/** Hộp tích chọn các phân loại có ô của thuộc tính này (duoc-CR-886). */
export function AttributeGroupDialog({ attribute, onClose }: { attribute: AttributeDetail; onClose: () => void }) {
  const once = useSingleFlight()
  const assign = useAssignAttributeGroups()
  const [initial] = useState<ReadonlySet<number>>(() => new Set(attribute.groups.map((g) => g.id)))
  const [picked, setPicked] = useState(() => new Set(initial))
  const [saving, setSaving] = useState(false)
  const changes = [...new Set([...initial, ...picked])]
    .filter((id) => picked.has(id) !== initial.has(id))
    .map((groupId) => ({ groupId, assigned: picked.has(groupId) }))

  const save = () =>
    once(async () => {
      setSaving(true)
      try {
        await assign(attribute.id, changes)
        onClose()
      } catch {
        //  Câu lỗi đã hiện ở thông báo chung; giữ hộp mở để lưu lại.
        setSaving(false)
      }
    })

  return (
    <Dialog open onOpenChange={(open) => !open && !saving && onClose()}>
      <DialogContent className="sm:max-w-md">
        <DialogHeader>
          <DialogTitle>Phân loại có ô {attribute.name}</DialogTitle>
          <DialogDescription>Mã thuộc phân loại được tích sẽ có sẵn ô này. Bỏ tích thì giá trị đã nhập vẫn giữ.</DialogDescription>
        </DialogHeader>
        <AttributeGroupPicker picked={picked} pinned={initial} onChange={setPicked} disabled={saving} />
        <DialogFooter className="items-center">
          <span className="mr-auto text-sm text-muted-foreground max-sm:mr-0">Đang chọn {picked.size}</span>
          <Button type="button" variant="outline" disabled={saving} onClick={onClose}>Hủy</Button>
          <Button type="button" disabled={changes.length === 0 || saving} onClick={() => void save()}>{saving ? 'Đang lưu…' : 'Lưu'}</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
