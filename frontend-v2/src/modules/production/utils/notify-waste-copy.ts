import { toast } from 'sonner'

import type { WasteCopyResult } from '../types/bom-waste'
import { toastOnError } from './toast-on-error'

/** Báo kết quả chép khoản vào định mức: thêm mấy khoản, bỏ qua khoản nào vì đã có; *Hoàn tác* gỡ đúng các khoản vừa thêm. */
export function notifyWasteCopy({ added, skipped }: WasteCopyResult, source: string, onUndo: (ids: number[]) => Promise<unknown>): void {
  const skippedText = skipped.length > 0 ? `Bỏ qua khoản đã có: ${skipped.join(', ')}` : undefined
  if (added.length === 0) {
    toast.info(skippedText ? 'Không thêm khoản nào' : `${source} chưa có khoản nào`, { description: skippedText })
    return
  }
  toast.success(`Đã thêm ${added.length} khoản từ ${source}`, {
    description: skippedText,
    action: { label: 'Hoàn tác', onClick: () => void toastOnError(() => onUndo(added.map((i) => i.id))) },
  })
}
