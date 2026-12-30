import { ChevronDown, Copy, Download, FilePlus2, GitCompare, MoreHorizontal, NotebookPen, Pencil, Printer, Star, Tag, Trash2 } from 'lucide-react'
import { useState } from 'react'
import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { Button } from '@/shared/ui/button'
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuSeparator, DropdownMenuTrigger } from '@/shared/ui/dropdown-menu'
import { useBomEditHandlers } from '../hooks/use-bom-edit-handlers'
import { useBomLifecycleHandlers, type BomExportScope } from '../hooks/use-bom-lifecycle-handlers'
import type { BomDetail } from '../types/bom'
import type { BomLabelFixRow } from '../utils/bom-label-notes'
import { canFixBomLabel } from '../utils/bom-actions'
import { BomLabelFixDialog } from './bom-label-fix-dialog'
import { BomMetaDialog } from './bom-meta-dialog'
import { BomPrintDialog } from './bom-print-dialog'
import { BomRetireDialog } from './bom-retire-dialog'

/** Nút của hàng thao tác ở điện thoại: chữ 13px, đệm 10px. */
const MOBILE_BTN = 'max-md:gap-1 max-md:px-2.5 max-md:text-[13px]'
/** Trang bản (duoc-CR-860): cao 32px như mọi hàng nút khác; nút việc chính chia đều một hàng thẳng hai mép thẻ. */
const PAGE_BTN = `${MOBILE_BTN} max-md:flex-1`
/** Trang bản, điện thoại: việc chính một hàng riêng DƯỚI hàng số bản; nút ba chấm đứng cuối hàng số bản. Màn rộng: `contents`, vẫn một hàng như cũ. */
const PAGE_MAIN_GROUP = 'contents max-md:order-last max-md:flex max-md:w-full max-md:gap-2 max-md:empty:hidden'
const PAGE_TOOL_GROUP = 'contents max-md:flex max-md:gap-1.5 max-md:empty:hidden'

interface BomActionBarProps {
  bom: BomDetail
  /** Bật chế độ sửa tại chỗ của trang bản. */
  onEdit?: () => void
  exportScope: BomExportScope | null
  /** Các ô của hộp *Sửa nhãn*; trống là bản không sửa thẳng nhãn được. */
  labelFix?: BomLabelFixRow[] | null
}

/**
 * Hàng nút của một bản, gọn (duoc-CR-935): chỉ *Đổi trạng thái* và *Sửa* (bản nháp) nằm ngoài, mọi việc khác ở menu ba chấm, cùng thứ tự
 * với menu dòng của bảng định mức (`bom-row-menu.tsx`). Bản hiệu lực chỉ có *Lập bản sửa* (duoc-CR-929). Việc nào hiện vẫn do
 * `getBomActions` / `getBomEditActions` quyết theo trạng thái và quyền; backend vẫn chặn thật.
 */
export function BomActionBar({ bom, onEdit, exportScope, labelFix }: BomActionBarProps) {
  const { can } = usePermission()
  const edit = useBomEditHandlers(bom)
  const life = useBomLifecycleHandlers(bom, exportScope)
  const [metaOpen, setMetaOpen] = useState(false)
  const [retireOpen, setRetireOpen] = useState(false)
  const [printOpen, setPrintOpen] = useState(false)
  const [labelOpen, setLabelOpen] = useState(false)

  const hasActivate = life.actions.includes('activate')
  const canRetire = life.actions.includes('retire')
  const canSetDefault = life.actions.includes('setDefault')
  const canExport = life.actions.includes('export')
  const canRevise = edit.actions.includes('revise')
  const canDuplicate = edit.actions.includes('duplicate')
  const canMeta = edit.actions.includes('editMeta')
  const canDelete = edit.actions.includes('delete')
  const canPrint = can('bom', 'print')
  const comparedId = can('bom', 'read') ? bom.replaces_bom_id : null
  //  Ba nhóm của menu, có vạch ngăn: làm bản khác và chỉnh bản này; xem và xuất; xóa.
  const hasChange = canRevise || canDuplicate || canMeta || canSetDefault
  const hasOutput = Boolean(comparedId) || canPrint || canExport
  const hasMenu = hasChange || hasOutput || canDelete
  // Chỉ MỘT nút đặc (việc chính nhất): Đổi trạng thái ở bản nháp nếu có quyền, không thì Sửa.
  const editVariant = hasActivate ? 'outline' : 'default'

  return (
    <div className="flex flex-wrap items-center gap-2 max-md:contents">
      <div className={PAGE_MAIN_GROUP}>
        {(hasActivate || canRetire) && (
          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <Button type="button" size="sm" className={PAGE_BTN} variant={hasActivate ? 'default' : 'outline'} disabled={life.busy}>
                Đổi trạng thái
                <ChevronDown className="size-4 max-md:size-3.5" />
              </Button>
            </DropdownMenuTrigger>
            <DropdownMenuContent align="end">
              {hasActivate && <DropdownMenuItem onSelect={() => void life.activate()}>Hiệu lực</DropdownMenuItem>}
              {canRetire && <DropdownMenuItem onSelect={() => setRetireOpen(true)}>Hết hiệu lực</DropdownMenuItem>}
            </DropdownMenuContent>
          </DropdownMenu>
        )}
        {edit.actions.includes('edit') && (
          <Button type="button" size="sm" className={PAGE_BTN} variant={editVariant} onClick={onEdit}>
            <Pencil className="size-4 max-md:size-3.5" />
            Sửa
          </Button>
        )}
        {labelFix && canFixBomLabel(bom, can) && (
          <Button type="button" size="sm" className={PAGE_BTN} onClick={() => setLabelOpen(true)}>
            <Tag className="size-4 max-md:size-3.5" />
            Sửa nhãn
          </Button>
        )}
      </div>
      <div className={PAGE_TOOL_GROUP}>
        {hasMenu && (
          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <Button type="button" size="icon-sm" variant="outline" disabled={edit.pending || life.busy} aria-label="Thao tác khác" title="Thao tác khác">
                <MoreHorizontal className="size-4" />
              </Button>
            </DropdownMenuTrigger>
            <DropdownMenuContent align="end">
              {canRevise && (
                <DropdownMenuItem onSelect={() => void edit.doRevise()}>
                  <FilePlus2 /> Lập bản sửa
                </DropdownMenuItem>
              )}
              {canDuplicate && (
                <DropdownMenuItem onSelect={() => void edit.doDuplicate()}>
                  <Copy /> Nhân bản
                </DropdownMenuItem>
              )}
              {canMeta && (
                <DropdownMenuItem onSelect={() => setMetaOpen(true)}>
                  <NotebookPen /> Sửa ghi chú
                </DropdownMenuItem>
              )}
              {canSetDefault && (
                <DropdownMenuItem onSelect={() => void life.setDefault()}>
                  <Star /> Đặt mặc định
                </DropdownMenuItem>
              )}
              {hasChange && hasOutput && <DropdownMenuSeparator />}
              {comparedId && (
                <DropdownMenuItem asChild>
                  <Link to={appRoutes.production.bomCompareOf(comparedId, bom.id)}>
                    <GitCompare /> So với bản trước
                  </Link>
                </DropdownMenuItem>
              )}
              {canPrint && (
                <DropdownMenuItem onSelect={() => setPrintOpen(true)}>
                  <Printer /> In phiếu
                </DropdownMenuItem>
              )}
              {canExport && (
                <DropdownMenuItem disabled={life.exporting} onSelect={() => void life.exportFile()}>
                  <Download /> Xuất Excel
                </DropdownMenuItem>
              )}
              {canDelete && (hasChange || hasOutput) && <DropdownMenuSeparator />}
              {canDelete && (
                <DropdownMenuItem variant="destructive" disabled={edit.pending} onSelect={() => void edit.doDelete()}>
                  <Trash2 /> Xóa nháp
                </DropdownMenuItem>
              )}
            </DropdownMenuContent>
          </DropdownMenu>
        )}
      </div>
      {printOpen && <BomPrintDialog bomId={bom.id} bomCode={bom.code} baseUnit={bom.base_unit_name} open onOpenChange={setPrintOpen} />}
      {labelOpen && labelFix && <BomLabelFixDialog bom={bom} rows={labelFix} onClose={() => setLabelOpen(false)} />}
      {metaOpen && <BomMetaDialog bom={bom} open onOpenChange={setMetaOpen} />}
      {canRetire && (
        <BomRetireDialog
          open={retireOpen}
          onOpenChange={setRetireOpen}
          pending={life.retiring}
          onConfirm={(reason) => void life.retire(reason, () => setRetireOpen(false))}
        />
      )}
    </div>
  )
}
