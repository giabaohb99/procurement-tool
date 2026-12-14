import type { ReactNode } from 'react'

import { Badge } from '@/shared/ui/badge'
import { cn } from '@/shared/utils/cn'
import { subKindStyle, type SubKindStyleKey } from '../config/sub-warehouse-kind-style'

interface SubKindBadgeProps {
  /** Loại kho con (1..5 theo `SUB_KIND`), `'system'` (Đang vận chuyển, Kho cảng) hoặc `'total'` (Kho tổng). */
  kind: SubKindStyleKey | number | null | undefined
  /** Nhãn dài kèm ý *không tính* (Hủy, Giữ hộ). Mặc định nhãn ngắn. */
  long?: boolean
  /** Thay chữ của nhãn, giữ màu theo loại (vd *Đang đi*, *Kho cảng, có tính*). */
  children?: ReactNode
  className?: string
}

/**
 * Nhãn tròn tô màu theo loại kho con (bao-CR-810). Màu và chữ lấy từ `SUB_KIND_STYLE`; loại máy chủ trả mà giao diện chưa
 * biết thì ra nhãn viền xám với chữ trơn, không vỡ màn.
 */
export function SubKindBadge({ kind, long = false, children, className }: SubKindBadgeProps) {
  const style = subKindStyle(kind)
  //  Kho con chưa xếp loại ghi rõ thay vì một nhãn viền trống (lượt rà, gợi ý 5). Máy chủ trả `sub_kind` 0 (NONE) cho
  //  kho con không mang loại, bản cũ có thể trả null.
  const unclassified = kind == null || kind === 0
  const text =
    children ??
    (style ? (long ? style.longLabel : style.label) : unclassified ? 'Chưa xếp loại' : String(kind))
  return (
    <Badge variant="outline" className={cn('font-normal', style?.badgeClass, className)}>
      {text}
    </Badge>
  )
}
