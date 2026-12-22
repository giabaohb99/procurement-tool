import { Download, ExternalLink, FilePlus2, GitCompare, MoreHorizontal, Pencil, PowerOff, Printer, Trash2 } from 'lucide-react'
import { useState } from 'react'
import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { Button } from '@/shared/ui/button'
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuSeparator, DropdownMenuTrigger } from '@/shared/ui/dropdown-menu'
import { cn } from '@/shared/utils/cn'
import { useBomEditHandlers } from '../hooks/use-bom-edit-handlers'
import { useBomLifecycleHandlers, type BomExportScope } from '../hooks/use-bom-lifecycle-handlers'
import type { BomDetail } from '../types/bom'
import { BomMetaDialog } from './bom-meta-dialog'
import { BomPrintDialog } from './bom-print-dialog'
import { BomRetireDialog } from './bom-retire-dialog'

/** Nút của hàng thao tác ở điện thoại: chữ 13px, đệm 10px. Trong tab của mã giữ cao 32px (duoc-CR-836, cùng cỡ thanh công cụ CR-833). */
const MOBILE_BTN = 'max-md:gap-1 max-md:px-2.5 max-md:text-[13px]'
/** Trang bản (duoc-CR-860): cao 32px như mọi hàng nút khác; nút việc chính chia đều một hàng thẳng hai mép thẻ. */
const PAGE_BTN = `${MOBILE_BTN} max-md:flex-1`
/** Trang bản, điện thoại: việc chính một hàng riêng DƯỚI hàng số bản; nút phụ (so, in, ba chấm) đứng cuối hàng số bản. Màn rộng: `contents`, vẫn một hàng như cũ. */
const PAGE_MAIN_GROUP = 'contents max-md:order-last max-md:flex max-md:w-full max-md:gap-2 max-md:empty:hidden'
const PAGE_TOOL_GROUP = 'contents max-md:flex max-md:gap-1.5 max-md:empty:hidden'

interface BomActionBarProps {
  bom: BomDetail
  /** `tab`: trong tab Định mức của mã (Sửa đi sang trang bản, có thêm *Mở trang bản*). `page`: ở trang bản (Sửa bật chế độ sửa tại chỗ). */
  mode: 'tab' | 'page'
  onEdit?: () => void
  exportScope: BomExportScope | null
}

/**
 * Hàng nút của một bản, có thứ bậc: việc chính (Lên hiệu lực, Đặt mặc định, Sửa, Lập bản sửa, Mở trang bản) nằm sẵn trên thẻ,
 * việc phụ hoặc ít dùng (Sửa ghi chú, Xuất Excel, Hết hiệu lực, Xóa nháp) gom vào menu ba chấm. Nút nào hiện vẫn do
 * `getBomActions` / `getBomEditActions` quyết theo trạng thái và quyền; backend vẫn chặn thật.
 */
export function BomActionBar({ bom, mode, onEdit, exportScope }: BomActionBarProps) {
  const { can } = usePermission()
  const edit = useBomEditHandlers(bom)
  const life = useBomLifecycleHandlers(bom, exportScope)
  const [metaOpen, setMetaOpen] = useState(false)
  const [retireOpen, setRetireOpen] = useState(false)
  const [printOpen, setPrintOpen] = useState(false)
  const pagePath = appRoutes.production.bomDetail(bom.id)

  const hasActivate = life.actions.includes('activate')
  const canMeta = edit.actions.includes('editMeta')
  const canExport = life.actions.includes('export')
  const canRetire = life.actions.includes('retire')
  const canDelete = edit.actions.includes('delete')
  const hasMenu = canMeta || canExport || canRetire || canDelete
  // Chỉ MỘT nút đặc (việc chính nhất): Lên hiệu lực nếu có, không thì Sửa.
  const btn = mode === 'page' ? PAGE_BTN : MOBILE_BTN
  const iconBtn = `${MOBILE_BTN} max-md:size-8 max-md:px-0`
  const editVariant = hasActivate ? 'outline' : 'default'

  return (
    <div className={cn('flex flex-wrap items-center gap-2 max-md:gap-1.5', mode === 'page' && 'max-md:contents')}>
      <div className={mode === 'page' ? PAGE_MAIN_GROUP : 'contents'}>
        {hasActivate && (
          <Button type="button" size="sm" className={btn} disabled={life.busy} onClick={() => void life.activate()}>
            Lên hiệu lực
          </Button>
        )}
        {life.actions.includes('setDefault') && (
          <Button type="button" size="sm" className={btn} variant="outline" disabled={life.busy} onClick={() => void life.setDefault()}>
            Đặt mặc định
          </Button>
        )}
        {edit.actions.includes('edit') &&
          (mode === 'page' ? (
            <Button type="button" size="sm" className={btn} variant={editVariant} onClick={onEdit}>
              <Pencil className="size-4 max-md:size-3.5" />
              Sửa
            </Button>
          ) : (
            <Button asChild size="sm" variant={editVariant} className={btn}>
              <Link to={`${pagePath}?edit=1`}>
                <Pencil className="size-4 max-md:size-3.5" />
                Sửa
              </Link>
            </Button>
          ))}
        {edit.actions.includes('revise') && (
          <Button type="button" size="sm" className={btn} variant="outline" disabled={edit.pending} onClick={() => void edit.doRevise()}>
            <FilePlus2 className="size-4 max-md:size-3.5" />
            Lập bản sửa
          </Button>
        )}
        {mode === 'tab' && can('bom', 'read') && (
          <Button asChild size="sm" variant="ghost" className={btn}>
            <Link to={pagePath}>
              <ExternalLink className="size-4 max-md:size-3.5" />
              Mở trang bản
            </Link>
          </Button>
        )}
      </div>
      <div className={mode === 'page' ? PAGE_TOOL_GROUP : 'contents'}>
        {/* duoc-CR-824 (đợt 2b): so với bản trước (cần `bom.read`, có khi bản này là bản thay của bản khác) và in phiếu (cần `bom.print`). */}
        {bom.replaces_bom_id && can('bom', 'read') && (
          <Button asChild size="sm" variant="outline" className={iconBtn}>
            <Link to={appRoutes.production.bomCompareOf(bom.replaces_bom_id, bom.id)} title="So với bản trước">
              <GitCompare className="size-4 max-md:size-4" />
              <span className="max-md:sr-only">So với bản trước</span>
            </Link>
          </Button>
        )}
        {can('bom', 'print') && (
          <Button type="button" size="sm" variant="outline" className={iconBtn} title="In phiếu" onClick={() => setPrintOpen(true)}>
            <Printer className="size-4 max-md:size-4" />
            <span className="max-md:sr-only">In</span>
          </Button>
        )}
        {hasMenu && (
          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <Button type="button" size="icon-sm" variant="outline" aria-label="Thao tác khác" title="Thao tác khác">
                <MoreHorizontal className="size-4" />
              </Button>
            </DropdownMenuTrigger>
            <DropdownMenuContent align="end">
              {canMeta && (
                <DropdownMenuItem onSelect={() => setMetaOpen(true)}>
                  <Pencil /> Sửa ghi chú
                </DropdownMenuItem>
              )}
              {canExport && (
                <DropdownMenuItem disabled={life.exporting} onSelect={() => void life.exportFile()}>
                  <Download /> Xuất Excel
                </DropdownMenuItem>
              )}
              {(canRetire || canDelete) && (canMeta || canExport) && <DropdownMenuSeparator />}
              {canRetire && (
                <DropdownMenuItem variant="destructive" disabled={life.busy} onSelect={() => setRetireOpen(true)}>
                  <PowerOff /> Hết hiệu lực
                </DropdownMenuItem>
              )}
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
