import { appRoutes } from '@/shared/constants/app-routes'
import type { BomLine } from '../types/bom'

/** Link sang bản ruột của mã thành phần: mở đúng tab Định mức, đúng bản. */
export function componentBomHref(line: Pick<BomLine, 'component_id' | 'component_bom_id'>): string | null {
  if (!line.component_id || !line.component_bom_id) return null
  return `${appRoutes.production.productDetail(line.component_id)}?tab=bom&bom=${line.component_bom_id}`
}
