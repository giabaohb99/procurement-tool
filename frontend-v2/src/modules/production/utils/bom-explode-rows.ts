import { BOM_LINE_ROLE, BOM_STATUS_CODE, BOM_SUPPLIER, labelOf } from '@/shared/constants/statuses'
import type { TONE_CLASS } from '@/shared/ui/status-tone'
import type { BomExplodeLine } from '../types/bom'

/**
 * Dòng kết quả bung KHÔNG có `id` nên bảng cần khóa tổng hợp. Ghép tầng, mã cha, mã thành phần (hoặc chữ tự do) và chỉ số dòng:
 * hai dòng cùng mã ở hai mã cha vẫn khác khóa, dòng không mã không đụng nhau.
 */
export function getExplodeRowId(line: BomExplodeLine, index: number): string {
  return `${line.level}-${line.parent_product_code}-${line.component_code || line.component_text}-${index}`
}

/** Vai của dòng bung: nhiều vai (đã cộng dồn) nối bằng dấu phẩy, nhãn lấy từ bộ mã sinh tự động. */
export function explodeRoleLabels(roles: readonly number[]): string {
  return roles.map((r) => labelOf(BOM_LINE_ROLE, String(r)) || `Vai ${r}`).join(', ')
}

/** Bên lo của dòng bung (đường bung không trả `*_label`). */
export function supplierLabel(code: number): string {
  return labelOf(BOM_SUPPLIER, String(code)) || `Mã ${code}`
}

/** Tông màu nhãn trạng thái bản: so MÃ với bộ mã sinh, không gõ tay chữ trạng thái. */
export function bomStatusTone(status: number): keyof typeof TONE_CLASS {
  switch (status) {
    case BOM_STATUS_CODE.PENDING:
      return 'pending'
    case BOM_STATUS_CODE.ACTIVE:
      return 'done'
    case BOM_STATUS_CODE.RETIRED:
      return 'danger'
    default:
      return 'neutral'
  }
}
