import { Progress } from '@/shared/ui/progress'
import { formatQuantity } from '@/shared/utils/format-money'

/** Ô *Đã nhận về* của một dòng: số trên số kèm thanh. Nhận dư vẫn ghi số thật, thanh dừng ở đầy. */
export function ReceivedProgress({ received, total }: { received: string | number; total: string | number }) {
  const target = Number(total) || 0
  const percent = target > 0 ? Math.min(100, Math.max(0, (Number(received) / target) * 100)) : 0
  return (
    <div className="space-y-1">
      <span className="tabular-nums">
        {formatQuantity(received) || '0'}/{formatQuantity(total) || '0'}
      </span>
      <Progress value={percent} className="h-1.5" aria-label="Đã nhận về" />
    </div>
  )
}
