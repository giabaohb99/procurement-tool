import type { BomSummary } from '../types/bom'
import { isBlankDecimal } from './bom-display'

/** Quy cách đóng gói đã khai của một bản, kèm đơn vị: `{ carton: '12 Chai', box: '6 Chai' }`; rỗng là chưa khai. */
export interface BomPackSizes {
  carton: string
  box: string
}

export function describePackSizes(bom: Pick<BomSummary, 'carton_qty' | 'box_qty' | 'base_unit_name'>): BomPackSizes {
  const unit = bom.base_unit_name ? ` ${bom.base_unit_name}` : ''
  const describe = (size: BomSummary['carton_qty']) => (isBlankDecimal(size) ? '' : `${Number(size)}${unit}`)
  return { carton: describe(bom.carton_qty), box: describe(bom.box_qty) }
}
