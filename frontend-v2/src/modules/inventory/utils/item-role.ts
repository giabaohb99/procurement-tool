import { ITEM_ROLE, ITEM_ROLE_CODE, labelOf, type StatusOption } from '@/shared/constants/statuses'
import { formatQuantity } from '@/shared/utils/format-money'
import { filterItemGroupOptions } from '@/modules/production/utils/item-group-options'
import type { Num } from '../types/stock-matrix'

/**
 * Loại mã và Phân loại ở các màn tồn (bao-CR-810 rút gọn kho con, plan 261216 mục 2.3): Loại mã là nhóm lớn của mã hàng (Bao bì,
 * Nguyên liệu...), Phân loại là nhóm nhỏ trong đó (Nhãn, Chai...). Cả hai là thuộc tính của mã, không phải ngăn kho. Nhãn lấy từ
 * bộ mã sinh sẵn `ITEM_ROLE`.
 */

/** Thứ tự ô lọc Loại mã: bốn loại có tồn, rồi *Chưa phân loại* (mã chưa gắn loại vẫn lọc ra được để đi gắn). Bỏ *Phí, dịch vụ*. */
const STOCK_ROLE_ORDER: readonly number[] = [
  ITEM_ROLE_CODE.PACKAGING,
  ITEM_ROLE_CODE.MATERIAL,
  ITEM_ROLE_CODE.SEMI_FINISHED,
  ITEM_ROLE_CODE.FINISHED,
  ITEM_ROLE_CODE.UNCLASSIFIED,
]

export const STOCK_ITEM_ROLE_OPTIONS: readonly StatusOption[] = STOCK_ROLE_ORDER.map((code) =>
  ITEM_ROLE.find((option) => option.value === String(code)),
).filter((option): option is StatusOption => option !== undefined)

/** Nhãn Loại mã; máy chủ đã ghép sẵn nhãn thì dùng nhãn đó, vắng thì tra bộ mã; trống hẳn là *Chưa phân loại*. */
export function itemRoleLabel(role: number | null | undefined, serverLabel?: string | null): string {
  const label = serverLabel?.trim() || labelOf(ITEM_ROLE, String(role ?? ITEM_ROLE_CODE.UNCLASSIFIED))
  return label || labelOf(ITEM_ROLE, String(ITEM_ROLE_CODE.UNCLASSIFIED))
}

/**
 * Mục của ô lọc Phân loại: danh mục phân loại (cần `item_group.read`) gộp với tên đang thấy trên màn (dòng gom của kho), bỏ
 * trùng không phân biệt hoa thường, bỏ tên trống, xếp theo chữ. Tên đang lọc luôn có mặt để ô không hiện trống.
 */
export function buildItemGroupNames(...sources: readonly (readonly (string | null | undefined)[])[]): string[] {
  const byKey = new Map<string, string>()
  for (const list of sources) {
    for (const raw of list) {
      const name = raw?.trim()
      if (!name) continue
      const key = name.toLocaleLowerCase('vi')
      if (!byKey.has(key)) byKey.set(key, name)
    }
  }
  return [...byKey.values()].sort((a, b) => a.localeCompare(b, 'vi'))
}

/**
 * Ô lọc Phân loại hàng ở Kho dùng chung luật của màn Sản phẩm (`filterItemGroupOptions`, chủ dự án duyệt 22/12/2026): bỏ *Hàng
 * sẵn kho ncc* / *Hàng ko sẵn kho ncc* (cờ giao hàng, không phải nhóm hàng), Loại mã Nguyên liệu chỉ họ NL, Vật tư bao bì bỏ họ
 * NL. Tên đang lọc (`current`) luôn giữ để ô không hiện trống.
 */
export function filterStockGroupNames(names: readonly string[], itemRole: string, current: string): string[] {
  const kept = new Set(filterItemGroupOptions(names.map((name) => ({ value: name, label: name })), itemRole).map((o) => o.value))
  return names.filter((name) => name === current || kept.has(name))
}

/**
 * Ô lọc Phân loại hàng ở Báo cáo kho: danh sách tên và tên đang chọn. Ô trước đây gõ chữ nên đường dẫn đã lưu có thể mang tên khác
 * hoa thường hay thừa dấu cách: khớp với danh mục thì chọn đúng mục đó; không khớp mục nào thì giữ nguyên tên ấy làm một mục.
 */
export function buildReportGroupChoices(catalog: readonly string[], itemRole: string, value: string): { names: string[]; current: string } {
  const key = value.trim().toLocaleLowerCase('vi')
  const listed = buildItemGroupNames(catalog)
  const current = key ? (listed.find((name) => name.toLocaleLowerCase('vi') === key) ?? value) : ''
  const names = filterStockGroupNames(listed, itemRole, current)
  return { names: current && !names.includes(current) ? [current, ...names] : names, current }
}

export interface UnitTotal {
  unit_name: string
  qty: Num
}

/**
 * Tổng theo đơn vị của dòng gom: *1.200 cái · 30 cuộn*. Khác đơn vị thì tách, không cộng lẫn (bản phác 16/12 khung 1). Đơn vị
 * trống ghi số trơn; số 0 hay hỏng bỏ.
 */
export function formatUnitTotals(totals: readonly UnitTotal[] | null | undefined): string {
  return (totals ?? [])
    .map((total) => {
      const num = Number(total.qty)
      if (!Number.isFinite(num) || num === 0) return ''
      const unit = total.unit_name?.trim()
      return unit ? `${formatQuantity(num)} ${unit.toLocaleLowerCase('vi')}` : formatQuantity(num)
    })
    .filter(Boolean)
    .join(' · ')
}
