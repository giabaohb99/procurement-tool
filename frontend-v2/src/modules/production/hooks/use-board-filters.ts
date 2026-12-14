import { useState } from 'react'

import { appConfig } from '@/core/config/app-config'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { useUrlSort } from '@/shared/hooks/use-url-sort'
import type { ListParams } from '@/shared/types/api'
import { ALL, buildBoardParams, isBoardFiltering, type BoardFilterValues } from '../utils/production-board'

interface UseBoardFiltersOptions {
  /** Khóa xếp máy chủ nhận ở bảng này. */
  sortKeys: readonly string[]
  /** Giá trị bộ lọc riêng `state` bảng này nhận (bỏ trống = bảng không có ô đó). */
  states?: readonly string[]
  /** Bảng có ô khoảng ngày sẵn kho NCC (Tiến độ gia công). */
  withDateRange?: boolean
}

/**
 * Bộ lọc chung của ba bảng theo dõi Điều phối sản xuất, giữ trên URL (tải lại / gửi link vẫn giữ). Đổi bộ lọc kéo trang về 1 bằng
 * `usePageResetOnFilterChange` theo từ khóa ĐÃ HOÃN (luật ba bẫy bảng có bộ lọc). Trả sẵn tham số API đã lọc giá trị lạ.
 */
export function useBoardFilters({ sortKeys, states, withDateRange = false }: UseBoardFiltersOptions) {
  const { value: keyword, setValue: setKeyword, debouncedValue } = useUrlSearchParam()
  const [supplier, setSupplier] = useUrlParamState('supplier_id', '')
  const [coordinator, setCoordinator] = useUrlParamState('coordinator_employee_id', '')
  const [stage, setStage] = useUrlParamState('stage', ALL)
  const [mineRaw, setMineRaw] = useUrlParamState('mine', '0')
  const [state, setState] = useUrlParamState('state', ALL)
  const [from, setFrom] = useUrlParamState('from', '')
  const [to, setTo] = useUrlParamState('to', '')
  const { sortBy, sortDir, handleSortChange } = useUrlSort()
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)

  const values: BoardFilterValues = {
    search: debouncedValue,
    supplier,
    coordinator,
    stage,
    mine: mineRaw === '1',
    state: states ? state : undefined,
    from: withDateRange ? from : undefined,
    to: withDateRange ? to : undefined,
  }
  const [page, setPage] = usePageResetOnFilterChange([
    debouncedValue,
    supplier,
    coordinator,
    stage,
    mineRaw,
    values.state,
    values.from,
    values.to,
    sortBy,
    sortDir,
    pageSize,
  ])
  const params: ListParams = buildBoardParams(values, { page, pageSize, sortBy, sortDir }, { sortKeys, states })

  return {
    params,
    filtering: isBoardFiltering(values),
    keyword,
    setKeyword,
    supplier,
    setSupplier,
    coordinator,
    setCoordinator,
    stage,
    setStage,
    mine: values.mine,
    setMine: (on: boolean) => setMineRaw(on ? '1' : '0'),
    state,
    setState,
    from,
    setFrom,
    to,
    setTo,
    sortBy,
    sortDir,
    handleSortChange,
    page,
    setPage,
    pageSize,
    setPageSize,
  }
}

export type BoardFilters = ReturnType<typeof useBoardFilters>
