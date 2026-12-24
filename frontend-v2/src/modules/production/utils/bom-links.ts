import { appRoutes } from '@/shared/constants/app-routes'
import { BOM_LINE_ROLE_CODE } from '@/shared/constants/statuses'
import type { BomLine } from '../types/bom'

/**
 * Link sang trang của mã thành phần; mọi mã đều có (duoc-CR-878), chỉ dòng chưa gắn mã là không. Dòng ghim bản mở thẳng trang bản đó,
 * dòng ruột mở tab Định mức của mã, còn lại mở trang mã.
 */
export function componentHref(line: Pick<BomLine, 'component_id' | 'component_bom_id' | 'line_role'>): string | null {
  if (!line.component_id) return null
  if (line.component_bom_id) return appRoutes.production.bomDetail(line.component_bom_id)
  const page = appRoutes.production.productDetail(line.component_id)
  return line.line_role === BOM_LINE_ROLE_CODE.INTERMEDIATE ? `${page}?tab=bom` : page
}
