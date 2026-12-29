import { Plus } from 'lucide-react'
import { useState } from 'react'

import { usePermission } from '@/core/authorization/use-permission'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Button } from '@/shared/ui/button'
import { QuickFilterSheet } from '@/shared/ui/quick-filter-sheet'
import { ReasonConfirmDialog } from '@/shared/ui/reason-confirm-dialog'
import { SearchField } from '@/shared/ui/search-field'
import { buildSupplierCodeColumns } from '../config/product-supplier-code-columns'
import { useApproveSupplierCodes } from '../hooks/use-approve-supplier-codes'
import { useProductSupplierCodes } from '../hooks/use-product-supplier-codes'
import { useSupplierCodeRowHandlers } from '../hooks/use-supplier-code-row-handlers'
import { useSupplierCodeSelection } from '../hooks/use-supplier-code-selection'
import { useSupplierCodeTabFilters } from '../hooks/use-supplier-code-tab-filters'
import type { ProductSupplierCode } from '../types/product-supplier-code'
import { filterSupplierCodes } from '../utils/filter-supplier-codes'
import { SUPPLIER_CODE_STOP_NOTE_MAX } from '../utils/supplier-code-actions'
import { BomMoreFiltersButton } from './bom-list-more-filters'
import { ProductSupplierCodeFormDialog } from './product-supplier-code-form-dialog'
import { ProductSupplierCodeRowActions } from './product-supplier-code-row-actions'
import { SupplierCodeApproveErrorDialog } from './supplier-code-approve-error-dialog'
import { ProductTabHeader, type ProductTabMoreAction } from './product-tab-header'
import { PRODUCT_TAB_PRIMARY_BUTTON_CLASS } from './product-tab-header-style'
import { ProductTabMessage, ProductTabSection } from './product-tab-section'
import { SupplierCodeCard } from './supplier-code-card'
import { SupplierCodeTabAdvancedFilters, SupplierCodeTabBasicFilters } from './supplier-code-tab-filter-fields'

const PAGE_SIZE = 200
const SEARCH_PLACEHOLDER = 'Tìm nhà cung cấp, mã hay tên bên họ'

/**
 * Tab **Mã nhà cung cấp** của trang chi tiết mã (duoc-CR-817 phase 03): các cặp mã bên họ của MỘT mã, thêm / sửa / đặt mặc định /
 * ngưng / mở lại / xóa theo `product_supplier_code.write`, duyệt cả lô tick theo `product_supplier_code.approve`. Mọi nút tự lưu ngay (không dùng nút
 * Lưu ở đầu trang, nút đó chỉ sống ở tab Thông tin). Tab chỉ hiện với người có `product_supplier_code.read`; hook vẫn nhận
 * `enabled` để lưới an toàn không ăn 403.
 */
export function ProductSupplierCodeTab({ productId, stockUnitName }: { productId: number; stockUnitName: string }) {
  const { can } = usePermission()
  const canRead = can('product_supplier_code', 'read')
  // Hộp thêm / sửa đổ ô chọn từ danh mục nhà cung cấp và đơn vị tính: thiếu quyền đọc hai danh mục đó thì không mở nút Thêm (sẽ ăn 403).
  const canAdd = can('product_supplier_code', 'write') && can('supplier', 'read') && can('unit', 'read')
  const once = useSingleFlight()
  const [sort, setSort] = useState<{ by: string; dir: 'asc' | 'desc' }>({ by: '', dir: 'asc' })
  const { data, isLoading, isError, isFetching, refetch } = useProductSupplierCodes(
    { product_id: productId, page_size: PAGE_SIZE, sort_by: sort.by || undefined, sort_dir: sort.by ? sort.dir : undefined },
    { enabled: canRead },
  )
  const filters = useSupplierCodeTabFilters()
  //  Lô duyệt cũng tính trên dòng đang hiện: lọc rồi bấm Duyệt không duyệt lây cặp bị ẩn.
  const rows = filterSupplierCodes(data?.items, filters.keyword, filters.values)
  const selection = useSupplierCodeSelection(rows)
  const approver = useApproveSupplierCodes()
  const [dialog, setDialog] = useState<{ open: boolean; pair: ProductSupplierCode | null }>({ open: false, pair: null })

  const approveIds = (ids: number[]) =>
    once(async () => {
      const ok = await approver.approve(ids)
      if (ok) selection.clear()
    })

  const handlers = useSupplierCodeRowHandlers({
    once,
    onEdit: (p) => setDialog({ open: true, pair: p }),
    onApprove: (p) => void approveIds([p.id]),
  })
  const rowActions = (pair: ProductSupplierCode) => <ProductSupplierCodeRowActions pair={pair} onAction={handlers.handle} />
  const baseColumns = buildSupplierCodeColumns({ scope: 'product', actionsCell: rowActions })
  const columns: DataTableColumn<ProductSupplierCode>[] = selection.selectionColumn ? [selection.selectionColumn, ...baseColumns] : baseColumns

  if (!canRead) {
    return (
      <ProductTabSection>
        <ProductTabMessage>Bạn chưa được cấp quyền xem mã nhà cung cấp.</ProductTabMessage>
      </ProductTabSection>
    )
  }

  const total = data?.total ?? 0
  const filterProps = { rows: data?.items ?? [], values: filters.values, setFilter: filters.setFilter }
  const advanced = <SupplierCodeTabAdvancedFilters {...filterProps} />
  const search = (className: string) => (
    <SearchField value={filters.keyword} onChange={filters.setKeyword} placeholder={SEARCH_PLACEHOLDER} placeholderShort="Tìm cặp mã…" aria-label="Tìm cặp mã" className={className} />
  )
  //  Khổ điện thoại: Duyệt lô vào menu ba chấm, Thêm cặp mã là nút chính, header giữ một hàng (duoc-CR-836).
  const moreActions: ProductTabMoreAction[] = selection.selectionColumn
    ? [{ key: 'approve', label: `Duyệt ${selection.selectedIds.length} cặp đã chọn`, disabled: selection.selectedIds.length === 0 || approver.pending, onSelect: () => void approveIds(selection.selectedIds) }]
    : []
  return (
    <ProductTabSection>
      <DataTable
        toolbarClassName="gap-2"
        toolbar={
          //  Hai tầng như tab Định mức: ô tìm cùng hàng với nhóm nút, hàng lọc chiếm cả bề ngang ở dưới.
          <>
            <div className="flex min-w-0 max-w-md flex-1 basis-64">{search('w-full')}</div>
            <div className="order-last flex basis-full flex-wrap items-center gap-2">
              <SupplierCodeTabBasicFilters {...filterProps} />
              <BomMoreFiltersButton count={filters.advancedCount}>{advanced}</BomMoreFiltersButton>
            </div>
            {total > PAGE_SIZE && <span className="whitespace-nowrap text-xs text-muted-foreground">(hiện {PAGE_SIZE} / {total} cặp đầu)</span>}
          </>
        }
        toolbarEnd={
          <>
            {selection.selectionColumn && (
              <Button type="button" size="sm" variant="outline" disabled={selection.selectedIds.length === 0 || approver.pending} onClick={() => void approveIds(selection.selectedIds)}>
                Duyệt {selection.selectedIds.length} cặp đã chọn
              </Button>
            )}
            {canAdd && (
              <Button type="button" size="sm" onClick={() => setDialog({ open: true, pair: null })}>
                <Plus className="size-4" aria-hidden />
                Thêm cặp mã
              </Button>
            )}
          </>
        }
        mobileToolbar={
          <ProductTabHeader
            title={data ? `${total.toLocaleString('vi-VN')} cặp mã` : undefined}
            subtitle={total > PAGE_SIZE ? <>Hiện {PAGE_SIZE} / {total} cặp đầu</> : undefined}
            onRefresh={() => void refetch()}
            refreshing={isFetching}
            moreActions={moreActions}
            actions={
              canAdd && (
                <Button type="button" size="sm" className={PRODUCT_TAB_PRIMARY_BUTTON_CLASS} onClick={() => setDialog({ open: true, pair: null })}>
                  <Plus className="size-3.5" aria-hidden />
                  Thêm cặp mã
                </Button>
              )
            }
          >
            {(total > 0 || filters.active) && (
              <div className="flex items-center gap-2">
                {search('h-8')}
                <QuickFilterSheet activeCount={filters.count} onClearAll={filters.clear} iconOnly triggerClassName="size-8 [&_svg]:size-3.5">
                  <SupplierCodeTabBasicFilters stacked {...filterProps} />
                  {advanced}
                </QuickFilterSheet>
              </div>
            )}
          </ProductTabHeader>
        }
        columns={columns}
        filtersActive={filters.active}
        onResetFilters={filters.clear}
        rows={rows}
        getRowId={(p) => p.id}
        idColumn={false}
        isLoading={isLoading}
        isError={isError}
        errorMessage="Không tải được các cặp mã nhà cung cấp."
        emptyMessage={filters.active ? 'Không có cặp mã nào khớp bộ lọc.' : 'Mã này chưa có cặp mã nhà cung cấp nào.'}
        storageKey="production.product-supplier-codes"
        onRefresh={() => void refetch()}
        sortBy={sort.by}
        sortDir={sort.dir}
        onSortChange={(by, dir) => setSort({ by, dir })}
        mobileCard={(pair) => (
          <SupplierCodeCard
            pair={pair}
            checked={selection.isSelected(pair.id)}
            onToggle={selection.isSelectable(pair) ? () => selection.toggle(pair.id) : undefined}
            actions={rowActions(pair)}
          />
        )}
      />
      <ProductSupplierCodeFormDialog
        open={dialog.open}
        onOpenChange={(open) => setDialog((d) => ({ ...d, open }))}
        productId={productId}
        stockUnitName={stockUnitName}
        pair={dialog.pair}
      />
      <ReasonConfirmDialog
        open={handlers.stopTarget !== null}
        onOpenChange={(open) => !open && handlers.closeStop()}
        title="Ngưng cặp mã"
        description="Cặp ngưng dùng không còn đổi được mã bên họ ra mã của mình. Ghi chú ngưng (tùy chọn) được ghép vào đầu ghi chú của cặp."
        label="Ghi chú ngưng (tùy chọn)"
        confirmText="Ngưng"
        destructive
        optional
        maxLength={SUPPLIER_CODE_STOP_NOTE_MAX}
        pending={handlers.stopPending}
        onConfirm={handlers.confirmStop}
      />
      <SupplierCodeApproveErrorDialog message={approver.errorText} onClose={approver.clearError} />
    </ProductTabSection>
  )
}
