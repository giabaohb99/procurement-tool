import type { Unit } from '../types/unit'

/**
 * Số viết theo đơn vị LỚN hơn cùng nhóm cho dễ đọc: *20.000 ML* là *20 Lít*. Chỉ trả khi số mới gọn (từ 1 trở lên, tối đa 3 số lẻ và
 * không bị làm tròn); không có đơn vị nào hợp thì trả chuỗi rỗng.
 */
export function getUnitEquivalent(value: number, unit: Unit | undefined, units: readonly Unit[]): string {
  const factor = Number(unit?.factor_to_base)
  if (!unit || !(factor > 0) || !(value > 0)) return ''
  const larger = units
    .map((u) => ({ name: u.name, factor: Number(u.factor_to_base), usable: u.is_active && u.category === unit.category }))
    .filter((u) => u.usable && u.factor > factor)
    .sort((a, b) => b.factor - a.factor)
  for (const u of larger) {
    const shown = (value * factor) / u.factor
    const scaled = shown * 1000
    if (shown >= 1 && Math.abs(scaled - Math.round(scaled)) < 1e-6) return `${shown.toLocaleString('vi-VN', { maximumFractionDigits: 3 })} ${u.name}`
  }
  return ''
}
