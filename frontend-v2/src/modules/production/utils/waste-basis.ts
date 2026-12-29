import { BOM_WASTE_BASIS_CODE } from '@/shared/constants/statuses'
import type { WasteLineOption } from '../components/waste-line-select'
import type { BomPackSizes } from './bom-packing'

/** Tên đơn vị ở nơi không gắn với định mức nào. */
export const CATALOG_UNIT = 'đơn vị thành phẩm'

const { PER_RUN, PERCENT, PER_UNIT, PER_BOX, PER_CARTON } = BOM_WASTE_BASIS_CODE

/** Nơi đang chọn cách tính: đơn vị và quy cách đóng gói của định mức. Không có `packs` là bộ hao hụt, không gắn định mức nào. */
export interface WasteBasisScope {
  unit: string
  packs?: BomPackSizes
}

/** Cách tính thành chữ, có tên đơn vị của định mức: *Cố định mỗi đợt*, *% số lượng sản xuất*, *Mỗi Chai*, *Mỗi hộp*, *Mỗi thùng*. */
export function formatWasteBasis(basis: number, unit: string): string {
  if (basis === PER_RUN) return 'Cố định mỗi đợt'
  if (basis === PERCENT) return '% số lượng sản xuất'
  if (basis === PER_UNIT) return `Mỗi ${unit}`
  return basis === PER_BOX ? 'Mỗi hộp' : 'Mỗi thùng'
}

/** Chữ mờ cạnh số lượng: dấu % khi tính theo phần trăm, còn lại là đơn vị của nơi đang xem. */
export const readQtySuffix = (basis: number, unit: string) => (basis === PERCENT ? '%' : unit)

/** Trần số lượng của một cách tính, khớp máy chủ. */
export const readMaxQty = (basis: number) => (basis === PERCENT ? 100 : 1e9)

function readPack(basis: number, packs: BomPackSizes): string {
  return basis === PER_BOX ? packs.box : packs.carton
}

/** Khoản tính theo hộp (thùng) mà định mức chưa khai quy cách đó: máy chủ không cộng khoản này. */
export function isPackMissing(basis: number, packs: BomPackSizes | undefined): boolean {
  return packs !== undefined && (basis === PER_BOX || basis === PER_CARTON) && !readPack(basis, packs)
}

/** Các lựa chọn theo thứ tự hiện. Trong định mức chỉ có hộp, thùng khi đã khai quy cách; cách đang chọn thì luôn còn trong danh sách. */
export function buildWasteBasisOptions({ unit, packs }: WasteBasisScope, selected: number): WasteLineOption[] {
  return [PER_RUN, PERCENT, PER_UNIT, PER_BOX, PER_CARTON]
    .filter((basis) => basis === selected || !isPackMissing(basis, packs))
    .map((basis) => {
      const isPack = basis === PER_BOX || basis === PER_CARTON
      const hint = isPack && packs ? readPack(basis, packs) || 'chưa khai quy cách' : ''
      return { value: basis, label: formatWasteBasis(basis, unit), hint }
    })
}
