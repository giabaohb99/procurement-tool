import { DateRangePicker } from '@/shared/ui/date-range-picker'
import { QuickFilterField } from '@/shared/ui/quick-filter-sheet'
import { SearchSelect } from '@/shared/ui/search-select'
import { cn } from '@/shared/utils/cn'
import type { PurchaseHistoryFilterOption } from '../hooks/use-purchase-history'
import { ALL, type PurchaseHistoryFilterValues } from '../hooks/use-purchase-history-filters'
import { FIELD, FilterPick, ON_FIELD } from './bom-list-filter-fields'
import { PurchaseHistoryQtyRange } from './purchase-history-qty-range'

interface PurchaseHistoryFilterFieldsProps {
  values: PurchaseHistoryFilterValues
  setFilter: (patch: Partial<PurchaseHistoryFilterValues>) => void
  partners: PurchaseHistoryFilterOption[]
  companies: PurchaseHistoryFilterOption[]
  byProduct: boolean
  /** Thiếu quyền xem nhà cung cấp thì không có ô lọc theo nhà cung cấp. */
  showPartner: boolean
  /** Trong tờ trượt khổ điện thoại: mỗi ô có nhãn riêng ở trên và trải hết bề ngang. */
  stacked?: boolean
}

const SOURCES = [
  { value: 'system', label: 'Có đơn mua hàng' },
  { value: 'legacy', label: 'Nhập từ Excel' },
]

/** Năm ô lọc của bảng Lịch sử mua hàng: khoảng ngày đặt, khoảng số lượng, nhà cung cấp (hoặc sản phẩm), công ty, nguồn. Ô chọn ghi kèm số lần mua. */
export function PurchaseHistoryFilterFields({ values, setFilter, partners, companies, byProduct, showPartner, stacked }: PurchaseHistoryFilterFieldsProps) {
  const partnerLabel = byProduct ? 'Nhà cung cấp' : 'Sản phẩm'
  const hasRange = Boolean(values.from || values.to)
  const range = (
    <DateRangePicker
      from={values.from}
      to={values.to}
      placeholder="Ngày đặt: tất cả"
      onChange={(from, to) => setFilter({ from, to })}
      className={cn(stacked ? 'w-full' : cn(FIELD, 'w-full md:w-56', hasRange && ON_FIELD))}
    />
  )
  const partner = (
    <SearchSelect
      ariaLabel={partnerLabel}
      value={values.partner}
      options={[
        { value: ALL, label: `${partnerLabel}: tất cả` },
        ...partners.map((p) => ({ value: p.value, label: p.label, hint: byProduct ? `${p.count} lần mua` : `${p.value} · ${p.count} lần mua` })),
      ]}
      onChange={(v) => setFilter({ partner: v || ALL })}
      searchPlaceholder={byProduct ? 'Gõ tên nhà cung cấp' : 'Gõ mã hoặc tên sản phẩm'}
      className={cn(stacked ? 'w-full' : cn(FIELD, 'w-full px-3 md:w-56', values.partner !== ALL && ON_FIELD))}
    />
  )
  return (
    <>
      {stacked ? <QuickFilterField label="Ngày đặt">{range}</QuickFilterField> : range}
      <PurchaseHistoryQtyRange field={values.qtyField} from={values.qtyFrom} to={values.qtyTo} onChange={setFilter} stacked={stacked} />
      {showPartner && (stacked ? <QuickFilterField label={partnerLabel}>{partner}</QuickFilterField> : partner)}
      <FilterPick
        stacked={stacked}
        label="Công ty"
        value={values.company}
        onChange={(company) => setFilter({ company })}
        options={companies.map((c) => ({ value: c.value, label: `${c.label} (${c.count})` }))}
        width="md:w-56"
      />
      <FilterPick stacked={stacked} label="Nguồn" value={values.source} onChange={(source) => setFilter({ source })} options={SOURCES} width="md:w-44" />
    </>
  )
}
