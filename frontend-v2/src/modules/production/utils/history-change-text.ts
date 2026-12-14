import { labelOf } from '@/shared/constants/statuses'
import { formatDate } from '@/shared/utils/format-date'
import type { HistoryMaskReason, ProductHistoryChange } from '../types/product-history'
import { formatDecimal } from './decimal-format'
import {
  getHistoryFieldDef,
  HISTORY_HIDDEN_COLUMNS,
  HISTORY_TABLE_LABELS,
  type HistoryFieldDef,
} from './history-field-labels'

/** Dấu thay giá trị bị che trong bản chụp thêm / xóa (backend: `MASK_TOKEN`). */
export const MASK_TOKEN = '***'

const EMPTY_TEXT = '(trống)'
const MASKED_VALUE_TEXT = 'đã che'
const NO_PERMISSION_TEXT = 'Không đủ quyền xem'
const NOT_STORED_TEXT = 'Không lưu giá trị (ghi trước 12/2026)'

export interface DescribedPair {
  label: string
  value: string
}

/** Một ô đổi đã dựng thành chữ, sẵn để vẽ. Không ô nào trống, không ô nào hiện nguyên `***`. */
export interface DescribedChange {
  key: number
  /** Ví dụ `Dòng định mức #45`. */
  where: string
  opLabel: string
  /** Nhãn ô, chỉ có ở dòng sửa. */
  field: string | null
  /** Dòng sửa không che: giá trị cũ và mới. */
  before: string | null
  after: string | null
  /** Dòng thêm / xóa: các cặp nhãn ô và giá trị, theo thứ tự bản chụp. */
  pairs: DescribedPair[]
  /** Câu lý do che, hiện MỘT lần ở đầu ô đổi; rỗng khi không che. */
  maskNote: string | null
}

/** Câu lý do che theo `mask_reason`; lý do lạ hay rỗng rơi về *Không đủ quyền xem* (lưới an toàn). */
export function maskReasonText(reason: HistoryMaskReason | string | null | undefined): string {
  return reason === 'not_stored' ? NOT_STORED_TEXT : NO_PERMISSION_TEXT
}

function boolText(raw: unknown): string {
  const s = String(raw).trim().toLowerCase()
  if (s === 'true' || s === '1') return 'Có'
  if (s === 'false' || s === '0') return 'Không'
  return String(raw)
}

/**
 * Một giá trị theo kiểu ô. `null`, rỗng: `(trống)`. Ô chưa khai (`def` rỗng) và ô `text` hiện NGUYÊN chuỗi; chỉ ô `number` qua
 * `formatDecimal`; ô `code` đổi nhãn bằng bộ mã sinh sẵn (mã lạ giữ nguyên chuỗi).
 */
export function formatHistoryValue(def: HistoryFieldDef | undefined, raw: unknown): string {
  if (raw === null || raw === undefined || raw === '') return EMPTY_TEXT
  if (typeof raw === 'object') return JSON.stringify(raw)
  switch (def?.kind) {
    case 'number':
      return formatDecimal(raw as string | number) ?? EMPTY_TEXT
    case 'code':
      return (def.codes && labelOf(def.codes, String(raw))) || String(raw)
    case 'date':
      return formatDate(String(raw)) || String(raw)
    case 'bool':
      return boolText(raw)
    default:
      return String(raw)
  }
}

function describeSnapshot(change: ProductHistoryChange): { pairs: DescribedPair[]; hasMasked: boolean } {
  const pairs: DescribedPair[] = []
  let hasMasked = false
  for (const [column, raw] of Object.entries(change.snapshot_json ?? {})) {
    if (HISTORY_HIDDEN_COLUMNS.has(column)) continue
    const def = getHistoryFieldDef(change.table_name, column)
    //  Chỉ coi là ô che khi dòng có `is_masked`: ô chữ do người gõ có thể đúng là `***`.
    const masked = change.is_masked && raw === MASK_TOKEN
    if (masked) hasMasked = true
    pairs.push({
      label: def?.label ?? column,
      value: masked ? MASKED_VALUE_TEXT : formatHistoryValue(def, raw),
    })
  }
  return { pairs, hasMasked }
}

/** Dựng chữ cho một dòng thay đổi của nhật ký. Hàm thuần, không đoán nhãn ô lạ (hiện nguyên tên cột). */
export function describeHistoryChange(change: ProductHistoryChange): DescribedChange {
  const base: DescribedChange = {
    key: change.id,
    where: `${HISTORY_TABLE_LABELS[change.table_name] ?? change.table_name} #${change.row_id}`,
    opLabel: change.op_label,
    field: null,
    before: null,
    after: null,
    pairs: [],
    maskNote: null,
  }
  const reasonText = change.is_masked ? maskReasonText(change.mask_reason) : null
  if (change.op === 2) {
    const def = change.field ? getHistoryFieldDef(change.table_name, change.field) : undefined
    const field = def?.label ?? change.field
    if (change.is_masked) return { ...base, field, maskNote: reasonText }
    return {
      ...base,
      field,
      before: formatHistoryValue(def, change.before_value),
      after: formatHistoryValue(def, change.after_value),
    }
  }
  const { pairs, hasMasked } = describeSnapshot(change)
  //  Dòng che mà không có bản chụp cũng phải nói lý do: không để ô trống khó hiểu.
  return { ...base, pairs, maskNote: hasMasked || (change.is_masked && pairs.length === 0) ? reasonText : null }
}
