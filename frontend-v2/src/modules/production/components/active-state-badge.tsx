import { Badge } from '@/shared/ui/badge'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'

/** Nhãn *Đang dùng* / *Ngừng* của một dòng danh mục: nền nhạt, để cả cột không thành một dãy khối màu đậm. */
export function ActiveStateBadge({ active }: { active: boolean }) {
  return (
    <Badge variant="outline" className={cn('border-transparent', TONE_CLASS[active ? 'done' : 'neutral'])}>
      {active ? 'Đang dùng' : 'Ngừng'}
    </Badge>
  )
}
