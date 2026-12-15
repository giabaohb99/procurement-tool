import { Trash2 } from 'lucide-react'

import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Label } from '@/shared/ui/label'
import type { BomDraftLine } from '../utils/bom-draft'
import { BomLineCell, type BomLineCellContext, type BomLineField } from './bom-line-cell'

const GROUPS: Array<{ title: string; fields: Array<{ field: BomLineField; label: string }> }> = [
  { title: 'Thành phần', fields: [
    { field: 'role', label: 'Vai' }, { field: 'component', label: 'Mã thành phần' }, { field: 'text', label: 'Mô tả (khi chưa có mã)' },
    { field: 'pin', label: 'Ghim bản' }, { field: 'same_as', label: 'Mã cùng ruột' },
  ] },
  { title: 'Lượng', fields: [
    { field: 'qty', label: 'Lượng' }, { field: 'basis', label: 'Cách tính' }, { field: 'unit', label: 'Đơn vị' },
    { field: 'density', label: 'Tỷ trọng' }, { field: 'loss', label: 'Hao hụt %' },
  ] },
  { title: 'Khác', fields: [{ field: 'supplied', label: 'Bên lo' }, { field: 'note', label: 'Ghi chú' }] },
]

interface BomLineDialogProps {
  line: BomDraftLine | null
  position: number | null
  issues: string[]
  ctx: BomLineCellContext
  onClose: () => void
  onRemove: (uid: string) => void
}

/** Hộp chi tiết MỘT dòng: đủ ô (cả cột phụ ẩn ở bảng rút gọn), dùng cho cả bảng khổ rộng lẫn thẻ khổ 390. Sửa thẳng vào bản nháp, không có bản sao. */
export function BomLineDialog({ line, position, issues, ctx, onClose, onRemove }: BomLineDialogProps) {
  return (
    <Dialog open={line !== null} onOpenChange={(open) => !open && onClose()}>
      <DialogContent className="sm:max-w-2xl">
        <DialogHeader>
          <DialogTitle>Dòng {position ?? 'chưa đánh số'}</DialogTitle>
          <DialogDescription>Sửa các ô của dòng; thay đổi nằm trong bản nháp tới khi bấm Lưu.</DialogDescription>
        </DialogHeader>
        {line && (
          <div className="space-y-4">
            {issues.length > 0 && (
              <ul className="list-disc space-y-0.5 rounded-md border border-destructive/40 bg-destructive/5 p-2 pl-6 text-sm text-destructive">
                {issues.map((m) => <li key={m}>{m}</li>)}
              </ul>
            )}
            {GROUPS.map((g) => (
              <fieldset key={g.title} className="space-y-2">
                <legend className="text-xs font-semibold uppercase text-muted-foreground">{g.title}</legend>
                <div className="grid gap-3 sm:grid-cols-2">
                  {g.fields.map(({ field, label }) => (
                    <div key={field} className="space-y-1">
                      <Label>{label}</Label>
                      <BomLineCell line={line} field={field} ctx={ctx} eager />
                    </div>
                  ))}
                </div>
              </fieldset>
            ))}
          </div>
        )}
        <DialogFooter className="gap-2">
          {line && (
            <Button type="button" variant="outline" className="text-destructive" disabled={ctx.disabled} onClick={() => { onRemove(line.uid); onClose() }}>
              <Trash2 className="size-4" />
              Xóa dòng
            </Button>
          )}
          <Button type="button" onClick={onClose}>Xong</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
