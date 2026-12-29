import { SUPPLIER_CODE_STATUS } from '@/shared/constants/statuses'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { SUPPLIER_CODE_CONDITION_OPTIONS } from '../utils/filter-supplier-codes'

/** Giá trị của dòng *tất cả* ở hai ô: đặt tên khác mã số thật nên không trùng với trạng thái nào. */
export const SUPPLIER_CODE_FILTER_ALL = 'all'
/** Trạng thái mở màn: mọi trạng thái, vì cặp thêm mới có hiệu lực ngay (duoc-CR-922). */
export const SUPPLIER_CODE_DEFAULT_STATUS = SUPPLIER_CODE_FILTER_ALL

/** Giá trị lạ gõ tay trên URL (`?status=abc`) coi như mặc định: cả hai ô về *tất cả* (máy chủ không phải trả 422). */
export const normalizeSupplierCodeStatus = (raw: string): string =>
  SUPPLIER_CODE_STATUS.some((o) => o.value === raw) ? raw : SUPPLIER_CODE_DEFAULT_STATUS
export const normalizeSupplierCodeCondition = (raw: string): string =>
  SUPPLIER_CODE_CONDITION_OPTIONS.some((o) => o.value === raw) ? raw : SUPPLIER_CODE_FILTER_ALL

function FilterSelect({ label, allLabel, value, options, onChange }: {
  label: string
  allLabel: string
  value: string
  options: readonly { value: string; label: string }[]
  onChange: (v: string) => void
}) {
  return (
    <Select value={value} onValueChange={onChange}>
      <SelectTrigger aria-label={label} className="h-9 w-full md:w-44">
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

/** Hai ô lọc của màn Mã nhà cung cấp: *Trạng thái* và *Tình trạng hàng*. */
export function SupplierCodeStatusFilters(props: {
  status: string
  onStatusChange: (v: string) => void
  condition: string
  onConditionChange: (v: string) => void
}) {
  return (
    <>
      <FilterSelect label="Lọc theo trạng thái" allLabel="Mọi trạng thái" value={props.status} options={SUPPLIER_CODE_STATUS} onChange={props.onStatusChange} />
      <FilterSelect label="Lọc theo tình trạng hàng" allLabel="Mọi tình trạng hàng" value={props.condition} options={SUPPLIER_CODE_CONDITION_OPTIONS} onChange={props.onConditionChange} />
    </>
  )
}
