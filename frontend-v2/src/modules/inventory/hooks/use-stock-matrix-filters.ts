import { useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { ALL, type StockMatrixFilters } from '../utils/stock-matrix'

const ON = '1'
const OFF = ''

/**
 * Bộ lọc dùng chung của màn 3 Kho tổng và màn 8 Tồn kho, giữ trên đường dẫn (tải lại, gửi link vẫn giữ). Ô tìm đã hoãn
 * gõ; các ô chọn đổi ngay.
 */
export function useStockMatrixFilters() {
  const { value: keyword, setValue: setKeyword, debouncedValue } = useUrlSearchParam('q')
  const [companyId, setCompanyId] = useUrlParamState('company_id', ALL)
  const [itemRole, setItemRole] = useUrlParamState('item_role', ALL)
  const [itemGroup, setItemGroup] = useUrlParamState('item_group', ALL)
  const [brandId, setBrandId] = useUrlParamState('brand_id', ALL)
  const [siteId, setSiteId] = useUrlParamState('site_id', ALL)
  const [subKind, setSubKind] = useUrlParamState('sub_kind', ALL)
  const [short, setShort] = useUrlParamState('short', OFF)
  const [defect, setDefect] = useUrlParamState('defect', OFF)

  const filters: StockMatrixFilters = {
    q: debouncedValue,
    companyId,
    itemRole,
    itemGroup,
    brandId,
    siteId,
    subKind,
    shortOnly: short === ON,
    defectOnly: defect === ON,
  }

  return {
    filters,
    keyword,
    setKeyword,
    setCompanyId,
    setItemRole,
    setItemGroup,
    setBrandId,
    setSiteId,
    setSubKind,
    setShortOnly: (on: boolean) => setShort(on ? ON : OFF),
    setDefectOnly: (on: boolean) => setDefect(on ? ON : OFF),
  }
}

export type StockMatrixFilterState = ReturnType<typeof useStockMatrixFilters>
