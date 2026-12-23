import { BOM_QTY_BASIS_CODE } from '@/shared/constants/statuses'
import type { Decimal } from '../types/bom'
import { formatDecimal } from './decimal-format'

/** Đầu ra của bản: *Lượng gốc* + *Đơn vị gốc*, mốc để hiểu lượng cần của từng dòng. */
export interface BomOutputBase {
  baseQty: Decimal | string
  baseUnitName: string
}

/** Lượng của dòng tính cho cái gì: *Chai*, *100 Kg*, *thùng*, *hộp*. Lượng gốc 1 thì không nhắc số. */
export function describeQtyPer(basis: number, base: BomOutputBase): string {
  if (basis === BOM_QTY_BASIS_CODE.PER_CARTON) return 'thùng'
  if (basis === BOM_QTY_BASIS_CODE.PER_BOX) return 'hộp'
  const unit = base.baseUnitName || 'đơn vị đầu ra'
  const qty = Number(base.baseQty)
  return qty > 0 && qty !== 1 ? `${formatDecimal(base.baseQty)} ${unit}` : unit
}

/** Đơn vị đầy đủ của lượng cần: *Cái / Chai*, *Cái / thùng*; dòng chưa chọn đơn vị thì *cho mỗi Chai*. */
export function describeQtyUnit(unitName: string | undefined, basis: number, base: BomOutputBase): string {
  const per = describeQtyPer(basis, base)
  return unitName ? `${unitName} / ${per}` : `cho mỗi ${per}`
}
