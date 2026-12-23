import { BOM_LINE_ROLE_CODE, PRICE_SOURCE_TYPE_CODE } from '@/shared/constants/statuses'
import { formatDate } from '@/shared/utils/format-date'
import type { BomLine } from '../types/bom'
import type { BomCost, BomCostFee, BomCostLine } from '../types/bom-cost'
import { shortenCompanyName } from './short-company-name'

/** Đơn giá lấy từ đâu, để con số không đứng trơ một mình. */
export function describePriceSource(line: BomCostLine): string {
  if (line.price_source === 'child_bom') return 'Tính từ định mức của mã'
  const day = line.price_date ? ` ${formatDate(line.price_date)}` : ''
  if (line.price_source === 'quote') return `Báo giá${day}`
  if (line.price_origin === PRICE_SOURCE_TYPE_CODE.MISA) return `Sổ Misa${day}`
  if (line.price_origin === PRICE_SOURCE_TYPE_CODE.PURCHASE_HISTORY) return `Lịch sử mua cũ${day}`
  return `Giá mua${day}`
}

/** Tên nhà cung cấp hiện dưới giá: tên riêng của công ty; mã tắt (*Hns*, *NCC0002*) người ngoài không đoán ra nên chỉ dùng khi thiếu tên. */
export function getPriceSupplier(line: BomCostLine): string {
  return shortenCompanyName(line.price_supplier_name) || line.price_supplier
}

const CORE_ROLES: readonly number[] = [BOM_LINE_ROLE_CODE.INTERMEDIATE, BOM_LINE_ROLE_CODE.RAW_MATERIAL, BOM_LINE_ROLE_CODE.ADDITIVE]

/** Tổng của một nhóm cộng từ mấy dòng, còn mấy dòng thiếu giá: *4 dòng, thiếu giá 3 dòng*. Nhóm không có dòng nào tính tiền thì trống. */
export function describeSubtotal(cost: BomCost, group: 'materials' | 'core'): string {
  const lines = cost.lines.filter((l) => CORE_ROLES.includes(l.line_role) === (group === 'core'))
  const priced = lines.filter((l) => l.status === 'ok').length
  const missing = lines.filter((l) => l.status === 'missing').length
  return [priced > 0 && `${priced} dòng`, missing > 0 && `thiếu giá ${missing} dòng`].filter(Boolean).join(', ')
}

/** Tiền của một dòng định mức: dòng vật tư nằm ở `lines`, dòng phí (phối, đóng gói, khác) nằm ở `fees` theo vai. */
export function findLineCost(line: BomLine, cost: BomCost): { priced?: BomCostLine; fee?: BomCostFee } {
  return { priced: cost.lines.find((l) => l.line_id === line.id), fee: cost.fees.find((f) => f.fee_role === line.line_role) }
}

/**
 * Những gì con số tổng CHƯA gồm. Trống nghĩa là đủ. Bản bao bì nạp từ sổ cũ không có dòng ruột và chưa nhập phí: mọi dòng đều có giá
 * nhưng tổng mới là tiền bao bì, nên phải nói ra.
 */
export function listCostGaps(cost: BomCost): string[] {
  const gaps: string[] = []
  if (cost.missing_count > 0) gaps.push(`${cost.missing_count} khoản chưa có giá`)
  if (!cost.has_core) gaps.push('ruột')
  if (!cost.has_fee && !cost.fees.some((f) => f.status === 'missing')) gaps.push('phí gia công')
  return gaps
}
