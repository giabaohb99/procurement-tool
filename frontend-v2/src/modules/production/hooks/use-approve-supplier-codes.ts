import { useState } from 'react'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { confirm } from '@/shared/ui/confirm-dialog'
import { useSupplierCodeMutations } from './use-product-supplier-codes'

/**
 * Duyệt một hay nhiều cặp (tab và màn Duyệt dùng chung). Cả lô hoặc không gì: lỗi 400 là MỘT chuỗi backend nối các câu bằng
 * `; ` nên giữ NGUYÊN trong `errorText` để hộp hiện (không tách, không bắt id); `approve` trả `false` để nơi gọi giữ nguyên
 * tick. Thành công trả `true` và đã báo *Đã duyệt N cặp, bỏ qua M cặp đang hiệu lực*.
 */
/** Trần một lô duyệt (khớp `MAX_APPROVE_IDS` ở backend). */
export const MAX_APPROVE_SUPPLIER_CODES = 500

export function useApproveSupplierCodes() {
  const { approve } = useSupplierCodeMutations()
  const [errorText, setErrorText] = useState<string | null>(null)

  async function run(ids: number[]): Promise<boolean> {
    if (ids.length > MAX_APPROVE_SUPPLIER_CODES) {
      toast.error(`Mỗi lần duyệt tối đa ${MAX_APPROVE_SUPPLIER_CODES} cặp, bỏ bớt dòng đã chọn`)
      return false
    }
    // Duyệt cả lô thì hỏi lại (một dòng duyệt thẳng); hủy hộp thì không duyệt và giữ nguyên tick.
    if (ids.length > 1 && !(await confirm({ title: 'Duyệt cặp mã', tone: 'default', confirmLabel: 'Duyệt', message: `Duyệt ${ids.length} cặp đã chọn?` }))) return false
    try {
      const result = await approve.mutateAsync(ids)
      toast.success(`Đã duyệt ${result.approved_count} cặp` + (result.skipped_count ? `, bỏ qua ${result.skipped_count} cặp đang hiệu lực` : ''))
      return true
    } catch (error) {
      setErrorText(extractErrorMessage(error))
      return false
    }
  }

  return { approve: run, pending: approve.isPending, errorText, clearError: () => setErrorText(null) }
}
