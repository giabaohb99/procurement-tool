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
  /** Ô chọn của bộ lọc chính (`QuickFilterConfig.mobilePinned`) đứng đầu hàng 2, thế chỗ dòng số bản ghi (chân danh sách đã ghi tổng). */
  pinnedFilters?: { key: string; node: ReactNode }[]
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
 * Hai tầng (duoc-CR-856, thay bản ba tầng của duoc-CR-833): (1) ô tìm + nút Thêm cùng cao; (2) "N bản ghi" bên trái, cụm Bộ lọc ·
 * Sắp xếp · nút phụ · Tải lại cùng cao 32px bên phải; rồi dải chip các bộ lọc đang bật (chỉ khi có). Nút nào đang có hiệu lực
 * (có lọc, đang xếp) tự tô màu chính.
 */
export function CrudMobileToolbar<T>({
  search,
  addButton,
  filterButton,
  extraButton,
  pinnedFilters = [],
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
    <div className="space-y-2.5">
      {(search || addButton) && (
        <div className="flex items-center gap-2">
          {search}
          {addButton}
        </div>
      )}

      {/*  Hàng 2 (anh Được 22/12/2026 chê bản ba hàng rời rạc): số bản ghi bên trái, cụm Bộ lọc · Sắp xếp · phụ · Tải lại cùng
           cao 32px bên phải. Thiếu chỗ thì cụm nút xuống dòng bám phải, số bản ghi giữ bên trái. */}
      <div className="flex flex-wrap items-center gap-x-2 gap-y-1.5">
        {pinnedFilters.map((qf) => (
          <div key={qf.key} className="min-w-28 flex-1">
            {qf.node}
          </div>
        ))}
        <p className={cn('mr-auto min-w-0 text-xs text-muted-foreground', pinnedFilters.length > 0 && 'sr-only')} aria-live="polite">
          {!loading && total !== undefined && (
            <>
              <span className="font-medium text-foreground tabular-nums">{total.toLocaleString('vi-VN')}</span> {unitLabel}
            </>
          )}
        </p>
        <div className="ml-auto flex min-w-0 items-center gap-1.5">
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
    </div>
  )
}
