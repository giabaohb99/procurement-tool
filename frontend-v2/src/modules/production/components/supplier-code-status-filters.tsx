import { STOCK_CONDITION, SUPPLIER_CODE_STATUS } from '@/shared/constants/statuses'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'

/** Giá trị của dòng *tất cả* ở hai ô: đặt tên khác mã số thật nên không trùng với trạng thái nào. */
export const SUPPLIER_CODE_FILTER_ALL = 'all'
/** Trạng thái mở màn: *Chờ duyệt*, để người duyệt vào là thấy việc của mình (quyết 15 của kế hoạch P9). */
export const SUPPLIER_CODE_DEFAULT_STATUS = '1'

/** Tình trạng hàng lọc được là 1 đến 3; mã 4 (Chờ kiểm) máy chủ không nhận ở đường danh sách cặp mã (quyết 11 của CR-817). */
const CONDITION_OPTIONS = STOCK_CONDITION.filter((o) => Number(o.value) <= 3)

/** Giá trị lạ gõ tay trên URL (`?status=abc`) coi như mặc định: trạng thái về *Chờ duyệt*, tình trạng về *tất cả* (máy chủ không phải trả 422). */
export const normalizeSupplierCodeStatus = (raw: string): string =>
  raw === SUPPLIER_CODE_FILTER_ALL || SUPPLIER_CODE_STATUS.some((o) => o.value === raw) ? raw : SUPPLIER_CODE_DEFAULT_STATUS
export const normalizeSupplierCodeCondition = (raw: string): string =>
  CONDITION_OPTIONS.some((o) => o.value === raw) ? raw : SUPPLIER_CODE_FILTER_ALL

function FilterSelect({ label, allLabel, value, options, onChange }: {
  label: string
  allLabel: string
  value: string
  options: readonly { value: string; label: string }[]
  onChange: (v: string) => void
}) {
  return (
    <Select value={value} onValueChange={onChange}>
      <SelectTrigger aria-label={label} className="h-9 w-full text-xs md:w-44">
        <SelectValue />
      </SelectTrigger>
      <SelectContent>
        <SelectItem value={SUPPLIER_CODE_FILTER_ALL}>{allLabel}</SelectItem>
        {options.map((o) => (
          <SelectItem key={o.value} value={o.value}>
            {o.label}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  )
}

/** Hai ô lọc của màn Mã nhà cung cấp: *Trạng thái* (mặc định Chờ duyệt) và *Tình trạng hàng*. */
export function SupplierCodeStatusFilters(props: {
  status: string
  onStatusChange: (v: string) => void
  condition: string
  onConditionChange: (v: string) => void
}) {
  return (
    <>
      <FilterSelect label="Lọc theo trạng thái" allLabel="Mọi trạng thái" value={props.status} options={SUPPLIER_CODE_STATUS} onChange={props.onStatusChange} />
      <FilterSelect label="Lọc theo tình trạng hàng" allLabel="Mọi tình trạng hàng" value={props.condition} options={CONDITION_OPTIONS} onChange={props.onConditionChange} />
    </>
  )
}
