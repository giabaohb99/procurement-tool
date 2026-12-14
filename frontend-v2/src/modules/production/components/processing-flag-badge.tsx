import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import type { ProcessingFlag } from '../types/production-order'

/** Cờ hạn xử lý của Điều phối thành phẩm: quá 3 ngày chưa xác nhận là *Lưu ý*, quá 5 ngày là *Trễ*. Trong hạn thì không vẽ. */
export function ProcessingFlagBadge({ flag, className }: { flag: ProcessingFlag; className?: string }) {
  if (flag !== 'warn' && flag !== 'late') return null
  return (
    <span
      title={flag === 'late' ? 'Quá 5 ngày chưa xác nhận' : 'Quá 3 ngày chưa xác nhận'}
      className={cn(
        'inline-flex shrink-0 items-center rounded-full px-1.5 py-0.5 text-[11px] font-semibold',
        flag === 'late' ? TONE_CLASS.danger : TONE_CLASS.pending,
        className,
      )}
    >
      {flag === 'late' ? 'Trễ' : 'Lưu ý'}
    </span>
  )
}
