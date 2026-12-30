import { Trash2 } from 'lucide-react'

import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Label } from '@/shared/ui/label'
import { cn } from '@/shared/utils/cn'
import type { BomDraftLine } from '../utils/bom-draft'
import type { BomLabelNote } from '../utils/bom-label-notes'
import { BomLabelNote as BomLabelNoteText } from './bom-label-note'
import { BomLineCell, type BomLineCellContext, type BomLineField } from './bom-line-cell'

/** Ô dài (chọn mã, mô tả, ghi chú...) chiếm cả hàng ở điện thoại; ô ngắn (lượng, đơn vị, tỷ trọng, hao hụt) xếp hai cột cho hộp đỡ dài; Cách tính (nhãn dài) xuống cuối nhóm Lượng cần. */
const WIDE_ON_MOBILE: ReadonlySet<BomLineField> = new Set<BomLineField>(['role', 'component', 'text', 'pin', 'same_as', 'supplied', 'note', 'basis'])

const GROUPS: Array<{ title: string; fields: Array<{ field: BomLineField; label: string }> }> = [
  { title: 'Thành phần', fields: [
    { field: 'role', label: 'Vai' }, { field: 'component', label: 'Mã thành phần' }, { field: 'text', label: 'Mô tả (khi chưa có mã)' },
    { field: 'pin', label: 'Ghim bản' }, { field: 'same_as', label: 'Mã cùng ruột' },
  ] },
  { title: 'Lượng cần', fields: [
    { field: 'qty', label: 'Lượng cần' }, { field: 'unit', label: 'Đơn vị' }, { field: 'basis', label: 'Cách tính' },
    { field: 'density', label: 'Tỷ trọng' }, { field: 'loss', label: 'Hao hụt %' },
  ] },
  { title: 'Khác', fields: [{ field: 'supplied', label: 'Bên lo' }, { field: 'note', label: 'Ghi chú' }] },
]

interface BomLineDialogProps {
  line: BomDraftLine | null
  position: number | null
  issues: string[]
  labelNote?: BomLabelNote
  ctx: BomLineCellContext
  onClose: () => void
  onRemove: (uid: string) => void
}

/** Hộp chi tiết MỘT dòng: đủ ô (cả cột phụ ẩn ở bảng rút gọn), dùng cho cả bảng khổ rộng lẫn thẻ khổ 390. Sửa thẳng vào bản nháp, không có bản sao. */
export function BomLineDialog({ line, position, issues, labelNote, ctx, onClose, onRemove }: BomLineDialogProps) {
  return (
    <Dialog open={line !== null} onOpenChange={(open) => !open && onClose()}>
      <DialogContent className="sm:max-w-2xl">
        <DialogHeader>
          <DialogTitle>Dòng {position ?? 'chưa đánh số'}</DialogTitle>
          <DialogDescription>{line?.locked ? 'Dòng này bạn chỉ được xem, chưa được cấp quyền sửa.' : 'Sửa các ô của dòng; thay đổi nằm trong bản nháp tới khi bấm Lưu.'}</DialogDescription>
        </DialogHeader>
        {line && (
          <div className="space-y-4 max-md:space-y-3">
            {issues.length > 0 && (
              <ul className="list-disc space-y-0.5 rounded-md border border-destructive/40 bg-destructive/5 p-2 pl-6 text-sm text-destructive">
                {issues.map((m) => <li key={m}>{m}</li>)}
              </ul>
            )}
            {labelNote && <BomLabelNoteText text={labelNote.text} className="rounded-md bg-warning/15 px-2 py-1.5 text-sm" />}
            {GROUPS.map((g) => (
              <fieldset key={g.title} className="space-y-2">
                <legend className="text-xs font-semibold uppercase text-muted-foreground">{g.title}</legend>
                <div className="grid grid-cols-2 gap-3 max-md:gap-x-2.5 max-md:gap-y-2 sm:grid-cols-2">
                  {g.fields.map(({ field, label }) => (
                    <div key={field} className={cn('min-w-0 space-y-1', WIDE_ON_MOBILE.has(field) && 'col-span-2 sm:col-span-1', field === 'basis' && 'max-sm:order-last')}>
                      <Label>{label}</Label>
                      <BomLineCell line={line} field={field} ctx={ctx} eager />
                    </div>
                  ))}
                </div>
              </fieldset>
            ))}
          </div>
        )}
        {/*  Điện thoại: chân hộp dính đáy màn hình để Xong luôn trong tầm tay dù hộp dài hơn màn; hai nút cao 44px chia đều. */}
        <DialogFooter className="gap-2 max-md:sticky max-md:bottom-0 max-md:z-10 max-md:-mx-6 max-md:-mb-6 max-md:flex-row max-md:rounded-b-lg max-md:border-t max-md:bg-background max-md:px-6 max-md:py-3 max-md:[&>button]:h-11 max-md:[&>button]:flex-1">
          {line && !line.locked && (
            <Button type="button" variant="outline" className="text-destructive" disabled={ctx.disabled} onClick={() => { onRemove(line.uid); onClose() }}>
              <Trash2 className="size-4" />
              Xóa dòng
            </Button>
          )}
          <Button type="button" className="max-md:h-11" onClick={onClose}>Xong</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
