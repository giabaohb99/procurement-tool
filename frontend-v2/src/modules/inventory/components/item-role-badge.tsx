import { ITEM_ROLE_CODE } from '@/shared/constants/statuses'
import { Badge } from '@/shared/ui/badge'
import { cn } from '@/shared/utils/cn'
import { itemRoleLabel } from '../utils/item-role'

/**
 * Màu nhãn Loại mã theo bản phác 16/12 (`mockup-man-kho-theo-loai-ma.html`, lớp `bb`, `nl`, `tp`, `none`): Bao bì tím, Nguyên
 * liệu xanh trời, Bán thành phẩm vàng nhạt, Thành phẩm xanh lá, chưa phân loại xám. Loại lạ về màu xám.
 */
const ROLE_CLASS: Readonly<Record<number, string>> = {
  [ITEM_ROLE_CODE.PACKAGING]: 'border-violet-200 bg-violet-50 text-violet-800 dark:border-violet-800 dark:bg-violet-950 dark:text-violet-200',
  [ITEM_ROLE_CODE.MATERIAL]: 'border-sky-200 bg-sky-50 text-sky-800 dark:border-sky-800 dark:bg-sky-950 dark:text-sky-200',
  [ITEM_ROLE_CODE.SEMI_FINISHED]: 'border-amber-200 bg-amber-50 text-amber-800 dark:border-amber-800 dark:bg-amber-950 dark:text-amber-200',
  [ITEM_ROLE_CODE.FINISHED]: 'border-emerald-200 bg-emerald-50 text-emerald-800 dark:border-emerald-800 dark:bg-emerald-950 dark:text-emerald-200',
}
const NONE_CLASS = 'border-gray-200 bg-gray-100 text-gray-600 dark:border-gray-700 dark:bg-gray-900 dark:text-gray-300'

interface ItemRoleBadgeProps {
  role: number | null | undefined
  /** Nhãn máy chủ ghép sẵn (`item_role_label`); vắng thì tra bộ mã. */
  label?: string | null
  /** Đuôi sau nhãn, ví dụ số dòng *2* ở dòng gom phiếu nhập. */
  suffix?: string
  className?: string
}

/** Nhãn tròn Loại mã của một mã hàng (chỉ xem). */
export function ItemRoleBadge({ role, label, suffix, className }: ItemRoleBadgeProps) {
  const text = itemRoleLabel(role, label)
  return (
    <Badge variant="outline" className={cn('font-normal whitespace-nowrap', ROLE_CLASS[role ?? 0] ?? NONE_CLASS, className)}>
      {suffix ? `${text} ${suffix}` : text}
    </Badge>
  )
}
