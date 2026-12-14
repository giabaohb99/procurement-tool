import { Plus } from 'lucide-react'
import { useState } from 'react'

import { usePermission } from '@/core/authorization/use-permission'
import { DataTable, type DataTableColumn } from '@/shared/data-table'
import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Button } from '@/shared/ui/button'
import { ReasonConfirmDialog } from '@/shared/ui/reason-confirm-dialog'
import { buildSupplierCodeColumns } from '../config/product-supplier-code-columns'
import { useApproveSupplierCodes } from '../hooks/use-approve-supplier-codes'
import { useProductSupplierCodes } from '../hooks/use-product-supplier-codes'
import { useSupplierCodeRowHandlers } from '../hooks/use-supplier-code-row-handlers'
import { useSupplierCodeSelection } from '../hooks/use-supplier-code-selection'
import type { ProductSupplierCode } from '../types/product-supplier-code'
import { SUPPLIER_CODE_STOP_NOTE_MAX } from '../utils/supplier-code-actions'
import { ProductSupplierCodeFormDialog } from './product-supplier-code-form-dialog'
import { ProductSupplierCodeRowActions } from './product-supplier-code-row-actions'
import { SupplierCodeApproveErrorDialog } from './supplier-code-approve-error-dialog'
import { SupplierCodeCard } from './supplier-code-card'

const PAGE_SIZE = 200

/**
 * Tab **Mã nhà cung cấp** của trang chi tiết mã (duoc-CR-817 phase 03): các cặp mã bên họ của MỘT mã, thêm / sửa / đặt mặc định /
 * ngưng / mở lại / xóa theo `product.write`, duyệt cả lô tick theo `product.approve`. Mọi nút tự lưu ngay (không dùng nút
 * Lưu ở đầu trang, nút đó chỉ sống ở tab Thông tin). Tab chỉ hiện với người có `bom.read` hoặc `supplier.read`; hook vẫn nhận
 * `enabled` để lưới an toàn không ăn 403.
 */
export function ProductSupplierCodeTab({ productId, productCode, stockUnitName }: { productId: number; productCode: string; stockUnitName: string }) {
  const { can } = usePermission()
  const canRead = can('bom', 'read') || can('supplier', 'read')
  // Hộp thêm / sửa đổ ô chọn từ danh mục nhà cung cấp và đơn vị tính: thiếu quyền đọc hai danh mục đó thì không mở nút Thêm (sẽ ăn 403).
  const canAdd = can('product', 'write') && can('supplier', 'read') && can('unit', 'read')
  const once = useSingleFlight()
  const [sort, setSort] = useState<{ by: string; dir: 'asc' | 'desc' }>({ by: '', dir: 'asc' })
  const { data, isLoading, isError, refetch } = useProductSupplierCodes(
    { product_id: productId, page_size: PAGE_SIZE, sort_by: sort.by || undefined, sort_dir: sort.by ? sort.dir : undefined },
    { enabled: canRead },
  )
  const rows = data?.items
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
    return <p className="py-8 text-center text-sm text-muted-foreground">Bạn chưa được cấp quyền xem mã nhà cung cấp.</p>
  }

  const total = data?.total ?? 0
  return (
    <div className="space-y-3">
      <DataTable
        //  Tiêu đề nằm CÙNG HÀNG với cụm nút bên phải (Tải lại, Cột, Duyệt, Thêm) và canh giữa theo chiều dọc — thanh công cụ của
        //  bảng đã `items-center`, nên đặt vào `toolbar` thay vì một dòng chữ riêng phía trên (anh Được chê tiêu đề lệch hàng).
        //  Bố cục tiêu đề dài (mã tới 50 ký tự liền, không dấu cách): `flex-[1_1_20rem]` = nền 20rem, thiếu chỗ thì CẢ KHỐI xuống hàng riêng
        //  (cụm nút bám mép phải ở hàng dưới) thay vì bị nén thành cột chữ hẹp; `min-w-0` + `[overflow-wrap:anywhere]` để mã liền không đẩy tràn
        //  ngang; `title` hiện đủ chuỗi khi rê chuột. Đuôi "(hiện ...)" là một khối không bẻ giữa chừng.
        toolbar={
          <p className="min-w-0 flex-[1_1_20rem] text-sm font-medium [overflow-wrap:anywhere]" title={`Mã nhà cung cấp của mã ${productCode}`}>
            Mã nhà cung cấp của mã {productCode}
            {total > PAGE_SIZE && <span className="ml-2 inline-block whitespace-nowrap text-xs font-normal text-muted-foreground">(hiện {PAGE_SIZE} / {total} cặp đầu)</span>}
          </p>
        }
        columns={columns}
        rows={rows}
        getRowId={(p) => p.id}
        idColumn={false}
        isLoading={isLoading}
        isError={isError}
        errorMessage="Không tải được các cặp mã nhà cung cấp."
        emptyMessage="Mã này chưa có cặp mã nhà cung cấp nào."
        storageKey="production.product-supplier-codes"
        onRefresh={() => void refetch()}
        sortBy={sort.by}
        sortDir={sort.dir}
        onSortChange={(by, dir) => setSort({ by, dir })}
        toolbarEnd={
          <>
            {selection.selectionColumn && (
              <Button type="button" size="sm" disabled={selection.selectedIds.length === 0 || approver.pending} onClick={() => void approveIds(selection.selectedIds)}>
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
    </div>
  )
}
