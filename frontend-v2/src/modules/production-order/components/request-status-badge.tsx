import { Badge } from '@/shared/ui/badge'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { orderStatusDef } from '../config/order-status'
import { requestStatusDef } from '../config/request-status'

/** Huy hiệu trạng thái Yêu cầu sản xuất. Chữ lấy của máy chủ, màu lấy ở bảng cấu hình. */
export function RequestStatusBadge({ status, label }: { status: number; label?: string }) {
  const def = requestStatusDef(status)
  return (
    <Badge variant="outline" className={TONE_CLASS[def.tone]}>
      {label || def.label}
    </Badge>
  )
}

/** Nhãn *Đang vướng*: mỗi trạng thái vướng của các đơn liên quan một huy hiệu, ví dụ *Tạm ngưng*. */
export function BlockedBadges({ statuses }: { statuses: number[] }) {
  if (statuses.length === 0) return null
  return (
    <span className="flex flex-wrap gap-1">
      {statuses.map((status) => (
        <Badge key={status} variant="outline" className={TONE_CLASS.returned}>
          {orderStatusDef(status).label}
        </Badge>
      ))}
    </span>
  )
}
