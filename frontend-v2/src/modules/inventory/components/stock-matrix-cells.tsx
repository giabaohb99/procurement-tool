import type { ReactNode } from 'react'
import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { cn } from '@/shared/utils/cn'
import { NOT_COUNTED_CELL_CLASS } from '../config/sub-warehouse-kind-style'
import type { Num, UnitQty } from '../types/stock-matrix'
import { moneyText, qtyText, UNCONVERTED_HINT, unconvertedText } from '../utils/stock-matrix'

/**
 * Ô dùng chung của ba màn tồn (bao-CR-810 phần C), theo lớp của bản phác 8: `n` số canh phải, `tot` cột Kho tổng nền xanh
 * nhạt in đậm, `off` cột không tính (Hủy, Giữ hộ) chữ xám, `bad` số lỗi đỏ.
 */

export const TOTAL_CELL_CLASS = 'font-bold text-sky-900 dark:text-sky-200'
/**
 * Nền dòng Tổng trong `DataTable` (`rowClassName`), cùng màu dòng Tổng của thẻ *Các lô của mã này*. Sọc mặc định của
 * bảng là `odd:` / `even:` / `hover:`, khai trơn `bg-sky-50` sẽ bị sọc đè nên phải khai lại đủ ba biến thể, sáng và tối.
 * Nền phải ĐỤC (luật ở `data-table.tsx`: ô cột ghim lấy nền của hàng), nên nền tối pha sẵn sky-950 với `--card` thay
 * cho `bg-sky-950/40` có alpha.
 */
//  Viết nguyên chữ từng lớp (không ghép chuỗi): Tailwind dò lớp trong mã nguồn, lớp ghép bằng biến sẽ không được sinh CSS.
export const TOTAL_ROW_CLASS = [
  'odd:bg-sky-50 even:bg-sky-50 hover:bg-sky-50',
  'dark:odd:bg-[color-mix(in_oklab,var(--color-sky-950)_40%,var(--card))]',
  'dark:even:bg-[color-mix(in_oklab,var(--color-sky-950)_40%,var(--card))]',
  'dark:hover:bg-[color-mix(in_oklab,var(--color-sky-950)_40%,var(--card))]',
].join(' ')
/** Cột không tính (Hủy, Giữ hộ): cùng màu với `NOT_COUNTED_CELL_CLASS` của tệp màu dùng chung, giữ màu ở một chỗ. */
export const OFF_CELL_CLASS = NOT_COUNTED_CELL_CLASS
export const BAD_CELL_CLASS = 'text-red-700 dark:text-red-400'

/** Ô số lượng: 0 / trống để trống. */
export function QtyCell({ value, className }: { value: Num; className?: string }) {
  const text = qtyText(value)
  return text ? <span className={cn('tabular-nums', className)}>{text}</span> : null
}

/** Gợi ý khi người xem thiếu quyền ĐMH: số *ĐMH đang về* là null, không phải 0. */
export const NO_INCOMING_HINT = 'cần quyền xem ĐMH'

/** Ô *ĐMH đang về*: thiếu quyền ĐMH thì ghi — (span thật, `DataTable` nuốt chuỗi `'—'` trơn), không ghi 0. */
export function IncomingCell({ value, unconverted, hidden }: { value: Num; unconverted?: UnitQty[]; hidden: boolean }) {
  if (hidden)
    return (
      <span className="text-muted-foreground" title={NO_INCOMING_HINT}>
        —
      </span>
    )
  const other = unconvertedText(unconverted)
  if (!other) return <QtyCell value={value} />
  return (
    <span className="flex flex-col items-end">
      <QtyCell value={value} />
      <span className="text-xs text-muted-foreground" title={UNCONVERTED_HINT}>
        {qtyText(value) ? `và ${other}` : other} chưa quy đổi
      </span>
    </span>
  )
}

/** Ô *Mức tối thiểu*: dòng dùng mức chung của mã thì ghi thêm *(mức chung)*, kẻo đọc thành mức riêng của thương hiệu đó. */
export function MinQtyCell({ row }: { row: { min_qty?: Num; level_common?: boolean } }) {
  const text = qtyText(row.min_qty)
  if (!text) return null
  return (
    <span className="tabular-nums">
      {text}
      {row.level_common && <span className="ml-1 text-xs text-muted-foreground">(mức chung)</span>}
    </span>
  )
}

/** Ô tiền: `null` (thiếu quyền) để trống. */
export function MoneyCell({ value, className }: { value: Num; className?: string }) {
  const text = moneyText(value)
  return text ? <span className={cn('tabular-nums', className)}>{text}</span> : null
}

/** Tiêu đề hai dòng: nhãn + dòng chú nhỏ xám (*không tính*, *chưa tính*) như `th small` của bản phác. */
export function TwoLineHeader({ label, note }: { label: string; note: string }) {
  return (
    <span className="flex flex-col items-center text-center leading-tight">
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

/** Bảng nhỏ trong thẻ của trang chi tiết (*Số lượng ở …*, *Các lô của mã này*). */
export function MiniTable({ head, children }: { head: ReactNode; children: ReactNode }) {
  return (
    <div className="mt-2 overflow-x-auto">
      <table className="w-full text-xs [&_td]:border-b [&_td]:px-2 [&_td]:py-1.5 [&_th]:border-b [&_th]:bg-muted/60 [&_th]:px-2 [&_th]:py-1.5 [&_th]:text-left [&_th]:font-medium">
        <thead>{head}</thead>
        <tbody>{children}</tbody>
      </table>
    </div>
  )
}
