import { ExternalLink, FilePlus2, Pencil, Trash2 } from 'lucide-react'
import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Button } from '@/shared/ui/button'
import { confirm } from '@/shared/ui/confirm-dialog'
import { formatDateTime } from '@/shared/utils/format-date'
import { BomMetaDialog } from './bom-meta-dialog'
import { useBomMutations } from '../hooks/use-bom-mutations'
import type { BomDetail } from '../types/bom'
import { getBomEditActions } from '../utils/bom-actions'

interface BomEditActionsProps {
  bom: BomDetail
  /** `tab`: trong tab Định mức của mã (Sửa đi sang trang bản, có thêm *Mở trang bản*). `page`: ở trang bản (Sửa bật chế độ sửa tại chỗ). */
  mode: 'tab' | 'page'
  onEdit?: () => void
}

/** Nút *Sửa*, *Lập bản sửa*, *Xóa nháp*, *Mở trang bản* theo trạng thái và quyền (`getBomEditActions`). Backend vẫn chặn thật. */
export function BomEditActions({ bom, mode, onEdit }: BomEditActionsProps) {
  const { can } = usePermission()
  const navigate = useNavigate()
  const once = useSingleFlight()
  const { revise, remove } = useBomMutations()
  const actions = getBomEditActions(bom, can)
  const [metaOpen, setMetaOpen] = useState(false)
  const pagePath = appRoutes.production.bomDetail(bom.id)

  const doRevise = () =>
    once(async () => {
      try {
        const result = await revise.mutateAsync(bom.id)
        const when = result.created ? '' : `. Sửa lần cuối: ${result.bom.updated_by_name ?? ''} ${formatDateTime(result.bom.updated_at)}`.trimEnd()
        toast.success(`${result.message}${when}`)
        void navigate(`${appRoutes.production.bomDetail(result.bom.id)}?edit=1`)
      } catch (error) {
        toast.error(extractErrorMessage(error))
      }
    })

  const doDelete = () =>
    once(async () => {
      if (!(await confirm({ title: 'Xóa bản nháp', message: `Xóa bản nháp ${bom.code}? Mọi dòng của bản này bị xóa theo.`, confirmLabel: 'Xóa' }))) return
      try {
        await remove.mutateAsync(bom.id)
        toast.success('Đã xóa bản nháp')
        void navigate(`${appRoutes.production.productDetail(bom.product_id)}?tab=bom`)
      } catch (error) {
        toast.error(extractErrorMessage(error))
      }
    })

  return (
    <div className="flex flex-wrap items-center gap-2">
      {actions.includes('edit') &&
        (mode === 'page' ? (
          <Button type="button" size="sm" onClick={onEdit}>
            <Pencil className="size-4" />
            Sửa
          </Button>
        ) : (
          <Button asChild size="sm">
            <Link to={`${pagePath}?edit=1`}>
              <Pencil className="size-4" />
              Sửa
            </Link>
          </Button>
        ))}
      {actions.includes('editMeta') && (
        <>
          <Button type="button" size="sm" variant="outline" onClick={() => setMetaOpen(true)}>
            <Pencil className="size-4" />
            Sửa ghi chú
          </Button>
          {metaOpen && <BomMetaDialog bom={bom} open onOpenChange={setMetaOpen} />}
        </>
      )}
      {actions.includes('revise') && (
        <Button type="button" size="sm" variant="outline" disabled={revise.isPending} onClick={() => void doRevise()}>
          <FilePlus2 className="size-4" />
          Lập bản sửa
        </Button>
      )}
      {actions.includes('delete') && (
        <Button type="button" size="sm" variant="outline" className="text-destructive" disabled={remove.isPending} onClick={() => void doDelete()}>
          <Trash2 className="size-4" />
          Xóa nháp
        </Button>
      )}
      {mode === 'tab' && can('bom', 'read') && (
        <Button asChild size="sm" variant="outline">
          <Link to={pagePath}>
            <ExternalLink className="size-4" />
            Mở trang bản
          </Link>
        </Button>
      )}
    </div>
  )
}
