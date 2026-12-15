import { useNavigate } from 'react-router-dom'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { confirm } from '@/shared/ui/confirm-dialog'
import { formatDateTime } from '@/shared/utils/format-date'
import type { BomDetail } from '../types/bom'
import { getBomEditActions } from '../utils/bom-actions'
import { useBomMutations } from './use-bom-mutations'

/**
 * Việc sửa của một bản: nút nào được hiện (`getBomEditActions` theo trạng thái và quyền; backend vẫn chặn thật) và hai thao tác
 * *Lập bản sửa*, *Xóa nháp*. Bấm đúp bị chặn bằng `useSingleFlight`; `pending` chỉ để báo hiệu trên nút.
 */
export function useBomEditHandlers(bom: BomDetail) {
  const { can } = usePermission()
  const navigate = useNavigate()
  const once = useSingleFlight()
  const { revise, remove } = useBomMutations()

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

  return {
    actions: getBomEditActions(bom, can),
    pending: revise.isPending || remove.isPending,
    doRevise,
    doDelete,
  }
}
