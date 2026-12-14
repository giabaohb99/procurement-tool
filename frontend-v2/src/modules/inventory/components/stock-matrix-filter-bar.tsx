import { usePermission } from '@/core/authorization/use-permission'
import { ITEM_ROLE } from '@/shared/constants/statuses'
import { Checkbox } from '@/shared/ui/checkbox'
import { SearchField } from '@/shared/ui/search-field'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/shared/ui/select'
import { SUB_KIND_ORDER, SUB_KIND_STYLE } from '../config/sub-warehouse-kind-style'
import type { StockMatrixFilterState } from '../hooks/use-stock-matrix-filters'
import { useProductBrands, useStockCompanies } from '../hooks/use-stock-catalog'
import type { SiteColumn } from '../types/stock-matrix'
import { ALL } from '../utils/stock-matrix'

/** Nhóm hàng của ô lọc: bốn loại mã có tồn (bỏ *Chưa phân loại* và *Phí, dịch vụ*), số theo `ItemRole`. */
const GROUP_OPTIONS = ITEM_ROLE.filter((o) => ['1', '2', '3', '4'].includes(o.value))
/** Ô thương hiệu chọn *Dùng chung*: máy chủ hiểu `brand_id=0` là hàng không gắn thương hiệu. */
const SHARED_BRAND = '0'

interface StockMatrixFilterBarProps {
  state: StockMatrixFilterState
  /** Kho vật lý + hai kho hệ thống cho ô lọc kho; trống thì ô ẩn (máy chủ chưa trả). */
  sites?: SiteColumn[]
  /** Nhãn ô lọc kho: màn 3 *Có hàng ở kho*, màn 8 *Kho*. */
  siteLabel: string
  /**
   * Ẩn hai ô *Chỉ mã thiếu* / *Chỉ mã có lỗi*: màn 8 cách xem kho con, máy chủ không áp hai lọc này (lượt rà N5). Ô đang tích
   * thì vẫn gửi, nên trang tự bỏ khỏi tham số.
   */
  hideItemFlags?: boolean
  /** Loại kho con không đưa vào ô chọn: bảng gộp theo mã (màn 3, màn 8 mỗi mã) bỏ Giữ hộ vì Kho tổng không tính hàng giữ hộ. */
  hiddenSubKinds?: readonly number[]
}

/**
 * Thanh lọc của màn 3 Kho tổng và màn 8 Tồn kho, theo bản phác 8: tìm mã · công ty (plan bản 0.4, N8) · nhóm hàng · thương hiệu · kho · loại kho con ·
 * *Chỉ mã thiếu* · *Chỉ mã có lỗi*. Nút *Xóa lọc* do `DataTable` lo (xóa mọi tham số lọc trên đường dẫn).
 */
export function StockMatrixFilterBar({
  state,
  sites,
  siteLabel,
  hideItemFlags = false,
  hiddenSubKinds = [],
}: StockMatrixFilterBarProps) {
  const { can } = usePermission()
  const { data: brands } = useProductBrands({ enabled: can('product', 'read') })
  const { data: companies } = useStockCompanies({ enabled: can('company', 'read') })
  const { filters } = state
  const selectClass = 'h-9 w-full text-xs md:w-auto md:min-w-40'

  return (
    <>
      <SearchField
        value={state.keyword}
        onChange={state.setKeyword}
        placeholder="Tìm mã, tên hàng..."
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
        <SelectTrigger className={selectClass} aria-label="Nhóm hàng">
          <SelectValue />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value={ALL}>Nhóm hàng: Tất cả</SelectItem>
          {GROUP_OPTIONS.map((o) => (
            <SelectItem key={o.value} value={o.value}>
              {o.label}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
      <Select value={filters.brandId} onValueChange={state.setBrandId}>
        <SelectTrigger className={selectClass} aria-label="Thương hiệu">
          <SelectValue />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value={ALL}>Thương hiệu: Tất cả</SelectItem>
          <SelectItem value={SHARED_BRAND}>Dùng chung</SelectItem>
          {(brands?.items ?? []).map((b) => (
            <SelectItem key={b.id} value={String(b.id)}>
              {b.name}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
      {sites && sites.length > 0 && (
        <Select value={filters.siteId} onValueChange={state.setSiteId}>
          <SelectTrigger className={selectClass} aria-label={siteLabel}>
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value={ALL}>{siteLabel}: Tất cả</SelectItem>
            {sites.map((s) => (
              <SelectItem key={s.id} value={String(s.id)}>
                {s.name}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      )}
      <Select value={filters.subKind} onValueChange={state.setSubKind}>
        <SelectTrigger className={selectClass} aria-label="Loại kho con">
          <SelectValue />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value={ALL}>Loại kho con: Tất cả</SelectItem>
          {SUB_KIND_ORDER.filter((k) => !hiddenSubKinds.includes(k)).map((k) => (
            <SelectItem key={k} value={String(k)}>
              {SUB_KIND_STYLE[k].label}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
      {!hideItemFlags && (
        <>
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
      )}
    </>
  )
}
