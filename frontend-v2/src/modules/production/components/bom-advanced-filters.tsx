import { usePermission } from '@/core/authorization/use-permission'
import { ITEM_ROLE } from '@/shared/constants/statuses'
import { DateRangePicker } from '@/shared/ui/date-range-picker'
import { NumberInput } from '@/shared/ui/number-input'
import { QuickFilterField } from '@/shared/ui/quick-filter-sheet'
import { SearchSelect } from '@/shared/ui/search-select'
import { cn } from '@/shared/utils/cn'
import { ALL, BOM_LIST_KEYS as K, type BomListFilterValues } from '../hooks/use-bom-list-filters'
import { useBomFilterProduct } from '../hooks/use-bom-filter-product'
import { useWasteSets } from '../hooks/use-waste-sets'
import { canReadProductBom } from '../utils/bom-content-access'
import { BomComponentPicker } from './bom-component-picker'
import { FilterPick } from './bom-list-filter-fields'
import { BomTriStateFilter } from './bom-tri-state-filter'

interface BomAdvancedFiltersProps {
  values: BomListFilterValues
  setFilter: (patch: Record<string, string | null>) => void
  /** Bảng của MỘT mã: bỏ ô loại mã, và tìm theo vật tư không cần quyền *Dùng trong sản phẩm* (trên mọi mã thì đó là tra ngược). */
  hideRole?: boolean
}

/** Ô cần bề ngang: điện thoại chiếm cả hàng, khổ rộng một cột. */
const WIDE_ON_PHONE = 'col-span-2 sm:col-span-1'
const MAX_CARTON = 999_999_999

/** Bộ lọc nâng cao của bảng định mức, lưới hai cột để thấy hết mà không phải cuộn; điện thoại chỉ ghép đôi hai ô ngắn. */
export function BomAdvancedFilters({ values, setFilter, hideRole }: BomAdvancedFiltersProps) {
  const { can } = usePermission()
  const canPickComponent = !!hideRole || can('bom_where_used', 'read')
  const componentId = values.component === ALL ? null : Number(values.component)
  const { product, remember } = useBomFilterProduct(canPickComponent ? componentId : null)
  const { data: wasteSets = [], isLoading, isError } = useWasteSets()
  const wasteOptions = wasteSets.map((s) => ({ value: String(s.id), label: s.name, keywords: s.item_names.join(' ') }))
  if (values.wasteSet !== ALL && !wasteOptions.some((o) => o.value === values.wasteSet)) {
    wasteOptions.unshift({ value: values.wasteSet, label: `Bộ số ${values.wasteSet}`, keywords: '' })
  }
  //  Loại mã không được xem định mức thì máy chủ không trả, nên ô lọc cũng không mời chọn (duoc-CR-933).
  const roles = ITEM_ROLE.filter((o) => canReadProductBom(Number(o.value), can))
  const topIsPair = canPickComponent && !hideRole

  return (
    <div className="grid grid-cols-2 gap-x-3 gap-y-3.5 sm:gap-x-4 [&>*]:min-w-0">
      {canPickComponent && (
        <div className={cn(topIsPair ? WIDE_ON_PHONE : 'col-span-2')}>
          <QuickFilterField label="Có vật tư">
            <BomComponentPicker
              ariaLabel="Có vật tư"
              placeholder="Chọn mã vật tư"
              className="min-h-9"
              value={componentId}
              currentLabel={product ? `${product.code} · ${product.name}` : `Mã số ${componentId}`}
              onPick={(next) => {
                if (next) remember(next)
                setFilter({ [K.component]: next ? String(next.id) : null })
              }}
            />
          </QuickFilterField>
        </div>
      )}
      {!hideRole && (
        <div className={cn(topIsPair ? WIDE_ON_PHONE : 'col-span-2')}>
          <FilterPick stacked label="Loại mã của sản phẩm" value={values.role} onChange={(v) => setFilter({ [K.role]: v === ALL ? null : v })} options={roles} />
        </div>
      )}
      <QuickFilterField label="Quy cách thùng">
        <NumberInput
          aria-label="Quy cách thùng"
          decimals={false}
          groupWhileTyping
          max={MAX_CARTON}
          placeholder="Ví dụ 20"
          value={values.carton === ALL ? 0 : Number(values.carton)}
          onChange={(qty) => setFilter({ [K.carton]: qty > 0 ? String(qty) : null })}
        />
      </QuickFilterField>
      <QuickFilterField label="Bộ hao hụt">
        <SearchSelect
          ariaLabel="Bộ hao hụt"
          clearable
          className="h-9"
          value={values.wasteSet === ALL ? '' : values.wasteSet}
          options={wasteOptions}
          placeholder="Chọn bộ hao hụt"
          searchPlaceholder="Tìm bộ hoặc khoản…"
          emptyMessage={isLoading ? 'Đang tải…' : isError ? 'Không tải được bộ hao hụt' : 'Chưa có bộ nào khớp'}
          onChange={(value) => setFilter({ [K.wasteSet]: value || null })}
        />
      </QuickFilterField>
      <div className={WIDE_ON_PHONE}>
        <BomTriStateFilter label="Mã của các dòng" value={values.unnamed} yes="Còn thiếu" no="Đã đủ" onChange={(v) => setFilter({ [K.unnamed]: v })} />
      </div>
      <div className={WIDE_ON_PHONE}>
        <BomTriStateFilter label="Loại bản" value={values.revision} yes="Bản thay" no="Bản gốc" onChange={(v) => setFilter({ [K.revision]: v })} />
      </div>
      <div className={WIDE_ON_PHONE}>
        <QuickFilterField label="Hiệu lực trong khoảng">
          <DateRangePicker from={values.validFrom} to={values.validTo} placeholder="Chọn khoảng ngày" className="w-full min-w-0" onChange={(from, to) => setFilter({ [K.validFrom]: from || null, [K.validTo]: to || null })} />
        </QuickFilterField>
      </div>
      <div className={WIDE_ON_PHONE}>
        <QuickFilterField label="Cập nhật trong khoảng">
          <DateRangePicker from={values.from} to={values.to} placeholder="Chọn khoảng ngày" className="w-full min-w-0" onChange={(from, to) => setFilter({ [K.from]: from || null, [K.to]: to || null })} />
        </QuickFilterField>
      </div>
    </div>
  )
}
