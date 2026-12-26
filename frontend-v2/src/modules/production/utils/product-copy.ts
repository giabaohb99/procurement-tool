import type { CrudRecord } from '@/shared/crud'
import type { ProductAttribute } from '../types/attribute'
import type { Product } from '../types/product'
import { ATTRIBUTE_DRAFT_FIELD, toAttributeDraft, type AttributeDraftMap } from './product-attribute-draft'

/** Các ô chép sang mã mới. Mã hàng để trống cho người dùng đặt; ảnh, tệp, định mức, trạng thái thuộc về mã cũ nên không chép. */
const COPIED_FIELDS = [
  'item_role', 'item_group', 'name', 'brand_id', 'trade_name', 'invoice_name', 'legal_name', 'unit', 'shelf_life_days', 'is_stock_item', 'hh_code', 'hh_name', 'specs',
] as const satisfies readonly (keyof Product)[]

/** Giá trị thuộc tính của mã gốc; bỏ thuộc tính và lựa chọn đã ngưng vì máy chủ không nhận cho mã mới. */
export function copyAttributeDrafts(items: readonly ProductAttribute[]): AttributeDraftMap {
  const drafts: AttributeDraftMap = {}
  for (const item of items) {
    if (!item.is_active || item.value === null) continue
    const optionId = item.value.option_id
    if (optionId !== undefined && !item.options.some((o) => o.id === optionId && o.is_active)) continue
    drafts[item.id] = toAttributeDraft(item, item.value)
  }
  return drafts
}

/** Giá trị mở sẵn của trang Thêm khi nhân bản. `changes` là phần người dùng vừa đổi ở trang mã gốc, ghi đè lên bản chép. */
export function buildCopyDefaults(source: Product, items: readonly ProductAttribute[], changes: AttributeDraftMap = {}): CrudRecord {
  const values: CrudRecord = {}
  for (const key of COPIED_FIELDS) if (source[key] !== undefined && source[key] !== null) values[key] = source[key]
  return { ...values, [ATTRIBUTE_DRAFT_FIELD]: { ...copyAttributeDrafts(items), ...changes } }
}
