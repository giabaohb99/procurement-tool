import type { Unit } from '../types/unit'

/** Số quy đổi kiểu Việt, bỏ số 0 thừa của kiểu DECIMAL (`1000.0000000000` thành `1.000`). */
const formatFactor = (value: number) => value.toLocaleString('vi-VN', { maximumFractionDigits: 10 })

/**
 * Câu quy đổi của một đơn vị: `1 Tấn = 1.000.000 Gram`, hoặc *Đơn vị gốc*. Trống khi nhóm không quy đổi (đếm, đóng gói) hay chưa khai hệ số.
 */
export function getUnitConversionText(unit: Pick<Unit, 'name' | 'is_base' | 'factor_to_base' | 'base_unit_name'>): string {
  if (unit.is_base) return 'Đơn vị gốc'
  const factor = Number(unit.factor_to_base ?? 0)
  if (!(factor > 0) || !unit.base_unit_name) return ''
  return `1 ${unit.name} = ${formatFactor(factor)} ${unit.base_unit_name}`
}
