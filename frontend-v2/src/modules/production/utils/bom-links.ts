import { appRoutes } from '@/shared/constants/app-routes'
import { BOM_LINE_ROLE_CODE } from '@/shared/constants/statuses'
import type { BomLine } from '../types/bom'

/**
 * Link sang trang của mã thành phần; mọi mã đều có (duoc-CR-878), chỉ dòng chưa gắn mã là không. Dòng ghim bản mở đúng bản đó, dòng ruột mở
 * tab Định mức, còn lại mở trang mã.
 */
export function componentHref(line: Pick<BomLine, 'component_id' | 'component_bom_id' | 'line_role'>): string | null {
  if (!line.component_id) return null
  const page = appRoutes.production.productDetail(line.component_id)
  if (line.component_bom_id) return `${page}?tab=bom&bom=${line.component_bom_id}`
  return line.line_role === BOM_LINE_ROLE_CODE.INTERMEDIATE ? `${page}?tab=bom` : page
}
