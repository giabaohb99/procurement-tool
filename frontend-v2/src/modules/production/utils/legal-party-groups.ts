import { LEGAL_PARTY_ROLE_CODE } from '@/shared/constants/statuses'
import type { LegalParty } from '../types/legal'
import { nameOrId } from './legal-display'

export type LegalPartyGroup = { key: string; label: string; items: LegalParty[] }

const { LESSOR, LESSEE, REGISTRANT } = LEGAL_PARTY_ROLE_CODE
/** Thứ tự đọc: ai được dùng tên trước, rồi tới bên cho dùng, bên đứng tên; vai khác xuống cuối. */
const ROLE_ORDER: number[] = [LESSEE, LESSOR, REGISTRANT]
const getRank = (role: number) => (ROLE_ORDER.includes(role) ? ROLE_ORDER.indexOf(role) : ROLE_ORDER.length)

/** Tên hiện của một bên: tên ghi trên hồ sơ, thiếu thì tên công ty / nơi gia công đã gắn (hoặc `#id`). */
export const getPartyName = (p: LegalParty) => p.party_name.trim() || nameOrId(p.company_name, p.company_id) || nameOrId(p.supplier_name, p.supplier_id)

/** So tên không phân biệt hoa thường và khoảng trắng thừa: sổ cũ ghi *ADU VIỆT NAM* và *ADU Việt Nam* cho cùng một công ty. */
const toKeys = (items: LegalParty[]) => [...new Set(items.map((p) => getPartyName(p).toLocaleLowerCase('vi').replace(/\s+/g, ' ')))].sort().join('|')

/**
 * Gom các bên theo vai để bày trên thẻ hồ sơ (duoc-CR-912). Bên cho dùng tên và bên đứng tên đăng ký trùng nhau (phần lớn hồ sơ) thì gộp một
 * dòng, khỏi ghi cùng một công ty hai lần; bên đứng tên có ghi chú riêng thì để nguyên hai dòng cho khỏi mất chữ.
 */
export function groupLegalParties(parties: LegalParty[]): LegalPartyGroup[] {
  const byRole = new Map<number, LegalParty[]>()
  for (const p of parties) byRole.set(p.party_role, [...(byRole.get(p.party_role) ?? []), p])
  const lessors = byRole.get(LESSOR)
  const registrants = byRole.get(REGISTRANT)
  const merged = !!lessors && !!registrants && toKeys(lessors) === toKeys(registrants) && registrants.every((p) => !p.note)
  return [...byRole.entries()]
    .filter(([role]) => !(merged && role === REGISTRANT))
    .sort(([a], [b]) => getRank(a) - getRank(b))
    .map(([role, items]) => ({
      key: String(role),
      label: merged && role === LESSOR ? `${items[0].party_role_label} và đứng tên đăng ký` : items[0].party_role_label,
      items,
    }))
}
