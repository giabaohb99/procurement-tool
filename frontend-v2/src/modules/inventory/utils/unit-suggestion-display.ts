import type { UnitPurchaseSource, UnitSuggestionOption, UnitSuggestionRow } from '../types/unit-suggestion'

/** Chữ khi mã chưa mua lần nào (plan 261224 mục 3.3 kiểu 3). */
export const NO_PURCHASE_TEXT = 'Chưa mua lần nào trên hệ thống'
export const NOT_IN_CATALOG_TEXT = 'chưa có trong danh mục đơn vị'

/** Một đơn vị ở cột Đơn vị gợi ý: kiểu nhiều đơn vị thì kèm số lần, ví dụ *Cái (8 lần)*. */
export function optionText(option: UnitSuggestionOption, withCount: boolean): string {
  const base = withCount ? `${option.name} (${option.count} lần)` : option.name
  return option.unit_id === null ? `${base}, ${NOT_IN_CATALOG_TEXT}` : base
}

/** Cột Đơn vị gợi ý, dạng chữ (dùng cho ô bảng và nhãn đọc màn hình). */
export function suggestionText(row: Pick<UnitSuggestionRow, 'kind' | 'options'>): string {
  if (row.kind === 'none' || row.options.length === 0) return NO_PURCHASE_TEXT
  const withCount = row.kind === 'many'
  return row.options.map((option) => optionText(option, withCount)).join(' · ')
}

/** Các đơn vị trên chứng từ có trong danh mục: đứng đầu danh sách ở ô Đơn vị chọn. */
export function preferredUnits(row: Pick<UnitSuggestionRow, 'options'>): { id: number; name: string }[] {
  return row.options.flatMap((option) => (option.unit_id === null ? [] : [{ id: option.unit_id, name: option.name }]))
}

export const PURCHASE_SOURCE_LABEL: Record<UnitPurchaseSource, string> = {
  po: 'ĐMH',
  legacy: 'Lịch sử mua cũ',
  misa: 'Sổ Misa',
}
