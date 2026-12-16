import { useQueryClient } from '@tanstack/react-query'
import { Plus, RotateCw } from 'lucide-react'
import { useState, type ReactNode } from 'react'

import { UI_ACTION_CODE } from '@/core/telemetry/ui-event-codes'
import { trackUiAction } from '@/core/telemetry/track-ui-action'
import { DataTableMobileSort } from '@/shared/data-table'
import type { DataTableColumn } from '@/shared/data-table'
import { Button } from '@/shared/ui/button'
import { cn } from '@/shared/utils/cn'
import { CrudMobileFilterChips } from './crud-mobile-filter-chips'
import type { QuickFilterConfig } from './types'

interface CrudMobileToolbarProps<T> {
  /** Ô tìm kiếm đã dựng sẵn (`SearchField`). */
  search?: ReactNode
  /** Nút Thêm đã bọc `PermissionGate`; bỏ trống = người xem không có quyền thêm. */
  addButton?: ReactNode
  /** Nút Bộ lọc (`QuickFilterSheet`) đã dựng sẵn; bỏ trống nếu màn không có ô lọc nào. */
  filterButton?: ReactNode
  /** Nút phụ của màn (vd Xuất Excel) đứng ngay trước nút Tải lại, cao 32px. */
  extraButton?: ReactNode
  columns: DataTableColumn<T>[]
  sortBy?: string
  sortDir?: 'asc' | 'desc'
  onSortChange: (sortBy: string, sortDir: 'asc' | 'desc') => void
  quickFilters: QuickFilterConfig[]
  getQuickValue: (key: string) => string
  onClearQuick: (key: string) => void
  onClearAll: () => void
  total?: number
  unitLabel: string
  loading?: boolean
}

/** Nút Thêm chuẩn 44px của hàng công cụ khổ hẹp — trang bọc `PermissionGate` và lo điều hướng. */
export function CrudMobileAddButton({ label, onClick }: { label: string; onClick: () => void }) {
  return (
    <Button className="h-9 shrink-0 gap-1 px-3 text-[13px]" onClick={onClick}>
      <Plus className="size-3.5" aria-hidden /> {label}
    </Button>
  )
}

/**
 * Thanh công cụ GỌN của màn CRUD ở khổ điện thoại — xem `CrudConfig.mobileToolbar` (duoc-CR-833).
 *
 * Bốn tầng cách đều 8px: (1) ô tìm + nút Thêm cao 40px, (2) Bộ lọc · Sắp xếp rộng theo nội dung cao 36px, Làm mới vuông 36px bên phải, (3) chip các bộ lọc
 * đang bật, (4) dòng "N bản ghi". Nút nào đang có hiệu lực (có lọc, đang xếp)
 * tự tô màu chính.
 */
export function CrudMobileToolbar<T>({
  search,
  addButton,
  filterButton,
  extraButton,
  columns,
  sortBy,
  sortDir,
  onSortChange,
  quickFilters,
  getQuickValue,
  onClearQuick,
  onClearAll,
  total,
  unitLabel,
  loading,
}: CrudMobileToolbarProps<T>) {
  const queryClient = useQueryClient()
  const [refreshing, setRefreshing] = useState(false)

  const handleRefresh = async () => {
    trackUiAction(UI_ACTION_CODE.REFRESH)
    setRefreshing(true)
    try {
      await queryClient.invalidateQueries({ type: 'active' })
    } finally {
      setRefreshing(false)
    }
  }

  return (
    <div className="space-y-2">
      {(search || addButton) && (
        <div className="flex items-center gap-2">
          {search}
          {addButton}
        </div>
      )}

      <div className="flex items-center gap-2">
        {filterButton}
        <DataTableMobileSort
          labelled
          columns={columns}
          sortBy={sortBy}
          sortDir={sortDir}
          onSortChange={(by, dir) => {
            trackUiAction(UI_ACTION_CODE.SORT_CHANGE)
            onSortChange(by, dir)
          }}
        />
        <div className="ml-auto flex shrink-0 items-center gap-2">
        {extraButton}
        <Button
          variant="outline"
          size="icon"
          className="size-8 shrink-0"
          disabled={refreshing}
          aria-label="Tải lại dữ liệu"
          title="Tải lại dữ liệu"
          onClick={handleRefresh}
        >
          <RotateCw className={cn('size-3.5', refreshing && 'animate-spin')} aria-hidden />
        </Button>
        </div>
      </div>

      <CrudMobileFilterChips
        quickFilters={quickFilters}
        getQuickValue={getQuickValue}
        onClearQuick={onClearQuick}
        onClearAll={onClearAll}
      />

      {!loading && total !== undefined && (
        <p className="text-xs text-muted-foreground">
          <span className="font-medium text-foreground tabular-nums">{total.toLocaleString('vi-VN')}</span> {unitLabel}
        </p>
      )}
    </div>
  )
}
