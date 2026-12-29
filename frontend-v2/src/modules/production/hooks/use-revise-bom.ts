import { useNavigate } from 'react-router-dom'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { appRoutes } from '@/shared/constants/app-routes'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { formatDateTime } from '@/shared/utils/format-date'
import { useBomMutations } from './use-bom-mutations'

/** *Lập bản sửa* từ một bản hiệu lực rồi mở bản nháp để sửa ngay. Đã có bản sửa đang mở thì mở bản đó. */
export function useReviseBom() {
  const navigate = useNavigate()
  const once = useSingleFlight()
  const { revise } = useBomMutations()

  const reviseBom = (bomId: number) =>
    once(async () => {
      try {
        const result = await revise.mutateAsync(bomId)
        const when = result.created ? '' : `. Sửa lần cuối: ${result.bom.updated_by_name ?? ''} ${formatDateTime(result.bom.updated_at)}`.trimEnd()
        toast.success(`${result.message}${when}`)
        void navigate(`${appRoutes.production.bomDetail(result.bom.id)}?edit=1`)
      } catch (error) {
        toast.error(extractErrorMessage(error))
      }
    })

  return { reviseBom, pending: revise.isPending }
}
