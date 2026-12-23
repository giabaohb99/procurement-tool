import { usePermission } from '@/core/authorization/use-permission'
import { Checkbox } from '@/shared/ui/checkbox'
import { SearchField } from '@/shared/ui/search-field'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { useItemGroupOptions } from '../hooks/use-inventory-catalog'
import type { StockMatrixFilterState } from '../hooks/use-stock-matrix-filters'
import { useProductBrands, useStockCompanies, useStockWarehouses } from '../hooks/use-stock-catalog'
import type { SiteColumn } from '../types/stock-matrix'
import { buildItemGroupNames, filterStockGroupNames, STOCK_ITEM_ROLE_OPTIONS } from '../utils/item-role'
import { sitesFromColumns } from '../utils/site-filter'
import { NO_BRAND_LABEL } from '../utils/stock-brand'
import { ALL } from '../utils/stock-matrix'
import { SiteFilterSelect } from './site-filter-select'

/** Ô thương hiệu chọn *Chưa có thương hiệu*: máy chủ hiểu `brand_id=0` là hàng không gắn thương hiệu. */
const NO_BRAND = '0'

interface StockMatrixFilterBarProps {
  state: StockMatrixFilterState
  /** Kho vật lý + hai kho hệ thống cho ô lọc kho; trống thì ô ẩn (máy chủ chưa trả). */
  sites?: SiteColumn[]
  /** Nhãn ô lọc kho: màn 3 *Có hàng ở kho*, màn 8 *Kho*. */
  siteLabel: string
}

/**
 * Thanh lọc của màn 3 Kho tổng và màn 8 Tồn kho: tìm mã · công ty (plan bản 0.4, N8) · Loại mã · Phân loại · thương hiệu · kho ·
 * *Chỉ mã thiếu* · *Chỉ mã có lỗi*. Nút *Xóa lọc* do `DataTable` lo (xóa mọi tham số lọc trên đường dẫn).
 *
 * bao-CR-810 rút gọn kho con (bản phác 16/12 khung 2): ô *Loại kho con* bỏ, thay bằng Loại mã và Phân loại; xem riêng Lỗi, Chờ
 * hủy, Giữ hộ nằm ở ô cách xem của màn Tồn kho.
 *
 * Ô tìm khớp cả số seri (máy chủ, plan 261223 bản 0.2): quét hay gõ đúng một số seri thì bảng còn mã, thương hiệu của seri đó.
 */
export function StockMatrixFilterBar({
  state,
  sites,
  siteLabel,
}: StockMatrixFilterBarProps) {
  const { can } = usePermission()
  const { data: brands } = useProductBrands({ enabled: can('product', 'read') })
  const { data: companies } = useStockCompanies({ enabled: can('company', 'read') })
  const { data: groupCatalog } = useItemGroupOptions({ enabled: can('item_group', 'read') })
  const { data: warehouses } = useStockWarehouses({ enabled: can('warehouse', 'read') })
  const { filters } = state
  const groupNames = filterStockGroupNames(
    buildItemGroupNames(
      (groupCatalog?.items ?? []).map((group) => group.name),
      filters.itemGroup === ALL ? [] : [filters.itemGroup],
    ),
    filters.itemRole,
    filters.itemGroup,
  )
  const selectClass = 'h-9 w-full text-xs md:w-auto md:min-w-40'

  return (
    <>
      <SearchField
        value={state.keyword}
        onChange={state.setKeyword}
        placeholder="Tìm mã, tên hàng, số seri..."
        placeholderShort="Tìm mã hàng..."
        className="md:max-w-xs md:min-w-56"
      />
      {(companies?.items?.length ?? 0) > 0 && (
        <Select value={filters.companyId} onValueChange={state.setCompanyId}>
          <SelectTrigger className={selectClass} aria-label="Công ty">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value={ALL}>Mọi công ty</SelectItem>
            {(companies?.items ?? []).map((c) => (
              <SelectItem key={c.id} value={String(c.id)}>
                {c.short_name || c.name}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      )}
      <Select value={filters.itemRole} onValueChange={state.setItemRole}>
        <SelectTrigger className={selectClass} aria-label="Loại mã">
          <SelectValue />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value={ALL}>Loại mã: Tất cả</SelectItem>
          {STOCK_ITEM_ROLE_OPTIONS.map((o) => (
            <SelectItem key={o.value} value={o.value}>
              {o.label}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
      {groupNames.length > 0 && (
        <Select value={filters.itemGroup} onValueChange={state.setItemGroup}>
          <SelectTrigger className={selectClass} aria-label="Phân loại hàng">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value={ALL}>Phân loại hàng: Tất cả</SelectItem>
            {groupNames.map((name) => (
              <SelectItem key={name} value={name}>
                {name}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      )}
      <Select value={filters.brandId} onValueChange={state.setBrandId}>
        <SelectTrigger className={selectClass} aria-label="Thương hiệu">
          <SelectValue />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value={ALL}>Thương hiệu: Tất cả</SelectItem>
          <SelectItem value={NO_BRAND}>{NO_BRAND_LABEL}</SelectItem>
          {(brands?.items ?? []).map((b) => (
            <SelectItem key={b.id} value={String(b.id)}>
              {b.name}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
      {sites && sites.length > 0 && (
        <SiteFilterSelect
          sites={sitesFromColumns(sites, warehouses?.items ?? [])}
          all={warehouses?.items}
          value={filters.siteId}
          onChange={state.setSiteId}
          allOption={{ value: ALL, label: `${siteLabel}: Tất cả` }}
          ariaLabel={siteLabel}
        />
      )}
      <label className="flex h-9 items-center gap-2 rounded-md border px-2 text-xs">
        <Checkbox
          checked={filters.shortOnly}
          onCheckedChange={(on) => state.setShortOnly(on === true)}
          aria-label="Chỉ mã thiếu"
        />
        Chỉ mã thiếu
      </label>
      <label className="flex h-9 items-center gap-2 rounded-md border px-2 text-xs">
        <Checkbox
          checked={filters.defectOnly}
          onCheckedChange={(on) => state.setDefectOnly(on === true)}
          aria-label="Chỉ mã có lỗi"
        />
        Chỉ mã có lỗi
      </label>
    </>
  )
}
