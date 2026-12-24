import { useNavigate } from 'react-router-dom'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { formatDateTime } from '@/shared/utils/format-date'
import type { BomSummary } from '../types/bom'
import { getBomEditActions } from '../utils/bom-actions'
import { useBomMutations } from './use-bom-mutations'
import { useDeleteBomDraft } from './use-delete-bom-draft'

/**
 * Việc sửa của một bản: nút nào được hiện (`getBomEditActions` theo trạng thái và quyền; backend vẫn chặn thật) và hai thao tác
 * *Lập bản sửa*, *Xóa nháp*. Bấm đúp bị chặn bằng `useSingleFlight`; `pending` chỉ để báo hiệu trên nút.
 * `onDeleted`: việc làm sau khi xóa xong; không truyền thì về tab Định mức của mã.
 */
export function useBomEditHandlers(bom: BomSummary, onDeleted?: () => void) {
  const { can } = usePermission()
  const navigate = useNavigate()
  const once = useSingleFlight()
  const { revise } = useBomMutations()
  const { deleteDraft, pending: deleting } = useDeleteBomDraft()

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

  const doDelete = async () => {
    if (!(await deleteDraft(bom))) return
    if (onDeleted) onDeleted()
    else void navigate(`${appRoutes.production.productDetail(bom.product_id)}?tab=bom`)
  }

  return {
    actions: getBomEditActions(bom, can),
    pending: revise.isPending || deleting,
    doRevise,
    doDelete,
  }
}
