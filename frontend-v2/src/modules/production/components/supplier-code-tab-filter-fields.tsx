import { SUPPLIER_CODE_STATUS } from '@/shared/constants/statuses'
import { DateRangePicker } from '@/shared/ui/date-range-picker'
import { QuickFilterField } from '@/shared/ui/quick-filter-sheet'
import { SearchSelect } from '@/shared/ui/search-select'
import { cn } from '@/shared/utils/cn'
import type { ProductSupplierCode } from '../types/product-supplier-code'
import { ALL, countOptions, getApproverValue, getUnitValue, SUPPLIER_CODE_CONDITION_OPTIONS, type SupplierCodeTabFilterValues } from '../utils/filter-supplier-codes'
import { FIELD, FilterPick, ON_FIELD } from './bom-list-filter-fields'

interface SupplierCodeTabFilterProps {
  /** Mọi cặp của mã, chưa lọc: ô chọn chỉ bày giá trị có thật. */
  rows: ProductSupplierCode[]
  values: SupplierCodeTabFilterValues
  setFilter: (patch: Partial<SupplierCodeTabFilterValues>) => void
}

const IS_DEFAULT = [{ value: 'true', label: 'Chỉ cặp mặc định' }, { value: 'false', label: 'Không phải mặc định' }]

/** Bốn ô lọc hiện sẵn: trạng thái, nhà cung cấp, tình trạng hàng, cặp mặc định. `stacked`: trong tờ trượt khổ điện thoại. */
export function SupplierCodeTabBasicFilters({ rows, values, setFilter, stacked }: SupplierCodeTabFilterProps & { stacked?: boolean }) {
  const supplier = (
    <SearchSelect
      ariaLabel="Nhà cung cấp"
      value={values.supplier}
      options={[{ value: ALL, label: 'Nhà cung cấp: tất cả' }, ...countOptions(rows, (r) => String(r.supplier_id), (r) => [r.supplier_code, r.supplier_name].filter(Boolean).join(' · '))]}
      onChange={(v) => setFilter({ supplier: v || ALL })}
      searchPlaceholder="Gõ mã hoặc tên nhà cung cấp"
      className={cn(stacked ? 'w-full' : cn(FIELD, 'w-full px-3 md:w-56', values.supplier !== ALL && ON_FIELD))}
    />
  )
  return (
    <>
      <FilterPick stacked={stacked} label="Trạng thái" value={values.status} onChange={(status) => setFilter({ status })} options={[...SUPPLIER_CODE_STATUS]} />
      {stacked ? <QuickFilterField label="Nhà cung cấp">{supplier}</QuickFilterField> : supplier}
      <FilterPick stacked={stacked} label="Tình trạng" value={values.condition} onChange={(condition) => setFilter({ condition })} options={SUPPLIER_CODE_CONDITION_OPTIONS} />
      <FilterPick stacked={stacked} label="Mặc định" value={values.isDefault} onChange={(isDefault) => setFilter({ isDefault })} options={IS_DEFAULT} width="md:w-48" />
    </>
  )
}

/** Ba bộ lọc trong hộp *Lọc thêm*: đơn vị bên họ, người duyệt, khoảng ngày sửa. */
export function SupplierCodeTabAdvancedFilters({ rows, values, setFilter }: SupplierCodeTabFilterProps) {
  return (
    <>
      <FilterPick stacked label="Đơn vị bên họ" value={values.unit} onChange={(unit) => setFilter({ unit })} options={countOptions(rows, getUnitValue, (r) => r.supplier_unit_name || 'Chưa khai đơn vị')} />
      <FilterPick stacked label="Người duyệt" value={values.approver} onChange={(approver) => setFilter({ approver })}
        options={countOptions(rows, getApproverValue, (r) => (r.approved_by ? r.approved_by_name || `Tài khoản #${r.approved_by}` : 'Chưa ai duyệt'))} />
      <QuickFilterField label="Ngày sửa">
        <DateRangePicker from={values.from} to={values.to} placeholder="Chọn khoảng ngày" className="w-full" onChange={(from, to) => setFilter({ from, to })} />
      </QuickFilterField>
    </>
  )
}
