import { usePermission } from '@/core/authorization/use-permission'
import type { BomListParams } from '../types/bom'
import { ExportExcelButton } from './export-excel-button'

/**
 * Nút *Xuất Excel* của danh sách định mức (duoc-CR-824, đợt 3b): `GET /api/boms/export` nhận đúng các tham số của danh sách
 * (không phân trang), cần CẢ `bom.read` lẫn `bom.export`. Tệp không có dòng công thức nên không ghi dấu xem công thức.
 */
export function BomExportButton({ params, compact, className }: { params: BomListParams; compact?: boolean; className?: string }) {
  const { can } = usePermission()
  const { page: _page, page_size: _pageSize, ...filters } = params
  return (
    <ExportExcelButton
      url="/api/boms/export"
      filename="dinh-muc.xlsx"
      params={filters}
      allowed={can('bom', 'read') && can('bom', 'export')}
      compact={compact}
      className={className}
    />
  )
}
