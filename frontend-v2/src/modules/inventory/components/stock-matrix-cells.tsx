import type { ReactNode } from 'react'
import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { cn } from '@/shared/utils/cn'
import { NOT_COUNTED_CELL_CLASS } from '../config/sub-warehouse-kind-style'
import type { Num } from '../types/stock-matrix'
import { moneyText, qtyText } from '../utils/stock-matrix'

/**
 * Ô dùng chung của ba màn tồn (bao-CR-810 phần C), theo lớp của bản phác 8: `n` số canh phải, `tot` cột Kho tổng nền xanh
 * nhạt in đậm, `off` cột không tính (Hủy, Giữ hộ) chữ xám, `bad` số lỗi đỏ.
 */

export const TOTAL_CELL_CLASS = 'font-bold text-sky-900 dark:text-sky-200'
/** Cột không tính (Hủy, Giữ hộ): cùng màu với `NOT_COUNTED_CELL_CLASS` của tệp màu dùng chung, giữ màu ở một chỗ. */
export const OFF_CELL_CLASS = NOT_COUNTED_CELL_CLASS
export const BAD_CELL_CLASS = 'text-red-700 dark:text-red-400'

/** Ô số lượng: 0 / trống để trống. */
export function QtyCell({ value, className }: { value: Num; className?: string }) {
  const text = qtyText(value)
  return text ? <span className={cn('tabular-nums', className)}>{text}</span> : null
}

/** Ô tiền: `null` (thiếu quyền) để trống. */
export function MoneyCell({ value, className }: { value: Num; className?: string }) {
  const text = moneyText(value)
  return text ? <span className={cn('tabular-nums', className)}>{text}</span> : null
}

/** Tiêu đề hai dòng: nhãn + dòng chú nhỏ xám (*không tính*, *chưa tính*) như `th small` của bản phác. */
export function TwoLineHeader({ label, note }: { label: string; note: string }) {
  return (
    <span className="flex flex-col items-end leading-tight">
      <span>{label}</span>
      <span className="text-[11px] font-normal text-muted-foreground">{note}</span>
    </span>
  )
}

/** Mã hàng bấm được: mở màn 7 tại kho `siteId` (bỏ trống = Kho tổng). Chặn nổi bọt để hàng không chạy `onRowClick`. */
export function ProductCodeLink({ code, siteId, children }: { code: string; siteId?: number | null; children?: ReactNode }) {
  return (
    <Link
      to={appRoutes.inventory.stockItem(code, siteId)}
      onClick={(event) => event.stopPropagation()}
      className="font-semibold text-primary hover:underline"
    >
      {children ?? code}
    </Link>
  )
}

/** Ghi chú dưới bảng (lớp `legend` của bản phác). */
export function TableLegend({ children }: { children: ReactNode }) {
  return <div className="border-t px-1 pt-2 text-xs text-muted-foreground">{children}</div>
}
