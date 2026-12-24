import { useState } from 'react'

import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { MultiPicker } from '@/shared/ui/multi-picker'
import { RequiredMark } from '@/shared/ui/required-mark'
import { useAttributeSectionMutations } from '../hooks/use-attribute-sections'
import type { Attribute, AttributeSection } from '../types/attribute'

interface AttributeSectionDialogProps {
  /** Trống là thêm nhóm mới. */
  section: AttributeSection | null
  attributes: Attribute[]
  onClose: () => void
}

/** Hộp thêm, sửa một nhóm thuộc tính (duoc-CR-895): tên nhóm và các thuộc tính nằm trong nhóm. */
export function AttributeSectionDialog({ section, attributes, onClose }: AttributeSectionDialogProps) {
  const once = useSingleFlight()
  const { save } = useAttributeSectionMutations()
  const [name, setName] = useState(section?.name ?? '')
  const [ids, setIds] = useState(() => (section ? attributes.filter((a) => a.section?.id === section.id).map((a) => a.id) : []))
  const moved = attributes.filter((a) => ids.includes(a.id) && a.section && a.section.id !== section?.id)

  const submit = () =>
    once(async () => {
      if (!name.trim()) return
      try {
        await save.mutateAsync({ id: section?.id, input: { name: name.trim(), attribute_ids: ids } })
        onClose()
      } catch {
        //  Câu lỗi (trùng tên...) đã hiện ở thông báo chung; giữ hộp mở để sửa.
      }
    })

  return (
    <Dialog open onOpenChange={(open) => !open && !save.isPending && onClose()}>
      <DialogContent className="sm:max-w-lg">
        <DialogHeader>
          <DialogTitle>{section ? 'Sửa nhóm' : 'Thêm nhóm'}</DialogTitle>
          <DialogDescription>Mỗi nhóm là một thẻ ở trang sản phẩm. Ví dụ nhóm Kích thước gồm Dài, Rộng, Cao.</DialogDescription>
        </DialogHeader>
        <form
          id="attribute-section-form"
          className="space-y-4"
          onSubmit={(e) => {
            e.preventDefault()
            void submit()
          }}
        >
          <div className="space-y-1.5">
            <Label htmlFor="attribute-section-name">Tên nhóm<RequiredMark /></Label>
            <Input id="attribute-section-name" autoFocus maxLength={100} value={name} onChange={(e) => setName(e.target.value)} placeholder="Ví dụ: Kích thước" />
          </div>
          <div className="space-y-1.5">
            <p className="text-sm font-medium">Thuộc tính trong nhóm</p>
            <MultiPicker clearInTrigger hideSelectAll value={ids} onChange={setIds} disabled={save.isPending} placeholder="Chọn thuộc tính" searchPlaceholder="Tìm thuộc tính…"
              options={attributes.map((a) => ({ id: a.id, label: a.name, hint: a.section?.name ?? '' }))} />
            {moved.length > 0 && <p className="text-xs text-muted-foreground">Chuyển từ nhóm khác sang: {moved.map((a) => a.name).join(', ')}.</p>}
          </div>
        </form>
        <DialogFooter>
          <Button type="button" variant="outline" disabled={save.isPending} onClick={onClose}>Hủy</Button>
          <Button type="submit" form="attribute-section-form" disabled={!name.trim() || save.isPending}>{save.isPending ? 'Đang lưu…' : 'Lưu'}</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
