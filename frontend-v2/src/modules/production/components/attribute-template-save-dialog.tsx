import { useState } from 'react'
import { toast } from 'sonner'

import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Button } from '@/shared/ui/button'
import { Checkbox } from '@/shared/ui/checkbox'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Input } from '@/shared/ui/input'
import { Label } from '@/shared/ui/label'
import { useAttributeTemplateMutations, useAttributeTemplates } from '../hooks/use-attribute-templates'
import { MAX_TEMPLATE_NAME, toTemplateNameKey, type TemplateCandidate } from '../utils/attribute-template'

interface AttributeTemplateSaveDialogProps {
  suggestedName: string
  itemRole: number
  itemGroup: string
  candidates: TemplateCandidate[]
  onClose: () => void
}

/** Hộp *Lưu thành mẫu* (duoc-CR-890): đặt tên, bỏ tích ô nào hay thay đổi. Trùng tên mẫu mình được sửa thì thay mẫu đó. */
export function AttributeTemplateSaveDialog({ suggestedName, itemRole, itemGroup, candidates, onClose }: AttributeTemplateSaveDialogProps) {
  const once = useSingleFlight()
  const { data: templates = [] } = useAttributeTemplates()
  const { save } = useAttributeTemplateMutations()
  const [name, setName] = useState(suggestedName.slice(0, MAX_TEMPLATE_NAME))
  const [skipped, setSkipped] = useState<ReadonlySet<number>>(new Set())
  const same = templates.find((t) => toTemplateNameKey(t.name) === toTemplateNameKey(name))
  const isLocked = same !== undefined && !same.can_manage
  const kept = candidates.filter((c) => !skipped.has(c.attribute.id))
  const canSave = name.trim() !== '' && kept.length > 0 && !isLocked && !save.isPending

  const toggle = (id: number) => {
    const next = new Set(skipped)
    if (!next.delete(id)) next.add(id)
    setSkipped(next)
  }
  const submit = () =>
    once(async () => {
      if (!canSave) return
      try {
        await save.mutateAsync({ id: same?.id, input: { name: name.trim(), item_role: itemRole, item_group: itemGroup, items: kept.map((c) => c.item) } })
        toast.success(`${same ? 'Đã thay' : 'Đã lưu'} mẫu ${name.trim()}`)
        onClose()
      } catch {
        //  Câu lỗi đã hiện ở thông báo chung; hộp giữ nguyên để sửa.
      }
    })

  return (
    <Dialog open onOpenChange={(open) => !open && !save.isPending && onClose()}>
      <DialogContent className="sm:max-w-md">
        <DialogHeader>
          <DialogTitle>Lưu thành mẫu</DialogTitle>
          <DialogDescription>Lần sau thêm sản phẩm, chọn mẫu này là điền sẵn{itemGroup && ` phân loại ${itemGroup} và`} các ô bên dưới. Mọi người dùng chung.</DialogDescription>
        </DialogHeader>
        <div className="space-y-1.5">
          <Label htmlFor="attribute-template-name">Tên mẫu</Label>
          <Input id="attribute-template-name" autoFocus maxLength={MAX_TEMPLATE_NAME} value={name} placeholder="Ví dụ Chai HDPE tròn 500ml" autoComplete="off" onChange={(e) => setName(e.target.value)}
            onKeyDown={(e) => {
              if (e.key !== 'Enter') return
              //  Hộp nằm trong biểu mẫu sản phẩm: Enter không được tạo luôn mã hàng.
              e.preventDefault()
              void submit()
            }} />
          {same && <p className="text-xs text-muted-foreground">{isLocked ? 'Tên này là mẫu của người khác, hãy đặt tên khác.' : 'Đã có mẫu tên này, lưu là thay mẫu cũ.'}</p>}
        </div>
        <div className="space-y-1.5">
          <p className="text-sm font-medium">Điền sẵn</p>
          <ul className="relative max-h-64 divide-y overflow-y-auto rounded-md border">
            {candidates.map(({ attribute, text }) => (
              <li key={attribute.id}>
                <label className="flex min-h-10 cursor-pointer items-center gap-3 px-3 py-1.5 text-sm hover:bg-muted/50">
                  <Checkbox checked={!skipped.has(attribute.id)} onCheckedChange={() => toggle(attribute.id)} />
                  <span className="shrink-0 text-muted-foreground">{attribute.name}</span>
                  <span className="ml-auto min-w-0 text-right font-medium break-words">{text || <span className="font-normal text-muted-foreground">Ô trống</span>}</span>
                </label>
              </li>
            ))}
          </ul>
        </div>
        <DialogFooter>
          <Button type="button" variant="outline" disabled={save.isPending} onClick={onClose}>Hủy</Button>
          <Button type="button" disabled={!canSave} onClick={() => void submit()}>{same && !isLocked ? 'Thay mẫu cũ' : 'Lưu mẫu'}</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
