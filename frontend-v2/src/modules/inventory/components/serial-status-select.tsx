import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { SERIAL_STATUS, SERIAL_STATUS_OPTIONS } from '../config/serial-status'
import { SERIAL_STATUS_ALL } from './serial-columns'

interface SerialStatusSelectProps {
  value: string
  onChange: (value: string) => void
  /** Đang lọc theo kho: seri đã ra không còn kho nên chỉ còn *Trong kho* (plan 261223 R5). */
  inStockOnly?: boolean
  className?: string
}

/** Ô lọc trạng thái seri. Máy chủ không trả *Chưa nhập* khi không lọc trạng thái, nên mục trống không gọi là *Tất cả*. */
export function SerialStatusSelect({ value, onChange, inStockOnly = false, className }: SerialStatusSelectProps) {
  const inStock = String(SERIAL_STATUS.IN_STOCK)
  const options = inStockOnly ? SERIAL_STATUS_OPTIONS.filter((o) => o.value === inStock) : SERIAL_STATUS_OPTIONS
  return (
    <Select value={inStockOnly ? inStock : value} onValueChange={onChange} disabled={inStockOnly}>
      <SelectTrigger className={className ?? 'w-full md:w-64'} aria-label="Lọc theo trạng thái seri">
        <SelectValue />
      </SelectTrigger>
      <SelectContent>
        {!inStockOnly && <SelectItem value={SERIAL_STATUS_ALL}>Trạng thái: Trong kho và đã ra</SelectItem>}
        {options.map((option) => (
          <SelectItem key={option.value} value={option.value}>
            Trạng thái: {option.label}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  )
}
