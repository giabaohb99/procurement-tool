import { CircleCheck, Copy, Download, Eye, FilePlus2, GitCompare, MoreHorizontal, NotebookPen, Pencil, PowerOff, Printer, Star, Tag, Trash2 } from 'lucide-react'
import { useState } from 'react'
import { useNavigate } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { Button } from '@/shared/ui/button'
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuSeparator, DropdownMenuTrigger } from '@/shared/ui/dropdown-menu'
import { useBomEditHandlers } from '../hooks/use-bom-edit-handlers'
import { useBomLifecycleHandlers } from '../hooks/use-bom-lifecycle-handlers'
import type { BomSummary } from '../types/bom'
import { canFixBomLabel, type BomActionKey, type BomEditActionKey } from '../utils/bom-actions'
import type { BomLabelFixRow } from '../utils/bom-label-notes'
import { BomLabelFixDialog } from './bom-label-fix-dialog'
import { BomMetaDialog } from './bom-meta-dialog'
import { BomPrintDialog } from './bom-print-dialog'
import { BomRetireDialog } from './bom-retire-dialog'

interface BomRowMenuProps {
  bom: BomSummary
  /** Chạy sau khi bản nháp đã xóa thật (bảng dọn lựa chọn, lùi trang). */
  onDeleted: () => void
  /** Các ô của hộp *Sửa nhãn*; trống là bản không sửa thẳng nhãn được. */
  labelFix?: BomLabelFixRow[] | null
}

/**
 * Menu ba chấm trên từng dòng của bảng định mức trong trang mã (duoc-CR-897): làm được mọi việc của một bản mà không phải mở trang bản.
 * Việc nào hiện do cùng hai hàm với trang bản (`getBomActions`, `getBomEditActions`) quyết theo trạng thái và quyền; máy chủ vẫn chặn thật.
 */
export function BomRowMenu({ bom, onDeleted, labelFix }: BomRowMenuProps) {
  const { can } = usePermission()
  const navigate = useNavigate()
  const edit = useBomEditHandlers(bom, onDeleted)
  const life = useBomLifecycleHandlers(bom, null)
  const [dialog, setDialog] = useState<'meta' | 'print' | 'retire' | 'label' | null>(null)
  const close = () => setDialog(null)
  const has = (key: BomEditActionKey | BomActionKey) => [...edit.actions, ...life.actions].includes(key)
  const busy = edit.pending || life.busy
  const replacedId = bom.replaces_bom_id
  const detailUrl = appRoutes.production.bomDetail(bom.id)

  return (
    //  Menu và hộp thoại vẽ ra ngoài bảng nhưng sự kiện React vẫn nổi lên dòng: không chặn thì bấm mục nào cũng mở trang bản.
    <span onClick={(e) => e.stopPropagation()} onKeyDown={(e) => e.stopPropagation()}>
      <DropdownMenu>
        <DropdownMenuTrigger asChild>
          <Button type="button" size="icon-sm" variant="ghost" disabled={busy} aria-label={`Thao tác bản ${bom.code}`} title="Thao tác">
            <MoreHorizontal className="size-4" />
          </Button>
        </DropdownMenuTrigger>
        <DropdownMenuContent align="end">
          <DropdownMenuItem onSelect={() => void navigate(detailUrl)}>
            <Eye /> Xem chi tiết
          </DropdownMenuItem>
          {has('edit') && (
            <DropdownMenuItem onSelect={() => void navigate(`${detailUrl}?edit=1`)}>
              <Pencil /> Sửa
            </DropdownMenuItem>
          )}
          {labelFix && canFixBomLabel(bom, can) && (
            <DropdownMenuItem onSelect={() => setDialog('label')}>
              <Tag /> Sửa nhãn
            </DropdownMenuItem>
          )}
          {has('revise') && (
            <DropdownMenuItem onSelect={() => void edit.doRevise()}>
              <FilePlus2 /> Lập bản sửa
            </DropdownMenuItem>
          )}
          {has('duplicate') && (
            <DropdownMenuItem onSelect={() => void edit.doDuplicate()}>
              <Copy /> Nhân bản
            </DropdownMenuItem>
          )}
          {has('editMeta') && (
            <DropdownMenuItem onSelect={() => setDialog('meta')}>
              <NotebookPen /> Sửa ghi chú
            </DropdownMenuItem>
          )}
          {(has('activate') || has('setDefault')) && <DropdownMenuSeparator />}
          {has('activate') && (
            <DropdownMenuItem onSelect={() => void life.activate()}>
              <CircleCheck /> Đổi sang Hiệu lực
            </DropdownMenuItem>
          )}
          {has('setDefault') && (
            <DropdownMenuItem onSelect={() => void life.setDefault()}>
              <Star /> Đặt mặc định
            </DropdownMenuItem>
          )}
          {(replacedId !== null || can('bom', 'print') || has('export')) && <DropdownMenuSeparator />}
          {replacedId !== null && (
            <DropdownMenuItem onSelect={() => void navigate(appRoutes.production.bomCompareOf(replacedId, bom.id))}>
              <GitCompare /> So với bản trước
            </DropdownMenuItem>
          )}
          {can('bom', 'print') && (
            <DropdownMenuItem onSelect={() => setDialog('print')}>
              <Printer /> In phiếu
            </DropdownMenuItem>
          )}
          {has('export') && (
            <DropdownMenuItem disabled={life.exporting} onSelect={() => void life.exportFile()}>
              <Download /> Xuất Excel
            </DropdownMenuItem>
          )}
          {(has('retire') || has('delete')) && <DropdownMenuSeparator />}
          {has('retire') && (
            <DropdownMenuItem variant="destructive" onSelect={() => setDialog('retire')}>
              <PowerOff /> Đổi sang Hết hiệu lực
            </DropdownMenuItem>
          )}
          {has('delete') && (
            <DropdownMenuItem variant="destructive" onSelect={() => void edit.doDelete()}>
              <Trash2 /> Xóa nháp
            </DropdownMenuItem>
          )}
        </DropdownMenuContent>
      </DropdownMenu>
      {dialog === 'print' && <BomPrintDialog bomId={bom.id} bomCode={bom.code} baseUnit={bom.base_unit_name} open onOpenChange={close} />}
      {dialog === 'label' && labelFix && <BomLabelFixDialog bom={bom} rows={labelFix} onClose={close} />}
      {dialog === 'meta' && <BomMetaDialog bom={bom} open onOpenChange={close} />}
      {dialog === 'retire' && <BomRetireDialog open onOpenChange={close} pending={life.retiring} onConfirm={(reason) => void life.retire(reason, close)} />}
    </span>
  )
}
