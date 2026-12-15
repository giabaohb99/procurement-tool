import { Box, Boxes, Coins, FlaskConical, Layers, Package, Tag, type LucideIcon } from 'lucide-react'

import { BOM_LINE_ROLE_CODE as ROLE } from '@/shared/constants/statuses'
import { formatDate } from '@/shared/utils/format-date'
import type { Decimal } from '../types/bom'

/** Số thập phân coi như *chưa khai*: trống, không phải số, hoặc bằng 0. Dùng để ẩn mục vô nghĩa (Thùng 0, Hộp 0) khỏi lưới chỉ số. */
export function isBlankDecimal(value: Decimal | undefined): boolean {
  if (value === null || value === undefined || value === '') return true
  const n = Number(value)
  return Number.isFinite(n) && n === 0
}

/** Khoảng hiệu lực của bản; trống nếu không có ngày nào. Đầu hở hiện `…`. */
export function formatBomValidRange(from: string | null, to: string | null): string {
  if (!from && !to) return ''
  return `${from ? formatDate(from) : '…'} – ${to ? formatDate(to) : '…'}`
}

export interface BomRoleStyle {
  icon: LucideIcon
  /** Màu nhẹ theo nhóm vai (token ngữ nghĩa, chạy được cả chế độ tối). */
  className: string
}

const PACKAGING = { icon: Package, className: 'bg-muted text-foreground' }
const CARTON = { icon: Boxes, className: 'bg-muted text-foreground' }
const FALLBACK = { icon: Box, className: 'bg-muted text-foreground' }

/** Biểu tượng và màu nhẹ của vai dòng: bao bì (xám), ruột (xanh dương), nguyên liệu (xanh lá), phí (hổ phách). */
export function getBomRoleStyle(role: number): BomRoleStyle {
  switch (role) {
    case ROLE.CONTAINER:
    case ROLE.CAP:
      return PACKAGING
    case ROLE.LABEL:
    case ROLE.CARTON_LABEL:
      return { icon: Tag, className: 'bg-muted text-foreground' }
    case ROLE.CARTON:
    case ROLE.BOX:
      return CARTON
    case ROLE.INTERMEDIATE:
      return { icon: Layers, className: 'bg-info/10 text-info' }
    case ROLE.RAW_MATERIAL:
    case ROLE.ADDITIVE:
      return { icon: FlaskConical, className: 'bg-success/10 text-success' }
    case ROLE.MIXING_FEE:
    case ROLE.PACKING_FEE:
    case ROLE.OTHER_COST:
      return { icon: Coins, className: 'bg-warning/10 text-warning' }
    default:
      return FALLBACK
  }
}
