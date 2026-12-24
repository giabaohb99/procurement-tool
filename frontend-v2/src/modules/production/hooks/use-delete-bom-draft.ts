import { useCallback } from 'react'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { confirm } from '@/shared/ui/confirm-dialog'
import type { BomSummary } from '../types/bom'
import { useBomMutations } from './use-bom-mutations'

/**
 * Xóa một bản định mức NHÁP: hỏi lại, gọi máy chủ, báo kết quả. Dùng chung cho trang bản và bảng định mức của trang mã.
 * `deleteDraft` trả `true` khi đã xóa thật, để nơi gọi tự điều hướng hoặc dọn lựa chọn. Bấm đúp bị chặn bằng `useSingleFlight`.
 */
export function useDeleteBomDraft() {
  const once = useSingleFlight()
  const { remove } = useBomMutations()
  const { mutateAsync } = remove

  const deleteDraft = useCallback(
    async (bom: Pick<BomSummary, 'id' | 'code'>): Promise<boolean> => {
      let deleted = false
      await once(async () => {
        if (!(await confirm({ title: 'Xóa bản nháp', message: `Xóa bản nháp ${bom.code}? Mọi dòng của bản này bị xóa theo.`, confirmLabel: 'Xóa' }))) return
        try {
          await mutateAsync(bom.id)
          toast.success('Đã xóa bản nháp')
          deleted = true
        } catch (error) {
          toast.error(extractErrorMessage(error))
        }
      })
      return deleted
    },
    [once, mutateAsync],
  )

  return { deleteDraft, pending: remove.isPending }
}
