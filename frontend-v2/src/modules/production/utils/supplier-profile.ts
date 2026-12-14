import type { SupplierProductionProfile, SupplierProductionProfileInput } from '../types/production-order'

/** Trần số ngày nghỉ khai cho một NCC — khớp `max_length=120` ở schema máy chủ. */
export const MAX_HOLIDAYS = 120

const ISO_DATE = /^\d{4}-\d{2}-\d{2}$/

/**
 * Thêm một ngày nghỉ vào danh sách: bỏ chuỗi không phải ngày `yyyy-mm-dd`, bỏ trùng, xếp tăng dần (máy chủ cũng chuẩn hóa y
 * vậy — làm trước ở giao diện để danh sách đang sửa trông đúng như sẽ lưu). Đầy trần thì giữ nguyên.
 */
export function addHoliday(list: readonly string[], day: string): string[] {
  if (!ISO_DATE.test(day) || list.includes(day) || list.length >= MAX_HOLIDAYS) return [...list]
  return [...list, day].sort()
}

/** Đổi hồ sơ đọc về thành thân gửi `PUT` — số âm / lẻ / không phải số về 0, dung sai kẹp 0…100, ngày nghỉ chuẩn hóa. */
export function toProfileInput(p: SupplierProductionProfile): SupplierProductionProfileInput {
  const days = (v: number, max: number) => Math.min(Math.max(Math.trunc(Number(v) || 0), 0), max)
  return {
    lead_days_own_materials: days(p.lead_days_own_materials, 365),
    lead_days_supplier_btp: days(p.lead_days_supplier_btp, 365),
    lead_days_all_supplier: days(p.lead_days_all_supplier, 365),
    tolerance_pct: Math.min(Math.max(Number(p.tolerance_pct) || 0, 0), 100),
    require_materials_before_send: !!p.require_materials_before_send,
    qc_before_stock: !!p.qc_before_stock,
    consume_whole_packs: !!p.consume_whole_packs,
    warehouse_code: (p.warehouse_code ?? '').trim(),
    holidays: (p.holidays ?? []).reduce<string[]>((acc, d) => addHoliday(acc, d), []),
    notice_days: days(p.notice_days, 60),
    working_hours: (p.working_hours ?? '').trim(),
    note: (p.note ?? '').trim(),
  }
}
