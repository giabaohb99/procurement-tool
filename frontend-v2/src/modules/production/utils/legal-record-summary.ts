import type { LegalParty, LegalScope } from '../types/legal'
import { nameOrId } from './legal-display'
import { SCOPE_KEYS, SCOPE_KIND_LABEL, type ScopeKind } from './legal-scope-row'

/** Hồ sơ không có dòng phạm vi nào; cùng chữ với trang tên pháp lý. */
export const UNLIMITED_SCOPE = 'Mọi mã mang tên này'
/** Hồ sơ có giới hạn nơi làm nhưng máy chủ không trả tên nơi đó vì thiếu quyền (duoc-CR-939). */
export const HIDDEN_PROCESSOR_SCOPE = 'Có giới hạn nơi gia công, bạn không có quyền xem'

const SCOPE_NAME: Record<ScopeKind, (s: LegalScope) => string> = {
  brand: (s) => nameOrId(s.brand_name, s.brand_id),
  company: (s) => nameOrId(s.company_name, s.company_id),
  supplier: (s) => nameOrId(s.supplier_name, s.supplier_id),
  product: (s) => nameOrId(s.product_code, s.product_id),
}

/** Phạm vi gom theo loại, mỗi loại một dòng: *Thương hiệu: A, B*. Rỗng là không giới hạn. */
export function describeScopes(scopes: LegalScope[], processorsHidden = false): string[] {
  const kinds = Object.keys(SCOPE_KEYS) as ScopeKind[]
  const lines = kinds.flatMap((kind) => {
    const names = scopes.filter((s) => s[SCOPE_KEYS[kind]]).map(SCOPE_NAME[kind])
    return names.length > 0 ? [`${SCOPE_KIND_LABEL[kind]}: ${names.join(', ')}`] : []
  })
  if (processorsHidden) lines.push(HIDDEN_PROCESSOR_SCOPE)
  return lines.length > 0 ? lines : [UNLIMITED_SCOPE]
}

/** Tên một bên: công ty, nhà cung cấp trong danh mục, rồi tên gõ tay. */
export function partyNameOf(p: LegalParty): string {
  return p.company_name || p.supplier_name || p.party_name || nameOrId(undefined, p.company_id ?? p.supplier_id)
}
