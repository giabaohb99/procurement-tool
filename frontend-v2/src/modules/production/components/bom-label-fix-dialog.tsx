import { useState } from 'react'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { BOM_LINE_ROLE_CODE } from '@/shared/constants/statuses'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { useBomMutations } from '../hooks/use-bom-mutations'
import type { BomSummary } from '../types/bom'
import type { BomLabelFixRow } from '../utils/bom-label-notes'
import { listBrowseItemRoles } from '../utils/item-roles'
import { BomComponentPicker } from './bom-component-picker'

interface BomLabelFixDialogProps {
  bom: Pick<BomSummary, 'id' | 'code'>
  rows: BomLabelFixRow[]
  onClose: () => void
}

/**
 * Hộp *Sửa nhãn* (duoc-CR-937): đổi mã nhãn ngay trên bản đang hiệu lực khi chưa sản xuất lần nào. Mã đúng tên đã điền sẵn nên thường chỉ cần
 * bấm Lưu. Nơi gọi chỉ dựng hộp khi mở, nên các ô khởi từ `rows` một lần.
 */
export function BomLabelFixDialog({ bom, rows: initial, onClose }: BomLabelFixDialogProps) {
  const once = useSingleFlight()
  const { fixLabels } = useBomMutations()
  const [rows, setRows] = useState(initial)
  const ready = rows.every((r) => r.componentId !== null)

  const submit = () =>
    once(async () => {
      const items = rows.flatMap((r) => (r.componentId === null ? [] : [{ line_id: r.lineId, component_id: r.componentId }]))
      try {
        await fixLabels.mutateAsync({ id: bom.id, items })
        toast.success('Đã đổi nhãn')
        onClose()
      } catch (error) {
        toast.error(extractErrorMessage(error))
      }
    })

  return (
    <Dialog open onOpenChange={(open) => !open && onClose()}>
      <DialogContent className="sm:max-w-lg">
        <DialogHeader>
          <DialogTitle>Sửa nhãn</DialogTitle>
          <DialogDescription>{bom.code} chưa sản xuất lần nào nên đổi nhãn được ngay, bản vẫn hiệu lực.</DialogDescription>
        </DialogHeader>
        <div className="space-y-4">
          {rows.map((row, i) => (
            <div key={row.lineId ?? `new-${i}`} className="min-w-0 space-y-1.5 text-sm">
              <p className="text-muted-foreground">
                {row.current ? <>Đang dùng: {row.current.code ? `${row.current.code} · ` : ''}{row.current.name}</> : 'Bản này chưa có nhãn'}
              </p>
              <BomComponentPicker
                value={row.componentId}
                currentLabel={row.label}
                ariaLabel={`Nhãn mới ${i + 1}`}
                browseRoles={listBrowseItemRoles(BOM_LINE_ROLE_CODE.LABEL)}
                disabled={fixLabels.isPending}
                onPick={(p) => setRows((all) => all.map((r, at) => (at === i ? { ...r, componentId: p?.id ?? null, label: p ? `${p.code} · ${p.name}` : '' } : r)))}
              />
            </div>
          ))}
        </div>
        <DialogFooter>
          <Button type="button" variant="outline" className="max-md:h-11" onClick={onClose}>Hủy</Button>
          <Button type="button" className="max-md:h-11" disabled={!ready || fixLabels.isPending} onClick={() => void submit()}>Lưu</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
