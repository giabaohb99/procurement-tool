import { useNavigate } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import type { BomSummary } from '../types/bom'
import { getBomEditActions } from '../utils/bom-actions'
import { useDeleteBomDraft } from './use-delete-bom-draft'
import { useReviseBom } from './use-revise-bom'

/**
 * Việc sửa của một bản: nút nào được hiện (`getBomEditActions` theo trạng thái và quyền; backend vẫn chặn thật) và hai thao tác
 * *Lập bản sửa*, *Xóa nháp*. `pending` chỉ để báo hiệu trên nút.
 * `onDeleted`: việc làm sau khi xóa xong; không truyền thì về tab Định mức của mã.
 */
export function useBomEditHandlers(bom: BomSummary, onDeleted?: () => void) {
  const { can } = usePermission()
  const navigate = useNavigate()
  const { reviseBom, pending: revising } = useReviseBom()
  const { deleteDraft, pending: deleting } = useDeleteBomDraft()

  const doDelete = async () => {
    if (!(await deleteDraft(bom))) return
    if (onDeleted) onDeleted()
    else void navigate(`${appRoutes.production.productDetail(bom.product_id)}?tab=bom`)
  }

  return {
    actions: getBomEditActions(bom, can),
    pending: revising || deleting,
    doRevise: () => reviseBom(bom.id),
    doDelete,
  }
}
