import { usePermission } from '@/core/authorization/use-permission'
import type { CrudToolbarContext } from '@/shared/crud'
import { ExportExcelButton } from './export-excel-button'

/**
 * Nút *Xuất Excel* của danh sách mã (duoc-CR-824, đợt 3b): gọi `GET /api/products/export` (cần `product.export`, không phải
 * `export/csv`) với đúng bộ lọc và thứ tự của bảng. `include` chỉ để vẽ hai cột nên không gửi; cột *Pháp lý* trong tệp do máy chủ
 * tự thêm khi người xuất có `legal_name.read`.
 */
export function ProductExportButton({ ctx, compact }: { ctx: CrudToolbarContext; compact?: boolean }) {
  const { can } = usePermission()
  const { include: _include, ...params } = ctx.listParams
  return (
    <ExportExcelButton url="/api/products/export" filename="san-pham-vat-tu.xlsx" params={params} allowed={can('product', 'export')} compact={compact} />
  )
}
