import { QrCode, RefreshCcw } from 'lucide-react'
import { useState } from 'react'
import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import type { CrudSelectionContext } from '@/shared/crud'
import { Button } from '@/shared/ui/button'
import { productBulkApi } from '../api/product-bulk-api'
import { buildLabelUrl, MAX_LABEL_PRODUCTS } from '../utils/product-label'
import { ExportExcelButton } from './export-excel-button'
import { ProductBizStatusDialog } from './product-biz-status-dialog'
import { ProductBulkDeleteButton } from './product-bulk-delete-button'

/** Trần của máy chủ cho một lần đổi trạng thái hay xóa (`ProductBulkIds`). */
const MAX_BULK_PRODUCTS = 500

/** Nút của thanh chọn ở danh sách mã (duoc-CR-909): in tem, xuất Excel, đổi trạng thái, xóa ĐÚNG các mã đã tick, không theo bộ lọc. */
export function ProductSelectionActions({ ctx }: { ctx: CrudSelectionContext }) {
  const { can } = usePermission()
  const { selectedIds, listParams } = ctx
  const [statusOpen, setStatusOpen] = useState(false)
  const count = selectedIds.length
  const canWrite = can('product', 'write')
  const canDelete = can('product', 'delete')
  const overBulk = count > MAX_BULK_PRODUCTS
  return (
    <>
      {count > MAX_LABEL_PRODUCTS ? (
        <span className="text-sm text-muted-foreground">In tem tối đa {MAX_LABEL_PRODUCTS} mã</span>
      ) : (
        <Button type="button" variant="outline" size="sm" asChild>
          <Link to={buildLabelUrl(selectedIds)} target="_blank" rel="noreferrer"><QrCode aria-hidden />In tem</Link>
        </Button>
      )}
      <ExportExcelButton
        url="/api/products/export"
        filename="san-pham-vat-tu.xlsx"
        params={{ ids: selectedIds.join(','), sort_by: listParams.sort_by, sort_dir: listParams.sort_dir }}
        allowed={can('product', 'export')}
        className="h-8"
      />
      {overBulk && (canWrite || canDelete) && (
        <span className="text-sm text-muted-foreground">Đổi trạng thái, xóa tối đa {MAX_BULK_PRODUCTS} mã</span>
      )}
      {!overBulk && canWrite && (
        <Button type="button" variant="outline" size="sm" onClick={() => setStatusOpen(true)}><RefreshCcw aria-hidden />Đổi trạng thái</Button>
      )}
      {!overBulk && canDelete && <ProductBulkDeleteButton selectedIds={selectedIds} onDeleted={ctx.replace} />}
      {statusOpen && (
        <ProductBizStatusDialog
          subject={`${count} sản phẩm đã chọn`}
          change={async (status, note) => {
            const { changed, unchanged } = await productBulkApi.changeBizStatus(selectedIds, status, note)
            if (!changed) return 'Các mã đã ở sẵn trạng thái này'
            return `Đã đổi trạng thái ${changed} sản phẩm${unchanged ? `, ${unchanged} mã đã ở sẵn trạng thái này` : ''}`
          }}
          onClose={() => setStatusOpen(false)}
        />
      )}
    </>
  )
}
