import { useNavigate } from 'react-router-dom'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { appRoutes } from '@/shared/constants/app-routes'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import type { BomSummary } from '../types/bom'
import { useBomMutations } from './use-bom-mutations'

/** *Nhân bản* một định mức thành bản nháp mới rồi mở bản đó để sửa (duoc-CR-930). Mỗi lần bấm ra một bản, bấm đúp chỉ tính một. */
export function useDuplicateBom() {
  const navigate = useNavigate()
  const once = useSingleFlight()
  const { duplicate } = useBomMutations()

  const duplicateBom = (bom: Pick<BomSummary, 'id' | 'code'>) =>
    once(async () => {
      try {
        const copy = await duplicate.mutateAsync(bom.id)
        toast.success(`Đã nhân bản ${bom.code} thành bản nháp ${copy.code}`)
        void navigate(`${appRoutes.production.bomDetail(copy.id)}?edit=1`)
      } catch (error) {
        toast.error(extractErrorMessage(error))
      }
    })

  return { duplicateBom, pending: duplicate.isPending }
}
