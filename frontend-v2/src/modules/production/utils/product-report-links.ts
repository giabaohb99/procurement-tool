import type { PermissionAction, PermissionEntity } from '@/core/authorization/permission-types'
import { appRoutes } from '@/shared/constants/app-routes'
import type { ProductIssueRow, ProductReportIssue } from '../types/product-report'

type CanFn = (entity: PermissionEntity, action: PermissionAction) => boolean

/** Chỗ sửa của một điều thiếu: bản định mức, hồ sơ pháp lý, đơn vị, hoặc đúng phần của trang mã. Thiếu quyền vào chỗ đó thì về trang mã. */
export function getIssueFixUrl(row: Pick<ProductIssueRow, 'id' | 'legal_name_id' | 'stock_unit_id'>, issue: Pick<ProductReportIssue, 'key' | 'bom_id'>, can: CanFn): string {
  const product = appRoutes.production.productDetail(row.id)
  if (issue.bom_id !== null) return can('bom', 'read') ? appRoutes.production.bomDetail(issue.bom_id) : product
  switch (issue.key) {
    case 'no_bom':
      return can('bom', 'read') ? `${product}?tab=bom` : product
    case 'no_legal_name':
      return can('legal_name', 'read') ? `${product}?tab=legal` : product
    case 'no_legal_record':
    case 'bad_document':
      return row.legal_name_id !== null && can('legal_name', 'read') ? appRoutes.production.legalNameDetail(row.legal_name_id) : product
    case 'unit_no_category':
      return row.stock_unit_id !== null && can('unit', 'read') ? appRoutes.production.unitDetail(row.stock_unit_id) : product
    default:
      return product
  }
}
