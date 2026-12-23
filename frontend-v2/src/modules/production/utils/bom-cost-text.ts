import { formatDate } from '@/shared/utils/format-date'
import { formatUnitPrice } from '@/shared/utils/format-money'
import type { BomCost, BomCostLine } from '../types/bom-cost'

/** Câu nói đơn giá lấy từ đâu, để con số không đứng trơ một mình. */
export function describePrice(line: BomCostLine): string {
  if (line.status !== 'ok' || line.price === null) return ''
  const price = `${formatUnitPrice(line.price)} đ${line.price_unit ? `/${line.price_unit}` : ''}`
  if (line.price_source === 'child_bom') return `${price}, tính từ định mức của mã này`
  const day = line.price_date ? ` ngày ${formatDate(line.price_date)}` : ''
  return `${line.price_source === 'quote' ? 'Báo giá' : 'Giá mua'} ${price}${day}`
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
