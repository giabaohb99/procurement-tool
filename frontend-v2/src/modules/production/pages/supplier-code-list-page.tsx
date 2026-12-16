import { useState } from 'react'

import { usePermission } from '@/core/authorization/use-permission'
import { appConfig } from '@/core/config/app-config'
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
import { ExportExcelButton } from '../components/export-excel-button'
import { SupplierCodeCard } from '../components/supplier-code-card'
import {
  SUPPLIER_CODE_DEFAULT_STATUS,
  SUPPLIER_CODE_FILTER_ALL,
  SupplierCodeStatusFilters,
  normalizeSupplierCodeCondition,
  normalizeSupplierCodeStatus,
} from '../components/supplier-code-status-filters'
import { buildSupplierCodeColumns } from '../config/product-supplier-code-columns'
import { useApproveSupplierCodes } from '../hooks/use-approve-supplier-codes'
import { useProductSupplierCodes } from '../hooks/use-product-supplier-codes'
import { useSupplierCodeOptions } from '../hooks/use-supplier-code-options'
import { useSupplierCodeSelection } from '../hooks/use-supplier-code-selection'
import type { ProductSupplierCode, ProductSupplierCodeListParams } from '../types/product-supplier-code'

/**
 * Màn **Mã nhà cung cấp** (duoc-CR-824, đợt 3b, B13), gộp màn *Duyệt mã nhà cung cấp* của CR-817 (quyết 15): cặp mã của MỌI sản phẩm,
 * mở sẵn ở trạng thái *Chờ duyệt*; đường cũ `/pending` chuyển về đây. Mục menu gác một trong `bom.read`, `supplier.read` (gác điều hướng
 * mặc định mở, nên mục menu là cái gác đường); trang tự kiểm lại vì đường danh sách gác đúng hai khóa đó: thiếu thì báo thiếu quyền và
 * KHÔNG gọi API. Chọn nhiều và *Duyệt* chỉ có khi giữ `product.approve`; *Xuất Excel* cần `bom.export` hoặc `supplier.export`.
 * Phân trang, lọc, xếp tại máy chủ; bộ lọc nằm trên đường dẫn (trạng thái mặc định Chờ duyệt không ghi lên đường dẫn).
 */
export function SupplierCodeListPage() {
  const { can } = usePermission()
  const canRead = can('bom', 'read') || can('supplier', 'read')
  const once = useSingleFlight()
  const { value: search, setValue: setSearch, debouncedValue: q } = useUrlSearchParam('q')
  const { value: itemCodeInput, setValue: setItemCodeInput, debouncedValue: itemCode } = useUrlSearchParam('item_code')
  const [supplier, setSupplier] = useUrlParamState('supplier', '')
  const [rawStatus, setStatus] = useUrlParamState('status', SUPPLIER_CODE_DEFAULT_STATUS)
  const status = normalizeSupplierCodeStatus(rawStatus)
  const [rawCondition, setCondition] = useUrlParamState('condition', SUPPLIER_CODE_FILTER_ALL)
  const condition = normalizeSupplierCodeCondition(rawCondition)
  const { sortBy, sortDir, handleSortChange } = useUrlSort()
  const [pageSize, setPageSize] = useState<number>(appConfig.defaultPageSize)
  const [page, setPage] = usePageResetOnFilterChange([q, itemCode, supplier, status, condition, sortBy, sortDir])
  // Ô lọc nhà cung cấp đổ từ danh mục nhà cung cấp: thiếu `supplier.read` thì ẩn ô (còn `bom.read` vẫn xem được danh sách).
  const canFilterSupplier = can('supplier', 'read')
  const { supplierOptions } = useSupplierCodeOptions(canRead && canFilterSupplier)
  const filtered = Boolean(q || itemCode || supplier || condition !== SUPPLIER_CODE_FILTER_ALL)
  const statusCodes = status === SUPPLIER_CODE_FILTER_ALL ? undefined : [Number(status)]

  //  Bộ tham số lọc + thứ tự, bỏ phân trang: danh sách và nút *Xuất Excel* dùng chung nên xuất đúng thứ đang xem.
  const filterParams: Omit<ProductSupplierCodeListParams, 'page' | 'page_size'> = {
    status: statusCodes,
    stock_condition: condition === SUPPLIER_CODE_FILTER_ALL ? undefined : [Number(condition)],
    supplier_id: supplier ? Number(supplier) : undefined,
    q: q.trim() || undefined,
    supplier_item_code: itemCode.trim() || undefined,
    sort_by: sortBy || undefined,
    sort_dir: sortBy ? sortDir : undefined,
  }
  const { data, isLoading, isError, refetch } = useProductSupplierCodes({ ...filterParams, page, page_size: pageSize }, { enabled: canRead })
  const rows = data?.items
  const selection = useSupplierCodeSelection(rows)
  const approver = useApproveSupplierCodes()

  const approveSelected = () =>
    once(async () => {
      if (await approver.approve(selection.selectedIds)) selection.clear()
    })

  const canExport = canRead && (can('bom', 'export') || can('supplier', 'export'))
  const header = (
    <PageHeader
      title="Mã nhà cung cấp"
      description="Mã bên nhà cung cấp ứng với mã của mình, của mọi sản phẩm. Mở sẵn ở các cặp đang chờ duyệt."
      actions={<ExportExcelButton url="/api/product-supplier-codes/export" filename="ma-nha-cung-cap.xlsx" params={filterParams} allowed={canExport} />}
    />
  )
  if (!canRead) {
    return (
      <PageContainer>
        {header}
        <p className="py-8 text-center text-sm text-muted-foreground">Bạn chưa được cấp quyền xem danh sách cặp mã nhà cung cấp.</p>
      </PageContainer>
    )
  }

  const baseColumns = buildSupplierCodeColumns({ scope: 'list' })
  const canApprove = can('product', 'approve')
  //  Rỗng vì bộ lọc khác rỗng vì chưa có gì; mặc định Chờ duyệt rỗng là tin tốt (hết việc), không phải lỗi.
  const emptyText =
    status === SUPPLIER_CODE_DEFAULT_STATUS && !filtered
      ? 'Không có cặp mã nào chờ duyệt.'
      : filtered
        ? 'Không có cặp mã nào khớp bộ lọc.'
        : 'Chưa có cặp mã nhà cung cấp nào.'
  const columns: DataTableColumn<ProductSupplierCode>[] = selection.selectionColumn ? [selection.selectionColumn, ...baseColumns] : baseColumns
  const resetFilters = () => {
    setSearch('')
    setItemCodeInput('')
    setSupplier('')
    setCondition(SUPPLIER_CODE_FILTER_ALL)
    setStatus(SUPPLIER_CODE_DEFAULT_STATUS)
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
        errorMessage="Không tải được danh sách cặp mã nhà cung cấp."
        emptyMessage={emptyText}
        storageKey="production.supplier-codes"
        onRefresh={() => void refetch()}
        filtersActive={filtered || status !== SUPPLIER_CODE_DEFAULT_STATUS}
        onResetFilters={resetFilters}
        sortBy={sortBy}
        sortDir={sortDir}
        onSortChange={handleSortChange}
        pagination={{ page, pageSize, total: data?.total ?? 0, onPageChange: setPage, onPageSizeChange: setPageSize, unitLabel: 'cặp' }}
        toolbar={
          <div className="flex min-w-0 flex-1 flex-wrap items-center gap-2">
            <SearchField value={search} onChange={setSearch} placeholder="Tìm mã hay tên của mình" className="md:w-60 md:flex-none" />
            <Input
              aria-label="Lọc theo mã bên họ"
              placeholder="Mã bên họ"
              maxLength={100}
              className="w-full md:w-40"
              value={itemCodeInput}
              onChange={(event) => setItemCodeInput(event.target.value)}
            />
            <SupplierCodeStatusFilters status={status} onStatusChange={setStatus} condition={condition} onConditionChange={setCondition} />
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
          </div>
        }
        toolbarEnd={
          canApprove && (
          <Button type="button" size="sm" disabled={selection.selectedIds.length === 0 || approver.pending} onClick={() => void approveSelected()}>
            Duyệt {selection.selectedIds.length} cặp đã chọn
          </Button>
          )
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
