import { useState } from 'react'
import { toast } from 'sonner'

import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Label } from '@/shared/ui/label'
import { SearchSelect } from '@/shared/ui/search-select'
import { useAttributeMutations } from '../hooks/use-attributes'
import type { AttributeDetail, AttributeOption } from '../types/attribute'

interface AttributeOptionMergeDialogProps {
  attribute: AttributeDetail
  source: AttributeOption
  onClose: () => void
}

/** Hộp *Gộp lựa chọn* (duoc-CR-886): dồn các cách ghi khác nhau của cùng một thứ (Chai Pet, Nhựa PET) về một lựa chọn. */
export function AttributeOptionMergeDialog({ attribute, source, onClose }: AttributeOptionMergeDialogProps) {
  const once = useSingleFlight()
  const { mergeOption } = useAttributeMutations()
  const [targetId, setTargetId] = useState('')
  const targets = attribute.options.filter((o) => o.id !== source.id && o.is_active)
  const target = targets.find((o) => String(o.id) === targetId)
  const count = (source.product_count ?? 0).toLocaleString('vi-VN')

  const submit = () =>
    once(async () => {
      if (!target) return
      try {
        await mergeOption.mutateAsync({ id: attribute.id, optionId: source.id, targetId: target.id })
        toast.success(`Đã gộp vào "${target.label}"`)
        onClose()
      } catch {
        //  Câu lỗi đã hiện ở thông báo chung; giữ hộp mở.
      }
    })

  return (
    <Dialog open onOpenChange={(open) => !open && !mergeOption.isPending && onClose()}>
      <DialogContent className="sm:max-w-md">
        <DialogHeader>
          <DialogTitle>{`Gộp "${source.label}"`}</DialogTitle>
          <DialogDescription>Dùng khi hai lựa chọn là cùng một thứ nhưng ghi khác nhau.</DialogDescription>
        </DialogHeader>
        <div className="space-y-1.5">
          <Label htmlFor="attribute-merge-target">Gộp vào</Label>
          <SearchSelect id="attribute-merge-target" value={targetId} onChange={setTargetId} placeholder="Chọn lựa chọn giữ lại" searchPlaceholder="Tìm lựa chọn…"
            options={targets.map((o) => ({ value: String(o.id), label: o.label, hint: `${(o.product_count ?? 0).toLocaleString('vi-VN')} mã` }))} />
        </div>
        {target && (
          <p className="rounded-md bg-muted px-3 py-2 text-sm">
            {source.product_count
              ? <>{count} mã đang ghi <strong>{source.label}</strong> sẽ chuyển thành <strong>{target.label}</strong>, rồi xóa <strong>{source.label}</strong>. Không hoàn tác được.</>
              : <>Chưa mã nào dùng <strong>{source.label}</strong>, lựa chọn này sẽ bị xóa.</>}
          </p>
        )}
        <DialogFooter>
          <Button type="button" variant="outline" disabled={mergeOption.isPending} onClick={onClose}>Hủy</Button>
          <Button type="button" disabled={!target || mergeOption.isPending} onClick={() => void submit()}>Gộp</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
