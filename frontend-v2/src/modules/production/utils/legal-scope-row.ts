import { LEGAL_RELATION_CODE } from '@/shared/constants/statuses'
import type { LegalScope, LegalScopeItem } from '../types/legal'

/** Bốn loại đối tượng của một dòng phạm vi, khớp bốn khóa của `ScopeItem` ở máy chủ. */
export type ScopeKind = 'brand' | 'company' | 'supplier' | 'product'
export const SCOPE_KEYS: Record<ScopeKind, 'brand_id' | 'company_id' | 'supplier_id' | 'product_id'> = {
  brand: 'brand_id',
  company: 'company_id',
  supplier: 'supplier_id',
  product: 'product_id',
}
export const SCOPE_KIND_LABEL: Record<ScopeKind, string> = {
  brand: 'Thương hiệu',
  company: 'Công ty',
  supplier: 'Nơi gia công',
  product: 'Mã',
}
export const MAX_SCOPE_ROWS = 200
export const MAX_SCOPE_NOTE = 255

/** Dòng phạm vi đang sửa. Giữ đủ bốn khóa (như máy chủ trả) để phát hiện dòng có HAI loại và chặn trước khi gửi; `label` để hiện tên đã có. */
export type ScopeRow = {
  uid: string
  id?: number
  /** Loại đang chọn ở ô loại (chọn loại TRƯỚC khi chọn đối tượng nên phải nhớ riêng, không suy ra được từ các khóa). */
  kind: ScopeKind | ''
  brand_id: number | null
  company_id: number | null
  supplier_id: number | null
  product_id: number | null
  relation_type: number
  note: string
  label: string
}

let counter = 0
export const nextRowUid = () => `row-${++counter}`

/** Tên hiện trên dòng: tên từ máy chủ (BE-9), thiếu thì `#id` (máy chủ cũ), không lỗi. */
export function scopeLabel(s: LegalScope): string {
  if (s.brand_id) return s.brand_name || `#${s.brand_id}`
  if (s.company_id) return s.company_name || `#${s.company_id}`
  if (s.supplier_id) return s.supplier_name || `#${s.supplier_id}`
  if (s.product_id) return s.product_code ? `${s.product_code} · ${s.product_name ?? ''}`.trim() : `#${s.product_id}`
  return ''
}

const firstKind = (s: LegalScope): ScopeKind | '' =>
  s.brand_id ? 'brand' : s.company_id ? 'company' : s.supplier_id ? 'supplier' : s.product_id ? 'product' : ''

export function rowsFromScopes(scopes: LegalScope[]): ScopeRow[] {
  return scopes.map((s) => ({
    uid: nextRowUid(),
    id: s.id,
    kind: firstKind(s),
    brand_id: s.brand_id,
    company_id: s.company_id,
    supplier_id: s.supplier_id,
    product_id: s.product_id,
    relation_type: s.relation_type,
    note: s.note ?? '',
    label: scopeLabel(s),
  }))
}

export function emptyScopeRow(): ScopeRow {
  return { uid: nextRowUid(), kind: '', brand_id: null, company_id: null, supplier_id: null, product_id: null, relation_type: LEGAL_RELATION_CODE.UNSET, note: '', label: '' }
}

/** Loại của dòng; `null` khi chưa chọn gì, `'multi'` khi có từ hai khóa trở lên. */
export function scopeKindOf(row: ScopeRow): ScopeKind | 'multi' | null {
  const kinds = (Object.keys(SCOPE_KEYS) as ScopeKind[]).filter((k) => row[SCOPE_KEYS[k]] !== null)
  if (kinds.length === 0) return null
  return kinds.length === 1 ? kinds[0] : 'multi'
}

/** Bỏ đối tượng đã chọn của dòng (đổi loại): xóa cả bốn khóa và quan hệ (quan hệ chỉ dùng cho nơi gia công). */
export function clearScopeTarget(row: ScopeRow, kind: ScopeKind | '' = ''): ScopeRow {
  return { ...row, kind, brand_id: null, company_id: null, supplier_id: null, product_id: null, relation_type: LEGAL_RELATION_CODE.UNSET, label: '' }
}

/** Chọn đối tượng cho dòng theo loại; luôn chỉ MỘT khóa có giá trị. Quan hệ giữ nguyên với nơi gia công, các loại khác về `UNSET`. */
export function withScopeRef(row: ScopeRow, kind: ScopeKind, id: number | null, label: string): ScopeRow {
  return { ...clearScopeTarget(row, kind), [SCOPE_KEYS[kind]]: id, label, relation_type: kind === 'supplier' ? row.relation_type : LEGAL_RELATION_CODE.UNSET }
}

/**
 * Chuẩn bị `PUT .../scopes`: dòng trống hẳn (không đối tượng, không ghi chú) bị bỏ; dòng có HAI loại, dòng chỉ có ghi chú, hai dòng
 * trùng đối tượng, ghi chú dài quá, quan hệ ở dòng không phải nơi gia công đều bị TỪ CHỐI với câu nêu số dòng (số thứ tự người thấy).
 * Giữ `id` của dòng cũ để máy chủ so phần chênh (có `id` là sửa, vắng mặt là xóa).
 */
export function buildScopeItems(rows: ScopeRow[]): { items: LegalScopeItem[]; error: string | null } {
  const items: LegalScopeItem[] = []
  const seen = new Map<string, number>()
  for (let i = 0; i < rows.length; i++) {
    const row = rows[i]
    const n = i + 1
    const kind = scopeKindOf(row)
    if (kind === null) {
      //  Đã chọn loại hoặc đã gõ ghi chú mà chưa chọn đối tượng: báo, đừng bỏ dòng im lặng.
      if (row.note.trim() || row.kind) return { items: [], error: `Dòng ${n}: chưa chọn ${row.kind ? SCOPE_KIND_LABEL[row.kind].toLowerCase() : 'thương hiệu, công ty, nơi gia công hoặc mã'}` }
      continue
    }
    if (kind === 'multi') return { items: [], error: `Dòng ${n}: chỉ được chọn MỘT trong thương hiệu, công ty, nơi gia công, mã` }
    if (row.note.trim().length > MAX_SCOPE_NOTE) return { items: [], error: `Dòng ${n}: ghi chú tối đa ${MAX_SCOPE_NOTE} ký tự` }
    if (kind !== 'supplier' && row.relation_type !== LEGAL_RELATION_CODE.UNSET) return { items: [], error: `Dòng ${n}: quan hệ chỉ dùng cho dòng nơi gia công` }
    const key = `${kind}:${row[SCOPE_KEYS[kind]]}`
    const first = seen.get(key)
    if (first !== undefined) return { items: [], error: `Dòng ${n} trùng dòng ${first}` }
    seen.set(key, n)
    items.push({
      ...(row.id === undefined ? {} : { id: row.id }),
      brand_id: row.brand_id,
      company_id: row.company_id,
      supplier_id: row.supplier_id,
      product_id: row.product_id,
      relation_type: row.relation_type,
      note: row.note.trim(),
    })
  }
  if (items.length > MAX_SCOPE_ROWS) return { items: [], error: `Tối đa ${MAX_SCOPE_ROWS} dòng phạm vi` }
  return { items, error: null }
}
