import { useState } from 'react'

import { usePermission } from '@/core/authorization/use-permission'
import { appConfig } from '@/core/config/app-config'
import { SUPPLIER_CODE_STATUS_CODE } from '@/shared/constants/statuses'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { usePageResetOnFilterChange } from '@/shared/hooks/use-page-reset-on-filter-change'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { useUrlParamState } from '@/shared/hooks/use-url-param-state'
import { useUrlSearchParam } from '@/shared/hooks/use-url-search-param'
import { useUrlSort } from '@/shared/hooks/use-url-sort'
import { Button } from '@/shared/ui/button'
import { Input } from '@/shared/ui/input'
import { PageContainer } from '@/shared/ui/page-container'
import { PageHeader } from '@/shared/ui/page-header'
import { SearchField } from '@/shared/ui/search-field'
import { SearchSelect } from '@/shared/ui/search-select'
import { SupplierCodeApproveErrorDialog } from '../components/supplier-code-approve-error-dialog'
import { SupplierCodeCard } from '../components/supplier-code-card'
import { buildSupplierCodeColumns } from '../config/product-supplier-code-columns'
import { useApproveSupplierCodes } from '../hooks/use-approve-supplier-codes'
import { useProductSupplierCodes } from '../hooks/use-product-supplier-codes'
import { useSupplierCodeOptions } from '../hooks/use-supplier-code-options'
import { useSupplierCodeSelection } from '../hooks/use-supplier-code-selection'
import type { ProductSupplierCode } from '../types/product-supplier-code'

/**
 * Màn **Duyệt mã nhà cung cấp** (duoc-CR-817 phase 03): cặp mã đang Chờ duyệt của MỌI sản phẩm. Mục menu gác `product.approve`
 * (gác điều hướng mặc định mở, nên mục menu là cái gác đường); trang tự kiểm thêm `bom.read` hoặc `supplier.read` vì đường danh
 * sách gác hai khóa đó: thiếu thì báo thiếu quyền và KHÔNG gọi API. Phân trang, lọc, xếp tại máy chủ; bộ lọc nằm trên đường dẫn.
 */
export function SupplierCodeApprovalPage() {
  const { can } = usePermission()
  const canRead = can('bom', 'read') || can('supplier', 'read')
  const once = useSingleFlight()
  const { value: search, setValue: setSearch, debouncedValue: q } = useUrlSearchParam('q')
  const { value: itemCodeInput, setValue: setItemCodeInput, debouncedValue: itemCode } = useUrlSearchParam('item_code')
  const [supplier, setSupplier] = useUrlParamState('supplier', '')
  const { sortBy, sortDir, handleSortChange } = useUrlSort()
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)
  const [page, setPage] = usePageResetOnFilterChange([q, itemCode, supplier, sortBy, sortDir])
  // Ô lọc nhà cung cấp đổ từ danh mục nhà cung cấp: thiếu `supplier.read` thì ẩn ô (còn `bom.read` vẫn xem được danh sách).
  const canFilterSupplier = can('supplier', 'read')
  const { supplierOptions } = useSupplierCodeOptions(canRead && canFilterSupplier)
  const filtered = Boolean(q || itemCode || supplier)

  const { data, isLoading, isError, refetch } = useProductSupplierCodes(
    {
      status: [SUPPLIER_CODE_STATUS_CODE.PENDING],
      supplier_id: supplier ? Number(supplier) : undefined,
      q: q.trim() || undefined,
      supplier_item_code: itemCode.trim() || undefined,
      sort_by: sortBy || undefined,
      sort_dir: sortBy ? sortDir : undefined,
      page,
      page_size: pageSize,
    },
    { enabled: canRead },
  )
  const rows = data?.items
  const selection = useSupplierCodeSelection(rows)
  const approver = useApproveSupplierCodes()

  const approveSelected = () =>
    once(async () => {
      if (await approver.approve(selection.selectedIds)) selection.clear()
    })

  const header = <PageHeader title="Duyệt mã nhà cung cấp" description="Các cặp mã bên họ đang chờ duyệt, của mọi sản phẩm." />
  if (!canRead) {
    return (
      <PageContainer>
        {header}
        <p className="py-8 text-center text-sm text-muted-foreground">Bạn chưa được cấp quyền xem danh sách cặp mã nhà cung cấp.</p>
      </PageContainer>
    )
  }

  const baseColumns = buildSupplierCodeColumns({ scope: 'approval' })
  const columns: DataTableColumn<ProductSupplierCode>[] = selection.selectionColumn ? [selection.selectionColumn, ...baseColumns] : baseColumns
  const resetFilters = () => {
    setSearch('')
    setItemCodeInput('')
    setSupplier('')
  }

  return (
    <PageContainer fill className="max-md:h-auto">
      {header}
      <DataTable
        fillHeight
        columns={columns}
        rows={rows}
        getRowId={(p) => p.id}
        idColumn={false}
        isLoading={isLoading}
        isError={isError}
        errorMessage="Không tải được danh sách cặp chờ duyệt."
        emptyMessage={filtered ? 'Không có cặp chờ duyệt khớp bộ lọc.' : 'Không có cặp mã nào chờ duyệt.'}
        storageKey="production.supplier-code-approval"
        onRefresh={() => void refetch()}
        filtersActive={filtered}
        onResetFilters={resetFilters}
        sortBy={sortBy}
        sortDir={sortDir}
        onSortChange={handleSortChange}
        pagination={{ page, pageSize, total: data?.total ?? 0, onPageChange: setPage, onPageSizeChange: setPageSize, unitLabel: 'cặp' }}
        toolbar={
          <>
            <SearchField value={search} onChange={setSearch} placeholder="Tìm mã hay tên của mình" className="md:w-64" />
            <Input
              aria-label="Lọc theo mã bên họ"
              placeholder="Mã bên họ"
              maxLength={100}
              className="w-full md:w-40"
              value={itemCodeInput}
              onChange={(event) => setItemCodeInput(event.target.value)}
            />
            {canFilterSupplier && (
              <SearchSelect
                ariaLabel="Lọc theo nhà cung cấp"
                clearable
                className="w-full md:w-56"
                value={supplier}
                onChange={setSupplier}
                options={supplierOptions}
                placeholder="Mọi nhà cung cấp"
                searchPlaceholder="Tìm nhà cung cấp"
              />
            )}
          </>
        }
        toolbarEnd={
          <Button type="button" size="sm" disabled={selection.selectedIds.length === 0 || approver.pending} onClick={() => void approveSelected()}>
            Duyệt {selection.selectedIds.length} cặp đã chọn
          </Button>
        }
        mobileCard={(pair) => (
          <SupplierCodeCard
            pair={pair}
            showProduct
            checked={selection.isSelected(pair.id)}
            onToggle={selection.isSelectable(pair) ? () => selection.toggle(pair.id) : undefined}
          />
        )}
      />
      <SupplierCodeApproveErrorDialog message={approver.errorText} onClose={approver.clearError} />
    </PageContainer>
  )
}
